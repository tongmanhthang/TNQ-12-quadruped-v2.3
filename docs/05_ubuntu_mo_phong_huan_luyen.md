# 05 — Sang Ubuntu: mô phỏng MuJoCo và huấn luyện PPO (làm theo đúng thứ tự)

Mục tiêu giai đoạn G5–G7 (MASTER_PLAN): có **chính sách đã huấn luyện**, **video robot đi trong mô phỏng**, **đồ thị phần thưởng**,
bảng số liệu đánh giá — tất cả sinh ra từ CAD v2.2 (11/12).

Đã kiểm chứng trên máy Linux của mình (container 2 nhân CPU, Python 3, MuJoCo 3.x, SB3 2.x) ngày 05/12/2026:
cài sạch → `gen_model` → `check_urdf` 11/11 → `pytest` 5/5 → dáng đi gốc → huấn luyện thử 2 triệu bước → video.
Trên máy bạn mình **chưa** chạy được (chưa có quyền truy cập Ubuntu của bạn) → làm theo các bước và đối chiếu số ở bước 3.

---

## Bước 0 — Đưa dự án sang Ubuntu
Clone repo về `~/tnq12` (cần `git lfs install` trước khi clone để lấy đủ file CAD/mesh/video).

Mô phỏng chỉ cần: `robotdog/`, `scripts/`, `tests/`, `models/` (URDF, MJCF, `meshes_v2_2/`, `inertial_cad_v2_2.json`), `cad/v2_2/fusion_fk_measurements.json` (test FK so với CAD), `requirements.txt`.
Thư mục `cad/` (F3D/STEP) **không** cần cho mô phỏng.

## Bước 1 — Cài đặt (1 lệnh, ~5–10 phút)
```bash
cd ~/tnq12
bash scripts/setup_ubuntu.sh
```
Script sẽ: cài `python3-venv ffmpeg libegl1 libgl1 libglfw3` (hỏi mật khẩu sudo) → tạo `.venv` → cài torch CPU + `requirements.txt`
→ sinh URDF/MJCF → kiểm tra → chạy dáng đi gốc. Mỗi lần mở terminal mới: `source .venv/bin/activate`.

## Bước 2 — Xem robot bằng mắt (cần màn hình, không chạy qua SSH)
```bash
python scripts/view.py                 # robot đứng; tab Control bên phải: 12 thanh trượt từng khớp
python scripts/view.py --gait --vx 0.15 # dáng đi trot gốc 0.15 m/s
```
Kiểm bằng mắt: robot đứng trên sàn, không xuyên sàn; kéo thanh trượt thấy đúng khớp (abad xoay quanh trục dọc thân, hip/knee quanh trục ngang);
chân trái/phải không bị ngược. Phím `Ctrl+F`/`F1` xem trợ giúp viewer.

## Bước 3 — Đối chiếu số kiểm tra (phải trùng với bảng này)
| Lệnh | Kết quả trên máy mình (11/12, CAD v2.2) |
|---|---|
| `python scripts/gen_model.py` | khối lượng URDF **2.719 kg** (CAD 2.599 + dây/vít 0.12), giới hạn mô-men 1.79 N·m |
| `python scripts/check_urdf.py` | **11/11 PASS** |
| `python -m pytest -q` | **5 passed** |
| `python scripts/verify_kinematics.py` | K1/K2 sai số ~1e-13 mm; K3 so với Fusion ≤ 0.19 mm |
| `MUJOCO_GL=egl python scripts/evaluate.py --gait-only --vx 0.15 --seconds 10` | không ngã, v_mean 0.160, tau_sat 37.3 % (`results/eval_gait_v2_2.csv`; 0.2 m/s không đạt — đúng như dự kiến với mô hình servo mới) |
| `MUJOCO_GL=egl python scripts/evaluate.py --gait-only --sweep --seconds 8` | **chưa chạy lại đủ dải với v2.2** (mới đo 0.10/0.15/0.20 ở dòng trên). Dự kiến [suy luận]: 0–0.15 m/s bám lệnh; ≥ 0.20 m/s không bám, servo bão hoà (D-035). Ghi lại số thật khi chạy |

Nếu khác nhiều → gửi mình toàn bộ output.

## Bước 4 — Huấn luyện
Chạy thử nhanh (1–2 phút) để chắc mọi thứ ổn: `python scripts/train.py --smoke`.

**Huấn luyện chính cho TTCS** (đi thẳng trên nền phẳng, ngẫu nhiên hoá khối lượng/ma sát/tải để bền):
```bash
python scripts/train.py --mode residual --dr --steps 3000000 --envs $(nproc) --seed 0 --name ttcs_residual_dr_s0
```
- Thời gian ước tính: ~1250 bước/s với 2 nhân (đo được) → 8 nhân khoảng 3–4 nghìn bước/s → **3 triệu bước ≈ 15–25 phút** [ước tính, phụ thuộc CPU].
- Theo dõi: mở terminal khác `source .venv/bin/activate && tensorboard --logdir runs` → trình duyệt `http://localhost:6006`
  (đường `rollout/ep_rew_mean` phải đi lên; `ep_len_mean` → 1000 nghĩa là sống đủ 20 s).
- Để có kết quả đáng tin cho báo cáo: chạy **3 seed** (`--seed 0/1/2`) rồi báo cáo trung bình ± độ lệch.

So sánh để viết báo cáo (tuỳ chọn): `--mode joint --steps 20000000` (RL thuần không dáng đi gốc) — sẽ chậm học hơn nhiều.

## Bước 5 — Đánh giá, video, đồ thị
```bash
MUJOCO_GL=egl python scripts/evaluate.py runs/ttcs_residual_dr_s0 --sweep --seconds 10        # bảng số results/eval_<tên>.csv
MUJOCO_GL=egl python scripts/evaluate.py runs/ttcs_residual_dr_s0 --vx 0.2 --seconds 10 --video  # video results/<tên>_vx0.20.mp4
MUJOCO_GL=egl python scripts/evaluate.py --gait-only --vx 0.2 --seconds 10 --video               # video dáng đi gốc để so sánh
python scripts/plot_training.py runs/ttcs_residual_dr_s0                                        # results/reward_curve_<tên>.png
```
Chép chính sách chọn nộp sang `policies/<tên>/final_model.zip` (thư mục `runs/` không đưa lên Git).

## Bước 6 — Đưa gì vào báo cáo (chỉ số liệu đã đo)
- Bảng `results/eval_*.csv`: vận tốc trung bình, sai số bám, độ lệch ngang, roll/pitch RMS, % thời gian servo chạm giới hạn, có ngã không — **so sánh dáng đi gốc vs chính sách PPO**.
- Đồ thị phần thưởng (3 seed). Video 10 s. Bảng thông số robot (khối lượng, giới hạn khớp — lấy từ `robotdog/config.py`).
- Ghi rõ: kết quả mô phỏng, servo mô hình hoá bằng bộ điều khiển vị trí kp = 30, giới hạn mô-men 1.84 N·m (75 % của 2.45 N·m) — chưa kiểm trên phần cứng.

## Lỗi hay gặp
| Triệu chứng | Cách xử lý |
|---|---|
| `mujoco.FatalError: ... OpenGL` khi làm video | thêm `MUJOCO_GL=egl` trước lệnh (đã cài `libegl1`); máy ảo không GPU: `MUJOCO_GL=osmesa` + `sudo apt install libosmesa6` |
| `view.py` không mở cửa sổ qua SSH | viewer cần màn hình; qua SSH chỉ dùng `evaluate.py --video` |
| `ModuleNotFoundError: robotdog` | chạy lệnh tại thư mục gốc dự án, đã `source .venv/bin/activate` |
| Huấn luyện chậm | `--envs` = số nhân thật (`nproc`); đóng trình duyệt nặng |
