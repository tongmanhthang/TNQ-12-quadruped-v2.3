#!/usr/bin/env bash
# Chuỗi huấn luyện + đánh giá CAD v2.3 (16/12/2026, LỆNH TỔNG HỢP 2(c) + LỆNH 1 mục 2).
# Mô hình: gối VÒNG KÍN models/scene_linkage.xml (D-060). Tên run hậu tố _v23 (không đụng run/kết quả v2.2).
#   1) 6 lượt đi tiến  ttcs_residual_{dr,nodr}_s{0,1,2}_v23  (residual, reward v1, vx 0…0.15, 3M bước, 12 env; seed 0 trước)
#   2) 6 lượt đa hướng ttcs_omni_{dr,nodr}_s{0,1,2}_v23      (--omni: vx ±0.15, vy ±0.05, wz ±0.5; D-056)
#   3) đánh giá: --suite (tải 0…1.2 kg có 0.3, 0.5), --stress, --dirs-suite (10 hướng), đồ thị, chọn policy (D-043)
#   Sau mỗi lượt: video 10 s (MUJOCO_GL=egl) -> results/v2_3/video/
# Bỏ qua lượt đã có final_model.zip / bước đánh giá đã có file kết quả -> chạy lại lệnh này là làm tiếp chỗ dở.
# Log: runs/v23_pipeline.log (tổng), runs/<tên>.log (từng lượt). Xem: tail -f runs/v23_pipeline.log
# Dùng: bash scripts/run_v23_pipeline.sh
#   Giờ nghỉ: DEADLINE="2026-12-17 00:57" bash scripts/run_v23_pipeline.sh -> không bắt đầu lượt mới nếu
#   lượt đó (~MIN_RUN phút) không xong trước DEADLINE; dừng sạch, chạy lại lệnh là làm tiếp.
set -uo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/.venvs/tnq12/bin/python}"
STEPS="${STEPS:-3000000}"
ENVS="${ENVS:-12}"
export PYTHONUNBUFFERED=1 TNQ_SCENE=scene_linkage.xml TNQ_RUN_SUFFIX=_v23
LOG=runs/v23_pipeline.log
R=results/v2_3
mkdir -p "$R/video" "$R/eval_suite" runs
say() { echo "=== $(date '+%F %T') $*" | tee -a "$LOG"; }
MIN_RUN="${MIN_RUN:-32}"   # phút ước tính cho 1 lượt 3M bước + video (đi tiến ~23, omni+DR ~30)
DL=0; [ -n "${DEADLINE:-}" ] && DL=$(date -d "$DEADLINE" +%s)
het_gio() { [ "$DL" -gt 0 ] && [ $(( $(date +%s) + MIN_RUN*60 )) -gt "$DL" ]; }

train_one() {   # $1 = tên, các tham số còn lại cho train.py
  local name=$1; shift
  if [ -f "runs/$name/final_model.zip" ]; then say "bỏ qua $name (đã có)"; return; fi
  if het_gio; then say "DỪNG theo giờ nghỉ ($DEADLINE) trước $name — chạy lại lệnh để làm tiếp"; exit 0; fi
  say "bắt đầu $name ($*)"
  "$PY" scripts/train.py --mode residual --scene scene_linkage.xml --steps "$STEPS" --envs "$ENVS" --name "$name" "$@" \
      > "runs/$name.log" 2>&1
  say "xong $name (mã thoát $?) — $(grep -o 'Xong.*phút' "runs/$name.log" | tail -1)"
}

video_one() {   # $1 = tên run, $2.. = lệnh
  local name=$1; shift
  [ -f "runs/$name/final_model.zip" ] || return
  ls "$R/video/${name}"_*.mp4 >/dev/null 2>&1 && return
  MUJOCO_GL=egl OMP_NUM_THREADS=1 "$PY" scripts/evaluate.py "runs/$name" "$@" --seconds 10 --video \
      --out-dir "$R/video" --out "$R/video/${name}_video.csv" >> "$LOG" 2>&1 \
      && say "video $name -> $R/video/" || say "LỖI video $name (bỏ qua, làm tiếp)"
}

say "BẮT ĐẦU chuỗi v2.3 (mô hình $TNQ_SCENE, $STEPS bước × $ENVS env)"
# video dáng đi gốc (một lần)
ls "$R/video/gait_"*.mp4 >/dev/null 2>&1 || MUJOCO_GL=egl OMP_NUM_THREADS=1 "$PY" scripts/evaluate.py --gait-only --vx 0.15 \
    --seconds 10 --video --out-dir "$R/video" --tag-suffix _v23 --out "$R/video/gait_v23_video.csv" >> "$LOG" 2>&1

# 1) đi tiến
for s in 0 1 2; do
  for v in dr nodr; do
    name="ttcs_residual_${v}_s${s}_v23"; flag=""; [ "$v" = dr ] && flag="--dr"
    train_one "$name" $flag --seed "$s"
    video_one "$name" --vx 0.15
  done
done
# 2) đa hướng
for s in 0 1 2; do
  for v in dr nodr; do
    name="ttcs_omni_${v}_s${s}_v23"; flag=""; [ "$v" = dr ] && flag="--dr"
    train_one "$name" --omni $flag --seed "$s"
    video_one "$name" --vx 0.10 --vy 0.05
  done
done

# 3) đánh giá
if het_gio; then say "DỪNG theo giờ nghỉ ($DEADLINE) trước phần đánh giá — chạy lại lệnh để làm tiếp"; exit 0; fi
export OMP_NUM_THREADS=1 MUJOCO_GL=egl
S="$R/eval_suite"
if [ ! -f "$S/suite_episodes.csv" ]; then
  say "đánh giá --suite"
  "$PY" scripts/evaluate.py --suite --suite-dir "$S" --run-suffix _v23 --loads 0,0.2,0.3,0.4,0.5,0.6,0.8,1.0,1.2 \
      --seconds 10 >> "$LOG" 2>&1 || say "LỖI --suite"
fi
if [ ! -f "$S/stress_episodes.csv" ]; then
  say "đánh giá --stress"
  "$PY" scripts/evaluate.py --stress --suite-dir "$S" --run-suffix _v23 --seconds 10 >> "$LOG" 2>&1 || say "LỖI --stress"
fi
if [ ! -f "$S/dirs_episodes.csv" ]; then
  say "đánh giá 10 hướng --dirs-suite"
  "$PY" scripts/evaluate.py --dirs-suite --suite-dir "$S" --run-suffix _v23 --episodes 10 --seconds 10 >> "$LOG" 2>&1 \
      || say "LỖI --dirs-suite"
fi
say "đồ thị + chọn policy (D-043)"
TNQ_EVAL_DIR="$S" TNQ_TRACE_DIR="$S" "$PY" scripts/plot_results.py --select >> "$LOG" 2>&1 || say "LỖI plot_results --select"
say "XONG chuỗi v2.3"
