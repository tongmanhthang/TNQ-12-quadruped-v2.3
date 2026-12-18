# ttcs_fwd_dr_v23opt_hw_6Ms2_cu — BẢN CŨ (6M seed 2, D-064 lần 2), đã thay bằng D-064 lần 3 (17/12 23:30, 3M seed 0); giữ lại, không dùng cho phần cứng

- Nguồn: `runs/ttcs_residual_dr_s2_v23opt/final_model.zip` — **6M seed 2** (huấn luyện tiếp `ttcs_residual_dr_s2_v23` từ 3M lên 6M bước; hàm thưởng v1, có DR, gối vòng kín `models/scene_linkage.xml`).
- Luật chọn (Thắng đặt, theo **từng seed**, không theo trung bình): đạt chuẩn 10/10 ở cả 0.05/0.10/0.15 m/s, 0 ngã, sat_frac thấp nhất (sat_frac = TB bão hoà ở 3 vận tốc); không ứng viên nào đạt thì giữ 3M seed 0.
- Đạt điều kiện: 3M seed 0 (sat TB 5.06 %) và 6M seed 2 (sat TB 4.41 %) → chọn **6M seed 2**. Ở riêng 0.15 m/s hai bản bằng nhau (8.11 % vs 8.13 %). Bảng đủ 6 ứng viên: `selection.json`, D-064.
- Lưu ý [đo được]: độ vững 7 ô của 6M seed 2 là 60/70 (tải 0.3 và 0.5 kg chỉ 6/10), so với 65/70 của 3M seed 0 — luật chọn không xét độ vững.
- Bản chọn trước đó (6M seed 0, so nhầm theo trung bình 3 seed): `policies/ttcs_fwd_dr_v23opt_hw_6Ms0_cu/` (giữ, không xoá).
- Bản tốt nhất theo D-043 (dùng trong báo cáo): `policies/ttcs_fwd_dr_v23opt/` (3M seed 0).
- Chạy thử: `TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py policies/ttcs_fwd_dr_v23opt_hw --vx 0.15 --episodes 10`
