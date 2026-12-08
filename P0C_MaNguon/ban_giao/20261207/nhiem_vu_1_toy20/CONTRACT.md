# Hợp đồng JSON cho Toy20 acceptance v1

Đọc `expected/observations.json` như một mẫu schema và số kỳ vọng cố định. Candidate tạo JSON riêng cùng kiểu/cấu trúc:

```json
{
  "schema_version": 1,
  "reader": {"counts": {"n_events": 61, "n_sessions": 20, "n_items": 13}, "data": []},
  "cases": {"T1_2": {}, "T1_3": {}, "T2_2": {}, "T2_3": {}}
}
```

Các dấu `[]`/`{}` trên chỉ minh họa schema; JSON dùng kiểm phải có đủ nội dung.

Mỗi event reader/stage có `session_raw` (int), `ts` (int, UTC ms), `item_raw` (int), `cat_raw` (string). Event cuối thêm `fold`. Data sắp ổn định theo `(session_raw,ts)`, giữ thứ tự quan sát nếu hòa. Manifest sắp theo `(start_ts,session_raw)`, có `session_raw,start_ts,fold`; không xóa `train_dropped` khỏi manifest T2.

Mỗi case có: `order`, `min_count`, `min_len`; `stages` theo thứ tự xử lý; `data` cuối; `manifest`; `t_cut`; `cold`; `instances`; `summary`. Mỗi stage có `stage,iteration,counts,data`; tên stage đọc nguyên văn trong file chuẩn. Stage T2 sau chia chỉ đếm train. Lặp ghi thêm vòng cuối không thay đổi.

`cold` có bốn khóa `natural,cascade,lost,natural_raw_removed`; mỗi danh sách ID raw tăng dần; nhóm rỗng là `[]`. `instances` có train/valid/test; mỗi instance gồm `session_raw,prefix` (list int), `target` (int), sắp theo phiên rồi độ dài prefix. Target không được thêm vào prefix của chính tình huống đó.

`summary` có số event/phiên/item, số phiên train/valid/test/train_dropped và số instance từng fold. Tất cả count là int; không thay ID raw bằng tên A1/S01 hay ID remap trong contract này. Dùng `item_aliases.csv` để đọc bằng tên khi thảo luận. Candidate dùng ngôn ngữ khác có thể serialize contract tương đương.

Không nhập `verification/p0c_actual.json` rồi chỉ đổi tên thành đầu ra candidate. Để kiểm bản cài đặt khác, phải thu quan sát từ chính bản cài đặt đó.
