"""D11(b) — dấu vân tay bộ chia theo ID GỐC, tái tạo được bằng mã độc lập (không phụ thuộc p0base, dtype, CRLF/LF).
Đặc tả: mỗi danh sách là các dòng văn bản UTF-8, sắp tăng dần, nối bằng "\\n" và kết thúc bằng "\\n"; băm sha256 (hex).
  items    : "<item_raw>"                  — mọi item sau lọc
  sessions : "<session_raw>,<fold>"         — fold ∈ {train, train_dropped, valid, test}; sắp theo session_raw (số)
  cold     : "<item_raw>,<origin>"          — origin ∈ {sampled, natural, cascade}; sắp theo item_raw (số)
Kèm các số đếm: phiên mỗi fold, |I|, |I_cold| theo nguồn, số tình huống test, số tình huống test có đích cũ.
Dùng: python -m p0b.fingerprint configs/<ds>.json   → in và ghi <out_dir>/fingerprint.json"""
import hashlib, json, os, sys
import pandas as pd


def _sha(lines):
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def fingerprint(udir):
    im = pd.read_csv(os.path.join(udir, "item_map.csv"))[["item_idx", "item_raw"]]
    sm = pd.read_csv(os.path.join(udir, "session_map.csv"))[["session_idx", "session_raw"]]
    man = pd.read_csv(os.path.join(udir, "split_manifest.csv")).merge(sm, on="session_idx")
    cold = pd.read_csv(os.path.join(udir, "cold_items.csv")).merge(im, on="item_idx")
    test = pd.read_csv(os.path.join(udir, "instances_test.csv"))
    raw = dict(zip(im["item_idx"], im["item_raw"]))
    man = man.sort_values("session_raw", kind="mergesort")
    cold = cold.sort_values("item_raw", kind="mergesort")
    return dict(
        n_sessions_by_fold={k: int(v) for k, v in man["fold"].value_counts().sort_index().items()},
        n_items=int(len(im)),
        n_cold_by_origin={k: int(v) for k, v in cold["origin"].value_counts().sort_index().items()},
        n_test_instances=int(len(test)),
        n_test_old_target=int((~test["target"].isin(set(cold["item_idx"]))).sum()),
        sha_items=_sha([str(x) for x in sorted(raw.values())]),
        sha_sessions=_sha([f"{s},{f}" for s, f in zip(man["session_raw"], man["fold"])]),
        sha_cold=_sha([f"{i},{o}" for i, o in zip(cold["item_raw"], cold["origin"])]),
    )


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    fp = fingerprint(os.path.join(cfg["data_root"], "unified"))
    os.makedirs(cfg["out_dir"], exist_ok=True)
    json.dump(fp, open(os.path.join(cfg["out_dir"], "fingerprint.json"), "w"), indent=1)
    print(json.dumps(fp, indent=1))
