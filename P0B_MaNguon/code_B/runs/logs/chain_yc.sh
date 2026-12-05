#!/bin/bash
# Chờ job tinh chỉnh Diginetica của <model> kết thúc; nếu đủ 8 cấu hình (complete) thì tinh chỉnh Yoochoose 1/64.
M=$1; S=$2
cd /home/sannguyen/projects/P0_Input/P0B_MaNguon/code_B
while tmux has-session -t "$S" 2>/dev/null; do sleep 60; done
if .venv/bin/python -c "import json,sys; sys.exit(0 if json.load(open('runs/diginetica/tune/${M}_selected.json'))['complete'] else 1)"; then
  echo "[$(date '+%F %T')] Diginetica $M xong, bắt đầu Yoochoose"
  .venv/bin/python -W ignore -m p0b.tune configs/yoochoose64.json --model "$M"
else
  echo "[$(date '+%F %T')] Diginetica $M CHƯA đủ cấu hình, không chạy Yoochoose"
fi
