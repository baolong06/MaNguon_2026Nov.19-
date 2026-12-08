# Bàn giao P0C để duyệt protocol v1

**Bảo Long - 09/12/2026.** Nhánh `codex/p0c-v1-review`, mốc nguồn bắt buộc `b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c`. Theo quy ước kho, gửi PR vào `dev`; nhánh `P0C` cũ vẫn giữ bản bàn giao trước.

## Các phần trong bản gửi duyệt

| Nhiệm vụ | Đường dẫn tương đối trong P0C_MaNguon | Bằng chứng |
| --- | --- | --- |
| 1 - Toy20 chấp nhận | `ban_giao/20261207/nhiem_vu_1_toy20/` | Raw, JSON/CSV kỳ vọng, trace từng bước, 4 ca T1/T2 x 2/3, hai checker, mã oracle |
| 2 - Category RR | `ban_giao/20261207/nhiem_vu_2_RetailRocket/` | Bảng a/b, 46.739 item audit, 3.035 item đa mã, 12 category thêm và lý giải cutoff |
| 3 - Độ phủ cold | `ban_giao/20261207/nhiem_vu_3_do_phu_cold/` | 12 dòng khớp source, 8 dòng RR policy theo cutoff nhánh, 28 dòng đầy đủ và audit item |
| 4 - Kho chung | `ban_giao/20261209/checks/` và `tools/verify_handoff.py` | Nhánh từ đúng commit, 18 test gốc đạt, provenance và log gửi duyệt |

Các gói ngày 07/12 giữ nguyên byte và `inventory.json` từ bản đã bàn giao, gồm báo cáo PDF, README, CSV/JSON, mã tính lại. `.gitattributes` bảo toàn byte trong Git để các inventory vẫn đúng sau clone trên Windows hoặc Linux. Không thêm file ZIP chứa lặp lại các dữ liệu đó.

## Phạm vi mã nguồn

Giữ nguyên `code_C/p0c/`, `code_C/tests/`, `code_C/configs/`, `code_C/data/toy20/`, các JSON toy ban đầu và `p0base/`. Chỉ thêm báo cáo, gói kết quả, công cụ kiểm bàn giao và cấu hình môi trường phục vụ kiểm.

18 test gốc được chạy trên checkout gửi duyệt. Một số test sinh hoặc ghi đè run JSON; công cụ kiểm lưu byte của các file đã được Git theo dõi trước khi chạy và phục hồi riêng các hiện vật sinh lại đó, sau khi giữ log kết quả. Công cụ không phục hồi/reset bất kỳ file source hoặc thay đổi riêng của người dùng. Cuối phép kiểm xác nhận source gốc không đổi.

Kiểm CSV audit dùng thư viện chuẩn để tính lại số known/unknown/category theo đúng mẫu số. Các kiểm đó xác minh nội dung gói, không thay thế việc tái chạy phân tích raw. Mã nguồn phân tích và hash input được kèm trong từng nhiệm vụ.

## Trạng thái kỹ thuật và phần chờ người duyệt

- **Sẵn sàng kiểm kỹ thuật:** source gốc, bộ Toy20, kết quả category RR, độ phủ cold và mã tái lập.
- **Chưa có bằng chứng duyệt học thuật:** đề xuất metadata (a)/(b), các quyết định protocol đang mở và nghiệm thu người hướng dẫn.
- **Converter của Thông/San:** gói checker đã có; chưa kiểm đầu ra thực của hai bản cài đặt đó. Mẫu adapter trong gói chỉ là đối chứng cho schema/công cụ.
- **Chuyển riêng cho San:** người dùng yêu cầu để sau; không có tin nhắn trực tiếp cho San trong đợt này.
- **Mô hình:** không có huấn luyện hoặc đánh giá mô hình nơ-ron mới trong các nhiệm vụ này.

Người duyệt có thể bắt đầu ở README từng nhiệm vụ, xem PDF, kiểm các số chính bằng CSV và chạy `tools/verify_handoff.py`. Nếu chọn chính sách category khác, cần ghi rõ quyết định và tạo kết quả mới có provenance, không đổi số cũ mà giữ nhãn cũ.

<a id="du-lieu-ngoai-git"></a>
## Dữ liệu ngoài Git

Các file raw khoảng 2,52 GB và log/clean/manifest dung lượng lớn chưa nằm trên Git. Vị trí trên máy bàn giao:

```text
D:\MaNguon_2026Nov.19-\P0C_MaNguon\code_C\data\raw\
D:\MaNguon_2026Nov.19-\P0C_MaNguon\code_C\data\prepared\
D:\MaNguon_2026Nov.19-\execution_runs\20261129\P0C\{yc164,dg,rr}\
```

Đây là đường dẫn máy người bàn giao, không phải URL tải công khai. Người nhận chạy raw cần có các file đó hoặc đổi tham số đường dẫn sang bản sao đã xác minh trên máy mình. Hash file raw, clean và các input liên quan được lưu trong `analysis_results.json` của nhiệm vụ 2/3. Nguồn và phiên bản Kaggle được ghi trong [báo cáo thực nghiệm](BAO_CAO_THUC_NGHIEM_20261129.md).

Tái lập phân tích thật dùng Python 3.11.9, NumPy 1.26.4, pandas 2.3.3, DuckDB 1.4.2 như từng README. Môi trường `requirements-review.txt` phục vụ kiểm source và gói, không tải raw tự động.

## Tiêu chí của lần gửi duyệt

1. Parent của commit bổ sung đầu tiên đúng `b2c42fd`; mọi thay đổi so với mốc này nằm trong `P0C_MaNguon/`.
2. Các blob source gốc còn nguyên; không thay thuật toán hoặc đổi 18 test để làm kết quả đạt.
3. 18 test P0C đạt trên môi trường ghi trong biên nhận; Toy20 khớp bốn ca và checker nhận ra các lỗi cố ý.
4. Inventory hash đúng sau khi clone; các bảng tổng hợp khớp audit từng item; PDF/README xem được trên GitHub.
5. PR hiển thị bản bàn giao để người phụ trách xem. Trạng thái review chưa được tự đánh dấu là đã duyệt.
