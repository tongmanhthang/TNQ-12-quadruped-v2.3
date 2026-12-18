#!/usr/bin/env bash
# B4 + phần sản phẩm của B5 (LỆNH CHUẨN TTCS 17/12/2026). Gọi từ scripts/run_v23opt.sh, hoặc chạy tay.
set -u
cd "$(dirname "$0")/.."
PY="${PY:-$HOME/.venvs/tnq12/bin/python}"
export TNQ_SCENE=scene_linkage.xml MUJOCO_GL=egl OMP_NUM_THREADS=1
say() { echo "=== $(date '+%F %T') $*"; }
# B2 bổ sung (Code tự quyết, D-063): thêm seed 1, 2 cho hàm thưởng Leika nếu còn ≥ 26 phút tới mốc cứng huấn luyện
HS=$(date -d "${HARD_STOP:-2026-12-17 20:40}" +%s)
for s in 1 2; do
  n="ttcs_leikarew_dr_s${s}_v23opt"
  [ -f "runs/$n/final_model.zip" ] && continue
  left=$(( HS - $(date +%s) ))
  if [ "$left" -lt 1560 ]; then say "CHƯA LÀM $n (còn ${left}s)"; continue; fi
  say "bắt đầu $n (B2 bổ sung)"
  timeout --signal=INT "$left" "$PY" scripts/train.py --mode residual --scene scene_linkage.xml --envs 12 --name "$n" \
      --dr --seed "$s" --reward-version 3 --steps 3000000 > "runs/$n.log" 2>&1
  say "xong $n (mã thoát $?)"
done
say "B4 eval_v23opt.py --select"
"$PY" scripts/eval_v23opt.py --select || say "LỖI eval_v23opt"
# video 10 s policy đã chọn (nếu là bản 6M thì chưa có video)
PICK=$("$PY" -c "import json;print(json.load(open('results/v2_3opt/eval/selection.json'))['picked'] or '')" 2>/dev/null)
case "$PICK" in
  dr_s*_6M) s=${PICK:4:1}; run="ttcs_residual_dr_s${s}_v23opt"
     "$PY" scripts/evaluate.py policies/ttcs_fwd_dr_v23opt --vx 0.15 --seconds 10 --video --out-dir results/v2_3opt/video \
        --out "results/v2_3opt/video/ttcs_fwd_dr_v23opt_video.csv" \
       && cp -n results/v2_3opt/video/ttcs_fwd_dr_v23opt_vx0.15.mp4 "results/v2_3opt/video/${run}_vx0.15.mp4"
     say "video policy chọn ($PICK)";;
  *) say "policy chọn $PICK — video 10 s đã có trong results/v2_3/video/";;
esac
say "bộ giữ hướng P (tuỳ chọn)"
"$PY" scripts/eval_heading_p.py || say "LỖI eval_heading_p"
say "hình"
"$PY" scripts/plot_v23opt.py || say "LỖI plot_v23opt"
say "video demo"
"$PY" scripts/make_demo_v23.py || say "LỖI make_demo_v23"
say "B4 xong"
