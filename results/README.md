# results/ — mục lục kết quả (cập nhật 12/12/2026)

Mọi số liệu ở đây sinh bằng script trong `scripts/` và tái lập được (xem "Tái lập" trong `README.md` gốc). Giải thích, lệnh đã chạy, cấu hình và nhận xét tách [đo được] / [nhận định]: **`docs/07_ket_qua_cho_bao_cao.md`** (mục ghi trong cột cuối). Toàn bộ là **mô phỏng MuJoCo**; servo là mô hình ước tính (D-035), chưa đo servo thật.

Cột "Chương" là gợi ý xếp vào báo cáo TTCS: **C2** thiết kế cơ khí · **C3** mô hình mô phỏng, động học, dáng đi gốc · **C4** huấn luyện RL · **C5** kết quả và đánh giá · **Slide**.

## Dùng cho báo cáo

| File | Nội dung | Chương | Nguồn / mục docs/07 |
|---|---|---|---|
| `eval_suite/summary_vx0.15.png` | **Hình chính**: gốc / PPO không DR / PPO có DR × (thành công, % bão hoà servo, lệch ngang) ở 0.15 m/s, có thanh lỗi | C5, Slide | `plot_results.py`; mục 22:10 |
| `eval_suite/main_summary.csv` | bảng chính 3 bộ điều khiển × vx 0.05/0.10/0.15, có KTC 95 % Wilson (`succ_k`, `success_ci_lo/hi`) | C5 | mục 19:10 (a), 22:10 |
| `eval_suite/robust_1d.png`, `robust_1d_summary.csv` | độ vững khi đổi riêng khối lượng / ma sát / tải | C5 | mục 19:10 (b) |
| `eval_suite/heatmap_fric_load.png`, `heatmap_mass_load.png` (+ `_summary.csv`) | lưới 2 yếu tố; ô gốc chỉ n = 5 (ghi trên hình) | C5 | mục 19:10 (b) |
| `eval_suite/stress_sat.png`, `stress_summary.csv`, `stress_ablation_nodr_s0.txt` | có đẩy + nhiễu IMU + trễ; tách nguồn nhiễu (trễ làm bản không DR bão hoà 66 %) | C5 | mục 19:10 (c) |
| `eval_suite/reward_curve_3seed.png` | đường cong phần thưởng huấn luyện, TB ± SD 3 seed | C4 | mục 19:10 |
| `eval_suite/joint_trace_vx0.15.png` (+ `../trace_*_vx0.15.npz`) | góc khớp + mô-men gối chân trước trái, so với giới hạn servo | C5 | mục 19:10 (d) |
| `eval_suite/controller_summary.csv` | điểm từng policy, cơ sở chọn policy (D-043) | C4 | mục 19:10 (e) |
| `eval_suite/suite_episodes.csv`, `stress_episodes.csv` | dữ liệu thô từng lượt (5 425 + 420 lượt) | phụ lục | — |
| `eval_suite/single_{gait,nodr_s0,dr_s1}_vx0.15.csv` | số của đúng lượt quay video (seed 0) | phụ lục | — |
| `reward_v1_v2/compare_v1_v2.png`, `compare_summary.csv`, `ckpt_success.csv` (+ `eval_*.csv`) | so sánh hàm thưởng v1/v2 → giữ v1 (D-042) | C4 | mục 17:05 |
| `media/compare_3ctrl_vx0.15.mp4` (+ `_frame.png`) | video 3 cửa sổ cạnh nhau, có nhãn — **một lượt minh hoạ** | Slide | mục 22:10 |
| `media/render_stand.png`, `render_trot.png`, `render_side.png`, `render_stride_cycle.png` | ảnh render MuJoCo 1920×1080 (ảnh mô phỏng, không phải ảnh robot thật) | bìa, C3, Slide | mục 22:10 |
| `gait_vx0.15.mp4`, `ttcs_residual_nodr_s0_vx0.15.mp4`, `ttcs_residual_dr_s1_vx0.15.mp4` | video riêng từng bộ điều khiển, 10 s | Slide | mục 19:10 (d) |
| `eval_gait_v2_2.csv` (+ `.README.txt`) | dáng đi gốc trên v2.2 ở 0.10 / 0.15 / 0.20 m/s (0.20 không đạt) | C3 | mục 15:20 |
| `ubuntu_2026-12-11/*.csv` | quét dáng đi gốc 0–0.30 m/s trên Ubuntu (trùng số Windows) | C3 | mục 15:20 |
| `kinematics/` | kiểm FK/IK: vòng FK↔IK, so với 24 tư thế đo trong Fusion (≤ 0.19 mm), vùng làm việc | C2/C3 | `scripts/verify_kinematics.py`; `02_DESIGN/KINEMATICS.md` |
| `mechanics/` | tải servo, độ bền chi tiết, độ nhạy (trục servo gối 🔴, D-038) | C2 | `scripts/mechanics_check.py`, `structure_check.py`; `02_DESIGN/CAD_AUDIT_v2_2.md` |
| `collision_v2_2.csv` | kiểm va chạm (giới hạn khớp D-036) | C2 | `scripts/check_collisions.py` |
| `repro_2026-12-11/` | bằng chứng tái lập trên venv sạch (30 lượt trùng từng chữ số) | phụ lục | mục 22:10 |

## Không dùng
`_luu_tru/` — kết quả của bản cũ hoặc file thô trùng lặp (lý do từng file trong `_luu_tru/README.md`). Kết quả pilot trên CAD v2.1 nằm ở nhánh Git `luu_tru_ban_cu` (`ban_cu/results/`).
