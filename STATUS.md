# STATUS — P0B

Cập nhật 09/12/2026. Khóa kết quả lõi trước 31/03/2027 (đã khóa 07/12). Viết bài: 01–03/2027.

## Đã xong
- **Lõi G1–G5:** dữ liệu, bộ chia, K0–K3, tinh chỉnh, đăng ký trước (`PREREG.md`, commit 0243b64), G4 (40 lần chạy), G5 (`runs/g5/`).
- Hai lần kiểm toán đều đạt. **Đã khóa** ở tag `p0b-ketqua-loi` (RESULTS §1, §6).
  - H2 đạt trên cả hai tập.
  - H1 chỉ đạt một nửa: Δ_K2 < 0 ở 3/4 cặp, Δ_K1 ≈ 0.
  - H4 không đạt.
- **SASRec (khám phá):** tinh chỉnh, G4, phân tích (`runs/g5_sasrec/`). Cùng mẫu hình với mô hình lõi (RESULTS §7).
- RESULTS §7 có MRR@20: ở Diginetica, Δ_K2 tính theo MRR ngược dấu với HR (BERT4Rec, SASRec).
- 08/12, San chốt: **không chạy lại** các kết quả chưa đạt. Không có lỗi kỹ thuật; chạy lại sẽ phá đăng ký trước. Chỉ giải thích bằng các bảng khám phá.
- Có 28/28 kiểm thử. Lịch sử chi tiết xem git log, RESULTS §5 và Nhật ký DECISIONS.

## Đang chạy
- Không có job nào. Chỉ còn tmux `p0b_gpumon`, ghi log GPU vào `runs/logs/gpu_monitor.log` (tệp này không commit). Tắt bằng `tmux kill-session -t p0b_gpumon`.

## Việc tiếp theo
1. **Bảng đích lặp lại (khám phá).**
   - Tách Δ_k (HR@20, MRR@20; 3 mô hình × 2 tập) theo đích ∈ `prefix_strip` và đích ∉ `prefix_strip`, kèm CI bootstrap theo phiên.
   - Viết mô-đun mới `p0b/explore.py` kèm kiểm thử, ghi ra `runs/explore/`. Không đụng `runs/g5/`.
   - Giả thuyết cần kiểm: khi xóa sản phẩm mới ở cuối, sản phẩm cũ (chính là đích) lộ ra ở vị trí cuối.
2. **Thầy và NCS cần quyết:** có thêm GRU4Rec không (khoảng nửa ngày GPU); có thêm tập thứ 3 không (trái D01); chọn tạp chí.
3. **Bảng khám phá còn thiếu** (dùng chung `p0b/explore.py`):
   - B5: 5 seed, gồm SASRec; seed 4, 5 cần GPU.
   - A3: CI theo tình huống so với theo phiên.
   - A5: Δ_k theo độ dài phiên.
4. **Viết bài:** Setup (D04, D31, D32, cách tính p), Results (§1, §7, câu "assuming…" theo file 06 mục 6), Deviations (§6).
5. **Đối chiếu với nhóm A, C:** theo `DOICHIEU.md` khi họ bàn giao.
6. **Việc của San:**
   - Cấp token GitHub, rồi `git push origin P0B --tags`.
   - Gửi nhóm p0base v1.2.1 và fingerprint.
   - Đối chiếu sha256 `train-item-views.csv` với ĐT1.

## Rủi ro
- GPU 2080 Ti dùng chung với `vantien`: kiểm `nvidia-smi` trước khi chạy.
- Nhãn A/C: tài liệu ghi A là anh Thông (phía đích), C là nhóm Task 2 (dữ liệu), nhưng San gọi ngược lại. Luôn gọi nhánh theo nội dung.
