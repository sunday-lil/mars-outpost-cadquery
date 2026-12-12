import bpy, os, math
from mathutils import Vector

ROOT = r"C:/Users/dog51/Desktop/CD-CDITOR"
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "blender", "habitat_final.blend"))
sc = bpy.context.scene

# 清掉地形与叶菜，只留 CAD 结构，出干净的三视图工程图
for ob in list(bpy.data.objects):
    if ob.name in ("地形", "叶菜"):
        bpy.data.objects.remove(ob, do_unlink=True)

sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 24
sc.render.resolution_x, sc.render.resolution_y = 1400, 1400
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'

# 纯白背景 + 三点平光，接近工程图
w = sc.world or bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = 1.6

for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT':
        bpy.data.objects.remove(ob, do_unlink=True)
for rot, e in (((0, 0, 0), 3.0), ((math.radians(60), 0, math.radians(120)), 1.6)):
    ld = bpy.data.lights.new("L", 'SUN'); ld.energy = e; ld.angle = math.radians(8)
    lo = bpy.data.objects.new("L", ld); bpy.context.collection.objects.link(lo)
    lo.rotation_euler = rot

cd = bpy.data.cameras.new("Ortho"); cd.type = 'ORTHO'
cam = bpy.data.objects.new("Ortho", cd); bpy.context.collection.objects.link(cam)
sc.camera = cam

# 用模型实际包围盒定中心与画幅，避免空镜
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    for c in ob.bound_box:
        w = ob.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
CENTER = (mn + mx) / 2
SPAN = max(mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)
cd.ortho_scale = SPAN * 1.18
print("BBox", [round(v, 1) for v in mn], [round(v, 1) for v in mx])

views = {
    "front": (CENTER + Vector((0, 900, 0)), (math.radians(90), 0, math.radians(180))),
    "top":   (CENTER + Vector((0, 0, 900)),  (0, 0, 0)),
    "right": (CENTER + Vector((900, 0, 0)),  (math.radians(90), 0, math.radians(90))),
}
for name, (pos, rot) in views.items():
    cam.location = pos
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = rot
    sc.render.filepath = os.path.join(ROOT, "exports", f"view3_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("VIEW", name, "ok")
print("VIEWS_DONE")
