#!/bin/bash
# 06/12: chạy tiếp G4 Yoochoose tuần tự (sau sự cố GPU Xid 62), rồi chẩn đoán SR-GNN Diginetica strip seed 2.
cd /home/sannguyen/projects/P0_Input/P0B_MaNguon/code_B
PY=.venv/bin/python
for m in SRGNN BERT4Rec; do
  echo "=== $(date '+%F %T') chạy tiếp (tuần tự) ===" | tee -a runs/logs/yoochoose64_${m}_main.log
  $PY -W ignore -m p0b.main configs/yoochoose64.json --model $m 2>&1 | tee -a runs/logs/yoochoose64_${m}_main.log
done
echo "=== $(date '+%F %T') chẩn đoán: chạy lại SRGNN strip seed 2 (so với 0,2786) ===" | tee -a runs/logs/diginetica_SRGNN_diag_s2.log
$PY -W ignore -m recbole_adapter.train_eval runs/diginetica_diag/config.json --model SRGNN --cond strip --seed 2 \
  --epochs 11 --lr 0.0003 --hidden 128 --reg 0.0001 2>&1 | tee -a runs/logs/diginetica_SRGNN_diag_s2.log
echo "=== $(date '+%F %T') xong chuỗi ===" | tee -a runs/logs/diginetica_SRGNN_diag_s2.log
