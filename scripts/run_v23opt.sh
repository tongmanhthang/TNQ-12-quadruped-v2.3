#!/usr/bin/env bash
# LỆNH CHUẨN TTCS (17/12/2026) — chuỗi B1(đánh giá) → B2 → B3 → B4, chạy LẦN LƯỢT, 12 luồng.
#   B1: đánh giá ví dụ gốc Leika (đã huấn luyện ở ~/leika_baseline, ngoài repo) — chờ lượt huấn luyện Leika xong
#   B2: TNQ-12 v2.3 + hàm thưởng gốc Leika (--reward-version 3), 3M bước, seed 0, DR
#   B3: huấn luyện tiếp 3 run đi thẳng DR _v23 từ 3M lên 6M (--resume) → _v23opt, seed 0 → 1 → 2
#   B4: scripts/run_v23opt_eval.sh (nếu có)
# Mốc cứng: HARD_STOP (mặc định 20:10) — lượt huấn luyện đang chạy bị dừng (SIGINT), dùng checkpoint mới nhất.
# Chạy:  setsid nohup bash scripts/run_v23opt.sh > runs/v23opt.stdout 2>&1 < /dev/null &
#        tail -f runs/v23opt.log
set -u
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/.venvs/tnq12/bin/python}"
export TNQ_SCENE=scene_linkage.xml
LOG=runs/v23opt.log
R=results/v2_3opt
mkdir -p "$R/video" runs
HARD_STOP="${HARD_STOP:-2026-12-17 20:10}"
HS=$(date -d "$HARD_STOP" +%s)
say() { echo "=== $(date '+%F %T') $*" | tee -a "$LOG"; }
con_lai() { echo $(( HS - $(date +%s) )); }

train_until() {   # $1 = tên, còn lại = tham số train.py; dừng ở HARD_STOP
  local name=$1; shift
  if [ -f "runs/$name/final_model.zip" ]; then say "bỏ qua $name (đã có)"; return; fi
  local left; left=$(con_lai)
  if [ "$left" -lt 300 ]; then say "CHƯA LÀM $name: còn ${left}s tới mốc $HARD_STOP"; return; fi
  say "bắt đầu $name ($*) — còn $((left/60)) phút tới mốc cứng"
  timeout --signal=INT "$left" "$PY" scripts/train.py --mode residual --scene scene_linkage.xml --envs 12 \
      --name "$name" "$@" > "runs/$name.log" 2>&1
  local rc=$?
  say "xong $name (mã thoát $rc) — $(grep -o 'Xong.*phút' "runs/$name.log" | tail -1)"
  [ "$rc" = 124 ] && say "$name bị dừng ở mốc cứng — dùng checkpoint mới nhất trong runs/$name/ckpt/"
}

video_one() {
  local name=$1; shift
  [ -f "runs/$name/final_model.zip" ] || return
  MUJOCO_GL=egl OMP_NUM_THREADS=1 "$PY" scripts/evaluate.py "runs/$name" "$@" --seconds 10 --video \
      --out-dir "$R/video" --out "$R/video/${name}_video.csv" >> "$LOG" 2>&1 \
      && say "video $name" || say "LỖI video $name"
}

# ---- B1: chờ huấn luyện Leika xong rồi đánh giá
LK=$HOME/leika_baseline
while ps -eo args | grep -q "^python train_mj.py"; do sleep 20; done
if [ -f "$LK/runs/leika_goc_dr_s0/final_model.zip" ] && [ ! -f "$LK/ket_qua/leika_eval.csv" ]; then
  say "B1 đánh giá ví dụ Leika"
  (cd "$LK/SpotMicroESP32-Leika-master/simulation" && PYTHONPATH=$PWD MUJOCO_GL=egl OMP_NUM_THREADS=1 \
      "$PY" "$LK/danh_gia_leika.py" "$LK/runs/leika_goc_dr_s0" --out "$LK/ket_qua" >> "$LK/logs/eval.log" 2>&1) \
      && say "B1 xong đánh giá" || say "LỖI B1 đánh giá"
fi

# ---- B2
train_until ttcs_leikarew_dr_s0_v23opt --dr --seed 0 --reward-version 3 --steps 3000000
video_one ttcs_leikarew_dr_s0_v23opt --vx 0.15

# ---- B3
for s in 0 1 2; do
  train_until "ttcs_residual_dr_s${s}_v23opt" --dr --seed "$s" --steps 3000000 \
      --resume "runs/ttcs_residual_dr_s${s}_v23/final_model.zip" --env-seed-offset 1000
done

# ---- B4
if [ -f scripts/run_v23opt_eval.sh ]; then
  say "B4 đánh giá"
  bash scripts/run_v23opt_eval.sh >> "$LOG" 2>&1 || say "LỖI B4"
fi
say "XONG chuỗi v23opt"
