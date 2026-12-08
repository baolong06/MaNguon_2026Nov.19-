# Nhiệm vụ 1 - Toy20 làm kiểm thử chấp nhận

**Bảo Long - 07/12/2026. Hạn: 09/12/2026.** Bộ này dành cho Thông và San đối chiếu bản cài đặt/bộ chuyển đổi. Người dùng yêu cầu hoàn thành trước; việc chuyển cho San để sau, chưa gửi từ bộ bàn giao này.

## 1. Phạm vi và tham số chuẩn

- Raw: `yoochoose-clicks-toy20.dat`, đúng fixture của P0C commit `b2c42fd`.
- Sau reader: **61 event, 20 phiên, 13 item**. `ts` là epoch millisecond UTC, giữ mã category thô `S` khi đọc.
- `min_len=2`, chia theo thứ tự bắt đầu phiên rồi ID, tỷ lệ 80/10/10; làm tròn valid/test bằng Python `round`, train nhận phần còn lại. `rho=0`, không rút cold giả lập.
- Cấu hình chính Toy20: **T1/ngưỡng 2 và T2/ngưỡng 2**. Có thêm T1/3 và T2/3 để kiểm độ nhạy. Không dùng ngưỡng 5 của dữ liệu thật cho bộ Toy20 này.
- Golden được tính bằng một oracle độc lập chỉ dùng thư viện chuẩn Python (`csv`, `datetime`, `Counter`), có các mốc kỳ vọng cố định. Sau đó so với các hàm nguồn P0C. Không tạo kỳ vọng bằng cách chép đầu ra candidate đang kiểm.

## 2. Số kỳ vọng sau reader và từng bước lọc

Các ô có dạng **event / phiên / item**. Vòng cuối không đổi được giữ trong trace để khớp cách nguồn đếm vòng ổn định.

| Bước của ngưỡng 2 | T1: lọc toàn log rồi chia | T2: chia rồi lọc train |
| --- | --- | --- |
| Sau reader | 61 / 20 / 13 | 61 / 20 / 13 |
| Bỏ phiên ngắn trước chia T2 | Không có bước riêng | 60 / 19 / 13 |
| Train T2 trước lọc lặp | Không áp dụng | 46 / 15 / 12 |
| Vòng 1, bỏ phiên ngắn | 60 / 19 / 13 | 46 / 15 / 12 |
| Vòng 1, bỏ item ít lượt | 59 / 19 / 12 | 44 / 15 / 10 |
| Vòng 1, bỏ phiên vừa ngắn đi | 59 / 19 / 12 | 43 / 14 / 10 |
| Vòng 2, bỏ phiên ngắn | 59 / 19 / 12 | 43 / 14 / 10 |
| Vòng 2, bỏ item ít lượt | 59 / 19 / 12 | 43 / 14 / 10 |
| Vòng 2, bỏ phiên vừa ngắn đi: ổn định | 59 / 19 / 12 | 43 / 14 / 10 |

Giải thích: S04 chỉ có một event nên bị loại. Với T1/2, item X chỉ có một event nên bị loại nhưng S08 vẫn đủ dài. Với T2/2, X và A4 có tần suất train dưới 2; xóa A4 làm S15 còn một event L3 nên S15 bị loại khỏi train. Validation/test của T2 không bị lọc theo tần suất train.

Trong cột T2, các vòng lặp đếm **train**; không nhầm 43 event train với 57 event của cả ba fold. Chi tiết đủ bốn cấu hình nằm trong `expected/step_counts.csv`; `expected/event_snapshots.csv` lưu chính xác event còn lại sau mỗi bước, không chỉ tổng số.

## 3. Kết quả sau lọc và chia

| Ca | Event sạch | Phiên sạch | Item | Phiên train / valid / test | Train bị loại | Instance train / valid / test |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| T1/2 | 59 | 19 | 12 | 15 / 2 / 2 | 0 | 30 / 4 / 6 |
| T1/3 | 53 | 17 | 10 | 13 / 2 / 2 | 0 | 28 / 3 / 5 |
| T2/2 | 57 | 18 | 12 | 14 / 2 / 2 | 1 | 29 / 4 / 6 |
| T2/3 | 53 | 18 | 12 | 14 / 2 / 2 | 1 | 25 / 4 / 6 |

Instance train chỉ là mở rộng prefix-target để đối chiếu nếu cần; bộ chuyển đổi round trip bên dưới yêu cầu chuỗi train và instances valid/test, không bắt buộc framework xuất instances train.

Ở ngưỡng 2, T1 train là S01,S02,S03,S05-S16; valid S17,S18; test S19,S20. T2 có cùng phân phiên ban đầu nhưng S15 thành `train_dropped`, còn 14 phiên train. S04 đã bị lọc trước chia nên không có trong manifest. Mốc cắt cả T1/2 và T2/2 là **2014-09-17T20:00:00Z**. Manifest toàn bộ ca và chuỗi item của từng phiên ở các CSV đi kèm.

## 4. Natural, Cascade, Lost và tình huống dự đoán

| Ca | Natural | Cascade | Lost | Natural gốc bị mất sau lọc |
| --- | --- | --- | --- | --- |
| T1/2 | N1 | Rỗng | X | Rỗng |
| T1/3 | Rỗng | Rỗng | X, A4 | N1 |
| T2/2 | N1 | A4 | X | Rỗng |
| T2/3 | N1 | A1, A4, L2 | X | Rỗng |

Danh sách cold xác định trên **valid hợp test**, so với lịch sử phiên gốc trước cutoff. Không định nghĩa Natural chỉ bằng hiệu item test trừ train cuối vì sẽ gộp nhầm Cascade. ID số và tên A1/N1/... nằm trong `item_aliases.csv`.

Ở ngưỡng 2, cả hai thứ tự có **4 instance valid và 6 instance test**. Tỷ lệ đích Natural trên test = 1/6 = **16,6667%**. Bảng đầy đủ:

| Fold | Phiên | Prefix | Target |
| --- | --- | --- | --- |
| valid | S17 | L2 | L3 |
| valid | S17 | L2 L3 | L1 |
| valid | S18 | A4 | N1 |
| valid | S18 | A4 N1 | A1 |
| test | S19 | D2 | D1 |
| test | S19 | D2 D1 | D4 |
| test | S19 | D2 D1 D4 | A3 |
| test | S20 | D4 | A2 |
| test | S20 | D4 A2 | A1 |
| test | S20 | D4 A2 A1 | N1 |

## 5. Kiểm bản cài đặt của Thông/San

`check_acceptance.py` chỉ cần Python chuẩn, không cần pandas/P0C. Candidate xuất `observations.json` theo `CONTRACT.md`; checker không tự chạy candidate và không tự ghi đè golden.

```powershell
python .\check_acceptance.py --actual '.\candidate_observations.json' --report '.\ket_qua_chap_nhan.json'
```

Exit 0 = khớp; exit 1 = khác. Checker chỉ vị trí JSON lệch, kiểm tất cả reader event, trạng thái sau từng bước, event cuối, manifest, cold và mọi instance. So sánh cả ID/sequence, không chỉ số đếm. Vòng ổn định cuối cũng là một mốc quan sát theo chuẩn nguồn; candidate có thể tối ưu nội bộ nhưng cần xuất đủ snapshot logic.

Để kiểm source P0C nguyên bản đã nhận:

```powershell
python .\export_p0c_observations.py --code-dir 'D:\MaNguon_2026Nov.19-\P0C_MaNguon\code_C' --out '.\p0c_actual_moi.json'
python .\check_acceptance.py --actual '.\p0c_actual_moi.json'
```

Exporter gọi các hàm P0C cho kết quả cuối. Vì source không có callback trace, exporter dùng pandas để quan sát từng bước và so mỗi vòng với `prep.filter_records(iterative=False)`. Nó không đọc file kỳ vọng. Bản golden dùng oracle Python độc lập với đường pandas này.

## 6. Kiểm bộ chuyển đổi của San

Sau khi chuyển sang định dạng framework, xuất ngược ba CSV trung gian theo schema:

- `sessions.csv`: `session_raw,fold,item_seq`; `item_seq` là JSON list ID item nội bộ, bỏ padding trước khi xuất.
- `instances.csv`: `session_raw,fold,prefix,target`; prefix là JSON list ID nội bộ; cần đủ valid/test.
- `item_map.csv`: `item_idx,item_raw`, ánh xạ một-một. Session ID ở hai CSV đầu đã được giải về ID gốc qua session map của candidate.

```powershell
python .\check_adapter_roundtrip.py --case T1_2 --sessions '.\sessions.csv' --instances '.\instances.csv' --item-map '.\item_map.csv' --report '.\ket_qua_adapter.json'
```

Thư mục `adapter_example/` là **mẫu schema đúng**, không phải đầu ra bộ chuyển đổi của San. Chạy nó chỉ chứng minh cách gọi checker; để nghiệm thu phải kiểm file do bộ chuyển đổi thực sự xuất. Công cụ giải ID và so chính xác chuỗi, fold, prefix/target, phát hiện mất N1/A4 hoặc thiếu tình huống do thay từ vựng. ID nội bộ có thể khác mẫu, nhưng item map phải giải đúng về ID gốc. `0` được dành cho padding, không coi là item thật.

Bộ này kiểm nền `rho=0`; không tự xác nhận các điều kiện sampled-cold/Q-strip/Q-keep của thí nghiệm A/B. Chưa có bằng chứng đã chạy bộ chuyển đổi thực của San hoặc Thông trên gói này.

## 7. Kiểm chứng và trạng thái bàn giao

- P0C khớp golden ở đủ **4/4 ca**, bao gồm mọi snapshot và instance.
- Checker JSON: **11 test đạt**, gồm một đối chứng khớp và 10 trường hợp lỗi cố ý.
- Checker adapter: mẫu schema đúng đạt; hai lỗi “mất đích Natural” và “padding thành item” đều bị từ chối.
- Bộ test P0C gốc chạy trên bản sao source: **18 passed in 4.53s** ngày 07/12/2026; source checkout không bị sửa.
- Golden có dữ liệu thô, CSV từng bước, manifest, cold, instances, session sequences và JSON đầy đủ. `inventory.json` khóa byte/hash các tệp trong gói.

Mã oracle trong `reference/build_golden_reference.py` dùng để kiểm nguồn gốc số kỳ vọng. Nếu kiểm lại, xuất vào thư mục mới; không tái tạo đáp án từ candidate hay ghi đè chuẩn để làm test pass. Việc chuyển bộ cho San để sau theo yêu cầu người dùng; hiện chỉ hoàn tất gói để bàn giao.
