# Nhiệm vụ 3 - Độ phủ danh mục của Natural và Cascade

**Bảo Long - 07/12/2026. Hạn: 13/12/2026.**

## 1. Mẫu số và chính sách

Giữ đầu ra P0C của ba bộ ở T1/T2, `min_len=2`, `min_count=5`, `rho=0`. Mỗi nhóm gồm ID item duy nhất trên **validation hợp test**, không chỉ test và không đếm event. Độ phủ = số item trong nhóm có mã category hợp lệ / tổng item của đúng nhóm. Nhóm rỗng ghi N/A.

YC chỉ chấp nhận mã 1-12; DG dùng mã không thiếu theo reader nguồn. Ánh xạ item chọn mã hợp lệ xuất hiện nhiều nhất trong log sạch của **từng nhánh**, hòa theo thứ tự chuỗi. Không lấy map T1 rồi dùng cho YC/DG T2.

RR có hai bảng: bảng khớp source giữ snapshot **T1/ngưỡng 5** và fallback tương lai như code gốc; bảng chính sách v1 tính riêng (a) quá khứ và (b) fallback tại cutoff của từng nhánh. Chưa coi phương án nào đã được người hướng dẫn duyệt.

## 2. Bảng khớp hành vi mã nguồn P0C hiện tại

| Dataset | Thứ tự / ngưỡng | Natural có category / tổng | Cascade có category / tổng |
| --- | --- | ---: | ---: |
| Yoochoose 1/64 | T1_5 | 7/11 = 63,6364% | N/A (nhóm rỗng) |
| Yoochoose 1/64 | T2_5 | 615/662 = 92,9003% | 2.015/2.125 = 94,8235% |
| Diginetica | T1_5 | 238/238 = 100,0000% | 13/13 = 100,0000% |
| Diginetica | T2_5 | 10.036/10.036 = 100,0000% | 17.331/17.331 = 100,0000% |
| RetailRocket | T1_5 | 587/643 = 91,2908% | 313/350 = 89,4286% |
| RetailRocket | T2_5 | 6.620/8.194 = 80,7908% | 20.245/23.068 = 87,7623% |

Bốn ô DG là 100% theo khả dụng category của reader, không phải kết luận đã xác minh ngữ nghĩa mọi mã. YC T1 có 0 Cascade; không thay N/A bằng 0%. RR trong bảng này có sử dụng metadata sau cutoff khi source fallback.

## 3. RetailRocket: kết quả cho quyết định policy của v1

| Thứ tự | Policy tại cutoff nhánh | Natural | Cascade |
| --- | --- | ---: | ---: |
| T1_5 | (a) chỉ tại/trước cutoff | 197/643 = 30,6376% | 304/350 = 86,8571% |
| T1_5 | (b) fallback sau cutoff | 587/643 = 91,2908% | 313/350 = 89,4286% |
| T2_5 | (a) chỉ tại/trước cutoff | 5.004/8.194 = 61,0691% | 19.780/23.068 = 85,7465% |
| T2_5 | (b) fallback sau cutoff | 6.620/8.194 = 80,7908% | 20.245/23.068 = 87,7623% |

Ở T2, policy (b) bổ sung category cho **1.616 Natural và 465 Cascade** so với (a). Đây là phần metadata tương lai, không phải thêm sản phẩm vào nhóm. Ở T1, hai số tương ứng là 390 và 9, khớp nhiệm vụ 2.

Mốc metadata T1: **1439835841871 ms**. Mốc T2 riêng: **1439856764850 ms**. So từng item cho thấy map tại hai mốc bằng nhau trên 993 item cold T1 và 31.262 item cold T2 cho cả (a)/(b). Do đó số của snapshot cố định và cutoff riêng trùng nhau **trong lần dữ liệu này**; không suy ra có thể bỏ qua cutoff ở các dataset/phiên bản khác.

Tất cả mã đã chọn trên tập item RR của cả hai nhánh đều có trong cây category (số known ngoài cây bằng 0). Không bổ sung các mã thiếu bằng category khác để ép độ phủ.

## 4. Kiểm chứng

- Tính lại Natural/Cascade/Lost từ log chuẩn hóa gốc, log sạch và cutoff của từng nhánh; khớp sáu danh sách cold đã lưu.
- So ánh xạ category của mọi item trong sáu ca với một cài đặt độc lập dùng Python Counter và khóa hòa theo chuỗi.
- RR đọc raw properties bằng DuckDB SQL và so map thời gian với reader P0C/pandas, cho cả cutoff T1/T2.
- Các file clean/manifest/cold đầu vào có SHA-256 ghi trong JSON. `data_hash` chuẩn hóa được lưu cho từng ca.
- Kết quả T1 RR khớp số đã công bố ở nhiệm vụ 2. Không huấn luyện mô hình, không sửa source, không thực hiện công việc Git nhiệm vụ 4.

## 5. Tệp bàn giao

| Tệp | Nội dung |
| --- | --- |
| `coverage_source_compatible.csv` | 12 dòng của 3 dataset x 2 nhánh x 2 nhóm theo code gốc |
| `coverage_RR_per_branch_cutoff.csv` | 8 dòng RR: hai nhánh x hai policy x hai nhóm |
| `coverage_all_policies.csv` | Toàn bộ 28 dòng, gồm thêm đối chiếu snapshot T1 cố định |
| `cold_item_category_audit.csv` | ID cold, category, tính hợp lệ, cutoff và panel của từng phép tính |
| `RR_mapping_summaries.csv` | Known/unknown/category của toàn item RR theo mỗi policy và cutoff |
| `analysis_results.json` | Số đầy đủ, provenance, kiểm chứng, môi trường và input hashes |
| `analyze_task3_coverage.py` | Mã chạy lại với tham số đường dẫn |

## 6. Chạy lại

Cần nhận thêm raw và các đầu ra frozen `execution_runs/20261129/P0C/{yc164,dg,rr}`; chỉ clone repo chưa có đủ dữ liệu thật.

```powershell
python -m pip install numpy==1.26.4 pandas==2.3.3 duckdb==1.4.2
python .\analyze_task3_coverage.py --repo 'D:\MaNguon_2026Nov.19-' --out '.\ket_qua_chay_lai'
```

Phiên bản chuẩn tham chiếu: source `b2c42fd`, phân tích ngày 07/12/2026. Đầu ra dùng mốc và nhóm thật của từng nhánh; quyết định category của v1 vẫn cần nhóm duyệt.