# P0C - Bàn giao nhiệm vụ 1-4 để duyệt v1

**Người phụ trách:** Lương Bảo Long. **Ngày gửi duyệt:** 09/12/2026.

Nhánh `codex/p0c-v1-review` bắt đầu trực tiếp từ commit chung **`b2c42fd0eb479ed1a906bdbf2b20bd09945aa42c`**. Phần bổ sung chỉ thuộc `P0C_MaNguon/`; các module Python, cấu hình, 18 test, fixture Toy20 và README nguồn ngày 19/11/2026 được giữ nguyên. Những thư mục P0A/P0B đã có ở mốc chung được kế thừa trong lịch sử, không có thay đổi A/B trong bản bàn giao này.

## Người duyệt đọc từ đâu?

| Nội dung | Tài liệu hoặc thư mục |
| --- | --- |
| Tóm tắt bàn giao và điều kiện duyệt | [BAN_GIAO_V1.md](BAN_GIAO_V1.md) |
| Nhiệm vụ 1: Toy20 làm kiểm thử chấp nhận | [README Toy20](ban_giao/20261207/nhiem_vu_1_toy20/README_Toy20.md), [PDF 4 trang](ban_giao/20261207/nhiem_vu_1_toy20/Bao_cao_Nhiem_vu_1_Toy20.pdf) |
| Nhiệm vụ 2: quyết định category RetailRocket | [README RR](ban_giao/20261207/nhiem_vu_2_RetailRocket/README_Nhiem_vu_2.md), [PDF 6 trang](ban_giao/20261207/nhiem_vu_2_RetailRocket/Bao_cao_Nhiem_vu_2_RetailRocket.pdf) |
| Nhiệm vụ 3: độ phủ Natural/Cascade | [README độ phủ](ban_giao/20261207/nhiem_vu_3_do_phu_cold/README_Do_phu_cold.md), [PDF 3 trang](ban_giao/20261207/nhiem_vu_3_do_phu_cold/Bao_cao_Nhiem_vu_3_Do_phu_cold.pdf) |
| Nhiệm vụ 4: nguồn nhánh và kiểm thử hiện tại | [Biên nhận kỹ thuật](ban_giao/20261209/checks/verification.json), [log 18 test](ban_giao/20261209/checks/original_P0C_tests.log) |
| Báo cáo thực nghiệm lần 29/11 | [Báo cáo và công bố khác biệt thực thi](BAO_CAO_THUC_NGHIEM_20261129.md) |
| Hướng dẫn source ban đầu | [code_C/README.md](code_C/README.md) |

## Tóm tắt kết quả bàn giao

- **Toy20:** đủ dữ liệu gốc, đáp án sau mỗi bước lọc/chia, manifest, Natural/Cascade/Lost, mọi instance; checker cho bản cài đặt và round trip của converter. Cả T1/T2 ở ngưỡng 2/3 khớp P0C. Việc chuyển riêng cho San vẫn để sau theo yêu cầu người dùng; chưa có bằng chứng chạy converter thực của Thông/San.
- **RetailRocket:** so chính sách chỉ quá khứ với fallback sau cutoff; độ phủ tổng 93,1599% và 94,7710%. Tái lập 3.035 item nhiều mã, đối chiếu từng item và giải thích 904 -> 916 category do thêm 12 category từ 24 item fallback. Đề xuất dùng chính sách chỉ quá khứ cho kết quả chính, chờ nhóm duyệt.
- **Độ phủ cold:** đủ ba dataset, T1/T2, ngưỡng 5; có tử số, mẫu số, unknown và category. Nhóm rỗng ghi N/A. Công bố riêng policy category của RR, không dùng độ phủ toàn log thay cho độ phủ Natural/Cascade.
- **Nguồn và kiểm thử:** nhánh có mốc gốc đúng `b2c42fd`; 18 test gốc được chạy lại trên source bàn giao, kèm kiểm gói và Toy20. Kết quả thực chạy ngày 09/12 nằm trong biên nhận kỹ thuật.

## Chạy kiểm bản bàn giao

Từ thư mục gốc repo, với Python 3.11:

```powershell
py -3.11 -m venv P0C_MaNguon/.venv
P0C_MaNguon/.venv/Scripts/python.exe -m pip install -r P0C_MaNguon/requirements-review.txt
P0C_MaNguon/.venv/Scripts/python.exe P0C_MaNguon/tools/verify_handoff.py
```

Lệnh kiểm chạy 18 test P0C, checker Toy20 và converter control; kiểm SHA-256 của các gói, tính lại các bảng tóm tắt từ CSV audit, kiểm golden độc lập và phạm vi thay đổi với commit gốc. Kết quả mới mặc định ghi vào `.local_checks/`, không ghi đè biên nhận đã gửi duyệt.

Tái chạy các phân tích dữ liệu thật cần nhận thêm raw và đầu ra frozen, xem [hướng dẫn dữ liệu](BAN_GIAO_V1.md#du-lieu-ngoai-git). Chỉ clone repo đủ cho test/Toy20 và kiểm tệp bàn giao, chưa đủ cho toàn bộ phân tích raw.

## Trạng thái duyệt

Đây là bản **gửi duyệt**, không phải xác nhận đã được người hướng dẫn nghiệm thu. Chính sách metadata v1, bước kiểm converter thực tế và việc chuyển riêng cho San vẫn cần theo dõi. Không có thay đổi quyết định nghiên cứu tự động, không huấn luyện mô hình trong lần bàn giao này.
