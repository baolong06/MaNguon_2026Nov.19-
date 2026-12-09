# RESULTS — P0B

Mọi số trong tệp này đều chép từ một tệp trong `P0B_MaNguon/code_B/runs/`, kèm đường dẫn. Ô chưa có số thì để `—`. Mục 1 chỉ điền sau khi đã ký đăng ký trước (D28).

## 1. Kết quả chính
**Đã khóa ngày 07/12/2026** (git tag `p0b-ketqua-loi`). Mọi thay đổi sau mốc này ghi vào §6.

HR@20 dưới Q-strip, giá trị kèm [CI 95%], p sau Holm.

| Mô hình × tập | Δ_K1 | Δ_K2 | Δ_K2 − Δ_K1 (H2) | Kết luận H1/H2 | Nguồn |
|---|---|---|---|---|---|
| SR-GNN × Diginetica | −0,0040 [−0,0089; 0,0009], p 0,322 | −0,0412 [−0,0493; −0,0331], p 0,002 | −0,0372 [−0,0459; −0,0284], p 0,002 | Δ_K2 ✓, Δ_K1 ✗; H2 ✓ | `runs/g5/confirmatory.csv` |
| BERT4Rec × Diginetica | +0,0069 [0,0013; 0,0126], p 0,080 | −0,0102 [−0,0199; −0,0008], p 0,137 | (không thuộc họ) | Δ_K1 ✗, Δ_K2 ✗ | như trên |
| SR-GNN × Yoochoose 1/64 | +0,0000 [−0,0048; 0,0049], p 1,000 | −0,0904 [−0,1033; −0,0776], p 0,002 | −0,0904 [−0,1039; −0,0772], p 0,002 | Δ_K2 ✓, Δ_K1 ✗; H2 ✓ | như trên |
| BERT4Rec × Yoochoose 1/64 | −0,0001 [−0,0052; 0,0052], p 1,000 | −0,0777 [−0,0910; −0,0644], p 0,002 | (không thuộc họ) | Δ_K2 ✓, Δ_K1 ✗ | như trên |

Họ 10 phép, Holm (D23); ✓ = ước lượng < 0 và p sau Holm < 0,05. p là p bootstrap hai phía theo phiên, B = 10.000 (nhỏ nhất 0,0002), theo PREREG mục 7 (Nhật ký 07/12 làm rõ D22).

**Độ vững theo thành phần nhóm đích. Đây là phần khám phá, bổ sung sau đăng ký** (Nhật ký 07/12 (1); PREREG mục 9; Δ*_k kèm CI 95%, `runs/g5/standardized.csv`). Cả 5 phép được ủng hộ đều **vững**: Δ*_k cùng dấu và CI cách 0 rõ. Riêng Δ*_K2 của BERT4Rec × Diginetica (phép không được ủng hộ) có cận trên −0,0001, sát 0. Với seed bootstrap khác, CI này có thể chứa 0, nên không được viết rằng CI của nó không chứa 0.

| Mô hình × tập | Δ*_K1 | Δ*_K2 | Δ*_K2 − Δ*_K1 |
|---|---|---|---|
| SR-GNN × Diginetica | −0,0031 [−0,0080; 0,0017] | −0,0402 [−0,0483; −0,0321] | −0,0371 [−0,0458; −0,0283] |
| BERT4Rec × Diginetica | +0,0075 [0,0019; 0,0132] | −0,0095 [−0,0191; −0,0001] | −0,0171 [−0,0272; −0,0071] |
| SR-GNN × Yoochoose 1/64 | +0,0001 [−0,0047; 0,0050] | −0,0903 [−0,1032; −0,0776] | −0,0904 [−0,1038; −0,0771] |
| BERT4Rec × Yoochoose 1/64 | +0,0004 [−0,0047; 0,0057] | −0,0771 [−0,0905; −0,0637] | −0,0775 [−0,0911; −0,0641] |
- **H1** (cả Δ_K1 < 0 và Δ_K2 < 0) không được ủng hộ đầy đủ ở cặp nào. **Δ_K2 < 0** được ủng hộ ở 3/4 cặp (trừ BERT4Rec × Diginetica). **Δ_K1** không âm có ý nghĩa sau Holm ở cặp nào. Ở BERT4Rec × Diginetica, Δ_K1 dương (CI 95% không chứa 0; p 0,080 sau Holm). Ở SR-GNN × Diginetica, kết luận về Δ_K1 phụ thuộc seed 2 (xem độ nhạy dưới đây).
- **H2** được ủng hộ trên cả hai tập: với SR-GNN, mức suy giảm thêm (so với ρ = 0) khi sản phẩm mới ở cuối tiền tố (K2) lớn hơn rõ so với khi nó chỉ nằm giữa tiền tố (K1).
- Phân tích chính giữ cả 5 seed của SR-GNN strip trên Diginetica, gồm seed 2 có HR@20 thấp. **Độ nhạy khi bỏ seed 2** (khám phá, `runs/g5/sensitivity.csv`):
  - Δ_K1 = −0,0081 [−0,0128; −0,0035], p 0,001 (chưa hiệu chỉnh).
  - Δ_K2 = −0,0495.
  - H2 = −0,0414.
  - Vậy kết luận về Δ_K1 của cặp này phụ thuộc vào seed 2.

H4 trên HR@20 (D24; `runs/g5/h4.csv`):

| Mô hình × tập | Gap strip / keep [CI 95%] | strip − keep trên K1 ∪ K2, CI 90% | Kết luận |
|---|---|---|---|
| SR-GNN × Diginetica | 0,283 [0,275; 0,291] / 0,255 [0,245; 0,265] | +0,0085 [0,0057; 0,0114] | (a) ✓; (b) ✗ |
| BERT4Rec × Diginetica | 0,294 [0,285; 0,303] / 0,251 [0,242; 0,260] | +0,1960 [0,1910; 0,2010] | (a) ✓; (b) ✗ |
| SR-GNN × Yoochoose 1/64 | 0,270 [0,239; 0,300] / 0,265 [0,235; 0,294] | +0,0715 [0,0671; 0,0759] | (a) ✓; (b) ✗ |
| BERT4Rec × Yoochoose 1/64 | 0,372 [0,341; 0,401] / 0,309 [0,281; 0,337] | +0,2620 [0,2536; 0,2706] | (a) ✓; (b) ✗ |

- **H4 không được ủng hộ.** Dấu của gap giữ nguyên giữa hai quy ước (a), nhưng hai quy ước không tương đương. Ở 3/4 cặp, Q-strip tốt hơn Q-keep vượt biên ε = 0,01 (lớn nhất ở BERT4Rec: +0,20 và +0,26 HR@20). Ở SR-GNN × Diginetica, ước lượng +0,0085 nằm trong biên, nhưng cận trên CI 90% là 0,0114, nên chưa chứng minh được tương đương.

Khám phá (D25; HR@20; nguồn `runs/g5/`):
- **Q-keep** (`did.csv`):
  - Δ_K2 từ −0,197 (SR-GNN × Diginetica) đến −0,665 (BERT4Rec × Yoochoose).
  - Δ_K3 từ −0,43 đến −0,65.
  - Khi mã mới chưa được học nằm ở cuối tiền tố, HR@20 gần như mất hết so với tham chiếu.
- **RQ-B4** (`distance.csv`): mức suy giảm thêm tập trung ở d = 1, tức sản phẩm cuối, với Δ từ −0,010 đến −0,090. Từ d ≥ 2, |Δ| ≤ 0,013 ở mọi cặp.
- **H3** (`h3.csv`), dưới Q-strip:
  - Δ_K2 của SR-GNN âm hơn của BERT4Rec: −0,031 [−0,041; −0,021] ở Diginetica, −0,013 [−0,024; −0,002] ở Yoochoose.
  - Dưới Q-keep thì ngược lại: BERT4Rec tụt mạnh hơn nhiều.
- **Phép thử giả trên K0** (`placebo.csv`, `ablation.json`):
  - D_{K0} khác nhau theo nhóm đích: warm − long-tail = +0,037 [0,032; 0,043] ở SR-GNN × Diginetica; có ý nghĩa ở 3/4 cặp.
  - Vì vậy giả định "phần mất dữ liệu huấn luyện như nhau giữa các tầng" yếu đi. Theo file 06, phải báo cả Δ*_k (chuẩn hóa theo nhóm đích).
  - Δ*_K2 dưới strip: −0,040 / −0,010 / −0,090 / −0,077, gần bằng Δ_K2.
  - Theo độ dài phiên (`placebo.csv`, `len_bucket`), D_K0 chênh nhau tối đa khoảng 0,009 (SR-GNN × Diginetica). Mức này lớn hơn |Δ_K1| ở 3 cặp nhưng nhỏ hơn rất nhiều mọi |Δ_K2| được ủng hộ (≥ 0,041). Δ*_k chỉ chuẩn hóa theo nhóm đích; A5 (Δ_k theo độ dài phiên) còn mở.
  - **Tín hiệu dừng của file 06 (mục 8) đã bị kích hoạt.** Tiêu chí, theo mục 4.4: hiệu warm − long-tail ở K0 có CI 95% không chứa 0 và lớn hơn |Δ_k| ở ít nhất một tầng. SR-GNN × Yoochoose không tính vì CI chứa 0. Có 3 cặp thỏa: BERT4Rec × Diginetica (0,019 > |Δ_K1|, |Δ_K2|), SR-GNN × Diginetica (0,037 > |Δ_K1|), BERT4Rec × Yoochoose (0,041 > |Δ_K1|).
  - Đã xử lý theo Nhật ký 07/12 (1): giữ nguyên quy tắc quyết định, hạ mức diễn giải, và báo Δ*_k kèm CI (bảng độ vững ở trên). Không phép khẳng định nào đổi kết luận.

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
| SASRec × Diginetica (khám phá) | cfg6: lr 3e-4, h128, dropout 0,2 | 15 | 0,5490 | 0,2009 | `runs/diginetica/tune/SASRec_selected.json` |
| SASRec × Yoochoose 1/64 (khám phá) | cfg6: lr 3e-4, h128, dropout 0,2 | 29 | 0,7543 | 0,3321 | `runs/yoochoose64/tune/SASRec_selected.json` |

Nhận xét từ `*_curves.csv`:
- SR-GNN: đạt đỉnh sớm (epoch 4–18 ở Diginetica) rồi tụt mạnh; ở epoch 50, HR@20 chỉ còn 0,31–0,41. Tám cấu hình chênh nhau rất ít (Diginetica 0,4954–0,5194; Yoochoose 0,7255–0,7349).
- BERT4Rec: nhiều cấu hình vẫn đang tăng khi chạm epoch 50. Đỉnh rơi vào epoch ≥ 47 ở 4/8 cấu hình của Diginetica và 6/8 cấu hình của Yoochoose. Tuy vậy, các cấu hình còn tăng mạnh nhất lại là cấu hình yếu: dropout 0,5 (cfg5) tăng +0,030 ở Diginetica và +0,023 ở Yoochoose trong 10 epoch cuối, nhưng vẫn thấp hơn cấu hình được chọn 0,07–0,08.
  - Cấu hình được chọn ở Diginetica (cfg6) đạt đỉnh ở epoch 22 rồi giảm.
  - Cấu hình được chọn ở Yoochoose (cfg6) gần như đã bão hòa: 0,7202 ở epoch 30, cao nhất 0,7249 ở epoch 48.
  - Các cấu hình còn tăng có thể vượt cấu hình được chọn nếu chạy thêm: Diginetica cfg4 (0,4725, tăng +0,006 mỗi 10 epoch, kém cấu hình chọn 0,0075) và Yoochoose cfg7 (0,7082, +0,011, kém 0,017). Mức lợi ước tính khoảng 0,01 HR@20 hoặc thấp hơn.
- SASRec: trên valid, SASRec cao nhất trong ba mô hình. Tám cấu hình chênh nhau ít (Diginetica 0,5366–0,5490; Yoochoose 0,7438–0,7543). Không vướng trần 50 epoch: trong 10 epoch cuối, không cấu hình nào tăng quá +0,004.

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
| 06/12/2026 | diginetica_diag/run_c45a13a7483d762e_5f452cf1949b56c5.json | SR-GNN | Diginetica | strip | 2 | 0,2786 | 1.165 s huấn luyện | Chỉ để chẩn đoán, không dùng trong phân tích. Chạy lại seed 2 của G4: HR@20 test trùng tới mọi chữ số (0,2785915639…), nên kết quả thấp là thật, không do lỗi phần cứng. Không trùng bit: loss lệch khoảng 1e-4, vì GPU chưa tất định hoàn toàn |
| 07/12/2026 | g5/run_5928f17d703353b1_3a3183e74f2b44aa.json, g5/run_474fd58d43af7c3a_786fd9ce38582196.json | SR-GNN, BERT4Rec | cả hai | strip/keep/ref | tất cả | — | CPU, khoảng 20 phút | G5 (`p0b/g5.py`), B = 10.000, seed 0. Chạy lại sau kiểm toán để thêm Δ*_k kèm CI và sha256 đầu vào (`g5/inputs_sha256.txt`, 70 tệp gồm cả `main/*_runs.csv`; khóa băm tổng ghi trong `run_*.json`). Bảng Δ_k không đổi (cùng result_hash với lần 06/12) |
| 07/12/2026 | diginetica/tune/SASRec_curves.csv | SASRec | Diginetica | strip | 1 | — (chỉ valid) | 15.671 s huấn luyện | Tinh chỉnh D19 (khám phá); xong 07/12 khoảng 13:50 |
| 07/12/2026 | yoochoose64/tune/SASRec_curves.csv | SASRec | Yoochoose 1/64 | strip | 1 | — (chỉ valid) | 8.993 s huấn luyện | Tinh chỉnh D19 (khám phá) |
| 07/12/2026 | diginetica/main/SASRec_runs.csv | SASRec | Diginetica | strip/keep/ref | 1–3 | TB 0,5427 / 0,4603 / 0,5505 | 9.052 s huấn luyện | G4 khám phá, E* 15. Mọi ô có sd ≤ 0,7% (`SASRec_seedcheck.json`). Loss và HR@20 valid của seed 1 trùng với lần tinh chỉnh |
| 07/12/2026 | yoochoose64/main/SASRec_runs.csv | SASRec | Yoochoose 1/64 | strip/keep/ref | 1–3 | TB 0,7506 / 0,6888 / 0,7621 | 8.010 s huấn luyện | G4 khám phá, E* 29. Mọi ô có sd ≤ 0,4%. Kiểm tra sau chạy của cả 18 lần đều đạt |

Ghi chú G4: trung bình HR@20 ở cột "HR@20 test" chỉ để tham khảo. Strip chấm trên số tình huống không gồm K3 (Diginetica 57.823, Yoochoose 28.806), còn keep và ref chấm trên đủ 61.471 và 30.164 tình huống, nên không so trực tiếp được. Δ_k tính ở G5 (D21). Kiểm tra sau chạy cho cả 36 lần: khóa băm dữ liệu, số dòng (b, τ), và khớp bộ chấm RecBole với strip (trong 1e-4); không có lỗi nào.

## 6. Sai lệch so với đăng ký trước và hạn chế (cho mục Deviations của bài)
Nguồn: Nhật ký DECISIONS ngày 06/12 và 07/12.

**Sai lệch**
1. **Lần chạy thử có chấm test.** PREREG ghi "chưa có số liệu test nào được chấm" trước khi ký. Thực tế, hai lần chạy thử 1 epoch ngày 05/12 (SR-GNN và BERT4Rec, chỉ strip, cấu hình chưa tinh chỉnh) có chấm test: HR@20 0,1407 và 0,0222 (§5). Hai lần này không dùng để chọn gì, và không tính được Δ_k vì chỉ có strip.
2. **Quỹ đạo ngẫu nhiên của BERT4Rec.** Khi tinh chỉnh, việc chấm valid sau mỗi epoch làm `MaskItemSequence` tiêu thêm số ngẫu nhiên. Vì vậy E* được chọn trên một quỹ đạo khác với lần chạy chính. Không chạy lại. PREREG mục 10 đòi kết quả theo cả hai cách, nhưng ở đây không có "cách kia": muốn có thì phải tinh chỉnh lại toàn lưới mà không chấm mỗi epoch, nên không chọn được E*. Bài nêu điều này thay cho kết quả thứ hai.
3. **Bổ sung kiểm độ vững.** Phép thử giả trên K0 kích hoạt tín hiệu dừng của file 06, nên bài báo thêm Δ*_k kèm CI và quy tắc "vững". Đây là phần thêm vào, không thay quy tắc quyết định đã đăng ký.
4. **Khóa băm của G4 nằm ngoài runlog.** `run_*.json` của G4 không chứa khóa băm của tầng và tệp nguyên tử (D27). Phần này được bổ sung bằng `runs/g5/inputs_sha256.txt`, gồm cả `main/*_runs.csv`. Khóa băm được tính sau G4, nhưng mtime của tầng và các tệp `.inter` (05/12 08:52–08:54) có trước G4.

**Không phải sai lệch nhưng phải nêu rõ trong Setup**
- p của Δ_k và H2 là p bootstrap hai phía, như PREREG mục 7. Văn bản D22 đã được làm rõ.
- D20: "ô" là bộ (mô hình, tập, điều kiện), độ lệch chuẩn tính kiểu mẫu.
- BERT4RecP0B (D31) và việc giữ 50 sản phẩm cuối (D32).

**Hạn chế**
- SR-GNN strip ở Diginetica, seed 2, đạt HR@20 0,2786 (các seed khác 0,511–0,519). Giữ cả 5 seed. Khi bỏ seed 2, Δ_K1 thành −0,0081 [−0,0128; −0,0035] (khám phá).
- BERT4Rec keep ở Diginetica vẫn có độ lệch chuẩn 2,16% sau 5 seed; D20 không quy định thêm bước nào.
- Trần 50 epoch: BERT4Rec chưa bão hòa hẳn (§4).
- hidden = 128 thắng ở cả 4 cặp, tức là nằm ở biên lưới D19.
- GPU chưa tất định hoàn toàn: chạy lại cho cùng HR@20 nhưng loss lệch khoảng 1e-4.
- Δ_k không phải hiệu ứng nhân quả nếu không có giả định "phần mất dữ liệu huấn luyện như nhau giữa các tầng". Phép thử giả cho thấy giả định này chỉ đúng một phần.


## 7. Khám phá sau khi khóa (07/12/2026)
Phần này không thuộc họ khẳng định và không đổi §1 (PREREG mục 9, D25).

**SASRec** (D17; Nhật ký 07/12 (5); `runs/g5_sasrec/`, chạy bằng `p0b.g5 --models SASRec`). HR@20 dưới Q-strip, kèm [CI 95%]. Δ*_k có B_valid = 10.000.

| Tập | Δ_K1 | Δ_K2 | Δ_K2 − Δ_K1 | Δ*_K2 |
|---|---|---|---|---|
| Diginetica | −0,0009 [−0,0054; 0,0036] | −0,0275 [−0,0378; −0,0175] | −0,0266 [−0,0373; −0,0162] | −0,0270 [−0,0372; −0,0170] |
| Yoochoose 1/64 | −0,0018 [−0,0060; 0,0024] | −0,0973 [−0,1100; −0,0842] | −0,0955 [−0,1088; −0,0820] | −0,0971 [−0,1098; −0,0841] |

- SASRec lặp lại mẫu hình của SR-GNN và BERT4Rec: Δ_K2 âm rõ, còn Δ_K1 ≈ 0 (`did.csv`, `h2.csv`, `standardized.csv`).
- Mức suy giảm thêm chỉ xuất hiện ở d = 1 (sản phẩm cuối). Từ d ≥ 2, |Δ| ≤ 0,006 (`distance.csv`).
- **Q-keep:** Δ_K2 là −0,374 (Diginetica) và −0,271 (Yoochoose); Δ_K3 là −0,480 và −0,677.
- **H4** (`h4.csv`): (a) đạt. (b) không đạt: strip − keep trên K1 ∪ K2 là +0,133 (CI 90% [0,128; 0,137]) và +0,078 ([0,073; 0,082]).
- **So với mô hình lõi** (`h3.csv`; Q-strip; Δ_K2 của SASRec trừ Δ_K2 của mô hình kia):
  - So với SR-GNN: +0,014 [0,005; 0,023] (Diginetica); −0,007 [−0,017; 0,004] (Yoochoose).
  - So với BERT4Rec: −0,017 [−0,027; −0,008] (Diginetica); −0,020 [−0,030; −0,009] (Yoochoose).
- **Phép thử giả trên K0** (`ablation.json`): warm − long-tail = +0,012 [0,007; 0,017] ở Diginetica. Mức này lớn hơn |Δ_K1| nhưng nhỏ hơn |Δ_K2|. Ở Yoochoose là +0,011 [−0,000; 0,023]; CI chứa 0.

**MRR@20, chỉ số phụ (D16)** (`runs/g5/did.csv`, `runs/g5_sasrec/did.csv`). Δ_K2 dưới Q-strip:

| Tập | SR-GNN | BERT4Rec | SASRec |
|---|---|---|---|
| Diginetica | +0,0024 [−0,0023; 0,0070] | +0,0233 [0,0175; 0,0290] | +0,0254 [0,0188; 0,0319] |
| Yoochoose 1/64 | −0,0742 [−0,0843; −0,0643] | −0,0718 [−0,0831; −0,0607] | −0,0912 [−0,1023; −0,0803] |

- Ở Diginetica, **Δ_K2 tính theo MRR@20 ngược dấu với HR@20** ở BERT4Rec và SASRec. Bài phải nêu điều này.
- Phân tích sơ bộ, chưa ghi thành tệp trong `runs/`, gợi ý nguyên nhân: đích lặp lại một sản phẩm đã có trong tiền tố. Khi xóa sản phẩm mới ở cuối, sản phẩm cũ đó lộ ra ở vị trí cuối. Cần kiểm bằng bảng khám phá riêng trước khi đưa số vào đây.

## 8. Đối chiếu với nhóm A, C (theo các bàn giao TS của P0)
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
