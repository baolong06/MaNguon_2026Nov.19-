#!/bin/bash
# 06/12: D20, Diginetica: thêm seed 4, 5 cho các ô có sd > 2% (SRGNN strip, BERT4Rec keep). Chạy tuần tự.
cd /home/sannguyen/projects/P0_Input/P0B_MaNguon/code_B
PY=.venv/bin/python
echo "=== $(date '+%F %T') D20: seed 4 5, strip ===" | tee -a runs/logs/diginetica_SRGNN_main.log
$PY -W ignore -m p0b.main configs/diginetica.json --model SRGNN --seeds 4 5 --conds strip 2>&1 | tee -a runs/logs/diginetica_SRGNN_main.log
echo "=== $(date '+%F %T') D20: seed 4 5, keep ===" | tee -a runs/logs/diginetica_BERT4Rec_main.log
$PY -W ignore -m p0b.main configs/diginetica.json --model BERT4Rec --seeds 4 5 --conds keep 2>&1 | tee -a runs/logs/diginetica_BERT4Rec_main.log
