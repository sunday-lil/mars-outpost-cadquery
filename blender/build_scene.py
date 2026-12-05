# -*- coding: utf-8 -*-
"""Blender 一键入口：一条命令跑完整套高模流水线。

用法（在项目根目录）：

    blender -b -P blender/build_scene.py                 # 全流程：模型 → 终态 blend → 定片
    blender -b -P blender/build_scene.py -- --only shots # 只重出定片（复用已有 blend）
    blender -b -P blender/build_scene.py -- --stage 7    # 从第 7 步开始

流程（每步都是原独立脚本，这里按顺序在同一个 Blender 进程里执行）：

    1  v3_stage1        导入 GLB → 统一单位 u=3.125 → 地形场平 → 布局体检
    2  v3_stage3        环体舷窗真挖孔 + 三点布光
    3  v3_stage5        材质真实化 + 其余设施细节 + 尘暴体积光
    4  v3_stage6        地形风蚀 + 舷窗内景 + 人物比例尺
    5  v3_stage7        车辙 + 手写火星天空 + 走姿人物
    6  v3_stage8        辙带接门口 + 集合分组
    7  truss_build      桁架体系（轭环/滚轮/辐条桁架/发射塔）
    8  ref_import       资料模块吸收（温室穹顶 / ISRU / 低温管路）
    9  detail_pass2     温室水培架 + ISRU 辅助系统
    10 structure_fix    静态轭环 + 回转支承 + 光伏 A 形架
    11 hub_pedestal     轮毂承台
    12 crops_build2     程序化叶菜 + 滴灌 + 托架
    13 fix_round5       第五轮缺陷定点修复
    14 qa3              质检 + 导出 mars_outpost_v3.glb
    14 shots_*          出图（v3 三视 / v4 四图 / 温室内景）
"""

import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ── 参数区（改这里）──
STAGES = [
    ("v3_stage1", "导入 + 单位统一 + 地形场平"),
    ("v3_stage3", "舷窗真挖孔 + 三点布光"),
    ("v3_stage5", "材质 + 设施细节 + 体积光"),
    ("v3_stage6", "地形风蚀 + 舷窗内景 + 人物"),
    ("v3_stage7", "车辙 + 火星天空 + 走姿人物"),
    ("v3_stage8", "辙带接门口 + 集合分组"),
    ("truss_build", "桁架体系"),
    ("ref_import", "资料模块吸收（温室/ISRU/管路）"),
    ("detail_pass2", "水培架 + ISRU 辅助"),
    ("structure_fix", "轭环 + 回转支承 + 光伏架"),
    ("hub_pedestal", "轮毂承台"),
    ("crops_build2", "程序化叶菜 + 滴灌"),
    ("fix_round5", "缺陷定点修复"),
    ("qa3", "质检 + 导出最终 GLB"),
]
SHOT_SCRIPTS = ["shots_v3c.py", "shots_v4.py", "shots_dome2.py"]
FINAL_BLEND = os.path.join(HERE, "habitat_final.blend")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY_SHOTS = "--only-shots" in argv or "--only" in argv and "shots" in argv
FROM = 1
if "--stage" in argv:
    FROM = int(argv[argv.index("--stage") + 1])


def run_stage(name):
    path = os.path.join(HERE, name + ".py")
    if not os.path.exists(path):
        print(f"[build] 跳过缺失的阶段脚本: {name}")
        return False
    print(f"\n[build] ▶ {name}")
    # 阶段脚本默认对当前 bpy 场景操作；用 runpy 在同一进程执行
    runpy.run_path(path, run_name="__main__")
    return True


def main():
    print(f"[build] 项目根: {ROOT}")
    print(f"[build] Blender: {sys.version.split()[0]}")
    if not ONLY_SHOTS:
        for i, (name, desc) in enumerate(STAGES, start=1):
            if i < FROM:
                continue
            print(f"[build] {i}/{len(STAGES)} {desc}")
            run_stage(name)

    import bpy
    # 出图前确保打开终态文件
    if os.path.exists(FINAL_BLEND):
        bpy.ops.wm.open_mainfile(filepath=FINAL_BLEND)
    for s in SHOT_SCRIPTS:
        p = os.path.join(HERE, s)
        if os.path.exists(p):
            print(f"[build] ▶ 出图 {s}")
            runpy.run_path(p, run_name="__main__")
    print("\n[build] 完成。定片在 exports/")


if __name__ == "__main__":
    main()
