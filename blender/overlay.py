# -*- coding: utf-8 -*-
"""Blender 侧：只做两件 CAD 做不了的事 —— 地形 与 菜叶。

定位：模型本体（全部结构/设施/材质）已由 src/mars_outpost.py 直出高模 GLB，
本脚本把那份 GLB 导入，补上①地形（1200 m 高度场 + 撞击坑）②温室里的叶菜，
然后保存工程、出图/出动画。**不再做任何建模修正**（GLB 已是 Y-up 正立）。

用法：
    blender -b -P blender/overlay.py                  # 地形 + 菜叶 → 保存 blend + 出图
    blender -b -P blender/overlay.py -- --no-shots    # 只叠加，不出图
    blender -b -P blender/overlay.py -- --anim        # 叠加后出环绕动画（PNG 序列）

参数都在下面「参数区」。
"""

import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORTS = os.path.join(ROOT, "exports")
SRC_GLB = os.path.join(EXPORTS, "mars_outpost.glb")
OUT_BLEND = os.path.join(HERE, "habitat_final.blend")
FRAMES = os.path.join(EXPORTS, "anim_frames")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NO_SHOTS = "--no-shots" in argv
DO_ANIM = "--anim" in argv
SEED = 2027

# ── 参数区 ──
MODEL_SCALE = 0.625          # 模型 mm → 米（与 CAD 端 1 m = 1.6 mm 对应）
TERRAIN_SPAN = 1200.0        # 地形边长（米）
TERRAIN_SEG = 320            # 地形分段（320×320 ≈ 10 万顶点）
CRATER_COUNT = 54
CROP_DENSITY = 1.0           # 叶菜密度系数（1.0 = 满）
CROP_TIER_Z = (1.05, 3.60, 6.15)     # 三层托盘顶面高度（米；CAD 水培架 z=1.6/5.68/9.76 mm × 0.625）
CROP_CENTER = (-70.0, 130.0)         # 温室中心（米）
CROP_R_IN, CROP_R_OUT = 9.6, 34.6            # 种植带内外半径（米，对应 CAD 的 0.25R–0.92R）

rng = random.Random(SEED)


# ══════════════════════════════════════════════════════════════
#  一、导入 CAD 高模（GLB 已是 Y-up，导入即正立，无需旋转）
# ══════════════════════════════════════════════════════════════
def import_model():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    objs = [o for o in bpy.data.objects if o.type == 'MESH']
    # 模型是毫米建模，统一缩放到米
    for o in objs:
        o.data.transform(Matrix.Scale(MODEL_SCALE, 4))
        o.data.update()
        o.matrix_world = Matrix.Identity(4)
    print(f"[overlay] 导入 {len(objs)} 个网格，缩放 {MODEL_SCALE}")
    return objs


# ══════════════════════════════════════════════════════════════
#  二、地形（CAD 做不了：10 万顶点高度场 + 撞击坑）
# ══════════════════════════════════════════════════════════════
def build_terrain():
    from mathutils import noise                                # Blender 自带 Perlin
    craters = []
    for _ in range(CRATER_COUNT):
        r = rng.uniform(10, 95)
        craters.append((rng.uniform(-TERRAIN_SPAN / 3, TERRAIN_SPAN / 3),
                        rng.uniform(-TERRAIN_SPAN / 3, TERRAIN_SPAN / 3),
                        r, r * rng.uniform(0.04, 0.10)))

    def h(x, y):
        r = math.hypot(x, y)
        w = 0.0 if r <= 190.0 else (1.0 if r >= 300.0 else
                                    ((r - 190.0) / 110.0) ** 2 * (3 - 2 * (r - 190.0) / 110.0))
        z = (noise.noise(Vector((x / 320, y / 320, 0.5))) * 10.0
             + noise.noise(Vector((x / 96, y / 96, 3.3))) * 3.2
             + noise.noise(Vector((x / 24, y / 24, 8.7))) * 0.8)
        for (cx, cy, cr, dp) in craters:
            d = math.hypot(x - cx, y - cy)
            if d < cr * 2:
                t = d / cr
                if t < 1:
                    z -= dp * (1 - t * t)
                z += dp * 0.5 * math.exp(-((t - 1.05) ** 2) / 0.02)
        return z * w

    import bmesh
    bm = bmesh.new()
    step = TERRAIN_SPAN / TERRAIN_SEG
    grid = []
    for j in range(TERRAIN_SEG + 1):
        y = -TERRAIN_SPAN / 2 + j * step
        grid.append([bm.verts.new((-TERRAIN_SPAN / 2 + i * step, y,
                                   h(-TERRAIN_SPAN / 2 + i * step, y)))
                     for i in range(TERRAIN_SEG + 1)])
    for j in range(TERRAIN_SEG):
        for i in range(TERRAIN_SEG):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("TERRAIN")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("地形", me)
    bpy.context.collection.objects.link(ob)

    # 材质：坡度混合（尘/岩）+ 风蚀波纹
    mat = bpy.data.materials.new("地形材质")
    mat.use_nodes = True
    nt = mat.node_tree
    # 复用默认的 BSDF 与输出节点：
    #   use_nodes=True 时 Blender 已经建好一对 Principled + Output，
    #   如果这里再 new 一套，场景会连到两个输出，渲染仍走默认白材质（实测踩过）。
    # 地形配色的取值：平地细尘 (0.42,0.20,0.10) ↔ 陡坡裸岩 (0.14,0.07,0.05)，
    #   噪声叠加强度 0.10，避免整片过曝。
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(sep.outputs["Z"], inv.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.10
    ramp.color_ramp.elements[1].position = 0.45
    nt.links.new(inv.outputs["Value"], ramp.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs["Color1"].default_value = (0.42, 0.20, 0.10, 1)
    mix.inputs["Color2"].default_value = (0.14, 0.07, 0.05, 1)
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.45
    nz.inputs["Detail"].default_value = 12.0
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    mix2 = nt.nodes.new("ShaderNodeMixRGB")
    mix2.blend_type = 'OVERLAY'
    mix2.inputs["Fac"].default_value = 0.10
    nt.links.new(mix.outputs["Color"], mix2.inputs["Color1"])
    nt.links.new(nz.outputs["Color"], mix2.inputs["Color2"])
    nt.links.new(mix2.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.96
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    me.materials.append(mat)
    print(f"[overlay] 地形 {TERRAIN_SPAN:.0f} m / {TERRAIN_SEG}² 段 / {CRATER_COUNT} 个坑")
    return ob


# ══════════════════════════════════════════════════════════════
#  三、温室叶菜（CAD 做不动：上千株程序化植株）
# ══════════════════════════════════════════════════════════════
def build_crops():
    import bmesh

    def leaf(bm, base, yaw, tilt, L, W, droop):
        d = Vector((math.cos(yaw), math.sin(yaw), 0.0))
        side = Vector((-d.y, d.x, 0.0))
        rows = []
        for i in range(5):
            t = i / 4
            spine = (base + d * (L * t * math.cos(tilt))
                     + Vector((0, 0, 1)) * (L * t * math.sin(tilt) - droop * t * t))
            w = W * math.sin(math.pi * min(1.0, t * 0.85 + 0.12)) ** 0.7
            rows.append((spine - side * w, spine + side * w))
        for i in range(4):
            a1, a2 = rows[i]
            b1, b2 = rows[i + 1]
            bm.faces.new([bm.verts.new(a1), bm.verts.new(a2),
                          bm.verts.new(b2), bm.verts.new(b1)])

    bm = bmesh.new()
    cx, cy = CROP_CENTER
    n_plant = 0
    for band in range(6):
        th = 60.0 * band + 30.0
        d = Vector((math.cos(math.radians(th)), math.sin(math.radians(th)), 0))
        side = Vector((-d.y, d.x, 0))
        for tier_z in CROP_TIER_Z:
            r0, r1 = CROP_R_IN, CROP_R_OUT
            n = int((r1 - r0) / 1.6 * CROP_DENSITY)
            for i in range(n):
                rr = r0 + (r1 - r0) * (i + 0.5) / n
                for row in (-1, 0, 1):
                    if row and rng.random() < 0.25:
                        continue
                    base = (Vector((cx, cy, tier_z)) + d * rr
                            + side * (row * 1.1) + Vector((rng.uniform(-.12, .12),
                                                           rng.uniform(-.12, .12), 0)))
                    n_leaf = rng.randint(6, 8)
                    yaw0 = rng.uniform(0, math.tau)
                    for k in range(n_leaf):
                        leaf(bm, base, yaw0 + k * math.tau / n_leaf + rng.uniform(-.1, .1),
                             math.radians(rng.uniform(30, 55)),
                             rng.uniform(0.8, 1.15), rng.uniform(0.13, 0.19),
                             rng.uniform(0.15, 0.4))
                    n_plant += 1
    me = bpy.data.meshes.new("叶菜")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("叶菜", me)
    bpy.context.collection.objects.link(ob)

    mat = bpy.data.materials.new("叶菜材质")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.16, 0.36, 0.09, 1)
    b.inputs["Roughness"].default_value = 0.65
    me.materials.append(mat)
    print(f"[overlay] 叶菜 {n_plant} 株 / {len(me.polygons)} 面")
    return ob


# ══════════════════════════════════════════════════════════════
#  四、相机 / 出图 / 动画
# ══════════════════════════════════════════════════════════════
def setup_camera():
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = 32
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = -1.15
    if sc.world is None:
        sc.world = bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.34, 0.24, 1)
    bg.inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("Sun", 'SUN')
    sd.energy = 4.0
    sd.angle = math.radians(1.5)
    sun = bpy.data.objects.new("Sun", sd)
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), 0, math.radians(40))
    cd = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    cd.lens = 45
    target = Vector((0, 0, 25))
    cam.location = Vector((-260, -300, 170))
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (target - cam.location).to_track_quat('-Z', 'Y')
    return cam


def shoot(name, path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[overlay] 出图 {name} → {path}")


def animate(cam):
    """8 秒环绕（240 帧）：相机绕场景中心转一圈，导出 PNG 序列"""
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, 240, 30
    pivot = bpy.data.objects.new("Pivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = (0, 0, 25)
    pivot.rotation_mode = 'XYZ'
    pivot.keyframe_insert("rotation_euler", index=2, frame=1)
    pivot.rotation_euler = (0, 0, math.radians(360))
    pivot.keyframe_insert("rotation_euler", index=2, frame=241)
    cam.parent = pivot
    for c in list(cam.constraints):
        cam.constraints.remove(c)
    trk = cam.constraints.new('TRACK_TO')
    trk.target = pivot
    trk.track_axis = 'TRACK_NEGATIVE_Z'
    trk.up_axis = 'UP_Y'
    sc.render.filepath = os.path.join(FRAMES, "frame_")
    bpy.ops.render.render(animation=True)
    print(f"[overlay] 动画帧 → {FRAMES}")


def main():
    print("[overlay] 导入 CAD 高模 …")
    import_model()
    build_terrain()
    build_crops()
    cam = setup_camera()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[overlay] 工程已保存 {OUT_BLEND}")
    if not NO_SHOTS:
        shoot("overview", os.path.join(EXPORTS, "final_overview.png"))
    if DO_ANIM:
        os.makedirs(FRAMES, exist_ok=True)
        animate(cam)


if __name__ == "__main__":
    main()
