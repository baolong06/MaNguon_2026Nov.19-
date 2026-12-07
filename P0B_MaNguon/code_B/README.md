# code_B — bộ đo phía đầu vào của bài B (cụm P0) · phiên bản 1.0-B (19/11/2026)

Đi kèm bộ tài liệu P0B_01 … P0B_07 (19/11/2026). Gói `p0base/` là p0base v1.2.1 (v1.1 + làm tròn số nguyên nửa lên D06/D07, nhãn natural cho item rút không có lượt train D07a).

Môi trường đã kiểm (19/11/2026): Python 3.13.17 · numpy 2.5.5 · pandas 3.1.1 · pytest 9.2.0.

```
python -m p0b.prepare configs/toy20.json          # tạo data/toy20/unified (ρ = 0,2) và unified_rho0 (tham chiếu)
python -m p0b.run_toy configs/toy20.json          # chạy trọn dây chuyền với M-last, M-all; ghi runs/*.csv, runs/run_*.json
python -m recbole_adapter.make_atomic data/toy20 runs/atomic   # tệp nguyên tử RecBole cho strip / keep / ref
python -m p0b.integrity configs/toy20.json        # 8 kiểm tra toàn vẹn (dừng nếu có mục KHÔNG ĐẠT)
python -m pytest -q tests/test_toy20_b.py         # 28 kiểm thử: tay ↔ máy, quy tắc tầng, thống kê, toàn vẹn, ràng buộc từ vựng, adapter RecBole
```

| Mô-đun | Giai đoạn (file 05) | Việc |
|---|---|---|
| p0b/prepare.py | GĐ0 | Hai hợp đồng dữ liệu từ cùng log: P0 (ρ = 0,2) và tham chiếu (ρ = 0) |
| p0b/conditions.py | GĐ1 | Nạp cặp, kiểm khóa băm, kiểm CÙNG manifest, tập ứng viên I \ I_cold |
| p0b/strata.py | GĐ2 | Tầng K0–K3, khoảng cách tới cuối, tiền tố strip/keep, bảng B1 |
| p0b/toymodels.py | GĐ3 (đồ chơi) | M-last, M-all — mô hình đếm ID-based, chỉ để kiểm dây chuyền |
| p0b/score.py | GĐ4 | (b, τ), HR/RR/NDCG@K cho strip/keep/ref; trung bình qua seed |
| p0b/stats_b.py, p0b/did.py | GĐ5 | D_k, Δ_k, H2, strip − keep, TOST, khoảng cách phổ biến − đuôi dài, phép thử giả, RQ-B4, ablation |
| p0b/integrity.py | B-P3 (file 04) | Tám kiểm tra toàn vẹn; instances_strata_{valid,test}.csv; integrity_report.json |
| p0b/run_toy.py | GĐ6 | Chạy trọn, xuất bảng và nhật ký (p0base.runlog) |
| recbole_adapter/make_atomic.py | file 07, D32 | Tệp .inter cho ba điều kiện, giữ 50 sản phẩm cuối; báo cáo từ vựng |
| recbole_adapter/models.py | D31 | BERT4RecP0B: sửa lỗi bỏ sản phẩm đầu khi chấm của RecBole 1.2.1 |
| recbole_adapter/train_eval.py | G2, D15, D20 | Huấn luyện RecBole số epoch cố định; (b, τ) trên I \ I_cold; đối chiếu bộ đánh giá RecBole ở strip |
| p0b/tune.py | G3, D19 | Lưới 8 cấu hình × 50 epoch trên valid strip; chọn và đóng băng cấu hình, E* |
| p0b/main.py | G4, D20 | Chạy chính seed × strip/keep/ref với cấu hình đóng băng; kiểm độ lệch chuẩn qua seed |
| p0b/g5.py | G5, D21–D25 | φ trung bình qua seed từ (b, τ); họ khẳng định với Holm; H4, H3, phép thử giả, khoảng cách, độ nhạy bỏ seed; `--models SASRec --out runs/g5_sasrec` cho mô hình mở rộng (không có họ khẳng định) |

Ghi chú: trên toy20 mỗi tầng chỉ có MỘT tình huống, nên khoảng tin cậy và p chỉ minh họa cơ chế, không mang ý nghĩa thống kê.
Cấu hình RecBole bắt buộc: `benchmark_filename: [train, valid, test]`, `alias_of_item_id: [item_id_list]`, `MAX_ITEM_LIST_LENGTH: 50`; BERT4Rec dùng `BERT4RecP0B`. (b, τ) tự tính từ `full_sort_predict` trên I \ I_cold.
