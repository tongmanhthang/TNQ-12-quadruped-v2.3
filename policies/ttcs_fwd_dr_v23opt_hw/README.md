# ttcs_fwd_dr_v23opt_hw — policy đi thẳng có DR dùng cho robot thật (D-064 lần 3, cuối — 17/12/2026 23:25)

- Nguồn: `runs/ttcs_residual_dr_s0_v23/final_model.zip` — **3M seed 0** (hàm thưởng v1, có DR, gối vòng kín `models/scene_linkage.xml`). Trùng từng byte với `policies/ttcs_fwd_dr_v23opt/` (bản tốt nhất theo D-043) và `policies/ttcs_residual_dr_s0_v23/` (D-062).
- Luật chọn (Thắng): đạt 10/10 ở cả 0.05/0.10/0.15 m/s, 0 ngã; giữa các ứng viên đạt điều kiện xét bão hoà và **độ vững 7 ô** (đề tài chính: đi vững khi khối lượng/ma sát/tải thay đổi). Hai ứng viên đạt: 3M seed 0 và 6M seed 2 — bão hoà 0.15 m/s bằng nhau (8.11 / 8.13 %), độ vững **65/70** vs 60/70, điểm D-043 **1.929** vs 1.857 → chọn 3M seed 0.
- Lịch sử: 23:00 chọn 6M seed 0 (so nhầm trung bình 3 seed) → `ttcs_fwd_dr_v23opt_hw_6Ms0_cu/`; 23:15 chọn 6M seed 2 (từng seed, chưa xét độ vững) → `ttcs_fwd_dr_v23opt_hw_6Ms2_cu/`; 23:25 chọn 3M seed 0. Bảng 6 ứng viên: `selection.json`, D-064.
- Video 10 s: `results/v2_3/video/ttcs_residual_dr_s0_v23_vx0.15.mp4`.
- Chạy thử: `TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py policies/ttcs_fwd_dr_v23opt_hw --vx 0.15 --episodes 10`
