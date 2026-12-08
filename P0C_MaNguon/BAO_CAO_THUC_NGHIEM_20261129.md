> Tài liệu thực nghiệm ngày 29/11/2026, biên soạn ngày 02/12/2026. Bản bàn giao hiện hành và nhiệm vụ 1–3 xem [README](README.md) và [BAN_GIAO_V1](BAN_GIAO_V1.md).

# Báo cáo P0C - Tiền xử lý và đặc trưng hóa dữ liệu

**Phụ trách:** Lương Bảo Long. **Dữ liệu:** Yoochoose 1/64, Diginetica, RetailRocket. **Lần thực nghiệm:** 29/11/2026. **Cập nhật bàn giao:** 02/12/2026.

Bản này tổng hợp báo cáo P0C 10 trang do người phụ trách cung cấp, báo cáo thực nghiệm P0ABC v2 52 trang và các tệp kết quả của lần chạy. Nội dung phương pháp đã được bổ sung theo phần công bố thực thi ở trang 4-10 của bản v2. Việc cập nhật README không phải một lần thực nghiệm dữ liệu thật mới.

## Mục lục

1. [Phạm vi và trạng thái](#1-phạm-vi-và-trạng-thái)
2. [Cấu trúc mã nguồn](#2-cấu-trúc-mã-nguồn)
3. [Quy trình và định nghĩa](#3-quy-trình-và-định-nghĩa)
4. [Thông số gốc và khác biệt thực thi](#4-thông-số-gốc-và-khác-biệt-khi-thực-thi)
5. [Dữ liệu đầu vào](#5-dữ-liệu-đầu-vào)
6. [Kết quả C1-C5](#6-kết-quả-c1-c5)
7. [Hướng dẫn chạy mã nguồn](#7-hướng-dẫn-chạy-mã-nguồn)
8. [Đầu ra và bàn giao](#8-đầu-ra-và-bàn-giao)
9. [Giới hạn và quyết định cần chốt](#9-giới-hạn-và-quyết-định-cần-chốt)
10. [Nguồn kiểm chứng](#10-nguồn-kiểm-chứng)

## 1. Phạm vi và trạng thái

P0C trả lời các câu hỏi về dữ liệu mà P0A/P0B sẽ dùng: log còn bao nhiêu phiên và sản phẩm sau lọc, sản phẩm cold xuất hiện từ đâu, tiền xử lý làm thay đổi mức cold như thế nào, và danh mục có đủ tin cậy để phân tích hay không. P0C không huấn luyện mô hình, không tính HR/MRR/NDCG, không rút ngẫu nhiên sản phẩm cold; phạm vi C dùng `rho = 0`.

| Hạng mục | Trạng thái của lần chạy 29/11/2026 |
| --- | --- |
| Ba bộ dữ liệu thật | P0C hoàn tất cả 3 bộ |
| Lưới độ nhạy | 2 thứ tự x 2 ngưỡng x 3 bộ = 12 cấu hình; đã kiểm tra đầu ra |
| Kiểm thử phần mềm P0C | 18/18 test đạt ở lần thực nghiệm |
| Đối chiếu C5 | 6 phép so mỗi bộ, tổng 18/18 khớp trên T1/ngưỡng 5 |
| Kiểm tra ánh xạ danh mục | Lấy mẫu 20 sản phẩm mỗi bộ, tổng 60/60 khớp phép tính độc lập |
| Chạy tham chiếu nguyên bản đầu-cuối trên cả 3 bộ | Chưa thực hiện; các kết quả công bố dùng wrapper như mục 4 |
| Chấp thuận protocol ở cấp nghiên cứu | Chưa có bằng chứng xác nhận cuối cùng cho các quyết định còn mở ở mục 9 |

Kiểm tra khi chuẩn bị bàn giao ngày **02/12/2026**: chạy lại bộ test nguyên bản trên bản sao source, **18 passed in 4.96s**; đối chiếu 33 file gốc trong `P0C_MaNguon` với bản checkout nguồn và kiểm 21 liên kết nội bộ của tài liệu. Không chạy lại ba dataset ở lần cập nhật README này.

Nguồn của lần chạy là `main@b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c`. Khi chuẩn bị bàn giao, toàn bộ cây `P0C_MaNguon` của commit đó khớp với bản gốc trên nhánh `P0C@d9176be`. Tài liệu và quy tắc bỏ qua file sinh ra được bổ sung; các module Python, JSON cấu hình, test, fixture và README mã nguồn ban đầu được giữ nguyên.

## 2. Cấu trúc mã nguồn

```text
P0C_MaNguon/
  README.md                   Báo cáo này
  BAN_GIAO.md                 Hướng dẫn nhận và tích hợp
  p0base/                     Gói dùng chung đặt cạnh code_C
  code_C/
    README.md                 README gốc ngày 19/11/2026
    configs/                  yc164.json, dg.json, rr.json và cấu hình toy
    data/toy20/               Fixture nhỏ đã có trong nguồn
    p0c/
      readers.py              Đọc, chuẩn hóa log, cắt phiên RR, metadata
      clean.py                T1/T2, manifest và mốc cắt
      coldcount.py            Natural/Cascade/Lost, đích cold và bootstrap
      describe.py             Thống kê C1 và độ tập trung tần suất
      category.py             Danh mục C4, độ phủ và số item/category
      crosscheck.py           Cài đặt đối chiếu độc lập T1, bảng C5
      tables.py               Gom C1-C5, data_hash và run log
      figures.py              Hàm vẽ các hình C1-C4
      run_dataset.py          Điểm vào cho dữ liệu thật
      run_toy.py              Điểm vào ví dụ Toy20
    tests/                    18 test có sẵn
    runs/                     Hai JSON Toy20 gốc đã được theo dõi trong Git
```

`p0c/__init__.py` đưa thư mục cha chứa `p0base` vào `sys.path`. Vì vậy phải bàn giao cả `code_C/` và `p0base/`; chỉ sao chép thư mục Python `p0c/` sẽ thiếu phần dùng chung. Biến `P0BASE_DIR`, nếu dùng, trỏ đến **thư mục chứa** gói `p0base`, không phải vào chính gói đó.

## 3. Quy trình và định nghĩa

### 3.1. Từ dữ liệu thô đến C1-C5

1. Đọc nguồn thành bốn cột `session_raw`, `ts`, `item_raw`, `cat_raw`. Thời gian chuẩn hóa là epoch mili giây.
2. Chạy mặc định T1/ngưỡng 5 để có log sạch, manifest và `t_cut`.
3. Dựa vào log trước lọc và dữ liệu sau lọc để phân loại nguồn gốc sản phẩm cold.
4. Tính C1, C2, C4, C5 cho mặc định; chạy lưới T1/T2 với ngưỡng 3/5 để tạo C3.
5. Tính CI cho tỷ lệ đích Natural trên test bằng bootstrap theo phiên; xuất CSV, JSON, hình và run log.

### 3.2. T1 và T2

| Quy trình | Các bước | Điều cần lưu ý |
| --- | --- | --- |
| `T1 = filter_then_split` | Lọc lặp trên toàn log, rồi chia theo thời gian | Ngưỡng tần suất tính trên toàn log sạch, không chỉ train |
| `T2 = split_then_filter` | Bỏ phiên ngắn trên log đầu vào, chia theo thời gian, lọc lặp chỉ trên train | Validation/test giữ nguyên sau chia; manifest đánh dấu phiên train bị mất là `train_dropped` |

Bộ lọc bỏ phiên có ít hơn `min_len` tương tác, bỏ sản phẩm có tần suất dưới `min_count`, rồi tiếp tục loại phiên vừa ngắn đi; lặp đến ổn định. `min_count` đếm số tương tác, không đếm số người hay số phiên. Số vòng không bị khóa trước: T1/ngưỡng 5 ghi nhận lần lượt 4, 5, 6 vòng cho YC, DG, RR.

Việc chia sắp phiên theo `(thời điểm bắt đầu, ID phiên)`, giữ trọn mỗi phiên trong một fold. `n_valid = round(0.1*n)`, `n_test = round(0.1*n)` theo Python `round`; train nhận phần còn lại. Đây là chia theo **thứ tự bắt đầu phiên**, không phải cắt từng event bằng một timestamp toàn cục. Một phiên bắt đầu sớm vẫn có thể chứa event muộn hơn mốc cắt.

### 3.3. Natural, Cascade và Lost

Đặt `R` là tập sản phẩm trong mọi phiên gốc bắt đầu **trước** `t_cut`; `F` là tập sản phẩm còn trong train cuối; `E` là tập sản phẩm ở validation hoặc test sạch. `t_cut` là thời điểm bắt đầu phiên validation đầu tiên của quy trình đang xét.

| Nhóm | Định nghĩa theo tập hợp | Ý nghĩa |
| --- | --- | --- |
| Natural | `E - R` | Có trong đánh giá, chưa có trong phần lịch sử gốc trước mốc cắt |
| Cascade | `(E giao R) - F` | Đã có trong lịch sử gốc nhưng bị lọc mất khỏi train cuối |
| Lost | `(R - F) - E` | Mất khỏi cả train cuối và tập đánh giá sạch |

`natural_raw_removed` theo dõi riêng sản phẩm mới trong phần đánh giá gốc nhưng mất khỏi đánh giá sau làm sạch. Không cộng nó vào Natural còn lại.

Các số Natural/Cascade trong bảng đếm **ID sản phẩm duy nhất trên validation hợp test**. C2 đích cold lại đếm **tình huống dự đoán trên test**: phiên `[A,B,C]` tạo `[A] -> B` và `[A,B] -> C`. Phiên dài `L` cho `L-1` tình huống. Hai loại mẫu số này không được thay thế cho nhau.

## 4. Thông số gốc và khác biệt khi thực thi

**Cách mô tả chính xác:** Kết quả được tạo từ nguồn P0C commit `b2c42fd` với các thông số giữ như bảng dưới, qua wrapper ghi log và các thích ứng bộ nhớ đã công bố. File nguồn gốc không bị sửa, nhưng có thay hàm trong tiến trình. Chưa có đối chứng nguyên bản đầu-cuối trên đủ ba dữ liệu thật.

### 4.1. Thông số giữ nguyên trên cả ba bộ

| Thông số | Mã nguồn/cấu hình gốc | Thực nghiệm |
| --- | --- | --- |
| `min_len` | 2 | 2 |
| `min_count` mặc định | 5 | 5 |
| `grid_thresholds` | `[3,5]` | `[3,5]` |
| `grid_orders` | `filter_then_split`, `split_then_filter` | Đủ cả hai |
| Chia train/validation/test | Mặc định `0.8/0.1/0.1` trong nguồn | Giữ nguyên cách sắp và làm tròn |
| `bootstrap_B` | 10.000 | 10.000 |
| Seed bootstrap | 0 được truyền từ `main` | 0 |
| `alpha`, `kind`, fold của CI | `0.05`, `natural`, `test` | CI 95% cho đích Natural trên test |
| Đơn vị resample | Phiên, có hoàn lại | Giữ mọi tình huống cùng phiên trong cùng cụm |
| Can thiệp cold ngẫu nhiên | Không có trong P0C | `rho = 0`; không dùng `rho=0.2` của thí nghiệm A/B |

### 4.2. Ma trận thay đổi so với cách gọi CLI gốc

| Khác biệt thực thi | Yoochoose 1/64 | Diginetica | RetailRocket |
| --- | --- | --- | --- |
| Wrapper bên ngoài bao quanh `run_dataset.main` | Có | Có | Có |
| Thay `coldcount.target_share_ci` bằng bản sinh index theo lô | Có | Có | Có |
| Tạo subset trước `main`; `yc_fraction: 64 -> null` | Có | Không | Không |
| Đọc hai file properties theo lô 100.000, chỉ giữ `categoryid` | Không | Không | Có |
| Ép `property`, `value` thành pandas `string` tại bước trên | Không | Không | Có |
| Đổi input paths thành tuyệt đối, `out_dir` sang vùng chạy riêng | Có | Có | Có |
| Ghi `steps.jsonl`, thời gian, RSS và hash nguồn | Có | Có | Có |
| Gọi thêm hàm vẽ C3 và xuất CSV theo ngày sau `main` | Có | Có | Có |
| Môi trường khác phiên bản README gốc | Có | Có | Có |

**Bootstrap:** nguồn tạo toàn bộ mảng index `(B,m)`, wrapper tạo theo lô với `batch = max(1,min(64,4000000//m))`, rồi tính cùng tỷ lệ và phân vị. Giữ `B=10000`, seed 0, alpha 0.05. Đã so bằng nhau với hàm gốc trên Toy20 (`B=2000`) và 33 phiên tổng hợp (`B=1001`, seed 17). Chưa so CI bằng bản gốc cấp phát đầy đủ trên cả ba bộ thật.

**Yoochoose:** nguồn định lấy `floor(n_session/64)` phiên gần nhất theo `(start_ts, session_raw)` trước lọc. Lần chạy tạo subset ngoài `main`, giữ quy tắc chọn đó, rồi đặt `yc_fraction=null` để không lấy 1/64 thêm lần nữa. Subset có 144.527 phiên, 492.381 event, 18.193 item. Chưa có đối chứng đầu-cuối giữa hai đường đọc full log và đọc subset qua `main` nguyên bản.

**Diginetica:** giữ reader views/category của nguồn, không có bước lấy subset hoặc phép chiếu properties của RR. Những khác biệt chung về bootstrap, wrapper, môi trường và đường dẫn vẫn áp dụng.

**RetailRocket:** chỉ thay việc nạp hai file properties; vẫn quét đủ 20.275.902 dòng và giữ 788.214 dòng `categoryid`. Hàm gốc `category_at` và `n_category_changes` tiếp tục xử lý phần đó. Phép so với cách đọc gốc trên 200.000 dòng đầu part1, tại một cutoff, cho ánh xạ và số item đổi category khớp nhau; đó là kiểm tra trên mẫu, chưa phải đối chứng full properties đầu-cuối.

Các thao tác trên là **thay hàm trong tiến trình (monkey patch)**, dù hash các file Python gốc không thay đổi. Danh sách `runtime_adaptations` cũ là mô tả chung; mục nói về RR không được hiểu là đã áp phép chiếu properties cho YC/DG.

### 4.3. Môi trường

| Thành phần | README gốc ghi | Môi trường lần thực nghiệm |
| --- | --- | --- |
| Python | 3.13.17 | 3.11.9 |
| NumPy | 2.5.5 | 1.26.4 |
| pandas | 3.1.1 | 2.3.3 |
| matplotlib | 3.11.2 | 3.11.0 |
| pytest | 9.2.0 | 9.0.3 |

Cột README là thông tin của tài liệu gốc, không phải xác nhận đã cài hoặc tái kiểm các phiên bản đó. Các test đã đạt trên môi trường thực nghiệm; chưa có đối chứng toàn bộ kết quả giữa hai môi trường.

## 5. Dữ liệu đầu vào

| Bộ dữ liệu | Nguồn đã khóa của lần tải | Tệp cần dùng |
| --- | --- | --- |
| Yoochoose | [chadgostopp/recsys-challenge-2015](https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015), version 1 | `yoochoose-clicks.dat` |
| Diginetica | [profalbusdumbledore/diginetica-dataset](https://www.kaggle.com/datasets/profalbusdumbledore/diginetica-dataset), version 1 | `train-item-views.csv`, `product-categories.csv` |
| RetailRocket | [retailrocket/ecommerce-dataset](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset), version 2 | `events.csv`, hai `item_properties_part*.csv`, `category_tree.csv` |

Tổng 7 file nguồn là **2.518.939.860 byte**; lần chuẩn bị đã xác minh SHA-256 cả 7. Ba hash YC/DG khớp manifest raw của nhóm đã lưu trên máy. Đây là xác minh định danh file; không có nghĩa bản processed cũ và bản hiện tại có cùng phép lọc hoặc cùng split. Xem [hash đầy đủ trong bàn giao](BAN_GIAO_V1.md#du-lieu-ngoai-git).

| Đầu vào sau reader, trước lọc | Event | Phiên | Item |
| --- | ---: | ---: | ---: |
| YC subset 1/64 | 492.381 | 144.527 | 18.193 |
| Diginetica | 1.235.380 | 310.324 | 122.993 |
| RR chỉ `view`, sau cắt phiên | 2.664.312 | 1.756.275 | 234.838 |

YC đầy đủ trước lấy subset có 33.003.944 event và 9.249.729 phiên. RR đầy đủ có 2.756.101 event thuộc nhiều loại; không nhầm số đó với số `view` P0C dùng. Tỷ lệ loại event từ đầu vào reader đến T1/ngưỡng 5 lần lượt khoảng 12,55%, 19,93%, 59,67%.

Quy tắc RR giữ nguyên: chỉ `view`; sắp theo visitor, timestamp, item; gap **lớn hơn** 30 phút mở phiên mới, đúng 30 phút vẫn cùng phiên. DG dùng dấu `;`, thời gian được dựng từ `eventdate + timeframe` theo reader gốc.

## 6. Kết quả C1-C5

Các bảng mặc định bên dưới là **T1 / min_count=5**. Số đếm dùng dấu chấm tách hàng nghìn, số thập phân dùng dấu phẩy. Các hash là chuỗi định danh nguyên văn.

### 6.1. C1 - Quy mô và phân bố

| Chỉ số | YC 1/64 | Diginetica | RetailRocket |
| --- | ---: | ---: | ---: |
| Event sạch | 430.565 | 989.204 | 1.074.426 |
| Phiên sạch | 100.036 | 204.061 | 303.627 |
| Phiên train | 80.028 | 163.249 | 242.901 |
| Phiên validation | 10.004 | 20.406 | 30.363 |
| Phiên test | 10.004 | 20.406 | 30.363 |
| Item sạch | 8.163 | 42.171 | 46.739 |
| Độ dài phiên trung bình / trung vị | 4,3041 / 3 | 4,8476 / 4 | 3,5386 / 2 |
| Độ dài phiên nhỏ nhất / lớn nhất | 2 / 146 | 2 / 70 | 2 / 287 |
| Phiên có 2-3 event | 61,3649% | 47,6264% | 74,2905% |
| Event thuộc top 20% item | 81,1162% | 61,5556% | 60,3987% |
| Gini tần suất item | 0,7595 | 0,5515 | 0,5409 |

Ở các bản đang xét, YC tập trung tương tác vào item phổ biến mạnh nhất; DG có phiên trung bình dài nhất; RR có tỷ lệ phiên ngắn 2-3 event cao nhất. Đây là đặc trưng dữ liệu sau quy trình này, không phải đánh giá chất lượng mô hình.

### 6.2. C2 - Sản phẩm cold và đích cold

| Chỉ số | YC 1/64 | Diginetica | RetailRocket |
| --- | ---: | ---: | ---: |
| Natural item, validation hợp test | 11 | 238 | 643 |
| Cascade item, validation hợp test | 0 | 13 | 350 |
| Lost item | 9.270 | 70.672 | 166.026 |
| Tình huống dự đoán test | 36.964 | 77.592 | 71.500 |
| Số đích Natural trên test | 76 | 1.060 | 3.331 |
| Tỷ lệ đích Natural | 0,2056% | 1,3661% | 4,6587% |
| CI 95% của tỷ lệ đích Natural | [0,1264%; 0,3152%] | [1,2496%; 1,4882%] | [4,4043%; 4,9213%] |
| Số đích Cascade trên test | 0 | 42 | 1.137 |
| Tỷ lệ đích Cascade | 0,0000% | 0,0541% | 1,5902% |

Ví dụ RR có 643 **item** Natural trong đánh giá, nhưng 3.331 **tình huống test** có đích thuộc nhóm Natural. Tỷ lệ `3331/71500*100 = 4,6587%` không được tính bằng `643/46739`.

### 6.3. C3 - Độ nhạy với thứ tự và ngưỡng

Mỗi ô ghi **Natural / Cascade**, đơn vị item trên validation hợp test của chính cấu hình đó.

| Bộ dữ liệu | T1 / 3 | T1 / 5 | T2 / 3 | T2 / 5 |
| --- | ---: | ---: | ---: | ---: |
| YC 1/64 | 45 / 8 | 11 / 0 | 662 / 1.194 | 662 / 2.125 |
| Diginetica | 847 / 50 | 238 / 13 | 10.036 / 10.905 | 10.036 / 17.331 |
| RetailRocket | 1.479 / 1.146 | 643 / 350 | 8.194 / 16.992 | 8.194 / 23.068 |

Trong T2, tăng ngưỡng từ 3 lên 5 tiếp tục thu hẹp train, còn validation/test của cùng quy trình giữ nguyên: Natural không đổi trên ba bộ, Cascade tăng. Trong T1, tăng ngưỡng còn có thể đổi cả thành phần phiên và mốc chia, nên không quy toàn bộ chênh lệch T1-T2 cho riêng tác động xóa item ở train.

`natural_raw_removed` ở T1/ngưỡng 5 lần lượt là **760, 10.150, 22.073**; ở T2/ngưỡng 5 là **137, 318, 14.105**. Đại lượng này giúp thấy phần cold tự nhiên đã biến mất khỏi bài đánh giá do tiền xử lý.

CSV theo ngày ghi số item Natural theo ngày xuất hiện đầu tiên trong validation/test, theo UTC. Bảng hiện chỉ có ngày có item mới, chưa tự điền số 0 cho các ngày còn lại. CLI gốc gọi hình C1/C2/C4; wrapper đã gọi thêm hàm C3 có sẵn và xuất CSV theo ngày.

### 6.4. C4 - Danh mục, trọng tâm bàn giao

**Phân biệt tên:** bảng **C3** trong mã là độ nhạy tiền xử lý; câu hỏi nghiên cứu **RQ-C3 về danh mục** được hỗ trợ chủ yếu bằng bảng **C4**, reader metadata và kiểm tra cây RR.

`p0base.prep.map_category` lấy mã hợp lệ xuất hiện nhiều nhất của mỗi item trong log sạch mặc định; nếu hòa, lấy mã nhỏ hơn theo **thứ tự chuỗi**. Không có mã hợp lệ thì gán `unknown`. Độ phủ = số item có mã hợp lệ / tổng item sạch, không phải tỷ lệ event có category. Độ phủ chỉ thể hiện khả dụng theo quy tắc của reader, không tự chứng minh danh mục đúng về ngữ nghĩa.

| Chỉ số C4 | YC 1/64 | Diginetica | RetailRocket |
| --- | ---: | ---: | ---: |
| Mã category xuất hiện trong log sạch | 29 | 974 | 916 |
| Mã category hợp lệ | 12 | 974 | 916 |
| Category thực sự dùng sau ánh xạ item | 12 | 974 | 916 |
| Độ phủ item | 86,2551% | 100,0000% | 94,7710% |
| Trung vị số item/category đã biết | 403,5 | 11 | 16 |
| Số item/category lớn nhất | 2.353 | 939 | 921 |
| Item từng có event mang mã YC không hợp lệ | 1.489 | Không áp dụng | Không áp dụng |

- **YC:** chỉ chấp nhận chuỗi mã `1` đến `12`; `0`, `S` và các mã thương hiệu khác không được dùng làm category hợp lệ. 1.489 item từng gặp mã không hợp lệ không có nghĩa cả 1.489 item đều `unknown`: một item vẫn có thể có event khác mang mã hợp lệ.
- **DG:** mã không thiếu được chấp nhận theo reader hiện tại; bản thực nghiệm có độ phủ 100% trên item sạch. Không suy rộng điều này thành xác minh ý nghĩa từng mã.
- **RR:** lấy bản ghi category muộn nhất tại hoặc trước cutoff T1/ngưỡng 5 (`1439835841871` ms); nếu thiếu thì lấy bản ghi sớm nhất sau cutoff. Ánh xạ được dựng một lần rồi dùng lại cho lưới 4 cấu hình, không dựng riêng ở mỗi cutoff.

Trên 46.739 item RR sạch: **43.542** có category không muộn hơn cutoff, **753** dùng fallback sau cutoff, **2.444** thiếu category. Vì vậy độ phủ 94,7710% đi kèm khả năng dùng thông tin tương lai cho 753 item; không trình bày là độ phủ chỉ dùng metadata quá khứ.

Cây RR có **1.669 nút, 6 tầng**, số nút từng tầng là `25,174,702,665,90,13`. Đây là cây metadata đầy đủ; 916 category dùng trên log sạch là đại lượng khác. Metadata category ghi nhận **23.352 item đổi category** trên toàn phần thuộc tính category được đọc, không phải riêng số item sạch đổi category. Hàm nguồn phát hiện vòng lặp khi tính tầng cây.

### 6.5. C5 - Kiểm chứng và phạm vi

C5 viết lại T1 bằng một đường xử lý độc lập và so sáu đại lượng: số phiên train, validation, test; số item sạch; hash danh sách Natural; hash manifest. Cả ba bộ đạt **6/6**, tổng **18/18 phép so**.

Kiểm tra bổ sung trên 12 đầu ra xét độ dài phiên, ngưỡng tần suất đúng phạm vi T1/T2, phân fold và nguồn gốc cold. YC và DG được tính lại T1 mặc định và có `data_hash` trùng lần trước. Kiểm tra danh mục lấy mẫu 20 item/bộ cho 60/60 khớp phép tính độc lập.

| Khóa kiểm tra T1/ngưỡng 5 | YC 1/64 | Diginetica | RetailRocket |
| --- | --- | --- | --- |
| `data_hash` | `4682cf31f2d9d885` | `eafa42187df10f95` | `310e2345efd00fe4` |
| Hash danh sách Natural C5 | `e7e76021cbc1cfe1` | `476fd1c8a23fdfeb` | `6e1a77598132e357` |
| Hash manifest C5 | `0af98cbeb5b8b3cc` | `bae129b697fcf4f0` | `6c4d93403b9dc823` |

`data_hash` là 16 ký tự đầu SHA-256 trên biểu diễn chuẩn hóa các cột `session_raw,ts,item_raw,fold` đã sắp, không phải SHA-256 byte của file CSV và không bao gồm category. C5 không đối chiếu toàn bộ event/category hoặc mọi nhánh T2. 18 test phần mềm P0C, 18 phép so C5 và 60 item kiểm tra category là ba loại bằng chứng khác nhau.

## 7. Hướng dẫn chạy mã nguồn

### 7.1. Clone đúng nhánh và tạo môi trường

Ví dụ PowerShell, thực hiện tại thư mục muốn chứa bản clone:

```powershell
git clone --branch P0C --single-branch https://github.com/baolong06/MaNguon_2026Nov.19-.git
Set-Location '.\MaNguon_2026Nov.19-\P0C_MaNguon'
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy==1.26.4 pandas==2.3.3 matplotlib==3.11.0 pytest==9.0.3
Set-Location '.\code_C'
..\.venv\Scripts\python.exe -m pytest -q tests
..\.venv\Scripts\python.exe -m p0c.run_toy
```

Các phiên bản pip ở trên theo môi trường đã dùng, không phải cột môi trường README gốc. Mốc kiểm thử của mã nguồn là 18 test. Toy20 đầu vào có 61 event, 20 phiên, 13 item; T1/ngưỡng 2 còn 59 event, 19 phiên, 12 item; 2 phiên test tạo 6 tình huống, 1 đích Natural, tỷ lệ 16,67%. Ngưỡng toy bằng 2 không phải ngưỡng mặc định dữ liệu thật.

### 7.2. Đặt dữ liệu và chạy CLI gốc

Từ `code_C`, đặt đúng cấu trúc:

```text
data/raw/
  yoochoose/yoochoose-clicks.dat
  diginetica/train-item-views.csv
  diginetica/product-categories.csv
  retailrocket/events.csv
  retailrocket/item_properties_part1.csv
  retailrocket/item_properties_part2.csv
  retailrocket/category_tree.csv
```

```powershell
..\.venv\Scripts\python.exe -m p0c.run_dataset configs/yc164.json
..\.venv\Scripts\python.exe -m p0c.run_dataset configs/dg.json
..\.venv\Scripts\python.exe -m p0c.run_dataset configs/rr.json
```

Các lệnh này chạy **CLI nguyên bản đang có trong Git**, khác đường wrapper đã tạo ra số liệu báo cáo. YC config gốc nhận **full** `yoochoose-clicks.dat` và tự lấy 1/64; không đặt subset đã rút vào đường dẫn đó khi vẫn giữ `yc_fraction=64`. RR gốc nạp toàn bộ hai file properties và bootstrap gốc tạo mảng lớn; phải xét RAM trước khi chạy đủ nguồn. Không dùng lệnh CLI trên làm bằng chứng rằng đã tái lập chính xác đường wrapper.

`run_dataset.main` giải đường dẫn input theo thư mục cha của `configs/`, thường là `code_C`. File kết quả nằm ở `code_C/out/{yc164,dg,rr}` theo JSON mẫu; runtime log ở `code_C/runs/`.

### 7.3. Tái lập đúng lần báo cáo

Cần thêm gói thực nghiệm lưu riêng: wrapper `execution-runner.py`, config thực chạy, subset YC có provenance, log và bản công bố khác biệt v2. Wrapper snapshot có đường dẫn tuyệt đối của máy chạy; phải kiểm tra và cập nhật vị trí cho máy nhận, không đổi ngưỡng hay policy để ép khớp kết quả.

Nhánh này bàn giao source gốc và tài liệu; **wrapper của lần báo cáo nằm trong gói hiện vật bên ngoài Git**, không được âm thầm thay vào module gốc. Vị trí hiện tại, tên gói và điều kiện kiểm nhận có trong [hướng dẫn bàn giao hiện hành](BAN_GIAO_V1.md). Nếu chỉ clone nhánh, người nhận chạy được test/toy và CLI gốc sau khi tự tải dữ liệu, nhưng chưa có đủ hiện vật để khẳng định tái lập toàn bộ lần báo cáo.

## 8. Đầu ra và bàn giao

Với `{ds}=yc164|dg|rr` và `{tag}=T1_3|T1_5|T2_3|T2_5`:

| Tệp | Vai trò |
| --- | --- |
| `raw_{ds}.csv` | Log chuẩn hóa sau reader; YC ở đây là subset, RR là view đã cắt phiên |
| `clean_{ds}_{tag}.csv` | Event sạch và fold của từng ô lưới |
| `manifest_{ds}_{tag}.csv` | `session_raw,start_ts,fold`; T2 có thể có `train_dropped` |
| `cold_{ds}_{tag}.csv` | `item_raw,origin`, chỉ các nhóm `natural`, `cascade`, `lost` |
| `item_category_{ds}.csv` | Ánh xạ item-category của mặc định T1/ngưỡng 5 |
| `sensitivity_{ds}.csv` | C3 cho bốn cấu hình |
| `stats_{ds}.json` | C1-C5, CI, theo ngày, config, t_cut, reader_info và data_hash |
| `figC1`, `figC2`, `figC4` | Hình gọi trực tiếp trong CLI gốc |
| `figC3`, `new_items_per_day_{ds}.csv` | Phần wrapper gọi/xuất thêm trong lần báo cáo |
| `runC_*.json` | Runtime, phiên bản thư viện và khóa băm của lần chạy |

P0C giữ ID gốc; CLI C không xuất sẵn `item_map.csv` hay `session_map.csv`. P0A/P0B cần tạo và giữ ánh xạ ID của chính pipeline A/B khi nhập dữ liệu. Cần liên kết bằng `item_raw`/`session_raw`, không giả định ID nội bộ hai pipeline bằng nhau.

Lần thực nghiệm A/B dùng YC và DG ở T1, rồi tạo bản P0 can thiệp `rho=0.2, seed=4` và bản tham chiếu `rho=0`. Không được dùng tập cold P0C `rho=0` thay trực tiếp tập cold sau can thiệp A/B. P0C RR đã có kết quả mô tả; báo cáo trước chưa thực nghiệm A/B trên RR.

Hướng dẫn kiểm nhận, bảng trách nhiệm và hiện vật ngoài Git: **[hướng dẫn bàn giao hiện hành](BAN_GIAO_V1.md)**.

## 9. Giới hạn và quyết định cần chốt

1. Chốt cách định nghĩa YC 1/64 ở cấp protocol. Nguồn hiện đề xuất lấy số phiên mới nhất trước lọc; không tự coi đó là định nghĩa duy nhất của mọi bản benchmark.
2. Chốt policy RR chỉ dùng `view`, gap 30 phút và fallback category sau cutoff. Nếu chọn policy chỉ dùng thông tin quá khứ thì cần một thực nghiệm mới, cập nhật coverage và mọi kết quả liên quan.
3. Chốt việc map RR dùng cutoff T1/ngưỡng 5 cho toàn lưới hay tính map riêng từng nhánh. Kết quả hiện công bố đúng hành vi nguồn, chưa thay policy này.
4. Chưa có đối chứng không wrapper đầu-cuối trên cả ba bộ; test mẫu, C5 và hash không đủ để khẳng định mọi thay thế tương đương toàn hệ thống.
5. Chưa đối chiếu mọi nhãn danh mục về ngữ nghĩa; 60 item chỉ là mẫu kiểm phép ánh xạ. `data_hash` hiện không khóa metadata category.
6. Chia theo bắt đầu phiên không bảo đảm không chồng lấn timestamp event giữa fold. Không tự đổi thành giao thức cắt thời gian event rồi vẫn dùng lại bảng kết quả này.
7. P0C không có kết quả huấn luyện mô hình. Không dùng các bảng này để kết luận độ chính xác của SR-GNN/BERT4Rec hoặc tuyên bố toàn bộ đề tài A/B hoàn tất.

Các mục trên là giới hạn/phần cần quyết định của nghiên cứu, không phải xác nhận rằng nhóm hoặc người hướng dẫn đã duyệt.

## 10. Nguồn kiểm chứng

- Báo cáo P0C 10 trang: trang 3-4 đầu vào và quy trình; trang 5-8 định nghĩa, C1-C5 và danh mục; trang 9 kiểm thử; trang 10 bàn giao.
- Báo cáo P0ABC v2 52 trang: trang 4-10 công bố thực thi; trang 11-32 phần dữ liệu/P0C; trang 45 kiểm chứng bổ sung; trang 46 bàn giao.
- Tệp thực nghiệm: `stats_{ds}.json`, `sensitivity_{ds}.csv`, `cold_{ds}_T1_5.csv`, các CSV `report_tables/C1_all.csv` đến `C5_all.csv`.
- Hồ sơ phương pháp: `P0C_Doi_chieu_thong_so_va_thuc_thi_v2.json`, `source-and-runtime.json`, `steps.jsonl`, `execution-runner.py`.
- Hồ sơ kiểm tra: `C_tests.log`, `verification/independent-checks.json`, bảng audit category và metadata RR.

Tệp nguồn và đầu ra nói trên nằm ở các vị trí cụ thể trong [bàn giao](BAN_GIAO_V1.md#du-lieu-ngoai-git); không tạo liên kết giả đến các file chưa được đưa lên nhánh.
