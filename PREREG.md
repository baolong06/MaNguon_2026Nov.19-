# Đăng ký trước — Bài B (P0B), cụm P0

Theo D28. Văn bản này cập nhật mục 7 của file 06 (bản nháp 19/11/2026) theo D01–D32.

- **Người ký:** San, được NCS Tiến ủy quyền ngày 04/12/2026.
- **Ngày ký:** 06/12/2026, trước mọi lần chạy chính (G4).
- **Mốc thời gian:** commit git chứa tệp này. Chưa có số liệu test nào được chấm trước thời điểm đó.

1. **Dữ liệu và cách chia** (D01–D11).
   - Tập chính: Diginetica. Tập phụ: Yoochoose 1/64 (D04).
   - Lọc lặp: sản phẩm có ≥ 5 lượt, phiên có ≥ 2 click.
   - Chia theo thời gian 80/10/10, tính theo phiên.
   - ρ = 0,2, rút I_cold bằng `default_rng(4)`. Tham chiếu ρ = 0 dùng cùng manifest. Dùng p0base v1.2.1.
   - Khóa băm (từ `runs/<ds>/fingerprint.json`):
     - Diginetica: manifest `d765a453aaea648c`, cold `731d1a9a52d45e39`.
     - Yoochoose 1/64: manifest `4bfa2f73570e6d5a`, cold `7da2e5455b0dcbbf`.
2. **Mô hình** (D17–D20, D31, D32).
   - SR-GNN và BERT4Rec trên RecBole 1.2.1. BERT4Rec dùng lớp `BERT4RecP0B` (D31). `MAX_ITEM_LIST_LENGTH` = 50, giữ 50 sản phẩm cuối.
   - Cấu hình và E* lấy từ tinh chỉnh D19 trên valid của Q-strip với seed 1. Đã đóng băng, không tinh chỉnh riêng theo điều kiện:

     | Mô hình × tập | lr | hidden | Điều chuẩn | E* |
     |---|---|---|---|---|
     | SR-GNN × Diginetica | 3e-4 | 128 | l2 1e-4 | 11 |
     | BERT4Rec × Diginetica | 3e-4 | 128 | dropout 0,2 | 22 |
     | SR-GNN × Yoochoose 1/64 | 1e-3 | 128 | l2 1e-5 | 9 |
     | BERT4Rec × Yoochoose 1/64 | 3e-4 | 128 | dropout 0,2 | 48 |

   - Mọi điều kiện và mọi seed đều chạy đúng E* epoch, không dừng sớm, dùng fp32 và `reproducibility: True`.
   - Có 36 lần chạy: 2 mô hình × 2 tập × seed {1, 2, 3} × 3 điều kiện (Q-strip, Q-keep, ref).
3. **Tập tình huống** (D12–D14).
   - Gồm các tình huống test có đích ∉ I_cold: Diginetica 61.471, Yoochoose 1/64 30.164.
   - Tầng K0–K3 do dữ liệu quyết định.
   - Ở K3, Q-strip cho tiền tố rỗng nên ghi N/A.
4. **Chỉ số** (D15, D16).
   - Xếp hạng toàn bộ trên I \ I_cold; điểm hòa tính theo kỳ vọng từ cặp (b, τ).
   - Chỉ số chính: HR@20. Chỉ số phụ: MRR@20. Báo thêm @10.
5. **Ước lượng** (D21).
   - Trước hết, lấy trung bình φ của từng tình huống qua các seed.
   - Sau đó tính d = φ_q − φ_ref, D_k = trung bình của d trên tầng k, và Δ_k = D_k − D_K0.
   - Q-strip là điều kiện chính.
6. **Giả thuyết** (D23, D24).
   - **H1:** Δ_K1 < 0 và Δ_K2 < 0, cho từng cặp (mô hình, tập).
   - **H2:** với SR-GNN, Δ_K2 − Δ_K1 < 0, trên mỗi tập.
   - **H3 (khám phá):** Δ_K2 của SR-GNN khác Δ_K2 của BERT4Rec.
   - **H4:**
     - (a) Gap warm − (long-tail ∪ near-cold) trên K0–K2 có cùng dấu dưới Q-strip và Q-keep.
     - (b) Trung bình (φ_strip − φ_keep) trên K1 ∪ K2 tương đương 0 trong biên ±0,01.
7. **Kiểm định và quy tắc quyết định** (D22, D23).
   - Đơn vị lấy mẫu lại là phiên. Seed 0, B = 10.000. Cài đặt theo `p0b/did.py` và `p0b/stats_b.py` tại commit ký.
   - CI 95%: bootstrap phân vị.
   - Giá trị p hai phía:
     - Δ_k và Δ_K2 − Δ_K1 so sánh hai tập tình huống khác nhau, nên dùng p bootstrap.
     - Hiệu ghép cặp trên cùng tình huống (D_k, strip − keep) dùng phép đổi dấu.
   - Họ khẳng định gồm 10 phép: 8 phép của H1 và 2 phép của H2. Hiệu chỉnh Holm với α = 0,05.
   - Một phép được ủng hộ khi ước lượng < 0 và p sau Holm < 0,05.
   - H4 được ủng hộ khi:
     - (a) hai gap cùng dấu và CI 95% của cả hai gap đều không chứa 0;
     - (b) CI 90% (TOST) nằm trọn trong (−0,01; 0,01).
8. **Ổn định và seed** (D20).
   - Ô là bộ (mô hình, tập, điều kiện).
   - Nếu độ lệch chuẩn mẫu (n − 1) của HR@20 trên test qua 3 seed lớn hơn 2% trung bình, thì chạy 5 seed cho ô đó trước khi kết luận. Không nới ngưỡng.
9. **Khám phá, không dùng để khẳng định** (D25): H3, RQ-B4, Q-keep trong H1–H2, ablation A1–A6, SASRec, phép thử giả trên K0.
10. **Sai lệch:** mọi thay đổi sau khi ký được ghi vào mục "Deviations from pre-registration" của bài, kèm lý do và kết quả theo cả hai cách.
