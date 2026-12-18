#!/usr/bin/env bash
# Chạy lần lượt 6 lần huấn luyện cho TTCS + đề tài 2 (residual, có/không DR, 3 seed × 3M bước).
# Mỗi lần ghi log ra runs/<tên>.log (xem trực tiếp: tail -f runs/<tên>.log).
# Chạy tuần tự với 12 env: đo trên i7-9850H nhanh hơn chạy song song (11/12: 2 571 bước/s so với 2 080 khi 3×4 env).
# Dùng: bash scripts/run_all_training.sh   (cần venv đã kích hoạt hoặc ~/.venvs/tnq12)
set -uo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/.venvs/tnq12/bin/python}"
STEPS="${STEPS:-3000000}"
ENVS="${ENVS:-12}"
RV="${RV:-1}"                       # phiên bản phần thưởng (D-042); v1 -> tên ttcs_residual_*, v2 -> ttcs_rv2_residual_*
PREFIX="ttcs_residual"; [ "$RV" = 2 ] && PREFIX="ttcs_rv2_residual"
export PYTHONUNBUFFERED=1
for s in 0 1 2; do
  for v in dr nodr; do
    name="${PREFIX}_${v}_s${s}"
    if [ -f "runs/$name/final_model.zip" ]; then echo "bỏ qua $name (đã có)"; continue; fi
    flag=""; [ "$v" = dr ] && flag="--dr"
    echo "=== $(date '+%F %T') bắt đầu $name" | tee -a runs/run_all.log
    "$PY" scripts/train.py --mode residual $flag --reward-version "$RV" --steps "$STEPS" --envs "$ENVS" --seed "$s" --name "$name" > "runs/$name.log" 2>&1
    echo "=== $(date '+%F %T') xong $name (mã thoát $?)" | tee -a runs/run_all.log
  done
done
