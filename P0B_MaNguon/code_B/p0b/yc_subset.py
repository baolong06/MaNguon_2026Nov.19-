"""D04 — Yoochoose 1/64: giữ ⌊N/64⌋ phiên mới nhất theo (start_ts, session_id) trên TOÀN BỘ yoochoose-clicks.dat, trước khi lọc.
Ghi các dòng gốc (không đổi nội dung, giữ thứ tự dòng) ra tệp mới; in số liệu để đối chiếu.
Dùng: python -m p0b.yc_subset <yoochoose-clicks.dat> <out.dat> [frac_den=64]"""
import hashlib, json, sys
import pandas as pd


def subset(raw_path, out_path, den=64):
    df = pd.read_csv(raw_path, header=None, names=["session_raw", "timestamp", "item_raw", "cat_raw"],
                     dtype={"session_raw": "int64", "timestamp": "string", "item_raw": "int64", "cat_raw": "string"})
    ts = pd.to_datetime(df["timestamp"], utc=True, format="ISO8601")
    start = ts.groupby(df["session_raw"]).min().rename("start_ts").reset_index()
    start = start.sort_values(["start_ts", "session_raw"], kind="mergesort")
    n_all = len(start)
    keep = set(start["session_raw"].iloc[n_all - n_all // den:])
    out = df[df["session_raw"].isin(keep)]
    out.to_csv(out_path, header=False, index=False)
    info = dict(n_sessions_all=n_all, den=den, n_sessions_kept=len(keep), n_clicks_kept=len(out),
                n_items_kept=int(out["item_raw"].nunique()), cutoff_start_ts=str(start["start_ts"].iloc[n_all - n_all // den]),
                last_ts=str(ts[out.index].max()), sha256=hashlib.sha256(open(out_path, "rb").read()).hexdigest())
    json.dump(info, open(out_path + ".json", "w"), indent=1)
    return info


if __name__ == "__main__":
    print(json.dumps(subset(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 64), indent=1))
