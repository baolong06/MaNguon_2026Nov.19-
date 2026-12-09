# Đối chiếu P0B với nhóm A, C

Bảng xếp theo thứ tự bàn giao của P0, từ dữ liệu thô đến TS6. Các số của B lấy từ [RESULTS.md](RESULTS.md); nguồn ghi trong từng ô.
Ghi kết quả so sánh vào cột cuối khi nhận bàn giao. Nếu khác thì dừng, ghi vào Nhật ký DECISIONS và báo Tiến.

| TS | Nhóm giao → nhận | Số của B cần so | Cách so | Kết quả |
|---|---|---|---|---|
| Dữ liệu thô | ĐT1 → B | sha256 trong `data_raw/README.md` | So sha256 tệp `train-item-views.csv` và `yoochoose-clicks.dat` | chưa có |
| TS1: dữ liệu sạch | C → A, B | Sau lọc (D05), trước khi xóa I_cold: Diginetica 204.061 phiên, 42.171 sản phẩm, 989.204 click; Yoochoose 1/64: 100.036 phiên, 8.163 sản phẩm, 430.565 click (`split_config.json`, `data/<ds>/unified_rho0/interactions.csv`) | So số đếm. **Kiểm trước** định nghĩa Yoochoose 1/64 (D04, cắt trước khi lọc) và thứ tự lọc rồi mới chia (D05); khác định nghĩa thì không so trực tiếp được | chưa có |
| TS2: bộ chia | C → A, B | `hash_manifest`, `hash_cold`; sha256 trong `fingerprint.json` (§2) | Cùng p0base v1.2.1: so khóa băm (D11a). Mã độc lập: so fingerprint (D11b) | chưa có |
| TS3: bảng K0–K3 | B → A | §3 | A đếm lại tầng trên cùng bộ chia; số phải trùng khớp tuyệt đối | đã có số, chưa giao |
| TS4: cấu hình | A → B | §4 (B tự tinh chỉnh theo D18, D19) | Chỉ để tham khảo. Nếu cấu hình khác nhau thì nêu trong bài, không đổi kết quả của B | chưa có |
| TS5: điểm Q-strip | A → B | HR@20 test, strip, trung bình qua seed: SR-GNN 0,4678 / 0,7323; BERT4Rec 0,4757 / 0,7145 (Diginetica / Yoochoose; §5) | Đối chiếu chéo (D18). Chỉ so trên tình huống có đích ∉ I_cold và K ≠ K3, xếp hạng trên I \ I_cold (D12, D13, D15). Chênh lệch cỡ độ lệch chuẩn giữa các seed là chấp nhận được | chưa có |
| TS6: điểm ρ = 0 | B → A | `runs/<ds>/bt/*_ref_*.test.csv`; HR@20 test: SR-GNN 0,5213 / 0,7431; BERT4Rec 0,4769 / 0,7250 (§5) | A dùng cho ablation AB5. Giao kèm `rows_test.txt` và manifest | đã có số, chưa giao |
