#!/usr/bin/env bash
# Cài môi trường mô phỏng + huấn luyện trên Ubuntu 22.04/24.04 và tự kiểm tra.
# Chạy tại thư mục gốc dự án:   bash scripts/setup_ubuntu.sh
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1/5 Gói hệ thống (cần sudo): python3-venv, ffmpeg, thư viện OpenGL/EGL cho render video"
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip ffmpeg libegl1 libgl1 libglfw3

echo "== 2/5 Môi trường ảo .venv"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
# torch bản CPU (nhẹ hơn nhiều); máy có GPU NVIDIA có thể bỏ --index-url (PPO MLP nhỏ chạy CPU là đủ)
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

echo "== 3/5 Sinh URDF/MJCF từ config + CAD v2.2"
python scripts/gen_model.py

echo "== 4/5 Kiểm tra mô hình"
python scripts/check_urdf.py
python -m pytest -q

echo "== 5/5 Dáng đi gốc (không RL), 8 s mỗi vận tốc"
MUJOCO_GL=egl python scripts/evaluate.py --gait-only --sweep --seconds 8

echo
echo "XONG. Bước tiếp theo: docs/05_ubuntu_mo_phong_huan_luyen.md"
echo "  source .venv/bin/activate"
echo "  python scripts/view.py --gait --vx 0.15         # xem robot (cần màn hình)"
echo "  python scripts/train.py --steps 3000000 --envs \$(nproc) --dr --name ttcs_residual_dr"
