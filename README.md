# TNQ-12 v2.3 — chó robot bốn chân 12 bậc tự do: thiết kế, mô phỏng MuJoCo, huấn luyện PPO

Repo: https://github.com/tongmanhthang/TNQ-12-quadruped-v2.3 (private) · bản `v2.3-ttcs` (18/12/2026)

<p align="center">
  <img src="cad/v2_3/images/TNQ12_v2_3_iso.png" width="720" alt="CAD TNQ-12 v2.3">
</p>

<p align="center">
  <img src="results/v2_3/video/gif/ppo_3M_s0_vx0.15.gif" width="420" alt="Policy PPO đã chọn đi thẳng 0.15 m/s">
  <img src="results/v2_3/video/gif/dang_di_goc_vx0.15.gif" width="420" alt="Dáng đi trot gốc 0.15 m/s">
  <br><em>Trái: policy PPO đã chọn (3M bước, seed 0) đi thẳng 0.15 m/s. Phải: dáng đi trot gốc chưa có PPO, cùng lệnh. Mô phỏng MuJoCo, mô hình gối vòng kín.</em>
  <br><sub>Nguồn ảnh động: đoạn giây 1.5–8.5 (7 s) cắt từ <code>results/v2_3/video/ttcs_residual_dr_s0_v23_vx0.15.mp4</code> (trái) và <code>results/v2_3/video/gait_v23_vx0.15.mp4</code> (phải); 480 px, 12 fps.</sub>
</p>

## Mục tiêu

Thiết kế một robot bốn chân cỡ trung dùng 12 servo loại 25 kg·cm, đưa thiết kế CAD vào mô phỏng MuJoCo, rồi huấn luyện dáng đi bằng PPO để robot **đi thẳng vững trên nền phẳng** khi khối lượng, ma sát và tải mang theo thay đổi. Repo này chỉ chứa bản thiết kế **v2.3** (CAD 16/12/2026) cùng toàn bộ mô hình, mã nguồn, policy và kết quả mô phỏng của bản này.

Mọi kết quả dưới đây là **mô phỏng**; robot chưa được chế tạo. Thông số servo là **mô hình ước tính** (D-035: kẹt 2.38 N·m ở 6.5 V, giới hạn trong mô phỏng 1.79 N·m), chưa đo trên servo thật.

## Thiết kế v2.3 (tóm tắt)

| Hạng mục | Giá trị | Nguồn |
|---|---|---|
| Kích thước chân | lệch abad 72 mm, đùi 120 mm, cẳng 130 mm | `robotdog/config.py`, `02_DESIGN/KINEMATICS.md` |
| Khối lượng mô hình | 2.861 kg (CAD 2.741 kg + dây, vít 0.12 kg) | `python scripts/gen_model.py`, `models/inertial_cad_v2_3.json` |
| Cơ cấu gối | servo gối đặt trên đùi, tay quay + thanh đẩy hình bình hành 1:1 (D-044); mô phỏng dạng vòng kín (D-060) | `v2_3_2026-12-16/CAD_AUDIT_v2_3.md`, `models/scene_linkage.xml` |
| Bàn chân | ủng TPU, va chạm mô phỏng = cầu R25 (D-054, D-059) | `cad/tools/v23_foot_paw.py`, `robotdog/config.py` |
| Giới hạn gối | −2.20 … −0.35 rad (D-052) | `robotdog/config.py` |
| Thân | sâu thêm 8 mm, khoang pin 170 × 54 × 30.5 mm (D-057) | `v2_3_2026-12-16/BODY_SPACE_POSTURES_v2_3.md` |
| Điều khiển | dáng đi trot giải tích + phần hiệu chỉnh PPO (residual), mô hình servo giới hạn mô-men theo tốc độ | `robotdog/gait.py`, `robotdog/servo_model.py`, `robotdog/env.py` |

<table>
<tr>
<td><img src="results/v2_3/hinh/H-21_mujoco_vs_fusion_iso.png" width="420"><br><em>CAD Fusion (trái) và mô hình MuJoCo (phải)</em></td>
<td><img src="cad/v2_3/images/TNQ12_v2_3_detail_knee_linkage_FL_iso.png" width="420"><br><em>Cơ cấu gối: servo trên đùi, tay quay + thanh đẩy hình bình hành 1:1</em></td>
</tr>
<tr>
<td><img src="cad/v2_3/images/TNQ12_v2_3_detail_foot_pad_FL.png" width="420"><br><em>Bàn chân ủng TPU, đế lăn R25</em></td>
<td><img src="cad/v2_3/images/TNQ12_v2_3_interior_top.png" width="420"><br><em>Bên trong thân: ESP32-S3, PCA9685, nguồn, IMU, khoang pin</em></td>
</tr>
<tr>
<td><img src="cad/v2_3/images/TNQ12_v2_3_exploded_iso.png" width="420"><br><em>Lắp ráp tách rời</em></td>
<td><img src="cad/v2_3/images/TNQ12_v2_3_battery_bay_v24_side.png" width="420"><br><em>Khoang pin 170 × 54 × 30.5 mm (D-057)</em></td>
</tr>
</table>

Mục lục thiết kế v2.3 và so sánh với bản trước: `v2_3_2026-12-16/README.md`. Mọi quyết định thiết kế: `DECISION_LOG.md`.

## Kết quả chính

Nguồn số liệu: `docs/07_ket_qua_cho_bao_cao.md`, mục **"v2.3"** và **"v2.3opt"** (chép nguyên số). Tiêu chí đạt chuẩn (đặt trước khi đánh giá): không ngã, sai lệch vận tốc tiến ≤ 0.03 m/s, lệch ngang ≤ 0.25 m sau 10 s.

**Bộ đánh giá v2.3 ở 0.15 m/s** (B-26, `results/v2_3/eval_suite/main_summary.csv`): dáng đi gốc 5/10 (KTC 24–76 %), PPO đi tiến không DR 30/30 (89–100 %), PPO đi tiến có DR 23/30 (59–88 %), đa hướng không DR 30/30, đa hướng có DR 26/30 (70–95 %); bão hoà servo: dáng đi gốc 31.8 % → PPO 7.6–13.1 %; 0 ngã.

**Đánh giá đi thẳng 3M vs 6M bước** (B-34, B-35; seed đánh giá 5000–5009, 1 000 lượt, 0 ngã; `results/v2_3opt/eval/summary.csv`):

| | Dáng đi gốc | PPO 3M (3 seed) | PPO 6M (3 seed) |
|---|---|---|---|
| Đạt chuẩn 0.15 m/s | 3/10 (11–60 %) | 24/30 (63–90 %) | 27/30 (74–97 %) |
| Bão hoà servo 0.15 m/s | 31.6 % | 10.8 % | 5.4 % |
| Độ vững (7 ô: khối lượng ±20 %, ma sát 0.5/1.2, tải 0.3/0.5 kg, đẩy) | 35/70 | 160/210 | 179/210 |
| Điểm D-043 (theo seed) | 1.267 | 1.929 / 1.424 / 1.733 | 1.833 / 1.767 / 1.857 |

<p align="center">
  <img src="results/v2_3opt/fig/reward_curve_3M_6M.png" width="420">
  <img src="results/v2_3opt/fig/success_3M_vs_6M.png" width="420">
  <br><em>Trái: phần thưởng huấn luyện 3 seed, 0 → 3M → 6M bước. Phải: tỉ lệ đạt chuẩn theo vận tốc, KTC 95 %.</em>
</p>

**Hàm thưởng TNQ-12 (v1) và hàm thưởng gốc Leika** (B-31, B-34; 3 seed × 3M bước, có DR):

| | v1 (TNQ-12) | Hàm Leika |
|---|---|---|
| Đạt chuẩn 0.05 / 0.10 / 0.15 m/s | 30/30 / 30/30 / 24/30 (63–90 %) | 30/30 / 30/30 / 30/30 (89–100 %) |
| Bão hoà servo 0.05 / 0.10 / 0.15 | 4.4 / 4.7 / 10.8 % | 14.1 / 17.4 / 32.4 % |
| Bão hoà khi khối lượng ×1.2 / tải 0.5 kg | 21.6 / 19.6 % | 46.1 / 46.0 % |
| Điểm D-043 TB 3 seed | 1.695 | 1.848 |

Hàm thưởng Leika đạt chuẩn ngang hoặc hơn v1 nhưng làm servo chạm giới hạn khoảng 3 lần nhiều hơn. v1 đổi một phần độ chính xác ở 0.15 m/s lấy việc servo ít quá tải, nên được giữ cho phần cứng.

<p align="center">
  <img src="results/v2_3opt/fig/reward_leika_vs_v1.png" width="420">
  <img src="results/v2_3opt/fig/sat_gait_vs_ppo.png" width="420">
  <br><em>Trái: hàm thưởng Leika và v1 (đạt chuẩn, bão hoà, lệch ngang). Phải: bão hoà servo của dáng đi gốc và PPO 3M / 6M.</em>
</p>

**Bộ giữ hướng P** (ngoài policy, đa hướng, B-36; `results/v2_3opt/heading_p/`): góc xoay thân sau 10 s đi ngang/chéo giảm từ 16–32° xuống 1.7–3.3°, vận tốc ngang giữ nguyên, 0 ngã. Chưa đưa vào firmware.

Hình (300 dpi): `results/v2_3opt/fig/` · video demo 69 s: `results/v2_3/video/demo_ttcs_v23.mp4` · video 10 s của policy đã chọn: `results/v2_3/video/ttcs_residual_dr_s0_v23_vx0.15.mp4`.

**Hạn chế:** mọi số là mô phỏng; servo mô hình theo thông số ước tính (D-035); 3 seed mỗi cấu hình, 10 lượt mỗi ô; tải ≥ 0.8 kg là điểm yếu; chưa tách tác dụng từng hệ số thưởng.

## Policy đã chọn

**`policies/ttcs_fwd_dr_v23opt_hw/` = PPO residual, có DR, 3M bước, seed 0** (hàm thưởng v1, mô hình gối vòng kín). Trùng từng byte với `policies/ttcs_fwd_dr_v23opt/` (bản tốt nhất theo tiêu chí D-043). Đạt 10/10 ở 0.05 / 0.10 / 0.15 m/s, 0 ngã, bão hoà 0.15 m/s 8.11 %, độ vững 65/70, điểm D-043 1.929 (D-064, `policies/ttcs_fwd_dr_v23opt_hw/selection.json`). Hai bản ứng viên khác được giữ để đối chiếu: `policies/ttcs_fwd_dr_v23opt_hw_6Ms0_cu/`, `policies/ttcs_fwd_dr_v23opt_hw_6Ms2_cu/`. Các policy khác của v2.3 (đi tiến, đa hướng): `policies/*_v23/`, xem `policies/README.md`.

## Cấu trúc thư mục

```
TNQ-12-quadruped-v2.3/
├── cad/v2_3/            CAD v2.3: Fusion .f3d, STEP lắp ráp + từng link, STL để in, ảnh, bản vẽ 2D (PDF)
├── cad/tools/           script xuất CAD từ Fusion, bản vẽ 2D, bàn chân TPU
├── cad/v2_2/fusion_fk_measurements.json   số đo FK trong Fusion dùng cho kiểm thử động học (kích thước chân không đổi ở v2.3)
├── models/              URDF + MJCF sinh từ CAD (không sửa tay; sinh bằng scripts/gen_model.py)
│                        scene.xml = gối tương đương, scene_linkage.xml = gối vòng kín (dùng để huấn luyện/đánh giá)
├── robotdog/            mã nguồn: thông số (config.py), FK/IK, dáng đi, mô hình servo, môi trường Gymnasium
├── scripts/             sinh mô hình, kiểm tra, huấn luyện, đánh giá, vẽ hình, video
├── tests/               kiểm thử tự động (pytest)
├── policies/            policy PPO đã chọn + tiêu chí chọn
├── results/             số liệu, hình, video; v2_3/ và v2_3opt/ là kết quả của bản này
├── v2_3_2026-12-16/     rà soát CAD v2.3, rà soát độc lập, khoang thân và tư thế
├── 02_DESIGN/           tính toán thiết kế, động học, điện tử, servo, tính bền cơ cấu gối (calc/)
├── 01_RESEARCH/         repo tham khảo, lý do chọn kiến trúc
├── docs/                hướng dẫn (lộ trình, CAD, phần cứng, mô phỏng/huấn luyện) và docs/07 (số liệu cho báo cáo)
├── BOM.csv, DECISION_LOG.md, MASTER_PLAN.md, PROJECT_STATUS.md, DELIVERABLES.md
├── NOTICE               nguồn tham khảo và giấy phép
└── requirements*.txt    thư viện Python (requirements-lock-ubuntu.txt = đúng phiên bản đã dùng)
```

Một số file trong `results/` (thư mục gốc, `eval_suite/`, `mechanics/…v2_2…`, `media/`, `reward_v1_v2/`) là kết quả của bản thiết kế trước (v2.2), giữ để đối chiếu với v2.3; CAD và mô hình v2.2 không có trong repo này.

## Cài đặt (Ubuntu 22.04, Python 3.10, chỉ cần CPU)

```bash
sudo apt install git git-lfs python3-venv libegl1     # một lần; libegl1 để vẽ hình/video không cần màn hình
git lfs install
git clone https://github.com/tongmanhthang/TNQ-12-quadruped-v2.3.git && cd TNQ-12-quadruped-v2.3
python3 -m venv ~/.venvs/tnq12 && source ~/.venvs/tnq12/bin/activate
pip install -r requirements-lock-ubuntu.txt --extra-index-url https://download.pytorch.org/whl/cpu
```
Trên Windows: `python -m venv .venv`, `.venv\Scripts\activate`, `pip install torch --index-url https://download.pytorch.org/whl/cpu`, `pip install -r requirements.txt`; bỏ biến `MUJOCO_GL=egl`.

## Lệnh chạy lại kết quả

**1. Sinh và kiểm mô hình** (khoảng 10 s):
```bash
python scripts/gen_model.py && python scripts/check_urdf.py && python -m pytest -q
```
Kết quả đúng: `2.861 kg`, `TỔNG: 11/11 PASS`, `5 passed`. Kiểm hình học thêm (cần `pip install -r requirements-cad.txt`): `python scripts/check_collisions.py --out /tmp/collision.csv`, `python scripts/check_knee_linkage.py`, `python scripts/check_postures.py`, `python scripts/check_gait_directions.py`.

**2. Chạy thử policy đã chọn** ở 0.15 m/s (mô hình gối vòng kín):
```bash
export MUJOCO_GL=egl
TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py policies/ttcs_fwd_dr_v23opt_hw --vx 0.15 --episodes 10 --out /tmp/hw.csv
TNQ_SCENE=scene_linkage.xml python scripts/evaluate.py --gait-only --vx 0.15 --episodes 10 --out /tmp/gait.csv
```
`evaluate.py` dùng seed 0…N−1; bảng 3M vs 6M ở trên dùng seed 5000–5009 và được tạo bằng `python scripts/eval_v23opt.py` (cần các lượt huấn luyện trong `runs/`). Luôn dùng `--out` để không ghi đè file trong `results/`.

**3. Xem robot trong cửa sổ MuJoCo** (cần màn hình):
```bash
TNQ_SCENE=scene_linkage.xml python scripts/view.py --policy policies/ttcs_fwd_dr_v23opt_hw --vx 0.15
```

**4. Huấn luyện và đánh giá lại toàn bộ** (nhiều giờ trên CPU 12 luồng; lượt huấn luyện ghi vào `runs/`, không đưa lên Git):
```bash
python scripts/train.py --smoke                                   # chạy thử
bash scripts/run_v23_pipeline.sh                                  # 12 lượt v2.3 (đi tiến + đa hướng, có/không DR × 3 seed × 3M bước) + đánh giá
bash scripts/run_v23opt.sh                                        # hàm thưởng Leika, huấn luyện tiếp 6M, đánh giá 3M vs 6M, hình, video
```
Một lượt đơn lẻ: `python scripts/train.py --mode residual --dr --steps 3000000 --envs $(nproc) --seed 0 --scene scene_linkage.xml --name ttcs_residual_dr_s0_v23`. Phần chạy ví dụ PPO gốc của Leika trong `run_v23opt.sh` cần mã nguồn Leika đặt ngoài repo (`~/leika_baseline/`).

## Nguồn tham khảo

Kiến trúc chân họ SpotMicro, firmware/điện tử dự kiến theo SpotMicroESP32-Leika (MIT). Chi tiết và giấy phép: `NOTICE`, `01_RESEARCH/REPOSITORY_COMPARISON.md`.
