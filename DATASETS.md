# Dataset gốc cho P0 - nhánh dataset

Nhánh `dataset` lưu bản sao nguyên byte của ba thư mục Yoochoose, Diginetica và RetailRocket dùng trong công việc P0C. Mốc mã nguồn kế thừa là `b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c`; ngày đưa dữ liệu lên kho: **09/12/2026**.

## Dữ liệu có trong nhánh

| Dataset | Đường dẫn | Nội dung |
| --- | --- | --- |
| [Yoochoose](P0C_MaNguon/code_C/data/raw/yoochoose/) | `P0C_MaNguon/code_C/data/raw/yoochoose/` | Full `yoochoose-clicks.dat` và `dataset-README.txt` gốc |
| [Diginetica](P0C_MaNguon/code_C/data/raw/diginetica/) | `P0C_MaNguon/code_C/data/raw/diginetica/` | `train-item-views.csv`, `product-categories.csv` |
| [RetailRocket](P0C_MaNguon/code_C/data/raw/retailrocket/) | `P0C_MaNguon/code_C/data/raw/retailrocket/` | `events.csv`, hai file `item_properties_part*.csv`, `category_tree.csv` |

Tổng cộng **7 file dữ liệu + 1 README nguồn**, **2.518.943.833 byte**, khoảng 2,52 GB. Yoochoose ở đây là full clicks, không phải subset 1/64 đã xử lý. Không bao gồm các tệp buys/test hoặc loại tệp khác không có trong ba thư mục được yêu cầu đưa lên.

Các tệp `.csv` và `.dat` được lưu bằng **Git LFS**. Git chứa pointer nhỏ để quản lý phiên bản; nội dung dataset đầy đủ nằm trong object storage LFS của chính kho này. Dữ liệu không được nén, chia nhỏ, lọc hoặc chuẩn hóa xuống dòng khi đưa lên.

## Clone và lấy đủ dữ liệu

Cài Git và Git LFS từ nguồn chính thức, rồi chạy:

```powershell
git lfs install
git clone --branch dataset --single-branch https://github.com/baolong06/MaNguon_2026Nov.19-.git MaNguon-dataset
Set-Location MaNguon-dataset
git lfs pull
git lfs ls-files
```

Nếu thiết lập `GIT_LFS_SKIP_SMUDGE=1`, clone ban đầu chỉ có pointer. Lệnh `git lfs pull` lấy nội dung thực. Không đưa file pointer có ba dòng vào chương trình đọc CSV/DAT.

Với bản clone có sẵn, chuyển sang nhánh `dataset` chỉ khi working tree đã được lưu an toàn và thư mục raw đích không có dữ liệu untracked có thể xung đột. Có thể clone ra thư mục riêng như ví dụ trên để giữ công việc đang chạy.

## Kiểm dữ liệu đã tải

[DATASET_MANIFEST.json](DATASET_MANIFEST.json) ghi tên file, byte count, SHA-256 đầy đủ và nguồn đã khóa phiên bản. Ví dụ kiểm RetailRocket events:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'P0C_MaNguon/code_C/data/raw/retailrocket/events.csv'
```

Kiểm cả 8 file trong manifest bằng Python chuẩn:

```python
import hashlib
import json
from pathlib import Path

manifest = json.loads(Path('DATASET_MANIFEST.json').read_text(encoding='utf-8'))
for entry in manifest['files']:
    path = Path(entry['path'])
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    assert path.stat().st_size == entry['bytes'], path
    assert digest.hexdigest() == entry['sha256'], path
    print('OK', path)
```

## Nguồn và ghi nhận

- **Yoochoose:** YOOCHOOSE GmbH / RecSys Challenge 2015, bản mirror [chadgostopp/recsys-challenge-2015](https://www.kaggle.com/datasets/chadgostopp/recsys-challenge-2015), version 1. README gốc trong thư mục ghi giấy phép **CC BY-NC-ND 4.0**; bản đưa lên giữ nguyên nội dung.
- **Diginetica:** [profalbusdumbledore/diginetica-dataset](https://www.kaggle.com/datasets/profalbusdumbledore/diginetica-dataset), version 1. Metadata mirror được lưu lúc tải ghi giấy phép `unknown`; không gán lại giấy phép của mã nguồn cho dữ liệu.
- **RetailRocket:** [retailrocket/ecommerce-dataset](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset), version 2, nhà cung cấp Retailrocket. Metadata lúc tải ghi **CC BY-NC-SA 4.0**. Nội dung raw không bị thay đổi.

Người sử dụng giữ ghi nhận và tuân theo điều kiện của từng bộ dữ liệu; chúng không tự nhận giấy phép chung của code trong kho.

## Đối chiếu với thực nghiệm

Các hash của 7 file dữ liệu khớp hồ sơ xác minh raw ngày 29/11/2026. Bộ này là đầu vào; `raw_*.csv` đã chuẩn hóa, các tệp clean/manifest, bảng cold và kết quả phân tích không nằm trong ba thư mục raw này. Muốn tái lập P0C, dùng cấu hình tương ứng trong `P0C_MaNguon/code_C/configs/` và đọc README source.
