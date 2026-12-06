"""G4 (D18, D20): chạy chính một mô hình trên một tập, mọi seed × điều kiện, với cấu hình và E* đã đóng băng ở
<out_dir>/tune/<model>_selected.json. Số epoch cố định E*, không dừng sớm; chấm (b, τ) cho valid và test.
Thứ tự: seed ngoài, điều kiện trong (strip, keep, ref). Chạy tiếp được: lần chạy đã có trong <model>_runs.csv thì bỏ qua.
Seed lõi {1, 2, 3}; thêm seed 4, 5 cho một ô bằng --seeds 4 5 (D20).
Dùng (trong tmux):  python -m p0b.main configs/<ds>.json --model SRGNN
Đầu ra: <out_dir>/main/<model>_runs.csv (một dòng mỗi lần chạy) và <out_dir>/main/<model>_seedcheck.json
(độ lệch chuẩn mẫu của HR@20 test qua seed, theo ô (mô hình, tập, điều kiện); cờ > 2% tương đối, D20)."""
import argparse, json, os
import pandas as pd
from recbole_adapter import train_eval
from p0b.tune import _other_gpu_users

CONDS = ("strip", "keep", "ref")
SEEDS = (1, 2, 3)
SD_REL_MAX = 0.02


def frozen(out_dir, model):
    sel = json.load(open(os.path.join(out_dir, "tune", f"{model}_selected.json"), encoding="utf-8"))
    if not sel["complete"]:
        raise ValueError(f"{model}: tinh chỉnh chưa đủ 8×{sel['max_epochs']} epoch, chưa đóng băng được.")
    return sel["selected"]


def seedcheck(runs, k=20):
    out = {}
    for cond, g in runs.groupby("cond"):
        hr = g[f"test_HR@{k}"]
        sd = float(hr.std(ddof=1)) if len(hr) > 1 else float("nan")
        out[cond] = dict(seeds=sorted(int(s) for s in g["seed"]), mean=float(hr.mean()), sd=sd,
                         sd_rel=sd / float(hr.mean()), needs_5_seeds=bool(len(hr) < 5 and sd / float(hr.mean()) > SD_REL_MAX))
    return out


def main(cfg_path, model, seeds=SEEDS, conds=CONDS, cpu=False, ks=(10, 20)):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    mdir = os.path.join(cfg["out_dir"], "main")
    os.makedirs(mdir, exist_ok=True)
    rpath = os.path.join(mdir, f"{model}_runs.csv")
    runs = pd.read_csv(rpath) if os.path.exists(rpath) else pd.DataFrame(columns=["seed", "cond"])
    c = frozen(cfg["out_dir"], model)
    k = max(ks)
    for seed in seeds:
        for cond in conds:
            if ((runs["seed"] == seed) & (runs["cond"] == cond)).any():
                print(f"[bỏ qua] {model} {cond} seed {seed}")
                continue
            if not cpu and (busy := _other_gpu_users()):
                print(f"[cảnh báo] GPU đang có tiến trình khác:\n{busy}")
            print(f"[chạy] {model} {cond} seed {seed}: E* {c['E_star']}, lr {c['lr']}, hidden {c['hidden']}, reg {c['reg']}",
                  flush=True)
            path, rec = train_eval.run(cfg_path, model, cond, seed, c["E_star"], c["lr"], c["hidden"], c["reg"],
                                       cpu=cpu, ks=ks)
            s = rec["summary"]
            row = dict(model=model, cond=cond, seed=seed, epochs=c["E_star"], cfg_id=c["cfg_id"],
                       **{f"{f}_{m}": s[f][m] for f in ("valid", "test") for m in (f"HR@{k}", f"MRR@{k}")},
                       n_test=rec["n_rows"]["test"], sec_train=rec["sec_train"], run=os.path.relpath(path, cfg["out_dir"]),
                       bt_test=rec["bt_files"][1])
            runs = pd.concat([runs, pd.DataFrame([row])], ignore_index=True) if len(runs) else pd.DataFrame([row])
            runs.to_csv(rpath, index=False)                    # ghi sau mỗi lần chạy để chạy tiếp được
    chk = dict(model=model, frozen=c, rule=f"sd mẫu (n−1) của test HR@{k} qua seed > {SD_REL_MAX:.0%} trung bình → 5 seed",
               cells=seedcheck(runs, k))
    json.dump(chk, open(os.path.join(mdir, f"{model}_seedcheck.json"), "w"), indent=1, ensure_ascii=False)
    return chk


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--model", choices=("SRGNN", "BERT4Rec", "SASRec"), required=True)
    ap.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    ap.add_argument("--conds", nargs="+", default=list(CONDS), choices=CONDS)
    a = ap.parse_args()
    print(json.dumps(main(a.config, a.model, a.seeds, a.conds), indent=1, ensure_ascii=False))
