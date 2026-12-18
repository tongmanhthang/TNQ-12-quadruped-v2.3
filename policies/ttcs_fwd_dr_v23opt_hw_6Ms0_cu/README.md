# ttcs_fwd_dr_v23opt_hw_6Ms0_cu — BẢN CŨ (6M seed 0), đã thay bằng D-064 bản sửa 17/12 23:15; giữ lại, không dùng cho phần cứng

- Nguồn: `runs/ttcs_residual_dr_s0_v23opt/final_model.zip` — huấn luyện tiếp `ttcs_residual_dr_s0_v23` từ 3M lên 6M bước (hàm thưởng v1, có DR, seed 0, gối vòng kín `models/scene_linkage.xml`).
- Lý do (D-064): servo chạm giới hạn mô-men ít hơn khoảng ½ (0.15 m/s: 4.1 % so với 8.1 % của bản 3M seed 0); giới hạn mô-men servo thật chưa đo (D-035 là ước tính) nên ưu tiên biên an toàn cho servo.
- Đánh đổi [đo được, `results/v2_3opt/eval/summary.csv`]: riêng seed 0, bản 6M đạt chuẩn 0.15 m/s 8/10 so với 10/10 của bản 3M; điểm D-043 1.833 so với 1.929. Bản tốt nhất theo D-043 vẫn là `policies/ttcs_fwd_dr_v23opt/` (3M seed 0) — dùng tên đó trong báo cáo.
- Chạy thử: `TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py policies/ttcs_fwd_dr_v23opt_hw --vx 0.15 --episodes 10`
- Video 10 s: `results/v2_3opt/video/ttcs_residual_dr_s0_v23opt_vx0.15.mp4`.
