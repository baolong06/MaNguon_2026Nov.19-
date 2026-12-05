# Dữ liệu thô P0 — nguồn và kiểm chứng

Tải ngày 04/12/2026 trên vantien-server. Không sửa tệp nào trong `raw/`. Các bước tiền xử lý đọc từ đây và ghi ra chỗ khác.

## Yoochoose (RecSys Challenge 2015)

- Nguồn: bản gốc của YOOCHOOSE trên S3, `https://s3-eu-west-1.amazonaws.com/yc-rdata/yoochoose-data.7z`.
- Kích thước archive: 287.211.932 byte.
- Giấy phép: CC BY-NC-ND 4.0, xem `raw/dataset-README.txt`.
  - Chỉ dùng phi thương mại.
  - Không phát tán bản đã biến đổi. Khi công bố, chia sẻ mã tiền xử lý chứ không chia sẻ dữ liệu đã xử lý.
- Mã băm sha256:

| Tệp | sha256 |
|---|---|
| yoochoose-data.7z | 14ba7b291e106b7ab768ca84f6e276f58bf2d0d25523230623fad7f94838b82e |
| raw/yoochoose-clicks.dat | 0deaf041a4f60955928fe8430e525a1dbf38e9013c7482420973e4aa492fa762 |
| raw/yoochoose-buys.dat | 0c5c0f5084da2ff703c15d7d72298136e4243806adc3e29eccfa920ce3e24e23 |
| raw/yoochoose-test.dat | 0d6bb254383a25af4c5d20d4c7d02e8cf989b56375162e7bbb7d400f1f6413ea |
| raw/dataset-README.txt | 76fc7b39914ac28e3f96be9d9255522ec6676c6f000aeda3bca7b476bd291ced |

- Số liệu kiểm của `yoochoose-clicks.dat`, khớp các số thường được công bố:
  - 33.003.944 click
  - 9.249.729 phiên
  - 52.739 sản phẩm
  - Thời gian từ 2014-04-01T03:00:00.124Z đến 2014-09-30T02:59:59.430Z
- Xuống dòng LF. Không có cột tiêu đề. Các cột: session, timestamp ISO 8601, item, category.

## Diginetica (CIKM Cup 2016, Track 2)

- Nguồn chính thức (CodaLab, Google Drive của ban tổ chức) đòi đăng nhập. Trang cikm2016.cs.iupui.edu không còn hoạt động.
- Bản ở đây lấy từ kho sao chép của bên thứ ba: `https://github.com/RecoHut-Datasets/diginetica`, nhánh main, commit cuối 24/12/2021.
- **Cần đối chiếu sha256 với bản nhóm đang có từ ĐT1.** Nếu khác, dùng bản của nhóm và ghi lại vào đây.
- Mã băm sha256:

| Tệp | sha256 |
|---|---|
| raw/train-item-views.csv | 0b9edf1b7960bb855a2248972f8ed593f18721f321b976b2077c9f782fb43e38 |
| raw/product-categories.csv | 9e9566e34548e5d1b8d05ed6dd0222fbb8a7b7b2a8a18cdf28c1a4eba8f9e42c |
| raw/products.csv | 07fe923a92400263c0d203918d4ed864dedc6becb49a1b976135b4fb959005c1 |
| raw/train-purchases.csv | d6d3ce5b2df5d75a87fb0621f384aaf187ee1736bc46fcc58bb303ddc38d0658 |

- Số liệu kiểm, khớp các số thường được công bố cho bản gốc:
  - `train-item-views.csv`:
    - 1.235.380 dòng
    - 310.324 phiên
    - 122.993 sản phẩm
    - Ngày từ 2016-01-01 đến 2016-06-01
  - `product-categories.csv`:
    - 184.047 sản phẩm
    - 1.217 mã danh mục
    - Mọi sản phẩm trong views đều có danh mục
- Lọc kiểu SR-GNN, mức gần đúng: bỏ phiên dài 1, bỏ sản phẩm xuất hiện dưới 5 lần, rồi bỏ phiên dài dưới 2. Kết quả là 993.483 click và 43.136 sản phẩm. SR-GNN báo 982.961 click và 43.097 sản phẩm sau khi chia 7 ngày cuối và bỏ sản phẩm chỉ có trong test, nên hai kết quả nhất quán.
- Xuống dòng LF. Phân tách bằng `;`. Các cột: sessionId, userId, itemId, timeframe, eventdate.
