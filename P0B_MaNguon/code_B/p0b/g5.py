"""G5 (D21–D25): phân tích hiệu-của-hiệu từ (b, τ) test của G4.
- φ từng tình huống tính từ bt/*.test.csv (hòa theo kỳ vọng), trung bình qua mọi seed của từng điều kiện (D21).
  Strip không chấm K3 (tiền tố rỗng) → N/A. Chỉ dùng tình huống đích không cold (D12).
- Khẳng định (D23): 10 phép trên HR@20 dưới Q-strip, hiệu chỉnh Holm: H1 = Δ_K1, Δ_K2 × 2 mô hình × 2 tập; H2 = Δ_K2 − Δ_K1
  (SR-GNN) × 2 tập. Được ủng hộ khi ước lượng < 0 và p sau Holm < 0,05.
- H4 (D24): gap warm − (long-tail ∪ near-cold) trên K0–K2 dưới strip và keep; TOST strip − keep trên K1 ∪ K2, ε = 0,01.
- Khám phá (D25): Q-keep, MRR@20, @10, H3, phép thử giả trên K0, RQ-B4 (khoảng cách), ablation, và độ nhạy bỏ seed
  (Nhật ký 06/12: SR-GNN strip Diginetica bỏ seed 2).
Dùng:  python -m p0b.g5 configs/diginetica.json configs/yoochoose64.json [--B 10000]
Mô hình mở rộng (D17, khám phá; Nhật ký 07/12 (5)):  ... --models SASRec --out runs/g5_sasrec
  → không có họ khẳng định (thay bằng h2.csv: Δ_K2 − Δ_K1 dưới strip, keep); H3 thay bằng so Δ_k với SR-GNN và BERT4Rec. runs/g5/ (đã khóa) không bị đụng.
Đầu ra trong runs/g5/: did.csv, confirmatory.csv, h4.csv, h3.csv, placebo.csv, distance.csv, standardized.csv (Δ*_k kèm CI),
sensitivity.csv, ablation.json, inputs_sha256.txt, run_*.json (mỗi tập một bản, D27)."""
import argparse, glob, hashlib, json, os, time
import numpy as np
import pandas as pd
from p0base import runlog
from p0base.evaluate import metrics_from_bt
from p0base.stats import holm
from . import did
from .stats_b import boot_diff
from .strata import COLD_TARGET

MODELS = ("SRGNN", "BERT4Rec")
CONDS = ("strip", "keep", "ref")
PRIMARY = "HR@20"
SENSITIVITY = {("diginetica", "SRGNN", "strip"): (2,)}      # Nhật ký 06/12/2026: khám phá, bỏ các seed này


def phi_wide(out_dir, model, metric, drop=None):
    """Bảng rộng W: mỗi tình huống đích không cold một dòng; cột strip/keep/ref = φ trung bình qua seed (D21).
    drop: {cond: (seed, ...)} bỏ seed (chỉ cho độ nhạy)."""
    name, K = metric.split("@")
    S = pd.read_csv(os.path.join(out_dir, "instances_strata_test.csv"))
    S = S[S["K"] != COLD_TARGET].set_index("row")
    runs = pd.read_csv(os.path.join(out_dir, "main", f"{model}_runs.csv"))
    W = S[["session_idx", "K", "target", "target_group", "len_bucket", "dist_bucket"]].copy()
    seeds = {}
    for cond in CONDS:
        r = runs[(runs["cond"] == cond) & ~runs["seed"].isin((drop or {}).get(cond, ()))]
        vals = []
        for f in r["bt_test"]:
            bt = pd.read_csv(os.path.join(out_dir, f)).set_index("row")
            phi = pd.Series(metrics_from_bt(bt["b"].to_numpy(), bt["tau"].to_numpy(), int(K))[{"MRR": "RR"}.get(name, name)],
                            index=bt.index)
            vals.append(phi.reindex(W.index))
        x = pd.concat(vals, axis=1).mean(axis=1, skipna=False)
        missing = W.index[x.isna()]
        expect = W.index[W["K"] == "K3"] if cond == "strip" else W.index[:0]
        if not missing.equals(expect):
            raise ValueError(f"{model} {cond}: tình huống thiếu điểm không khớp {'K3' if cond == 'strip' else 'rỗng'}.")
        W[cond] = x
        seeds[cond] = sorted(int(s) for s in r["seed"])
    return W.reset_index(), seeds


def analyze(W, B, seed, eps, full=True):
    """Bảng did cho strip, keep; với full: H2, strip − keep (TOST), gap, phép thử giả, khoảng cách, ablation."""
    out = dict(did=pd.concat([did.did(W, c, B=B, seed=seed) for c in ("strip", "keep")], ignore_index=True),
               h2={c: did.delta_k2_minus_k1(W, c, B=B, seed=seed) for c in ("strip", "keep")})
    if full:
        out.update(strip_minus_keep=did.strip_minus_keep(W, eps=eps, B=B, seed=seed),
                   gap={c: did.gap(W, c, B=B, seed=seed) for c in CONDS},
                   placebo=pd.concat([did.placebo_k0(W, "strip", by, B=B, seed=seed) for by in ("target_group", "len_bucket")],
                                     ignore_index=True),
                   placebo_contrast=did.placebo_contrast(W, "strip", "target_group", "warm", "long-tail", B=B, seed=seed),
                   distance=did.by_distance(W, "strip", B=B, seed=seed),
                   standardized_ci=pd.concat([did.delta_standardized_ci(W, c, B=B, seed=seed) for c in ("strip", "keep")],
                                             ignore_index=True),
                   ablation=dict(single=did.single_numbers(W), raw=did.raw_strata_diff(W, "strip"),
                                 standardized={c: did.delta_standardized(W, c) for c in ("strip", "keep")}))
    return out


def confirmatory(res, alpha=0.05):
    """10 phép của D23 trên HR@20 dưới Q-strip; p H1 là p bootstrap của Δ_k, p H2 là p bootstrap của Δ_K2 − Δ_K1."""
    rows = []
    for (ds, model), a in res.items():
        t = a[PRIMARY]["did"]
        for k in ("K1", "K2"):
            r = t[(t["cond"] == "strip") & (t["K"] == k)].iloc[0]
            rows.append(dict(hyp="H1", dataset=ds, model=model, quantity=f"Delta_{k}", estimate=r["Delta"], lo95=r["Delta_lo"],
                             hi95=r["Delta_hi"], p=r["Delta_p"]))
        if model == "SRGNN":
            h = a[PRIMARY]["h2"]["strip"]
            rows.append(dict(hyp="H2", dataset=ds, model=model, quantity="Delta_K2-Delta_K1", estimate=h["delta"],
                             lo95=h["lo"], hi95=h["hi"], p=h["p"]))
    c = pd.DataFrame(rows)
    if len(c) != 5 * c["dataset"].nunique():                 # 2 tập → 10 phép (D23)
        raise ValueError(f"Họ khẳng định thiếu phép: có {len(c)}.")
    c["p_holm"] = holm(c["p"].to_numpy())
    c["supported"] = (c["estimate"] < 0) & (c["p_holm"] < alpha)
    return c


def run(cfg_paths, B=None, od=None, models=MODELS):
    t0 = time.time()
    cfgs = [json.load(open(p, encoding="utf-8")) for p in cfg_paths]
    B = B or cfgs[0]["B"]
    seed, eps = cfgs[0]["boot_seed"], cfgs[0]["eps"]
    res, Ws, seeds_used, sens = {}, {}, {}, []
    for cfg in cfgs:
        ds = os.path.basename(os.path.normpath(cfg["data_root"]))
        for model in models:
            res[ds, model] = {}
            for metric in ("HR@20", "MRR@20", "HR@10", "MRR@10"):
                W, seeds = phi_wide(cfg["out_dir"], model, metric)
                res[ds, model][metric] = analyze(W, B, seed, eps, full=metric.endswith("@20"))
                if metric == PRIMARY:
                    Ws[ds, model], seeds_used[f"{ds}/{model}"] = W, seeds
                print(f"[xong] {ds} {model} {metric} ({time.time() - t0:.0f} s)", flush=True)
            for (sds, smodel, scond), drop in SENSITIVITY.items():
                if (sds, smodel) == (ds, model):
                    W, seeds = phi_wide(cfg["out_dir"], model, PRIMARY, drop={scond: drop})
                    a = analyze(W, B, seed, eps, full=False)
                    t = a["did"][a["did"]["cond"] == scond]
                    for k in ("K1", "K2"):
                        r = t[t["K"] == k].iloc[0]
                        sens.append(dict(dataset=ds, model=model, cond=scond, seeds=str(seeds[scond]), quantity=f"Delta_{k}",
                                         estimate=r["Delta"], lo95=r["Delta_lo"], hi95=r["Delta_hi"], p=r["Delta_p"]))
                    h = a["h2"][scond]
                    sens.append(dict(dataset=ds, model=model, cond=scond, seeds=str(seeds[scond]), quantity="Delta_K2-Delta_K1",
                                     estimate=h["delta"], lo95=h["lo"], hi95=h["hi"], p=h["p"]))
    od = od or os.path.join(os.path.dirname(os.path.normpath(cfgs[0]["out_dir"])), "g5")
    os.makedirs(od, exist_ok=True)
    tabs = dict(
        did=pd.concat([a[m]["did"].assign(dataset=ds, model=mo, metric=m) for (ds, mo), a in res.items() for m in a],
                      ignore_index=True),
        h4=pd.DataFrame([dict(dataset=ds, model=mo, metric=m, **{f"gap_{c}": a[m]["gap"][c]["delta"] for c in CONDS},
                              **{f"gap_{c}_{q}": a[m]["gap"][c][q] for c in ("strip", "keep") for q in ("lo", "hi")},
                              gap_same_sign=bool(np.sign(a[m]["gap"]["strip"]["delta"]) == np.sign(a[m]["gap"]["keep"]["delta"])),
                              gap_ci_excl_0=bool(all(a[m]["gap"][c]["lo"] > 0 or a[m]["gap"][c]["hi"] < 0 for c in ("strip", "keep"))),
                              smk=a[m]["strip_minus_keep"]["delta"], smk_lo95=a[m]["strip_minus_keep"]["lo"],
                              smk_hi95=a[m]["strip_minus_keep"]["hi"], smk_p=a[m]["strip_minus_keep"]["p"],
                              tost_lo90=a[m]["strip_minus_keep"]["tost_lo"], tost_hi90=a[m]["strip_minus_keep"]["tost_hi"],
                              equivalent=a[m]["strip_minus_keep"]["equivalent"], n_K1K2=a[m]["strip_minus_keep"]["n"],
                              h2_keep=a[m]["h2"]["keep"]["delta"], h2_keep_lo=a[m]["h2"]["keep"]["lo"],
                              h2_keep_hi=a[m]["h2"]["keep"]["hi"])
                         for (ds, mo), a in res.items() for m in ("HR@20", "MRR@20")]),
        placebo=pd.concat([a[PRIMARY]["placebo"].assign(dataset=ds, model=mo) for (ds, mo), a in res.items()], ignore_index=True),
        distance=pd.concat([a[PRIMARY]["distance"].assign(dataset=ds, model=mo) for (ds, mo), a in res.items()], ignore_index=True),
        standardized=pd.concat([a[m]["standardized_ci"].assign(dataset=ds, model=mo, metric=m) for (ds, mo), a in res.items()
                                for m in ("HR@20", "MRR@20")], ignore_index=True),
        sensitivity=pd.DataFrame(sens))
    if tuple(models) == MODELS:                              # họ khẳng định D23 chỉ cho hai mô hình lõi
        tabs["confirmatory"] = confirmatory(res)
    else:                                                    # mô hình mở rộng: Δ_K2 − Δ_K1 (dạng H2), khám phá
        tabs["h2"] = pd.DataFrame([dict(dataset=ds, model=mo, metric=m, cond=c, **{q: a[m]["h2"][c][q] for q in ("delta", "lo", "hi", "p")})
                                   for (ds, mo), a in res.items() for m in ("HR@20", "MRR@20") for c in ("strip", "keep")])
    tabs["h4"]["H4_supported"] = tabs["h4"]["gap_same_sign"] & tabs["h4"]["gap_ci_excl_0"] & tabs["h4"]["equivalent"].astype(bool)
    h3 = []
    pairs = [MODELS] if tuple(models) == MODELS else [(m, o) for m in models for o in MODELS if o != m]
    for cfg in cfgs:                                         # H3 (khám phá): Δ_k(a) − Δ_k(b), ghép cặp trên tình huống
        ds = os.path.basename(os.path.normpath(cfg["data_root"]))
        for a_, b_ in pairs:
            A, Bm = (Ws[ds, m] if (ds, m) in Ws else phi_wide(cfg["out_dir"], m, PRIMARY)[0] for m in (a_, b_))
            if not A["row"].equals(Bm["row"]):
                raise ValueError("H3: hai mô hình không cùng tập tình huống.")
            for cond in ("strip", "keep"):
                x = (A[cond] - A["ref"]) - (Bm[cond] - Bm["ref"])
                ok = x.notna().to_numpy(); K = A["K"].to_numpy()
                for k in ("K1", "K2"):
                    r = boot_diff(np.where(ok, x, 0.0), (K == k) & ok, (K == "K0") & ok, A["session_idx"].to_numpy(), B=B, seed=seed)
                    h3.append(dict(dataset=ds, cond=cond, quantity=f"Delta_{k}({a_})-Delta_{k}({b_})", estimate=r["delta"],
                                   lo95=r["lo"], hi95=r["hi"], p=r["p"]))
    tabs["h3"] = pd.DataFrame(h3)
    for n, t in tabs.items():
        if t.empty:                                          # vd. sensitivity khi không có mô hình nào trong SENSITIVITY
            continue
        t.to_csv(os.path.join(od, f"{n}.csv"), index=False)
    abl = {f"{ds}/{mo}": dict(ablation=a[PRIMARY]["ablation"], placebo_contrast_warm_minus_longtail=a[PRIMARY]["placebo_contrast"])
           for (ds, mo), a in res.items()}
    json.dump(abl, open(os.path.join(od, "ablation.json"), "w"), indent=1, default=float)
    inputs = []                                              # D27/R7: khóa băm tầng, tệp nguyên tử, bt test
    for cfg in cfgs:
        o = cfg["out_dir"]
        inputs += [os.path.join(o, "instances_strata_test.csv")] + sorted(glob.glob(os.path.join(o, "atomic", "*", "*.inter")))
        inputs += sorted(glob.glob(os.path.join(o, "atomic", "*", "rows_test.txt")))
        for model in dict.fromkeys(m for pr in pairs for m in pr):
            rp = os.path.join(o, "main", f"{model}_runs.csv")         # bảng chọn seed và tệp bt
            inputs += [rp] + [os.path.join(o, f) for f in pd.read_csv(rp)["bt_test"]]
    lines = [f"{hashlib.sha256(open(f, 'rb').read()).hexdigest()}  {f}" for f in inputs]
    open(os.path.join(od, "inputs_sha256.txt"), "w").write("\n".join(lines) + "\n")
    run_cfg = dict(step="G5", inputs_sha256=hashlib.sha256("\n".join(lines).encode()).hexdigest(), n_inputs=len(lines), B=B, boot_seed=seed, eps=eps, metric_primary=PRIMARY, models=list(models), seeds=seeds_used,
                   sensitivity={"/".join(k): v for k, v in SENSITIVITY.items()}, sec=round(time.time() - t0, 1))
    paths = []
    for cfg in cfgs:
        ds = os.path.basename(os.path.normpath(cfg["data_root"]))
        split = json.load(open(os.path.join(cfg["data_root"], "unified", "split_config.json")))
        paths.append(runlog.write(od, dict(run_cfg, dataset=ds), split, tabs["did"][tabs["did"]["dataset"] == ds])[0])
    return tabs, paths


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("configs", nargs="+")
    ap.add_argument("--B", type=int, default=None)
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=("SRGNN", "BERT4Rec", "SASRec"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    tabs, paths = run(a.configs, a.B, a.out, tuple(a.models))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(tabs["confirmatory"].to_string(index=False) if "confirmatory" in tabs else "(khám phá: không có họ khẳng định)")
    print(tabs["h4"].to_string(index=False))
    print("\n".join(paths))
