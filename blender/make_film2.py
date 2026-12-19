# -*- coding: utf-8 -*-
"""五幕演示片 3D 素材渲染（1920×1080 / 24fps / EEVEE）。
用法: blender -b -P blender/make_film2.py -- [--preview] [--only name]
"""
import bpy, os, sys, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "exports", "film2")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in argv
ONLY = argv[argv.index("--only") + 1] if "--only" in argv else None

W, H, FPS, SAMPLES = 1920, 1080, 24, 10
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = SAMPLES
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.fps = FPS
sc.render.image_settings.file_format = 'PNG'
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# ── 火星暮色三点布光：主光 5500K / 辅光 3200K / 轮廓光 7000K ──
for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT':
        bpy.data.objects.remove(ob, do_unlink=True)

def kelvin(k):
    t = k / 100.0
    if t <= 66: r = 255
    else: r = 329.698727446 * ((t - 60) ** -0.1332047592)
    if t <= 66: g = 99.4708025861 * math.log(t) - 161.1195681661
    else: g = 288.1221695283 * ((t - 60) ** -0.0755148492)
    if t >= 66: b = 255
    elif t <= 19: b = 0
    else: b = 138.5177312231 * math.log(t - 10) - 305.0447927307
    return tuple(max(0, min(255, v)) / 255 for v in (r, g, b))

def sun(name, rot, energy, k):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.angle = math.radians(2.5)
    c = kelvin(k); d.color = (c[0] / c[2] if c[2] > 0 else 1, c[1] / c[2] if c[2] > 0 else 1, 1.0)
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.rotation_euler = rot
    return o

sun("Key_5500K",  (math.radians(58), 0, math.radians(38)),  4.6, 5500)
sun("Fill_3200K", (math.radians(70), 0, math.radians(-105)), 1.9, 3200)
sun("Rim_7000K",  (math.radians(118), 0, math.radians(205)), 2.4, 7000)

# 世界：暮色渐变（沿用 film.py 思路，略暖）
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
for n in list(nt.nodes):
    if n.type in ('VALTORGB', 'TEX_COORD', 'SEPXYZ'):
        nt.nodes.remove(n)
coord = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.44
ramp.color_ramp.elements[0].color = (0.82, 0.50, 0.32, 1)     # 地平线暮色
ramp.color_ramp.elements[1].position = 0.66
ramp.color_ramp.elements[1].color = (0.16, 0.19, 0.30, 1)     # 天顶深蓝
nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.75

cd = bpy.data.cameras.new("Film2Cam"); cd.sensor_width = 36
cam = bpy.data.objects.new("Film2Cam", cd); bpy.context.collection.objects.link(cam)
cam.rotation_mode = 'QUATERNION'
sc.camera = cam
for ob in bpy.data.objects:
    if ob.type == 'CAMERA' and ob is not cam:
        ob.hide_render = True


def key(frame, pos, tgt, lens=40, fstop=4.0):
    cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam.location = Vector(pos)
    cam.rotation_quaternion = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y')
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_quaternion", frame=frame)


def smooth():
    for idb in (cam, cd):
        ad = getattr(idb, "animation_data", None)
        if not ad or not ad.action:
            continue
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'BEZIER'
                            kp.handle_left_type = 'AUTO_CLAMPED'
                            kp.handle_right_type = 'AUTO_CLAMPED'


RING_C = (-37.5, 0.0, 47.0)
GH_C = (-70.0, 130.0, 14.0)

# ══════════════ 镜头表 ══════════════
def orbit360(n):
    # 第一幕：全场 360° 环绕。火箭立在环的东北方向（方位约 22°），
    # 镜头绕到该扇区时把半径收近到火箭以内（126 m），其余弧段回到 256 m，
    # 这样视线永远不会穿过箭体/着陆腿（上一版在 25° 方位被喷管挡死过两次）。
    for i in range(25):
        t = i / 24.0
        az = 205 - 360 * t
        r = 256 - 130 * math.exp(-(((az - 22) % 360 - 0) / 25.0) ** 2 if abs(((az - 22 + 180) % 360) - 180) < 90 else -10)
        a = math.radians(az)
        key(1 + int((n - 1) * t), (-37.5 + r * math.cos(a), 0 + r * math.sin(a), 108 + 4 * math.sin(a)), (-37.5, 0, 36), lens=30, fstop=11.0)


def yoke(n):
    # 第二幕①：轭环 / 滚轮 / 塔架 低角度绕行
    pts = [(116, 86, 24), (96, 80, 28), (78, 72, 34), (62, 66, 40), (48, 62, 44)]
    for i, (deg, r, z) in enumerate(pts):
        a = math.radians(deg)
        key(1 + int((n - 1) * i / 4), (RING_C[0] + r * math.cos(a), RING_C[1] + r * math.sin(a), z), RING_C, lens=40, fstop=2.8)


def ghpush(n):
    # 第二幕②：温室 外部推近 → 穿过玻璃 → 落到水培架
    key(1,             (-224, 282, 46), GH_C, lens=28, fstop=5.6)
    key(1 + int(n * 0.42), (-152, 212, 24), (-70, 130, 12), lens=28, fstop=3.6)
    key(1 + int(n * 0.72), (-112, 172, 10), (-70, 130, 7), lens=26, fstop=2.4)
    key(n,             (-88, 150, 4.2), (-62, 127, 4.0), lens=24, fstop=2.0)


def rocket(n):
    # 第二幕③：发射区 东侧高机位绕行
    for i in range(5):
        t = i / 4.0
        a = math.radians(-30 + 86 * t)
        r = 132 - 10 * t
        key(1 + int((n - 1) * t), (122 + r * math.cos(a), 65 + r * math.sin(a), 46 + 26 * t), (122, 65, 122), lens=30, fstop=8.0)


def ringlab(n):
    # 第二幕④：居住环 + 实验舱 + 廊道 中景
    key(1, (122, 232, 88), (-22, 2, 40), lens=34, fstop=8.0)
    key(1 + int((n - 1) * 0.5), (84, 212, 76), (-26, 2, 40), lens=34, fstop=7.0)
    key(n, (40, 190, 62), (-30, 4, 38), lens=34, fstop=6.0)


def dive(n):
    # 第三幕：高空俯冲到场地
    key(1, (198, 238, 222), (-10, 6, 28), lens=26, fstop=11.0)
    key(1 + int((n - 1) * 0.55), (156, 190, 132), (-12, 6, 30), lens=28, fstop=9.0)
    key(n, (120, 150, 68), (-14, 6, 32), lens=30, fstop=8.0)


def ghinside(n):
    # 第三幕：温室内沿 0° 过道走入
    key(1, (-37, 130, 5.6), (-84, 130, 4.6), lens=20, fstop=2.8)
    key(1 + int((n - 1) * 0.5), (-56, 130, 5.3), (-100, 130, 4.4), lens=20, fstop=2.2)
    key(n, (-74, 130, 5.0), (-112, 130, 4.2), lens=20, fstop=2.0)


def isru(n):
    # 第三幕：ISRU 与火星车横移
    key(1, (26, -176, 12), (52, -92, 16), lens=38, fstop=4.0)
    key(1 + int((n - 1) * 0.5), (70, -176, 12.5), (70, -104, 13), lens=38, fstop=4.0)
    key(n, (116, -170, 11), (92, -118, 9), lens=38, fstop=4.0)


def weather(n):
    # 第三幕：气象站（百叶箱 / 三杯风速计）与温室同框 环绕
    for i in range(5):
        t = i / 4.0
        a = math.radians(294 - 48 * t)
        r = 62 - 8 * t
        key(1 + int((n - 1) * t), (-98 + r * math.cos(a), 62 + r * math.sin(a), 30 + 14 * t), (-98, 62, 26), lens=35, fstop=4.0)


def tunnel(n):
    # 第三幕：廊道 / 轮毂 / 人物 低机位环绕
    for i in range(5):
        t = i / 4.0
        a = math.radians(150 + 52 * t)
        r = 76 - 6 * t
        key(1 + int((n - 1) * t), (-37.5 + r * math.cos(a), 0 + r * math.sin(a), 9 + 8 * t), (-37.5, 0, 12 + 4 * t), lens=30, fstop=4.0)


def rocket2(n):
    # 第三幕：发射区升降
    key(1, (172, -12, 28), (122, 65, 96), lens=30, fstop=5.6)
    key(1 + int((n - 1) * 0.5), (192, 70, 112), (122, 65, 128), lens=30, fstop=6.0)
    key(n, (202, 140, 172), (122, 65, 148), lens=30, fstop=7.0)


def pano(n):
    # 第三幕：东南高位拉远收束
    key(1, (66, -168, 96), (-10, 8, 30), lens=30, fstop=8.0)
    key(n, (224, -258, 198), (-10, 8, 26), lens=30, fstop=11.0)


def solar(n):
    # 第三幕 光伏翼阵：沿电池板正面自西向东横移（南侧外视角，避开板阵背面）
    key(1, (-132, -178, 36), (-92, -106, 34), lens=30, fstop=6.0)
    key(1 + int((n - 1) * 0.5), (-84, -170, 32), (-52, -106, 33), lens=30, fstop=6.0)
    key(n, (-32, -160, 29), (-6, -108, 30), lens=30, fstop=6.0)


def dish(n):
    # 第三幕 抛物面天线：自西北高位绕行到正西并升高，全景看清 Ø120 反射面 / 三脚馈源 / 塔架
    for i in range(5):
        t = i / 4.0
        a = math.radians(148 + 58 * t)
        r = 138 - 16 * t
        key(1 + int((n - 1) * t), (59 + r * math.cos(a), 100 + r * math.sin(a), 104 + 46 * t), (59, 100, 116 + 12 * t), lens=34, fstop=8.0)


SHOTS = [
    ("orbit360", orbit360, 648),
    ("ringlab", ringlab, 382),
    ("yoke", yoke, 373),
    ("ghpush", ghpush, 443),
    ("rocket", rocket, 156),
    ("dive", dive, 86),
    ("isru", isru, 290),
    ("ghinside", ghinside, 264),
    ("solar", solar, 64),
    ("weather", weather, 88),
    ("dish", dish, 154),
    ("pano", pano, 164),
    ("rocket2", rocket2, 266),
]

for name, fn, n in SHOTS:
    if ONLY and name not in ONLY.split(","):
        continue
    cam.animation_data_clear(); cd.animation_data_clear()
    fn(n); smooth()
    if PREVIEW:
        os.makedirs(os.path.join(OUT, "prev"), exist_ok=True)
        sc.render.resolution_x, sc.render.resolution_y = 640, 360
        for f in (1, n // 2, n):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, "prev", f"{name}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        sc.render.resolution_x, sc.render.resolution_y = W, H
        print("[film2] 预览", name)
    else:
        d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
        # ── 断点续渲：清掉可能的半截 PNG，从最后一帧的下一帧接着渲 ──
        done = 0
        for k in range(1, n + 1):
            fp = os.path.join(d, f"f_{k:04d}.png")
            if os.path.exists(fp) and os.path.getsize(fp) > 80000:
                done = k
            else:
                break
        for k in range(done + 1, n + 1):
            fp = os.path.join(d, f"f_{k:04d}.png")
            if os.path.exists(fp): os.remove(fp)
        if done >= n:
            print("[film2] 跳过(已完成)", name, n); continue
        sc.frame_start, sc.frame_end = done + 1, n
        sc.render.filepath = os.path.join(d, "f_")
        print("[film2] 渲染", name, f"{done+1}..{n} / {n}")
        bpy.ops.render.render(animation=True)
print("[film2] DONE")
