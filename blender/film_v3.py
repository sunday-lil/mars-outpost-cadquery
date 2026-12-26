# -*- coding: utf-8 -*-
"""五幕演示片 3D 素材渲染 v3 —— 稳定、匀速、看得全的镜头语言。

v2 的问题与对策
  · "阴影缓冲满了"(r2.log 3142 次) → 光影闪烁：只让主光 5500K 投影，辅光/轮廓光不投影
  · 关键帧 Bezier 导致速度不匀、关节处顿挫 → 相机位置/朝向改为逐帧解析烘焙（smootherstep 插值）
  · 景深把主体边缘糊掉 → 全部关闭 DOF，f/11 级全景深
  · 采样 10 太低噪点闪 → 24 采样
  · "总贴在物品上" → 所有机位拉远，每个镜头都让主体完整入画（尤其火箭：从垫到尖全高）
用法: blender -b -P blender/film_v3.py -- [--preview] [--only a,b]
输出: exports/film3/<name>/f_%04d.png
"""
import bpy, os, sys, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "exports", "film3")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in argv
ONLY = argv[argv.index("--only") + 1] if "--only" in argv else None

W, H, FPS, SAMPLES = 1920, 1080, 24, 24
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = SAMPLES
# 阴影池：默认 512 → 直接拉到枚举最大值 '2048'（旧版在温室玻璃满屏时 tile 需求 2086~2497 > 2048 页，
# 溢出导致阴影逐帧缺失/出现 = 闪烁）。同时着色器光源只保留主光投影。
for attr, val in (("shadow_pool_size", '2048'), ("shadow_ray_count", 1), ("shadow_step_count", 8), ("use_shadows", True)):
    try:
        setattr(sc.eevee, attr, val)
    except Exception as e:
        print("[film3] eevee attr skipped", attr, e)
# 透明玻璃不该投影；菜叶 18668 面在棚内视角会吃掉大量阴影页，关掉其投影（棚内柔光不受影响）
for _nm in ("温室玻璃", "叶菜"):
    _ob = bpy.data.objects.get(_nm)
    if _ob is not None:
        _ob.visible_shadow = False
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = 0.15

# ── 火星暮色三点布光：主光 5500K（唯一投影）/ 辅光 3200K / 轮廓光 7000K ──
for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT':
        bpy.data.objects.remove(ob, do_unlink=True)

def kelvin(k):
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    m = max(c)
    return (c[0] / m, c[1] / m, c[2] / m)

def sun(name, rot, energy, k, shadow):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.angle = math.radians(2.2)
    d.color = kelvin(k); d.use_shadow = shadow
    try: d.shadow_maximum_resolution = 0.002
    except Exception: pass
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.rotation_euler = rot

sun("Key_5500K",  (math.radians(56), 0, math.radians(36)),   4.4, 5500, True)
sun("Fill_3200K", (math.radians(72), 0, math.radians(-108)), 1.7, 3200, False)
sun("Rim_7000K",  (math.radians(118), 0, math.radians(205)), 2.2, 7000, False)

# 世界：暮色渐变
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
for n in list(nt.nodes):
    if n.type in ('VALTORGB', 'TEX_COORD', 'SEPXYZ'):
        nt.nodes.remove(n)
coord = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.44; ramp.color_ramp.elements[0].color = (0.82, 0.50, 0.32, 1)
ramp.color_ramp.elements[1].position = 0.66; ramp.color_ramp.elements[1].color = (0.16, 0.19, 0.30, 1)
nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.78

cd = bpy.data.cameras.new("Film3Cam"); cd.sensor_width = 36; cd.clip_start = 0.5; cd.clip_end = 5000
cd.dof.use_dof = False
cam = bpy.data.objects.new("Film3Cam", cd); bpy.context.collection.objects.link(cam)
cam.rotation_mode = 'QUATERNION'
sc.camera = cam
for ob in bpy.data.objects:
    if ob.type == 'CAMERA' and ob is not cam:
        ob.hide_render = True

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)          # smootherstep：首尾速度为 0

def lerp(a, b, t):
    return a + (b - a) * t

def V(x, y, z): return Vector((x, y, z))

class Shot:
    """一条镜头：paths=[(t, pos, tgt, lens)]，逐帧按 smootherstep 分段插值并烘焙。"""
    def __init__(self, n, keys, orbit=None):
        self.n = n; self.keys = keys; self.orbit = orbit

    def sample(self, f):
        t = (f - 1) / max(1, self.n - 1)
        if self.orbit:
            az, r, z, tz, lens = self.orbit(t)
            a = math.radians(az)
            return V(-37.5 + r * math.cos(a), r * math.sin(a), z), V(-37.5, 0, tz), lens
        ks = self.keys
        for i in range(len(ks) - 1):
            t0, p0, g0, l0 = ks[i]; t1, p1, g1, l1 = ks[i + 1]
            if t <= t1 or i == len(ks) - 2:
                u = ease((t - t0) / (t1 - t0))
                return V(*p0).lerp(V(*p1), u), V(*g0).lerp(V(*g1), u), lerp(l0, l1, u)

    def bake(self):
        prevq = None
        for f in range(1, self.n + 1):
            pos, tgt, lens = self.sample(f)
            cd.lens = lens
            cam.location = pos
            q = (tgt - pos).to_track_quat('-Z', 'Y')
            if prevq is not None and q.dot(prevq) < 0:
                q.negate()
            prevq = q.copy()
            cam.rotation_quaternion = q
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            if f == 1 or f == self.n or f % 2 == 0:
                cd.keyframe_insert("lens", frame=f)
        for idb in (cam, cd):
            ad = getattr(idb, "animation_data", None)
            if not ad or not ad.action: continue
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = 'LINEAR'

# ══════════════════════ 镜头表 ══════════════════════
def S_orbit360(n):
    # 第 1 幕：全站 360° 环绕。绕到东北火箭方位（环的方位约 22°）时半径自动收近到 126 m，
    # 让视线从火箭以内出发，不会被箭体挡住。
    def orbit(t):
        az = 205 - 360 * t
        d = abs(((az - 22 + 180) % 360) - 180)
        r = 256 - 130 * math.exp(-(d / 25.0) ** 2) if d < 90 else 256
        return az, r, 116 + 6 * math.sin(math.radians(az)), 36, 30
    return Shot(n, None, orbit=orbit)

def S_ringlab(n):
    # 第 2 幕：居住环全景 —— 自西北高位缓缓移到正北高位，整只环居中，实验舱/光伏/火箭环绕四周
    return Shot(n, [(0.0, (-132, 172, 80), (-34, 2, 42), 36), (1.0, (-40, 192, 90), (-34, 2, 42), 36)])

def S_yoke(n):
    # 第 2 幕：轭环 + 24 只滚轮 + 四座塔 —— 自正西偏南高位慢弧到西南，整环完整入画，前景无近物遮挡
    return Shot(n, [(0.0, (-168, 4, 36), (-37.5, 0, 45), 45), (1.0, (-140, -70, 50), (-37.5, 0, 45), 45)])

def S_ghpush(n):
    # 第 2 幕：测地线温室 —— 自西南向正西的慢弧推近，整座穹顶始终完整，最后落到棚内水培架（不贴叶）
    return Shot(n, [(0.0, (-186, 58, 48), (-70, 130, 19), 30), (0.58, (-156, 46, 36), (-70, 130, 16), 30),
                    (0.84, (-114, 104, 17), (-70, 130, 9), 26), (1.0, (-99, 161, 6.4), (-70, 130, 6.2), 22)])

def S_rocket(n):
    # 第 2 幕：返回火箭全貌 —— 东南东 370 m 外绕行，垫子到整流罩尖全部在画面内
    return Shot(n, [(0.0, (482, -106, 100), (122, 65, 128), 26), (1.0, (432, -172, 126), (122, 65, 133), 26)])

def S_dive(n):
    # 第 3 幕：高空俯冲 —— 从东南高空沿南侧缓缓降到全站俯瞰中景，前景无近物遮挡
    return Shot(n, [(0.0, (214, -168, 232), (-10, 12, 30), 26), (0.55, (126, -178, 164), (-10, 12, 30), 28), (1.0, (44, -190, 112), (-12, 12, 32), 30)])

def S_isru(n):
    # 第 3 幕：六轮火星车 + ISRU 制氧站 + 低温管路 —— 沿站前自西向东横移（经两轮预览定为低机位长焦）：
    # 车在左、制氧站在右、管路从脚下接出；相机低于车顶，不会拍到车顶板边角。
    return Shot(n, [(0.0, (26, -176, 12), (52, -92, 16), 38), (0.5, (70, -176, 12.5), (70, -104, 13), 38),
                    (1.0, (116, -170, 11), (92, -118, 9), 38)])

def S_ghinside(n):
    # 第 3 幕：温室内 —— 沿 0° 过道直行，两侧三层水培架
    return Shot(n, [(0.0, (-37, 130, 5.8), (-84, 130, 4.8), 20), (0.5, (-56, 130, 5.5), (-100, 130, 4.5), 20),
                    (1.0, (-74, 130, 5.2), (-112, 130, 4.2), 20)])

def S_solar(n):
    # 第 3 幕：光伏翼阵全貌 —— 东南高位广角，整排蓝片金框电池板 + 气象站/温室环境
    return Shot(n, [(0.0, (56, -226, 60), (-45, -106, 28), 27), (1.0, (30, -208, 52), (-45, -106, 28), 27)])

def S_weather(n):
    # 第 3 幕：气象站全貌 —— 西侧绕行，50 m 高主桅从风速计到格构脚全部入画
    return Shot(n, [(0.0, (-170, 102, 36), (-98, 62, 25), 28), (1.0, (-164, 30, 46), (-98, 62, 25), 28)])

def S_dish(n):
    # 第 3 幕：深空通信天线全貌 —— 自西北高位绕到西南，塔脚→桁架→法兰立柱→大碟→馈源全程完整入画
    return Shot(n, [(0.0, (-112, 165, 98), (59, 100, 74), 22), (0.5, (-128, 78, 94), (59, 100, 74), 22),
                    (1.0, (-70, -9, 90), (59, 100, 74), 22)])

def S_pano(n):
    # 第 3 幕：舱外远景 —— 自中景拉向东南高空
    return Shot(n, [(0.0, (66, -168, 96), (-10, 8, 30), 30), (1.0, (228, -262, 202), (-10, 8, 26), 30)])

def S_rocket2(n):
    # 第 3 幕结尾：火箭全高升降 —— 自东南低位绕到正南高位，全程从垫到尖完整
    return Shot(n, [(0.0, (474, -60, 62), (122, 65, 128), 26), (0.5, (458, -128, 108), (122, 65, 131), 26),
                    (1.0, (432, -196, 154), (122, 65, 134), 26)])

SHOTS = [
    ("orbit360", S_orbit360, 648),
    ("ringlab", S_ringlab, 382),
    ("yoke", S_yoke, 373),
    ("ghpush", S_ghpush, 443),
    ("rocket", S_rocket, 156),
    ("dive", S_dive, 86),
    ("isru", S_isru, 287),
    ("ghinside", S_ghinside, 263),
    ("solar", S_solar, 62),
    ("weather", S_weather, 86),
    ("dish", S_dish, 152),
    ("pano", S_pano, 159),
    ("rocket2", S_rocket2, 214),
]

for name, ctor, n in SHOTS:
    if ONLY and name not in ONLY.split(","):
        continue
    cam.animation_data_clear(); cd.animation_data_clear()
    shot = ctor(n); shot.bake()
    if PREVIEW:
        os.makedirs(os.path.join(OUT, "prev"), exist_ok=True)
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.eevee.taa_render_samples = 12
        for f in (1, n // 2, n):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, "prev", f"{name}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.eevee.taa_render_samples = SAMPLES
        print("[film3] 预览", name, flush=True)
    else:
        d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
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
            print("[film3] 跳过(已完成)", name, n, flush=True); continue
        sc.frame_start, sc.frame_end = done + 1, n
        sc.render.filepath = os.path.join(d, "f_")
        print("[film3] 渲染", name, f"{done+1}..{n} / {n}", flush=True)
        bpy.ops.render.render(animation=True)
print("[film3] DONE", flush=True)
