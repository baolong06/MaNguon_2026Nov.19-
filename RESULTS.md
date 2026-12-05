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
| Mô hình × tập | Cấu hình chọn | E* | HR@20 valid | Nguồn |
|---|---|---|---|---|
| — | — | — | — | — |

## 5. Nhật ký lần chạy
| Ngày | Tệp `runs/` | Mô hình | Tập | Điều kiện | Seed | HR@20 test | Thời gian GPU | Ghi chú |
|---|---|---|---|---|---|---|---|---|
| 19/11/2026 | run_e32f84531567413b_64e9546eda26b099.json | M-last, M-all | toy20 | strip/keep/ref | — | — | — | Kiểm dây chuyền; trên Windows |
