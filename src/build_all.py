# -*- coding: utf-8 -*-
"""一键全流程：建模（CAD）→ 高模 + 质检 + 定片（Blender）。

一条命令出全部成果：

    python src/build_all.py                  # 全流程
    python src/build_all.py --skip-blender   # 只跑 CAD（模型 + 文档，约 40 s）
    python src/build_all.py --skip-cad       # 只跑 Blender（高模 + 定片）
    python src/build_all.py --only-shots     # 只重出定片（复用已有 blend）

为什么是两个进程：
    CadQuery 只装在项目 .venv（Python 3.12）里；Blender 5.3 自带 Python 3.13
    且没有 cadquery/OCP。所以本脚本负责"按顺序调用两个解释器"，把两步串成一条命令。
"""

import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
CAD = os.path.join(HERE, "mars_outpost.py")
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
SCENE = os.path.join(ROOT, "blender", "build_scene.py")


def run(title, cmd):
    print("\n" + "=" * 68)
    print(f"  {title}")
    print("=" * 68)
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT)
    dt = time.time() - t0
    status = "OK" if r.returncode == 0 else f"失败(exit {r.returncode})"
    print(f"  → {status}，用时 {dt:.1f}s")
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description="赤星前哨 一键构建")
    ap.add_argument("--skip-cad", action="store_true", help="跳过 CadQuery 建模")
    ap.add_argument("--skip-blender", action="store_true", help="跳过 Blender 高模与出图")
    ap.add_argument("--only-shots", action="store_true", help="只重出定片")
    ap.add_argument("--stage", type=int, default=1, help="Blender 从第几步开始（1-14）")
    args = ap.parse_args()

    for path, name in ((PY, ".venv Python"), (CAD, "src/mars_outpost.py"),
                       (BLENDER, "Blender"), (SCENE, "blender/build_scene.py")):
        if not os.path.exists(path):
            print(f"[错误] 找不到 {name}: {path}")
            return 2

    ok = True
    if args.only_shots:
        ok &= run("Blender 出图", [BLENDER, "-b", "-P", SCENE, "--", "--only-shots"])
    else:
        if not args.skip_cad:
            ok &= run("① CadQuery 建模 + 导出 + 文档",
                      [PY, CAD])
        if not args.skip_blender:
            ok &= run("② Blender 高模 + 质检 + 定片",
                      [BLENDER, "-b", "-P", SCENE, "--", "--stage", str(args.stage)])

    print("\n" + "=" * 68)
    print("  成果清单")
    print("=" * 68)
    for d, desc in (("exports", "模型 / 定片 / 动画 / QA 报告"),
                    ("docs", "README / 结构说明 / 参赛 Word"),
                    ("blender", "habitat_final.blend 终态工程")):
        p = os.path.join(ROOT, d)
        if os.path.isdir(p):
            print(f"  {d:10s} {desc}")
    print("\n全部完成" if ok else "\n有步骤失败，见上方日志")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
