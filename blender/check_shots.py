"""机位数值检查：每个镜头在首/中/尾三帧，统计主体入画率与遮挡率（不靠肉眼）。"""
import bpy, os, sys, runpy, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
sc = bpy.context.scene
sys.argv = [sys.argv[0]]
src = open(os.path.join(HERE, "film.py"), encoding="utf-8").read()
ns = {"__name__": "filmmod"}
exec(compile(src, "film.py", "exec"), ns)
ns["setup_atmosphere"]()
cam = ns["make_camera"](); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
SUBJ = {"环体": ["居住穹顶", "穹顶肋", "观察舷窗"], "支承": ["转环支承"], "温室": ["温室框架", "温室玻璃", "水培架", "叶菜"],
        "ISRU": ["ISRU 站"], "火星车": ["火星车体", "车轮"], "火箭": ["返回火箭", "发动机喷管"]}
pts = {}
for k, names in SUBJ.items():
    acc = []
    for n in names:
        o = bpy.data.objects.get(n)
        if not o: continue
        vs = list(o.data.vertices); random.Random(1).shuffle(vs)
        acc += [o.matrix_world @ v.co for v in vs[:400]]
    pts[k] = acc
dg = bpy.context.evaluated_depsgraph_get()
def look(pos, tgt):
    return (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y')
rows = []
for idx, (fn, frames) in sorted(ns["SHOTS"].items()):
    cam.animation_data_clear(); cam.data.animation_data_clear(); fn(cam); ns["smooth_all"]()
    for f in (1, frames // 2, frames):
        sc.frame_set(f)
        pos = cam.matrix_world.translation.copy()
        q = cam.matrix_world.to_quaternion(); inv = q.inverted()
        aspect = 16 / 9; tanh = (cam.data.sensor_width / 2) / cam.data.lens
        res = {}
        for k, P in pts.items():
            d = [inv @ (p - pos) for p in P]
            front = [v for v in d if v.z < -0.5]
            if len(front) < 20: res[k] = (0.0, 0.0); continue
            infr = []
            for v in front:
                x, y = -v.x / -v.z / tanh, -v.y / -v.z / tanh / aspect
                if abs(x) <= 1 and abs(y) <= 1: infr.append(v)
            if not infr: res[k] = (0.0, 0.0); continue
            vis = 0
            for v in infr[::max(1, len(infr) // 40)]:
                w = pos + (q @ v); dist = (w - pos).length
                hit, hp, *_ = sc.ray_cast(dg, pos, (w - pos).normalized(), distance=dist - 0.4)
                vis += 0 if hit else 1
            res[k] = (len(infr) / len(front), 1 - vis / len(infr[::max(1, len(infr) // 40)]))
        rows.append((idx, f, round(pos.x), round(pos.y), round(pos.z), res))
print("CHECK")
for idx, f, x, y, z, res in rows:
    s = "  ".join(f"{k}:{int(a*100)}%/挡{int(b*100)}%" for k, (a, b) in res.items() if a > 0.03)
    print(f"CHECK shot{idx} f{f:03d} cam({x},{y},{z})  {s}")
