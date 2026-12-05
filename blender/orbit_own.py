# -*- coding: utf-8 -*-
"""用你自己的模型（blender_work/habitat_final.blend）渲染环绕动画。

与参考脚本的区别：场景、灯光、天空、材质全部来自你自己的火星科研站工程，
只借用"环绕相机 + PNG 序列 + ffmpeg 合成"这套出片流程。

用法：
  blender -b habitat_final.blend -P orbit_own.py -- --mode test
  blender -b habitat_final.blend -P orbit_own.py -- --start 1 --end 60 --no-encode
"""
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))          # blender_work
ROOT = os.path.abspath(os.path.join(HERE, ".."))
EXPORTS = os.path.join(ROOT, "exports")
FRAMES = os.path.join(EXPORTS, "orbit_own_frames")
OUT_MP4 = os.path.join(EXPORTS, "mars_outpost_orbit.mp4")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[argv.index("--mode") + 1] if "--mode" in argv else "full"
START = int(argv[argv.index("--start") + 1]) if "--start" in argv else 1
END = int(argv[argv.index("--end") + 1]) if "--end" in argv else 240
SAMPLES = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
ENGINE = (argv[argv.index("--engine") + 1].upper() if "--engine" in argv else "EEVEE")
FPS = 30

scene = bpy.context.scene

# ── 场景基准：核心设施的包围盒（排除体积雾与地形）──
SKIP = ("FX_", "火星地形", "TERRAIN")
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(SKIP)]
mn = Vector((1e18,) * 3)
mx = Vector((-1e18,) * 3)
for ob in meshes:
    for c in ob.bound_box:
        p = ob.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], p[i])
            mx[i] = max(mx[i], p[i])
center = (mn + mx) / 2
center.z = 72.0     # 视线压低到基地主体高度，避开 274 m 的火箭拉高中心
size = mx - mn
span = max(size.x, size.y, size.z)
orbit_r = span * 1.62
cam_h = span * 0.60
print(f"[orbit] 模型范围 {tuple(round(v,1) for v in size)} 中心 {tuple(round(v,1) for v in center)}")
print(f"[orbit] 轨道半径 {orbit_r:.0f} m 机位高度 {cam_h:.0f} m")

# ── 相机 + 旋转枢轴 ──
pivot = bpy.data.objects.new("ORBIT_Pivot", None)
bpy.context.collection.objects.link(pivot)
pivot.location = center

cam = bpy.data.objects.get("C")
if cam is None or cam.type != 'CAMERA':
    cd = bpy.data.cameras.new("ORBIT_Cam")
    cam = bpy.data.objects.new("ORBIT_Cam", cd)
    bpy.context.collection.objects.link(cam)
cam.data.lens = 40
cam.data.clip_end = 20000
cam.parent = pivot
cam.location = (0.0, -orbit_r, cam_h)
for c in list(cam.constraints):
    cam.constraints.remove(c)
trk = cam.constraints.new(type='TRACK_TO')
trk.target = pivot
trk.track_axis = 'TRACK_NEGATIVE_Z'
trk.up_axis = 'UP_Y'
scene.camera = cam

# 线性匀速环绕
TOTAL = 240
pivot.rotation_mode = 'XYZ'
pivot.rotation_euler = (0, 0, 0)
pivot.keyframe_insert("rotation_euler", index=2, frame=1)
pivot.rotation_euler = (0, 0, math.radians(360))
pivot.keyframe_insert("rotation_euler", index=2, frame=TOTAL + 1)


def _iter_fcurves(ob):
    ad = getattr(ob, "animation_data", None)
    if not ad or not ad.action:
        return
    act = ad.action
    if hasattr(act, "fcurves"):
        for fc in act.fcurves:
            yield fc
        return
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []) or []:
                for fc in bag.fcurves:
                    yield fc


for fc in _iter_fcurves(pivot):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

# ── 渲染设置 ──
scene.frame_start = 1 if MODE != "test" else 1
scene.frame_end = 1 if MODE == "test" else END
scene.render.fps = FPS
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = -1.15

if ENGINE.startswith("CYC"):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    for dn in ('OPTIX', 'OPENIMAGEDENOISE'):
        try:
            scene.cycles.denoiser = dn
            break
        except Exception:
            continue
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == dt)
                scene.cycles.device = 'GPU'
                print("[orbit] 引擎 CYCLES /", dt)
                break
        except Exception:
            continue
    scene.render.use_persistent_data = True
    try:
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
    except Exception:
        pass
else:
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = SAMPLES
    print("[orbit] 引擎 EEVEE /", SAMPLES, "采样")

os.makedirs(FRAMES, exist_ok=True)
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.filepath = os.path.join(FRAMES, "frame_")

print(f"[orbit] 模式 {MODE}  帧 {scene.frame_start}-{scene.frame_end}  {scene.render.resolution_x}x{scene.render.resolution_y}")
t0 = time.time()
if MODE == "test":
    scene.render.filepath = os.path.join(FRAMES, "test.png")
    bpy.ops.render.render(write_still=True)
    print(f"[orbit] 单帧用时 {time.time()-t0:.1f}s")
else:
    bpy.ops.render.render(animation=True)
    n = scene.frame_end - scene.frame_start + 1
    print(f"[orbit] 完成 {n} 帧，用时 {time.time()-t0:.1f}s，平均 {(time.time()-t0)/n:.2f}s/帧")

# ── 合成（仅当渲染到最后一帧）──
if MODE != "test" and "--no-encode" not in argv and END >= TOTAL:
    import shutil
    import subprocess
    ff = shutil.which("ffmpeg") or r"D:/ffmpeg/bin/ffmpeg.exe"
    cmd = [ff, "-y", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "frame_%04d.png"),
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT_MP4]
    print("[orbit] ffmpeg:", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0:
        print("[orbit] MP4 =", OUT_MP4, round(os.path.getsize(OUT_MP4) / 1048576, 2), "MB")
    else:
        print("[orbit] ffmpeg rc", r.returncode, (r.stderr or "")[-400:])
print("[orbit] DONE")
