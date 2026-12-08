# Nhiệm vụ 2 - Quyết định danh mục RetailRocket cho protocol v1

**Phụ trách:** Lương Bảo Long. **Ngày phân tích:** 07/12/2026. **Hạn nhiệm vụ:** 09/12/2026.

## Kết quả dùng để quyết định

Giữ cố định log P0C T1/ngưỡng 5: 1.074.426 tương tác, 303.627 phiên, **46.739 item**, `rho=0`, `data_hash=310e2345efd00fe4`. Hai phương án dùng cùng cutoff `1439835841871` ms và cùng nhóm Natural/Cascade trên **validation hợp test**. Độ phủ được tính theo item duy nhất, không theo event hay tình huống dự đoán.

- **(a) Chỉ quá khứ:** với mỗi item, lấy categoryid muộn nhất có timestamp <= cutoff; không có bản ghi như vậy thì `unknown`.
- **(b) Cho phép fallback tương lai:** giữ quy tắc (a); nếu chưa có bản ghi tại/trước cutoff thì lấy categoryid sớm nhất sau cutoff. Đây là hành vi source P0C hiện tại.

| Chỉ số | (a) Chỉ tại/trước cutoff | (b) Fallback sau cutoff |
| --- | ---: | ---: |
| Tổng item sạch | 46.739 | 46.739 |
| Item có category | 43.542 | 44.295 |
| Item unknown | 3.197 | 2.444 |
| Độ phủ toàn bộ item | 93,1599% | 94,7710% |
| Số category dùng, không tính unknown | 904 | 916 |
| Natural có category / tổng Natural | 197 / 643 | 587 / 643 |
| Natural unknown | 446 | 56 |
| Độ phủ Natural | 30,6376% | 91,2908% |
| Category dùng trong Natural | 110 | 213 |
| Cascade có category / tổng Cascade | 304 / 350 | 313 / 350 |
| Cascade unknown | 46 | 37 |
| Độ phủ Cascade | 86,8571% | 89,4286% |
| Category dùng trong Cascade | 172 | 175 |

**Tác động của (b):** 753 item được bổ sung category, gồm **390 Natural, 9 Cascade, 354 item sạch khác**. Độ phủ tổng tăng 1,6111 điểm phần trăm; Natural tăng **60,6532 điểm phần trăm**, Cascade tăng **2,5714 điểm phần trăm**. Vì vậy mức tăng nhỏ ở toàn bộ dữ liệu che khuất tác động rất lớn lên nhóm cold tự nhiên.

`Natural` là mới về lịch sử tương tác theo định nghĩa P0C, không có nghĩa metadata chắc chắn chưa tồn tại: 197/643 Natural vẫn có bản ghi category trước cutoff.

## Rủi ro sử dụng thông tin tương lai và đề xuất

Ở (b), category của 753 item chỉ được ghi nhận trong metadata sau cutoff. Việc đưa các mã này vào bản chụp metadata tại cutoff sử dụng thông tin chưa có trong lịch sử quan sát được tại thời điểm đó. Nếu category được dùng để tạo đặc trưng, tính điểm hoặc hỗ trợ dự đoán ở thời điểm chia, đánh giá có nguy cơ được hỗ trợ bởi thông tin tương lai; đặc biệt 390/643 item Natural được hưởng fallback này. Đây là rủi ro khả dụng metadata theo thời gian; phân tích hiện tại chưa huấn luyện mô hình nên không định lượng mức tăng HR/MRR/NDCG.

Những timestamp category đầu tiên của nhóm fallback muộn hơn cutoff khoảng **5,36 đến 26,36 ngày**, trung vị **12,36 ngày**. Điều này không chứng minh mức độ trễ so với từng tình huống dự đoán; muốn kết luận ở cấp event phải so với timestamp từng instance. Chính sách đang so sánh ở đây là một snapshot toàn cục tại cutoff.

**Đề xuất để nhóm duyệt:** chọn (a) cho bản chính v1 nếu mục tiêu là tái hiện thông tin có thể quan sát tại mốc chia. Dùng (b) như phân tích độ nhạy có nhãn rõ “cho phép metadata sau cutoff”, và công bố song song độ phủ Natural/Cascade. Nếu nhóm chủ động chọn (b), cần ghi giả định side information này trong protocol. Đây là đề xuất kỹ thuật, chưa phải quyết định đã được người hướng dẫn duyệt. Không đổi âm thầm policy trong source gốc hoặc dùng lại số 94,7710% cho (a).

## 3.035 item nhiều mã: phạm vi, quy tắc và ảnh hưởng

Đếm trên **các item còn sau T1/ngưỡng 5**, lấy số categoryid khác nhau trong **toàn bộ lịch sử properties**, thu được đúng **3.035 item**, bằng 6,4935% của 46.739 item sạch. Nếu chỉ đếm mã nằm trong cây category thì vẫn đúng cùng tập 3.035 item. Trong toàn metadata, không giới hạn vào item sạch, có 23.352 item nhiều mã: hai con số khác nhau vì khác tập sản phẩm.

| Số mã lịch sử / item | Số item |
| --- | ---: |
| 2 | 2.741 |
| 3 | 274 |
| 4 | 20 |
| Tổng | 3.035 |

Trong 3.035 item này có **23 Natural, 23 Cascade, 2.989 item sạch khác**. 2.374 item đã có nhiều mã ngay trong phần lịch sử <= cutoff; 659 item có đúng một mã trước cutoff nhưng nhiều mã nếu nhìn toàn lịch sử; 2 item chưa có mã trước cutoff. Không có timestamp nào của cùng một item mang hai mã khác nhau trong lịch sử nhóm này; cũng không có mâu thuẫn tại timestamp snapshot được chọn.

### Quy tắc chọn mã hiện tại có hai lớp

1. **Reader RetailRocket:** chọn bản ghi categoryid muộn nhất <= cutoff; nếu thiếu thì source gốc fallback sang bản ghi sớm nhất sau cutoff. Đây là nơi giải quyết lịch sử nhiều mã.
2. **`p0base.prep.map_category`:** tổng hợp mã hợp lệ xuất hiện nhiều nhất trong log sạch, hòa theo thứ tự chuỗi. Nhưng reader RR đã gán một mã snapshot duy nhất cho mỗi item trên mọi event, nên lớp này không bỏ phiếu lại giữa các mã trong lịch sử properties.

Do đó, không mô tả quy tắc RR hiện tại là “lấy mã phổ biến nhất trong toàn lịch sử”. Trong 3.035 item, (a) gán được 3.033 item, (b) gán được 3.035. Hai item được fallback là **59865** (`1354|1409`, chọn `1354`) và **346982** (`266|585`, chọn `266`), cả hai thuộc Natural. Với 3.033 item có mã trước cutoff, (b) giữ nguyên mã của (a).

### Độ nhạy của nhãn với các cách chọn mã khác

Các con số dưới đây chỉ là chẩn đoán ảnh hưởng của quy tắc, không thay đổi kết quả chính. Mẫu số là **3.033 item có mã trước cutoff**; đếm item có nhãn khác so với “muộn nhất <= cutoff”. Mode đếm số bản ghi properties theo mã, hòa theo chuỗi, không phải số lượt click.

| Cách chọn thay thế | Item đổi mã trong 3.033 item chung |
| --- | ---: |
| Mã sớm nhất toàn lịch sử | 2.336 |
| Mã muộn nhất toàn lịch sử | 767 |
| Mã có nhiều bản ghi nhất toàn lịch sử | 1.464 |
| Mã có nhiều bản ghi nhất trong phần <= cutoff | 1.879 |

Ba lựa chọn dùng toàn lịch sử có thể nhìn sang tương lai; chỉ dùng để chỉ ra nhãn có thể đổi nhiều dù độ phủ không đổi. Cách lấy mode phần quá khứ cũng có thể khác snapshot hiện hành, vì metadata của một mã cũ có thể được ghi lặp nhiều lần.

## Giải thích 904 trong bản thảo và 916 trong P0C

Gói `P0_Bai_C_Ket_qua.zip` lưu `retailrocket_category_snapshot.json` với policy `latest_categoryid_at_or_before_train_cutoff`, C4 ghi 904 category và 43.542 item có category. Source P0C dùng fallback sau cutoff, có 916 category và 44.295 item có category.

Kiểm tra ở cấp item đã xác nhận:

- Tập 46.739 item sạch của hai bản bằng nhau; danh sách 643 Natural và 350 Cascade cũng bằng nhau.
- Ánh xạ (a) tính lại khớp **46.739/46.739 item** với `cat_rr.json` của bản thảo, không có item lệch.
- Cutoff bản thảo là `1439835832060`, cutoff P0C là `1439835841871`, lệch 9.811 ms. Có **0 bản ghi categoryid** trong khoảng chênh đó; map (a) ở hai cutoff bằng nhau. Chênh lệch cutoff không gây chênh 904/916 trong lần đối chiếu này.
- 753 item fallback bổ sung 729 item vào category đã có, và **24 item** vào **12 category mới**; không có category cũ bị mất. Vì vậy `904 + 12 = 916`.

12 category được thêm là: **112, 1150, 129, 1292, 134, 1354, 1367, 1411, 266, 486, 563, 662**. Đây là mã category dạng chuỗi, không phải thứ hạng hay ID item.

## Kiểm chứng và giới hạn

- Đọc lại đủ hai file properties: 10.999.999 + 9.275.903 = **20.275.902 dòng**; giữ 426.305 + 361.909 = **788.214 dòng categoryid**. SHA-256 của hai file khớp hồ sơ dữ liệu đã khóa.
- Dùng pandas và các hàm nguồn P0C để tạo map; đọc lại raw độc lập bằng DuckDB SQL. Toàn bộ dòng category và cả hai map trên 46.739 item đều khớp giữa hai đường xử lý.
- Map (b) khớp hoàn toàn map đã xuất từ lần chạy P0C trước. Data hash chuẩn hóa của log sạch vẫn là `310e2345efd00fe4`.
- Các mã được chọn cho cả (a)/(b) trên tập item sạch đều có trong `category_tree.csv`; kiểm thêm điều kiện thuộc cây không thay các số chính trong báo cáo. Toàn raw metadata có một số mã ngoài cây, nên không suy rộng kết luận này cho mọi item raw.
- Tác vụ này giữ nguyên split, cold set, `min_len=2`, `min_count=5`; chỉ so chính sách metadata. Không chạy lại mô hình, không sửa module gốc, không thay nhánh Git.

## Tệp bàn giao và cách chạy lại

| Tệp | Nội dung |
| --- | --- |
| `Bao_cao_Nhiem_vu_2_RetailRocket.pdf` | Bản đọc/in gửi duyệt |
| `policy_comparison.csv` | Hai policy x ba nhóm, có mẫu số, known/unknown, category và coverage |
| `item_policy_audit.csv` | Đối chiếu từng item trong 46.739 item, nguồn gốc cold và timestamp category đầu tiên |
| `multi_category_3035_items.csv` | Danh sách 3.035 item, các mã lịch sử và nhãn theo các quy tắc |
| `multi_category_history_rows.csv` | Các dòng categoryid gốc của nhóm 3.035 item |
| `categories_added_by_fallback.csv` | 12 category thêm bởi fallback, số item và phân nhóm |
| `tree_validity_sensitivity.csv` | Kiểm điều kiện mã category thuộc cây |
| `analysis_results.json` | Số liệu chính xác, kiểm chứng, môi trường, input SHA-256 và provenance |
| `analyze_retailrocket_policies.py` | Mã phân tích có tham số đường dẫn, không monkey patch nguồn |

Môi trường đã chạy: Python 3.11.9, NumPy 1.26.4, pandas 2.3.3, DuckDB 1.4.2. Mã cần source P0C và các input đã nêu; không tải dữ liệu hoặc thay ngưỡng tự động. Từ thư mục gói:

```powershell
python -m pip install numpy==1.26.4 pandas==2.3.3 duckdb==1.4.2
python .\analyze_retailrocket_policies.py --repo 'D:\MaNguon_2026Nov.19-' --draft-zip 'C:\Users\LuongBaoLong\Desktop\P0_Bai_C_Ket_qua.zip' --draft-docx 'C:\Users\LuongBaoLong\Desktop\baiC_draft.docx' --out '.\ket_qua_chay_lai'
```

`--repo` cần có source ở `P0C_MaNguon/code_C` và input frozen ở `execution_runs/20261129/P0C/rr`. Raw properties/tree nằm trong `P0C_MaNguon/code_C/data/raw/retailrocket/`. Phải nhận thêm dữ liệu và gói kết quả nếu máy nhận chỉ có bản clone Git. Chọn thư mục output mới khi chạy lại để giữ bản bàn giao hiện tại.

Nguồn đối chiếu: `baiC_draft.docx`, mục 4 Thông tin danh mục; `P0_Bai_C_Ket_qua.zip`, C4, snapshot và map item của bản thảo; module `p0c/readers.py`, `p0base/prep.py`; `stats_rr.json`, `clean_rr_T1_5.csv`, `cold_rr_T1_5.csv` của lần 29/11/2026. Tên file, byte count và hash đầy đủ nằm trong JSON.
