---
name: prep-data
description: Chuẩn bị một tập dữ liệu thật của P0B (diginetica hoặc yoochoose64) từ data_raw/ đến bộ chia, 8 kiểm tra toàn vẹn, fingerprint và bảng K0–K3, rồi ghi kết quả vào RESULTS.md. Dùng khi tạo mới hoặc tạo lại bộ chia.
---

# prep-data <ds>

Làm trong `P0B_MaNguon/code_B`, với `PY=.venv/bin/python`. Mọi tham số lấy từ DECISIONS D01–D11.

1. **Kiểm đầu vào.** sha256 của tệp thô phải khớp `data_raw/README.md`. Nếu lệch: dừng và báo San.
2. **Cấu hình.** Mở `configs/<ds>.json` và kiểm: min_count 5, θ_warm 10, θ_near 2, ρ 0,2, seed 4, K [10, 20], B 10000; có `format`, và có `cats` nếu là Diginetica. Nếu tệp chưa có thì tạo theo đúng các giá trị này.
3. **Riêng yoochoose64.** Chạy `$PY -m p0b.yc_subset` (D04) và kiểm số phiên giữ lại = ⌊9.249.729/64⌋ = 144.527.
4. **Chia.**
   ```
   $PY -m p0b.prepare configs/<ds>.json
   $PY -m p0b.integrity configs/<ds>.json
   ```
   Cả 8 mục phải ĐẠT (lần chạy đầu: Diginetica khoảng 1 phút, Yoochoose 1/64 khoảng 1 phút). Nếu có mục không đạt: dừng, không đi tiếp.
5. **Fingerprint.** Chạy `$PY -m p0b.fingerprint data/<ds>` và đối chiếu với `split_config.json`: `hash_manifest`, `hash_cold`, số phiên mỗi fold.
6. **Kiểm hợp lý.**
   - Tỉ lệ phiên train/valid/test ≈ 80/10/10.
   - Có \|I_cold\| sampled = `(2·|I| + 5) // 10`.
   - Không có sản phẩm mới nào trong train.
7. **Ghi lại.**
   - RESULTS §2: fingerprint, kèm đường dẫn nguồn.
   - RESULTS §3: tỉ lệ K0–K3, lấy từ `runs/B1_prevalence.csv`.
   - STATUS: đánh dấu việc đã xong.

Nếu mô-đun ở bước 3 hoặc 5 chưa tồn tại thì viết nó trước, theo việc tương ứng trong STATUS, kèm kiểm thử trên toy20.
