"""Tách mesh HÌNH (không va chạm, không khối lượng) theo từng body CAD và gộp theo nhóm màu — LỆNH 1 mục 1c, 16/12/2026.

Đầu vào : cad/v2_3/step_links/<link>.step  (13 link, hệ toạ độ link, mm; tên body = tên MANIFOLD_SOLID_BREP)
Đầu ra  : models/meshes_v2_3/vis/<link>__<nhóm>.stl  +  models/meshes_v2_3/vis/vis_groups.json
          (gen_model.py đọc vis_groups.json để đặt nhiều geom hình có màu cho mỗi link; thiếu file thì giữ 1 mesh/link như cũ)

Nhóm màu (Thắng chốt trong LỆNH 1 mục 1c):
  ivory    nắp, đầu, đuôi                                  (0.93, 0.91, 0.86)
  charcoal thân, vách, keel, sàn, gối đỡ, trụ đỡ M2.5      (0.16, 0.16, 0.17)
  teal     giá vai                                          (0.00, 0.55, 0.60)
  servo    servo                                            (0.08, 0.08, 0.08)
  petg     đùi, cẳng (PETG đen than)                        (0.11, 0.11, 0.12)
  tpu      ủng TPU                                          (0.05, 0.05, 0.05)
  silver   nhôm, thép                                       (0.75, 0.76, 0.78)
  unknown  linh kiện điện tử (Thắng chưa cho màu)            (0.10, 0.35, 0.22)  -> ghi HOP_THU, nhờ Chat xuất bảng màu Fusion
Riêng đùi: các chi tiết tay quay + thanh đẩy tách thành nhóm "linkage" (bạc). Bản tương đương vẽ nhóm này cố định trên đùi;
bản vòng kín (D-060) không vẽ nhóm này trên đùi mà vẽ tay quay/thanh đẩy chuyển động (models/meshes_v2_3/knee_*).

(18/12) Màu linh kiện điện tử: đọc models/meshes_v2_3/vis/mau_linh_kien_chat.csv (Chat xuất, cột body,r,g,b,nguon).
Body "unknown" có trong bảng -> nhóm theo màu "e_<rrggbb>" (mỗi màu một nhóm/mesh); body không có trong bảng vẫn là "unknown".
Chỉ đổi hình; không đổi khối lượng/va chạm.

  python scripts/split_visual_meshes.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
STEP_DIR = ROOT / "cad" / "v2_3" / "step_links"
OUT = ROOT / "models" / "meshes_v2_3" / "vis"
MAN = ROOT / "cad" / "v2_3" / "body_manifest.json"
PART_COLORS = OUT / "mau_linh_kien_chat.csv"   # (18/12) bảng màu linh kiện điện tử từ Chat

COLORS = {
    "ivory": (0.93, 0.91, 0.86), "charcoal": (0.16, 0.16, 0.17), "teal": (0.00, 0.55, 0.60),
    "servo": (0.08, 0.08, 0.08), "petg": (0.11, 0.11, 0.12), "tpu": (0.05, 0.05, 0.05),
    "silver": (0.75, 0.76, 0.78), "unknown": (0.10, 0.35, 0.22),
}
LINKAGE_PARTS = ("horn_disc_25T_knee", "knee_crank_plate_Al_2.5", "screw_M3x6_horn_knee_x4",
                 "pin_ISO7379_d4_M3_crank", "nut_M3_DIN439_thin_crank", "knee_link_rod_Al_6x2.5")


def group_of(link: str, body: str, material: str) -> str:
    b = body.lower()
    if link.endswith("thigh") and body in LINKAGE_PARTS:
        return "linkage"
    if b.startswith(("top_cover", "head", "tail")):
        return "ivory"
    if b.startswith(("chassis_tub", "bulkhead", "keel", "deck_", "bearing_bracket", "standoff")):
        return "charcoal"
    if b.startswith("shoulder_bracket"):
        return "teal"
    if b.startswith("servo_"):
        return "servo"
    if b.startswith(("femur", "calf_v23")):
        return "petg"
    if "tpu" in b:
        return "tpu"
    if material.startswith(("Aluminum", "Stainless")):
        return "silver"
    return "unknown"


def load_part_colors() -> dict[str, tuple[str, tuple[float, float, float]]]:
    """body -> (tên nhóm "e_<rrggbb>", rgb) từ mau_linh_kien_chat.csv; không có file thì rỗng."""
    import csv
    if not PART_COLORS.exists():
        return {}
    out = {}
    with open(PART_COLORS, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            rgb = tuple(float(row[k]) for k in ("r", "g", "b"))
            out[row["body"]] = ("e_" + "".join(f"{round(c * 255):02x}" for c in rgb), rgb)
    return out


def main():
    from build123d import import_step
    OUT.mkdir(parents=True, exist_ok=True)
    mat = {}
    for m in json.loads(MAN.read_text(encoding="utf-8")):
        mat.setdefault((m["component"], m["body"]), m["material"])
    part_colors = load_part_colors()
    colors = dict(COLORS)
    report = {"colors": colors, "links": {}, "unknown_bodies": [], "part_color_bodies": {}}
    for step in sorted(STEP_DIR.glob("*.step")):
        link = step.stem
        names = re.findall(r"MANIFOLD_SOLID_BREP\('([^']*)'", step.read_text(errors="ignore"))
        solids = import_step(str(step)).solids()
        if len(names) != len(solids):
            sys.exit(f"{link}: {len(names)} tên nhưng {len(solids)} solid — không ghép được, dừng")
        groups: dict[str, list] = {}
        bodies: dict[str, list] = {}
        for n, s in zip(names, solids):
            material = mat.get((link, n), "")
            g = group_of(link, n, material)
            if g == "unknown" and n in part_colors:
                g, rgb = part_colors[n]
                colors[g] = rgb
                report["part_color_bodies"][n] = g
            verts, faces = s.tessellate(0.05, 0.3)
            tm = trimesh.Trimesh(np.array([[v.X, v.Y, v.Z] for v in verts]), np.array(faces), process=False)
            groups.setdefault(g, []).append(tm)
            bodies.setdefault(g, [])
            if n not in bodies[g]:
                bodies[g].append(n)
            if g == "unknown" and n not in report["unknown_bodies"]:
                report["unknown_bodies"].append(n)
        report["links"][link] = {}
        for g, ms in groups.items():
            f = OUT / f"{link}__{g}.stl"
            trimesh.util.concatenate(ms).export(f)
            report["links"][link][g] = {"file": f"vis/{f.name}", "bodies": bodies[g]}
        print(f"{link}: {len(solids)} solid -> " + ", ".join(f"{g} {len(v)}" for g, v in groups.items()))
    (OUT / "vis_groups.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    unused = sorted(set(part_colors) - set(report["part_color_bodies"]))
    if unused:
        print(f"Cảnh báo: {len(unused)} body trong {PART_COLORS.name} không có trong STEP: {unused}")
    print(f"Màu từ {PART_COLORS.name}: {len(report['part_color_bodies'])} body, {len(colors) - len(COLORS)} nhóm màu mới")
    print(f"Chưa có màu (unknown): {len(report['unknown_bodies'])} body -> {OUT / 'vis_groups.json'}")


if __name__ == "__main__":
    main()
