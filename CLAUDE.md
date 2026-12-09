# P0B: sản phẩm mới trong tiền tố đầu vào (gợi ý theo phiên)

Đây là bài tạp chí chính của cụm P0 (luận án của NCS Đặng Văn Tiến, Nội dung 1, đóng góp C6). Bài không đề xuất phương pháp mới: nó đo mức suy giảm thêm Δ_k của mô hình dựa trên ID khi sản phẩm mới nằm trong tiền tố, theo tầng K0–K3. Bài so sánh Q-strip, Q-keep và tham chiếu ρ = 0, dùng hiệu-của-hiệu và đăng ký trước.

**Người tham gia**
- San (SV năm 4, khóa luận) làm toàn bộ P0B, chạy độc lập.
- NCS Tiến là tác giả chính của bài; PGS. TS. Nguyễn Văn Hậu hướng dẫn.
- Các nhánh khác: bài A (phía đích, tái lập chẩn đoán) và bài C (đặc trưng dữ liệu). Chỉ khớp với họ qua fingerprint (D11), không chờ bàn giao.

Trước khi làm, đọc ba tệp sau; mọi quyết định đã chốt nằm trong DECISIONS (đăng ký trước đã ký: `PREREG.md`):
@STATUS.md
@DECISIONS.md
@RESULTS.md

## Bố cục
| Đường dẫn | Nội dung |
|---|---|
| `doc/` | Tài liệu gốc 19/11/2026: kế hoạch, roadmap, đề cương A/B/C, P0B_01–07. Chỉ đọc. Các hạn ghi trong đó đã cũ, dùng lịch trong STATUS. |
| `data_raw/` | Dữ liệu thô kèm sha256. Không sửa. |
| `P0B_MaNguon/code_B/` | Mã nguồn. Gồm `p0base/` (gói chung, xem D30), `p0b/` (phía đầu vào), `recbole_adapter/`, `configs/`, `runs/` (đầu ra và runlog), `tests/` |
| `DOICHIEU.md` | Bảng đối chiếu với nhóm A, C theo TS1–TS6; điền cột "Kết quả" khi nhận bàn giao |
| `SERVER_CHECK.md` | Cấu hình vantien-server |

## Lệnh
Chạy trong `P0B_MaNguon/code_B`, với `PY=.venv/bin/python`.
```
$PY -m pytest -q tests/test_toy20_b.py              # 28 kiểm thử tay ↔ máy; phải đạt trước mọi commit
$PY -m p0b.prepare configs/<ds>.json                 # tạo unified/ (ρ = 0,2) và unified_rho0/
$PY -m p0b.integrity configs/<ds>.json               # 8 kiểm tra toàn vẹn
$PY -m recbole_adapter.make_atomic data/<ds> runs/<ds>/atomic   # tệp .inter cho strip, keep, ref (integrity cũng tạo)
$PY -m p0b.tune configs/<ds>.json --model SRGNN     # D19 (trong tmux, skill gpu-run)
$PY -m p0b.main configs/<ds>.json --model SRGNN     # G4: seed × strip/keep/ref với E* đóng băng (sau D28)
$PY -m p0b.g5 configs/diginetica.json configs/yoochoose64.json   # G5: Δ_k, Holm, H4, khám phá → runs/g5/
$PY -m p0b.g5 configs/diginetica.json configs/yoochoose64.json --models SASRec --out runs/g5_sasrec   # mô hình mở rộng, khám phá
$PY -m p0b.run_toy configs/toy20.json                # chạy trọn dây chuyền với mô hình đồ chơi
```
Job GPU dài: chạy trong `tmux`, dùng skill `gpu-run`. Chuẩn bị một tập dữ liệu thật: dùng skill `prep-data`.

## Quy tắc cứng
1. Không ra quyết định giao thức ngoài DECISIONS. Gặp chỗ chưa có quyết định: dừng lại và hỏi San, rồi ghi vào Nhật ký của DECISIONS.
2. Chống rò rỉ (R1–R8, file 04):
   - Tầng chỉ do dữ liệu quyết định.
   - Tham chiếu dùng đúng manifest của P0.
   - Mọi điều kiện dùng cùng tập ứng viên I \ I_cold.
   - Thống kê nhóm đích chỉ tính trên train P0.
   - Không chọn bất cứ gì theo test.
3. Không bịa số. Mỗi số đưa vào RESULTS hoặc vào bài phải truy được về một tệp trong `runs/`. Kết quả nào chưa chạy thì ghi "chưa có".
4. Kết quả tốt đặt lên hàng đầu: thà chạy lại còn hơn vá tay. Sửa mã thì sửa luôn kiểm thử. Toy20 có đáp án tính tay ở file 03, nên phải khớp.
5. Ngoài phạm vi: danh mục phía đầu vào, quét ρ, che, đưa M-last/M-all vào bảng chính (D17, D29).
6. Server dùng chung: không dùng sudo; không cài vào venv chung; kiểm `nvidia-smi` trước khi dùng GPU.

## Cập nhật trạng thái (bắt buộc khi xong một việc)
- `STATUS.md`: đánh dấu việc đã xong, thêm việc tiếp theo, cập nhật ngày.
- `RESULTS.md`: thêm số mới kèm nguồn; thêm một dòng vào nhật ký lần chạy.
- `DECISIONS.md`: chỉ khi San chốt điều mới. Thêm dòng vào Nhật ký, không sửa mục cũ.
- Viết ngắn và bằng tiếng Việt. Không tạo thêm tệp trạng thái mới.
