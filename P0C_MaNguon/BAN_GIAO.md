# Bàn giao P0C

**Người phụ trách:** Lương Bảo Long. **Ngày lập tài liệu:** 02/12/2026. **Lần dữ liệu tham chiếu:** 29/11/2026. Đọc cùng [README báo cáo](README.md), đặc biệt phần công bố khác biệt thực thi.

## 1. Phạm vi gói trên Git

Nhánh `P0C` bàn giao `P0C_MaNguon/` cùng README điều hướng ở gốc. Thư mục chứa cả `code_C/` và `p0base/` vì C phụ thuộc gói dùng chung. Các file Python, cấu hình, test, fixture Toy20 và README tác giả được giữ nguyên so với bản nguồn `P0C@d9176be`.

Các bổ sung của lần bàn giao là README báo cáo, tài liệu này và `.gitignore` để loại môi trường, raw/prepared, output mới, cache và file khóa cục bộ. Hai JSON Toy20 đã được theo dõi trong Git trước đó vẫn được giữ. Nhánh không kèm source P0A/P0B, dataset thật, archive kết quả, báo cáo PDF hoặc wrapper bên ngoài của lần thực nghiệm. Danh sách phần lưu riêng ở mục 3 cho biết clone nhánh có và thiếu gì.

Đây là bàn giao mã nguồn và tài liệu kết quả, chưa có bằng chứng người nhận hoặc người hướng dẫn đã nghiệm thu. Không dùng từ “đã duyệt” thay cho kết quả test kỹ thuật.

## 2. Thứ tự đọc và chạy

| Người nhận | Thực hiện | Tiêu chí kiểm nhận |
| --- | --- | --- |
| Thành viên P0C | Đọc README mục 3-6 và chạy test/Toy20 | Hiểu T1/T2, Natural/Cascade/Lost; biết mẫu số C2 và giới hạn C4/C5 |
| P0A/P0B | Chọn dataset, tag, manifest và chính sách cold trước khi import | Log, fold, category và ID map cùng phiên bản; không tự chia lại rồi giữ nhãn kết quả cũ |
| Người phụ trách tổng hợp | Nhận đủ hiện vật lớn ở mục 3 và khóa hash ở mục 7 | Kiểm tra file thực có trên máy nhận; ghi phiên bản protocol được chọn |

Các lệnh môi trường, test và CLI nguyên bản nằm trong [README mục 7](README.md#7-hướng-dẫn-chạy-mã-nguồn). Để tái lập **đúng lần báo cáo**, phải nhận thêm wrapper và config thực chạy; chạy CLI gốc không đủ để chứng minh các thích ứng wrapper đã được tái lập.

## 3. Hiện vật lưu ngoài Git

Các đường dẫn sau là **vị trí trên máy người bàn giao**, không phải đường dẫn có sẵn trên máy mọi thành viên và không phải URL tải công khai. Cần sao chép qua kênh chia sẻ dữ liệu của nhóm khi người nhận cần các hiện vật này.

```text
D:\MaNguon_2026Nov.19-\
  P0C_MaNguon\code_C\data\raw\                 7 tệp nguồn đầy đủ
  P0C_MaNguon\code_C\data\prepared\            Subset YC, provenance, config đã chuẩn bị
  execution_runs\20261129\
    P0C\yc164\                                Đầu ra C và hồ sơ chạy YC
    P0C\dg\                                   Đầu ra C và hồ sơ chạy DG
    P0C\rr\                                   Đầu ra C và hồ sơ chạy RR
    report_tables\                            CSV C1-C5 của 3 bộ
    report_disclosure\                        Giải trình phương pháp v2
    verification\                             Kiểm tra độc lập và audit bổ sung
    C_tests.log                               Kết quả 18 test ngày 29/11
```

Mỗi thư mục `P0C\{ds}` có `execution-runner.py`, `source-and-runtime.json`, `steps.jsonl`, `execution-summary.json`, `configs\{ds}.json`, các CSV/JSON/hình và run log. Wrapper snapshot còn có đường dẫn tuyệt đối của máy chạy. Khi chuyển máy cần điều chỉnh vị trí source/raw/output một cách tường minh, ghi lại thay đổi, giữ các tham số thống kê đã công bố.

Các tài liệu tổng hợp hiện lưu ở:

```text
C:\Users\LuongBaoLong\Desktop\Bao_cao_thuc_nghiem_P0C.pdf
C:\Users\LuongBaoLong\Documents\Codex\2026-11-28\https-github-com-baolong06-manguon-2026nov\outputs\
  Bao_cao_thuc_nghiem_P0ABC_20261129_v2_doi_chieu_ma_goc.pdf
  P0C_Doi_chieu_thong_so_va_thuc_thi_v2.json
  P0C_Dataset_xac_minh_day_du.json
  P0C_Kaggle_dataset_manifest.json
  P0ABC_Ket_qua_20261129_v2_cong_bo_thuc_thi.zip
```

ZIP v2 là gói kết quả **toàn P0ABC** đã có từ trước, chứa log/bảng/hình và tài liệu thực thi; không phải gói tải raw hoặc toàn bộ clean/manifest dung lượng lớn. Nó không được push trong lần bàn giao source P0C này. Nếu nhóm cần riêng kết quả C thì lấy các thư mục `P0C`, `report_tables`, `report_disclosure` và hồ sơ kiểm chứng liên quan; không dùng nhầm các bảng baseline/pilot A/B làm kết quả P0C.

## 4. Hợp đồng đầu ra

Chọn một `dataset` và một `tag` trước khi trao dữ liệu. Mặc định báo cáo là `T1_5`; các tag còn lại là `T1_3`, `T2_3`, `T2_5`.

| Thành phần | Schema/điều kiện | Cách dùng |
| --- | --- | --- |
| `raw_{ds}.csv` | `session_raw,ts,item_raw,cat_raw` | Log **sau reader**, trước làm sạch; không thay thế file raw nhà cung cấp để kiểm hash byte |
| `clean_{ds}_{tag}.csv` | Các cột raw và `fold` | Nguồn event cho đúng nhánh tiền xử lý |
| `manifest_{ds}_{tag}.csv` | `session_raw,start_ts,fold` | Căn cứ phân phiên; T2 có thể đánh dấu `train_dropped` |
| `cold_{ds}_{tag}.csv` | `item_raw,origin` | Danh sách Natural/Cascade/Lost đúng nhánh, không chứa toàn bộ warm item |
| `item_category_{ds}.csv` | `item_raw,category`; thiếu hợp lệ là `unknown` | Map của T1/ngưỡng 5 trong CLI hiện tại; không tự gán là map riêng của T2 |
| `stats_{ds}.json` | `C1`-`C5`, `config`, `reader_info`, `t_cut`, `data_hash`, `per_day`, `log` | Đối chiếu thông số và thống kê |
| Runtime/source record | `source-and-runtime.json`, `steps.jsonl`, runner snapshot | Truy vết thay hàm, môi trường và đường chạy báo cáo |

Điều kiện khi nhận:

- Ghép bằng ID gốc `item_raw` và `session_raw`; lưu dtype và đơn vị `ts` là mili giây.
- T2: `train_dropped` là nhãn ở manifest của phiên đã bị loại khỏi train, không được đưa các phiên đó thành dữ liệu train sử dụng lại.
- Không tính `min_count` chỉ trên train để kiểm T1: T1 lọc theo toàn log; kiểm đúng phạm vi từng nhánh.
- Không dùng category sau cutoff mà bỏ qua chú thích RR, cũng không âm thầm đổi fallback thành `unknown` rồi giữ nguyên bảng coverage.
- Đối chiếu `data_hash` theo hàm `p0c.tables.data_hash`; lưu SHA-256 byte riêng nếu cần kiểm file truyền. Hash ngắn này không khóa cột category.

P0C CLI không xuất ánh xạ ID nội bộ. P0A/P0B phải tạo và bàn giao thêm `item_map`, `session_map` cùng output của pipeline A/B nếu có dùng ID nội bộ; đó không phải tệp sẵn có trong gói đầu ra C.

## 5. Tích hợp với P0A và P0B

Lần thực nghiệm trước dùng YC và DG ở T1 làm nền cho A/B. P0C dùng cold tự nhiên và cold do lọc ở `rho=0`; A/B còn có can thiệp lấy 20% item (`rho=0.2`, seed 4) và bản tham chiếu `rho=0`. Khi bàn giao:

1. Chốt nguồn raw, subset YC, `T1_5` hay nhánh khác và `t_cut`; ghi các khóa định danh ở mục 7.
2. P0A/P0B kiểm log và manifest trước khi can thiệp. Nếu pipeline tạo fold lại, phải so manifest thực; không chỉ dựa vào cùng tỷ lệ 80/10/10.
3. Tạo và khóa ID map, tập cold sau can thiệp, cấu hình P0/reference của A/B; không tráo chúng với cold CSV của P0C.
4. Chuyển category qua `item_raw`, ghi chính sách hợp lệ/missing/fallback. Không suy từ map ID A/B sang ID của C bằng thứ tự dòng.
5. Ghi kết quả đối chiếu và quyết định protocol của nhóm trước khi gộp báo cáo nghiên cứu.

RR hiện có phân tích P0C; lần báo cáo này chưa có thực nghiệm A/B trên RR. Không dùng README để tuyên bố đã huấn luyện các mô hình nơ-ron hoặc đã nghiệm thu toàn dự án.

## 6. Bằng chứng đã có và phần chưa được xác nhận

| Nội dung | Bằng chứng đã có | Giới hạn |
| --- | --- | --- |
| Source P0C nguyên bản | Cây source main/P0C khớp; 21 module C/p0base đã được lưu và kiểm SHA-256 trong hồ sơ chạy | Runtime wrapper có thay hàm; hash source không chứng minh không thay hành vi |
| Test phần mềm | 18 test P0C pass ngày 29/11; tái kiểm source ngày 02/12 đạt 18/18 trong 4,96 giây | Không đồng nghĩa duyệt học thuật hoặc chạy lại dataset thật |
| Đối chiếu C5 | 18/18 phép so trên mặc định | Chỉ sáu đại lượng T1, không toàn event/category/T2 |
| Artifact của lưới | Đã kiểm 12/12 cấu hình | Không thay đối chứng CLI không wrapper đầy đủ |
| Ánh xạ category | 20 item mỗi bộ, 60/60 khớp | Chỉ mẫu kiểm phép tính, chưa kiểm ngữ nghĩa mọi danh mục |
| Bootstrap theo lô | Khớp hàm gốc ở toy và 33 phiên tổng hợp | Chưa chạy CI gốc cấp phát đầy đủ trên cả ba bộ thật |
| Chiếu category RR | Khớp trên 200.000 dòng đầu part1 tại một cutoff | Chưa so full-properties đầu-cuối |
| Nghiệm thu người nhận/giảng viên | Chưa có bằng chứng ghi nhận trong hồ sơ này | Cần xác nhận riêng, không suy ra từ test pass |

Các quyết định còn mở: định nghĩa YC 1/64, chính sách `view`/gap và metadata RR sau cutoff, map category dùng chung T1/5 cho toàn lưới. Nếu thay một quyết định, tạo kết quả mới và cập nhật provenance; không sửa số của lần chạy 29/11 cho khớp một protocol mới.

## 7. Khóa định danh dữ liệu

### 7.1. SHA-256 của 7 tệp nguồn

Đường dẫn dưới đây tương đối với `code_C/data/raw/`. Đây là hash của file đã tải và xác minh cho lần thực nghiệm, không phải bảo đảm mọi lần tải tương lai sẽ có cùng nội dung.

| File | Byte | SHA-256 |
| --- | ---: | --- |
| `yoochoose/yoochoose-clicks.dat` | 1.486.798.186 | `0deaf041a4f60955928fe8430e525a1dbf38e9013c7482420973e4aa492fa762` |
| `diginetica/train-item-views.csv` | 42.664.076 | `0b9edf1b7960bb855a2248972f8ed593f18721f321b976b2077c9f782fb43e38` |
| `diginetica/product-categories.csv` | 1.979.575 | `9e9566e34548e5d1b8d05ed6dd0222fbb8a7b7b2a8a18cdf28c1a4eba8f9e42c` |
| `retailrocket/events.csv` | 94.237.913 | `3745aa83238b1e6d44d8fda209807899f420084398f94ddf745f3cbcfecbf9e7` |
| `retailrocket/item_properties_part1.csv` | 484.315.749 | `30aad5aeca58b2dc27dcc73e1708565f5818e45adb3eb57401f91e87355b0b81` |
| `retailrocket/item_properties_part2.csv` | 408.929.907 | `d5e7d1a91dc40f522aeb596b267e6c87d8aed689a7192d12369cfb165eb987e5` |
| `retailrocket/category_tree.csv` | 14.454 | `94e865eb0a3d48cbbfe3b79079018dd92509315c88f5fd8d00d0b4b5af434f5b` |

Kiểm tra một file trên PowerShell bằng `Get-FileHash -Algorithm SHA256 -LiteralPath '<đường dẫn file>'`. Đối chiếu đủ chuỗi, không chỉ các ký tự đầu.

### 7.2. Subset và output mặc định

YC subset lưu ở `code_C/data/prepared/yoochoose1_64/yoochoose-clicks-1_64.dat`: 22.654.300 byte; SHA-256 `d8b6d691353d3833ffe885f39a94f8d3f228197268998f4a3d644a415fc607d8`; 144.527 phiên, 492.381 event, 18.193 item. Quy tắc là chọn `floor(9249729/64)` phiên gần nhất **trước lọc**, không chọn 1/64 số event.

| Dataset | `t_cut` epoch ms T1/5 | `data_hash` T1/5 | Phiên train / valid / test |
| --- | ---: | --- | --- |
| `yc164` | 1411921399613 | `4682cf31f2d9d885` | 80.028 / 10.004 / 10.004 |
| `dg` | 1463011318165 | `eafa42187df10f95` | 163.249 / 20.406 / 20.406 |
| `rr` | 1439835841871 | `310e2345efd00fe4` | 242.901 / 30.363 / 30.363 |

### 7.3. Mẫu biên bản người nhận điền

| Trường | Cách ghi |
| --- | --- |
| Người nhận, ngày nhận | Ghi tên và ngày thực tế, chưa tự đánh dấu đã nhận |
| Commit source và nhánh | SHA đầy đủ của bản clone từ `P0C` |
| Dataset/version và raw SHA-256 | Dẫn bảng trên và ghi kết quả kiểm file thực nhận |
| Tag/cutoff/data_hash | Đúng nhánh đã chọn; tách hash byte và hash chuẩn hóa |
| Runner | Gốc CLI hoặc wrapper snapshot, môi trường và thay đổi đường dẫn |
| Category policy | YC hợp lệ, DG missing, RR cutoff/fallback và phạm vi map |
| Manifest/ID map/cold set A/B | Đường dẫn file thực nhận và hash tương ứng nếu tích hợp |
| Test/đối chiếu đã làm | Kết quả thực chạy trên máy nhận, không sao trạng thái cũ thành kết quả mới |
| Quyết định còn mở | Ai chốt, policy được chọn, có cần chạy lại hay không |

Sau khi điền và kiểm hiện vật, người nhận có thể xác nhận bàn giao kỹ thuật. Việc chấp thuận thiết kế nghiên cứu vẫn cần quyết định riêng của nhóm/người hướng dẫn.
