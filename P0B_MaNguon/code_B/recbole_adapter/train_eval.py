"""G2: huấn luyện một mô hình RecBole trên một điều kiện (strip/keep/ref) với số epoch CỐ ĐỊNH, không dừng sớm (D20),
rồi chấm (b, τ) trên tập ứng viên I \\ I_cold (D15) cho valid và test. Không dùng bộ đánh giá của RecBole, vì từ vựng
keep/ref có cả sản phẩm mới.
Cấu hình RecBole bắt buộc (kiểm 05/12/2026): benchmark_filename, alias_of_item_id = [item_id_list], MAX_ITEM_LIST_LENGTH = 50
(D32), fp32. BERT4Rec dùng BERT4RecP0B (D31). Siêu tham số theo D19: --reg là weight_decay (SR-GNN) hoặc dropout
(BERT4Rec, SASRec: hidden và attn); inner_size = 4 × hidden (bằng mặc định RecBole khi hidden = 64).
Dùng (sau khi integrity đã tạo <out_dir>/atomic):
  python -m recbole_adapter.train_eval configs/<ds>.json --model SRGNN --cond strip --seed 1 --epochs 10 \\
         --lr 1e-3 --hidden 64 --reg 1e-5 [--curve] [--cpu]
--curve: chấm valid sau mỗi epoch (tinh chỉnh D19, chọn E*); mặc định chỉ chấm sau epoch cuối.
Đầu ra: <out_dir>/bt/<tag>.{valid,test}.csv (row, b, tau) và <out_dir>/run_<config_hash>_<result_hash>.json (D27),
trong đó có thêm: tóm tắt HR/MRR@10,20, đường cong theo epoch, thời gian."""
import argparse, json, logging, os, time
import numpy as np
import pandas as pd
import torch
from recbole.config import Config
from recbole.data import create_dataset, data_preparation
from recbole.utils import init_seed, get_model, get_trainer
import recbole
from p0base import runlog
from p0base.prep import P0BASE_VERSION
from p0base.evaluate import metrics_from_bt
from recbole_adapter.models import BERT4RecP0B
from recbole_adapter.make_atomic import MAX_LEN

MODELS = ("SRGNN", "BERT4Rec", "SASRec")


def recbole_config(model, dataset, atomic_root, seed, epochs, lr, hidden, reg, cpu=False, ks=(10, 20)):
    d = dict(data_path=atomic_root, benchmark_filename=["train", "valid", "test"], alias_of_item_id=["item_id_list"],
             USER_ID_FIELD="session_id", ITEM_ID_FIELD="item_id",
             load_col={"inter": ["session_id", "item_id_list", "item_id"]}, MAX_ITEM_LIST_LENGTH=MAX_LEN,
             train_neg_sample_args=None, loss_type="CE", epochs=epochs, learning_rate=lr, seed=seed,
             reproducibility=True, enable_amp=False, enable_scaler=False, show_progress=False, state="ERROR",
             eval_args={"split": {"RS": [0.8, 0.1, 0.1]}, "order": "TO", "mode": "full"},
             metrics=["Hit", "MRR"], topk=list(ks), valid_metric=f"Hit@{max(ks)}")
    if cpu:
        d["gpu_id"] = ""
    if model == "SRGNN":
        d.update(embedding_size=hidden, weight_decay=reg)
    else:
        d.update(hidden_size=hidden, inner_size=4 * hidden, hidden_dropout_prob=reg, attn_dropout_prob=reg)
    return Config(model=model, dataset=dataset, config_dict=d)


def candidate_map(udir, id2token):
    """RecBole cột j → item_idx; mặt nạ cột thuộc I \\ I_cold. Dừng nếu có ứng viên không có cột (sẽ bị xếp cuối)."""
    im = pd.read_csv(os.path.join(udir, "item_map.csv"))
    cold = set(pd.read_csv(os.path.join(udir, "cold_items.csv"))["item_idx"])
    raw2idx = dict(zip(im["item_raw"].astype(str), im["item_idx"]))
    col2idx = np.array([0] + [raw2idx[t] for t in id2token[1:]], dtype=np.int64)
    cand = np.array([i not in cold and i > 0 for i in col2idx])
    n_cand = len(im) - len(cold)
    if cand.sum() != n_cand:
        raise ValueError(f"Từ vựng RecBole chỉ chứa {cand.sum()}/{n_cand} ứng viên I \\ I_cold.")
    return col2idx, cand


@torch.no_grad()
def score_bt(model, loader, cand, device):
    """(b, τ) theo p0base.evaluate.bt: b = số ứng viên điểm cao hơn đích, τ = số ứng viên khác đích hòa điểm."""
    model.eval()
    mask = torch.as_tensor(cand, device=device)
    B, T, tgt = [], [], []
    for inter, *_ in loader:
        inter = inter.to(device)
        s = model.full_sort_predict(inter).float()
        t = inter["item_id"]
        if torch.isnan(s).any():
            raise ValueError("Điểm có NaN: b sẽ bị đếm thiếu. Dừng.")
        if not mask[t].all():
            raise ValueError("Đích không thuộc I \\ I_cold.")
        st = s.gather(1, t[:, None])
        s = s.masked_fill(~mask, float("-inf"))
        B.append((s > st).sum(1).cpu()); T.append(((s == st).sum(1) - 1).cpu()); tgt.append(t.cpu())
    return torch.cat(B).numpy(), torch.cat(T).numpy(), torch.cat(tgt).numpy()


def summary(b, t, ks=(10, 20)):
    out = {}
    for K in ks:
        m = metrics_from_bt(b, t, K)
        out[f"HR@{K}"], out[f"MRR@{K}"] = float(m["HR"].mean()), float(m["RR"].mean())
    return out


def run(cfg_path, model, cond, seed, epochs, lr, hidden, reg, curve=False, cpu=False, ks=(10, 20), folds=("valid", "test")):
    """folds = ("valid",) khi tinh chỉnh: không chấm test (D19)."""
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    ds_name = os.path.basename(os.path.normpath(cfg["data_root"]))
    udir = os.path.join(cfg["data_root"], "unified")
    atomic = os.path.join(cfg["out_dir"], "atomic")
    dataset = f"{ds_name}_{cond}"
    rows = {f: np.loadtxt(os.path.join(atomic, dataset, f"rows_{f}.txt"), dtype=np.int64, ndmin=1) for f in ("valid", "test")}
    inst = {f: pd.read_csv(os.path.join(udir, f"instances_{f}.csv"))["target"].to_numpy() for f in ("valid", "test")}

    config = recbole_config(model, dataset, atomic, seed, epochs, lr, hidden, reg, cpu, ks)
    logging.disable(logging.WARNING)
    init_seed(seed, True)
    data = create_dataset(config)
    train, valid, test = data_preparation(config, data)
    col2idx, cand = candidate_map(udir, data.field2id_token["item_id"])
    init_seed(seed, True)
    cls = BERT4RecP0B if model == "BERT4Rec" else get_model(model)
    net = cls(config, train.dataset).to(config["device"])
    trainer = get_trainer(config["MODEL_TYPE"], config["model"])(config, net)

    def evaluate(fold, loader):
        b, t, tg = score_bt(net, loader, cand, config["device"])
        if len(b) != len(rows[fold]) or not np.array_equal(col2idx[tg], inst[fold][rows[fold]]):
            raise ValueError(f"{fold}: dòng .inter không khớp instances_{fold}.csv qua rows_{fold}.txt.")
        return pd.DataFrame(dict(row=rows[fold], b=b, tau=t))

    log, t_train = [], 0.0
    for ep in range(epochs):
        t0 = time.time()
        loss = trainer._train_epoch(train, ep, show_progress=False)
        dt = time.time() - t0
        t_train += dt
        rec = dict(epoch=ep + 1, loss=float(sum(loss) if isinstance(loss, tuple) else loss), sec=round(dt, 1))
        if curve:
            v = evaluate("valid", valid)
            rec.update({f"valid_{k}": x for k, x in summary(v["b"].to_numpy(), v["tau"].to_numpy(), ks).items()})
        log.append(rec)
        print(json.dumps(rec), flush=True)

    t0 = time.time()
    loaders = {f: ld for f, ld in (("valid", valid), ("test", test)) if f in folds}
    res = {f: evaluate(f, ld) for f, ld in loaders.items()}
    t_eval = time.time() - t0
    # Đối chiếu: ở strip, từ vựng RecBole = I \ I_cold nên bộ đánh giá của RecBole phải cho cùng HR/MRR (trừ khi có hòa điểm)
    rb_eval = {f: {k: float(x) for k, x in trainer.evaluate(ld, load_best_model=False, show_progress=False).items()}
               for f, ld in loaders.items()} if cond == "strip" else None
    run_cfg = dict(model=model, cond=cond, seed=seed, epochs=epochs, lr=lr, hidden=hidden, reg=reg, dataset=ds_name,
                   max_len=MAX_LEN, train_batch_size=config["train_batch_size"], eval_batch_size=config["eval_batch_size"],
                   recbole=recbole.__version__, torch=torch.__version__, p0base=P0BASE_VERSION,
                   device=str(config["device"]), folds=list(folds), bert4rec_class="BERT4RecP0B" if model == "BERT4Rec" else None)
    tag = f"{model}_{cond}_s{seed}_e{epochs}_lr{lr}_h{hidden}_r{reg}"
    bt_dir = os.path.join(cfg["out_dir"], "bt")
    os.makedirs(bt_dir, exist_ok=True)
    for f, df in res.items():
        df.to_csv(os.path.join(bt_dir, f"{tag}.{f}.csv"), index=False)
    table = pd.concat([df.assign(fold=f) for f, df in res.items()], ignore_index=True)
    split_cfg = json.load(open(os.path.join(udir, "split_config.json")))
    path, rec = runlog.write(cfg["out_dir"], run_cfg, split_cfg, table)
    rec.update(summary={f: summary(df["b"].to_numpy(), df["tau"].to_numpy(), ks) for f, df in res.items()},
               recbole_eval_strip=rb_eval, n_rows={f: len(df) for f, df in res.items()}, curve=log,
               sec_train=round(t_train, 1), sec_eval=round(t_eval, 1), bt_files=[f"bt/{tag}.{f}.csv" for f in res])
    json.dump(rec, open(path, "w"), indent=1, default=str)
    return path, rec


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--model", choices=MODELS, required=True)
    ap.add_argument("--cond", choices=("strip", "keep", "ref"), required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--epochs", type=int, required=True)
    ap.add_argument("--lr", type=float, required=True)
    ap.add_argument("--hidden", type=int, required=True)
    ap.add_argument("--reg", type=float, required=True)
    ap.add_argument("--curve", action="store_true")
    ap.add_argument("--cpu", action="store_true")
    a = ap.parse_args()
    path, rec = run(a.config, a.model, a.cond, a.seed, a.epochs, a.lr, a.hidden, a.reg, a.curve, a.cpu)
    print(path)
    print(json.dumps(dict(summary=rec["summary"], sec_train=rec["sec_train"], sec_eval=rec["sec_eval"]), indent=1))
