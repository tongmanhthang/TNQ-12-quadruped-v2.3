# ttcs_fwd_dr_v23opt — policy đi thẳng có DR (LỆNH CHUẨN TTCS, 17/12/2026, D-063)

- Nguồn: `runs/ttcs_residual_dr_s0_v23/final_model.zip` (3M bước, hàm thưởng v1, có DR, seed 0, mô hình gối vòng kín `models/scene_linkage.xml`). **Trùng từng byte** với `policies/ttcs_residual_dr_s0_v23/final_model.zip` (khuyến nghị phần cứng của D-062).
- Chọn theo D-043 trên bộ đánh giá B4 (`scripts/eval_v23opt.py`, seed đánh giá 5000–5009): điểm 1.929 — cao nhất trong 6 ứng viên (3 seed × 3M/6M). Bản 6M tốt nhất (`dr_s2_6M`, 1.857) không cao hơn ≥ 0.05 nên không thay. Chi tiết: `selection.json`, file bước `docs/qua_trinh/v2_3/18_danh_gia_3M_6M_chon_policy.md`.
- Chạy thử: `TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py policies/ttcs_fwd_dr_v23opt --vx 0.15 --episodes 10`
