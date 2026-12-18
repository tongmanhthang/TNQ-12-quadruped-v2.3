# v2.3 — mục lục việc làm ngày 16/12/2026

Thư mục này gom **báo cáo thiết kế** của ngày 16/12/2026 (CAD v2.3 và các sửa đổi D-054…D-058). Toàn bộ việc này nằm trên **nhánh Git `v2_3`**; nhánh `main` giữ nguyên bản v2.2 (đã push 12/12). Chưa push nhánh `v2_3` lên GitHub cho tới khi mô phỏng + huấn luyện v2.3 xong và Thắng đồng ý (D-058).

Code, mô hình và kết quả **không** chuyển vào đây, vì script đọc theo đường dẫn cố định và các thư mục đó đã có hậu tố `v2_3` riêng: `cad/v2_3/`, `models/meshes_v2_3/`, `models/inertial_cad_v2_3.json`, `scripts/`, `robotdog/`, `results/*_v2_3.*`.

> ⚠️ **Kết quả huấn luyện 11/12 (`docs/07_ket_qua_cho_bao_cao.md`, `policies/`, `results/eval_suite/`) là của v2.2**, không dùng cho v2.3. Mô phỏng + huấn luyện lại v2.3 làm trên Ubuntu (`docs/quan_ly_du_an/BAN_GIAO_UBUNTU_2026-12-16.md`).

## 1. Mục lục: việc · file/thư mục · kết quả kiểm

| Việc (16/12) | File / thư mục | Kết quả kiểm |
|---|---|---|
| **CAD v2.3 (sáng)** — servo gối dời lên đùi + tay quay/thanh đẩy hình bình hành 1:1 (D-044), đùi/cẳng cong (D-045), đệm R15 (D-046), linh kiện điện tử thật (D-047), chốt Ø4 (D-048), `stance_x_shift` −12.9 mm (D-049), giữ giới hạn D-036 (D-050), mesh đùi không có thanh đẩy (D-051), sửa theo rà soát độc lập: horn đĩa + tay quay phẳng, gối −2.20 (D-052), chốt xuyên cẳng, ổ 635ZZ, ống đệm (D-053) | `cad/v2_3/`, `models/meshes_v2_3/`, `models/inertial_cad_v2_3.json`, [`CAD_AUDIT_v2_3.md`](CAD_AUDIT_v2_3.md), [`INDEPENDENT_REVIEW_v2_3.md`](INDEPENDENT_REVIEW_v2_3.md), `02_DESIGN/calc/linkage_strength_v2_3.py`, `scripts/check_knee_linkage.py`, `scripts/convert_inertial.py`, `cad/tools/export_v2_3_fusion.py`, `cad/tools/v23_fix_review.py` | cơ cấu gối 0 chạm, biên điểm chết 25.5° (`results/knee_linkage_v2_3.json`); bền: SF thấp nhất 1.1–1.4 ép mặt PETG lỗ chốt cẳng → cần ống lót đồng, chưa vẽ (`results/strength_v2_3.json`, chạy trên cloud, chưa chạy lại hôm nay) |
| **Bàn chân dạng ủng TPU** (D-054); mô phỏng vẫn cầu R15 | `cad/tools/v23_foot_paw.py`, `cad/v2_3/` (STL, STEP), [`BODY_SPACE_POSTURES_v2_3.md`](BODY_SPACE_POSTURES_v2_3.md) mục 5 | lệch so với cầu R15 ≤ 0.45 mm chiều cao; ma sát thật chưa đo |
| **Áp lại vật liệu khi xuất** (D-055) | `cad/v2_3/material_map.json`, `cad/tools/export_v2_3_fusion.py` | khối lượng xuất đúng sau khi áp bảng (lần xuất sai đã bị ghi đè bằng bản đúng) |
| **Đi đa hướng** — đề xuất dải lệnh (D-056, chờ Ubuntu xác nhận bằng mô phỏng) | `scripts/check_gait_directions.py`, `results/gait_directions_v2_3.json` | tiến/lùi 0.10–0.15, ngang ±0.05, quay ±0.5, chéo: 0 lỗi IK, 0 va chạm; ngang 0.10: lỗi IK 31/80 (giới hạn abad) |
| **Thân sâu thêm 8 mm + khoang pin 170 × 54 × 30.5** (D-057) | `robotdog/config.py`, `cad/v2_3/`, [`BODY_SPACE_POSTURES_v2_3.md`](BODY_SPACE_POSTURES_v2_3.md) mục 1–3, `scripts/check_postures.py`, `results/postures_v2_3.json` | 6 tư thế 0 tự va chạm; đứng khe đáy thân 158 mm |
| **Tách v2.3 khỏi v2.2** (D-058) | nhánh Git `v2_3`, thư mục này, `models/archive_v2_2/` (URDF/MJCF/scene v2.2 lấy từ `main`) | — |

**Kiểm tái lập trên Windows 16/12 tối** (kiểm hình học/động học, không phải mô phỏng; `.venv` Windows, Python 3.14.6, mujoco 4.1.0) — bảng đầy đủ trong `docs/quan_ly_du_an/LICH_SU_DU_AN.md` mục "16/12/2026 tối — Code (Windows)":
`gen_model` 2.861 kg (`models/` không đổi byte) · `check_urdf` 11/11 · `pytest` 5 passed · va chạm A 0, B 900/0 (khe 3.0 mm), C 24 sát, D 0, E 0 · gối 0 chạm, điểm chết 25.5° · 6 tư thế 0 tự va chạm, khe đáy 158 mm · dáng đi như D-056.

## 2. So sánh v2.2 ↔ v2.3

| Hạng mục | v2.2 (huấn luyện 11/12) | v2.3 (16/12, sau D-057) |
|---|---|---|
| Khối lượng URDF | 2.719 kg | **2.861 kg** |
| Thân (dài × rộng × cao) | 176 × 114 × 84 mm | 176 × 114 × **92** mm (khoang pin 170 × 54 × 30.5) |
| Gối | servo đặt tại khớp gối; giới hạn −2.6…−0.35 rad | servo trên đùi (z −58 mm) + tay quay r 22 + thanh đẩy 62 mm, tỉ lệ 1:1 (FK/IK không đổi); giới hạn **−2.20…−0.35** rad |
| Đùi | thân dưới 44 mm, hộp kín | thân dưới **29 mm** (2/3), biên dạng cong; quán tính quanh hông −44 % |
| Bàn chân | đệm cầu TPU R12 | ủng TPU đế lăn R25 có rãnh (thật); mô phỏng cầu **R15** (`foot_radius` 0.015) |
| `stance_x_shift` | −14.9 mm | −12.9 mm |
| Số servo | 12 × 25 kg·cm | 12 × 25 kg·cm (không đổi) |
| Khe thân–chân nhỏ nhất (va chạm B) | 1.5 / 1.7 mm | 3.0 mm |
| Mô hình lưu trữ | `models/archive_v2_2/` | `models/tnq12.urdf`, `tnq12.xml`, `scene.xml` |

Nguồn số: `DECISION_LOG.md` D-044…D-057, `CHANGELOG.md` 16/12, `docs/quan_ly_du_an/BAN_GIAO_UBUNTU_2026-12-16.md` mục 1.
