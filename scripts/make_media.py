"""Video + ảnh cho slide / báo cáo (11/12/2026). Chỉ chạy trên Ubuntu, cần MUJOCO_GL=egl khi không có màn hình.

  MUJOCO_GL=egl python scripts/make_media.py video    # results/media/compare_3ctrl_vx0.15.mp4 (3 cửa sổ cạnh nhau)
  MUJOCO_GL=egl python scripts/make_media.py stills   # results/media/render_*.png (đứng, trot, nhìn nghiêng, chuỗi sải chân)
  MUJOCO_GL=egl python scripts/make_media.py all

Video: lệnh 0.15 m/s, 10 s, môi trường danh nghĩa, lượt seed 0 — đúng lượt seed 0 của phần "main" trong
results/eval_suite/suite_episodes.csv (script in ra dist / lệch ngang cuối để đối chiếu). Policy lấy từ policies/.
Camera bám theo x của thân nhưng giữ y = 0, nên thấy được robot trôi ngang so với vạch vàng (đường thẳng y = 0 = hướng lệnh).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import mujoco  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from evaluate import load_policy  # noqa: E402
from robotdog.env import CONTROL_DT, EnvConfig, TNQ12Env  # noqa: E402

OUT = ROOT / "results" / "media"
VX, SECONDS, SEED = 0.15, 10.0, 0
CTRLS = [("gait", None, "Dáng đi gốc (không RL)", (37, 125, 224)),
         ("nodr", ROOT / "policies" / "ttcs_residual_nodr_s0", "PPO residual, không DR (seed 0)", (244, 114, 48)),
         ("dr", ROOT / "policies" / "ttcs_residual_dr_s1", "PPO residual, có DR (seed 1)", (0, 184, 148))]
_FONTDIR = Path(__import__("matplotlib").__file__).parent / "mpl-data" / "fonts" / "ttf"


def font(size, bold=False):
    return ImageFont.truetype(str(_FONTDIR / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)


def make_env(w, h):
    env = TNQ12Env(EnvConfig(resample_s=0))
    m = env.model
    m.vis.global_.offwidth, m.vis.global_.offheight = max(w, 640), max(h, 480)
    m.vis.quality.shadowsize = 4096
    m.vis.quality.offsamples = 8
    r = mujoco.Renderer(m, h, w)
    return env, r


def add_ref_line(scn, x0, x1, y=0.0):
    """Vạch vàng mảnh trên nền dọc trục x tại y (hướng lệnh) — chỉ là hình vẽ, không có trong mô phỏng."""
    if scn.ngeom >= scn.maxgeom:
        return
    g = scn.geoms[scn.ngeom]
    mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_BOX, np.array([(x1 - x0) / 2, 0.004, 0.0006]),
                        np.array([(x0 + x1) / 2, y, 0.0008]), np.eye(3).flatten(), np.array([1.0, 0.82, 0.2, 0.9]))
    scn.ngeom += 1


def cam_follow_x(env, dist=1.15, az=150, el=-22, height=0.12):
    c = mujoco.MjvCamera()
    c.type = mujoco.mjtCamera.mjCAMERA_FREE
    c.lookat[:] = [env.data.qpos[0], 0.0, height]
    c.distance, c.azimuth, c.elevation = dist, az, el
    return c


# ------------------------------------------------------------------ video 3 cửa sổ
def video():
    import imageio
    PW, PH, HEAD, FOOT = 640, 480, 86, 66   # cao 632 = bội số 8 (codec)
    panels, finals = [], []
    for key, pol_dir, label, col in CTRLS:
        pol = load_policy(str(pol_dir)) if pol_dir else None
        env, r = make_env(PW, PH)
        env.fixed_cmd = [VX, 0.0, 0.0]
        obs, _ = env.reset(seed=SEED)
        frames, info_rows, fell = [], [], False
        for t in range(int(SECONDS / CONTROL_DT)):
            a = np.zeros(12) if pol is None else pol(obs)
            obs, _, done, _, info = env.step(a)
            if t % 2 == 0:
                c = cam_follow_x(env)
                r.update_scene(env.data, c)
                add_ref_line(r.scene, -0.5, 2.5)
                frames.append(r.render().copy())
                info_rows.append(((t + 1) * CONTROL_DT, env.data.qpos[0], env.data.qpos[1], info["sat_frac"]))
            if done:
                fell = True
                break
        finals.append((key, float(env.data.qpos[0]), float(env.data.qpos[1]), fell))
        print(f"{key}: dist={env.data.qpos[0]:.4f} m, lệch ngang={env.data.qpos[1]:+.4f} m, ngã={fell}, {len(frames)} khung")
        panels.append((label, col, frames, info_rows))
        r.close()
        env.close()
    n = max(len(p[2]) for p in panels)
    W, H = PW * len(panels), HEAD + PH + FOOT
    f_t, f_l, f_s = font(26, True), font(22, True), font(19)
    out_frames = []
    for i in range(n):
        canvas = Image.new("RGB", (W, H), (255, 255, 255))
        d = ImageDraw.Draw(canvas)
        d.text((W // 2, 8), f"TNQ-12 — lệnh tiến {VX:.2f} m/s, mô phỏng MuJoCo, môi trường danh nghĩa (lượt đánh giá seed 0)",
               font=f_t, fill=(25, 25, 25), anchor="ma")
        for j, (label, col, frames, rows) in enumerate(panels):
            k = min(i, len(frames) - 1)
            x0 = j * PW
            canvas.paste(Image.fromarray(frames[k]), (x0, HEAD))
            d.rectangle([x0, 46, x0 + PW - 1, HEAD - 1], fill=col)
            d.text((x0 + PW // 2, 66), label, font=f_l, fill=(255, 255, 255), anchor="mm")
            t, x, y, _ = rows[k]
            d.text((x0 + 14, HEAD + PH + 8), f"t = {t:4.1f} s   x = {x:4.2f} m   lệch ngang y = {y:+.2f} m",
                   font=f_s, fill=(25, 25, 25))
            if j:
                d.line([x0, HEAD, x0, HEAD + PH], fill=(255, 255, 255), width=3)
        d.text((14, HEAD + PH + 36), "Vạch vàng = đường thẳng theo hướng lệnh (y = 0). Camera bám theo x, giữ y = 0. "
               "Số liệu tổng hợp nhiều lượt: results/eval_suite/summary_vx0.15.png", font=font(15), fill=(102, 102, 102))
        out_frames.append(np.asarray(canvas))
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"compare_3ctrl_vx{VX:.2f}.mp4"
    imageio.mimsave(f, out_frames, fps=int(1 / CONTROL_DT / 2), quality=8, macro_block_size=8)
    Image.fromarray(out_frames[n // 2]).save(OUT / f"compare_3ctrl_vx{VX:.2f}_frame.png")
    print("->", f, f"({W}x{H}, {n} khung, {int(1 / CONTROL_DT / 2)} fps)")
    return finals


# ------------------------------------------------------------------ ảnh tĩnh
def _render(env, r, cam, path, ref=False):
    r.update_scene(env.data, cam)
    if ref:
        add_ref_line(r.scene, env.data.qpos[0] - 1.5, env.data.qpos[0] + 1.5)
    img = r.render().copy()
    Image.fromarray(img).save(path)
    print("->", path)
    return img


def stills():
    OUT.mkdir(parents=True, exist_ok=True)
    W, H = 1920, 1080
    env, r = make_env(W, H)
    # 1) đứng yên ở tư thế đứng (keyframe), góc 3/4 phía trước
    env.fixed_cmd = [0.0, 0.0, 0.0]
    env.reset(seed=0)
    mujoco.mj_forward(env.model, env.data)
    c = mujoco.MjvCamera()
    c.type = mujoco.mjtCamera.mjCAMERA_FREE
    c.lookat[:] = [env.data.qpos[0], env.data.qpos[1], 0.11]
    c.distance, c.azimuth, c.elevation = 0.58, 145, -14
    _render(env, r, c, OUT / "render_stand.png")

    # 2–4) đang trot 0.15 m/s với policy có DR (policy đề xuất cho phần cứng, D-043)
    pol = load_policy(str(ROOT / "policies" / "ttcs_residual_dr_s1"))
    env.fixed_cmd = [VX, 0.0, 0.0]
    obs, _ = env.reset(seed=SEED)
    states, phases = [], []
    for t in range(int(6.0 / CONTROL_DT)):
        obs, _, done, _, _ = env.step(pol(obs))
        if t * CONTROL_DT >= 3.0:
            states.append((env.data.qpos.copy(), env.data.qvel.copy()))
            phases.append(env.gait.phase)
        if done:
            break
    phases = np.array(phases)
    # khung giữa pha bay của một cặp chân chéo (pha ≈ 0.25) để thấy rõ chân nhấc
    k = int(np.argmin(np.abs(phases - 0.25)))
    env.data.qpos[:], env.data.qvel[:] = states[k]
    mujoco.mj_forward(env.model, env.data)
    c.lookat[:] = [env.data.qpos[0], env.data.qpos[1], 0.11]
    c.distance, c.azimuth, c.elevation = 0.62, 135, -16
    _render(env, r, c, OUT / "render_trot.png")
    # nhìn nghiêng (camera nhìn theo trục y) — thấy sải chân trước/sau
    c.lookat[2] = 0.09
    c.distance, c.azimuth, c.elevation = 0.62, 90, -7
    _render(env, r, c, OUT / "render_side.png")

    # 4) chuỗi khung hình nhìn nghiêng trong một chu kỳ bước (filmstrip)
    r.close()
    FW, FH, N = 640, 520, 6
    r2 = mujoco.Renderer(env.model, FH, FW)
    # tìm một chu kỳ: từ khung pha ≈ 0 kế tiếp
    i0 = int(np.argmax(np.diff(phases) < 0)) + 1     # pha quay vòng 1 -> 0
    i1 = i0 + 1 + int(np.argmax(np.diff(phases[i0:]) < 0))
    idx = np.linspace(i0, i1, N, endpoint=False).round().astype(int)
    strip = Image.new("RGB", (FW * N, FH + 50), (255, 255, 255))
    d = ImageDraw.Draw(strip)
    t_cycle = (i1 - i0) * CONTROL_DT
    for j, ii in enumerate(idx):
        env.data.qpos[:], env.data.qvel[:] = states[ii]
        mujoco.mj_forward(env.model, env.data)
        c.lookat[:] = [env.data.qpos[0], env.data.qpos[1], 0.09]
        c.distance, c.azimuth, c.elevation = 0.56, 90, -7
        r2.update_scene(env.data, c)
        strip.paste(Image.fromarray(r2.render()), (j * FW, 50))
        d.text((j * FW + FW // 2, 25), f"t = {(ii - i0) * CONTROL_DT:.2f} s  (pha {phases[ii]:.2f})", font=font(24, True),
               fill=(25, 25, 25), anchor="mm")
        if j:
            d.line([j * FW, 50, j * FW, FH + 50], fill=(255, 255, 255), width=4)
    f = OUT / "render_stride_cycle.png"
    strip.save(f)
    print("->", f, f"(một chu kỳ dáng đi ≈ {t_cycle:.2f} s, {N} khung, nhìn nghiêng)")
    r2.close()
    env.close()


if __name__ == "__main__":
    if not os.environ.get("MUJOCO_GL"):
        print("Gợi ý: đặt MUJOCO_GL=egl khi chạy không có màn hình.")
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("video", "all"):
        video()
    if what in ("stills", "all"):
        stills()
