# policies/ — chính sách PPO đã chọn (11/12/2026, reward v1, vx_range 0–0.15 m/s)

| Thư mục | Vì sao chọn | Dùng cho |
|---|---|---|
| `ttcs_residual_nodr_s0/` | **Theo tiêu chí đặt trước** (`selection.json`): điểm = TB thành công ở 3 vận tốc danh nghĩa + TB thành công trên lưới khối lượng/ma sát/tải → hạng 1/7 (1.856) | so sánh trong mô phỏng danh nghĩa |
| `ttcs_residual_dr_s1/` | Tốt nhất nhóm có DR theo cùng tiêu chí (1.772), **và** vững với trễ lệnh/nhiễu IMU: bão hoà servo 5.9 % khi trễ 1 chu kỳ so với 66 % của `nodr_s0` (`results/eval_suite/stress_ablation_nodr_s0.txt`) | **khuyến nghị cho phần cứng và cho video/báo cáo TTCS** (servo thật qua PCA9685 có trễ) |

Mỗi thư mục: `final_model.zip` (SB3 PPO, `PPO.load(..., device="cpu")`), `env_config.json` (cấu hình môi trường khi huấn luyện).
Xem: `python scripts/view.py --policy policies/ttcs_residual_dr_s1/final_model.zip --vx 0.15`.
Chi tiết số liệu: `docs/07_ket_qua_cho_bao_cao.md`, mục 11/12 19:10. Quyết định: DECISION_LOG D-043.

## v2.3 (17/12/2026, mô hình gối vòng kín `models/scene_linkage.xml`, D-060; quyết định D-062)

| Thư mục | Vì sao chọn | Dùng cho |
|---|---|---|
| `ttcs_residual_nodr_s2_v23/` | Đi tiến, theo tiêu chí D-043 (`selection.json`, điểm 1.929, hạng 1/7) | so sánh mô phỏng danh nghĩa |
| `ttcs_residual_dr_s0_v23/` | Đi tiến, DR điểm cao nhất (1.693); bão hoà 7.2 % khi đẩy+nhiễu+trễ (không DR 57–68 %) | phần cứng nếu chỉ cần đi tiến |
| `ttcs_omni_nodr_s0_v23/` | Đa hướng (vx ±0.15, vy ±0.05, wz ±0.5), theo tiêu chí D-043 (`selection.json`, 1.733) | so sánh mô phỏng danh nghĩa |
| `ttcs_omni_dr_s0_v23/` | Đa hướng, DR điểm cao nhất (1.655); 11.5 % khi trễ (không DR 70–73 %) | **khuyến nghị cho phần cứng v2.3** |

Xem (cần biến `TNQ_SCENE` để dùng mô hình vòng kín): `TNQ_SCENE=scene_linkage.xml python scripts/view.py --policy policies/ttcs_omni_dr_s0_v23/final_model.zip --vx 0.10 --vy 0.05`.
Số liệu: `docs/qua_trinh/v2_3/14_danh_gia_chon_policy.md`, `docs/07_ket_qua_cho_bao_cao.md` mục v2.3.

## v2.3opt (17/12/2026, LỆNH CHUẨN TTCS, D-063)
- `ttcs_fwd_dr_v23opt/` — policy đi thẳng có DR chọn theo D-043 trên bộ đánh giá B4 (3M vs 6M, seed đánh giá 5000–5009): **giữ bản 3M seed 0** (= `ttcs_residual_dr_s0_v23/`). Bản 6M (`runs/ttcs_residual_dr_s*_v23opt/`) tốt hơn khi tính trung bình 3 seed và bão hoà servo thấp hơn ~½, nhưng bản tốt nhất không vượt ngưỡng 0.05 điểm đặt trước. Xem `docs/qua_trinh/v2_3/18_danh_gia_3M_6M_chon_policy.md`.
- `ttcs_fwd_dr_v23opt_hw/` — **policy cho robot thật (D-064, Thắng chọn 17/12 23:00)**: bản 6M seed 0 (`runs/ttcs_residual_dr_s0_v23opt/`), bão hoà servo thấp hơn ~½ so với bản 3M; đổi lại đạt chuẩn 0.15 m/s 8/10 so với 10/10 (seed 0). Bản tốt nhất theo D-043 vẫn là `ttcs_fwd_dr_v23opt/`.
- **Sửa 17/12 23:15 (D-064 sửa):** `ttcs_fwd_dr_v23opt_hw/` nay là **6M seed 2** (`runs/ttcs_residual_dr_s2_v23opt/`), chọn theo từng seed: 10/10 ở cả 0.05/0.10/0.15 m/s, 0 ngã, bão hoà TB 3 vận tốc thấp nhất (4.41 % so với 5.06 % của 3M seed 0). Bản 6M seed 0 chọn lúc 23:00 đổi tên thành `ttcs_fwd_dr_v23opt_hw_6Ms0_cu/` (giữ, không dùng).
- **Chốt 17/12 23:25 (D-064 lần 3):** `ttcs_fwd_dr_v23opt_hw/` = **3M seed 0** (trùng byte `ttcs_fwd_dr_v23opt/`), chọn thêm theo độ vững 7 ô (65/70 vs 60/70 của 6M seed 2; bão hoà 0.15 m/s bằng nhau). Bản 6M seed 2 (lần 2) đổi tên `ttcs_fwd_dr_v23opt_hw_6Ms2_cu/`; bản 6M seed 0 (lần 1) ở `ttcs_fwd_dr_v23opt_hw_6Ms0_cu/` — giữ, không dùng.
