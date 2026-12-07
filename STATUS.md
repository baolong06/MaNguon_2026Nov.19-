# STATUS — P0B

Cập nhật lần cuối 07/12/2026. Hạn cứng: khóa kết quả lõi trước 31/03/2027.

**G1–G5 xong phần lõi** (trừ 2 việc San cần gửi nhóm). **Kết quả lõi đã khóa** (tag `p0b-ketqua-loi`): RESULTS §1, Deviations ở RESULTS §6. **Đang chạy:** tinh chỉnh SASRec (khám phá).

## Bàn giao (07/12/2026)
- **Đã xong:**
  - G1–G5 lõi.
  - Đăng ký trước: `PREREG.md`, commit 0243b64.
  - G4: 40 lần chạy (36 lõi + seed 4, 5 theo D20).
  - G5: `runs/g5/`.
  - Hai lần kiểm toán `p0b-auditor`; San xác nhận.
  - **Kết quả lõi đã khóa:** tag `p0b-ketqua-loi` (commit a4e08eb). Kết quả ở RESULTS §1, Deviations và hạn chế ở RESULTS §6.
- **Đang chạy:** tinh chỉnh SASRec trong tmux `p0b_di_sasrec_tune` (Diginetica, khoảng 58 s/epoch; 08:57 đang ở cfg 2/8; dự kiến xong tối 07/12) và `p0b_yo_sasrec_tune` (Yoochoose, khoảng 24 s/epoch, cfg 4/8). Log ở `runs/logs/<ds>_SASRec_tune.log`. Bị ngắt thì chạy lại `python -m p0b.tune configs/<ds>.json --model SASRec`; lệnh sẽ tự chạy tiếp.
- **Việc tiếp theo, theo thứ tự:**
  1. Khi tinh chỉnh SASRec xong (`runs/<ds>/tune/SASRec_selected.json` có `complete: true`): ghi RESULTS §4 và §5. Chạy `python -m p0b.main configs/<ds>.json --model SASRec` trong tmux (skill gpu-run); xem seedcheck (D20).
  2. Phân tích SASRec (khám phá):
     - Cần sửa `p0b/g5.py`: thêm tham số chọn mô hình và thư mục ra (`run` đã có `od`).
     - Ghi ra `runs/g5_sasrec/`, không đè `runs/g5/`.
     - `confirmatory()` chỉ dùng cho SR-GNN và BERT4Rec.
     - Báo `B_valid` của Δ*_k.
     - Ghi kết quả vào RESULTS dưới nhãn khám phá, không sửa §1.
  3. Bảng khám phá B5 (5 seed), A3 (CI theo tình huống so với theo phiên), A5 (Δ_k theo độ dài phiên).
  4. Viết bài: Setup (D04, D31, D32, cách tính p theo Nhật ký 07/12), Results (§1, câu theo mẫu "assuming…" của file 06 mục 6), Deviations (§6).
  5. San: cấp token GitHub, rồi `git push origin P0B --tags` (đi trước khoảng 16 commit); gửi nhóm p0base v1.2.1 và fingerprint; đối chiếu sha256 `train-item-views.csv` với ĐT1.

## Đã xong
- code_B chạy được trên server: 28/28 kiểm thử toy20 đạt; khóa băm toy20 khớp với bản chạy trên Windows.
- Đã tải và kiểm dữ liệu thô Yoochoose và Diginetica (xem `data_raw/README.md`).
- Đã chốt giao thức: D01–D32 cùng Nhật ký đến 07/12 trong `DECISIONS.md`.

## Việc tiếp theo (G1, đến 18/12/2026)
- [x] p0base v1.2 (D06, D07): `round_half_up` số nguyên cho chia fold và k_cold; thứ tự (`start_ts`, `session_raw`) và sắp ổn định đã có từ v1.1. toy20 giữ nguyên khóa băm; 17/17 kiểm thử đạt.
- [x] `p0b/yc_subset.py` (D04): 144.527 phiên. Đã tạo `configs/diginetica.json`, `configs/yoochoose64.json`.
- [x] p0base v1.2.1 (D07a). prepare và integrity chạy cho cả hai tập: đạt 8/8.
- [x] `p0b/fingerprint.py` (D11b): đặc tả trong docstring; đã ghi RESULTS §2.
- [x] Bảng K0–K3 cho cả hai tập (RESULTS §3): 42–45% tình huống test có sản phẩm mới trong tiền tố.
- [ ] Gửi nhóm: p0base v1.2.1 và đặc tả fingerprint (D30, D11).
- [ ] Đối chiếu sha256 tệp `train-item-views.csv` với bản ĐT1 của nhóm.
- [x] Tạo `code_B/.venv` (D26): 16/16 kiểm thử toy20 đạt; SR-GNN, BERT4Rec, SASRec import được; nhận GPU 2080 Ti.
- [x] Kiểm API của RecBole 1.2.1 trên toy20:
  - `benchmark_filename: [train, valid, test]` giữ đúng thứ tự và số dòng, loader test không xáo.
  - **Bắt buộc** đặt `alias_of_item_id: [item_id_list]`. Thiếu dòng này thì `item_id_list` có bảng mã riêng và mã bị lệch.
  - `full_sort_predict` trả về [B, n_items], có cột 0 là PAD. Từ vựng của keep/ref chứa cả sản phẩm mới, nên (b, τ) phải tự tính trên I \ I_cold (D15), không dùng bộ đánh giá của RecBole.
- [x] San chốt D31 và D32.
  - D31: `recbole_adapter/models.py` có `BERT4RecP0B`. Kiểm thử xác nhận điểm của nó trên [a,b,c] trùng với bản gốc trên [x,a,b,c].
  - D32: `make_atomic` giữ 50 sản phẩm cuối. Đã tạo lại `runs/<ds>/atomic/<ds>_{strip,keep,ref}`; cả hai tập vẫn đạt 8/8.
- [x] `git init` (nhánh main), commit đầu f512747. `.gitignore` loại dữ liệu thô, `data/`, `.venv/`, `*.inter`.
- [x] Sửa tên tệp nguyên tử: trước đây đặt cứng `toy20_*`, nay lấy theo tên tập.

## Việc tiếp theo (G2, 19/12–10/01; có thể làm sớm)
- [x] `recbole_adapter/train_eval.py`:
  - Huấn luyện với số epoch cố định, chấm (b, τ) trên I \ I_cold.
  - Ghi `runs/<ds>/bt/*.csv` và `run_*.json`; `--curve` chấm valid sau mỗi epoch, dùng cho D19.
  - `make_atomic` ghi `rows_<fold>.txt` để nối mỗi dòng `.inter` với tình huống, và có kiểm tra khớp đích.
- [x] Đối chiếu với RecBole trên **toàn bộ** valid và test của strip, thay vì chỉ 20 tình huống: HR@20 và MRR@20 trùng tới 4 chữ số (RecBole làm tròn 4 chữ số). Phép so tự động chạy ở mọi lần chạy strip.
- [x] Chạy thử trên Diginetica, strip, 1 epoch (RESULTS §5):
  - SR-GNN: 106 s/epoch; BERT4Rec: 56 s/epoch. RAM khoảng 2 GB.
  - Ước tính tinh chỉnh D19 (8 cấu hình × 50 epoch, chấm valid mỗi epoch): SR-GNN khoảng 13 giờ, BERT4Rec khoảng 7 giờ trên Diginetica; Yoochoose khoảng 40% số đó. Tổng khoảng 28 giờ GPU.
  - BERT4Rec sau 1 epoch mới đạt HR@20 = 0,022, so với 0,14 của SR-GNN. Cần xem đường cong khi tinh chỉnh.
- [ ] Push nhánh P0B lên GitHub (`baolong06/MaNguon_2026Nov.19-`, repo công khai): chờ San cấp quyền xác thực. Repo không chứa `doc/` và `SERVER_CHECK.md`.
- [x] `p0b/tune.py` (D19):
  - Lưới 8 cấu hình × 50 epoch, chạy trên strip với seed 1; chỉ chấm valid, không chấm test.
  - Chọn theo HR@20; nếu hòa thì xét MRR@20, rồi epoch nhỏ hơn.
  - Chạy tiếp được khi bị ngắt. Đầu ra: `runs/<ds>/tune/<model>_{curves.csv,selected.json}`.
- [x] Chạy tinh chỉnh trong tmux (skill gpu-run), theo thứ tự Diginetica SR-GNN (khoảng 13 giờ), Diginetica BERT4Rec (khoảng 7 giờ), rồi Yoochoose. Báo `vantien` trước khi chạy.
  - **06/12 05:14: cả 4 job xong** (`complete: true`, 8×50 epoch). Kết quả ở RESULTS §4; GPU đã rảnh.
  - 06/12: San giữ trần 50 epoch. **Đã đóng băng** cấu hình và E* (RESULTS §4, Nhật ký DECISIONS).
  - 05/12 09:08: bắt đầu Diginetica SR-GNN, tmux `p0b_dg_srgnn_tune`, log `runs/logs/diginetica_SRGNN_tune.log`. Epoch 1 trùng đến từng chữ số với lần chạy thử (tái lập được). Mỗi epoch khoảng 115 s; GPU chỉ chạy khoảng 8% vì nút thắt ở CPU (dựng đồ thị SR-GNN).
  - 05/12 09:15: chạy song song Diginetica BERT4Rec, tmux `p0b_dg_bert4rec_tune`. Epoch 1 trùng với lần chạy thử.
  - 05/12 10:15: nối sẵn Yoochoose (tmux `p0b_yc_{srgnn,bert4rec}_tune`, script `runs/logs/chain_yc.sh`). Mỗi mô hình tự bắt đầu trên Yoochoose khi job Diginetica của nó xong và `complete` = true.
  - Khi xong: ghi `runs/<ds>/tune/<model>_selected.json` vào RESULTS §4.
- [x] Đăng ký trước (D28): bản ngắn lưu nội bộ `PREREG.md`, ký 06/12, mốc là commit 0243b64.
- [x] G4: 36 lần chạy chính (`p0b/main.py`): 2 mô hình × 2 tập × seed {1, 2, 3} × strip/keep/ref, với E* đã đóng băng.
  - 06/12 09:23: chạy song song hai tmux `p0b_g4_srgnn` và `p0b_g4_bert4rec`, mỗi hàng đợi chạy Diginetica rồi Yoochoose. Log ở `runs/logs/<ds>_<model>_main.log`. Dự kiến xong khoảng 16–17 giờ cùng ngày.
  - Tái lập: SR-GNN khớp loss của lần tinh chỉnh đến từng chữ số. BERT4Rec khớp ở epoch 1 nhưng lệch từ epoch 2, vì `MaskItemSequence` của RecBole gọi `random.random()` cả trên loader chấm. Việc chấm valid sau mỗi epoch khi tinh chỉnh đã làm lệch chuỗi mask huấn luyện. Điểm chấm không bị ảnh hưởng, các điều kiện trong G4 vẫn chạy cùng một đường mã. **Cần San xác nhận** giữ nguyên cách chạy và ghi điều này vào Deviations (hệ quả: E* của BERT4Rec được chọn trên một quỹ đạo ngẫu nhiên khác).
  - Khi xong: xem `runs/<ds>/main/<model>_seedcheck.json` (D20: ô nào có độ lệch chuẩn > 2% thì chạy thêm seed 4, 5), ghi RESULTS §5, rồi sang G5.
  - **06/12 18:49: đủ 36/36 lần chạy lõi** (RESULTS §5); kiểm tra sau chạy đạt hết. Yoochoose: mọi ô có sd ≤ 2%.
  - Diginetica, theo D20: thêm seed 4, 5 cho SR-GNN strip và BERT4Rec keep (tmux `p0b_g4_d20`, `runs/logs/chain_g4_d20.sh`).
    - SR-GNN strip seed 2 chỉ đạt HR@20 test 0,2786 (seed 1, 3: 0,51–0,52). Loss giảm đều, không có NaN; mô hình thoát vùng phẳng chậm nên đến E* = 11 vẫn chưa hội tụ. Chạy lại (`runs/diginetica_diag/`) cho đúng 0,2786, nên đây là kết quả thật. **Cần San quyết định** có ghi điều này vào Deviations hoặc phần hạn chế hay không; D20 không cho loại seed.
  - **06/12 20:29: seed 4, 5 xong** (RESULTS §5). SR-GNN strip: seed 4, 5 cho 0,5149 và 0,5147, nên seed 2 là ngoại lệ duy nhất (trung bình 5 seed 0,4678, sd 22,6%). BERT4Rec keep: 5 seed, sd 2,16%. D20 dừng ở 5 seed.
- [x] San chốt 2 điểm, ghi vào Nhật ký DECISIONS 06/12 và Deviations: (1) giữ nguyên các lần chạy BERT4Rec; (2) giữ cả 5 seed, thêm phân tích độ nhạy bỏ seed 2.
- [x] G5 (`p0b/g5.py`, 27/27 kiểm thử): `runs/g5/`, kết quả ở RESULTS §1.
  - H1 không được ủng hộ đầy đủ ở cặp nào: Δ_K2 < 0 ở 3/4 cặp; Δ_K1 không âm có ý nghĩa ở cặp nào (BERT4Rec × Diginetica dương).
  - H2 được ủng hộ trên cả hai tập.
  - H4 không được ủng hộ: dấu gap giữ nguyên, nhưng không chứng minh được tương đương ở cặp nào.
- [x] Kiểm toán `p0b-auditor` (06/12): số liệu đúng và không có rò rỉ, nhưng **chưa đạt**. Đã sửa câu chữ trong RESULTS §1 và ghi sha256 đầu vào (`runs/g5/inputs_sha256.txt`).
- [x] 07/12: đã chốt mọi điểm còn treo (Nhật ký DECISIONS 07/12; NCS giao San, San ủy quyền).
  - Tín hiệu dừng: hạ mức diễn giải và báo Δ*_k kèm CI (`did.delta_standardized_ci`, 28/28 kiểm thử). Cả 5 phép được ủng hộ đều vững.
  - D22 đã làm rõ; sha256 đầu vào ghi trong G5; Deviations ở RESULTS §6.
- [x] Kiểm toán lần 2: số liệu đạt (tính lại độc lập Δ*_k, Holm, sha256). Đã sửa câu chữ. San xác nhận Nhật ký 07/12 và đã báo NCS. **07/12: khóa kết quả lõi**, git tag `p0b-ketqua-loi`.
- [ ] SASRec (D17, khám phá):
  - 07/12 08:57: bắt đầu tinh chỉnh D19, tmux `p0b_di_sasrec_tune` và `p0b_yo_sasrec_tune`. Ước tính Diginetica khoảng 7 giờ, Yoochoose khoảng 3 giờ.
  - Tiếp theo: `p0b.main --model SASRec` (3 seed × 3 điều kiện), rồi phân tích SASRec ra thư mục riêng `runs/g5_sasrec/` (không đè `runs/g5/` đã khóa; `confirmatory()` chỉ cho SR-GNN, BERT4Rec), báo `B_valid` của Δ*_k.
- [ ] Bảng khám phá còn thiếu: B5 (lặp B2, B3 với 5 seed và SASRec), A3 (CI theo tình huống so với theo phiên), A5 (Δ_k theo nhóm độ dài phiên).
- [ ] Viết bài: Setup (D04, D31, D32, cách tính p), Results (§1), Deviations và hạn chế (§6).

## Lịch nén
| Giai đoạn | Thời gian | Kết quả đầu ra |
|---|---|---|
| G1 | 04–18/12 | Dữ liệu thật, fingerprint, bảng K0–K3, venv RecBole |
| G2 | 19/12–10/01 | Adapter chạy trên dữ liệu thật; chạy thử và đo thời gian; (b, τ) khớp với RecBole trên 20 tình huống; nháp đăng ký trước |
| G3 | 11–31/01 | Tinh chỉnh (D19), đóng băng cấu hình và E*, **ký đăng ký trước** |
| G4 | 01–28/02 | 36 lần chạy: Diginetica trước, sau đó Yoochoose; chạy qua Tết trong tmux |
| G5 | 01–31/03 | Δ_k, Holm, TOST, phép thử giả; khóa kết quả; SASRec nếu còn GPU |

## Rủi ro và việc đang chờ
- GPU 2080 Ti dùng chung với tài khoản `vantien`. Kiểm `nvidia-smi` trước khi chạy.
- Nếu trễ: giữ RQ-B1 đến RQ-B3 trên Diginetica; chuyển Yoochoose ra sau.
- Nhãn A/C: tài liệu ghi A là anh Thông (phía đích), C là nhóm Task 2 (dữ liệu), nhưng San gọi ngược lại. Luôn gọi nhánh theo nội dung.
