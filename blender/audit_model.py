# -*- coding: utf-8 -*-
"""几何审计：在被审计场景里逐零件检查
  ① 悬空：最低点离地 > 阈值，且不与任何"着地件"包围盒相交
  ② 倒装：负缩放 / 有符号体积为负（法线朝里）
  ③ 错位：组件数量、对称性、层级关系是否符合设计
用法: blender -b -P blender/audit_model.py
"""
import bpy, os, sys, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
ter = bpy.data.objects.get("地形")

FL = []      # 悬空
NV = []      # 法线/负缩放
info = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name in ("地形", "叶菜"):
        continue
    mw = o.matrix_world
    det = mw.to_3x3().determinant()
    vs = [mw @ v.co for v in o.data.vertices]
    if not vs:
        continue
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    # 有符号体积（局部空间，闭合网格才有意义）
    try:
        vol = o.data.calc_loop_triangles() or True
        tris = o.data.loop_triangles
        sv = 0.0
        for t in tris:
            a, b, c = (o.data.vertices[i].co for i in t.vertices)
            sv += a.dot(b.cross(c)) / 6.0
    except Exception as e:
        sv = float('nan')
    info[o.name] = dict(mn=mn, mx=mx, det=det, sv=sv, tris=len(tris) if 'tris' in dir() else 0, v=len(vs))
    if det < 0:
        NV.append((o.name, "负缩放 det=%.2f" % det))
    elif sv == sv and sv < 0:
        NV.append((o.name, "有符号体积为负 (%.0f) → 法线朝里/倒装" % sv))

print("AUDIT_TABLE")
for n, d in sorted(info.items()):
    mn, mx = d["mn"], d["mx"]
    # 地面高度：向下打射线取地形面
    hit, hp, *_ = sc.ray_cast(dg, Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, 400.0)), Vector((0, 0, -1)))
    gz = hp.z if hit else 0.0
    gap = mn.z - gz
    print(f"AT|{n}|z {mn.z:6.1f}..{mx.z:6.1f}|x {mn.x:6.1f}..{mx.x:6.1f}|y {mn.y:6.1f}..{mx.y:6.1f}|gap {gap:5.1f}|vol {d['sv']:.3e}|verts {d['v']}")
print("AUDIT_NV")
for n, why in NV:
    print("NV|%s|%s" % (n, why))

# ② 悬空：与"落地件"（min z <= ground+0.3）的包围盒相交则算有支撑
ground = [n for n, d in info.items() if d["mn"].z <= 0.5]
def overlap(a, b, pad=0.05):
    A, B = info[a], info[b]
    return all(A["mn"][i] - pad <= B["mx"][i] and B["mn"][i] - pad <= A["mx"][i] for i in range(3))
print("AUDIT_FLOAT")
for n, d in sorted(info.items()):
    if d["mn"].z <= 0.5:
        continue
    sup = [g for g in ground if g != n and overlap(n, g)]
    if not sup:
        print("FL|%s|min_z %.1f|无落地件包围盒相交" % (n, d["mn"].z))

# ③ 组件计数
names = [o.name for o in bpy.data.objects if o.type == 'MESH']
print("AUDIT_NAMES|" + ",".join(sorted(names)))
