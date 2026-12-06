---
name: gpu-run
description: Chạy một lần huấn luyện/chấm điểm RecBole của P0B (tinh chỉnh, chạy thử hoặc chạy chính; SR-GNN, BERT4Rec hoặc SASRec; điều kiện strip/keep/ref) trên GPU dùng chung, rồi kiểm đầu ra và ghi vào RESULTS.md. Dùng cho mọi job GPU.
---

# gpu-run <model> <ds> <cond> <seed> [tune|smoke|main]

## Trước khi chạy
1. **Điều kiện tiên quyết theo loại chạy:**
   - `main`: RESULTS §4 đã có cấu hình chọn và E*; đăng ký trước đã ký (D28).
   - `tune`: chỉ dùng điều kiện strip và seed 1 (D19).
2. **Dữ liệu:** `data/<ds>` có `hash_manifest` khớp RESULTS §2. Tệp nguyên tử của `<cond>` đã sinh lại từ chính bộ chia đó.
3. **GPU:** chạy `nvidia-smi`. Nếu tài khoản `vantien` đang chiếm GPU: không chạy chồng; báo San kèm số bộ nhớ đang dùng.
4. **Cấu hình:** fp32, `reproducibility: True`, số epoch cố định = E* (`main`). Không đổi bất kỳ siêu tham số nào theo điều kiện.

## Chạy
```
mkdir -p P0B_MaNguon/code_B/runs/logs
tmux new -d -s p0b_<ds>_<model>_<loại> 'cd P0B_MaNguon/code_B && <lệnh chạy> 2>&1 | tee -a runs/logs/<ds>_<model>_<loại>.log'
```
Lệnh chạy (với `PY=.venv/bin/python`):
- `tune`: `$PY -W ignore -m p0b.tune configs/<ds>.json --model <model>`. Gồm 8 cấu hình × 50 epoch; nếu bị ngắt, chạy lại đúng lệnh này thì nó tiếp tục từ cấu hình chưa xong.
- `smoke`: `$PY -W ignore -m recbole_adapter.train_eval configs/<ds>.json --model <model> --cond strip --epochs 1 --lr 1e-3 --hidden 64 --reg <1e-5 cho SRGNN | 0.2>`.
- `main`: `$PY -W ignore -m p0b.main configs/<ds>.json --model <model>`. Lấy cấu hình và E* từ `runs/<ds>/tune/<model>_selected.json`, chạy seed {1, 2, 3} × strip/keep/ref; bị ngắt thì chạy lại đúng lệnh. Thêm seed theo D20: `--seeds 4 5 --conds <cond>`.

## Sau khi chạy
1. Có tệp `runs/<ds>/run_<config_hash>_<result_hash>.json` (với `tune`: mỗi cấu hình một tệp) chứa khóa băm dữ liệu. Với strip: `recbole_eval_strip` phải khớp `summary` tới khoảng 1e-4.
2. Tệp (b, τ) có đúng số dòng bằng số tình huống valid/test có đích cũ. Với strip: không có mã mới nào trong từ vựng. Với keep: có đủ mã mới (R6).
3. Ghi một dòng vào RESULTS §5 (gồm thời gian GPU). Nếu là `tune`: cập nhật RESULTS §4. Nếu là `main`: xem `runs/<ds>/main/<model>_seedcheck.json` (D20). Đánh dấu tiến độ trong STATUS.
4. Lần chạy lỗi: không xóa log. Ghi nguyên nhân vào dòng "Ghi chú" rồi chạy lại.
