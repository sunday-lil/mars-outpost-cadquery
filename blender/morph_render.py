# -*- coding: utf-8 -*-
"""把 exports/morph/ring_*.glb 七个形变档位按同一机位渲染成静帧。
用法: blender -b -P blender/morph_render.py
输出: exports/morph/morph_frame_01..07.png (1920×1080)
"""
import bpy, os, math, glob
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MORPH = os.path.join(ROOT, "exports", "morph")
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "habitat_final.blend"))
sc = bpy.context.scene
KEEP = {"地形", "叶菜"}
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and ob.name not in KEEP:
        bpy.data.objects.remove(ob, do_unlink=True)
for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT':
        bpy.data.objects.remove(ob, do_unlink=True)

def kelvin(k):
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    return tuple(max(0, min(255, v)) / 255 for v in (r, g, b))

def sun(name, rot, energy, k):
    d = bpy.data.lights.new(name, 'SUN'); d.energy = energy; d.angle = math.radians(2.5)
    c = kelvin(k); d.color = (c[0], c[1], c[2])
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o); o.rotation_euler = rot

sun("Key", (math.radians(58), 0, math.radians(38)), 4.6, 5500)
sun("Fill", (math.radians(70), 0, math.radians(-105)), 1.9, 3200)
sun("Rim", (math.radians(118), 0, math.radians(205)), 2.4, 7000)

sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 16
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

cd = bpy.data.cameras.new("MorphCam"); cd.lens = 32; cd.sensor_width = 36
cam = bpy.data.objects.new("MorphCam", cd); bpy.context.collection.objects.link(cam)
cam.rotation_mode = 'QUATERNION'
pos = Vector((94, 196, 80)); tgt = Vector((-34, 10, 40))
cam.location = pos; cam.rotation_quaternion = (tgt - pos).to_track_quat('-Z', 'Y')
sc.camera = cam
for ob in bpy.data.objects:
    if ob.type == 'CAMERA' and ob is not cam:
        ob.hide_render = True

files = sorted(glob.glob(os.path.join(MORPH, "ring_*.glb")))
for i, f in enumerate(files, 1):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in new:
        o.data.transform(Matrix.Scale(0.625, 4)); o.data.update(); o.matrix_world = Matrix.Identity(4)
    sc.render.filepath = os.path.join(MORPH, f"morph_frame_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("MORPH_RENDER", i, os.path.basename(f), len(new), "meshes")
    for o in new + [o for o in bpy.data.objects if o not in before and o.type != 'MESH']:
        bpy.data.objects.remove(o, do_unlink=True)
print("MORPH_RENDER_DONE")
