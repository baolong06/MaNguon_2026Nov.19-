# DECISIONS — giao thức P0B đã chốt

Đây là nguồn sự thật duy nhất. Chốt ngày 04/12/2026: NCS Tiến ủy quyền cho San chốt. Mã và cấu hình phải theo tệp này.

Quy tắc khi muốn đổi:
- Thêm một dòng vào mục Nhật ký ở cuối tệp, không sửa lặng lẽ.
- Sau khi ký đăng ký trước (D28), mọi thay đổi phải ghi vào mục "Deviations" của bài.

## A. Dữ liệu
| # | Quyết định |
|---|---|
| D01 | Diginetica là tập chính, Yoochoose 1/64 là tập phụ. Bài B không dùng RetailRocket. |
| D02 | Dữ liệu thô nằm trong `data_raw/`, mã sha256 ghi trong `data_raw/README.md`. Diginetica chỉ dùng `train-item-views.csv`. Yoochoose chỉ dùng `yoochoose-clicks.dat`. Không gộp các click lặp liên tiếp. |
| D03 | Thời điểm click: Yoochoose dùng `timestamp`; Diginetica dùng `eventdate` (đổi ra ms) cộng `timeframe`. Nếu hai click trùng thời điểm thì giữ thứ tự dòng trong tệp (sắp xếp ổn định). `start_ts` của phiên là thời điểm click sớm nhất. |
| D04 | Yoochoose 1/64: trên toàn bộ `yoochoose-clicks.dat`, sắp các phiên theo (`start_ts`, `session_id`), giữ ⌊N/64⌋ phiên cuối (N = 9.249.729, giữ 144.527 phiên). Cắt trước khi lọc. Định nghĩa này khác bản 1/64 của SR-GNN (vốn cắt trên tập train), nên phải ghi rõ trong phần Setup. |
| D05 | Lọc trên toàn log, trước khi chia: lặp cho đến khi ổn định, giữ sản phẩm xuất hiện ≥ 5 lần và phiên có ≥ 2 click. Thứ tự "lọc rồi chia" theo cách làm phổ biến trong tài liệu; bài C đo độ nhạy của lựa chọn này. |

## B. Chia và sản phẩm mới
| # | Quyết định |
|---|---|
| D06 | Chia theo thời gian, đếm theo phiên. Sắp phiên theo (`start_ts`, `session_raw`); mỗi phiên nằm trọn trong một fold. Kích thước, với n là số phiên: n_test = n_valid = `(n + 5) // 10` (số nguyên, làm tròn nửa lên); n_train = n − n_valid − n_test. Không dùng `round()` của Python vì nó làm tròn kiểu ngân hàng. |
| D07 | I_cold: rút ngẫu nhiên đều trên tập sản phẩm sau lọc, k = `(2·|I| + 5) // 10` (tức ρ = 0,2), dùng `numpy.random.default_rng(4)`. Giữa các nhánh, trao đổi I_cold bằng danh sách id gốc (`cold_items.csv`); seed chỉ để ghi lại. |
| D07a | Sản phẩm bị rút mà không có lượt train nào cả khi ρ = 0 (tức chỉ xuất hiện sau mốc chia) được gán nhãn `natural` (natural ưu tiên hơn sampled). I_cold không đổi. Báo cáo ρ thực tế = \|sampled\| / \|I\| (`rho_effective` trong `split_config.json`). |
| D08 | Xóa I_cold khỏi train; phiên train còn dưới 2 click thì bỏ. Nhãn nguồn của sản phẩm mới: `sampled` (được rút), `natural` (chỉ xuất hiện sau mốc chia), `cascade` (mất hết lượt train vì phiên chứa nó bị bỏ). |
| D09 | Tham chiếu ρ = 0: dùng đúng manifest của P0 (phiên train bị bỏ ở D08 vẫn tính là train) và giữ I_cold trong train. |
| D10 | Nhóm đích theo số lần xuất hiện trong train P0: cold = 0; near-cold 1–2; long-tail 3–10; warm > 10. |
| D11 | Đối chiếu bộ chia theo hai lớp, so nội dung chứ không so byte CSV (vì CRLF và LF khác nhau). (a) Giữa các nhánh cùng dùng p0base: so `hash_manifest` và `hash_cold`. (b) Với mã độc lập: dùng `fingerprint` gồm số phiên mỗi fold, \|I\|, \|I_cold\| theo nguồn, số tình huống test, số tình huống có đích cũ, cùng sha256 của ba danh sách đã sắp: `item_raw`; (`session_raw`, fold); (`item_raw`, nguồn). |

## C. Tình huống, tầng, điều kiện
| # | Quyết định |
|---|---|
| D12 | Tình huống: mỗi tiền tố của một phiên valid hoặc test, đích là click kế tiếp. Chỉ giữ tình huống có đích ∉ I_cold; loại trước khi phân tầng. Tình huống có đích là sản phẩm mới thuộc bài A. |
| D13 | Tầng, với c là số sản phẩm mới trong tiền tố dài t: K0 khi c = 0; K3 khi c = t; K2 khi sản phẩm cuối là mới và c < t; K1 cho các trường hợp còn lại. Tầng chỉ do dữ liệu quyết định. Q-strip ở K3 cho tiền tố rỗng, ghi N/A. |
| D14 | Q-strip là điều kiện chính cho H1 và H2. Q-keep là khám phá: mã mới có trong từ vựng nhưng chỉ được học như mẫu âm. Q-strip: mã mới không có trong bất kỳ tệp nào đưa vào RecBole. Q-keep: mã mới bắt buộc có mặt. |
| D15 | Mọi điều kiện xếp hạng toàn bộ trên cùng tập ứng viên I \ I_cold. Hòa tính theo kỳ vọng. Mỗi tình huống lưu cặp (b, τ); chỉ số tính từ cặp này. |
| D16 | Chỉ số chính: HR@20. Chỉ số phụ: MRR@20. Báo thêm @10. |

## D. Mô hình và huấn luyện
| # | Quyết định |
|---|---|
| D17 | Phần lõi: SR-GNN và BERT4Rec trên RecBole 1.2.1. Phần mở rộng: SASRec. M-last và M-all chỉ dùng để kiểm dây chuyền, không đưa vào bảng chính. |
| D18 | San tự chạy cả ba điều kiện: 2 mô hình × 2 tập × 3 seed × 3 điều kiện = 36 lần. TS5 của bài A, nếu có, chỉ dùng để đối chiếu chéo. Quyết định này thay R5 cũ ("cấu hình lấy từ TS4"). |
| D19 | Tinh chỉnh trên valid của Q-strip, seed 1, cùng ngân sách cho mọi cặp (mô hình, tập): 8 cấu hình = lr {1e-3, 3e-4} × hidden {64, 128} × điều chuẩn {SR-GNN: l2 1e-5, 1e-4; BERT4Rec: dropout 0,2, 0,5}. Tối đa 50 epoch; chọn theo HR@20 trên valid. Sau đó đóng băng cấu hình và E* (epoch tốt nhất). Không tinh chỉnh theo điều kiện, không chọn theo test. |
| D20 | Chạy chính với số epoch cố định E* cho mọi điều kiện và seed, không dừng sớm, để chỉ có thao tác trên sản phẩm mới thay đổi giữa các điều kiện. Dùng fp32 và `reproducibility: True`. Seed lõi {1, 2, 3}; seed mở rộng {1, …, 5}. Nếu ở một ô, độ lệch chuẩn HR@20 qua 3 seed vượt 2% tương đối thì chạy 5 seed cho ô đó. |
| D31 | BERT4Rec dùng lớp con `BERT4RecP0B` trong `recbole_adapter`. Lớp này chỉ ghi đè phần chấm (`reconstruct_test_data`, `predict`, `full_sort_predict`): đặt [MASK] ngay sau sản phẩm cuối của tiền tố và lấy đầu ra tại vị trí [MASK]; chỉ dịch trái một ô khi chuỗi đã đầy. Phần huấn luyện giữ nguyên. Lý do: bản 1.2.1 luôn bỏ sản phẩm đầu, nên tiền tố dài 1 chỉ còn [MASK]. Không sửa thư viện. Phần Setup phải nêu điều này. |
| D32 | `MAX_ITEM_LIST_LENGTH` = 50. Adapter cắt mọi `item_id_list` (train, valid, test; cả ba điều kiện) để giữ 50 sản phẩm cuối. Với Q-strip, cắt sau khi đã xóa sản phẩm mới. Không dùng `seq_len` của RecBole vì nó giữ phần đầu. Tầng K0–K3 vẫn tính trên tiền tố đầy đủ. |

## E. Thống kê và giả thuyết
| # | Quyết định |
|---|---|
| D21 | Lấy trung bình φ của từng tình huống qua các seed trước. Sau đó d = φ_q − φ_ref; D_k = trung bình d trên tầng k; Δ_k = D_k − D_K0. Không gọi Δ_k là hiệu ứng nhân quả nếu chưa nêu giả định. |
| D22 | CI 95% bằng bootstrap theo phiên, B = 10.000, phân vị, seed 0. Giá trị p hai phía bằng hoán vị đổi dấu theo phiên, 10.000 lần. Cài đặt theo `p0b/stats_b.py`. |
| D23 | Họ khẳng định gồm 10 phép, hiệu chỉnh Holm với α = 0,05. H1 gồm 8 phép: Δ_K1 < 0 và Δ_K2 < 0, cho 2 mô hình × 2 tập. H1 giữ dạng có hướng, không đổi sang dạng độ lớn. H2 gồm 2 phép: với SR-GNN, Δ_K2 − Δ_K1 < 0, trên 2 tập. Một phép được ủng hộ khi ước lượng < 0 và p sau Holm < 0,05. |
| D24 | H4 gồm hai phần. (a) Gap warm − (long-tail ∪ near-cold) trên K0–K2 có cùng dấu dưới Q-strip và Q-keep, và CI 95% của cả hai gap không chứa 0. (b) TOST với ε = 0,01 tuyệt đối trên HR@20: CI 90% của trung bình (φ_strip − φ_keep) trên K1 ∪ K2 nằm trong (−0,01; 0,01). |
| D25 | Phần khám phá, không dùng để khẳng định: H3, RQ-B4, Q-keep trong H1–H2, ablation A1–A6, SASRec. Phép thử giả trên K0 làm theo file 06. |

## F. Quy trình và phạm vi
| # | Quyết định |
|---|---|
| D26 | Một venv riêng cho mọi bước (tiền xử lý, kiểm thử, huấn luyện): `P0B_MaNguon/code_B/.venv`, tạo bằng uv, không dùng venv chung của lab. Phiên bản: Python 3.11.18, torch 2.5.1+cu124 (không lên 2.6 vì `torch.load` của RecBole sẽ lỗi), recbole 1.2.1, numpy 1.26.4, pandas 2.2.3. Danh sách đầy đủ nằm trong `requirements.lock`. Cài lại bằng `uv venv .venv --python 3.11 --managed-python && uv pip install -r requirements.lock --index-url https://download.pytorch.org/whl/cu124 --extra-index-url https://pypi.org/simple`. |
| D27 | Mỗi lần chạy sinh `runs/run_<config_hash>_<result_hash>.json`, ghi khóa băm dữ liệu, tầng và tệp nguyên tử (R7). `RESULTS.md` chỉ chép số từ tệp trong `runs/`, kèm đường dẫn. |
| D28 | Ký đăng ký trước (văn bản ở file 06, cập nhật theo D01–D25) trước khi chạy chính; hạn 31/01/2027. |
| D29 | Ngoài phạm vi bài B: danh mục và Cat-Pop phía đầu vào (thuộc P2); quét ρ (P3); che (P1). Không viết "first" trước khi kiểm tra văn liệu. |
| D30 | `p0base` là gói chung. Mọi thay đổi phải nâng phiên bản (v1.2 cho D06 và D07; v1.2.1 cho D07a), ghi vào Nhật ký và báo các nhánh khác. |

## Nhật ký
- 04/12/2026: chốt D01–D30. San chốt, NCS Tiến ủy quyền. Các điểm đã chốt: Q-02-1 giữ H1 có hướng; Q-02-2 đến Q-02-5 theo đề xuất; điều kiện chính là Q-strip; số epoch cố định E*. D06 thay `round()` bằng làm tròn nửa lên (với toy20 thì kết quả không đổi).
- 04/12/2026: D26 chuyển sang một venv riêng duy nhất; venv đã tạo xong, 16/16 kiểm thử toy20 đạt, GPU nhận được.
- 04/12/2026: p0base v1.2 triển khai D06, D07 (`round_half_up`). toy20 không đổi khóa băm. Cần báo các nhánh dùng p0base (D30): với n tận cùng bằng 5, kích thước fold lệch 1 so với v1.1.
- 05/12/2026: San chọn cách B cho lỗi kiểm tra 8 → thêm D07a; p0base v1.2.1. toy20 không đổi khóa băm. Diginetica: 54 item đổi sang natural, ρ thực tế 0,1987.
- 05/12/2026: kiểm RecBole 1.2.1 trên toy20, San chốt D31 (sửa BERT4Rec bằng lớp con) và D32 (giữ 50 sản phẩm cuối).
- 06/12/2026: tinh chỉnh D19 xong cho 4 cặp. San giữ trần 50 epoch (không nâng dù BERT4Rec chưa bão hòa hẳn; lợi ước tính ≤ 0,01 HR@20). Đóng băng cấu hình và E* theo `runs/<ds>/tune/<model>_selected.json` (RESULTS §4). Phần hạn chế của bài phải nêu điều này.
- 06/12/2026: San chọn đăng ký trước dạng ngắn, lưu nội bộ (D28): `PREREG.md`, ký 06/12/2026 trước G4, mốc là commit chứa tệp. Làm rõ D20: ô = (mô hình, tập, điều kiện); độ lệch chuẩn mẫu (n − 1) của HR@20 test qua seed.
- 06/12/2026: San chốt hai điểm sau G4, cả hai ghi vào mục Deviations của bài. (1) BERT4Rec: giữ nguyên các lần chạy chính. Khi tinh chỉnh, việc chấm valid sau mỗi epoch làm `MaskItemSequence` tiêu thêm số ngẫu nhiên, nên E* được chọn trên một quỹ đạo ngẫu nhiên khác với lần chạy chính. Không chạy lại. (2) SR-GNN strip ở Diginetica, seed 2 (HR@20 test 0,2786; đã chạy lại và cho đúng số này): phân tích chính giữ cả 5 seed theo D20. Báo thêm một phân tích độ nhạy bỏ seed 2, gắn nhãn khám phá, không đưa vào họ khẳng định.
- 07/12/2026: NCS Tiến giao San quyền quyết định; San ủy quyền cho Claude chốt các điểm còn treo sau kiểm toán G5. Đã chốt:
  - (1) **Tín hiệu dừng của phép thử giả** (file 06 mục 8: hiệu warm − long-tail ở K0 lớn hơn |Δ_k| ở 3 cặp). Giữ nguyên họ khẳng định và quy tắc quyết định của PREREG, không đổi sau khi đã thấy kết quả. Hạ mức diễn giải như sau:
    - (a) Không dùng lời nhân quả cho Δ_k.
    - (b) Báo Δ*_k (chuẩn hóa theo nhóm đích, CI bootstrap theo phiên: `did.delta_standardized_ci`) cạnh mọi phép khẳng định.
    - (c) Một phép được ủng hộ chỉ gọi là "vững" khi Δ*_k cùng dấu và CI 95% của Δ*_k không chứa 0. Nếu không, ghi "ủng hộ theo đăng ký, nhạy với thành phần nhóm đích".
  - (2) **Làm rõ D22**, khớp với PREREG mục 7 và file 06 mục 6: p của Δ_k và của Δ_K2 − Δ_K1 là p bootstrap hai phía theo phiên; p đổi dấu chỉ dùng cho hiệu ghép cặp trên cùng tình huống (D_k, strip − keep).
  - (3) **Runlog:** không nâng p0base. G5 ghi `runs/g5/inputs_sha256.txt` (tầng, `.inter`, bt test) và khóa băm tổng trong `run_*.json`.
  - (4) **Danh sách Deviations** của bài nằm ở RESULTS §6.
  - (5) **SASRec** (D17, khám phá): tinh chỉnh theo D19, rồi chạy 3 seed × 3 điều kiện theo D20; không vào họ khẳng định.
- 07/12/2026: San trực tiếp đọc và xác nhận các quyết định (1)–(5) của Nhật ký 07/12. San xác nhận đã báo NCS Tiến về tín hiệu dừng của phép thử giả (3 cặp; hiệu warm − long-tail ở K0: 0,019 / 0,037 / 0,041). **Khóa kết quả lõi** (RESULTS §1, §6; `runs/g5/`) tại git tag `p0b-ketqua-loi`. Sau mốc này, mọi thay đổi kết quả lõi phải ghi vào RESULTS §6.
