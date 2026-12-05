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
tmux new -d -s p0b_<ds>_<model>_<cond>_s<seed> 'cd P0B_MaNguon/code_B && <lệnh chạy> 2>&1 | tee runs/logs/<ds>_<model>_<cond>_s<seed>.log'
```
- Lệnh chạy: script chấm điểm RecBole, theo khung `score_recbole` ở file 07.
- `smoke`: 1 epoch. Ghi thời gian mỗi epoch để ước lượng tổng thời gian của G4.

## Sau khi chạy
1. Có đúng một tệp `runs/run_<config_hash>_<result_hash>.json`, ghi khóa băm dữ liệu, tầng và tệp nguyên tử (R7).
2. Tệp (b, τ) có đúng số dòng bằng số tình huống valid/test có đích cũ. Với strip: không có mã mới nào trong từ vựng. Với keep: có đủ mã mới (R6).
3. Ghi một dòng vào RESULTS §5 (gồm thời gian GPU). Nếu là `tune`: cập nhật RESULTS §4. Đánh dấu tiến độ trong STATUS.
4. Lần chạy lỗi: không xóa log. Ghi nguyên nhân vào dòng "Ghi chú" rồi chạy lại.
