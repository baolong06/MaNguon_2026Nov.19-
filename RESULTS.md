# RESULTS — P0B

Mọi số trong tệp này đều chép từ một tệp trong `P0B_MaNguon/code_B/runs/`, kèm đường dẫn. Ô chưa có số thì để `—`. Mục 1 chỉ điền sau khi đã ký đăng ký trước (D28).

## 1. Kết quả chính
HR@20 dưới Q-strip, giá trị kèm [CI 95%], p sau Holm.

| Mô hình × tập | Δ_K1 | Δ_K2 | Δ_K2 − Δ_K1 (H2) | Kết luận H1/H2 | Nguồn |
|---|---|---|---|---|---|
| SR-GNN × Diginetica | — | — | — | — | — |
| BERT4Rec × Diginetica | — | — | — | — | — |
| SR-GNN × Yoochoose 1/64 | — | — | — | — | — |
| BERT4Rec × Yoochoose 1/64 | — | — | — | — | — |

H4 (Q-strip so với Q-keep):

| Mô hình × tập | Dấu gap: strip / keep | CI 90% của strip − keep | Kết luận | Nguồn |
|---|---|---|---|---|
| — | — | — | — | — |

## 2. Dữ liệu và bộ chia
Số liệu dữ liệu thô (nguồn: `data_raw/README.md`, kiểm ngày 04/12/2026):

| Tập | Click | Phiên | Sản phẩm | Khoảng thời gian |
|---|---|---|---|---|
| Diginetica (thô) | 1.235.380 | 310.324 | 122.993 | 01/01–01/06/2016 |
| Yoochoose (thô, đầy đủ) | 33.003.944 | 9.249.729 | 52.739 | 01/04–30/09/2014 |

Fingerprint sau lọc và chia (D11):

| Tập | Phiên train/valid/test | \|I\| | \|I_cold\| sampled/natural/cascade | Tình huống test (đích cũ) | hash_manifest | hash_cold | Nguồn |
|---|---|---|---|---|---|---|---|
| Diginetica | 141.585 / 20.406 / 20.406 (+21.664 bị bỏ) | 42.171 | 8.380 / 251 / 13 | 77.592 (61.471) | d765a453aaea648c | 731d1a9a52d45e39 | `runs/diginetica/fingerprint.json` |
| Yoochoose 1/64 | 65.697 / 10.004 / 10.004 (+14.331 bị bỏ) | 8.163 | 1.631 / 11 / 1 | 36.964 (30.164) | 4bfa2f73570e6d5a | 7da2e5455b0dcbbf | `runs/yoochoose64/fingerprint.json` |

Yoochoose 1/64 (D04, `data/yoochoose64/yoochoose-clicks-1_64.dat.json`): 144.527 phiên, 492.381 click, 18.193 sản phẩm, 25/09–30/09/2014.

p0base v1.2.1, cả hai tập đạt 8/8 kiểm tra toàn vẹn (`runs/<ds>/integrity_report.json`). ρ thực tế: Diginetica 0,1987; Yoochoose 1/64 0,1998 (`split_config.json`). sha256 theo id gốc (items/sessions/cold) nằm trong `fingerprint.json`.

## 3. Tỉ lệ tầng K0–K3 (RQ-B1, bảng B1)
Tính trên các tình huống test có đích cũ.

| Tập | K0 | K1 | K2 | K3 | n | Nguồn |
|---|---|---|---|---|---|---|
| Diginetica | 55,37% | 25,91% | 12,78% | 5,93% | 61.471 | `runs/diginetica/instances_strata_test.csv` |
| Yoochoose 1/64 | 57,58% | 26,76% | 11,16% | 4,50% | 30.164 | `runs/yoochoose64/instances_strata_test.csv` |

Tập valid cho tỉ lệ gần như trùng (Diginetica 55,92 / 25,94 / 12,21 / 5,93; Yoochoose 59,04 / 25,98 / 10,56 / 4,43). Tỉ lệ K3 của Yoochoose **thấp hơn** Diginetica, ngược với dự đoán trong file 04: sau khi lọc, độ dài phiên của hai tập tương đương nhau.

## 4. Tinh chỉnh (D19)
Q-strip, seed 1, 8 cấu hình × 50 epoch, chấm valid mỗi epoch; cả 4 cặp `complete: true`.

| Mô hình × tập | Cấu hình chọn | E* | HR@20 valid | MRR@20 valid | Nguồn |
|---|---|---|---|---|---|
| SR-GNN × Diginetica | cfg7: lr 3e-4, h128, l2 1e-4 | 11 | 0,5194 | 0,1874 | `runs/diginetica/tune/SRGNN_selected.json` |
| BERT4Rec × Diginetica | cfg6: lr 3e-4, h128, dropout 0,2 | 22 | 0,4800 | 0,1705 | `runs/diginetica/tune/BERT4Rec_selected.json` |
| SR-GNN × Yoochoose 1/64 | cfg2: lr 1e-3, h128, l2 1e-5 | 9 | 0,7349 | 0,3283 | `runs/yoochoose64/tune/SRGNN_selected.json` |
| BERT4Rec × Yoochoose 1/64 | cfg6: lr 3e-4, h128, dropout 0,2 | 48 | 0,7249 | 0,3194 | `runs/yoochoose64/tune/BERT4Rec_selected.json` |

Nhận xét từ `*_curves.csv`:
- SR-GNN: đạt đỉnh sớm (epoch 4–18 ở Diginetica) rồi tụt mạnh; ở epoch 50, HR@20 chỉ còn 0,31–0,41. Tám cấu hình chênh nhau rất ít (Diginetica 0,4954–0,5194; Yoochoose 0,7255–0,7349).
- BERT4Rec: nhiều cấu hình vẫn đang tăng khi chạm epoch 50. Đỉnh rơi vào epoch ≥ 47 ở 4/8 cấu hình của Diginetica và 6/8 cấu hình của Yoochoose. Tuy vậy, các cấu hình còn tăng mạnh nhất lại là cấu hình yếu: dropout 0,5 (cfg5) tăng +0,030 ở Diginetica và +0,023 ở Yoochoose trong 10 epoch cuối, nhưng vẫn thấp hơn cấu hình được chọn 0,07–0,08.
  - Cấu hình được chọn ở Diginetica (cfg6) đạt đỉnh ở epoch 22 rồi giảm.
  - Cấu hình được chọn ở Yoochoose (cfg6) gần như đã bão hòa: 0,7202 ở epoch 30, cao nhất 0,7249 ở epoch 48.
  - Các cấu hình còn tăng có thể vượt cấu hình được chọn nếu chạy thêm: Diginetica cfg4 (0,4725, tăng +0,006 mỗi 10 epoch, kém cấu hình chọn 0,0075) và Yoochoose cfg7 (0,7082, +0,011, kém 0,017). Mức lợi ước tính khoảng 0,01 HR@20 hoặc thấp hơn.

## 5. Nhật ký lần chạy
| Ngày | Tệp `runs/` | Mô hình | Tập | Điều kiện | Seed | HR@20 test | Thời gian GPU | Ghi chú |
|---|---|---|---|---|---|---|---|---|
| 19/11/2026 | run_e32f84531567413b_64e9546eda26b099.json | M-last, M-all | toy20 | strip/keep/ref | — | — | — | Kiểm dây chuyền; trên Windows |
| 05/12/2026 | diginetica/run_e52009bec2b4d778_9fc17903ac7e3831.json | SR-GNN | Diginetica | strip | 1 | 0,1407 | 106 s/epoch + 24 s chấm | Chạy thử 1 epoch, lr 1e-3, h64, l2 1e-5. RecBole cho cùng HR@20, MRR@20 (sai khác < 1e-4 do làm tròn 4 chữ số) |
| 05/12/2026 | diginetica/run_5e4263761c1c1d65_b4dde3e686bea676.json | BERT4Rec (P0B) | Diginetica | strip | 1 | 0,0222 | 56 s/epoch + 3 s chấm | Chạy thử 1 epoch, lr 1e-3, h64, dropout 0,2. Đối chiếu RecBole như trên |
| 05/12/2026 | diginetica/tune/SRGNN_curves.csv | SR-GNN | Diginetica | strip | 1 | — (chỉ valid) | 48.285 s huấn luyện | Tinh chỉnh D19, 8×50 epoch; xong 05/12 23:59 |
| 05/12/2026 | diginetica/tune/BERT4Rec_curves.csv | BERT4Rec (P0B) | Diginetica | strip | 1 | — (chỉ valid) | 28.986 s huấn luyện | Tinh chỉnh D19; xong 05/12 17:34 |
| 05/12/2026 | yoochoose64/tune/BERT4Rec_curves.csv | BERT4Rec (P0B) | Yoochoose 1/64 | strip | 1 | — (chỉ valid) | 6.591 s huấn luyện | Tinh chỉnh D19; xong 05/12 19:30 |
| 06/12/2026 | yoochoose64/tune/SRGNN_curves.csv | SR-GNN | Yoochoose 1/64 | strip | 1 | — (chỉ valid) | 16.459 s huấn luyện | Tinh chỉnh D19; xong 06/12 05:14 |
| 06/12/2026 | diginetica/main/SRGNN_runs.csv | SR-GNN | Diginetica | strip/keep/ref | 1–3 | TB 0,4365 / 0,4643 / 0,5213 | 15.582 s huấn luyện | G4, E* 11. Strip có sd 31% tương đối vì seed 2 đạt 0,2786 (seed 1: 0,5194; seed 3: 0,5114) → D20: thêm seed 4, 5 |
| 06/12/2026 | diginetica/main/BERT4Rec_runs.csv | BERT4Rec (P0B) | Diginetica | strip/keep/ref | 1–3 | TB 0,4757 / 0,3740 / 0,4769 | 18.878 s huấn luyện | G4, E* 22. Keep có sd 2,7% tương đối → D20: thêm seed 4, 5 |
| 06/12/2026 | yoochoose64/main/SRGNN_runs.csv | SR-GNN | Yoochoose 1/64 | strip/keep/ref | 1–3 | TB 0,7323 / 0,6748 / 0,7431 | 4.594 s huấn luyện | G4, E* 9. Mọi ô có sd ≤ 2% |
| 06/12/2026 | yoochoose64/main/BERT4Rec_runs.csv | BERT4Rec (P0B) | Yoochoose 1/64 | strip/keep/ref | 1–3 | TB 0,7145 / 0,5845 / 0,7250 | 8.496 s huấn luyện | G4, E* 48. Mọi ô có sd ≤ 2% |
| 06/12/2026 | diginetica/main/SRGNN_runs.csv (run_81efa33a7d2ee92c_04f79a3a9eec8c82.json, run_15c89cc8b55b622d_3c476de519d83d16.json) | SR-GNN | Diginetica | strip | 4, 5 | 0,5149 / 0,5147 | 2.399 s huấn luyện | D20. Trung bình 5 seed 0,4678, sd 22,6% tương đối (seed 2 vẫn là ngoại lệ duy nhất) (`SRGNN_seedcheck.json`) |
| 06/12/2026 | diginetica/main/BERT4Rec_runs.csv (run_2759986240b3f54e_075fc75d966136a7.json, run_c8633873deaa14f0_9e77118356890930.json) | BERT4Rec (P0B) | Diginetica | keep | 4, 5 | 0,3687 / 0,3792 | 3.362 s huấn luyện | D20. Trung bình 5 seed 0,3739, sd 2,16% tương đối (`BERT4Rec_seedcheck.json`) |
| 06/12/2026 | diginetica_diag/run_c45a13a7483d762e_5f452cf1949b56c5.json | SR-GNN | Diginetica | strip | 2 | 0,2786 | 1.165 s huấn luyện | Chỉ để chẩn đoán, không dùng trong phân tích. Chạy lại seed 2 của G4: HR@20 test trùng tới mọi chữ số (0,2785915639…), nên kết quả thấp là thật, không do lỗi phần cứng |

Ghi chú G4: trung bình HR@20 ở cột "HR@20 test" chỉ để tham khảo. Strip chấm trên số tình huống không gồm K3 (Diginetica 57.823, Yoochoose 28.806), còn keep và ref chấm trên đủ 61.471 và 30.164 tình huống, nên không so trực tiếp được. Δ_k tính ở G5 (D21). Kiểm tra sau chạy cho cả 36 lần: khóa băm dữ liệu, số dòng (b, τ), và khớp bộ chấm RecBole với strip (trong 1e-4); không có lỗi nào.
