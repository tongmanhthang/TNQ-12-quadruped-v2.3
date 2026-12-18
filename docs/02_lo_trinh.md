# Lộ trình làm từng bước (bám đề cương 6 tuần)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

Hôm nay 05/12/2026 — bạn đang ở **tuần 3** (Xuất URDF, đưa robot vào mô phỏng). Tuần 1–2 bù nhanh bằng mô hình có sẵn ở repo này.

## Bước 0 — Cài đặt (30 phút)
1. Cài Python 3.11/3.12 (tick *Add Python to PATH*), Git, VS Code.
2. Mở terminal trong thư mục `tnq12`, làm theo mục *Cài đặt* trong `README.md`.
3. Đạt khi: `python -m pytest -q` báo `3 passed`, `python scripts/view.py` hiện robot đứng.
4. Gửi mình cấu hình máy (CPU, số luồng, RAM, GPU) để mình tính thời gian huấn luyện.

## Bước 1 — Hiểu mô hình (tuần 3, ~1 ngày)
- Đọc `robotdog/config.py` (mọi kích thước), `robotdog/kinematics.py` (IK/FK).
- Chạy `python -m robotdog.kinematics` → sai số FK(IK) ~0 mm.
- `python scripts/view.py` → tab **Control**: kéo thanh trượt từng khớp, ghi lại chiều quay (dùng cho báo cáo mục "điều khiển được các khớp").
- Thử đổi `femur` trong config → `python scripts/gen_model.py` → xem lại. Đây là chứng minh "mô hình tham số".

## Bước 2 — CAD Fusion + URDF (Windows, ĐÃ CÓ BẢN ĐẦU)
- Mô hình đã dựng trực tiếp trên Fusion của bạn, đã xuất `ban_cu/cad/v0/ThangDog.step`, `ban_cu/cad/v0/ThangDog.f3d`, 13 STL, `models/tnq12.urdf`.
- Việc của bạn: **Save** document trong Fusion, vẽ bản vẽ 2D (File → New Drawing → From Design: thân 3 hình chiếu + 1 chân + bảng kê), xem `docs/03_fusion_cad.md`.

## Bước 3 — Dáng đi gốc (tuần 4, nửa ngày)
- `python scripts/view.py --gait --vx 0.2`
- `python scripts/evaluate.py --gait-only --sweep` → `ban_cu/results/eval_gait.csv` = **số liệu đối chứng** (không RL).

## Bước 4 — Huấn luyện PPO (tuần 4–5)
1. `python scripts/train.py --smoke` (kiểm tra).
2. `python scripts/train.py --steps 3000000 --envs 8` (để máy chạy qua đêm).
3. `tensorboard --logdir runs` → xem `rollout/ep_rew_mean` tăng, `ep_len_mean` → 1000 (không ngã).
4. Đánh giá: `evaluate.py runs/residual_s0 --sweep` và `--video`.
5. Chỉnh hàm thưởng trong `robotdog/env.py` (`_reward`) — mỗi lần chỉnh **ghi lại**: thay đổi gì, vì sao, kết quả (bảng). Đây là nội dung "chỉnh hàm thưởng" trong đề cương.
6. Copy `runs/<tên>/final_model.zip` → `policies/` để đưa lên Git.

## Bước 5 — Đánh giá + tài liệu (tuần 5–6)
- Bảng so sánh: dáng đi gốc vs PPO (v_err, lệch ngang, roll/pitch RMS, % bão hoà mô-men, ngã).
- Đồ thị: `plot_training.py`, video mp4.
- Báo cáo Word + slide PPT: mình làm cùng bạn khi đã có số liệu thật từ máy bạn.

## Bước 6 — Đưa lên GitHub
```bash
git init
git add .
git commit -m "TNQ-12: mo hinh, mo phong, huan luyen PPO"
git remote add origin https://github.com/<tai-khoan>/tnq12.git
git push -u origin main
```

## Kết quả kiểm tra mình đã chạy (05/12/2026, máy ảo 2 CPU) — chỉ để xác minh quy trình
- IK/FK: sai số 0 mm; FK của URDF (mesh Fusion) khớp FK Python; 3 test pass.
- Dáng đi gốc (không RL), lệnh 0.2 m/s, 10 s: không ngã, đi 1.98 m.
- PPO residual 600k bước (~9 phút): episode sống đủ 20 s; so với dáng đi gốc, % thời gian có servo chạm
  giới hạn mô-men giảm từ ~54–86% xuống ~42–58%, nhưng còn trôi ngang tới ~1 m ở 0.3 m/s
  (chạy với hộp va chạm thân cũ, trước khi cập nhật theo Fusion). Bản chính cần ≥3 triệu bước trên Ubuntu.
