"""G3, D19: tinh chỉnh một mô hình trên một tập. Chạy trên Q-strip, seed 1, lưới 8 cấu hình
lr {1e-3, 3e-4} × hidden {64, 128} × điều chuẩn (SR-GNN: weight_decay {1e-5, 1e-4}; BERT4Rec/SASRec: dropout {0.2, 0.5}).
Mỗi cấu hình huấn luyện đủ 50 epoch, không dừng sớm, và chấm valid sau mỗi epoch. Không chấm test.
Chọn cặp (cấu hình, epoch) có HR@20 valid cao nhất. Nếu hòa: MRR@20 cao hơn, rồi epoch nhỏ hơn, rồi thứ tự trong lưới.
Kết quả: cấu hình đóng băng và E*.
Chạy tiếp được: cấu hình nào đã có đủ số epoch trong <out_dir>/tune/<model>_curves.csv thì bỏ qua.
Dùng (trong tmux):  python -m p0b.tune configs/<ds>.json --model SRGNN
Đầu ra: <out_dir>/tune/<model>_curves.csv, <out_dir>/tune/<model>_selected.json (cùng run_*.json của từng cấu hình)."""
import argparse, itertools, json, os, subprocess
import pandas as pd
from recbole_adapter import train_eval

LR, HIDDEN = (1e-3, 3e-4), (64, 128)
REG = {"SRGNN": (1e-5, 1e-4), "BERT4Rec": (0.2, 0.5), "SASRec": (0.2, 0.5)}
MAX_EPOCHS = 50


def grid(model):
    return [dict(cfg_id=i, lr=lr, hidden=h, reg=r) for i, (lr, h, r) in enumerate(itertools.product(LR, HIDDEN, REG[model]))]


def select(curves, k=20):
    """Chọn (cấu hình, epoch) theo HR@k valid; hòa thì MRR@k cao hơn, rồi epoch nhỏ hơn, rồi cfg_id nhỏ hơn."""
    c = curves.sort_values([f"valid_HR@{k}", f"valid_MRR@{k}", "epoch", "cfg_id"],
                           ascending=[False, False, True, True], kind="mergesort")
    return c.iloc[0]


def _other_gpu_users():
    try:
        out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return "\n".join(l for l in out.splitlines() if l.split(",")[0].strip() != str(os.getpid()))


def tune(cfg_path, model, max_epochs=MAX_EPOCHS, cpu=False, ks=(10, 20)):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    tdir = os.path.join(cfg["out_dir"], "tune")
    os.makedirs(tdir, exist_ok=True)
    cpath = os.path.join(tdir, f"{model}_curves.csv")
    curves = pd.read_csv(cpath) if os.path.exists(cpath) else pd.DataFrame()
    g = grid(model)
    for c in g:
        done = curves[(curves["cfg_id"] == c["cfg_id"])] if len(curves) else curves
        if len(done) >= max_epochs:
            print(f"[bỏ qua] cfg {c['cfg_id']} đã đủ {max_epochs} epoch")
            continue
        if not cpu and (busy := _other_gpu_users()):
            print(f"[cảnh báo] GPU đang có tiến trình khác:\n{busy}")
        print(f"[chạy] {model} cfg {c['cfg_id']}: lr {c['lr']}, hidden {c['hidden']}, reg {c['reg']}", flush=True)
        path, rec = train_eval.run(cfg_path, model, "strip", 1, max_epochs, c["lr"], c["hidden"], c["reg"],
                                   curve=True, cpu=cpu, ks=ks, folds=("valid",))
        new = pd.DataFrame(rec["curve"]).assign(**c, run=os.path.relpath(path, cfg["out_dir"]))
        curves = pd.concat([curves[curves["cfg_id"] != c["cfg_id"]] if len(curves) else curves, new], ignore_index=True)
        curves.to_csv(cpath, index=False)                       # ghi sau mỗi cấu hình để chạy tiếp được
    k = max(ks)
    best = select(curves, k)
    complete = all((curves["cfg_id"] == c["cfg_id"]).sum() >= max_epochs for c in g)
    out = dict(model=model, dataset=os.path.basename(os.path.normpath(cfg["data_root"])), complete=complete,
               rule=f"max valid HR@{k}; hòa: MRR@{k}, epoch nhỏ, cfg_id nhỏ", cond="strip", seed=1, max_epochs=max_epochs,
               grid=g, selected=dict(cfg_id=int(best["cfg_id"]), lr=float(best["lr"]), hidden=int(best["hidden"]),
                                     reg=float(best["reg"]), E_star=int(best["epoch"])),
               valid={f"HR@{k}": float(best[f"valid_HR@{k}"]), f"MRR@{k}": float(best[f"valid_MRR@{k}"])},
               run=best["run"], sec_train_total=float(curves["sec"].sum()))
    json.dump(out, open(os.path.join(tdir, f"{model}_selected.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--model", choices=tuple(REG), required=True)
    ap.add_argument("--max-epochs", type=int, default=MAX_EPOCHS)
    a = ap.parse_args()
    print(json.dumps(tune(a.config, a.model, a.max_epochs), indent=1, ensure_ascii=False))
