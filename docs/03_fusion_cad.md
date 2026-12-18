# CAD TNQ-12 trên Fusion + xuất URDF (Windows)

> Ghi chú (12/12/2026): thư mục `ban_cu/` (bản cũ v0–v2.1, kết quả pilot, tài liệu lưu) đã bỏ khỏi nhánh `main` và được giữ nguyên ở nhánh Git **`luu_tru_ban_cu`** — mọi đường dẫn `ban_cu/...` dưới đây xem ở nhánh đó (`git switch luu_tru_ban_cu` hoặc `git show luu_tru_ban_cu:<đường dẫn>`).

## Phiên bản
| Bản | Nơi lưu | Trạng thái |
|---|---|---|
| **v2.2 (đang dùng)** | document Fusion **"quadruped-hound robot"** (v3, 11/12); bản xuất `cad/v2_2/TNQ12_v2_2.f3d` | bản chính — xem `cad/README.md` |
| v0, v1, v2, v2.1 | `ban_cu/cad/*`, `ban_cu/models/*` (giữ tên cũ ThangDog) | lịch sử |

## Quy ước
- Sàn = mặt XY Fusion (Z = 0), Z lên, X mũi robot, Y trái. Tâm thân Z = 217 mm. Đệm chân chạm sàn (Z min = 0.01 mm).
- 13 component = 13 link URDF, gốc component tại tâm khớp. 12 khớp as-built; **góc Fusion = −góc URDF**.
- Nếu tự dời component đầu tiên: tắt "Ground to Parent" trước (Fusion khoá component đầu tiên vào gốc).

## Mô tả từng chi tiết, vật liệu, cách chế tạo
→ `02_DESIGN/PART_CATALOG.md`. Servo/horn/lỗ → `02_DESIGN/SERVO_INTERFACE_SPEC.md`. Khớp/hệ toạ độ → `02_DESIGN/JOINT_TABLE_AND_FRAMES.md`.

## File xuất (bản cũ v2 — bản chính v2.2 xem `cad/README.md`)
| File | Dùng để |
|---|---|
| `ThangDog_v2_assembly.step` | STEP toàn bộ assembly |
| `ThangDog_v2.f3d` | file gốc Fusion, sửa được |
| `step_links/*.step` (13) | STEP theo link (mỗi link gồm các chi tiết gắn cứng) |
| `stl_print/*.stl` (41) | STL **từng chi tiết in 3D** (PETG/TPU) |
| `images/*.png` (5) | ảnh iso, trước, phải, trên, iso sau |
| `ban_cu/models/meshes_v2/*.stl` (13) | mesh visual URDF |
| `ban_cu/models/inertial_cad_v2.json` | khối lượng/trọng tâm/quán tính từ CAD |

## Sinh và kiểm URDF (Windows)
```bash
python scripts/gen_model.py
python scripts/check_urdf.py                  # phải 11/11 PASS
python -m mujoco.viewer --mjcf=models/tnq12.urdf
```

## Bản vẽ 2D (làm thủ công trên Fusion — API Fusion không tạo bản vẽ tự động)
1. Mở document "quadruped-hound robot" (CAD v2.1) → **File → New Drawing → From Design**. (Bản tự sinh đã có ở `ban_cu/cad/v2_1/drawings/`; làm thủ công nếu GVHD yêu cầu theo mẫu khung tên của trường.)
2. Hộp thoại: Full Assembly (bản vẽ lắp) hoặc chọn 1 component (bản vẽ chi tiết), khổ A3, tỉ lệ 1:2 (thân) / 1:1 (vai, đùi, cẳng), chiếu góc thứ nhất (ISO).
3. Đặt hình chiếu chính (Front) → kéo ra Top, Right, Iso.
4. Dimension: kích thước bao, vị trí tâm khớp, lỗ ổ bi Ø16, lỗ M3/insert, độ dày thành.
5. Bản vẽ lắp: **Insert → Table → Parts List** để có BOM; **Balloon** đánh số.
6. **Output → PDF**, lưu vào `ban_cu/cad/v2_1/drawings/`.
Ưu tiên: thân (tub), giá vai, nửa trong/ngoài đùi, cẳng, bản vẽ lắp tổng.
