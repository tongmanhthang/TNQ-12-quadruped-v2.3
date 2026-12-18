# 07 — Kết quả cho báo cáo (cập nhật dần)

Dùng để viết báo cáo TTCS, slide và bài báo. Mỗi mục ghi: ngày, lệnh, cấu hình, số liệu, file hình/video, nhận xét ([đo được] / [nhận định]).

## Thiết kế (đã có, 11/12/2026)
- CAD, bản vẽ, ảnh: `cad/v2_2/` · Đánh giá: `02_DESIGN/CAD_AUDIT_v2_2.md`, `DESIGN_REVIEW_v2_2.md`, `INDEPENDENT_REVIEW_v2_2.md` · FK/IK: `02_DESIGN/KINEMATICS.md`, `results/kinematics/`
- Dáng đi gốc (không RL): `results/eval_gait_v2_2.csv` · Tải servo/độ bền: `results/mechanics/`

## Mô phỏng / huấn luyện
(chưa có kết quả huấn luyện — ghi từ đây)

### 11/12/2026 — Kiểm tra môi trường trên Windows (Code)
- Máy: Windows 10 Pro, CPU (không dùng GPU). Python 3.14.6 (Anaconda, `E:\anaconda1`) trong `.venv`.
- Phiên bản đã cài: torch 2.15.0+cpu, mujoco 4.1.0, gymnasium 1.4.0, stable-baselines3 2.9.2, numpy 2.5.5. Lưu ý: docs/05 kiểm trên MuJoCo 3.x, SB3 2.x; ở đây là MuJoCo 4.x.
- Lệnh và kết quả [đo được]:

| Lệnh | Kết quả Windows | Kỳ vọng (docs/05) |
|---|---|---|
| `python scripts/gen_model.py` | URDF 2.719 kg (CAD 2.599 + dây/vít 0.12), mô-men 1.79 N·m | 2.719 kg, 1.79 N·m ✅ |
| `python scripts/check_urdf.py` | 11/11 PASS (mục 7: URDF 2.723 kg so với config 2.719 kg, dung sai 0.02 kg) | 11/11 PASS ✅ |
| `python -m pytest -q` | 5 passed (0.53 s) | 5 passed ✅ |

- [đo được] Trên Windows, `gen_model.py` sinh nội dung giống hệt file trong repo nhưng đổi xuống dòng LF → CRLF (do `write_text` ở chế độ văn bản). Đã khôi phục bản LF gốc để cây Git sạch.
- [nhận định] Chênh 4 g ở mục 7 là do làm tròn số trong URDF, nằm trong dung sai và có từ trước (nội dung file không đổi).

### 11/12/2026 15:20 — Kiểm tra môi trường + dáng đi gốc + chạy thử huấn luyện trên Ubuntu (Code)
- Máy [đo được]: Ubuntu 22.04.5, Intel i7-9850H (6 nhân / 12 luồng, `nproc` = 12), RAM 15 GiB, GPU Quadro T2000 4 GB (không dùng: PPO với MLP nhỏ chạy CPU). Python 3.10.12.
- Môi trường: venv Linux tại `~/.venvs/tnq12` (ngoài repo, vì `~/tnq12/.venv` là venv Windows chép sang, không chạy được trên Linux — để nguyên). Cài theo `scripts/setup_ubuntu.sh` bước 2 (torch CPU + `requirements.txt`): torch 2.14.1+cpu, mujoco 3.17.0, gymnasium 1.4.0, stable-baselines3 2.9.2, numpy 2.2.6, imageio-ffmpeg 0.8.2. Bước 1 của script (apt) không chạy được vì sudo cần mật khẩu; các gói cần đã có sẵn trừ `ffmpeg` hệ thống — video dùng ffmpeg đi kèm `imageio-ffmpeg` nên không cần [nhận định, chưa thử xuất video].
- Kiểm tra mô hình [đo được]:

| Lệnh | Kết quả Ubuntu | Kỳ vọng (docs/05) |
|---|---|---|
| `python scripts/gen_model.py` | 2.719 kg, 1.79 N·m; `models/` giống hệt bản Git (git status không đổi) | ✅ |
| `python scripts/check_urdf.py` | 11/11 PASS | ✅ |
| `python -m pytest -q` | 5 passed | ✅ |
| `python scripts/verify_kinematics.py` | K1 ≤ 1.5e-13 mm, K2 ≤ 1.4e-13 mm, K3 (so Fusion) max 0.184 mm, TB 0.099 mm | ≤ 0.19 mm ✅ |

  Ghi chú: `verify_kinematics.py` ghi đè `results/kinematics/` — khác bản Git chỉ ở nhiễu số ~1e-14 mm; đã `git restore` để giữ bản gốc.

- Dáng đi gốc (không RL), `MUJOCO_GL=egl python scripts/evaluate.py --gait-only --vx <v> --seconds 10` — **trùng từng chữ số** với `results/eval_gait_v2_2.csv` (Windows/cloud) [đo được]:

| vx lệnh | v_mean | lateral (m) | tau_sat % | ngã |
|---|---|---|---|---|
| 0.10 | 0.107 | 0.001 | 19.9 | không |
| 0.15 | 0.160 | −0.422 | 37.3 | không |
| 0.20 | 0.159 | −1.152 | 90.1 | không |

- Quét dải (lần đầu chạy đủ dải với v2.2), `--gait-only --sweep --seconds 8` → `results/ubuntu_2026-12-11/eval_gait_sweep_8s.csv` [đo được]:

| vx lệnh | v_mean | dist x (m) | lateral (m) | roll/pitch RMS (°) | tau_sat % | ngã |
|---|---|---|---|---|---|---|
| 0.00 | 0.000 | −0.002 | 0.000 | 0.00 / 0.02 | 0.0 | không |
| 0.05 | 0.050 | 0.399 | −0.008 | 0.40 / 0.27 | 16.9 | không |
| 0.10 | 0.107 | 0.844 | −0.001 | 0.52 / 0.49 | 20.4 | không |
| 0.15 | 0.159 | 1.194 | −0.336 | 1.05 / 1.21 | 39.5 | không |
| 0.20 | 0.159 | 0.379 | −0.975 | 2.02 / 2.69 | 89.7 | không |
| 0.25 | 0.252 | 1.882 | 0.415 | 0.89 / 0.92 | 71.8 | không |
| 0.30 | 0.252 | 1.882 | 0.415 | 0.89 / 0.92 | 71.8 | không |

  [nhận định] (1) 0.25 và 0.30 cho kết quả giống hệt → nhiều khả năng sải chân bị kẹp ở `GaitParams.max_stride = 0.090 m` nên hai lệnh thành cùng một dáng đi (chưa kiểm bằng log sải). (2) Không đơn điệu: 0.20 hỏng (bão hoà 90 %, robot quay lệch) nhưng 0.25 lại bám được với bão hoà 72 % — có thể do tần số/sải khác nhau rơi vào cộng hưởng khác; chưa đủ cơ sở, cần chạy nhiều seed/thời gian dài hơn trước khi đưa vào báo cáo. (3) `v_mean` là vận tốc trong hệ thân, không phải quãng đường/thời gian: ở 0.20 m/s robot quay nên `dist` x chỉ 0.38 m/8 s dù `v_mean` = 0.159 → báo cáo nên dùng cả `dist`/`lateral`, không chỉ `v_mean`. (4) Bão hoà ≥ 70 % ở ≥ 0.20 m/s là không thực tế cho servo thật → vẫn ủng hộ giới hạn ~0.15 m/s cho phần cứng.

- Huấn luyện thử [đo được]:
  - `python scripts/train.py --smoke` (20 000 bước, 2 env, residual, vx_range mặc định (0, 0.30)): chạy hết, 0.4 phút, ep_len_mean 1000, ep_rew_mean 125 (không có ý nghĩa — chỉ kiểm pipeline). → `runs/residual_s0/` (gitignore).
  - Đo tốc độ: `--mode residual --dr --steps 150000 --envs 6` → 2 467 bước/s; `--envs 12` → 2 571 bước/s (`runs/bench_fps_envs{6,12}/`, chỉ để đo tốc độ, không dùng làm kết quả).
  - [ước tính] 3 triệu bước ≈ 20 phút/seed; 3 seed chạy lần lượt ≈ 1 giờ.
- Chưa chạy: huấn luyện dài (chờ Thắng chốt `vx_range` và cho phép), video, đồ thị phần thưởng.

### 11/12/2026 17:05 — Sửa DR ma sát, chẩn đoán explained_variance, so sánh phần thưởng v1/v2 (Code, Ubuntu)
**Sửa lỗi DR ma sát (D-041)** [đo được]: MuJoCo lấy ma sát tiếp xúc = max(nền, chân); nền 1.0 → mọi mu < 1 bị bỏ qua (mu 0.2 vẫn ra 1.0 trong `data.contact`). Sửa: đặt cả nền + chân = mu. Mọi lần `--dr` trước 16:05 (kể cả pilot v2.1) thực chất chỉ ngẫu nhiên ma sát trong [1.0, 1.2]. Lượt dở chuyển vào `runs/_huy_loi_ma_sat/`.

**Cấu hình huấn luyện chung** (mọi lượt dưới đây): `python scripts/train.py --mode residual [--dr] [--reward-version 2] --steps 3000000 --envs 12 --seed <s> --name <tên>`; PPO SB3 2.9.2: n_steps 1024 × 12 env, batch 4096, 5 epoch, lr 3e-4, γ 0.99, λ 0.95, clip 0.2, ent 0, mạng π [128,128] / V [256,256], log_std_init −2.0; `vx_range` (0, 0.15) (D-040), lệnh đổi mỗi 5 s, episode 20 s. DR (`--dr`): khối lượng ×(0.85–1.15) mỗi khâu, ma sát 0.4–1.2, tải 0–0.8 kg lệch tâm, đẩy ngẫu nhiên ±15 N, nhiễu IMU 0.02, trễ 0–1 chu kỳ. Tốc độ thực tế ~1 400–1 700 bước/s → ~30–37 phút/lượt.

**Chẩn đoán explained_variance ≈ 0 (lượt v1 dr_s0)** [đo được, checkpoint 2.4M; script trong scratchpad, lệnh tái lập ghi ở nhật ký phiên]:
- EV ≈ 0 ngay từ đầu (TB 20 lần cập nhật cuối 0.028); critic xuất gần hằng số (sd 0.22) trong khi return (γ 0.99) sd ≈ 9 quanh 134.
- Không phải do DR hay đổi lệnh: tắt DR + lệnh cố định vẫn EV ≈ 0; hồi quy tuyến tính trên obs giải thích ≈ 0 % biến thiên return; corr(return, lệnh vx) = 0.00. Thêm cả vận tốc thân thật/độ cao vào hồi quy chỉ giải thích 4–9 %.
- Reward từng bước gần nhiễu trắng (tự tương quan 0.32 ở trễ 1, 0.05 ở trễ 5); biến thiên lớn nhất từ `r_vel` (sd 0.56) và `r_yaw` (sd 0.36).
- [nhận định ban đầu] nhân `r_vel` hẹp so với dao động vận tốc trong nhịp → thử reward v2. **Kết quả: v2 cũng EV ≈ 0 (0.002)** → giả thuyết này không giải thích được EV. [nhận định] Nhiều khả năng giá trị trạng thái thực sự gần như đồng đều (robot không ngã, mọi trạng thái "tốt như nhau"), nên phần biến thiên của return chủ yếu là nhiễu không dự đoán được từ quan sát; PPO vẫn học được nhờ advantage = return − hằng số (phương sai cao hơn). Đây là **hạn chế** cần nêu trong báo cáo; chưa kiểm critic bất đối xứng (thêm thông tin đặc quyền cho critic).

**So sánh phần thưởng v1 / v2** (D-042) — DR, seed 0, 3M bước; đánh giá môi trường danh nghĩa, 10 lượt (seed 0–9) mỗi mức, 10 s; lệnh `evaluate.py <run> --vx <v> --episodes 10`; tổng hợp `python scripts/compare_reward_versions.py --ckpt` → `results/reward_v1_v2/compare_summary.csv`, `ckpt_success.csv`, `compare_v1_v2.png` [đo được]:

| Bộ điều khiển | vx lệnh | thành công | ngã | v_fwd (m/s) | \|lệch ngang\| (m) | tau_sat % | tau_rms (N·m) |
|---|---|---|---|---|---|---|---|
| Dáng đi gốc | 0.05 | 10/10 | 0 | 0.050 | 0.024 | 17.9 | 0.522 |
| | 0.10 | 10/10 | 0 | 0.106 | 0.040 | 20.6 | 0.547 |
| | 0.15 | **6/10** | 0 | 0.157 | 0.214 | 33.1 | 0.592 |
| PPO+DR reward v1 | 0.05 | 10/10 | 0 | 0.044 | 0.007 | 3.5 | 0.532 |
| | 0.10 | 10/10 | 0 | 0.095 | 0.022 | 6.6 | 0.544 |
| | 0.15 | 10/10 | 0 | 0.151 | 0.094 | 12.7 | 0.543 |
| PPO+DR reward v2 | 0.05 | 10/10 | 0 | 0.051 | 0.012 | 13.8 | 0.525 |
| | 0.10 | 10/10 | 0 | 0.102 | 0.034 | 12.8 | 0.528 |
| | 0.15 | 10/10 | 0 | 0.160 | 0.084 | 18.0 | 0.543 |

Thành công = không ngã, |v_fwd − lệnh| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m sau 10 s (tiêu chí đặt trước khi xem kết quả RL). Theo checkpoint (0.15 m/s, 10 lượt): v1 4/8/2/9/10 ở 0.6/1.2/1.8/2.4/3.0M bước; v2 10/9/7/8/10 — cả hai dao động giữa các checkpoint (chỉ 1 seed, 10 lượt → sai số lớn).
- [nhận định] v1 và v2 ngang nhau về tiêu chí chính; v2 bám vận tốc sát hơn ở 0.05 m/s nhưng servo bão hoà nhiều hơn rõ rệt ở mọi mức → giữ v1 (theo quy tắc Thắng: gần bằng thì giữ v1). Thang reward v1/v2 khác nhau nên không so độ cao đường reward.
- [đo được] RL (v1) giảm % thời gian servo bão hoà ở 0.15 m/s từ 33.1 % (gốc) xuống 12.7 % và lệch ngang từ 0.214 xuống 0.094 m (1 seed; kết quả 3 seed ở mục sau).

### 11/12/2026 19:10 — Kết quả chính: 6 lượt huấn luyện + đánh giá đầy đủ (Code, Ubuntu) — **đủ số liệu viết báo cáo TTCS**
**Huấn luyện** (cấu hình chung ở mục 17:05; reward v1; lệnh `RV=1 bash scripts/run_all_training.sh`, log `runs/<tên>.log`, `runs/run_all.log`) [đo được]:

| Lượt | Thời gian | Reward TB 100 ep cuối | Episode ngã khi huấn luyện |
|---|---|---|---|
| `ttcs_residual_dr_s0` | 16:01–16:33 | 1 499 | 0/3000 |
| `ttcs_residual_dr_s1` | 17:24–17:44 | 1 471 | 0/3000 |
| `ttcs_residual_dr_s2` | 18:03–18:22 | 1 486 | 0/3000 |
| `ttcs_residual_nodr_s0` | 17:05–17:24 | 1 780 | 0/3000 |
| `ttcs_residual_nodr_s1` | 17:44–18:03 | 1 705 | 0/3000 |
| `ttcs_residual_nodr_s2` | 18:22–18:40 | 1 708 | 0/3000 |

Đồ thị: `results/eval_suite/reward_curve_3seed.png` (TB ± SD 3 seed). Reward nhóm DR tính trong môi trường ngẫu nhiên hoá → không so độ cao với nhóm không DR. explained_variance ≈ 0 ở mọi lượt (hạn chế, xem mục 17:05).

**Đánh giá** — `bash scripts/run_all_eval.sh` (= `evaluate.py --suite` → `plot_results.py --select` → trace + video) và `evaluate.py --stress`; 10 s/lượt; lượt k dùng seed k cho mọi bộ điều khiển (cùng pha ban đầu, cùng vị trí tải). Tiêu chí thành công (đặt trước): không ngã, |v_fwd − lệnh| ≤ 0.03 m/s, |lệch ngang| ≤ 0.25 m. Nhóm RL: TB 3 seed ± SD giữa seed. Đánh giá danh nghĩa không bật đẩy/nhiễu/trễ trừ mục (c).

(a) **Môi trường danh nghĩa**, 10 lượt × mỗi seed (`main_summary.csv`) [đo được]:

| Nhóm | vx | thành công % | ngã | v_fwd (m/s) | \|lệch ngang\| (m) | tau_sat % | tau_rms / gối (N·m) | roll / pitch RMS (°) |
|---|---|---|---|---|---|---|---|---|
| Gốc | 0.05 | 100 | 0/10 | 0.050 | 0.024 | 17.9 | 0.52 / 0.72 | 0.49 / 0.41 |
| Gốc | 0.10 | 100 | 0/10 | 0.106 | 0.040 | 20.6 | 0.55 / 0.76 | 0.53 / 0.52 |
| Gốc | 0.15 | **60** | 0/10 | 0.157 | 0.214 | 33.1 | 0.59 / 0.81 | 0.68 / 0.74 |
| PPO không DR | 0.05 | 100 ± 0 | 0/30 | 0.045 | 0.024 | 4.9 ± 1.7 | 0.51 / 0.67 | 0.61 / 0.72 |
| PPO không DR | 0.10 | 100 ± 0 | 0/30 | 0.096 | 0.026 | 4.9 ± 1.6 | 0.52 / 0.70 | 0.67 / 0.91 |
| PPO không DR | 0.15 | 100 ± 0 | 0/30 | 0.147 | 0.092 | 9.9 ± 3.4 | 0.55 / 0.72 | 0.81 / 1.15 |
| PPO có DR | 0.05 | 100 ± 0 | 0/30 | 0.046 | 0.046 | 2.6 ± 0.7 | 0.51 / 0.68 | 0.75 / 0.48 |
| PPO có DR | 0.10 | 100 ± 0 | 0/30 | 0.097 | 0.079 | 4.4 ± 1.6 | 0.52 / 0.69 | 0.80 / 0.54 |
| PPO có DR | 0.15 | 93 ± 9 | 0/30 | 0.152 | 0.095 | 8.2 ± 3.2 | 0.53 / 0.70 | 0.92 / 0.74 |

tau_max = 1.75–1.79 N·m ở mọi nhóm (chạm trần giới hạn mô phỏng 1.79 N·m) → không dùng để so sánh. RL ở 0.05/0.10 m/s đi chậm hơn lệnh ~8–10 % (0.045 so với 0.05), vẫn trong ngưỡng.

(b) **Lưới độ vững**, lệnh 0.15 m/s (`robust_1d.png`, `heatmap_fric_load.png`, `heatmap_mass_load.png`, `*_summary.csv`); 1D: 10 lượt/mức, 2D: 5 lượt/ô; "trong dải" = trong dải DR đã huấn luyện (khối lượng 0.85–1.15, ma sát 0.4–1.2, tải ≤ 0.8 kg) [đo được]:

| Phần | Gốc | PPO không DR | PPO có DR |
|---|---|---|---|
| Khối lượng ×0.7–1.3 | 61 % | 98 ± 3 % | 95 ± 7 % |
| Ma sát 0.2–1.5 | 78 % | 100 ± 1 % | 93 ± 8 % |
| Tải 0–1.2 kg | 46 % | 78 ± 3 % (trong dải 93, ngoài 42) | 61 ± 3 % (trong dải 70, ngoài 38) |
| Lưới ma sát × tải | 58 %, ngã 2/280 | 84 ± 2 % (94 / 75), ngã 0/840 | 70 ± 6 % (78 / 64), ngã 6/840 |
| Lưới khối lượng × tải | 49 %, ngã 0/245 | 75 ± 1 % (94 / 67), ngã 2/735 | 55 ± 11 % (69 / 48), ngã 5/735 |

Mọi lượt ngã đều **ngoài dải huấn luyện** (ma sát 1.5 + tải ≥ 1.0 kg; khối lượng ≥ 1.2 + tải 1.2 kg). Nhóm DR trượt tiêu chí chủ yếu do **lệch ngang tăng theo tải** (vận tốc vẫn bám ~0.15).

(c) **Có nhiễu như lúc huấn luyện DR** (đẩy ±15 N, nhiễu IMU 0.02, trễ 0–1 chu kỳ 20 ms), 20 lượt × mỗi seed (`evaluate.py --stress` → `stress_summary.csv`, `stress_sat.png`) [đo được]:

| Nhóm | vx 0.05: thành công / tau_sat | vx 0.10 | vx 0.15 |
|---|---|---|---|
| Gốc | 100 % / 18.8 % | 100 % / 21.5 % | 65 % / 34.3 % |
| PPO không DR | 100 % / **64.6 %** | 100 % / **65.9 %** | 93 % / **67.0 %** |
| PPO có DR | 100 % / 3.5 % | 100 % / 4.7 % | 92 % / 9.4 % |

Tách nguồn nhiễu (`nodr_s0` vs `dr_s1`, 0.15 m/s, 5 lượt; `stress_ablation_nodr_s0.txt`): tau_sat không nhiễu 7.8 / 6.0 %; chỉ nhiễu IMU 15.4 / 7.2 %; **chỉ trễ 0–1 chu kỳ 66.0 / 5.9 %**; chỉ đẩy 8.7 / 7.2 %. Không lượt nào ngã.

(d) **Hình, video, vết khớp** (lượt seed 0, 0.15 m/s): `results/gait_vx0.15.mp4`, `results/ttcs_residual_dr_s1_vx0.15.mp4`, `results/ttcs_residual_nodr_s0_vx0.15.mp4`; `results/eval_suite/joint_trace_vx0.15.png` (hip/knee/mô-men gối chân FL + giới hạn mô-men theo tốc độ, 4–6 s), dữ liệu `results/trace_*_vx0.15.npz`.

(e) **Chọn policy** (`controller_summary.csv`, `policies/README.md`, D-043): theo tiêu chí đặt trước → `nodr_s0` (điểm 1.856; xếp hạng nodr_s0 > nodr_s2 > nodr_s1 > dr_s1 > dr_s0 > dr_s2 > gốc 1.430). Khuyến nghị cho phần cứng/TTCS: `dr_s1` (tốt nhất nhóm DR, vững với trễ).

**Nhận định** (tách khỏi số đo):
1. [nhận định, mạnh] RL residual cải thiện rõ so với dáng đi gốc ở 0.15 m/s: thành công 60 % → 93–100 %, bão hoà servo 33 % → 8–10 %, lệch ngang 0.21 → 0.09 m; trên lưới độ vững 46–78 % → 55–100 %.
2. [nhận định, quan trọng cho đề tài 2] Với khối lượng/ma sát/tải, DR (3M bước, cùng ngân sách) **không** làm robot vững hơn bản không DR theo tiêu chí đã đặt — ngược giả thuyết ban đầu. Lợi ích của DR thể hiện ở **trễ lệnh**: bản không DR bão hoà servo 66 % khi có trễ 20 ms, bản DR chỉ ~6 %. Vì servo thật nhận lệnh qua PCA9685 có trễ, bản DR phù hợp phần cứng hơn. Khả năng giải thích [chưa kiểm]: DR gộp nhiều nhiễu (đẩy, nhiễu IMU, trễ) nên chính sách thận trọng hơn và hiệu chỉnh ngang kém chính xác; 3M bước có thể chưa đủ cho môi trường DR khó hơn; tải lệch tâm ngang ±3 cm gây xoay thân mà quan sát chỉ có IMU.
3. [hạn chế] 3 seed; 10/5 lượt mỗi ô → sai số ô heatmap lớn (±20 %); tiêu chí thành công do mình đặt; explained_variance ≈ 0; chỉ mô phỏng, servo là mô hình ước tính (D-035); chưa thử trên phần cứng.
4. [đề xuất thí nghiệm tiếp cho bài báo] tách DR theo thành phần (chỉ khối lượng/ma sát/tải vs chỉ trễ/nhiễu), huấn luyện dài hơn (10M) cho DR, thêm critic bất đối xứng; đánh giá trên lưới với trễ bật.

### 11/12/2026 22:10 — Hoàn thiện số liệu: KTC 95 %, hình tổng hợp, video ghép, ảnh render, kiểm tái lập (Code, Ubuntu)
Không huấn luyện hay đánh giá thêm lượt mới nào cho bảng chính — mọi số dưới đây tính lại từ `suite_episodes.csv` / `stress_episodes.csv` của mục 19:10 (lệnh `python scripts/plot_results.py`).

**1. Khoảng tin cậy 95 % (Wilson) cho tỉ lệ thành công** — cột mới trong `main_summary.csv`, `robust_1d_summary.csv`, `stress_summary.csv` (và 2 bảng heatmap): `succ_k` (số lượt thành công), `n_ep`, `success_pooled` = k/n, `success_ci_lo`, `success_ci_hi`. Cách tính: gộp mọi lượt của nhóm (RL: 3 seed × số lượt), KTC Wilson z = 1.96. Lưu ý [nhận định]: gộp lượt bỏ qua khác biệt giữa seed nên KTC hơi hẹp hơn thực khi các seed khác nhau — luôn báo kèm `success_sd` (SD giữa seed). [đo được]

| Nhóm, 0.15 m/s | Danh nghĩa: k/n (KTC 95 %) | Có nhiễu (đẩy + IMU + trễ): k/n (KTC 95 %) |
|---|---|---|
| Gốc | 6/10 = 60 % (31–83 %) | 13/20 = 65 % (43–82 %) |
| PPO không DR | 30/30 = 100 % (89–100 %) | 56/60 = 93 % (84–97 %) |
| PPO có DR | 28/30 = 93 % (79–98 %) | 55/60 = 92 % (82–96 %) |

Ở 0.05 và 0.10 m/s mọi nhóm 100 %: gốc 10/10 (72–100 %), RL 30/30 (89–100 %); có nhiễu 20/20 (84–100 %) và 60/60 (94–100 %).
- Đọc KTC [nhận định]: ở 0.15 m/s RL tốt hơn gốc có ý nghĩa (KTC không chồng nhau với nhóm không DR; với nhóm DR chồng nhẹ 79–83 %). Không DR và DR ở 0.15 m/s **không phân biệt được** (KTC chồng nhau) cả danh nghĩa lẫn có nhiễu.
- Lưới 1D (`robust_1d_summary.csv`, RL n = 30/mức, gốc n = 10): khác biệt rõ (KTC không chồng) giữa không DR và DR ở tải 0.4–0.8 kg (vd. 0.6 kg: 30/30 so với 15/30 = 33–67 %) và ma sát 1.5 (30/30 so với 17/30 = 39–73 %); ở tải 1.0 kg hai nhóm bằng nhau (13/30). `robust_1d.png` hàng 1 vẽ thêm dải KTC.
- Heatmap: ô của dáng đi gốc chỉ có **n = 5** → hình ghi "n=5" trong từng ô và tiêu đề cột ghi số lượt/ô (gốc 5, RL 15). Với n = 5, 5/5 vẫn chỉ cho KTC 57–100 %, 3/5 cho 23–88 % — không nên so từng ô của cột gốc.

**2. Hình tổng hợp cho báo cáo** — `results/eval_suite/summary_vx0.15.png`: 3 bộ điều khiển × (thành công %, % thời gian servo bão hoà, |lệch ngang| sau 10 s) ở 0.15 m/s, môi trường danh nghĩa. Thanh lỗi: thành công = KTC 95 % Wilson; bão hoà và lệch ngang = ± SD (PPO: giữa 3 seed; gốc: giữa 10 lượt); chấm trắng = từng seed / từng lượt. Số trên hình = các dòng vx 0.15 của `main_summary.csv` (60 / 100 / 93 %; 33.1 / 9.9 / 8.2 %; 0.21 / 0.09 / 0.09 m) [đo được].

**3. Video so sánh cho slide** — `results/media/compare_3ctrl_vx0.15.mp4` (1920×632, 25 fps, 10 s; ảnh tĩnh 5 s: `compare_3ctrl_vx0.15_frame.png`), lệnh `MUJOCO_GL=egl python scripts/make_media.py video`. 3 cửa sổ: dáng đi gốc / PPO không DR (`policies/ttcs_residual_nodr_s0`) / PPO có DR (`policies/ttcs_residual_dr_s1`), lệnh 0.15 m/s, danh nghĩa, lượt đánh giá seed 0; nhãn màu + đồng hồ t, x, lệch ngang y; vạch vàng = đường thẳng hướng lệnh, camera bám x nhưng giữ y = 0 nên thấy được dáng đi gốc trôi ngang. Kiểm: quãng đường/lệch ngang cuối trong video (gốc 1.5093 / −0.4220 m; không DR 1.4628 / +0.0622; DR 1.5488 / −0.0472) **trùng** dòng seed 0 trong `suite_episodes.csv` [đo được]. Lưu ý khi trình bày: đây là **một** lượt minh hoạ; ở lượt này gốc vẫn tính là "không đạt" vì |y| = 0.42 > 0.25 m.

**4. Ảnh render MuJoCo** (`results/media/`, lệnh `MUJOCO_GL=egl python scripts/make_media.py stills`, 1920×1080):
- `render_stand.png` — tư thế đứng (keyframe), góc 3/4 trước → trang bìa.
- `render_trot.png` — đang trot 0.15 m/s (policy DR s1, khung ở pha 0.25 = giữa pha nhấc chân), góc 3/4.
- `render_side.png` — cùng khung, nhìn nghiêng, thấy cặp chân chéo nhấc/chống.
- `render_stride_cycle.png` — 6 khung nhìn nghiêng trong một chu kỳ dáng đi (≈ 0.68 s; đồng hồ pha 1.5 Hz) → chương mô phỏng.

**5. Kiểm khả năng lặp lại** [đo được] — clone sạch từ commit `fc2f3f2` (`git clone`, không LFS), venv mới (Python 3.10.12) cài đúng bước 2 của `scripts/setup_ubuntu.sh` (`pip install torch --index-url …/whl/cpu` rồi `pip install -r requirements.txt`) → pip chọn torch 2.14.1+cpu, mujoco 3.17.0, gymnasium 1.4.0, SB3 2.9.2, numpy 2.2.6 (trùng venv làm việc). Rồi:
  - `gen_model` 2.719 kg / 1.79 N·m, `check_urdf` 11/11 PASS, `pytest` 5 passed;
  - `MUJOCO_GL=egl python scripts/evaluate.py --gait-only --vx 0.15 --episodes 10` và `evaluate.py policies/ttcs_residual_{dr_s1,nodr_s0} --vx 0.15 --episodes 10` (lệnh dạng như mục 17:05) → so với 30 dòng tương ứng của `suite_episodes.csv`: sai khác lớn nhất trên dist, lateral, v_fwd, tau_sat, tau_rms = **0** (trùng từng chữ số), cờ ngã trùng. Bằng chứng: `results/repro_2026-12-11/` (3 CSV + `compare.txt`). Đồng thời xác nhận policy trong `policies/` cho đúng số như bản trong `runs/`.
  - Giới hạn [nhận định]: cùng máy, cùng CPU, cùng phiên bản thư viện → chứng minh tái lập *trên cùng cấu hình*; máy/CPU/phiên bản khác có thể lệch số ở chữ số nhỏ (MuJoCo/torch không bảo đảm trùng bit giữa nền tảng). Vì `requirements.txt` chỉ ghi `>=`, đã thêm `requirements-lock-ubuntu.txt` (pip freeze của venv sạch; kiểm `pip install --dry-run` giải được) và mục "Tái lập kết quả" trong `README.md`. Không chạy lại huấn luyện (PPO trên CPU đa tiến trình không bảo đảm trùng bit giữa các lần chạy [chưa kiểm]).

### 11/12/2026 23:50 — Mã nguồn + dữ liệu lên GitHub private (Code, Ubuntu)
- Repo: **https://github.com/tongmanhthang/tnq12** (private), nhánh `main` và `ubuntu` (cùng commit lúc đẩy). Dùng được trong báo cáo ở mục "Mã nguồn và dữ liệu" (repo riêng tư — chỉ chủ repo và người được mời xem được).
- Trước khi đẩy [đo được]: quét toàn bộ 20 commit, không có token/khoá SSH/`.env`/mật khẩu; `.gitignore` loại `runs/`, `.venv/`, `.venv_windows/`, `_khoi_phuc_git/` (thêm chặn `.env`, `*.pem`, `id_rsa*`, `id_ed25519*`). Dung lượng: Git LFS 45 MiB (146 đối tượng CAD), Git thường 36 MiB.
- Sau khi đẩy [đo được]: clone lại vào thư mục tạm → `git lfs fsck` OK, 173/173 file LFS tải đủ (không còn con trỏ), `git lfs fetch --all` + `fsck` OK; cây làm việc trùng repo gốc (`diff -r`).
- Không có trên GitHub: `runs/` (log, checkpoint — sinh lại bằng `scripts/run_all_training.sh`), venv, file đề cương PDF (chưa được Git theo dõi).

### 12/12/2026 — Dọn repo cho giảng viên + chạy thử lệnh README trên clone sạch (Code, Ubuntu, nhánh `don_dep`)
- Không có số liệu mới cho bảng chính; không đổi file kết quả nào (chỉ chuyển 4 CSV cũ vào `results/_luu_tru/`, xem `results/_luu_tru/README.md`). Mục lục file → chương báo cáo: **`results/README.md`**.
- [đo được] Clone sạch từ GitHub + lấy nhánh `don_dep` + venv mới từ `requirements-lock-ubuntu.txt` (Python 3.10.12): `git lfs fsck` OK; `gen_model` 2.719 kg, `check_urdf` 11/11, `pytest` 5 passed; đánh giá 0.15 m/s × 10 lượt cho gốc / `policies/ttcs_residual_dr_s1` / `policies/ttcs_residual_nodr_s0` **trùng từng chữ số** với `results/eval_suite/suite_episodes.csv` (sai khác lớn nhất 0 trên dist, lateral, v_fwd, v_mean, tau_sat, tau_rms; fell khớp); `train.py --smoke` chạy hết (30 s); lệnh huấn luyện đầy đủ chạy ổn 2 phút (~2 000 bước/s khi máy đang bận) rồi dừng có chủ đích; `plot_results.py`, `make_media.py all` chạy được. `view.py` (2 lệnh) chạy 15 s trên màn hình không lỗi.
- [đo được] `verify_kinematics.py` ghi lại `results/kinematics/`, sai số chỉ khác ở chữ số 1e-13 mm. Video/ảnh render sinh lại khác từng byte (mã hoá video) — bản nộp là bản trong Git.
- Sửa nhỏ: `plot_results.py` bỏ qua hình phần thưởng khi không có `runs/` (trước đó trên clone mới sẽ ghi đè bằng hình trống).

### 12/12/2026 chiều — Repo nộp `TNQ-12-quadruped`: dựng và kiểm chứng bản xuất (Ubuntu)
- Không có số liệu mới. Tài liệu quá trình: `docs/qua_trinh/01…10`; README bản nộp: `README_nop.md`; dựng bằng `bash noi_bo/xuat_repo_nop.sh` (git-filter-repo 2.47.0) → `~/tnq12_xuat/TNQ-12-quadruped.git`.
- [đo được] Trên bản xuất: `git log --all` có 0 dòng chứa tên công cụ; `git grep` mọi revision với mẫu tên công cụ và tên file điều phối: 0 dòng; không còn file điều phối nội bộ trong commit nào; `git lfs fsck` OK (56 file LFS ở `main`). Clone sạch + venv mới từ `requirements-lock-ubuntu.txt`: `gen_model` 2.719 kg, `check_urdf` 11/11, `pytest` 5 passed; đánh giá 0.15 m/s × 10 lượt cho gốc / `dr_s1` / `nodr_s0` trùng `suite_episodes.csv` (sai khác lớn nhất 0 trên dist, lateral, v_fwd, v_mean, tau_sat, tau_rms; cờ ngã trùng).
- 5 tag mốc: `moc-01-nghien-cuu-cad-v2.1` (1c6bfb6), `moc-02-cad-v2.2` (9387a3c), `moc-03-urdf-mjcf` (908f2b1), `moc-04-huan-luyen` (fc2f3f2), `moc-05-danh-gia` (43eeb3d) — mã trong ngoặc là commit gốc ở `tnq12`.
- 14:30 [đo được]: repo private **https://github.com/tongmanhthang/TNQ-12-quadruped** — `main` (b6b939a), `luu_tru_ban_cu`, 5 tag, LFS 146 đối tượng (48 MB). Bản nộp không có mục công cụ hỗ trợ (Thắng chốt). Clone lại từ GitHub: `git lfs fsck` OK; hai lệnh grep của Thắng ra 0 / 0 dòng; cây file trùng bản xuất; `gen_model` 2.719 kg, `check_urdf` 11/11, `pytest` 5 passed. Đánh giá 0.15 m/s × 10 lượt (gốc / dr_s1 / nodr_s0) trên clone của bản xuất cuối: sai khác 0 so với `suite_episodes.csv`.


---

## v2.3 (CAD 16/12/2026) — kết quả mô phỏng + huấn luyện (Code, Ubuntu, 16–17/12/2026)

> **Không trộn với số v2.2 ở các mục trên.** Mã hình/bảng H-xx/B-xx theo `docs/qua_trinh/v2_3/00_danh_muc_hinh_bang.md`; chi tiết lệnh/nhận định trong file bước `docs/qua_trinh/v2_3/10…14_*.md`. Mọi số là **mô phỏng** (MuJoCo 3.17, servo ước tính D-035). Mô hình huấn luyện/đánh giá: **gối vòng kín** `models/scene_linkage.xml` (D-060) — video v2.3 có tay quay + thanh đẩy chuyển động (D-051 chỉ còn đúng cho bản tương đương `scene.xml`). Bàn chân va chạm = đế lăn R25 (D-059). Khối lượng 2.861 kg.

**Cấu hình:** PPO residual, reward v1, 3M bước × 12 env; đi tiến vx 0…0.15 (D-040); đa hướng `--omni` vx ±0.15, vy ±0.05, wz ±0.5 (D-056); có/không DR × seed 0,1,2 → 12 run `runs/ttcs_{residual,omni}_{dr,nodr}_s{0,1,2}_v23` (đã gitignore). Lệnh: `bash scripts/run_v23_pipeline.sh`.

| Mã | Nội dung | Kết quả chính [đo được] | File bước |
|---|---|---|---|
| B-21 | Chuỗi kiểm sau D-059/D-060 | `check_urdf` 11/11, pytest 5, va chạm/gối/tư thế/hướng trùng byte; điểm chạm bàn chân lệch 0.0004 mm | 11 |
| B-22 | Gối vòng kín vs tương đương | ΔRMS mô-men gối tiến 0.15 −7.5 % → huấn luyện bằng vòng kín; lực thanh đẩy ≤ 103 N | 11 |
| B-23 | mechanics_check, trot 0.15 | bão hoà v2.2 36.5 % · v2.3 vòng kín 32.6 % · tương đương 72.0 % | 12 |
| B-24 | Dáng đi gốc 10 hướng | 0 ngã mọi hướng; vòng kín ≈ v2.2 | 12 |
| B-25, H-22, H-27 | 12 lượt huấn luyện + video | 12/12 xong, 22–31 phút/lượt; video 10 s: 0 ngã, tiến 0.149–0.156 m/s | 13 |
| B-26, H-23 | Bộ chính vx 0.05/0.10/0.15 | 0.15 m/s: gốc 5/10 (KTC 24–76 %), tiến không DR 30/30 (89–100 %), tiến DR 23/30 (59–88 %), đa hướng không DR 30/30, đa hướng DR 26/30 (70–95 %); bão hoà gốc 31.8 % → RL 7.6–13.1 %; 0 ngã | 14 |
| B-27, H-24, H-25 | Độ vững khối lượng/ma sát/tải | TB thành công: không DR 0.95 (đa hướng 0.82) > DR 0.65 (0.67) > gốc 0.44; tải ≥ 0.8 kg là điểm yếu | 14 |
| B-28, H-26 | Đẩy + nhiễu IMU + trễ | bão hoà: không DR 62–74 %, DR 5–18 %, gốc 18–32 %; 0 ngã | 14 |
| B-29 | 10 hướng × 13 bộ điều khiển | 1 300 lượt, 0 ngã; đa hướng: sai vận tốc ≤ 0.027 m/s, bão hoà ≤ 22 % | 14 |
| B-30 | Chọn policy (D-062) | tiêu chí: `ttcs_residual_nodr_s2_v23`, `ttcs_omni_nodr_s0_v23`; **phần cứng: `ttcs_omni_dr_s0_v23`** (và `ttcs_residual_dr_s0_v23`) | 14 |

**Nhận định [suy luận]:** kết luận 11/12 lặp lại trên v2.3 — không DR vững hơn trên lưới khối lượng/ma sát/tải, DR vững hơn hẳn với trễ lệnh (quan trọng cho servo thật qua PCA9685). Đi đa hướng (D-056) chạy được với 12 servo, không cần thêm khớp. Hạn chế: tải ≥ 0.8 kg, đi ngang thân xoay 17–33°/10 s, explained_variance ≈ 0 ở 5/6 lượt đi tiến (đa hướng 0.27–0.51), servo chưa đo thật.

**File:** `results/v2_3/eval_suite/` (đi tiến + 10 hướng), `results/v2_3/eval_suite_omni/` (bộ đánh giá đi tiến cho policy đa hướng), `results/v2_3/video/`, `results/v2_3/{linkage_compare,dirs_gait,kiem_D059,hinh}/`, `results/mechanics/mechanics_v2_3*.{csv,json}`, `policies/*_v23/`.

## v2.3opt — LỆNH CHUẨN TTCS (Code, Ubuntu, 17/12/2026 17:38–21:00)
Khớp 3 ý đề cương mục 7.3: (1) chạy ví dụ PPO có sẵn, (2) thay robot + chỉnh hàm thưởng, (3) đánh giá đi thẳng nền phẳng. Không đổi mô hình (gối vòng kín D-060, bàn chân R25 D-059), giới hạn khớp, dải vận tốc, hàm thưởng v1, tiêu chí đạt chuẩn. Quyết định tự chọn: **D-063**. File bước: `docs/qua_trinh/v2_3/15…19_*.md`. Lệnh chạy lại toàn bộ: `HARD_STOP="2026-12-17 20:40" bash scripts/run_v23opt.sh` (B1 cần `~/leika_baseline/`, xem file 15).

**B1 — Ví dụ gốc Leika (robot Leika, `train_mj.py` nguyên bản, 0.96M bước, 22 phút)** [đo được, B-32, `results/v2_3opt/leika_baseline/`]
- Chạy được sau 1 sửa môi trường (sinh lớp protobuf). Nền phẳng, 10 lượt × 3 vận tốc (0.03/0.05/0.07 m/s): dáng đi firmware 30/30 đạt, PPO 30/30 đạt (định nghĩa thành công của Leika), **0 ngã**; bám vận tốc PPO 0.64–0.67 < firmware 0.80–0.88. Video H-34.
- [nhận định] Phương pháp chạy được trên robot gốc; với 19 % số bước ví dụ đề nghị, PPO chưa hơn dáng đi firmware trên nền phẳng. Không so số với TNQ-12 (robot, dải lệnh, tiêu chí khác).

**B2 — TNQ-12 + hàm thưởng gốc Leika vs v1 (3 seed × 3M bước, DR)** [đo được, B-31, B-34, H-30, file bước 16]

| | v1 (TNQ-12) | Hàm Leika |
|---|---|---|
| Đạt chuẩn 0.05 / 0.10 / 0.15 m/s | 30/30 / 30/30 / **24/30** (63–90 %) | 30/30 / 30/30 / **30/30** (89–100 %) |
| Bão hoà servo 0.05 / 0.10 / 0.15 | **4.4 / 4.7 / 10.8 %** | 14.1 / 17.4 / 32.4 % |
| Bão hoà khi khối lượng ×1.2 / tải 0.5 kg | 21.6 / 19.6 % | 46.1 / 46.0 % |
| Điểm D-043 TB 3 seed | 1.695 | 1.848 |

- [nhận định] Hàm Leika đạt chuẩn ngang hoặc hơn v1 nhưng bắt servo chạm giới hạn ~3 lần (ngang dáng đi gốc 31.6 %). Việc chỉnh hàm thưởng (thêm phạt bão hoà, phạt mô-men ×4) đổi một phần độ chính xác ở 0.15 m/s lấy servo ít quá tải → giữ v1 cho phần cứng. **Không viết** "chỉnh hàm thưởng làm đạt chuẩn tốt hơn".

**B3 — Huấn luyện tiếp 3M → 6M (đi thẳng DR, 3 seed, ~20 phút/seed)** [đo được, B-33, H-28, file bước 17]
- ep_rew_mean 1 530–1 590 → 2 030–2 090; explained_variance 0.005–0.49 → 0.42–0.62; 0 lượt ngã khi huấn luyện.

**B4 — Đánh giá 3M vs 6M (seed đánh giá 5000–5009, 1 000 lượt, 0 ngã)** [đo được, B-34, B-35, H-29, H-31, file bước 18]

| | Gốc | PPO 3M (3 seed) | PPO 6M (3 seed) |
|---|---|---|---|
| Đạt chuẩn 0.15 m/s | 3/10 (11–60 %) | 24/30 (63–90 %) | 27/30 (74–97 %) |
| Bão hoà 0.15 m/s | 31.6 % | 10.8 % | **5.4 %** |
| Độ vững (7 ô: khối lượng ±20 %, ma sát 0.5/1.2, tải 0.3/0.5 kg, đẩy) | 35/70 | 160/210 | 179/210 |
| Điểm D-043 (theo seed) | 1.267 | 1.929 / 1.424 / 1.733 | 1.833 / 1.767 / 1.857 |

- **Policy chọn: `policies/ttcs_fwd_dr_v23opt/` = bản 3M seed 0** (điểm cao nhất 1.929; bản 6M tốt nhất 1.857 không vượt ngưỡng +0.05 đặt trước) — cũng là bản khuyến nghị phần cứng của D-062.
- [nhận định] Huấn luyện thêm có ích **trung bình** (điểm 1.695 → 1.819, bão hoà giảm ~½) nhưng không vượt bản 3M tốt nhất. Tải 0.5 kg vẫn chỉ 15–20/30.
- Bộ giữ hướng P (ngoài policy, đa hướng, B-36): xoay thân sau 10 s đi ngang/chéo 16–32° → **1.7–3.3°**, vận tốc ngang giữ nguyên, 0 ngã, bão hoà không tăng.

**B5 — Sản phẩm** (file bước 19): hình H-28…H-32 `results/v2_3opt/fig/` (300 dpi); video demo **69 s** `results/v2_3/video/demo_ttcs_v23.mp4` (H-33); video 10 s policy chọn `results/v2_3/video/ttcs_residual_dr_s0_v23_vx0.15.mp4`, bản 6M và hàm Leika trong `results/v2_3opt/video/`.

**Hạn chế (ghi vào báo cáo):** mọi số là mô phỏng; servo mô hình theo thông số ước tính (D-035); 3 seed mỗi cấu hình, 10 lượt/ô; chưa tách tác dụng từng hệ số thưởng; B1 chỉ 0.96M bước.

**Bổ sung 17/12 23:00 — [ĐÃ SỬA 23:15, xem đoạn dưới] policy cho robot thật (D-064, Thắng chọn):** `policies/ttcs_fwd_dr_v23opt_hw/` = bản **6M seed 0** (bão hoà 0.15 m/s 4.1 % so với 8.1 % của 3M seed 0; giới hạn mô-men servo thật chưa đo). Trong báo cáo: bản **tốt nhất theo D-043** vẫn là 3M seed 0 (`policies/ttcs_fwd_dr_v23opt/`, điểm 1.929); bản cho phần cứng là 6M seed 0 (điểm 1.833). Ghi rõ đánh đổi [đo được]: riêng seed 0, bản 6M đạt chuẩn 0.15 m/s 8/10 so với 10/10; trung bình 3 seed thì 6M hơn (27/30 so với 24/30). Video 10 s: `results/v2_3opt/video/ttcs_residual_dr_s0_v23opt_vx0.15.mp4`.

**Sửa 17/12 23:15 — [ĐÃ SỬA LẦN CUỐI 23:25, xem đoạn dưới] policy cho robot thật chọn theo từng seed (D-064 sửa).** Bản 23:00 so nhầm số trung bình 3 seed với một seed cụ thể. Luật mới: đạt 10/10 ở cả 3 vận tốc, 0 ngã, bão hoà (TB 3 vận tốc) thấp nhất.

| Ứng viên | Đạt 0.05 / 0.10 / 0.15 | Ngã | Bão hoà % 0.05 / 0.10 / 0.15 (TB) | \|Lệch ngang\| m 0.05 / 0.10 / 0.15 | Điểm D-043 |
|---|---|---|---|---|---|
| 3M seed 0 | 10/10 · 10/10 · 10/10 | 0 | 2.8 / 4.3 / 8.1 (5.06) | 0.043 / 0.057 / 0.083 | **1.929** |
| 3M seed 1 | 10/10 · 10/10 · 6/10 | 0 | 2.5 / 2.1 / 7.0 (3.88) | 0.010 / 0.098 / 0.209 | 1.424 |
| 3M seed 2 | 10/10 · 10/10 · 8/10 | 0 | 7.9 / 7.8 / 17.4 (11.03) | 0.060 / 0.071 / 0.193 | 1.733 |
| 6M seed 0 | 10/10 · 10/10 · 8/10 | 0 | 1.9 / 2.7 / 4.1 (2.87) | 0.014 / 0.052 / 0.165 | 1.833 |
| 6M seed 1 | 10/10 · 10/10 · 9/10 | 0 | 1.6 / 1.9 / 4.1 (2.54) | 0.020 / 0.092 / 0.136 | 1.767 |
| **6M seed 2** | 10/10 · 10/10 · 10/10 | 0 | 2.6 / 2.5 / 8.1 (**4.41**) | 0.013 / 0.021 / 0.053 | 1.857 |

Nguồn: `results/v2_3opt/eval/summary.csv` (seed đánh giá 5000–5009, 10 lượt/ô). Đạt điều kiện: 3M seed 0 và 6M seed 2 → **policy cho phần cứng = 6M seed 2** (`policies/ttcs_fwd_dr_v23opt_hw/`); bản 6M seed 0 cũ giữ ở `policies/ttcs_fwd_dr_v23opt_hw_6Ms0_cu/`. [đo được] Ở riêng 0.15 m/s bão hoà hai bản bằng nhau (8.11 vs 8.13 %); độ vững 7 ô 6M seed 2 là 60/70 (tải 0.3/0.5 kg 6/10) so với 65/70 của 3M seed 0. Báo cáo: "tốt nhất theo D-043" vẫn là 3M seed 0.

**Chốt 17/12 23:25 — policy cho robot thật = 3M seed 0 (D-064 lần 3, cuối).** Thêm tiêu chí độ vững 7 ô (đề tài chính: đi vững khi khối lượng/ma sát/tải thay đổi). Giữa 2 ứng viên đạt 10/10 ở cả 3 vận tốc và 0 ngã (bảng trên): bão hoà ở 0.15 m/s bằng nhau (3M seed 0 8.11 %, 6M seed 2 8.13 %); độ vững 7 ô 65/70 so với 60/70; điểm D-043 1.929 so với 1.857 → **3M seed 0** (`policies/ttcs_fwd_dr_v23opt_hw/`, trùng byte `policies/ttcs_fwd_dr_v23opt/`). Báo cáo: **bản tốt nhất theo D-043 và bản cho phần cứng là một** — 3M seed 0. Hai bản chọn trước giữ ở `policies/ttcs_fwd_dr_v23opt_hw_6Ms0_cu/` (lần 1, so nhầm trung bình) và `policies/ttcs_fwd_dr_v23opt_hw_6Ms2_cu/` (lần 2, chưa xét độ vững).
