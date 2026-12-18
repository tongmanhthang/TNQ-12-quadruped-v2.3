#!/usr/bin/env bash
# Đánh giá + đồ thị + video + chọn policy sau khi chạy xong scripts/run_all_training.sh (11/12/2026).
# Dùng: bash scripts/run_all_eval.sh   -> results/eval_suite/, results/*_vx0.15.mp4, results/trace_*.npz, policies/
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/.venvs/tnq12/bin/python}"
export OMP_NUM_THREADS=1 MUJOCO_GL=egl PYTHONUNBUFFERED=1
S=results/eval_suite
export TNQ_RUN_PREFIX="${TNQ_RUN_PREFIX:-ttcs_residual}"   # ttcs_rv2_residual nếu dùng reward v2 (D-042)
echo "== 1/4 bộ đánh giá đầy đủ (gốc + 6 policy; danh nghĩa + lưới độ vững)"
"$PY" scripts/evaluate.py --suite --seconds 10
echo "== 2/4 bảng + đồ thị + chọn policy"
"$PY" scripts/plot_results.py --select
best_dr=$(awk -F, 'NR>1 && $2=="dr"{print $1; exit}' $S/controller_summary.csv)
best_nodr=$(awk -F, 'NR>1 && $2=="nodr"{print $1; exit}' $S/controller_summary.csv)
echo "   tốt nhất mỗi nhóm: dr=$best_dr nodr=$best_nodr"
echo "== 3/4 vết góc khớp/mô-men + video ở 0.15 m/s (lượt seed 0)"
"$PY" scripts/evaluate.py --gait-only --vx 0.15 --seconds 10 --trace --video --out $S/single_gait_vx0.15.csv
"$PY" scripts/evaluate.py runs/${TNQ_RUN_PREFIX}_$best_dr --vx 0.15 --seconds 10 --trace --video --out $S/single_${best_dr}_vx0.15.csv
"$PY" scripts/evaluate.py runs/${TNQ_RUN_PREFIX}_$best_nodr --vx 0.15 --seconds 10 --trace --video --out $S/single_${best_nodr}_vx0.15.csv
echo "== 4/4 vẽ lại (thêm đồ thị góc khớp)"
"$PY" scripts/plot_results.py
echo "XONG"
