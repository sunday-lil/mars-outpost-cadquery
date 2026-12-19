# -*- coding: utf-8 -*-
"""逐零件特写截图：用于人工挑刺。每件出 2 个角度（正视偏上一张、侧后一张）。
用法: blender -b -P blender/closeups.py -- [name ...]   （不给名字=全部）
输出: exports/qa/<序号>_<零件>_<a|b>.png  (960x600)
"""
import bpy, os, sys, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
QA = os.path.join(ROOT, "exports", "qa")
os.makedirs(QA, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 960, 600
sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = 0.6

# 中性棚拍光：主光 + 补光 + 轮廓
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        bpy.data.objects.remove(o, do_unlink=True)
def sun(rot, e, col=(1, 0.96, 0.9)):
    d = bpy.data.lights.new("S", 'SUN'); d.energy = e; d.angle = math.radians(6); d.color = col
    o = bpy.data.objects.new("S", d); bpy.context.collection.objects.link(o)
    o.rotation_euler = rot
sun((math.radians(52), 0, math.radians(35)), 4.0)
sun((math.radians(68), 0, math.radians(-120)), 1.8, (0.9, 0.94, 1.0))
sun((math.radians(115), 0, math.radians(200)), 1.5)
w = sc.world or bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.42, 0.40, 0.38, 1); bg.inputs[1].default_value = 0.9

cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd)
bpy.context.collection.objects.link(cam); sc.camera = cam
cd.lens = 50

def bbox(objs):
    mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
    for o in objs:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    return mn, mx

# 目标组：(文件名, [对象名...], 俯仰角, 方位角偏移)
GROUPS = [
    ("01_rover_all",   ["火星车体", "车轮", "机械臂", "车顶帆板", "相机镜片"], 22, 0),
    ("02_rov_arm",     ["机械臂"], 15, 0),
    ("03_rov_arm_b",   ["机械臂"], 30, 180),
    ("04_rover_body",  ["火星车体"], 12, 30),
    ("05_rover_wheel", ["车轮"], 6, -40),
    ("06_roof_panel",  ["车顶帆板"], 20, 90),
    ("07_rocket_all",  ["返回火箭", "推进器机身", "加速器喷管", "散热格栅", "发动机喷管", "着陆平台"], 8, 0),
    ("08_rocket_base", ["散热格栅", "加速器喷管", "发动机喷管", "着陆平台"], 4, 200),
    ("09_dish",        ["抛物面反射器", "天线馈源臂", "塔架"], 10, 20),
    ("10_dish_top",    ["抛物面反射器", "天线馈源臂"], 55, 0),
    ("11_tower",       ["塔架"], 8, 30),
    ("12_lab",         ["科研实验舱"], 12, 20),
    ("13_tunnel",      ["加压廊道"], 10, 60),
    ("14_ring_all",    ["居住穹顶", "穹顶肋", "观察舷窗", "轭环支承", "顶部信标"], 14, 25),
    ("15_support",     ["轭环支承"], 6, 200),
    ("16_greenhouse",  ["温室框架", "温室玻璃", "水培架", "叶菜"], 20, 200),
    ("17_gh_inside",   ["水培架", "叶菜"], 12, 180),
    ("18_isru",        ["ISRU 站", "低温管路"], 14, 300),
    ("19_pipes",       ["低温管路"], 28, 330),
    ("20_weather",     ["气象站"], 10, 200),
    ("21_solar",       ["太阳能板", "能源边框"], 18, 180),
    ("22_people",      ["比例尺人物"], 8, 0),
    ("23_tracks",      ["车辙"], 30, 0),
]
want = set(argv)
for name, names, pitch, az in GROUPS:
    if want and not any(w in name for w in want):
        continue
    objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects]
    if not objs:
        continue
    mn, mx = bbox(objs)
    c = (mn + mx) / 2; size = (mx - mn)
    R = max(size.length / 2, 2.0)
    dist = R / math.tan(math.radians(17)) * 1.05
    for tag, extra_az, p in (("a", 0, pitch), ("b", 150, pitch + 18)):
        a = math.radians(az + extra_az); e = math.radians(p)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        cam.location = c + d * dist
        cam.rotation_mode = 'QUATERNION'
        cam.rotation_quaternion = (-d).to_track_quat('-Z', 'Y')
        cd.clip_end = max(2000, dist * 4)
        sc.render.filepath = os.path.join(QA, f"{name}_{tag}.png")
        bpy.ops.render.render(write_still=True)
    print("QA", name, "ok")
print("QA_DONE")
