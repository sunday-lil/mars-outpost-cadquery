# -*- coding: utf-8 -*-
"""电影镜头渲染：用真实三维运镜（不是图片推拉）出演示片素材。

用法：
    blender -b -P blender/film.py                 # 渲全部镜头
    blender -b -P blender/film.py -- --shot 2     # 只渲第 2 个镜头

输出：exports/film/shot{1..5}/ 下的 PNG 序列（1600×900 / 24 fps）
"""

import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BLEND = os.path.join(HERE, "habitat_final.blend")
OUT = os.path.join(ROOT, "exports", "film")

W, H = 1600, 900
FPS = 24
SAMPLES = 16
LENS = 40

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = None
if "--shot" in argv:
    ONLY = int(argv[argv.index("--shot") + 1])
PREVIEW = "--preview" in argv          # 只渲首/中/尾三帧，校验机位


# ══════════════════════════════════════════════════════════════
#  相机工具
# ══════════════════════════════════════════════════════════════
def make_camera(name="FilmCam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = LENS
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(cam)
    cam.rotation_mode = 'QUATERNION'
    return cam


def aim(cam, pos, target):
    cam.location = Vector(pos)
    cam.rotation_quaternion = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y')


def key(cam, frame, pos, target, focus=None, fstop=None):
    aim(cam, pos, target)
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_quaternion", frame=frame)
    if fstop is not None:
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.keyframe_insert("aperture_fstop", frame=frame)
    if focus is not None:
        cam.data.dof.focus_distance = (Vector(focus) - Vector(pos)).length
        cam.data.dof.keyframe_insert("focus_distance", frame=frame)


def smooth_all():
    """把关键帧插值改成贝塞尔 + 自动手柄，得到电影级缓入缓出。"""
    for ob in (bpy.context.scene.camera,):
        if ob is None or ob.animation_data is None:
            continue
        for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
    cam = bpy.context.scene.camera
    if cam and cam.data.animation_data:
        for fc in cam.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'


# ══════════════════════════════════════════════════════════════
#  五个镜头（坐标单位：米；居住环中心约 (-37.5, 0, 55)）
# ══════════════════════════════════════════════════════════════
RING_C = (-37.5, 0.0, 55.0)
GH_C = (-70.0, 130.0, 12.0)
ISRU_C = (80.0, -120.0, 8.0)


def shot1(cam):
    """开场：低空从西北角切入，掠过温室侧翼向基地推进（7 s）"""
    key(cam, 1, (-300, 150, 52), (-120, 60, 30), fstop=5.0)
    key(cam, 84, (-212, 104, 36), (-70, 30, 44), fstop=4.0)
    key(cam, 168, (-140, 74, 27), (-45, 5, 52), fstop=3.2)


def shot2(cam):
    """环绕居住环：北侧高位绕行，轭环 / 滚轮 / 舷窗依次入画（7 s）"""
    r0, r1 = 148, 118
    a0, a1 = math.radians(158), math.radians(52)
    n = 168
    for i in range(5):
        t = i / 4
        a = a0 + (a1 - a0) * t
        r = r0 + (r1 - r0) * t
        z = 26 + 30 * t
        key(cam, 1 + int(n * t),
            (RING_C[0] + r * math.cos(a), RING_C[1] + r * math.sin(a), z),
            RING_C, fstop=2.8)


def shot3(cam):
    """贴地横移：从温室与塔架之间滑过，环体在头顶展开（6 s）"""
    key(cam, 1, (-168, 42, 17), (-40, 10, 46), fstop=3.4)
    key(cam, 72, (-92, 74, 19), (-30, 6, 50), fstop=3.0)
    key(cam, 144, (-4, 88, 23), RING_C, fstop=3.4)


def shot4(cam):
    """温室：从外推近，穿过玻璃进棚内，最后掠过水培架（7 s）"""
    key(cam, 1, (-206, 268, 40), GH_C, fstop=5.0)
    key(cam, 84, (-128, 196, 20), GH_C, fstop=3.2)
    key(cam, 168, (-88, 152, 6.0), (-70, 130, 3.2), fstop=2.0)


def shot5(cam):
    """收尾：升高后撤，仰望环体与塔架同框，再拉到全站（7 s）"""
    key(cam, 1, (18, 132, 46), (-34, 10, 40), fstop=4.0)
    key(cam, 84, (96, 214, 78), (-24, 8, 30), fstop=4.5)
    key(cam, 168, (196, 320, 142), (-6, 6, 20), fstop=5.6)


def shot6(cam):
    """发射区：贴地仰拍火箭底部与塔架（5 s）"""
    key(cam, 1, (150, 20, 6), (128, 92, 34), fstop=3.2)
    key(cam, 60, (146, 34, 9), (128, 92, 60), fstop=3.0)
    key(cam, 120, (140, 58, 16), (128, 92, 96), fstop=3.6)


def shot7(cam):
    """黄昏收束：逆光掠过居住环，进入片尾（6 s）"""
    key(cam, 1, (-120, -140, 30), RING_C, fstop=4.0)
    key(cam, 72, (-40, -128, 40), RING_C, fstop=3.4)
    key(cam, 144, (40, -110, 58), (RING_C[0] + 10, RING_C[1], RING_C[2] + 4), fstop=4.6)


SHOTS = {1: (shot1, 168), 2: (shot2, 168), 3: (shot3, 144),
         4: (shot4, 168), 5: (shot5, 168), 6: (shot6, 120), 7: (shot7, 144)}


# ══════════════════════════════════════════════════════════════
#  大气与天空（原来世界只是一块纯色，导致画面"平"）
# ══════════════════════════════════════════════════════════════
def setup_atmosphere():
    """火星天空：低太阳高度 + 粉尘散射，给出地平线渐变与暖色逆光。"""
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')

    # 火星天空：垂直渐变（地平线橙棕 → 高空灰蓝），比物理天空更接近火星照片
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (0.72, 0.50, 0.36, 1)   # 地平线：扬起尘土
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.30, 0.30, 0.36, 1)   # 高空：偏灰蓝
    nt.links.new(coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.55

    # 与天空同向的太阳灯，让影子方向一致
    for ob in list(bpy.data.objects):
        if ob.type == 'LIGHT' and ob.data.type == 'SUN':
            ob.rotation_euler = (math.radians(76), 0, math.radians(150))
            ob.data.energy = 6.5
            ob.data.angle = math.radians(1.2)
            ob.data.color = (1.0, 0.92, 0.84)
            break
    print("[film] 大气已设置：低太阳 + 粉尘散射")


# ══════════════════════════════════════════════════════════════
#  渲染
# ══════════════════════════════════════════════════════════════
def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = SAMPLES
    if PREVIEW:
        sc.render.resolution_x, sc.render.resolution_y = 640, 360
        sc.eevee.taa_render_samples = 8
    else:
        sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.use_persistent_data = True

    setup_atmosphere()
    cam = make_camera()
    for ob in bpy.data.objects:
        if ob.type == 'CAMERA' and ob is not cam:
            ob.hide_render = True

    targets = [ONLY] if ONLY else sorted(SHOTS)
    for idx in targets:
        fn, frames = SHOTS[idx]
        # 清掉上一镜头的动画
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        sc.camera = cam
        fn(cam)
        smooth_all()
        sc.frame_start, sc.frame_end = 1, frames
        if PREVIEW:
            d = os.path.join(OUT, "prev")
            os.makedirs(d, exist_ok=True)
            for f in (1, frames // 2, frames):
                sc.frame_set(f)
                sc.render.filepath = os.path.join(d, f"shot{idx}_{f:03d}.png")
                bpy.ops.render.render(write_still=True)
            print(f"[film] 预览镜头 {idx} 完成")
            continue
        d = os.path.join(OUT, f"shot{idx}")
        sc.render.filepath = os.path.join(d, "f_")
        print(f"[film] 渲染镜头 {idx}：{frames} 帧 → {d}")
        bpy.ops.render.render(animation=True)

    print("[film] 完成")


if __name__ == "__main__":
    main()
