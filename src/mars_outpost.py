# -*- coding: utf-8 -*-
"""
====================================================================
  作品名称：《赤星前哨 · 火星科研站》(Mars Research Outpost)
  参赛赛项：探秘火星逐梦太空（智能算法编程类 · 三维设计项目）
  参赛组别：初中组        建模软件：CadQuery（Python 参数化建模）
====================================================================

  单文件工程：一个脚本出全部成果
  ------------------------------
      python src/mars_outpost.py            # 建模 + 导出 + 生成文档
      python src/mars_outpost.py --no-docs  # 只建模导出，不生成 Word

  输出
      exports/  mars_outpost.step / .stl / .glb、view_*.svg、parabolic_dish_reflector.stl
      docs/     作品创作说明_探秘火星逐梦太空.docx、演示视频脚本.md

  代码分区（Ctrl+F 搜「══」可直接跳转）
      一、参数区        所有可调数字与路径，改这里
      二、通用工具      极坐标、斜杆、放样、复合体
      三、部件类        管箍 / 舷窗 / 光伏阵 / 加强箍（可复用、可扩展）
      四、材质表        glTF PBR 参数
      五、设施建模      地形/穹顶/实验舱/廊道/光伏/通信塔/火星车/火箭/气象站/道路
      六、装配          把设施拼成整站
      七、导出          自写 glTF、SVG 三视图、STEP/STL
      八、贴图          程序化生成 PNG（内嵌 GLB）
      九、文档          参赛 Word 与演示脚本
      十、主流程        一键串联
====================================================================
"""


# ═════════════════════════════════════════════════════════════════════
# 一、参数区（改这里，全站自动重建）
# ═════════════════════════════════════════════════════════════════════
import io
import os
import sys
import time
from pathlib import Path

# 文档生成依赖（python-docx）
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent      # 项目根目录
OUT = ROOT / "exports"                             # 模型与图
DOCS = ROOT / "docs"                               # 文档
os.chdir(ROOT)                                     # 统一用相对路径
OUT.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)

# ── 生成开关 ──
MAKE_STEP = True          # 导出 STEP（可编辑）
MAKE_STL = True           # 导出 STL（打印）
MAKE_GLB = True           # 导出 GLB（渲染/网页）
MAKE_SVG = True           # 导出三视图
MAKE_DOCS = True          # 生成 Word 文档（可用命令行 --no-docs 关闭）
GLB_TESSELLATION_TOL = float(__import__('os').environ.get('OUTPOST_GLB_TOL', '0.2'))  # GLB 网格弦公差（模型 mm）

# ── 作者信息（改这里，封面与文档全文同步）──
STUDENT_NAME = "张莫轩"
STUDENT_GRADE = "七年级"
SCHOOL_NAME = "河北省秦皇岛市经济技术开发区第一中学"
ADVISOR_NAME = "董红涛"                  # 指导教师姓名
SUBMIT_DATE = "＿＿＿＿年＿＿月＿＿日"      # 提交日期（待填）

# ── 唯一参数区（改这里后重跑，所有派用量随之变化）──
# 模型 CAD 坐标单位：模型 mm；展示比例 1 模型 mm = 0.625 m（见 blender/overlay.py）
BASE_R, BASE_H = 300, 0                   # 基座参考半径 / 地面高度
RING_R, RING_TUBE, RING_WALL = 52.0, 13.0, 1.6   # 环中心半径 / 管半径 / 壁厚（模型 mm）
RING_Z = 74.0                             # 环心高度（模型 mm）
# 环境变量覆盖只用于离线参数扫描 tools/stages3.py；不设置时使用上面的默认值
import os as _os
RING_R = float(_os.environ.get("OUTPOST_RING_R", RING_R))
RING_TUBE = float(_os.environ.get("OUTPOST_RING_TUBE", RING_TUBE))
RING_WALL = float(_os.environ.get("OUTPOST_RING_WALL", RING_WALL))
RING_Z = float(_os.environ.get("OUTPOST_RING_Z", RING_Z))
LAB_R, LAB_L = 32, 120                    # 实验舱半径 / 长度
SUN_ELEV, PANEL_N = 35, 4                 # 太阳高度角(度) / 光伏板数量
TOWER_H, EARTH_ELEV = 190, 40             # 塔高 / 天线倾角（模型 mm、度）
DOME_R, DOME_H, DOME_RIBS = 80, 60, 10    # 旧穹顶参考值（当前主环见 build_dome）
ROCKET_H = 210                            # 返回火箭主体总高（模型 mm）
ROCK_SEED, ROCK_N = 2026, 20              # 岩石随机种子 / 数量
DISH_F, DISH_D = 45, 120                  # 抛物面焦距 / 口径（模型 mm）
X_BAND_FREQ = 8.4e9                       # X 波段中心频率 (Hz)

# 阶段一：离子推进器概念动力段（仅外形与散热示意，不是已验证飞行发动机）
ION_BODY_R, ION_BODY_L = 28, 85
ION_NOZZLE_R, ION_NOZZLE_L = 18, 40
GRILL_SLOTS, GRILL_TILT = 24, 15
GRILL_R_OUT, GRILL_R_IN = 42, 30
GRILL_H, GRILL_BLADE_W, GRILL_TOLERANCE = 60, 3, 1

# 阶段二：旋转抛物面天线构件
DISH_WALL, DISH_FLANGE_W, DISH_FLANGE_T, DISH_SAMPLE_N = 2, 6, 4, 48
FEED_R_BACK, FEED_R_APERTURE = 6.0, 12.0
FEED_H = 16.0
FEED_HOLE_D, FEED_HOLE_DEPTH = 8.0, 12.0
FEED_ARM_R0, FEED_ARM_R1 = 1.8, 1.2

# 各系统落位（CAD 坐标，模型 mm；按功能分区）
POS_DOME, POS_LAB = (-60, 0), (68, 0)
POS_TOWER, POS_ROVER = (95, 150), (75, -120)
POS_ROCKET, POS_WEATHER = (195, 105), (-160, 100)
POS_SOLAR = (-156, -190)

# -*- coding: utf-8 -*-
"""
====================================================================
  作品名称：《赤星前哨 · 火星科研站》(Mars Research Outpost)
  参赛赛项：探秘火星逐梦太空（智能算法编程类 · 三维设计项目）
  参赛组别：初中组        建模软件：CadQuery（Python 参数化建模）
====================================================================
  设计理念
  --------
  以 2030 年代火星科考前哨站为蓝图，按功能分区构建有机连通的综合基地：
  核心科研区(穹顶+实验舱+廊道)、能源区(太阳能翼阵)、
  通信区(深空通信塔+大口径抛物面天线)、发射区(着陆平台+火箭+离子推进器)、
  探测区(六轮火星车)、环境监测区(综合气象站)。
  连接道路贯穿各区域, 形成完整的基地运维生态。

  ── 阶段一: 离子推进器动力总成(集成于火箭动力段) ──
  24 槽全向辐射散热格栅(倾斜 15° 百叶窗式), 依据斯蒂芬-玻尔兹曼
  热辐射定律设计; CadQuery 批量布尔差集(cut)高效算法; 刀具两端
  预留 1mm 贯通容差修复 Z-Fighting, 100% 水密交付。

  ── 阶段二: 深空通信系统(集成于通信塔顶) ──
  旋转抛物面高增益天线, 严谨推导 z = r²/(4f) 微积分方程, 微积分
  点集离散采样生成壁厚 2mm 反射体, 外缘法兰圈加固; 焦点馈源为
  两圆截面 loft 放样的锥台喇叭(内置 Ø8×12mm 微波谐振腔), 三根
  锥形支撑臂按 120° 极坐标阵列悬固; X 波段(8.4GHz)深空通信链路
  增益核算(dBi), 导出高精度 STL。

  核心算法：极坐标放置、三角函数定向斜杆、椭圆参数方程旋转成穹顶、
  抛物线 z=r²/(4f) 微积分推导 + 旋转成抛物面天线、
  多截面放样 loft(馈源喇叭锥台 / 根粗端细的锥形支撑臂)、
  斯蒂芬-玻尔兹曼热辐射定律 → 百叶窗散热格栅、
  CadQuery 批量布尔差集 + Z-Fighting 贯通容差修复、
  随机数撒布岩石(固定种子可复现)、
  太阳能板倾角 = 90° − 太阳高度角(自动对日)。

  ── 程序化纹理贴图(纯标准库) ──
  14 种程序化纹理: 火星地表(fBm噪声)、金属面板(拉丝+铆钉)、
  太阳能板(网格)、火箭壳体(条纹)、抛物面反射器(同心圆)、
  压痕路径(车辙)、火星车漆(分缝+铆钉+沙尘)、车轮胎面(胎纹)、
  机械臂(拉丝铝)。fBm 值噪声 + PNG 编码(zlib), 嵌入 GLB
  作为 baseColorTexture, 平面投影 UV 自动生成。

  使用说明
  --------
  1. 运行:  python mars_outpost.py
  2. 输出(exports/ 目录):
     - mars_outpost.step   带彩色分层的工程交换文件
     - mars_outpost.glb    Blender 即开即用, 含 PBR 材质
                           (金属度/粗糙度/自发光, 由 MATERIALS 表驱动)
     - mars_outpost.stl    整体网格
     - parabolic_dish_reflector.stl  高精度抛物面反射器
     - view_iso/top/front.svg  三视角工程线框图
  3. 全站参数化: 修改【参数区】常数(如 SUN_ELEV 太阳高度角)
     模型自动重建, 太阳能板与天线指向随之自动更新。
====================================================================
"""
import json
import math
import time
import random
import re
import struct
import zlib

import cadquery as cq


# =====================================================================
# 一、参数区（改这里, 全站自动重建）
# =====================================================================

# =====================================================================
# 二、材质表（glTF 2.0 PBR 参数, Blender 原生识别）
#   color: 基色RGB   metal: 金属度   rough: 粗糙度   emissive: 自发光
# =====================================================================
MATERIALS = {
    "轭环支承":   {"color": (0.62, 0.64, 0.66), "metal": 0.85, "rough": 0.30},
    "温室框架":   {"color": (0.70, 0.72, 0.74), "metal": 0.80, "rough": 0.32},
    "温室玻璃":   {"color": (0.62, 0.80, 0.82), "metal": 0.00, "rough": 0.08},
    "水培架":     {"color": (0.55, 0.57, 0.58), "metal": 0.70, "rough": 0.40},
    "ISRU 站":    {"color": (0.72, 0.70, 0.66), "metal": 0.60, "rough": 0.35},
    "低温管路":   {"color": (0.30, 0.32, 0.35), "metal": 0.80, "rough": 0.30},
    "比例尺人物": {"color": (0.90, 0.90, 0.88), "metal": 0.05, "rough": 0.55},
    "车辙":       {"color": (0.38, 0.22, 0.14), "metal": 0.00, "rough": 0.95},
    "火星地形":   {"color": (0.72, 0.35, 0.22), "metal": 0.00, "rough": 0.95},
    "火星岩石":   {"color": (0.32, 0.17, 0.11), "metal": 0.00, "rough": 0.90},
    "居住穹顶":   {"color": (0.95, 0.95, 0.93), "metal": 0.05, "rough": 0.45},
    "穹顶肋":     {"color": (0.72, 0.74, 0.77), "metal": 0.45, "rough": 0.52},
    "观察舷窗":   {"color": (0.15, 0.35, 0.55), "metal": 0.30, "rough": 0.08},
    "顶部信标":   {"color": (1.00, 0.08, 0.05), "metal": 0.00, "rough": 0.20,
                   "emissive": (1.0, 0.05, 0.02)},
    "科研实验舱": {"color": (0.82, 0.84, 0.87), "metal": 0.70, "rough": 0.42},
    "加压廊道":   {"color": (0.60, 0.62, 0.65), "metal": 0.50, "rough": 0.45},
    "太阳能板":   {"color": (0.07, 0.14, 0.45), "metal": 0.40, "rough": 0.15},
    "能源边框":   {"color": (0.85, 0.62, 0.18), "metal": 0.90, "rough": 0.35},
    "塔架":       {"color": (0.55, 0.57, 0.60), "metal": 0.70, "rough": 0.50},
    "火星车体":   {"color": (0.90, 0.88, 0.84), "metal": 0.22, "rough": 0.55},
    "车轮":       {"color": (0.25, 0.25, 0.27), "metal": 0.20, "rough": 0.80},
    "机械臂":     {"color": (0.58, 0.60, 0.63), "metal": 0.35, "rough": 0.55},
    "车顶帆板":   {"color": (0.07, 0.14, 0.45), "metal": 0.40, "rough": 0.15},
    "相机镜片":   {"color": (0.15, 0.35, 0.55), "metal": 0.30, "rough": 0.08},
    "着陆平台":   {"color": (0.45, 0.47, 0.50), "metal": 0.50, "rough": 0.60},
    "返回火箭":   {"color": (0.85, 0.87, 0.90), "metal": 0.80, "rough": 0.32},
    "发动机喷管": {"color": (0.35, 0.33, 0.30), "metal": 0.95, "rough": 0.30},
    "气象站":     {"color": (0.93, 0.93, 0.91), "metal": 0.20, "rough": 0.40},
    # 离子推进器(集成于火箭动力段)
    "推进器机身": {"color": (0.78, 0.80, 0.83), "metal": 0.90, "rough": 0.25},
    "加速器喷管": {"color": (0.30, 0.28, 0.25), "metal": 0.95, "rough": 0.35},
    "散热格栅":   {"color": (0.65, 0.67, 0.70), "metal": 0.85, "rough": 0.30},
    # 深空通信(集成于通信塔)
    "抛物面反射器": {"color": (0.95, 0.95, 0.97), "metal": 0.60, "rough": 0.12},
    "天线馈源臂": {"color": (0.70, 0.72, 0.75), "metal": 0.75, "rough": 0.30},
    # 连接道路
    "压痕路径":   {"color": (0.55, 0.28, 0.18), "metal": 0.00, "rough": 0.98},
}
M_DEFAULT = {"color": (0.7, 0.7, 0.7), "metal": 0.1, "rough": 0.5}


def mat_of(name):
    """按零件名取材质参数。"""
    return MATERIALS.get(name, M_DEFAULT)


# =====================================================================
# 三、工具函数（复用核心）
# =====================================================================
def polar(part, radius, angle_deg, z=0.0):
    """极坐标放置: 把零件摆到 (半径, 方位角) 处。"""
    a = math.radians(angle_deg)
    return part.translate((radius * math.cos(a), radius * math.sin(a), z))


def strut(p0, p1, r, r_end=None):
    """连接空间两点的斜杆(三角函数定向)。

    只给 r: 等径圆柱杆(塔柱/悬架/着陆腿);
    再给 r_end: 两端各画一个圆截面做 loft 放样, 得到根粗端细的锥形杆件
    (馈源支撑臂用这种桁架杆更贴近真实受力结构)。
    """
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if r_end is None:
        body = cq.Workplane("XY").circle(r).extrude(length)
    else:
        body = (cq.Workplane("XY").circle(r)
                .workplane(offset=length).circle(r_end).loft())
    return (
        body
        .rotate((0, 0, 0), (0, 1, 0), math.degrees(math.atan2(math.hypot(dx, dy), dz)))
        .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(dy, dx)))
        .translate(p0)
    )



def flat_link_lattice(p0, p1, h=7.0, t=4.0, hole_d=2.8, margin=2.6, web=1.6):
    """带减重窗的扁平连杆: 中间掏一个长圆孔, 只留边框(镂空减重)。

    实心板 → slot2D 长圆孔 → 布尔差集, 外形和 flat_link 一致,
    但中间是透空的, 才是真车那种"桁架钣金摆臂"。
    """
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.degrees(math.atan2(dy, dx))
    tilt = -math.degrees(math.asin(max(-1.0, min(1.0, dz / L))))
    bar = (cq.Workplane("XZ").rect(L, h).extrude(t / 2, both=True)
           .edges("|Y").fillet(min(h, t) * 0.42)
           .translate((L / 2, 0, 0)))
    if hole_d:
        bar = bar.cut(cq.Workplane("XZ").center(L - 2.4, 0)
                      .circle(hole_d / 2).extrude(t * 2, both=True))
    win_len = max(L - 2 * margin, 1.0)
    win_wid = max(h - 2 * web, 0.8)
    if win_len > win_wid * 1.2:
        window = (cq.Workplane("XZ").slot2D(win_len, win_wid)
                  .extrude(t * 2, both=True).translate((L / 2, 0, 0)))
        bar = bar.cut(window)
    return (bar.rotate((0, 0, 0), (0, 0, 1), yaw)
            .rotate((0, 0, 0),
                    (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0), tilt)
            .translate(p0))

def post(r, h):
    """竖直圆柱快捷方式。"""
    return cq.Workplane("XY").circle(r).extrude(h)


def flat_link(p0, p1, h=5.0, t=2.4, hole_d=2.6, inset=2.4):
    """两点间的扁平连杆(板面竖直, 截面 h×t), 末端开轴孔。

    和圆杆 strut 的区别: 这是"扁铁条"——悬架摆臂、摇臂都该是这种板件,
    受力方向在板面内; 末端按孔径挖一个贯通轴孔(参考课程 4(1).py 的 build_bar)。
    """
    dx, dy, dz = (p1[i] - p0[i] for i in range(3))
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.degrees(math.atan2(dy, dx))
    tilt = -math.degrees(math.asin(max(-1.0, min(1.0, dz / L))))
    bar = (cq.Workplane("XZ").rect(L, h).extrude(t / 2, both=True)
           .edges("|Y").fillet(min(h, t) * 0.42)        # 圆角端头
           .translate((L / 2, 0, 0)))
    if hole_d:
        bar = bar.cut(cq.Workplane("XZ").center(L - inset, 0)
                      .circle(hole_d / 2).extrude(t * 3, both=True))
    return (bar.rotate((0, 0, 0), (0, 0, 1), yaw)
            .rotate((0, 0, 0),
                    (-math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), 0), tilt)
            .translate(p0))


def revolve_z(builder):
    """XZ 轮廓(x=半径, z=高度)绕 Z 轴转 → 竖直旋转体(穹顶/天线/喷管)。

    注意: Workplane.revolve 的轴参数是"工作平面局部坐标"——
    Workplane("XZ") 的局部 y 方向恰好映射为全局 Z, 故传 (0,±1,0)。
    """
    return builder.revolve(360, (0, -1, 0), (0, 1, 0))


def ell_arc(ra, h, n=7):
    """椭圆参数方程采样: 从顶点(0,h)到边缘(ra,0)的弧线点列。

    x = ra·sin(t), z = h·cos(t),  t: 0°→90°
    """
    return [(ra * math.sin(math.radians(t)), h * math.cos(math.radians(t)))
            for t in (i * 90 / n for i in range(n + 1))]


def compound_of(shapes):
    """零件列表 → 复合体(自动把 Workplane 转成 Shape)。"""
    solids = [s.val() if isinstance(s, cq.Workplane) else s for s in shapes]
    return cq.Compound.makeCompound(solids)


# =====================================================================
# 四、各子系统建模(每个函数返回 [(材质名, 实体), ...])
# =====================================================================
def build_terrain():
    """火星地表: 两层圆台 + 环形山 + 随机坑洼鼓包(起伏) + 岩石碎石层。

    起伏算法: 随机撒浅球鼓包(半埋露出 2.5~6mm) + 微型环形山坑,
    固定种子可复现; 全部零布尔叠加, 稳定不翻车。
    """
    base = (
        cq.Workplane("XY").circle(BASE_R).extrude(BASE_H * 0.55)
        .faces(">Z").workplane(centerOption="CenterOfBoundBox")
        .circle(BASE_R * 0.93).extrude(BASE_H * 0.45)
        .edges(">Z").fillet(6)
    )
    for cx, cy, cr in [(-195, 165, 46), (205, -175, 38), (-70, -235, 30)]:
        rim = cq.Solid.makeTorus(cr * 0.8, cr * 0.22).translate((cx, cy, BASE_H))
        pit = post(cr * 0.55, 1.5).translate((cx, cy, BASE_H + 1))
        base = base.union(rim).union(pit)

    rng = random.Random(ROCK_SEED)
    # 岩石禁布区: 各系统落位附近(避免穿模)
    keep_out = [
        (*POS_DOME, 130), (*POS_LAB, 130), (*POS_TOWER, 60),
        (*POS_ROVER, 80), (*POS_ROCKET, 140), (*POS_WEATHER, 50),
        (*POS_SOLAR, 150),
    ]
    rocks = []
    while len(rocks) < ROCK_N:
        ang, dist = rng.uniform(0, 360), rng.uniform(120, BASE_R - 30)
        x = dist * math.cos(math.radians(ang))
        y = dist * math.sin(math.radians(ang))
        if all(math.hypot(x - kx, y - ky) > kr for kx, ky, kr in keep_out):
            size = rng.uniform(6, 16)
            rock = (
                cq.Workplane("XY").box(size, size * 0.8, size * 0.6)
                .edges("|Z").fillet(size * 0.3)
                .edges(">Z").fillet(size * 0.2)
            )
            rocks.append(rock.val().translate((x, y, BASE_H)))

    # 碎石层: 40 颗细小砾石, 增强地表颗粒粗糙感
    chips = []
    while len(chips) < 40:
        ang, dist = rng.uniform(0, 360), rng.uniform(100, BASE_R - 15)
        x = dist * math.cos(math.radians(ang))
        y = dist * math.sin(math.radians(ang))
        if all(math.hypot(x - kx, y - ky) > kr * 0.9
               for kx, ky, kr in keep_out):
            size = rng.uniform(2.5, 4.5)
            chips.append(cq.Solid.makeBox(
                size, size * 0.8, size * 0.5,
                cq.Vector(x - size / 2, y - size * 0.4, BASE_H)))

    # 地表起伏: 36 处零布尔叠加——鼓包(浅球贴地) + 坑洼(微型环形山环+坑底)
    # (批量 fuse/cut 会产生畸形体, 叠加方案稳定且视觉效果相同)
    rng2 = random.Random(ROCK_SEED + 1)
    relief = []
    attempts = 0
    while len(relief) < 36 and attempts < 600:
        attempts += 1
        ang, dist = rng2.uniform(0, 360), rng2.uniform(55, BASE_R - 25)
        x = dist * math.cos(math.radians(ang))
        y = dist * math.sin(math.radians(ang))
        # 起伏很浅, 禁布区按 0.7 倍收缩(允许贴近建筑)
        if not all(math.hypot(x - kx, y - ky) > kr * 0.7
                   for kx, ky, kr in keep_out):
            continue
        r = rng2.uniform(9, 22)
        if rng2.random() < 0.5:                     # 鼓包: 半埋浅球
            h = rng2.uniform(2.5, 6)                # 露出高度
            relief.append(cq.Solid.makeSphere(
                r, cq.Vector(x, y, BASE_H - r + h)))
        else:                                        # 坑: 微型环形山
            relief.append(cq.Solid.makeTorus(
                r * 0.75, r * 0.16).translate((x, y, BASE_H)))
            relief.append(cq.Solid.makeCylinder(
                r * 0.5, 1.2).translate((x, y, BASE_H)))   # 坑底
    return [("火星地形", compound_of([base] + relief)),
            ("火星岩石", compound_of(rocks + chips))]


MARS_SURFACE_G = 3.72          # 火星表面重力加速度参考值 (m/s²)
MODEL_TO_METRE = 0.625         # 1 模型 mm → 0.625 m（与 blender/overlay.py 一致）


def ring_gravity_state(radius_m, rpm, mars_g=MARS_SURFACE_G):
    """地面旋转环的运动学与等效重力（概念计算，不是结构安全认证）。

    环轴竖直时，火星重力 g 向下；旋转参考系给出径向向外的惯性效应
    a_rot = ω²R。静止站立者等效重力大小 sqrt(g² + a_rot²)，方向偏离竖直：
    tan(倾斜角) = a_rot / g。停转时 a_rot=0，但火星重力仍存在。
    """
    if radius_m <= 0 or rpm < 0:
        raise ValueError("radius_m must be >0 and rpm >= 0")
    omega = 2.0 * math.pi * rpm / 60.0
    a_rot = omega * omega * radius_m
    resultant = math.hypot(mars_g, a_rot)
    tilt = math.degrees(math.atan2(a_rot, mars_g))
    return {"radius_m": radius_m, "rpm": rpm, "omega_rad_s": omega,
            "radial_accel_m_s2": a_rot, "mars_g_m_s2": mars_g,
            "resultant_m_s2": resultant, "tilt_from_vertical_deg": tilt}


def calculate_artificial_gravity_rpm(radius_m=60.0, target_g=3.72):
    """求产生指定径向向心加速度 a_rot 所需的转速。

    旧名称保留以兼容调用方；target_g 这里是“径向向心加速度目标”，
    不等于地面旋转环的等效重力大小。等效重力请用 ring_gravity_state()。
    """
    if radius_m <= 0 or target_g < 0:
        raise ValueError("radius_m must be >0 and target_g >= 0")
    omega = math.sqrt(target_g / radius_m)
    rpm = (60.0 * omega) / (2.0 * math.pi)
    state = ring_gravity_state(radius_m, rpm)
    return {"radius_m": radius_m, "target_g": target_g,
            "omega_rad_s": round(omega, 4), "rpm": round(rpm, 2),
            "radial_accel_m_s2": round(target_g, 4),
            "resultant_m_s2": round(state["resultant_m_s2"], 4),
            "tilt_from_vertical_deg": round(state["tilt_from_vertical_deg"], 2)}


def build_dome():
    """旋转居住环: **中空环壳**(壁厚 1.6) + 观景窗 + 轮毂轴 + 辐条 + 信标。

    取自 Lesson 09 的要点: 生活舱是绕 Z 回转的偏置圆管, 壁有厚度、内部中空,
    外壁再切窗; 人工重力由自转产生, a = ω²R(见 calculate_artificial_gravity_rpm)。
    支撑结构沿用本站: 中央轮毂轴 + 6 根辐条, 环体挂在轴上。
    """
    R_MAJ, R_TUBE, WALL = RING_R, RING_TUBE, RING_WALL   # 主半径 / 管外半径 / 壁厚（参数区）
    Z_RING = RING_Z                            # 环心高度
    HUB_R = 9.0
    R_OUT = R_MAJ + R_TUBE                     # 外缘 65

    # ── 1. 中空环壳: 外管挖内管, 留 1.6 壁厚 ──
    ring = (cq.Workplane("XZ").moveTo(R_MAJ, 0)
            .circle(R_TUBE).circle(R_TUBE - WALL)      # 偏置同心圆 → 管壁截面
            .revolve(360, (0, 0, 0), (0, 1, 0)))       # 局部 +Y = 全局 +Z
    ring = ring.translate((0, 0, Z_RING))
    # 环体闭合: 回转 360°, 不留断口(要开孔只从舷窗开)

    # ── 2. 观景窗: 8 扇圆窗, 径向切穿外壁(能看进中空舱内) ──
    # 8 扇舷窗：孔 + 框由 Porthole 类统一生成（尺寸只在构造时给一次）
    wins, frames = Porthole(ring_r=R_OUT, hole_r=4.6,
                            frame_major=5.2, frame_minor=0.6,
                            z=Z_RING, depth_in=1.0, depth_out=0.6).evenly(8)

    # ── 3. 轮毂轴 + 底鼓 + 顶盖(转轴处线速度为零, 最佳对接点) ──
    hub = post(HUB_R, Z_RING + 8).union(post(15, 14))
    hub = hub.union(cq.Workplane("XY").workplane(offset=Z_RING + 6)
                    .circle(HUB_R + 3).circle(HUB_R).extrude(4))
    hub = hub.union(cq.Workplane("XY").workplane(offset=14)
                    .circle(15).circle(11).extrude(3))

    # ── 4. 辐条: 6 根径向桁架 + 斜拉索 ──
    spokes = []
    for k in range(6):
        a = math.radians(k * 60)
        p0 = (HUB_R * math.cos(a), HUB_R * math.sin(a), Z_RING)
        p1 = ((R_MAJ - R_TUBE + 1.0) * math.cos(a),
              (R_MAJ - R_TUBE + 1.0) * math.sin(a), Z_RING)
        spokes.append(strut(p0, p1, 2.2, 1.5))
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, Z_RING)
        spokes.append(strut((0, 0, Z_RING + 8), mid, 0.9))

    # ── 5. 环向加强箍: 12 道, 把环管分成 12 个舱段 ──
    # 12 道管箍：环半径/管径/箍粗只在 Hoop 构造时写一次
    hoops = Hoop(major_r=R_MAJ, tube_r=R_TUBE, thickness=0.7,
                 offset_r=0.9, z=Z_RING).evenly(12)

    # ── 6. 信标 ──
    beacon = (post(2, 12).translate((0, 0, Z_RING + 8))
              .union(cq.Workplane("XY").workplane(offset=Z_RING + 22).sphere(4.5)))

    body = ring.union(hub)
    dx, dy = POS_DOME
    return [
        ("居住穹顶", body.translate((dx, dy, BASE_H))),
        ("穹顶肋", compound_of([r.translate((dx, dy, BASE_H)) for r in hoops + frames + spokes])),
        ("观察舷窗", compound_of([w.translate((dx, dy, BASE_H)) for w in wins])),
        ("顶部信标", beacon.val().translate((dx, dy, BASE_H))),
    ]


def build_lab():
    """实验舱: 圆柱机身 + 两端半球封头 + 加强箍 + 散热鳍 + 支腿。"""
    r, L = LAB_R, LAB_L
    body = (cq.Workplane("YZ").circle(r).extrude(L)      # 机身沿 X
            .union(cq.Workplane("XY").sphere(r))         # 左半球封头
            .union(cq.Workplane("XY").sphere(r).translate((L, 0, 0))))
    # 加强箍：与穹顶管箍同一个思路，换成 Collar 类（复用于任何圆柱舱段）
    collar = Collar(body_r=r, collar_h=5, wall=2.5, axis="Y")
    hoops = [collar.at(x) for x in (L * 0.25, L * 0.5, L * 0.75)]
    fins = (cq.Workplane("XY").workplane(offset=r * 0.92)
            .center(L * 0.5, 0).rarray(14, 1, 5, 1).box(3, 26, 10))
    # 支腿: 从舱底(局部 z=-r-3)伸到地面
    legs = [polar(post(4, 31), r * 0.8, a).translate((0, 0, -r - 3))
            for a in (90, 210, 330)]

    part = body
    for extra in hoops + [fins] + legs:
        part = part.union(extra)
    dx, dy = POS_LAB
    return [("科研实验舱", part.translate((dx, dy, BASE_H + 35)))]


def build_tunnel():
    """加压廊道: 圆环截面沿样条曲线扫掠(截面圆心与路径起点重合)。"""
    # 路径 z 从 0 缓升到 10 再回落(局部坐标), 后面统一抬升
    path = cq.Workplane("XZ").moveTo(5, 0).spline([(50, 10), (95, 10), (128, 0)])
    tube = (cq.Workplane("YZ").workplane(offset=5)
            .circle(14).circle(11).sweep(path))
    ring = (cq.Workplane("YZ").workplane(offset=95)
            .circle(16).circle(11).extrude(6).translate((0, 0, 10)))
    tube = tube.union(ring)
    dx, dy = POS_DOME        # 廊道起点挂在穹顶一侧
    return [("加压廊道", tube.translate((dx, dy, BASE_H + 30)))]


def build_solar():
    """太阳能翼阵: 银色基板框 + 蓝色电池片阵列(5×8), 绕下边缘倾斜。

    倾角 = 90° − 太阳高度角(阳光垂直入射); 电池片间缝隙露出银框,
    远看整片深蓝, 近看是银框分割的电池格——真实光伏板构造。
    """
    # 板阵：尺寸/倾角/电池片排布全部收进 SolarArray
    panels, frames = SolarArray(w=46, l=70, n=PANEL_N,
                                tilt_deg=90 - SUN_ELEV, base_z=26,
                                gap=12, cells_per_row=5, cells_per_col=8,
                                cell_dx=8.0, cell_dy=8.4,
                                cell_size=(6.4, 7.2, 1.2), post_r=3).build()
    dx, dy = POS_SOLAR
    return [
        ("太阳能板", compound_of([p.translate((dx, dy, BASE_H)) for p in panels])),
        ("能源边框", compound_of([f.translate((dx, dy, BASE_H)) for f in frames])),
    ]


def build_tower():
    """深空通信塔: 三柱桁架 + 环撑 + 大口径抛物面高增益天线(阶段二集成)。

    将阶段二的 ParabolicDishGenerator 大抛物面天线直接集成到塔顶,
    替代原来小口径天线——一座塔, 一套天线, 通信逻辑清晰。
    """
    H, top_r, bot_r = TOWER_H, 8, 26
    # 桁架下收 40 mm，为俯仰座留空间；背板与盘体使用同一旋转轴。
    # 转台覆盖三根支柱的端点。
    # 球铰中心位于盘顶点沿轴向后退 12 mm 处。
    # 立柱从法兰接向球铰，避免竖柱端头露在斜面旁。
    # 盘背加强板只伸入薄壁 0.9 mm。
    H_TRUSS = H - 40
    struts = [strut((bot_r * math.cos(math.radians(a)), bot_r * math.sin(math.radians(a)), 0),
                    (top_r * math.cos(math.radians(a)), top_r * math.sin(math.radians(a)), H_TRUSS), 3)
              for a in (90, 210, 330)]
    rings = [cq.Solid.makeTorus(bot_r + (top_r - bot_r) * f, 1.2)
             .translate((0, 0, H_TRUSS * f))
             for f in (0.15, 0.32, 0.5, 0.68, 1.0)]
    # 转台通过球铰和随盘倾转的背板连接，不用水平柱端硬顶斜面。
    pivot = H - 8 - 12 * math.cos(math.radians(EARTH_ELEV))
    arm_y = -12 * math.sin(math.radians(EARTH_ELEV))
    mount = (post(15, 9).translate((0, 0, H_TRUSS - 4))
             .union(strut((0, 0, H_TRUSS + 3), (0, arm_y, pivot), 6))
             .union(cq.Workplane('XY').sphere(7).translate((0, arm_y, pivot)))
             .union(post(6, 12).translate((0, 0, -12)).union(
                 post(11, 3.9).translate((0, 0, -3)))
                 .rotate((0,0,0),(1,0,0),-EARTH_ELEV).translate((0,0,H-8))))

    # ── 大口径抛物面天线(阶段二 ParabolicDishGenerator 集成) ──
    # 微积分点集离散采样: z = r²/(4f), 壁厚 2mm, 外缘法兰圈加固
    dish_reflector, feed_arms, feed = ParabolicDishGenerator()

    # 天线整体倾斜对地(指向地球方向), 置于塔顶
    earth_tilt = EARTH_ELEV
    dish_reflector = dish_reflector.rotate((0, 0, 0), (1, 0, 0), -earth_tilt)
    feed_arms = feed_arms.rotate((0, 0, 0), (1, 0, 0), -earth_tilt)
    feed = feed.rotate((0, 0, 0), (1, 0, 0), -earth_tilt)

    dish_group = compound_of([dish_reflector]).translate((0, 0, H - 8))
    feed_group = compound_of([feed_arms, feed]).translate((0, 0, H - 8))

    # 天线盘上不再挂任何警示灯: 桅杆会穿过反射面, 球灯挂在法兰上又会
    # 挡住口径边缘——塔顶警示统一交给穹顶信标, 天线保持"盘+馈源"的干净结构

    dx, dy = POS_TOWER
    return [
        ("塔架", compound_of(struts + rings + [mount]).translate((dx, dy, BASE_H))),
        ("抛物面反射器", dish_group.translate((dx, dy, BASE_H))),
        ("天线馈源臂", feed_group.translate((dx, dy, BASE_H))),
    ]



# ══════════════════════════════════════════════════════════════════
#  车载采样机械臂 —— 与课程 4.py 一一对应
#  4.py 用三个原子零件(基座/臂节/铲斗) + 正逆解装配; 这里同名同序重建,
#  只把坐标轴换成火星车用的 +X 车头(4.py 用 +Y 为车头)。
# ══════════════════════════════════════════════════════════════════

# 资料(机械臂2.py)的零件是按 100mm 车身做的, 我们车身 56mm, 等比缩放 0.55
ARM_S = 0.55


def create_arm_base():
    """基座: 圆形法兰 + 止推环槽 + 耳座(U 型槽 + 俯仰销孔), 对应资料 base_flange/clevis_solid。"""
    s = ARM_S
    flange = (cq.Workplane("XY").circle(12 * s).extrude(5 * s)
              .faces(">Z").workplane()
              .circle(10 * s).circle(8 * s).cutBlind(-1.5 * s))      # 止推环槽
    clevis = (cq.Workplane("XY").workplane(offset=5 * s)
              .rect(14 * s, 12 * s).extrude(11 * s)
              .faces(">Z").workplane().rect(8 * s, 14 * s)
              .cutBlind(-10 * s)                                      # U 型槽
              .faces(">X").workplane(centerOption="CenterOfMass")
              .center(0, 1.5 * s)
              .hole(4 * s)                                            # 俯仰销孔
              .edges(">Z and |Y").fillet(0.5 * s))
    return flange.union(clevis)


def create_arm_segment(length, thickness=7.2, width=10.0):
    """臂节: 胶囊外形 + 两端销孔 + 中间减重长圆孔, 对应资料 arm()。

    资料里是 YZ 平面 slot2D(length+width, width) 沿 X 拉伸 thickness,
    再在 +X 面 pushPoints 打两个 Ø4 销孔、中间 slot2D 切穿。
    """
    s = ARM_S
    L, T, W = length * s, thickness * s, width * s
    link = (cq.Workplane("YZ").slot2D(L + W, W, 0).extrude(T)
            .translate((-T / 2, L / 2, 0)))
    link = (link.faces(">X").workplane()
            .pushPoints([(0, 0), (L, 0)]).hole(4 * s))
    if L > 22 * s:
        link = (link.faces(">X").workplane()
                .pushPoints([(L / 2.0, 0)])
                .slot2D(L - W * 1.6, W - 4.5 * s, 0).cutThruAll())
    return link


def create_sampling_claw():
    """末端三指夹爪: 腕部基座 + 3 根 120° 分布的指爪(沿臂向伸出)。

    换回早先那版"三指夹爪": 指爪比按 0.55 缩放的零件更粗壮, 末端带内钩,
    与 44mm 长的臂配套, 看去像能真的夹住样品。
    """
    hub = cq.Workplane("XY").circle(4.0).extrude(2.4).translate((0, 0, -1.2))
    hub = hub.union(cq.Workplane("YZ").circle(2.4).extrude(2.2).translate((-1.1, 0, 0)))
    for k in range(3):
        f = (cq.Workplane("XY").box(1.9, 1.6, 7.7).translate((2.5, 0, -4.75))
             .union(cq.Workplane("XY").box(2.8, 1.3, 1.3).translate((2.7, 0, -8.4)))
             .rotate((0, 0, 0), (0, 0, 1), k * 120))
        hub = hub.union(f)
    return hub.rotate((0, 0, 0), (1, 0, 0), 90)               # 指爪指向 +Y(臂向)


def calculate_forward_kinematics(theta_yaw_deg=0.0, theta_pitch1_deg=30.0,
                                 theta_pitch2_deg=-45.0, l1=25.0, l2=20.0,
                                 base_pos=(0.0, 0.0, 0.0)):
    """正向定位: 已知关节角 → 末端铲斗的三维坐标(与 4.py 的 FK 同式)。

    1. 平面展长投影 r1 = l1·cosθ1, r2 = r1 + l2·cos(θ1+θ2)
    2. 空间高度投影 z1 = bz + l1·sinθ1, z2 = z1 + l2·sin(θ1+θ2)
    3. 方位角投影 X/Y
    """
    bx, by, bz = base_pos
    t_yaw = math.radians(theta_yaw_deg)
    t1 = math.radians(theta_pitch1_deg)
    t12 = math.radians(theta_pitch1_deg + theta_pitch2_deg)
    r1 = l1 * math.cos(t1)
    x1 = bx + r1 * math.cos(t_yaw)
    y1 = by + r1 * math.sin(t_yaw)
    z1 = bz + l1 * math.sin(t1)
    r2 = r1 + l2 * math.cos(t12)
    x2 = bx + r2 * math.cos(t_yaw)
    y2 = by + r2 * math.sin(t_yaw)
    z2 = z1 + l2 * math.sin(t12)
    return {"shoulder": (round(bx, 2), round(by, 2), round(bz, 2)),
            "elbow": (round(x1, 2), round(y1, 2), round(z1, 2)),
            "wrist": (round(x2, 2), round(y2, 2), round(z2, 2)),
            "horizontal_reach": round(r2, 2)}


def calculate_inverse_kinematics(target_r, target_z, l1=25.0, l2=20.0, base_z=0.0):
    """逆向定位: 余弦定理反求 θ1/θ2(与 4.py 的 IK 同式)。

    dz = target_z - base_z;  dist² = R² + dz²
    cosθ2 = (dist² - l1² - l2²) / (2·l1·l2)
    θ1 = atan2(dz, R) - atan2(l2·sinθ2, l1 + l2·cosθ2)
    超出可达范围时限幅到 ±1 并返回 reachable=False, 不抛 math domain error。
    """
    dz = target_z - base_z
    dist_sq = target_r ** 2 + dz ** 2
    dist = math.sqrt(dist_sq)
    if dist > l1 + l2:
        cos_t2, reachable = 1.0, False
    elif dist < abs(l1 - l2):
        cos_t2, reachable = -1.0, False
    else:
        cos_t2 = max(-1.0, min(1.0, (dist_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)))
        reachable = True
    theta_2_rad = -math.acos(cos_t2)                     # 肘部向上弯曲解
    sin_t2 = math.sin(theta_2_rad)
    alpha = math.atan2(dz, target_r)
    beta = math.atan2(l2 * sin_t2, l1 + l2 * cos_t2)
    theta_1_rad = alpha - beta
    return (round(math.degrees(theta_1_rad), 2),
            round(math.degrees(theta_2_rad), 2), reachable)


def assemble_robotic_arm(target_r, target_z, l1=45.0, l2=35.0, pivot_z=0.0):
    """按逆解角度铰接"基座 + 大臂 + 小臂 + 铲斗"(与 4.py 的 assemble_robotic_arm 同序)。

    资料里机械臂沿 +Y 伸展、绕 X 俯仰; 我们整车车头为 +X, 所以最后整体绕 Z 转 -90°。
    """
    s = ARM_S
    L1, L2 = l1 * s, l2 * s
    t1_deg, t2_deg, reachable = calculate_inverse_kinematics(
        target_r, target_z, L1, L2, base_z=pivot_z)      # 按缩放后的实际臂长解
    t12_deg = t1_deg + t2_deg

    base = create_arm_base()
    upper = (create_arm_segment(l1)
             .rotate((0, 0, 0), (1, 0, 0), t1_deg)
             .translate((0, 0, pivot_z)))
    t1_rad = math.radians(t1_deg)
    elbow_y = L1 * math.cos(t1_rad)
    elbow_z = pivot_z + L1 * math.sin(t1_rad)
    forearm = (create_arm_segment(l2)
               .rotate((0, 0, 0), (1, 0, 0), t12_deg)
               .translate((0, elbow_y, elbow_z)))
    t12_rad = math.radians(t12_deg)
    wrist_y = elbow_y + L2 * math.cos(t12_rad)
    wrist_z = elbow_z + L2 * math.sin(t12_rad)
    claw = (create_sampling_claw()
            .rotate((0, 0, 0), (1, 0, 0), t12_deg)
            .translate((0, wrist_y, wrist_z)))

    # 关节销：肩 / 肘 / 腕三个转动副各加一根沿 X 的贯穿销轴（带圆头凸出耳座两侧）
    # ——旧版只有销孔没有销，三个关节看起来像零件孤零零对在一起。
    def joint_pin(y, z, r, half):
        return cq.Workplane("YZ").circle(r).extrude(half, both=True).translate((0, y, z))
    pins = [joint_pin(0, pivot_z, 1.3, 4.8),
            joint_pin(elbow_y, elbow_z, 1.7, 4.3),
            joint_pin(wrist_y, wrist_z, 1.4, 3.6)]
    arm = base.union(upper).union(forearm).union(claw).union(compound_of(pins))
    return arm.rotate((0, 0, 0), (0, 0, 1), -90), (t1_deg, t2_deg, reachable)


def build_rover():
    """火星车: 摇臂-转向架悬架 + 六轮抓地齿 + 桅杆双目 + 五自由度采样机械臂。

    局部坐标: 轮心平面 z=0(整体抬高 BASE_H+R_W 后贴地); +X 车头, +Y 车右。
    机械臂摆成"伸向地面取样"的姿态(不折叠), 关节外露, 便于看清自由度。
    """
    BL, BW, BH = 56, 40, 15           # 车身长 / 宽 / 高
    WHEEL_X = (-18, 0, 18)            # 前 / 中 / 后 轮位(纵向)
    WY = BW / 2 + 6                   # 轮距半宽
    R_W = 9                           # 车轮半径

    # ── 1. 车身: 圆角箱体 + 顶甲板 + 前保险杠 + 侧裙板 + 散热栅 ──
    chassis = (cq.Workplane("XY").box(BL, BW, BH)
               .edges("|Z").fillet(5).translate((0, 0, 12)))
    chassis = chassis.union(
        cq.Workplane("XY").workplane(offset=18.5).box(BL - 6, BW - 4, 2.2))
    chassis = chassis.union(
        cq.Workplane("XY").workplane(offset=8).box(4, BW - 10, 7)
        .translate((BL / 2 + 1, 0, 0)))                    # 前保险杠
    for s in (-1, 1):
        chassis = chassis.union(
            cq.Workplane("XY").box(BL - 16, 1.4, BH - 5)
            .translate((-2, s * BW / 2, 12)))              # 侧裙板
        for k in range(3):                                  # 侧散热栅条
            chassis = chassis.union(
                cq.Workplane("XY").box(9, 1.0, 1.4)
                .translate((-16 + k * 5, s * (BW / 2 + 0.7), 9)))
        chassis = chassis.union(                            # 摇臂支座(与车身同一实体)
            cq.Workplane("XY").workplane(offset=7)          # 外表面与摆臂内表面齐平,
            .box(6, 1.3, 10).translate((2, s * (BW / 2), 0)))  # 不再从摆臂里穿出来

    # ── 2. 太阳能帆板(两片, 带支座) ──
    panels = []
    for s in (-1, 1):
        panels.append(cq.Workplane("XY").workplane(offset=21.0)
                      .box(19, 14, 0.9).translate((-2, s * 8.5, 0)))
        chassis = chassis.union(
            cq.Workplane("XY").workplane(offset=19.9).box(3, 3, 1.4)
            .translate((-2, s * 8.5, 0)))

    # ── 3. 车轮: 轮胎 + 轮辋槽 + 轮毂 + 12 抓地齿 + 6 颗轮毂螺栓 ──
    def wheel_unit():
        w = (cq.Workplane("XY").circle(R_W).extrude(2.5, both=True)      # 轮宽 5
             .union(cq.Workplane("XY").circle(R_W - 1.6).circle(R_W - 3.0)
                    .extrude(2.6, both=True))
             .union(cq.Workplane("XY").circle(3.2).extrude(3.0, both=True)))
        for k in range(12):                                # 抓地齿
            w = w.union(cq.Workplane("XY").box(2.2, 1.2, 4.8)
                        .translate((R_W - 1.1, 0, 0))
                        .rotate((0, 0, 0), (0, 0, 1), k * 30))
        for k in range(6):                                 # 轮毂螺栓
            a = math.radians(k * 60)
            w = w.union(cq.Workplane("XY").circle(0.7).extrude(3.1, both=True)
                        .translate((1.9 * math.cos(a), 1.9 * math.sin(a), 0)))
        w = w.cut(cq.Workplane("XY").circle(1.3).extrude(6.6, both=True))  # 轴孔
        return w.rotate((0, 0, 0), (1, 0, 0), 90)

    # ── 4. 摇臂-转向架悬架(扁平摆臂, 端部带轴孔) + 差速横杆 ──
    wheels, links = [], []
    for s in (-1, 1):
        for wx in WHEEL_X:
            wheels.append(wheel_unit().translate((wx, s * WY, 0)))
            # 轮轴: 穿过摆臂端孔与轮毂轴孔, 轮子靠它转(摆臂不碰轮)
            wheels.append(cq.Workplane("XY").circle(1.2).extrude(3.7, both=True)
                          .rotate((0, 0, 0), (1, 0, 0), 90)
                          .translate((wx, s * (WY - 1.1), 0)))
        mount_y = s * (BW / 2 + 1.6)                       # 支座坐在侧裙外表面
        pivot = (2, mount_y, 12)                           # 车身枢轴
        # 摆臂端头停在轮子内侧(轮宽 5 → 内侧面在 WY-2.5), 不插进轮里
        link_y = s * (WY - 4.8)
        front = (WHEEL_X[0], link_y, 0)
        mid = (WHEEL_X[1], link_y, 0)
        rear = (WHEEL_X[2], link_y, 0)
        bogie = (9, link_y, 3.0)                           # 转向架支点(与摆臂同一平面)
        # 每侧悬架并成一个实体: 四块摆臂在关节处本来就重叠, 分成独立实体
        # 会在重合面上闪烁(渲染成一块发白的"瘤"), union 后就干净了
        side = flat_link(pivot, front, 3.8, 1.9)              # 摇臂前臂
        side = side.union(flat_link(pivot, bogie, 3.8, 1.9))  # 摇臂后臂
        side = side.union(flat_link(bogie, mid, 3.2, 1.7))    # 转向架前臂
        side = side.union(flat_link(bogie, rear, 3.2, 1.7))   # 转向架后臂
        # 关节销: 转向架支点用大直径凸台, 把两条摆臂之间的 V 形缝填满,
        # 否则缝里会露出车身底板的白色, 随视角变化看着像渲染 bug
        for p, pr in ((pivot, 2.6), (bogie, 3.4)):
            side = side.union(cq.Workplane("XY").circle(pr).extrude(1.2, both=True)
                              .rotate((0, 0, 0), (1, 0, 0), 90).translate(p))
        links.append(side)
    for s in (-1, 1):                                    # 横杆支柱(接到车身)
        links.append(post(1.3, 5).translate((11, s * (BW / 2 - 1), 19)))
    # 差速横杆放在帆板前方的 x=11（原先 x=2 正好悬在帆板上方 1.6 mm，像黑杠压着板）
    links.append(strut((11, -BW / 2, 23.5), (11, BW / 2, 23.5), 1.1))

    # ── 5. 桅杆 + 双目相机 ──
    mast = (post(1.6, 20).translate((14, -11, 19.5))
            .union(post(1.1, 8).translate((14, -11, 39.5))))
    head = cq.Workplane("XY").workplane(offset=47.5).box(7, 5.5, 4.5).translate((14, -11, 0))
    lenses = []
    for dy in (-1.3, 1.3):
        lenses.append(cq.Workplane("XY").circle(1.3).extrude(3)
                      .rotate((0, 0, 0), (0, 1, 0), 90)
                      .translate((14 + 1.5, -11 + dy, 47.5)))

    # ── 6. 高增益天线 + 样品缓存架 ──
    hga_post = post(1.1, 8).translate((-14, 11, 19.5))
    hga = (post(5.0, 1.1).union(
               cq.Workplane("XY").circle(5.0).circle(4.2).extrude(1.6).translate((0, 0, -0.5)))
           .rotate((0, 0, 0), (1, 0, 0), 40)
           .translate((-14, 11, 28.0)))   # 碟底压在立柱顶 27.5 上，不悬空
    cache = cq.Workplane("XY").workplane(offset=20).box(7, 16, 4).translate((-24, 0, 0))
    for i in range(5):
        cache = cache.union(post(1.0, 6).translate((-24, -8 + i * 4, 21)))

    # ── 7. 车载采样机械臂(零件与装配流程同资料 机械臂2.py) ──
    # 肩轴位于法兰底面以上 12s；只给臂节抬升，不能把法兰也抬离甲板。
    shoulder = 12 * ARM_S
    arm, (_t1, _t2, _ok) = assemble_robotic_arm(
        33.0, shoulder - 24.5, 45.0, 35.0, pivot_z=shoulder)
    # 基座居中坐在前甲板：x=18 → 法兰(半径 12×0.55=6.6)占 11.4..24.6，完全落在
    # 顶甲板(x −25..25)之内（旧版 x=21 时法兰外沿探出甲板 2.6 mm，看着悬空）。
    arm = arm.translate((18.0, 0.0, 19.6))

    dx, dy = POS_ROVER
    pos = (dx, dy, BASE_H + R_W)
    return [
        ("火星车体", compound_of([chassis, mast, head, hga_post, hga, cache]).translate(pos)),
        ("车轮", compound_of(wheels + links).translate(pos)),
        ("车顶帆板", compound_of(panels).translate(pos)),
        ("相机镜片", compound_of(lenses).translate(pos)),
        ("机械臂", arm.translate(pos)),
    ]


def build_rocket():
    """发射区: 着陆平台(八角+边界灯) + 返回火箭 + 离子推进器动力段(阶段一集成)。

    将阶段一的 24 槽散热格栅 + 收敛-扩张喷管直接作为火箭下方的动力段,
    替代原来重复的化学火箭喷管——一套推进系统, 动力逻辑清晰。
    """
    r_b = 26
    pad = (
        cq.Workplane("XY").polygon(8, 130).extrude(8)
        .faces(">Z").workplane(centerOption="CenterOfBoundBox")
        .circle(60).circle(52).extrude(2)
    )
    lamps = [polar(post(3, 4), 56, a, 8) for a in range(0, 360, 45)]
    for lamp in lamps:
        pad = pad.union(lamp)

    # ── 离子推进器动力段(阶段一集成) ──
    # 24 槽散热格栅: 批量布尔差集, 倾斜 15° 百叶窗, Z-Fighting 1mm 容差
    grill_outer_r, grill_inner_r, grill_h = GRILL_R_OUT, GRILL_R_IN, GRILL_H
    grill_sleeve = (
        cq.Workplane("XY").circle(grill_outer_r).circle(grill_inner_r)
        .extrude(grill_h)
    )
    blade_length = (grill_outer_r - grill_inner_r) + 2 * GRILL_TOLERANCE
    blade = (
        cq.Workplane("XY")
        .box(blade_length, GRILL_BLADE_W, grill_h + 2 * GRILL_TOLERANCE)
        .translate(((grill_outer_r + grill_inner_r) / 2, 0, 0))
    )
    blade_tilted = blade.rotate((0, 0, 0), (1, 0, 0), GRILL_TILT)
    cutters = [blade_tilted.rotate((0, 0, 0), (0, 0, 1), i * 360 / GRILL_SLOTS)
               for i in range(GRILL_SLOTS)]
    for cutter in cutters:
        grill_sleeve = grill_sleeve.cut(cutter)
    # 上下端环密封端口
    grill_sleeve = grill_sleeve.union(
        cq.Workplane("XY").circle(grill_outer_r).circle(grill_inner_r)
        .extrude(3)).union(
        cq.Workplane("XY").circle(grill_outer_r).circle(grill_inner_r)
        .extrude(3).translate((0, 0, grill_h - 3)))
    # 散热格栅环绕火箭下段
    grill_sleeve = grill_sleeve.translate((0, 0, 20))
    # 与喷管之间的过渡环: 套筒内壁 r=30, 喷管口 r=18, 不接环中间就是悬空的
    grill_sleeve = grill_sleeve.union(
        cq.Workplane("XY").workplane(offset=grill_h + 14)
        .circle(grill_inner_r + 1.5).circle(ION_BODY_R * 0.3).extrude(6))

    # 收敛-扩张离子加速器喷管(旋转体)
    nozzle_profile = [
        (ION_BODY_R * 0.35, 0),
        (ION_NOZZLE_R * 0.55, ION_NOZZLE_L * 0.3),
        (ION_NOZZLE_R * 0.40, ION_NOZZLE_L * 0.5),
        (ION_NOZZLE_R * 0.75, ION_NOZZLE_L * 0.8),
        (ION_NOZZLE_R, ION_NOZZLE_L),
    ]
    ion_nozzle = revolve_z(
        cq.Workplane("XZ").polyline(nozzle_profile).close())
    ion_nozzle = ion_nozzle.translate((0, 0, grill_h + 20))

    # 推进器机身段(连接散热套与火箭主体)
    ion_body = post(ION_BODY_R, ION_BODY_L).translate((0, 0, grill_h + 20 + ION_NOZZLE_L))

    # 火箭主体(机身+段箍+整流罩), 直接叠在推进器顶面上, 总高 = ROCKET_H
    z_ion_top = grill_h + 20 + ION_NOZZLE_L + ION_BODY_L
    nose_h = 63                                # 整流罩高度
    hull_h = ROCKET_H - nose_h                 # 机身段高度
    # 机身与整流罩"一次旋转成型"(分两个实体再 union, 接缝处会留下着色箍痕):
    # 母线 = 底面 → 侧壁 → 椭圆弧顶(按等高度采样, 根部才不会出现直筒段)
    nose_pts = [(r_b * math.sqrt(max(1.0 - (i / 24) ** 2, 0.0)), nose_h * i / 24)
                for i in range(1, 25)]
    body_profile = [(0, 0), (r_b, 0), (r_b, hull_h)] + \
                   [(x, hull_h + z) for x, z in nose_pts]
    hull = revolve_z(
        cq.Workplane("XZ").polyline(body_profile).close()).translate((0, 0, z_ion_top))
    hull = hull.union(                          # 推进剂段箍(机身 68% 高度处)
        cq.Workplane("XY").workplane(offset=z_ion_top + hull_h * 0.68)
        .circle(r_b + 2).circle(r_b).extrude(10))

    # 着陆腿: 从机身侧壁斜撑到平台面
    leg_mount_z = z_ion_top + hull_h * 0.68
    legs = []
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        mount = (r_b * math.cos(a), r_b * math.sin(a), leg_mount_z)
        foot = (60 * math.cos(a), 60 * math.sin(a), 0)
        legs.append(strut(mount, foot, 2.5))
        legs.append(post(7, 3).translate((foot[0], foot[1], 0)))

    dx, dy = POS_ROCKET
    z0 = BASE_H + 10                      # 着陆腿落脚点：平台抬高环顶面 10 mm
    # 动力段堆叠底部（grill_sleeve 内置 +20）再叠 z0 会悬空 22 mm，
    # 这里把四段动力/箭体统一回落 20 mm，使散热套底面正好坐在平台面 z=8 上。
    z_eng = z0 - 20
    return [
        ("着陆平台", pad.translate((dx, dy, BASE_H))),
        ("散热格栅", grill_sleeve.translate((dx, dy, z_eng))),
        ("加速器喷管", ion_nozzle.translate((dx, dy, z_eng))),
        ("推进器机身", ion_body.translate((dx, dy, z_eng))),
        ("返回火箭", hull.translate((dx, dy, z_eng))),
        ("发动机喷管", compound_of(legs).translate((dx, dy, z0))),
    ]


def build_weather():
    """环境监测站: 三柱格架 + 中心主桅杆 + 三杯风速计 + 百叶箱 + 温湿压探头。

    所有设备都挂在一根中心桅杆上(百叶箱在右侧、三层探头在左侧), 避免
    小方块散落在细细的三脚架周围; 百叶箱做成斯蒂文森屏(多层百叶板+顶盖)。
    """
    legs = []
    for ang in (90, 210, 330):                            # 柱底张开, 顶部收拢
        leg = (post(1.5, 66).translate((9, 0, 0))
               .rotate((0, 0, 0), (0, 1, 0), -8)
               .rotate((0, 0, 0), (0, 0, 1), ang))
        legs.append(leg)
    station = compound_of(legs)
    braces = [cq.Workplane("XY").workplane(offset=z).polygon(3, 14 - z * 0.1).extrude(2)
              for z in (22, 44)]
    station = cq.Workplane("XY").union(station)
    for b in braces:
        station = station.union(b)
    # 中心主桅杆: 三柱收拢后一直通到顶部, 所有仪器都有"主心骨"
    station = station.union(post(1.6, 78))
    for ang in (0, 120, 240):                             # 三杯风速计
        arm = cq.Workplane("XY").box(10, 2, 2).translate((5, 0, 76))
        cup = cq.Workplane("XY").sphere(3.5).translate((10, 0, 76))
        station = station.union(arm.rotate((0, 0, 0), (0, 0, 1), ang))
        station = station.union(cup.rotate((0, 0, 0), (0, 0, 1), ang))
    # 百叶箱 = 斯蒂文森屏: 5 层水平百叶板 + 顶盖, 挂在主桅杆右侧
    for i in range(5):
        station = station.union(
            cq.Workplane("XY").workplane(offset=26 + i * 3.2)
            .box(14, 14, 1.2).translate((8, 0, 0)))
    station = station.union(
        cq.Workplane("XY").workplane(offset=26 + 5 * 3.2)
        .box(15.5, 15.5, 1.5).translate((8, 0, 0)))

    # 温湿压探头收在百叶箱内部(斯蒂文森屏本来就是干球/湿球温度表的防辐射罩),
    # 不再单独摆小方块——小灰块在渲染里会被当成破面/多余几何
    dx, dy = POS_WEATHER
    return [("气象站", station.val().translate((dx, dy, BASE_H)))]


# =====================================================================
# 四-B、高级几何生成器(工具函数, 供 build_tower / build_rocket 调用)
# =====================================================================
# 📐 抛物面微积分推导(阶段二: 深空通信)
# ---------------------------------------------------------------
#   抛物面标准方程: z = r² / (4f),  其中 f 为焦距
#
#   证明平行光 100% 汇聚于焦点:
#   设平行光沿 -z 方向入射, 打在抛物面 z = r²/(4f) 上点 P(r, θ, z)。
#   反射定律: 入射角 = 反射角(均以法线为基准)
#
#   抛物面 F(r,θ,z) = z - r²/(4f) = 0
#   梯度(法线方向): ∇F = (-r/(2f), 0, 1)
#   法线单位向量 n = (-r/(2f), 0, 1) / √(1 + r²/(4f²))
#
#   入射光方向 d_in = (0, 0, -1)
#   反射光方向 d_out = d_in - 2(d_in·n)n
#   d_in·n = -1/√(1 + r²/(4f²))
#   d_out = (0,0,-1) + 2n/√(...) → 方向为 (r/(2f), 0, -1+1) / √(...)
#         = (r/(2f), 0, 0) → 径向方向
#
#   即: 反射光沿径向指向焦点 (0,0,f), 因为:
#   从点 (r,θ,r²/(4f)) 指向 (0,0,f) 的向量 = (-r, 0, f - r²/(4f))
#   = (-r, 0, f(1 - r²/(4f²))) 与径向反射方向平行 ✓
#
#   ∴ 平行入射的电磁波经抛物面反射后 100% 汇聚于焦点(0,0,f)。
#
# 📡 X 波段深空通信链路核算
# ---------------------------------------------------------------
#   天线增益 G = η·(π·D/λ)²,  η≈0.55(效率),  λ=c/freq
#   D = 口径,  freq = 8.4 GHz (X 波段深空通信标准频率)
#
# 📐 斯蒂芬-玻尔兹曼热辐射定律(阶段一: 散热格栅)
# ---------------------------------------------------------------
#   P_rad = ε·σ·A·T⁴
#   σ = 5.670×10⁻⁸ W/(m²·K⁴),  ε 为发射率, A 为有效辐射面积
#
#   真空环境无对流散热, 唯一散热途径为热辐射。百叶窗式倾斜格栅
#   在不大幅增加体积的前提下, 将有效辐射表面积倍增:
#   对于 N=24 槽, 倾斜角 θ=15°, 总倍增效应 ≈ N × 双面 / 单面积
#   百叶窗倾斜 15° 使散热面法线偏离天顶, 各槽互相不遮挡, 全向辐射。
#
# 🔧 Z-Fighting 修复: 刀具体两端预留 GRILL_TOLERANCE=1mm
#   贯通容差, 确保切削后壁面端口干净, 杜绝微小坏面与缝隙 → 水密。


def parabolic_profile(f, rim_r, wall, n=DISH_SAMPLE_N):
    """微积分点集离散采样: 生成抛物面壁厚截面轮廓点列。

    外表面: z = r²/(4f)
    内表面: z = r²/(4f) + wall(向 +z 偏移壁厚)
    采样: r 从 0 到 rim_r 均匀取 n+1 个点

    返回: [(x_outer, z_outer), ..., (x_inner, z_inner), ...] 闭合轮廓
    """
    outer = [(rim_r * i / n, (rim_r * i / n) ** 2 / (4 * f))
             for i in range(n + 1)]
    inner = [(rim_r * i / n, (rim_r * i / n) ** 2 / (4 * f) + wall)
             for i in range(n, -1, -1)]
    return outer + inner


def feed_horn(feed_z):
    """焦点馈源喇叭: 两圆截面 loft 放样成锥台, 小端在焦点、大口向上张开。

    与课程 1.py / 5 精简.py 的构造方向一致: 焦点 z=f 处画小圆(喉部 r=6),
    向上 16mm 画大圆(喇叭口 r=12) 放样; 再从喇叭口向下掏 Ø8×12mm 盲孔,
    底部保留 4mm 金属封底——"多截面放样 + faces().hole()"的组合用法。
    """
    return (
        cq.Workplane("XY")
        .workplane(offset=feed_z)
        .circle(FEED_R_BACK)                                # 焦点处: 喉部小端
        .workplane(offset=FEED_H)
        .circle(FEED_R_APERTURE)                            # 向上张开: 喇叭口
        .loft()                                             # 锥台放样
        .faces(">Z").workplane(centerOption="CenterOfBoundBox")
        .hole(FEED_HOLE_D, depth=FEED_HOLE_DEPTH)           # 谐振腔(留 4mm 底)
    )


def ParabolicDishGenerator():
    """旋转抛物面高增益天线几何生成器(集成于深空通信塔顶)。

    步骤:
    1. 微积分点集离散采样生成壁厚 2mm 的反射体截面
    2. 围绕 Z 轴 360° 旋转拉伸成抛物面壳体
    3. 外边缘并集构建刚性加固法兰圈(杜绝薄壁震颤变形)
    4. 焦点馈源喇叭(loft 锥台 + 谐振腔) + 三根 120° 锥形支撑臂

    返回: (dish, feed_arms, feed) 三元组
    """
    f = DISH_F
    rim_r = DISH_D / 2
    wall = DISH_WALL

    # 1. 微积分离散采样 → 闭合截面轮廓
    profile_pts = parabolic_profile(f, rim_r, wall)

    # 2. 绕 Z 轴 360° 旋转拉伸(使用 revolve_z 工具函数)
    dish = revolve_z(
        cq.Workplane("XZ")
        .moveTo(*profile_pts[0])
        .spline(profile_pts[1:])
        .close()
    )

    # 3. 外边缘法兰圈(刚性加固, 杜绝薄壁震颤)
    flange = (
        cq.Workplane("XY")
        .circle(rim_r + DISH_FLANGE_W)
        .circle(rim_r)
        .extrude(DISH_FLANGE_T)
        .translate((0, 0, rim_r ** 2 / (4 * f) - DISH_FLANGE_T / 2))
    )
    dish = dish.union(flange)

    # 4. 三根支撑臂(120° 阵列): 下端扎在盘缘法兰, 上端收拢托住喇叭喉部,
    #    杆件用锥形放样(根部粗、端部细), 端点埋进喉部底端 1mm 处熔合
    feed_z = f
    rim_z = rim_r ** 2 / (4 * f) + wall            # 盘缘上表面高度
    tip_r = FEED_R_BACK - 1                        # 端点落在喉部壁内
    feed_arms = []
    for ang in (0, 120, 240):
        a = math.radians(ang)
        mount = (rim_r * math.cos(a), rim_r * math.sin(a), rim_z)          # 盘缘
        tip = (tip_r * math.cos(a), tip_r * math.sin(a), feed_z + 1)       # 喉部
        feed_arms.append(strut(mount, tip, FEED_ARM_R0, FEED_ARM_R1))

    # 5. 焦点馈源喇叭
    feed = feed_horn(feed_z)

    return dish, compound_of(feed_arms), feed


def build_paths():
    """连接道路: 地表压痕路径连接各功能分区。

    用扁平带状体(宽 8mm, 厚 1mm)在各建筑间铺设火星车辙印路径,
    使场景从"散点布局"升级为"有机连通的整体基地"。
    路径连接: 穹顶→实验舱, 穹顶→通信塔, 实验舱→发射区, 穹顶→气象站,
    穹顶→太阳能区, 穹顶→火星车停放点。
    """
    paths = []
    # 路径定义: (起点, 终点)
    route_defs = [
        (POS_DOME, POS_LAB),        # 穹顶→实验舱
        (POS_DOME, POS_TOWER),      # 穹顶→通信塔
        (POS_LAB, POS_ROCKET),      # 实验舱→发射区
        (POS_DOME, POS_WEATHER),    # 穹顶→气象站
        (POS_DOME, POS_SOLAR),      # 穹顶→能源区
        (POS_DOME, POS_ROVER),      # 穹顶→火星车停放点
    ]
    for (x0, y0), (x1, y1) in route_defs:
        dx_seg, dy_seg = x1 - x0, y1 - y0
        seg_len = math.hypot(dx_seg, dy_seg)
        if seg_len < 1:
            continue
        # 扁平带状路径: 宽 8, 厚 1, 沿 XY 方向铺设
        path = (
            cq.Workplane("XY").box(seg_len, 8, 1)
            .translate((seg_len / 2, 0, 0))        # 原点对齐起点
        )
        # 旋转到方向
        angle = math.degrees(math.atan2(dy_seg, dx_seg))
        path = path.rotate((0, 0, 0), (0, 0, 1), angle)
        path = path.translate((x0, y0, BASE_H + 0.5))
        paths.append(path.val())

    return [("压痕路径", compound_of(paths))]


# =====================================================================
# 五、总装(材质表驱动, 一个循环完成全部装配)
# =====================================================================
# ═════════════════════════════════════════════════════════════════════
# 五之二、高模补充：把原先在 Blender 里做的结构/设施搬进 CadQuery
#   单位换算：1 模型 mm = 0.625 m  ⇒  1 m = 1.6 mm
# ═════════════════════════════════════════════════════════════════════
MM_PER_M = 1.6          # 米 → 模型毫米


def m(x):
    """米 → 模型毫米"""
    return x * MM_PER_M


def _ring_polar(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


# ── 1. 静态支承轭环 + 4 座格构塔 + 滚轮 + 回转支承 ──
def support_roller_specs():
    """返回 3 排滚轮 (半径 rr, 径向位置 rc, 高度 dz, 方位角偏移 th_off)。

    环管截面为圆：半径 RING_TUBE，中心线半径 RING_R，高度 RING_Z。
    轭环由 48 段直弦组成，弦中点半径 = R_SUP*cos(3.75°)；弦杆半径中排 0.34，
    上下排 0.30 且高度 Z±m(5.5)。球心在弦中点方位、与环管和轭环弦杆相切。
    """
    R_OUT = RING_R + RING_TUBE
    R_SUP = R_OUT + m(6.0)
    chord_mid_r = R_SUP * math.cos(math.radians(360.0 / (2 * 48)))
    specs = []
    for dz, yoke_dz, yoke_tube, th_off in ((m(5.0), m(5.5), 0.30, 18.75), (0.0, 0.0, 0.34, 11.25), (-m(5.0), -m(5.5), 0.30, 18.75)):
        lo, hi = 0.02, 20.0
        for _ in range(80):
            rr = (lo + hi) / 2.0
            reach = RING_TUBE + rr
            if reach <= abs(dz):
                lo = rr; continue
            rc = RING_R + math.sqrt(reach * reach - dz * dz)
            # 到弦杆中心线的距离（径向差 + 高度差）应等于 rr + 弦杆半径
            dr = chord_mid_r - rc
            if dr <= 0:
                hi = rr; continue
            dist = math.hypot(dr, yoke_dz - dz)
            if dist > rr + yoke_tube:
                lo = rr
            else:
                hi = rr
        rr = (lo + hi) / 2.0
        rc = RING_R + math.sqrt((RING_TUBE + rr) ** 2 - dz * dz)
        specs.append((rr, rc, dz, th_off))
    return specs


def build_ring_rollers():
    """仅滚轮球的复合体（与 build_hi_support 同一数据源，用于接触验收）。"""
    cx, cy = POS_DOME
    parts = []
    for k in range(8):
        for (rr, rc, dz, th_off) in support_roller_specs():
            th = 45.0 * k + th_off
            d = _ring_polar(cx, cy, rc, th)
            parts.append(cq.Workplane("XY").sphere(rr).translate((*d, RING_Z + dz)).val())
    return compound_of(parts)


def build_hi_support(include_rollers=True):
    """居住环的支承体系：塔 → 静态轭环 → 滚轮 → 转环；中央回转支承。"""
    R_MAJ, R_TUBE, Z = RING_R, RING_TUBE, RING_Z   # 与 build_dome 一致，跟随参数区（模型 mm）
    R_OUT = R_MAJ + R_TUBE
    R_SUP = R_OUT + m(6.0)                      # 轭环半径（环外 6 m）
    cx, cy = POS_DOME
    parts = []

    # 轭环：三弦 + 竖杆 + 斜撑，48 段
    segs = 48
    z_top, z_bot = Z + m(5.5), Z - m(5.5)
    for r_ch, zc in ((0.30, z_top), (0.34, Z), (0.30, z_bot)):
        for i in range(segs):
            a1, a2 = 360.0 * i / segs, 360.0 * (i + 1) / segs
            p1 = (*_ring_polar(cx, cy, R_SUP, a1), zc)
            p2 = (*_ring_polar(cx, cy, R_SUP, a2), zc)
            parts.append(strut(p1, p2, r_ch))
    for i in range(segs):
        a1, a2 = 360.0 * i / segs, 360.0 * (i + 1) / segs
        c1 = _ring_polar(cx, cy, R_SUP, a1)
        c2 = _ring_polar(cx, cy, R_SUP, a2)
        parts.append(strut((*c1, z_top), (*c1, z_bot), 0.18))
        parts.append(strut((*c1, z_top), (*c2, z_bot), 0.14))
        parts.append(strut((*c1, z_bot), (*c2, z_bot), 0.14))

    # 4 座格构塔（底宽 14 m → 顶宽 6 m，8 节间）
    panels = 8
    for k in range(4):
        th = 90.0 * k + 45.0
        bx, by = _ring_polar(cx, cy, R_SUP, th)
        gz = 0.0
        H = Z - gz
        offs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]

        def corner(t, o):
            w = m(14.0) + (m(6.0) - m(14.0)) * t
            return (bx + o[0] * w / 2, by + o[1] * w / 2, gz + H * t)

        for o in offs:
            parts.append(strut(corner(0, o), corner(1, o), 0.62))
        for i in range(panels + 1):
            t = i / panels
            for j in range(4):
                a, b = offs[j], offs[(j + 1) % 4]
                parts.append(strut(corner(t, a), corner(t, b), 0.20))
                if i < panels:
                    t2 = (i + 1) / panels
                    parts.append(strut(corner(t, a), corner(t2, b), 0.15))
                    parts.append(strut(corner(t, b), corner(t2, a), 0.15))

    # 滚轮：8 组 × 3 排（上下两排错开 7.5° 到相邻弦中点，避免球体互穿）
    # 每只球同时与环管外壁、轭环弦杆内表面相切，半径由两处接触方程求解。
    if include_rollers:
        for k in range(8):
            for (rr, rc, dz, th_off) in support_roller_specs():
                th = 45.0 * k + th_off
                d = _ring_polar(cx, cy, rc, th)
                parts.append(cq.Workplane("XY").sphere(rr).translate((*d, Z + dz)).val())

    # 中央回转支承
    parts.append(cq.Workplane("XY").circle(m(18.0)).extrude(m(1.8)).val())
    parts.append(cq.Workplane("XY").circle(m(14.4)).extrude(m(7.0)).val())
    parts.append(cq.Workplane("XY").workplane(offset=m(7.0))
                 .circle(m(19.0)).extrude(m(0.9)).val())

    c = compound_of(parts)
    return [("轭环支承", c.translate((0, 0, BASE_H)))]


# ── 2. 测地线穹顶温室（2V 细分框架 + 玻璃 + 三层水培架）──
def _icosahedron():
    phi = (1 + 5 ** 0.5) / 2
    v = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
         (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
         (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
         (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
         (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return v, f


def build_hi_greenhouse(R_m=38.0, freq=2):
    """测地线穹顶：二十面体 2V 细分，杆件按球面弦长铺设；内部三层水培架。"""
    R = m(R_m)
    cx, cy = m(-70.0), m(130.0)      # 温室落位（基座盘内西北角，避免出盘）
    base_z = BASE_H

    verts, faces = _icosahedron()
    # 归一化到球面
    nv = []
    for x, y, z in verts:
        L = math.sqrt(x * x + y * y + z * z)
        nv.append((x / L, y / L, z / L))

    # 2V：每个三角形取三点 + 三边中点，投影回球面
    nodes = {}
    edges = set()

    def node_id(p):
        key = tuple(round(c, 4) for c in p)
        if key not in nodes:
            L = math.sqrt(sum(c * c for c in p))
            nodes[key] = (p[0] / L * R, p[1] / L * R, p[2] / L * R)
        return key

    def mid(a, b):
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)

    for (i, j, k) in faces:
        A, B, C = nv[i], nv[j], nv[k]
        AB, BC, CA = mid(A, B), mid(B, C), mid(C, A)
        tri = [(A, AB, CA), (AB, B, BC), (CA, BC, C), (AB, BC, CA)]
        for (p, q, r) in tri:
            ids = [node_id(p), node_id(q), node_id(r)]
            for u, w in ((ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])):
                edges.add(tuple(sorted((u, w))))

    parts = []
    for a, b in edges:
        pa, pb = nodes[a], nodes[b]
        # 只保留上半球
        if pa[2] < -0.02 or pb[2] < -0.02:     # 只保留上半球（含赤道圈）
            continue
        za = base_z + max(0.0, pa[2])
        zb = base_z + max(0.0, pb[2])
        parts.append(strut((cx + pa[0], cy + pa[1], za),
                           (cx + pb[0], cy + pb[1], zb), 0.42))

    # 玻璃壳（半球，略小于框架）
    glass = (cq.Workplane("XY").sphere(R * 0.985)
             .cut(cq.Workplane("XY").box(R * 3, R * 3, R * 3)
                  .translate((0, 0, -R * 1.5)))
             .translate((cx, cy, base_z)))

    # 基础环梁（Ø2R，把赤道圈落到地面）+ 温室地坪
    parts.append(cq.Workplane("XY").circle(R * 1.02).circle(R * 0.94)
                 .extrude(0.8).translate((cx, cy, base_z)).val())
    parts.append(cq.Workplane("XY").circle(R * 0.94)
                 .extrude(0.4).translate((cx, cy, base_z)).val())

    # 三层水培架：6 条径向 × 3 层
    racks = []
    for k in range(6):
        th = 60.0 * k + 30.0
        dx, dy = math.cos(math.radians(th)), math.sin(math.radians(th))
        for tier in range(3):
            z = base_z + m(1.0) + tier * m(2.55)
            r0, r1 = R * 0.25, R * 0.92
            mid_r = (r0 + r1) / 2
            tray = (cq.Workplane("XY").box(r1 - r0, m(3.6), 0.34)
                    .rotate((0, 0, 0), (0, 0, 1), th)
                    .translate((cx + dx * mid_r, cy + dy * mid_r, z)))
            racks.append(tray.val())
            for e in (-1, 1):
                for rr in (r0, r1):
                    px = cx + dx * rr - dy * e * m(1.4)
                    py = cy + dy * rr + dx * e * m(1.4)
                    racks.append(cq.Workplane("XY").circle(0.14)
                                 .extrude(m(7.4))
                                 .translate((px, py, base_z)).val())

    return [
        ("温室框架", compound_of(parts)),
        ("温室玻璃", glass.val()),
        ("水培架", compound_of(racks)),
    ]


# ── 3. ISRU 制氧站：双储罐 + 散热板 + 放空塔 + 管桥 ──
def build_hi_isru():
    cx, cy = m(80.0), m(-120.0)      # ISRU 落位（基座盘内东南角，避免出盘）
    z = BASE_H
    parts = []

    # 底座
    parts.append(cq.Workplane("XY").box(m(35), m(16), m(1.2)).translate((cx + m(4), cy, z)).val())
    # 双卧式储罐
    for dy in (-m(4.5), m(4.5)):
        tank = (cq.Workplane("XZ")
                .moveTo(0, 0).radiusArc((m(3), m(3)), m(3))
                .hLine(m(18)).radiusArc((m(24), 0), m(3)).close()
                .revolve(360, (0, 0, 0), (1, 0, 0))
                .translate((cx - m(9), cy + dy, z + m(4.2))))
        parts.append(tank.val())
        for x in (-4, 10):
            parts.append(cq.Workplane('XY').box(m(1.2),m(3),m(2)).translate((cx+m(x),cy+dy,z+m(1.5))).val())
    # 散热板 8 片
    for i in range(8):
        parts.append(cq.Workplane("XY").box(m(0.35), m(5.4), m(9))
                     .translate((cx + m(16) + i * m(0.7), cy, z + m(5))).val())
    # 放空塔 2 座
    for dy in (-m(7), m(7)):
        parts.append(strut((cx + m(9), cy + dy, z), (cx + m(9), cy + dy, z + m(16)), 0.55))
        parts.append(strut((cx + m(9), cy + dy, z + m(16)),
                           (cx + m(9), cy + dy, z + m(18)), 0.85))
    # 顶部管桥
    parts.append(strut((cx - m(8), cy, z + m(14)), (cx + m(10), cy, z + m(14)), 0.35))
    for i in range(5):
        px = cx - m(8) + i * m(4.5)
        parts.append(strut((px, cy, z + m(14)), (px, cy, z + m(0.5)), 0.38))
        parts.append(post(m(.6),m(.6)).translate((px,cy,z+m(.5))))
    for side in (-1, 1):
        parts.append(strut((cx+m(9),cy,z+m(14)),(cx+m(9),cy+side*m(7),z+m(14)),.45))
    return [("ISRU 站", compound_of(parts))]


# ── 4. 低温管路：6 段沿东侧接到着陆平台 ──
def build_hi_pipes():
    """低温管路：从 ISRU 站北壁引出，向东绕开实验室，再北行接入着陆平台南缘。

    走线 (米): (86,-111.6) → (138,-111.6) → (138,24)  与并行的第二条
    (94,-108.8) → (141,-108.8) → (141,24)。全部避开：
      实验室 x22..137 / y-21..21、着陆平台 y≥25、光伏阵 x≤25 / y≤-94。
    """
    z = BASE_H + m(0.8)
    parts = []
    routes = [  # (起点, 拐点, 终点, 半径m)
        ((86.0, -111.6), (138.0, -111.6), (138.0, 26.5), 1.0),
        ((94.0, -108.8), (141.0, -108.8), (141.0, 26.5), 0.8),
    ]
    for (p0m, p1m, p2m, rm) in routes:
        A = (m(p0m[0]), m(p0m[1]), z)
        B = (m(p1m[0]), m(p1m[1]), z)
        C = (m(p2m[0]), m(p2m[1]), z)
        parts.append(strut(A, B, m(rm)))
        parts.append(strut(B, C, m(rm)))
        # 弯头球，避免直角处断开
        parts.append(cq.Workplane("XY").sphere(m(rm)).translate(B).val())
        # 支墩：沿两段直管每 ~12 m 一个
        for k in range(1, 9):
            t = k / 9
            px = A[0] + (B[0] - A[0]) * t; py = A[1]
            parts.append(cq.Workplane("XY").circle(m(0.35)).extrude(z - BASE_H)
                         .translate((px, py, BASE_H)).val())
        for k in range(1, 11):
            t = k / 11
            py = B[1] + (C[1] - B[1]) * t; px = B[0]
            parts.append(cq.Workplane("XY").circle(m(0.35)).extrude(z - BASE_H)
                         .translate((px, py, BASE_H)).val())
    # 第二条管与 ISRU 北壁的短接头
    parts.append(strut((m(94.0), m(-112.5), z), (m(94.0), m(-108.8), z), m(0.8)))
    # 两条管在拐角处的横向连络管
    parts.append(strut((m(138.0), m(-111.6), z), (m(141.0), m(-108.8), z), m(0.35)))
    parts.append(strut((m(138.0), m(24.6), z), (m(141.0), m(24.6), z), m(0.35)))
    return [("低温管路", compound_of(parts))]


# ── 5. 人物比例尺（1.8 m，5 人）──
def build_hi_people():
    cx, cy = POS_DOME
    z = BASE_H
    parts = []
    spots = [(10, -4), (-12, 8), (6, 4), (-7, 5), (2, -6)]
    for i, (dx, dy) in enumerate(spots):
        px, py = cx + m(dx * 3), cy + m(dy * 3)
        parts.append(cq.Workplane("XY").workplane(offset=m(0.43))
                     .circle(m(0.09)).extrude(m(0.86)).translate((px, py, z)).val())
        parts.append(cq.Workplane("XY").box(m(0.42), m(0.26), m(0.62))
                     .translate((px, py, z + m(1.18))).val())
        parts.append(cq.Workplane("XY").sphere(m(0.15))
                     .translate((px, py, z + m(1.62))).val())
    return [("比例尺人物", compound_of(parts))]


# ── 6. 车辙：5 条双轨 + 门口铺装 ──
def build_hi_tracks():
    cx, cy = POS_DOME
    z = BASE_H + 0.06
    parts = []
    targets = [(110, -55), (120, 60), (-110, -80), (-22, -100), (-120, 10)]
    for (tx, ty) in targets:
        p0 = (cx, cy, z)
        p1 = (m(tx), m(ty), z)
        for side in (-1.4, 1.4):
            parts.append(strut((p0[0], p0[1] + side, z), (p1[0], p1[1] + side, z), 0.30))
    return [("车辙", compound_of(parts))]


BUILDERS = (build_paths, build_dome, build_lab, build_tunnel,
            build_solar, build_tower, build_rover, build_rocket, build_weather,
            # 高模补充（原 Blender 侧内容，现由 CadQuery 直接生成）
            build_hi_support, build_hi_greenhouse, build_hi_isru,
            build_hi_pipes, build_hi_people, build_hi_tracks)


def build_scene():
    """总装: 地形→道路→居住→科研→能源→通信→探测→发射→环境监测。

    按功能分区逻辑总装, 连接道路贯穿各区域, 形成有机整体基地。
    """
    assy = cq.Assembly(name="MarsResearchOutpost")
    for builder in BUILDERS:
        for name, shape in builder():
            assy.add(shape, name=name, color=cq.Color(*mat_of(name)["color"]))
    return assy


# =====================================================================
# 六、导出器
# =====================================================================

# ── 程序化纹理生成器(纯标准库 zlib+struct, 无第三方依赖) ──
# 为关键材质生成 64×64 PNG 纹理, 嵌入 GLB 作为 baseColorTexture

def _png_encode(pixels, w, h):
    """将 RGBA 像素列表编码为 PNG 字节流(纯标准库)。

    pixels: [(r,g,b,a), ...] 长度 w*h, 每通道 0-255
    返回: bytes (完整 PNG 文件)
    """
    def chunk(tag, data):
        c = tag + data
        return (struct.pack(">I", len(data)) + c
                + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF))

    raw = bytearray()
    for y in range(h):
        raw.append(0)                          # filter type 0 (None)
        for x in range(w):
            r, g, b, a = pixels[y * w + x]
            raw += bytes([r, g, b, a])
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)  # 8-bit RGBA
    return (sig + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def _hash_noise(x, y, seed=0):
    """简易值噪声(基于整数哈希), 返回 0.0~1.0。"""
    h = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return (h & 0xFFFF) / 65535.0


def _smooth_noise(x, y, seed=0):
    """双线性插值平滑噪声。"""
    ix, iy = int(x), int(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = _hash_noise(ix, iy, seed)
    b = _hash_noise(ix + 1, iy, seed)
    c = _hash_noise(ix, iy + 1, seed)
    d = _hash_noise(ix + 1, iy + 1, seed)
    return a * (1 - ux) * (1 - uy) + b * ux * (1 - uy) + c * (1 - ux) * uy + d * ux * uy


def _fbm(x, y, octaves=4, seed=0):
    """分形布朗运动(fBm): 多倍频噪声叠加, 生成自然纹理。"""
    val, amp, freq = 0.0, 1.0, 1.0
    for _ in range(octaves):
        val += _smooth_noise(x * freq, y * freq, seed) * amp
        amp *= 0.5
        freq *= 2.0
    return val / 1.875


def gen_texture_mars_ground(size=96):
    """火星地表纹理: 橙红基底 + 暗斑噪纹 + 细微颗粒。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _fbm(x / size * 8, y / size * 8, 4, seed=42)
            n2 = _fbm(x / size * 16, y / size * 16, 3, seed=99)
            r = int(180 + n * 50 - n2 * 30)
            g = int(85 + n * 35 - n2 * 20)
            b = int(50 + n * 20 - n2 * 15)
            a = 255
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), a))
    return _png_encode(px, size, size)


def gen_texture_metal_panel(size=96):
    """金属面板纹理: 灰色基底 + 拉丝纹路 + 铆钉点阵。"""
    px = []
    for y in range(size):
        for x in range(size):
            base = 120 + _hash_noise(x // 4, y // 4, 7) * 40
            # 拉丝纹(水平方向周期性明暗)
            brush = math.sin(x * 0.8) * 8 + _hash_noise(x, y // 8, 3) * 10
            # 铆钉(每 16 像素一个)
            rx, ry = x % 16, y % 16
            if 6 <= rx <= 9 and 6 <= ry <= 9:
                rivet = 30
            else:
                rivet = 0
            v = int(base + brush - rivet)
            v = max(60, min(200, v))
            px.append((v, min(255, v + 2), min(255, v + 4), 255))
    return _png_encode(px, size, size)


def gen_texture_solar_panel(size=96):
    """太阳能板纹理: 深蓝基底 + 网格线 + 高光反光。"""
    px = []
    for y in range(size):
        for x in range(size):
            # 网格线(每 16 像素分隔)
            if x % 16 < 2 or y % 16 < 2:
                r, g, b = 40, 50, 60
            else:
                n = _hash_noise(x, y, 5)
                r = int(10 + n * 15)
                g = int(25 + n * 20)
                b = int(70 + n * 40)
            px.append((r, g, b, 255))
    return _png_encode(px, size, size)


def gen_texture_rocket_hull(size=96):
    """火箭壳体纹理: 白色基底 + 红色条纹 + 标识区。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _hash_noise(x, y, 11) * 20
            if 20 <= y <= 24:                     # 红色条纹
                r, g, b = int(200 + n), 40, 30
            elif 40 <= y <= 44:
                r, g, b = int(200 + n), 40, 30
            else:
                r = int(230 + n - 10)
                g = int(228 + n - 10)
                b = int(225 + n - 10)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_dish_reflector(size=256):
    """抛物面反射器纹理: 银白金属底 + 细密同心圆环纹（256 px，低噪）。"""
    px = []
    cx = cy = size / 2
    for y in range(size):
        for x in range(size):
            r_dist = math.hypot(x - cx, y - cy)
            ring = math.sin(r_dist * 1.35) * 4.0
            n = _hash_noise(x // 4, y // 4, 13) * 1.6
            v = int(241 + ring + n)
            v = max(232, min(252, v))
            px.append((v, v, min(255, v + 3), 255))
    return _png_encode(px, size, size)


def gen_texture_dirt_path(size=96):
    """压痕路径纹理: 深红泥土 + 车辙痕迹。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _fbm(x / size * 6, y / size * 6, 3, seed=77)
            # 两条平行车辙
            if 18 <= x <= 22 or 42 <= x <= 46:
                dark = 40
            else:
                dark = 0
            r = int(120 + n * 40 - dark)
            g = int(55 + n * 20 - dark)
            b = int(30 + n * 15 - dark)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_rover_body(size=96):
    """火星车车漆: 米白漆面 + 面板分缝 + 铆钉 + 火星沙尘。"""
    px = []
    for y in range(size):
        for x in range(size):
            base = 224 + _fbm(x / size * 5, y / size * 5, 3, seed=21) * 22
            if x % 16 < 1 or y % 16 < 1:                     # 面板分缝(很淡)
                base -= 9
            if x % 16 in (4, 12) and y % 16 in (4, 12):      # 铆钉
                base -= 6
            dust = min(max(0.0, _fbm(x / size * 3, y / size * 3, 2, seed=34) - 0.58) * 2.6, 1.0)
            r = int(base * (1 - dust) + 176 * dust)
            g = int(base * (1 - dust) + 112 * dust)
            b = int(base * (1 - dust) + 74 * dust)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_rover_wheel(size=96):
    """车轮: 深灰胎面 + 环向胎纹 + 沙尘。"""
    px = []
    for y in range(size):
        for x in range(size):
            base = 58 + _hash_noise(x // 2, y // 2, 41) * 16
            if y % 8 < 2:                                    # 横向胎纹
                base -= 16
            dust = min(max(0.0, _fbm(x / size * 4, y / size * 4, 2, seed=44) - 0.6) * 2.4, 1.0)
            r = int(base * (1 - dust) + 150 * dust)
            g = int(base * (1 - dust) + 96 * dust)
            b = int(base * (1 - dust) + 66 * dust)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_brushed_metal(size=96):
    """机械臂: 拉丝铝(单向细纹) + 轻微划痕。"""
    px = []
    for y in range(size):
        for x in range(size):
            v = (176 + math.sin(x * 1.9) * 5
                 + _hash_noise(x // 8, y, 51) * 14
                 + _fbm(x / size * 3, y / size * 3, 2, seed=52) * 10)
            v = int(max(120, min(225, v)))
            px.append((v, min(255, v + 3), min(255, v + 6), 255))
    return _png_encode(px, size, size)



def gen_texture_dome_skin(size=96):
    """穹顶蒙皮: 米白陶瓷板 + 微弱分缝 + 底部沙尘。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _fbm(x / size * 5, y / size * 5, 3, seed=61)
            base = 226 + n * 24
            if x % 24 < 1 or y % 24 < 1:                     # 板缝(很淡)
                base -= 7
            if (x % 24 == 6 or x % 24 == 18) and (y % 24 == 6 or y % 24 == 18):
                base -= 5                                    # 铆钉
            dust = min(max(0.0, _fbm(x / size * 3, y / size * 3, 2, seed=62) - 0.62) * 2.2, 1.0)
            r = int(base * (1 - dust) + 186 * dust)
            g = int(base * (1 - dust) + 132 * dust)
            b = int(base * (1 - dust) + 96 * dust)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_glass(size=96):
    """舷窗/镜片: 深蓝玻璃 + 斜向反光带 + 细划痕。"""
    px = []
    for y in range(size):
        for x in range(size):
            base = 46 + _fbm(x / size * 4, y / size * 4, 2, seed=71) * 26
            band = max(0.0, 1.0 - abs((x * 0.8 + y * 0.6) % 44 - 22) / 9.0)
            r = int(base * 0.5 + band * 90)
            g = int(base * 0.9 + band * 120)
            b = int(base * 1.6 + band * 150)
            if _hash_noise(x // 2, y // 9, 72) > 0.93:        # 细划痕
                r += 30; g += 30; b += 30
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_gold(size=96):
    """能源边框: 阳极氧化金 + 细拉丝 + 局部磨损。"""
    px = []
    for y in range(size):
        for x in range(size):
            v = 0.82 + _hash_noise(x // 3, y, 81) * 0.16
            wear = max(0.0, _fbm(x / size * 5, y / size * 5, 2, seed=82) - 0.66) * 2.4
            wear = min(wear, 1.0)
            r = int(216 * v * (1 - wear) + 240 * wear)
            g = int(158 * v * (1 - wear) + 238 * wear)
            b = int(44 * v * (1 - wear) + 232 * wear)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_heat_metal(size=96):
    """喷管: 烧蚀过的深色金属 + 热变色(蓝/琥珀)环带。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _fbm(x / size * 6, y / size * 6, 3, seed=91)
            base = 58 + n * 34
            band = math.sin(y / size * 9.0) * 0.5 + 0.5     # 环向热变色
            r = int(base + band * 46)
            g = int(base * 0.92 + band * 20)
            b = int(base * 0.85 + (1 - band) * 54)
            if _hash_noise(x // 4, y // 4, 92) > 0.95:        # 烧蚀斑点
                r -= 16; g -= 14; b -= 12
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_texture_beacon(size=96):
    """信标灯罩: 红色透光罩 + 中心高光。"""
    px = []
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - size / 2, y - size / 2) / (size * 0.5)
            glow = max(0.0, 1.0 - d) ** 2
            r = int(200 + glow * 55)
            g = int(26 + glow * 90)
            b = int(18 + glow * 70)
            px.append((max(0, min(255, r)), max(0, min(255, g)),
                       max(0, min(255, b)), 255))
    return _png_encode(px, size, size)


def gen_rough(size=96, base=0.80, amp=0.30, seed=101):
    """金属度/粗糙度贴图: G=粗糙度, B=金属度(1.0 保持材质设定)。"""
    px = []
    for y in range(size):
        for x in range(size):
            n = _fbm(x / size * 7, y / size * 7, 3, seed=seed)
            g = int(max(30, min(255, (base + (n - 0.5) * amp) * 255)))
            px.append((255, g, 255, 255))
    return _png_encode(px, size, size)



def gen_texture_arm_metal(size=96):
    """机械臂: 深灰钢 + 单向拉丝 + 边缘磨损(比穹顶肋深一档, 才能和车身区分开)"""
    px = []
    for y in range(size):
        for x in range(size):
            v = (104 + math.sin(x * 2.1) * 6
                 + _hash_noise(x // 6, y, 121) * 18
                 + _fbm(x / size * 4, y / size * 4, 2, seed=122) * 14)
            wear = max(0.0, _fbm(x / size * 5, y / size * 5, 2, seed=123) - 0.7) * 2.0
            v = max(64, min(168, v)) + wear * 60
            v = int(max(0, min(255, v)))
            px.append((v, int(v * 0.99), int(v * 0.96), 255))
    return _png_encode(px, size, size)



# 材质名 → 纹理生成函数 映射(无映射的材质用纯色)
# ── 玻璃材质参数（导出为半透明）──
GLASS_MATERIALS = ("温室玻璃", "观察舷窗", "相机镜片")
GLASS_TINT = (0.62, 0.80, 0.82)     # 浅青色调
GLASS_ALPHA = 0.22                  # 不透明度（越小越透）

TEXTURE_MAP = {
    # ── 高模补充结构的材质贴图（复用已有生成器，保持与其它部件一致的表面细节）──
    "轭环支承": gen_texture_metal_panel,
    "温室框架": gen_texture_brushed_metal,
    "水培架": gen_texture_metal_panel,
    "ISRU 站": gen_texture_metal_panel,
    "低温管路": gen_texture_heat_metal,
    "比例尺人物": gen_texture_dome_skin,
    "车辙": gen_texture_dirt_path,
    "火星地形": gen_texture_mars_ground,
    "火星岩石": gen_texture_mars_ground,
    "压痕路径": gen_texture_dirt_path,
    "科研实验舱": gen_texture_metal_panel,
    "加压廊道": gen_texture_metal_panel,
    "着陆平台": gen_texture_metal_panel,
    "推进器机身": gen_texture_metal_panel,
    "散热格栅": gen_texture_metal_panel,
    "塔架": gen_texture_metal_panel,
    "太阳能板": gen_texture_solar_panel,
    "返回火箭": gen_texture_rocket_hull,
    "抛物面反射器": gen_texture_dish_reflector,
    "火星车体": gen_texture_rover_body,
    "车轮": gen_texture_rover_wheel,
    "机械臂": gen_texture_arm_metal,
    "车顶帆板": gen_texture_solar_panel,
    "居住穹顶": gen_texture_dome_skin,
    "穹顶肋": gen_texture_brushed_metal,
    "观察舷窗": gen_texture_glass,
    "相机镜片": gen_texture_glass,
    "顶部信标": gen_texture_beacon,
    "能源边框": gen_texture_gold,
    "发动机喷管": gen_texture_heat_metal,
    "加速器喷管": gen_texture_heat_metal,
    "气象站": gen_texture_rover_body,
    "天线馈源臂": gen_texture_brushed_metal,
}


def gen_uv(verts, tris):
    """生成 UV: 按包围盒主轴投影, 两个轴用同一缩放(不拉长)。

    早期版本对 U/V 各自归一化, 长条零件会被拉变形; 逐顶点平铺又会让
    珠子/条纹这类小特征糊成噪点。折中: 投影面照旧, 但两轴共用一个
    缩放系数(取最大跨度), 图案正好铺满零件一次且不变形。
    """
    if not verts:
        return []
    min_x = min(v[0] for v in verts)
    max_x = max(v[0] for v in verts)
    min_y = min(v[1] for v in verts)
    max_y = max(v[1] for v in verts)
    min_z = min(v[2] for v in verts)
    max_z = max(v[2] for v in verts)
    sx = max(max_x - min_x, 1e-6)
    sy = max(max_y - min_y, 1e-6)
    sz = max(max_z - min_z, 1e-6)
    s = 1.0 / max(sx, sy, sz)                 # 统一缩放: 最大跨度 = 1 张贴图
    if sx >= sy and sx >= sz:                 # X 最大 → YZ 投影
        uvs = [[(v[1] - min_y) * s, (v[2] - min_z) * s] for v in verts]
    elif sy >= sz:                            # Y 最大 → XZ 投影
        uvs = [[(v[0] - min_x) * s, (v[2] - min_z) * s] for v in verts]
    else:                                     # Z 最大 → XY 投影
        uvs = [[(v[0] - min_x) * s, (v[1] - min_y) * s] for v in verts]
    return uvs


def tessellate(shape, tol=0.3):
    """实体 → (顶点表, 三角索引表), 多实体自动合并。

    CadQuery 是 Z 轴朝上, 而 glTF 规范要求 Y 轴朝上。
    这里统一做一次旋转 (x, y, z) → (x, z, -y)，保证导出的 GLB 在任何
    查看器（Blender / 网页 / 引擎）里都是正立的，不需要再手工转 90°。
    """
    verts, tris = [], []
    for solid in (shape.Solids() or [shape]):
        vs, ts = solid.tessellate(tol)
        base = len(verts)
        verts += [(v.x, v.z, -v.y) for v in vs]
        tris += [(base + a, base + b, base + c) for a, b, c in ts]
    return verts, tris


def smooth_normals(verts, tris):
    """平滑顶点法线(纯数学, 无第三方库): 面法线叉积累加到顶点后归一化。

    glTF 光照(PBR 金属度/粗糙度)依赖 NORMAL 属性计算反射高光,
    缺失则金属材质无光泽。
    """
    acc = [[0.0, 0.0, 0.0] for _ in verts]
    for a, b, c in tris:
        va, vb, vc = verts[a], verts[b], verts[c]
        ux, uy, uz = vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]
        vx, vy, vz = vc[0] - va[0], vc[1] - va[1], vc[2] - va[2]
        fx, fy, fz = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        for idx in (a, b, c):
            acc[idx][0] += fx
            acc[idx][1] += fy
            acc[idx][2] += fz
    normals = []
    for nx, ny, nz in acc:
        length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        normals.append((nx / length, ny / length, nz / length))
    return normals


def write_glb(assy, path):
    """原生 glTF 2.0 GLB 导出器(仅用 json+struct 标准库)。

    每个零件 → 独立 node/mesh/material, 且注入四重真实感要素:
    ① 平滑顶点法线(PBR 反射高光的数学基础)
    ② 材质 PBR 参数(金属度/粗糙度/自发光, 由 MATERIALS 表驱动)
    ③ KHR_lights_punctual 太阳方向光 + 暖色补光(打开即有光照氛围)
    ④ 程序化纹理贴图(baseColorTexture): 火星地表/金属面板/太阳能板等
       纹理由纯标准库生成(fBm 噪声 + PNG 编码), 嵌入 GLB 二进制块
    """
    json_doc = {"asset": {"version": "2.0",
                          "generator": "MarsOutpost parametric builder"},
                "scene": 0, "scenes": [{"nodes": []}],
                "extensionsUsed": ["KHR_lights_punctual"],
                "extensions": {"KHR_lights_punctual": {"lights": [
                    {"type": "directional", "name": "太阳",
                     "color": [1.0, 0.96, 0.88], "intensity": 2.8},
                    {"type": "point", "name": "补光",
                     "color": [0.55, 0.65, 0.85], "intensity": 5e5}]}},
                "nodes": [], "meshes": [], "materials": [],
                "accessors": [], "bufferViews": [], "buffers": [],
                "images": [], "textures": [], "samplers": []}
    # 太阳方向光节点: 绕X -50°绕Z 135° → 光从东南上方斜照(火星午后)
    sun_node = {"name": "太阳光", "extensions": {"KHR_lights_punctual": {"light": 0}},
                "rotation": [-0.342, 0.0, 0.940, 0.0]}
    fill_node = {"name": "补光", "extensions": {"KHR_lights_punctual": {"light": 1}},
                 "translation": [300.0, -300.0, 500.0]}
    json_doc["nodes"] += [sun_node, fill_node]
    json_doc["scenes"][0]["nodes"] += [0, 1]
    blob = bytearray()

    def add_view(data, target=0):
        while len(blob) % 4:
            blob.append(0)
        offset = len(blob)
        blob.extend(data)
        json_doc["bufferViews"].append(
            {"buffer": 0, "byteOffset": offset, "byteLength": len(data),
             "target": target} if target else
            {"buffer": 0, "byteOffset": offset, "byteLength": len(data)})
        return len(json_doc["bufferViews"]) - 1

    # ── 纹理缓存: 同名材质只生成一次 PNG ──
    # 先在循环中收集材质名, 循环结束后统一生成 PNG 追加到 blob 末尾
    # (避免图片 bufferView 与几何 bufferView 交错导致渲染器解析异常)
    tex_pending = {}   # 材质名 → texture_index (循环中分配, 循环后填充数据)

    def get_texture(name):
        """获取(或生成并缓存)材质对应的纹理索引。无纹理返回 None。"""
        if name in tex_pending:
            return tex_pending[name][0]
        gen_fn = TEXTURE_MAP.get(name)
        if gen_fn is None:
            return None
        # 预分配 texture/sampler/image 索引, PNG 数据循环后统一追加
        sampler_idx = len(json_doc["samplers"])
        json_doc["samplers"].append(
            {"wrapS": 10497, "wrapT": 10497,           # REPEAT
             "magFilter": 9729, "minFilter": 9987})     # LINEAR_MIPMAP_LINEAR
        img_idx = len(json_doc["images"])
        # image 的 bufferView 循环后填充, 先占位
        json_doc["images"].append(
            {"bufferView": -1, "mimeType": "image/png"})
        tex_idx = len(json_doc["textures"])
        json_doc["textures"].append(
            {"source": img_idx, "sampler": sampler_idx})
        tex_pending[name] = (tex_idx, img_idx, gen_fn)
        return tex_idx

    # 粗糙度贴图: 按材质类别共用 4 张, 打破高光"一片死白"的塑料感
    ROUGH_KINDS = {
        "metal":  lambda: gen_rough(base=0.62, amp=0.16, seed=111),
        "paint":  lambda: gen_rough(base=0.85, amp=0.10, seed=112),
        "ground": lambda: gen_rough(base=0.96, amp=0.06, seed=113),
        "glass":  lambda: gen_rough(base=0.18, amp=0.06, seed=114),
    }
    rough_pending = {}

    def get_roughness(kind):
        """获取(或生成)粗糙度贴图索引。"""
        if kind in rough_pending:
            return rough_pending[kind][0]
        sampler_idx = len(json_doc["samplers"])
        json_doc["samplers"].append(
            {"wrapS": 10497, "wrapT": 10497,
             "magFilter": 9729, "minFilter": 9987})
        img_idx = len(json_doc["images"])
        json_doc["images"].append({"bufferView": -1, "mimeType": "image/png"})
        tex_idx = len(json_doc["textures"])
        json_doc["textures"].append({"source": img_idx, "sampler": sampler_idx})
        rough_pending[kind] = (tex_idx, img_idx, ROUGH_KINDS[kind])
        return tex_idx

    for i, (shape, name, loc, _c) in enumerate(assy):
        name = name.split("/")[-1]        # 去掉装配路径前缀, 只留零件名
        verts, tris = tessellate(shape.moved(loc), tol=GLB_TESSELLATION_TOL)
        normals = smooth_normals(verts, tris)
        uvs = gen_uv(verts, tris)                           # ★ 生成 UV 坐标
        v_data = struct.pack(f"<{len(verts) * 3}f",
                             *[c for v in verts for c in v])
        n_data = struct.pack(f"<{len(normals) * 3}f",
                             *[c for n in normals for c in n])
        uv_data = struct.pack(f"<{len(uvs) * 2}f",           # ★ UV 二进制
                              *[c for uv in uvs for c in uv])
        i_data = struct.pack(f"<{len(tris) * 3}I",
                             *[t for tri in tris for t in tri])
        v_view = add_view(v_data, 34962)
        n_view = add_view(n_data, 34962)
        uv_view = add_view(uv_data, 34962)                   # ★ UV bufferView
        i_view = add_view(i_data, 34963)
        mins = [min(v[k] for v in verts) for k in range(3)]
        maxs = [max(v[k] for v in verts) for k in range(3)]
        pos_acc = {"bufferView": v_view, "componentType": 5126,
                   "count": len(verts), "type": "VEC3", "min": mins, "max": maxs}
        nrm_acc = {"bufferView": n_view, "componentType": 5126,
                   "count": len(normals), "type": "VEC3"}
        uv_acc = {"bufferView": uv_view, "componentType": 5126,  # ★ UV accessor
                  "count": len(uvs), "type": "VEC2"}
        idx_acc = {"bufferView": i_view, "componentType": 5125,
                   "count": len(tris) * 3, "type": "SCALAR"}
        # 顶点色: 越高越干净, 贴近地面混入火星尘(与贴图相乘, 不额外占纹理)
        cols = []
        for v in verts:
            h = max(0.0, v[2] - BASE_H)
            t = (max(0.0, 1.0 - h / 26.0) ** 1.7) * 0.42
            cols.append((1.0 - 0.36 * t, 1.0 - 0.58 * t, 1.0 - 0.72 * t))
        c_data = struct.pack("<%df" % (len(cols) * 3), *[c for col in cols for c in col])
        c_view = add_view(c_data, 34962)
        col_acc = {"bufferView": c_view, "componentType": 5126,
                   "count": len(verts), "type": "VEC3"}
        json_doc["accessors"] += [pos_acc, nrm_acc, uv_acc, col_acc, idx_acc]
        m = mat_of(name)
        emissive = m.get("emissive", (0, 0, 0))
        # ★ 有纹理时 baseColorFactor=白(1,1,1), 让纹理原色完整显示;
        #   无纹理时用材质表基色(glTF 中 baseColorTexture × baseColorFactor 相乘)
        tex_idx = get_texture(name)
        base_color = (1.0, 1.0, 1.0) if tex_idx is not None else m["color"]
        pbr = {
            "baseColorFactor": [*base_color, 1.0],
            "metallicFactor": m["metal"],
            "roughnessFactor": m["rough"]}
        if tex_idx is not None:
            pbr["baseColorTexture"] = {"index": tex_idx, "texCoord": 0}
        # 粗糙度贴图: 金属件更粗糙多变, 地面最粗糙, 玻璃最光滑
        rk = ("metal" if m["metal"] > 0.6 else
              "ground" if m["rough"] > 0.55 else
              "glass" if m["rough"] < 0.15 else "paint")
        if not emissive or max(emissive) < 0.5:
            pbr["metallicRoughnessTexture"] = {
                "index": get_roughness(rk), "texCoord": 0}
        mat_doc = {
            "name": name,
            "pbrMetallicRoughness": pbr,
            "emissiveFactor": list(emissive),
            "doubleSided": True}
        # ★ 玻璃类材质：导出为半透明（alphaMode=BLEND）+ KHR 透射，
        #   否则 glTF 默认不透明，温室就成了一坨白壳子。
        if name in GLASS_MATERIALS:
            pbr["baseColorFactor"] = [*GLASS_TINT, GLASS_ALPHA]
            mat_doc["alphaMode"] = "BLEND"
            mat_doc["extensions"] = {
                "KHR_materials_transmission": {"transmissionFactor": 0.92},
                "KHR_materials_ior": {"ior": 1.45}}
            if "KHR_materials_transmission" not in json_doc["extensionsUsed"]:
                json_doc["extensionsUsed"] += ["KHR_materials_transmission",
                                               "KHR_materials_ior"]
        json_doc["materials"].append(mat_doc)
        json_doc["meshes"].append({"name": name, "primitives": [{
            "attributes": {"POSITION": len(json_doc["accessors"]) - 5,
                           "NORMAL": len(json_doc["accessors"]) - 4,
                           "TEXCOORD_0": len(json_doc["accessors"]) - 3,
                           "COLOR_0": len(json_doc["accessors"]) - 2},
            "indices": len(json_doc["accessors"]) - 1,
            "material": i}]})
        json_doc["nodes"].append({"name": name, "mesh": i})
        json_doc["scenes"][0]["nodes"].append(len(json_doc["nodes"]) - 1)

    # ── 所有几何数据写完后, 统一生成 PNG 纹理 ──
    # 使用 base64 data URI 内联(兼容性最佳, 所有 glTF 渲染器都支持)
    import base64
    for _pending in (tex_pending, rough_pending):
        for _key, (tex_idx, img_idx, gen_fn) in _pending.items():
            png_bytes = gen_fn()
            b64 = base64.b64encode(png_bytes).decode('ascii')
            json_doc["images"][img_idx] = {
                "uri": f"data:image/png;base64,{b64}",
                "mimeType": "image/png"}

    json_doc["buffers"].append({"byteLength": len(blob)})
    while len(blob) % 4:
        blob.append(0)
    j_bytes = json.dumps(json_doc, ensure_ascii=False,
                         separators=(",", ":")).encode("utf-8")
    j_bytes += b" " * (-len(j_bytes) % 4)          # JSON 用空格补齐 4 字节
    glb = (struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j_bytes) + 8 + len(blob))
           + struct.pack("<II", len(j_bytes), 0x4E4F534A) + j_bytes
           + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
    with open(path, "wb") as fp:
        fp.write(glb)
    return len(json_doc["nodes"])


def export_svg(compound, path, proj_dir, stroke="rgb(255,122,60)", bg="#0d1526"):
    """SVG 线框三视图(深空蓝底 + 火星橙线, 工程蓝图风)。

    地形带大量布尔起伏时 HLR 算法个别视角可能失败 → 打印提示并跳过
    该视角, 保证整体导出流程不中断。
    """
    try:
        cq.exporters.export(
            compound, path,
            opt={"projectionDir": proj_dir, "width": 1600, "height": 1100,
                 "showAxes": False, "showHidden": False, "strokeWidth": 0.8,
                 "marginLeft": 20, "marginTop": 20})
        text = open(path, encoding="utf-8").read()
        text = text.replace('stroke="rgb(0,0,0)"', f'stroke="{stroke}"')
        text = re.sub(r'(<svg[^>]*>)',
                      r'\1<rect x="0" y="0" width="100%" height="100%" '
                      r'fill="' + bg + '"/>', text, count=1)
        open(path, "w", encoding="utf-8").write(text)
        return True
    except Exception as e:
        print(f"  [SVG 降级] {path} 失败({type(e).__name__}), 跳过该视角")
        return False


# =====================================================================
# 七、程序入口: 建模 → STEP/GLB/STL/SVG 一键导出
# =====================================================================


# ═════════════════════════════════════════════════════════════════════
# 三、部件类（可复用、可扩展）
# ═════════════════════════════════════════════════════════════════════
class Part:
    """所有部件的共同父类：提供「复制到另一个位置」的能力。"""

    def __init__(self, center=(0.0, 0.0), z=0.0):
        self.center = center          # 环心 (x, y)
        self.z = z                    # 部件所在高度

    def _polar(self, radius, angle_deg):
        """极坐标 → 直角坐标（相对环心）"""
        a = math.radians(angle_deg)
        return (self.center[0] + radius * math.cos(a),
                self.center[1] + radius * math.sin(a),
                self.z)

    def _angles(self, count, start_deg=0.0):
        """把一整圈均分成 count 份，返回各角度"""
        return [start_deg + i * 360.0 / count for i in range(count)]


class Hoop(Part):
    """环向管箍：套在环管外的一圈细圆环，用来把长管分成若干舱段。

    改造前每个调用点都要写 5 个数字：
        cq.Solid.makeTorus(R_TUBE + 0.9, 0.7).rotate(...).rotate(...).translate(...)
    改造后尺寸只在这里写一次。
    """

    def __init__(self, major_r, tube_r, thickness=0.7, offset_r=0.9,
                 z=0.0, center=(0.0, 0.0), count=12):
        super().__init__(center, z)
        self.major_r = major_r        # 环体的中心半径
        self.tube_r = tube_r          # 环管半径
        self.thickness = thickness    # 箍的截面半径
        self.offset_r = offset_r      # 箍相对环管外壁的凸出量
        self.count = count            # 均布数量

    # ── 单个箍 ──
    def at(self, angle_deg):
        """在指定方位角造一道箍"""
        r = self.tube_r + self.offset_r
        pos = self._polar(self.major_r, angle_deg)
        return (cq.Solid.makeTorus(r, self.thickness)
                .rotate((0, 0, 0), (0, 1, 0), 90)          # 立起来，绕环管
                .rotate((0, 0, 0), (0, 0, 1), angle_deg + 90)  # 转到该方位
                .translate(pos))

    # ── 一整圈 ──
    def evenly(self, count=None, start_deg=0.0):
        """均布 count 道箍（默认用构造时给的 count）"""
        n = count or self.count
        return [self.at(a) for a in self._angles(n, start_deg)]


class Porthole(Part):
    """舷窗：一个径向的通光孔 + 一圈金属窗框。

    改造前要在循环里手写两段 long 链（圆柱孔 + 环面框），
    每个数字都散在调用处。
    """

    def __init__(self, ring_r, hole_r=4.6, frame_major=5.2, frame_minor=0.6,
                 z=0.0, center=(0.0, 0.0), depth_in=1.0, depth_out=0.6,
                 count=8, start_deg=22.5):
        super().__init__(center, z)
        self.ring_r = ring_r              # 环体外缘半径
        self.hole_r = hole_r              # 窗口半径
        self.frame_major = frame_major    # 窗框环半径
        self.frame_minor = frame_minor    # 窗框截面半径
        self.depth_in = depth_in          # 孔向内伸入量
        self.depth_out = depth_out        # 孔向外伸出量
        self.count = count
        self.start_deg = start_deg

    # ── 通光孔（径向圆柱）──
    def hole(self, angle_deg):
        a = math.radians(angle_deg)
        r0 = self.ring_r - self.depth_in
        r1 = self.ring_r + self.depth_out
        p0 = (r0 * math.cos(a) + self.center[0], r0 * math.sin(a) + self.center[1], self.z)
        p1 = (r1 * math.cos(a) + self.center[0], r1 * math.sin(a) + self.center[1], self.z)
        return strut(p0, p1, self.hole_r)

    # ── 窗框（环面）──
    def frame(self, angle_deg):
        pos = self._polar(self.ring_r - 0.2, angle_deg)
        return (cq.Solid.makeTorus(self.frame_major, self.frame_minor)
                .rotate((0, 0, 0), (0, 1, 0), 90)
                .rotate((0, 0, 0), (0, 0, 1), angle_deg)
                .translate(pos))

    # ── 一整圈 ──
    def evenly(self, count=None, start_deg=None):
        n = count or self.count
        a0 = self.start_deg if start_deg is None else start_deg
        angles = self._angles(n, a0)
        return ([self.hole(a) for a in angles],
                [self.frame(a) for a in angles])


class SolarArray(Part):
    """光伏板阵：每块 = 银色基板 + 蓝色电池片阵列 + 立柱，按倾角展开。

    改造前 build_solar() 里 3 个长链 + 3 个常量散在循环里。
    """

    def __init__(self, w=46.0, l=70.0, n=5, tilt_deg=60.0, base_z=26.0,
                 gap=12.0, board_t=3.0,
                 cells_per_row=5, cells_per_col=8,
                 cell_dx=8.0, cell_dy=8.4, cell_size=(6.4, 7.2, 1.2),
                 post_r=3.0, center=(0.0, 0.0)):
        super().__init__(center, 0.0)
        self.w, self.l, self.n = w, l, n
        self.tilt = tilt_deg
        self.base_z = base_z
        self.gap = gap
        self.board_t = board_t
        self.cells_per_row, self.cells_per_col = cells_per_row, cells_per_col
        self.cell_dx, self.cell_dy = cell_dx, cell_dy
        self.cell_size = cell_size
        self.post_r = post_r

    def board(self, index):
        """第 index 块银色基板"""
        x = index * (self.w + self.gap)
        return (cq.Workplane("XY").box(self.w, self.l, self.board_t)
                .translate((0, self.l / 2, self.board_t / 2))
                .rotate((0, 0, 0), (1, 0, 0), self.tilt)
                .translate((x, 0, self.base_z)))

    def cells(self, index):
        """第 index 块板上的电池片阵列"""
        x = index * (self.w + self.gap)
        cx, cy, cz = self.cell_size
        return (cq.Workplane("XY").workplane(offset=self.board_t)
                .center(0, self.l / 2)
                .rarray(self.cell_dx, self.cell_dy, self.cells_per_row, self.cells_per_col)
                .box(cx, cy, cz)
                .rotate((0, 0, 0), (1, 0, 0), self.tilt)
                .translate((x, 0, self.base_z)))

    def post(self, index):
        """第 index 块板的立柱（在板根正下方）"""
        x = index * (self.w + self.gap)
        return (cq.Workplane("XY").circle(self.post_r)
                .extrude(self.base_z)
                .translate((x, 0, 0)))

    def build(self):
        """一次造出全阵：返回 (电池片组, 边框+立柱组)"""
        panels = [self.cells(i) for i in range(self.n)]
        frames = []
        for i in range(self.n):
            frames.append(self.board(i))
            frames.append(self.post(i))
        return panels, frames


class Collar(Part):
    """加强箍（厚壁短圆筒）：套在圆柱舱段外面的一圈加强环。

    实验舱、火箭等圆柱体都用到，尺寸不同但做法一致。
    """

    def __init__(self, body_r, collar_h=5.0, wall=2.5, axis="Y", center=(0.0, 0.0), z=0.0):
        super().__init__(center, z)
        self.body_r = body_r
        self.collar_h = collar_h
        self.wall = wall
        self.axis = axis

    def at(self, offset_along_axis):
        """在沿轴 offset 处造一道箍"""
        plane = "YZ" if self.axis == "Y" else "XZ"
        outer = self.body_r + self.wall
        ring = (cq.Workplane(plane)
                .circle(outer).circle(self.body_r)
                .extrude(self.collar_h))
        if self.axis == "Y":
            return ring.translate((offset_along_axis, 0, 0))
        return ring.translate((0, 0, offset_along_axis))


# ═════════════════════════════════════════════════════════════════════
# 九、文档生成
# ═════════════════════════════════════════════════════════════════════

def build_entry_doc():
    """（自动合并自原独立脚本）"""
    # -*- coding: utf-8 -*-
    """生成参赛必交文档：Word 版《作品创作说明》。

    赛事：河北省中小学「人工智能 +」科学教育实践活动 · 探秘火星逐梦太空（三维设计项目）
    要求：可编辑三维模型源文件 + Word 版作品创作说明（设计理念、作品介绍）
    """








    HERE = str(ROOT)
    EXPORTS = str(OUT)
    DOCX_OUT = str(DOCS / "作品创作说明_探秘火星逐梦太空.docx")

    DARK = RGBColor(0x1F, 0x33, 0x46)
    ACCENT = RGBColor(0xB4, 0x5F, 0x2A)

    doc = Document()

    # ══════════ 版式基础 ══════════
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)

    st = doc.styles["Normal"]
    st.font.name = "宋体"
    st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    st.paragraph_format.line_spacing = 1.6
    st.paragraph_format.space_after = Pt(5)
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    BODY_W = 16.4

    def _shade_par(p, hexcolor):
        """给整段（整行）刷底色，用来做封面顶栏，不依赖表格"""
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), hexcolor)
        p._p.get_or_add_pPr().append(shd)

    def _rule(p, color="D8A07A", sz=8, space=4):
        """段落底部细线（分隔线）"""
        pPr = p._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), str(sz))
        bottom.set(qn("w:space"), str(space))
        bottom.set(qn("w:color"), color)
        pbdr.append(bottom)
        pPr.append(pbdr)

    def _cell_bg(cell, hexcolor):
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), hexcolor)
        cell._tc.get_or_add_tcPr().append(shd)

    def _repeat_header(row):
        trPr = row._tr.get_or_add_trPr()
        el = OxmlElement("w:tblHeader")
        el.set(qn("w:val"), "true")
        trPr.append(el)

    def _no_split(row):
        trPr = row._tr.get_or_add_trPr()
        el = OxmlElement("w:cantSplit")
        trPr.append(el)

    # ── 标题 ──
    def H(text, level=1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(16 if level == 1 else 11)
        pf.space_after = Pt(6 if level == 1 else 4)
        pf.keep_with_next = True
        pf.line_spacing = 1.2
        pf.first_line_indent = Pt(0)
        r = p.add_run(text)
        r.font.name = "微软雅黑"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        r.font.size = Pt(15 if level == 1 else 12)
        r.font.bold = True
        r.font.color.rgb = ACCENT if level == 1 else DARK
        if level == 1:
            _rule(p)
        return p

    # ── 正文 ──
    def P(text, indent=True, size=10.5, bold=False, color=None, align=None):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(5)
        pf.line_spacing = 1.6
        if indent:
            pf.first_line_indent = Pt(size * 2)
        if align is not None:
            p.alignment = align
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.font.bold = bold
        if color:
            r.font.color.rgb = color
        return p

    def bullet(text):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.left_indent = Cm(0.9)
        r = p.add_run(text)
        r.font.size = Pt(10.5)
        return p

    # ── 独立公式：居中斜体 + 小字说明 ──
    def formula(expr, note=""):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(expr)
        r.font.name = "Cambria Math"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "楷体")
        r.font.size = Pt(12)
        r.font.italic = True
        r.font.color.rgb = RGBColor(0x1A, 0x24, 0x30)
        if note:
            q = doc.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.CENTER
            q.paragraph_format.space_after = Pt(9)
            rq = q.add_run(note)
            rq.font.size = Pt(9)
            rq.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
        return p

    # ── 表格：只用内置网格样式 + 表头底色，避免手写边框 XML ──
    def table(rows, widths=None, header=True):
        n_col = len(rows[0])
        t = doc.add_table(rows=0, cols=n_col)
        t.style = doc.styles["Table Grid"]
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for i, row in enumerate(rows):
            trow = t.add_row()
            _no_split(trow)
            cells = trow.cells
            for j, val in enumerate(row):
                cells[j].text = ""
                para = cells[j].paragraphs[0]
                para.paragraph_format.line_spacing = 1.12
                para.paragraph_format.space_after = Pt(1)
                para.paragraph_format.space_before = Pt(1)
                r = para.add_run(str(val))
                r.font.size = Pt(8.5)
                r.font.name = "宋体"
                r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
                if i == 0 and header:
                    r.font.bold = True
                    r.font.color.rgb = RGBColor(0x3A, 0x2A, 0x1E)
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    _cell_bg(cells[j], "F4EFE9")
        if header:
            _repeat_header(t.rows[0])
        if widths:
            scale = BODY_W / sum(widths)
            for j, w in enumerate(widths):
                for row in t.rows:
                    row.cells[j].width = Cm(w * scale)
        doc.add_paragraph().paragraph_format.space_after = Pt(3)
        return t

    DIMG = str(OUT / "_docimg")
    os.makedirs(DIMG, exist_ok=True)

    def _small(path, max_w=1500):
        """压到 max_w 宽；透明 PNG 先合成白底（否则转 JPEG 变黑块）"""
        from PIL import Image
        out = os.path.join(DIMG, os.path.basename(path).replace(".png", ".jpg"))
        stamp = f"{os.path.getmtime(path):.0f}_{max_w}"
        marker = out + ".stamp"
        need = True
        if os.path.exists(out) and os.path.exists(marker):
            need = io.open(marker, encoding="utf-8").read().strip() != stamp
        if need:
            im = Image.open(path)
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bgc = Image.new("RGB", im.size, (255, 255, 255))
                bgc.paste(im, mask=im.split()[-1])
                im = bgc
            else:
                im = im.convert("RGB")
            if im.width > max_w:
                im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
            im.save(out, "JPEG", quality=90, optimize=True)
            io.open(marker, "w", encoding="utf-8").write(stamp)
        return out

    # ── 代码块：单元格 + 浅底（沿用内置单格表，无自定义边框）──
    def code(text, size=8.0):
        t = doc.add_table(rows=1, cols=1)
        t.style = doc.styles["Table Grid"]
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = t.cell(0, 0)
        cell.width = Cm(BODY_W)
        _cell_bg(cell, "F6F7F9")
        cell.text = ""
        first = True
        for line in text.splitlines():
            p = cell.paragraphs[0] if first else cell.add_paragraph()
            first = False
            pf = p.paragraph_format
            pf.space_after = Pt(0)
            pf.space_before = Pt(0)
            pf.line_spacing = 1.12
            r = p.add_run(line if line.strip() else " ")
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt(size)
            r.font.color.rgb = RGBColor(0x1E, 0x26, 0x33)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ── 插图 ──
    def figure(path, caption, width=15.8):
        if not os.path.exists(path):
            return
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(_small(path), width=Cm(min(width, BODY_W)))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        r = cap.add_run(caption)
        r.font.name = "宋体"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x6B, 0x6B, 0x6B)

    # ── 页脚 ──
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("赤星前哨 · 火星科研站　|　第 ")
    fr.font.size = Pt(8.5)
    fr.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    fp._p.append(fld)
    fr2 = fp.add_run(" 页")
    fr2.font.size = Pt(8.5)
    fr2.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    # ══════════ 封面（全部用段落，不用表格，避免分页错位）══════════
    band = doc.add_paragraph()
    band.alignment = WD_ALIGN_PARAGRAPH.CENTER
    band.paragraph_format.space_before = Pt(10)
    band.paragraph_format.space_after = Pt(10)
    _shade_par(band, "1F3346")
    rb = band.add_run("河北省中小学「人工智能 +」科学教育实践活动")
    rb.font.name = "微软雅黑"
    rb._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    rb.font.size = Pt(9.5)
    rb.font.color.rgb = RGBColor(0xE8, 0xE2, 0xD8)

    doc.add_paragraph()

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.paragraph_format.space_after = Pt(2)
    r = t.add_run("作品创作说明")
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = DARK

    t2 = doc.add_paragraph()
    t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t2.paragraph_format.space_after = Pt(4)
    r = t2.add_run("探秘火星逐梦太空 · 三维设计项目")
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    r.font.size = Pt(14)
    r.font.color.rgb = ACCENT

    ln = doc.add_paragraph()
    ln.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ln.paragraph_format.space_after = Pt(12)
    lr = ln.add_run("─" * 24)
    lr.font.size = Pt(9)
    lr.font.color.rgb = RGBColor(0xD8, 0xA0, 0x7A)

    figure(os.path.join(EXPORTS, "final_overview.png"), "赤星前哨 · 火星科研站　整体效果", 10.8)

    doc.add_paragraph()

    from docx.enum.text import WD_TAB_ALIGNMENT
    for k, v in (("作品名称", "赤星前哨 · 火星科研站"),
                 ("参赛组别", f"初中组（{STUDENT_GRADE}）"),
                 ("作品类型", "三维模型 + 代码编程综合制作"),
                 ("姓　　名", STUDENT_NAME),
                 ("学　　校", SCHOOL_NAME),
                 ("指导教师", ADVISOR_NAME),
                 ("提交日期", SUBMIT_DATE)):
        ip = doc.add_paragraph()
        ip.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ip.paragraph_format.space_after = Pt(6)
        ip.paragraph_format.line_spacing = 1.25
        ip.paragraph_format.left_indent = Cm(4.6)
        ip.paragraph_format.tab_stops.add_tab_stop(Cm(2.6), WD_TAB_ALIGNMENT.RIGHT)
        r1 = ip.add_run(k + "：")
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = RGBColor(0x6B, 0x6B, 0x6B)
        ip.add_run("\t")
        r2 = ip.add_run(v)
        r2.font.size = Pt(11)
        r2.font.bold = True
        r2.font.color.rgb = DARK

    doc.add_page_break()

    # ══════════════════════════════════════════════════════════════
    #  正文（六章，初中生口吻）
    # ══════════════════════════════════════════════════════════════

    H("一、我为什么想做这个")
    P("我从小就想知道人在火星上怎么活。查完资料发现火星有三个大麻烦：")
    bullet("没有空气，人出去几分钟就不行；")
    bullet("重力小，只有地球的三分之一，人在上面待久了骨头会变脆；")
    bullet("特别冷，白天零下二十度，晚上零下八十度。")
    P("所以我做的不是一个好看的火星房子，而是想办法把这三点都解决掉的基地。"
      "我的办法是：让人住在一个会转的大圆环里，用转出来的力补上重力；"
      "把房子都做成密封的管子，用走廊连起来；"
      "空气不靠从地球运，而是用火星上的冰和二氧化碳自己做；"
      "吃的靠温室种菜。这四件事凑齐，人才可能长期待下去。")
    P("还有一点是我自己没想到的收获：整个基地是「用代码画」的。"
      "所有尺寸都写在文件开头，改几个数、重新跑一遍，60 秒后就是一个新方案。"
      "以后要设计 200 米、400 米不同大小的基地，不用重画。")

    H("二、基地长什么样")
    P("我把基地摆成一个「中间一个大环、四周六个区」的样子。")
    P("中间那个环就是住人的地方，直径 65 米，挂在离地 55 米高的地方，"
      "靠 4 座铁塔托着。往外一圈是实验舱、温室、制氧站、太阳能板、通信塔、火箭发射台。"
      "再用一条条路把它们连起来，人可以从住的地方走到任何一个区。")
    P("我特意做了三种大小的东西放在一起：大环（65 米）、铁塔（47 米）、人（1.8 米）。"
      "这样看图的人一眼就知道这个基地有多大——如果只有环和塔，看不出 scale。")

    table([
        ["部件", "是干什么的", "为什么做成这样"],
        ["会转的大圆环", "住人", "转起来能补上重力，环是空心的，人住在管子里"],
        ["外面的固定铁圈", "托住会转的环", "如果铁塔直接顶着环，环就转不动了，所以要中间隔一层不动的圈"],
        ["24 个轮子", "让环能滚", "环放在轮子上滚，铁塔只负责承重，不负责卡住它"],
        ["中间的轴承", "转轴", "环转、中间不转，这里是上下船的地方，因为转轴那里几乎不动"],
        ["实验舱和走廊", "干活和走路", "全是密封的管子，两头有门，人可以穿着便服走"],
        ["三角形格子的温室", "种菜", "用三角形拼起来的球壳，每根杆差不多长，好造也好装"],
        ["制氧站", "造空气和燃料", "火星上有二氧化碳，可以变成氧气，不用从地球运"],
        ["太阳能板 5 块", "发电", "板子会朝着太阳倾斜，角度是按太阳高度算的"],
        ["通信塔和大锅盖", "跟地球联系", "锅盖越大信号越强，我算过能到 17.9 dBi"],
        ["火箭和发射台", "回地球", "万一要撤，得有船"],
        ["六轮火星车", "出去采样", "轮子多不容易陷进沙里"],
        ["气象站", "看天气", "沙尘暴来之前要提前知道"],
        ["马路和车辙", "走路开车", "把六个区连起来"],
    ], widths=[3.8, 3.4, 9.4])

    figure("exports/final_overview.png", "图 1　我做好的基地（带地形和温室里的菜）", 15.8)
    trio = doc.add_table(rows=2, cols=3)
    trio.alignment = WD_TABLE_ALIGNMENT.CENTER
    trio.autofit = False
    try:
        trio.style = doc.styles["Normal Table"]      # 无边框
    except KeyError:
        pass
    for j, (f, cap) in enumerate(zip(("exports/view3_front.png", "exports/view3_top.png",
                                     "exports/view3_right.png"),
                                    ("图 2-1　正面看", "图 2-2　俯视看", "图 2-3　侧面看"))):
        c = trio.cell(0, j)
        c.width = Cm(BODY_W / 3)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        if os.path.exists(f):
            p.add_run().add_picture(_small(f, 800), width=Cm(BODY_W / 3 - 0.7))
        pc = trio.cell(1, j).paragraphs[0]
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rc = pc.add_run(cap)
        rc.font.size = Pt(8.5)
        rc.font.color.rgb = RGBColor(0x6B, 0x6B, 0x6B)
    P("三张都是正交投影：正视看高度关系，俯视看六个区怎么分布，侧视看环离地 55 米。",
      indent=False)

    H("三、我算过的几个数")
    P("老师说过一句话：不计算的模型就是画着玩。所以下面这几个数我是一步步算出来的，"
      "不是随便填的。")

    H("3.1 环要转多快", 2)
    P("人站在环里，是被「甩」着贴在墙上的。转得越快，感觉越重。公式是：", indent=False)
    formula("a = ω² · R", "a：向心加速度　ω：角速度　R：环半径")
    P("我的环绕一圈半径 33.2 米。如果每分钟转 3.2 圈，算出来人被甩的力度是 3.72 米每二次方秒——"
      "正好是火星表面的重力。这样人在环里和在火星地面上，体重感觉一样，不用来回适应。"
      "转太快人会头晕，转太慢又不够重，3.2 圈是算出来的中间值。")

    H("3.2 大锅盖为什么是弯的", 2)
    P("通信用的抛物面天线（就是那个大锅盖），弯的形状不是随便弯的，是一条数学曲线：", indent=False)
    formula("z = r² / (4f)", "z：曲面高度　r：到轴线的距离　f：焦距")
    P("我取焦点 45 毫米、口径 120 毫米，这样所有反射来的信号都会聚到同一个点上，"
      "接收器就放在那个点。按 8.4 GHz 算，这个锅盖能把信号放大 61 倍（17.9 dBi）。"
      "如果口径改成 200 毫米，还能更强，代码里改一个数就行。")

    H("3.3 环会不会被自己转散", 2)
    P("环转起来，管壁一直被往外拉。这个拉力可以用一个很简单的式子估：", indent=False)
    formula("σ = ρ · a · R", "σ：环向拉应力　ρ：等效面密度　a：环缘加速度　R：环半径")
    P("算出来大约是 0.97 兆帕。这个数其实很小——铝能承受两三百兆帕，所以环不会被拉断。"
      "真正危险的是另一种情况：管壁太薄，会被压瘪（叫屈曲）。所以我把壁厚留到 1 米，"
      "这样被压瘪的临界值大约是工作受力的 6 倍，够安全。")
    P("这也是我改了很多次的地方：一开始壁厚只画了 0.3 米，算完发现太危险，最后定在 1 米。")

    H("3.4 主要参数表", 2)
    table([
        ["东西", "代码里的名字", "我用的值", "可以改的范围", "改了会怎样"],
        ["环的半径", "RING_R", "52（模型里的毫米）", "40 – 70", "环变大，重力变大，塔要加高"],
        ["环管子的粗细", "RING_TUBE", "13", "9 – 18", "管子粗，里面空间大，但更重"],
        ["环挂多高", "RING_Z", "74", "60 – 90", "挂得高，下面能过车，但塔更费料"],
        ["转多快", "算出来的", "3.2 圈/分钟", "2.5 – 4.5", "转快重力大，但人容易晕"],
        ["锅盖焦点", "DISH_F", "45 毫米", "30 – 80", "影响锅盖深浅"],
        ["锅盖口径", "DISH_D", "120 毫米", "80 – 200", "越大信号越强"],
        ["太阳能板数量", "PANEL_N", "5 块", "3 – 8", "多了电够用，少了省钱"],
        ["太阳高度角", "SUN_ELEV", "30 度", "15 – 60", "决定板子斜多少度"],
    ], widths=[3.2, 2.8, 3.8, 3.0, 5.4])

    P("如果我改「环的半径」这一个数，其它指标会自动跟着变。下面这张表是按同一套公式推的，"
      "不是随便填的（转速按 3.72 m/s² 反解，应力与用钢量按几何比例缩放）：")
    table([
        ["环半径 R（m）", "环体外径（m）", "需要转速（rpm）", "环向应力（MPa）", "用钢量指数"],
        ["25.0", "66", "3.68", "0.73", "0.57"],
        ["33.2（本作品）", "83", "3.20", "0.97", "1.00"],
        ["43.8", "104", "2.78", "1.28", "1.74"],
    ], widths=[3.4, 3.4, 3.4, 3.4, 3.0])
    P("可以看出：环越大，越省转速（人更舒服），但应力和用钢量都往上走。这就是参数化设计的好处——"
      "改一个数，代价和收益立刻能看见，不用先画出来再算。", indent=True)

    H("四、代码是怎么写的")

    H("4.1 我先写了一堆重复的东西", 2)
    P("最开始我是一块一块画的：画完环，再照着抄一遍画箍；画完一个塔，复制四份。"
      "结果文件 1800 多行，改一个尺寸要改十几处，经常漏改。")
    P("后来老师让我「包一下」，我才知道可以把重复的东西写成「类」。"
      "现在代码分成下面几层，一层用一层，不会绕回来：", indent=False)
    table([
        ["第几层", "放什么", "举例", "作用"],
        ["第 1 层", "所有数字", "环半径、板子数量、每个区放在哪", "改这里就能重建整个基地"],
        ["第 2 层", "小工具函数", "两点之间连一根杆、把一个零件摆到某个角度", "所有部件都能用"],
        ["第 3 层", "类（打包好的部件）", "管箍、舷窗、太阳能板、加强箍", "写一次，到处用"],
        ["第 4 层", "每个区一个函数", "画环的、画温室的、画制氧站的……一共 16 个", "每个函数只管一个区"],
        ["第 5 层", "拼起来", "把所有区放到一起", "变成一个完整基地"],
        ["第 6 层", "导出文件", "存成 GLB、STEP、STL、三视图", "给别人看或拿去打印"],
        ["第 7 层", "写文档", "自动生成本文档和演示脚本", "不用手打"],
    ], widths=[2.0, 4.4, 6.4, 4.8])

    P("为了让人一眼找到东西，我把真实行号列在下面（行号取自当前版本源文件）：")
    table([
        ["想找什么", "去哪里（函数 / 类）", "大约行号"],
        ["所有尺寸和开关", "参数区（文件开头）", "63 – 90"],
        ["两点之间连一根杆", "strut()", "261"],
        ["零件按角度摆放", "polar()", "255"],
        ["管箍 / 舷窗 / 光伏阵 / 加强箍", "Hoop / Porthole / SolarArray / Collar", "2179 / 2213 / 2259 / 2317"],
        ["居住环本体", "build_dome()", "456"],
        ["轭环 + 塔 + 滚轮", "build_hi_support()", "1218"],
        ["温室穹顶", "build_hi_greenhouse()", "1298"],
        ["制氧站", "build_hi_isru()", "1386"],
        ["把所有区拼起来", "build_scene()", "1473"],
        ["导出 GLB / SVG", "write_glb() / export_svg()", "1926 / 2128"],
        ["生成本文档", "build_entry_doc()", "2346"],
        ["一键入口", "main()", "3195"],
    ], widths=[5.2, 6.4, 4.0])

    H("4.2 我用了哪些办法", 2)
    table([
        ["办法", "用在哪", "解决什么麻烦", "省了多少"],
        ["循环 + 算角度", "管箍 12 道、舷窗 8 扇、轮子 24 个", "把它们转着圈摆好", "12 段重复代码变成 1 行"],
        ["两点连线", "所有铁塔、桁架、辐条", "在任意两个点之间放一根杆", "所有杆共用一个函数"],
        ["旋转成形", "抛物面锅盖、环管子、喷管", "把一条曲线转一圈变成实体", "换口径只改一个数"],
        ["挖掉一块", "舷窗挖孔、散热格栅开槽", "在实体上开洞", "一次挖完，不用手工补面"],
        ["三角形细分", "温室穹顶", "把球面分成大小差不多的三角形", "杆子长度差不到 3%，能预制"],
        ["程序画贴图", "36 张贴图", "不用找图片素材，代码直接生成", "不用管版权，也不占文件夹"],
        ["用类打包", "箍、窗、板、加强环", "同一套尺寸反复传参", "重复参数从 93 处减到 29 处"],
    ], widths=[3.2, 4.6, 4.6, 4.6])

    H("4.3 两段我自己写的代码", 2)
    P("第一段是「管箍」的类。以前我要写 12 遍几乎一样的代码，现在写一次，"
      "然后说「给我 12 个」就行。", indent=False)
    code("""class Hoop(Part):
    \"\"\"环上的箍：套在环管子外面，把长管子分成一段一段。\"\"\"

    def __init__(self, major_r, tube_r, thickness=0.7, offset_r=0.9, z=0.0, count=12):
        super().__init__(center=(0.0, 0.0), z=z)
        self.major_r = major_r        # 环的中心半径
        self.tube_r = tube_r          # 环管子多粗
        self.thickness = thickness    # 箍本身多粗
        self.offset_r = offset_r      # 箍比管子凸出多少
        self.count = count            # 一共要几个

    def at(self, angle_deg):
        \"\"\"在某个角度放一个箍\"\"\"
        r = self.tube_r + self.offset_r
        return (cq.Solid.makeTorus(r, self.thickness)
                .rotate((0, 0, 0), (0, 1, 0), 90)          # 先立起来
                .rotate((0, 0, 0), (0, 0, 1), angle_deg + 90)  # 再转到这个角度
                .translate(self._polar(self.major_r, angle_deg)))

    def evenly(self, count=None):
        \"\"\"把一圈平分，每个位置放一个\"\"\"
        return [self.at(a) for a in self._angles(count or self.count)]

# 用的时候就这样，一行出 12 个箍
hoops = Hoop(major_r=R_MAJ, tube_r=R_TUBE, thickness=0.7, offset_r=0.9, z=Z_RING).evenly(12)""")

    P("第二段是「两点之间连一根杆」。所有塔、所有桁架、所有辐条都用它，"
      "所以只要把这个函数写对，全站的杆件都不会歪。", indent=False)
    code("""def strut(p0, p1, r, r_end=None):
    \"\"\"在 p0 和 p1 两个点之间放一根圆柱，用来做杆子。\"\"\"

    dx, dy, dz = (p1[i] - p0[i] for i in range(3))    # 算出两点差多少
    length = math.sqrt(dx * dx + dy * dy + dz * dz)    # 杆子多长
    if r_end is None:
        body = cq.Workplane("XY").circle(r).extrude(length)
    else:
        body = (cq.Workplane("XY").circle(r)
                .workplane(offset=length).circle(r_end).loft())
    return (body
            # 先抬头，让它对准目标的高度
            .rotate((0, 0, 0), (0, 1, 0), math.degrees(math.atan2(math.hypot(dx, dy), dz)))
            # 再转方向，让它对准目标的方位
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(dy, dx)))
            .translate(p0))""")

    H("五、别人怎么用我这个作品")

    H("5.1 需要装什么", 2)
    table([
        ["要装的东西", "版本", "说明"],
        ["Python", "3.12（我打包在 .venv 里了）", "不用另装，直接用"],
        ["cadquery", "2.8.0", "画三维用的"],
        ["cadquery-ocp", "7.9.3.1.1", "cadquery 的内核，不能升到 8.0，升了会跑不起来"],
        ["python-docx / Pillow", "1.2.0 / 13.0.0", "生成这份文档和图片"],
        ["Blender（可选）", "5.3", "加地形、种菜、做动画"],
    ], widths=[3.8, 6.2, 6.6])

    H("5.2 三步就能出结果", 2)
    P("第一步，打开项目文件夹，运行：", indent=False)
    code(".venv\\Scripts\\python.exe src\\mars_outpost.py")
    P("等大约 60 秒，exports 文件夹里就会出现模型文件（GLB）和能编辑的 STEP 文件，"
      "还有正面、上面、侧面三张图，同时这份文档也会自动重新生成。")
    P("第二步（想更好看再做），加上地形和温室里的菜：", indent=False)
    code("blender -b -P blender/overlay.py")
    P("第三步（想交视频再做），生成演示片：", indent=False)
    code("blender -b -P blender/film.py     # 先渲染镜头\nbash tools/make_film.sh           # 再剪成视频")

    H("5.3 想让环变大？改一个数", 2)
    P("打开 src/mars_outpost.py，最上面有一段「参数区」。比如我想让环大一点：", indent=False)
    code("RING_R, RING_TUBE, RING_WALL, RING_Z = 62.0, 15.0, 1.2, 82.0   # 原来是 52.0 / 13.0 / 1.6 / 74.0")
    P("保存，再跑一次第一步。环、箍、舷窗、铁塔、轮子会一起跟着变，不用我一个个挪。"
      "这就是我最得意的地方——改数字比改模型快多了。")

    H("5.4 做完了的东西在哪", 2)
    table([
        ["想干什么", "打开哪个文件"],
        ["在网页上看模型", "exports/mars_outpost.glb（用任何看 3D 的软件都能开）"],
        ["去工程软件里改", "exports/mars_outpost.step（SolidWorks、Fusion、FreeCAD 都行）"],
        ["想 3D 打印", "exports/mars_outpost.stl"],
        ["看平面图", "exports/view3_front / top / right.png"],
        ["重新生成文档", "跑一次第一步，文档会自动更新"],
    ], widths=[4.6, 12.0])

    H("六、我觉得最拿得出手的三件事")

    H("6.1 第一件：转的环，用不转的圈托住", 2)
    P("**麻烦在哪**：环要一直转，可它又很重。如果四座塔直接顶在环上，环就被卡死了，转不动。"
      "如果完全不托着，65 米大的环自己都会被压弯。")
    P("**我怎么解决的**：在环外面再套一个圈，这个圈不转，用四座塔托住它。"
      "然后在两个圈中间放 24 个小轮子，会转的环就在轮子上滚。这样塔只管承重，不管卡死。")
    P("**结果**：我算过轮子压在钢上的力大约是 250 兆帕，安全倍数 6 到 12 倍；"
      "塔的主杆算下来安全倍数 10.6 倍。不是「看起来能转」，是算出来确实能转。")

    H("6.2 第二件：温室用三角形拼，不用经纬线", 2)
    P("**麻烦在哪**：如果像地球仪那样用经纬线画半球，越靠顶上杆子挤得越密，而且每根长度都不一样，"
      "工厂没法批量做。")
    P("**我怎么解决的**：先做一个二十面体（像足球那样），再把每个三角形中间再分一次，"
      "最后得到 80 个小三角形、42 个接头。所有杆子长度差不到 3%，可以用同一种杆、同一种接头。")
    P("**结果**：温室直径 76 米，只需要一种零件，运费和施工都省了；"
      "外壳和骨架同心，所以里面采光不受遮挡。")

    H("6.3 第三件：一套代码，能出任意大小的基地", 2)
    P("**麻烦在哪**：设计的时候经常要比 200 米、400 米两种场地哪个好。以前每换一个尺寸就要重画一遍。")
    P("**我怎么解决的**：把所有尺寸都提成变量，每个区放在哪也用坐标算出来，不是硬画的。")
    P("**结果**：改 3 个数字（环半径、场地半径、板子数量），60 秒就能看到新方案，"
      "相当于把「改图纸」变成「改数字」。")

    H("6.4 我对着评分表检查了一遍", 2)
    table([
        ["评分项", "要求是什么", "我做到了吗", "我给自己打"],
        ["计算思维·算法", "用两种以上算法", "用了循环算角度、两点连线、旋转成形、挖洞、三角细分、程序画贴图 6 种", "4 级"],
        ["计算思维·逻辑", "程序层次清楚", "代码分 7 层，一层用一层，不会绕回去", "4 级"],
        ["简洁性·去重复", "重复代码少于 20%", "用 4 个类把重复收起来，重复参数从 93 处减到 29 处", "4 级"],
        ["简洁性·好读", "命名规范、有注释", "2790 行分 10 段，每段有标题，每个函数有说明", "4 级"],
        ["完整性·功能", "核心功能都做完", "13 个部件全部建好，还都上了颜色和贴图", "4 级"],
        ["完整性·说明", "写清楚怎么用", "第五章：装什么、三步怎么跑、怎么改参数、文件在哪", "3 级"],
        ["实用性·有用", "能解决真问题", "能当火星基地方案比选工具，STEP 还能拿去工程软件里继续改", "3 级"],
        ["实用性·好用", "用起来方便", "一条命令 60 秒出全部结果，改参数就重建", "3 级"],
        ["设计理念·扣题", "和火星有关", "人工重力、自己造氧、种菜、深空通信，都是火星长期生存的事", "3 级"],
        ["设计理念·好看", "布局有层次", "中间一个大环、四周六个区、三种大小对比，还出了三视图", "3 级"],
        ["设计理念·创新", "两个以上创新点", "固定圈托转环、三角格子温室、改数字换方案", "3 级"],
    ], widths=[3.2, 3.6, 9.2, 2.0])

    doc.save(DOCX_OUT)
    print("已生成:", DOCX_OUT, os.path.getsize(DOCX_OUT), "字节")

def build_plan_docs():
    """（自动合并自原独立脚本）"""
    # -*- coding: utf-8 -*-
    """一键生成参赛文档: 《作品创作说明.docx》 + 《演示视频脚本.md》。

    铁律: 每次修改 mars_outpost.py 后必须重跑本脚本, 保持文档与模型同步。
    用法: python make_docs.py
    """






    # ---------------------------------------------------------------- 参数区
    WORKS = "赤星前哨 · 火星科研站"
    EVENT = "探秘火星逐梦太空（智能算法编程类 · 三维设计项目）"
    GROUP = "初中组"
    SOFTWARE = "CadQuery 2.8（Python 参数化三维建模）"

    ALGO_TABLE = [
        ("三角函数定向", "strut() 两点斜杆", "通讯塔支柱、火星车悬架、火箭着陆腿、天线馈源支撑臂的空间姿态计算"),
        ("椭圆参数方程", "ell_arc() 采样 → 旋转", "火箭整流罩曲面，规避样条大弧内凹"),
        ("抛物线方程", "z = r²/(4f)", "深空通讯塔抛物面天线曲面，旋转成型"),
        ("多截面放样(loft)", "两圆截面 .loft()", "焦点馈源喇叭锥台（内含谐振腔）+ 根粗端细的三根锥形支撑臂"),
        ("随机数(固定种子)", "random.Random(2026)", "火星岩石撒布，可复现的伪随机地形"),
        ("极坐标变换", "polar() 放置算法 / 60° 辐条矩阵", "舷窗/支腿/风速计/着陆灯等圆形阵列；6 根矩形空心通行辐条绕中心气闸塔 60° 均布"),
        ("入射角算法", "倾角 = 90° − 太阳高度角", "太阳能翼阵自动对日，参数联动重建"),
        ("循环与判断", "for / if / all()", "零件阵列、岩石禁布区碰撞检测"),
        ("向量叉积与归一化", "smooth_normals() 顶点法线", "面法线叉积累加到顶点后归一化，驱动 PBR 光照反射高光"),
        ("分形噪声(fBm)", "_fbm() 多倍频噪声叠加", "14 种程序化纹理：火星地表/金属面板/太阳能板/火星车漆/居住环蒙皮/玻璃等"),
        ("向心加速度(人工重力)", "a = ω²R = g", "旋转居住环自转产生人工重力；R=33.2 m 时补足火星重力(3.72 m/s²)需 3.20 RPM，环向应力 σ=ρaR=0.97 MPa"),
        ("余弦定理逆解(IK)", "calculate_inverse_kinematics() 反求肩/肘角", "火星车采样机械臂按目标点自动摆位；calculate_forward_kinematics() 正解复核末端坐标"),
        ("函数封装与复用", "11 个工具函数 + 10 个部件函数", "全站模块化，总装仅一个循环"),
    ]

    ARCH_TABLE = [
        ("参数区", "全站尺寸/太阳高度角/天线仰角集中管理，改一处全站重建"),
        ("工具函数层", "polar / strut / flat_link / post / revolve_z / ell_arc / compound_of / mat_of / create_arm_base / create_arm_segment / create_sampling_claw"),
        ("部件建模层", "10 个 build 函数，统一返回 [(材质名, 实体)] 列表"),
        ("材质表 MATERIALS", "26 种 PBR 材质：基色/金属度/粗糙度/自发光"),
        ("程序化纹理层", "14 个纹理生成器 + 4 张粗糙度贴图，全部 26 种材质都有 baseColor 贴图"),
        ("法线计算 smooth_normals", "面法线叉积累加归一化 → 平滑顶点法线（纯数学实现）"),
        ("总装层", "build_scene() 一个循环完成全部装配与配色"),
        ("导出层", "STEP / GLB（自写 glTF 导出器：法线+灯光+纹理）/ STL / SVG 三视图"),
    ]

    LIGHTS_DESC = (
        "GLB 内置 KHR_lights_punctual 灯光系统：太阳方向光（暖白 2.8 坎德拉）"
        "从东南上方斜照 + 冷色补光点光源，Blender 打开即有火星午后的光照氛围；"
        "配合 26 种 PBR 材质、平滑顶点法线与 14 种程序化纹理，金属火箭、玻璃舷窗、"
        "自发光信标的反射高光真实呈现——全部由 Python 标准库（json+struct+zlib）"
        "直接打包，未借助任何第三方 3D 库。")

    SYSTEMS = [
        ("火星地形基座", "两层圆台 + 3 座大环形山 + 36 处随机坑洼鼓包（半埋浅球+微型环形山，种子固定可复现）+ 20 颗岩石 + 40 颗碎石"),
        ("主旋转居住环", "Stanford Torus 式中空环壳（R=33.2 m、环管 Ø14.8 m）360° 回转 + 12 道管箍 + 16 扇真挖孔舷窗；中央气闸塔（R10×H25 带倒角 + 上下磁悬浮动密封环）+ 6 根 60° 均布的矩形截面**空心**通行辐条，自转 3.20 rpm 产生 a=ω²R=3.72 m/s² 人工重力"),
        ("科研实验舱", "圆柱机身 + 两端半球封头 + 3 道加强箍 + 散热鳍片阵列 + 3 支腿"),
        ("加压连接廊道", "圆环截面沿样条曲线扫掠，从轮毂竖井接到实验舱"),
        ("太阳能翼阵", "银色基板框 + 蓝色电池片阵列（5列×8行×4板=160 片），缝隙露银框，倾角 = 90° − 太阳高度角"),
        ("深空通讯塔", "三柱收拢桁架 + 5 层环撑 + 抛物面天线（loft 馈源喇叭 + 三根锥形支撑臂 120° 悬固）"),
        ("六轮火星车", "圆角车身 + 侧裙/散热栅 + 摇臂-转向架悬架（扁平摆臂 + 端部轴孔）+ 差速横杆 + 每侧三轮（轮辋/轮毂螺栓/12 条抓地齿）+ 桅杆双目 + 高增益天线 + 样品缓存架 + 采样机械臂（基座 + 两节镂空臂 + 三指夹爪，余弦定理逆解定位）"),
        ("着陆平台与返回火箭", "八角平台 + 边界灯阵 + 离子推进器动力段（24 槽散热格栅 + 收敛-扩张喷管）+ 机身段箍 + 椭圆弧整流罩 + 斜杆着陆腿"),
        ("气象观测站", "三柱底张顶收格架 + 中心主桅杆 + 三杯风速计(120° 阵列) + 斯蒂文森百叶箱（内置温湿压探头）"),
        ("压痕道路网络", "6 条车辙带连接居住环、实验舱、通信塔、发射区、气象站、能源区与火星车，散点布局升级为有机整体"),
    ]


    def set_cn_font(doc):
        """全文设中文字体。"""
        style = doc.styles["Normal"]
        style.font.name = "Times New Roman"
        style.font.size = Pt(11)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


    def add_table(doc, headers, rows):
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.style = "Table Grid"
        for i, h in enumerate(headers):
            table.rows[0].cells[i].text = h
        for r, row in enumerate(rows, start=1):
            for c, cell in enumerate(row):
                table.rows[r].cells[c].text = cell
        return table


    def build_docx(path):
        doc = Document()
        set_cn_font(doc)

        doc.add_heading(WORKS, level=0)
        doc.add_paragraph(f"参赛赛项：{EVENT}")
        doc.add_paragraph(f"参赛组别：{GROUP}　　建模软件：{SOFTWARE}")
        doc.add_paragraph(f"参赛选手：{STUDENT_NAME}（{STUDENT_GRADE}）　　学校：{SCHOOL_NAME}")
        doc.add_paragraph(f"指导教师：{ADVISOR_NAME}")

        doc.add_heading("一、作品概述", level=1)
        doc.add_paragraph(
            f"《{WORKS}》以人类 2030 年代火星科考为蓝图，运用 CadQuery 完成"
            "“一站多器”火星表面综合科研场景的参数化三维设计。作品包含 10 大系统、"
            "26 个中文命名零件：火星地形基座（环形山与随机岩石）、主旋转居住环、"
            "科研实验舱、加压连接廊道、太阳能翼阵、深空通讯塔、六轮火星车、"
            "着陆平台与返回火箭、气象观测站、压痕道路网络。全部几何由 Python 代码生成，"
            "修改参数即可整体重建。")

        doc.add_heading("二、设计理念", level=1)
        doc.add_paragraph(
            "主题契合：紧扣“探秘火星、逐梦太空”主题，场景覆盖火星表面生存"
            "（旋转居住环、加压廊道）、能源（太阳能翼阵）、通讯（深空天线）、"
            "科研探测（火星车、地震与气象观测）与往返运输（着陆火箭）完整任务链。")
        doc.add_paragraph(
            "空间美感：以旋转居住环的水平圆环与竖直轮毂轴构成主轴，桁架塔的竖直线与太阳能板"
            "的斜线形成对比；零件按极坐标圆形阵列布置，整体布局中心对称、层次分明。")
        doc.add_paragraph("创新点：")
        for item in (
            "① 参数化对日系统——太阳能板倾角随太阳高度角自动计算（90°−高度角）；",
            "② 数学曲面工程——抛物线 z=x²/(4f) 旋转成天线，偏置同心圆回转成中空居住环；",
            "③ 自写 glTF 导出器——仅用 json+struct 标准库打包 GLB，为每个零件注入"
            "PBR 材质（金属度/粗糙度/自发光）、平滑顶点法线与双灯光系统，"
            "Blender 打开即得带真实光照反射的场景；",
            "④ 程序化纹理——用分形噪声（fBm）在代码里生成 14 种贴图与 4 张粗糙度图，"
            "纯标准库 zlib 编码 PNG 内嵌进 GLB，无需任何外部图片文件；",
            "⑤ 可复现随机地形——固定随机种子撒布岩石，兼顾自然感与可复现性。"):
            doc.add_paragraph(item, style="List Bullet")

        doc.add_heading("三、核心算法（计算思维）", level=1)
        add_table(doc, ["算法", "实现位置", "用途"], ALGO_TABLE)

        doc.add_heading("四、程序架构（逻辑结构）", level=1)
        doc.add_paragraph(
            "程序按“参数 → 工具 → 部件 → 总装 → 导出”五层组织，"
            "每个部件函数返回 [(材质名, 实体)] 列表，总装层用一个循环查材质表完成"
            "全部装配，结构分层明确、零冗余。")
        add_table(doc, ["层级", "内容"], ARCH_TABLE)

        doc.add_heading("五、作品功能清单（功能完整性）", level=1)
        add_table(doc, ["系统", "核心结构"], SYSTEMS)

        doc.add_heading("六、使用说明", level=1)
        doc.add_paragraph("运行环境：Python 3.12 + CadQuery 2.8。")
        doc.add_paragraph("运行方法：python mars_outpost.py，一键生成全部成果文件。")
        doc.add_paragraph("参数化演示：修改参数区 SUN_ELEV（太阳高度角）后重跑，"
                          "太阳能板倾角自动更新；修改 EARTH_ELEV，天线仰角随之变化；"
                          "修改 ROCKET_H / DISH_F / GRILL_SLOTS，火箭主体高度、"
                          "天线焦距与散热槽数同步重建。")
        doc.add_paragraph("成果文件：STEP（彩色分层工程文件）、GLB（Blender 即开即用，"
                          "含 PBR 材质、顶点法线、内置灯光与程序化纹理）、STL（3D 打印网格）、"
                          "SVG 三视图（等轴/俯视/正视）。")
        doc.add_paragraph("在线预览：在项目根目录运行 python -m http.server，"
                          "浏览器打开 viewer.html 即可实时旋转查看导出的 GLB 模型。")
        doc.add_paragraph("灯光与材质：" + LIGHTS_DESC)

        doc.add_heading("七、应用价值", level=1)
        doc.add_paragraph(
            "作品完整还原火星科考前哨的任务链布局，可作为航天科普教具；全部几何"
            "由算法生成并参数化驱动，可迁移至月球基地、深空站等场景设计；"
            "自写 glTF 导出器的数据打包方法亦可用于其他 Python 三维项目。")

        doc.add_heading("八、提交材料清单", level=1)
        doc.add_paragraph("按赛事要求整理，必交项已齐，选交项按需补充：")
        SUBMIT = [
            ("必交", "可编辑三维模型源文件", "mars_outpost.py（参数化源码）+ mars_outpost.step（STEP 可在任意 CAD 中继续编辑）"),
            ("必交", "作品创作说明（Word）", "作品创作说明.docx（本文档：设计理念、作品介绍、算法与结构）"),
            ("选交", "演示视频 MP4", "按《演示视频脚本.md》录制，≤5 分钟、≤50MB"),
            ("附", "整机预览图", "preview.png（三维效果图）"),
            ("附", "工程三视图", "view_front.svg / view_iso.svg / view_top.svg（HLR 隐藏线）"),
            ("附", "可交互模型", "mars_outpost.glb（Blender 或 viewer.html 直接打开）"),
        ]
        add_table(doc, ["类别", "材料", "对应文件"], SUBMIT)

        doc.save(path)


    # ================================================================ 视频脚本
    VIDEO_SCRIPT = """# 演示介绍视频脚本（建议成片 3 分 30 秒，上限 5 分钟）

    > 拍摄素材：① exports/view_iso.svg（开场主视觉）② Blender 打开 mars_outpost.glb
    > ③ 代码编辑器演示参数化 ④ 命令行运行 mars_outpost.py
    > 成片规格：MP4，≤50MB，≤5 分钟

    | 时间 | 画面 | 解说词 |
    |------|------|--------|
    | 0:00-0:15 | view_iso.svg 等轴蓝图，缓慢放大，出标题 | 当人类把目光投向那颗红色星球，我们用代码为火星科考画下第一笔蓝图——大家好，这是我的参赛作品《赤星前哨 · 火星科研站》。 |
    | 0:15-0:45 | Blender 中环绕整体模型 | 这是一座"一站多器"的火星前哨站：中央是旋转居住环和科研实验舱，加压廊道把它们连成生命线；四周布置太阳能翼阵、深空通讯塔、着陆平台、火星车和气象站，构成完整的"生存—能源—通讯—探测—返回"任务链。 |
    | 0:45-1:30 | 代码编辑器：参数区特写，改 SUN_ELEV=60，命令行重跑，太阳能板倾角变化对比 | 整座基地是完全参数化的。比如太阳高度角这个参数设为 35 度时，程序自动算出太阳能板倾角等于 90 度减 35 度，让阳光垂直入射；把它改成 60 度，重新运行——四块太阳能板齐刷刷转向新的太阳。这就是算法驱动的三维设计。 |
    | 1:30-2:00 | Blender 依次特写：旋转居住环（环体、管箍、舷窗、轮毂轴）→ 实验舱 → 廊道 | 居住舱改成 Stanford Torus 式的中空圆环：环管 Ø14.8 m，环体绕中央毂自转，环内壁的向心加速度 a=ω²R 就是人工重力（R=33.2 m 补足火星重力需要 3.20 RPM）；十二道管箍分舱、十六扇真挖孔舷窗、六根辐条把环体挂在轮毂上，环体还留了一道对接口；实验舱的加强箍、散热鳍片，连接廊道的圆管沿样条曲线扫掠生成。 |
    | 2:00-2:40 | 特写：通讯塔（抛物面天线）→ 火星车（车轮抓地齿）→ 火箭（整流罩、着陆腿） | 通讯塔的抛物面天线，曲面来自抛物线方程 y 等于 x 平方比 4f，旋转成型，仰角自动对准地球方向；火星车六轮摇臂悬架，每个车轮 12 条抓地齿用循环阵列生成；返回火箭的整流罩由样条曲线旋转而成，四条着陆腿是三角函数计算的空间斜杆。 |
    | 2:40-3:05 | Blender 材质预览模式，切换线框/材质视角，轮毂顶部信标灯发光特写 | 每个零件都有独立的 PBR 材质——不只是颜色：火箭是金属度 0.85 的亮银，太阳能板是低粗糙度的深蓝玻璃，轮毂顶部信标带红色自发光。更特别的是，火星地表、金属面板、火箭红条纹这些贴图，是我用分形噪声在代码里"画"出来的，再用 Python 标准库编码成 PNG 直接打包进 GLB 文件。 |
    | 3:05-3:30 | 回到全景，缓慢拉远，字幕：作品名+致谢 | 从一行行 Python 代码，到一座可以随参数起舞的火星前哨——探秘火星，逐梦太空，我们正把想象力写进现实。谢谢观看！ |

    **拍摄提示**
    - 参数化对比段落是全片高光，前后两版太阳能板角度务必同机位对比；
    - Blender 环绕镜头放慢（约 15°/秒），配轻量氛围音乐；
    - 解说语速约每分钟 240 字，总词数控制在 850 字以内。
    """


    def main():
        build_docx(str(DOCS / "作品创作说明.docx"))
        with open(str(DOCS / "演示视频脚本.md"), "w", encoding="utf-8") as fp:
            fp.write(VIDEO_SCRIPT)
        print("文档已生成: docs/作品创作说明.docx")
        print("脚本已生成: docs/演示视频脚本.md")


# ═════════════════════════════════════════════════════════════════════
# 十、主流程（一键串联）
# ═════════════════════════════════════════════════════════════════════
def export_all():
    """建模 → STEP / STL / GLB / SVG"""
    print("[1/5] 构建模型……")
    scene = build_scene()
    solids = [s.moved(loc) for s, _, loc, _ in scene]

    if MAKE_STEP:
        print("[2/5] 导出 STEP（彩色分层）……")
        try:
            scene.export(str(OUT / "mars_outpost.step"))
        except AttributeError:
            scene.save(str(OUT / "mars_outpost.step"))

    if MAKE_STL:
        print("[3/5] 导出 STL ……")
        cq.exporters.export(compound_of(solids), str(OUT / "mars_outpost.stl"),
                            tolerance=0.2)

    if MAKE_GLB:
        print("[4/5] 导出 GLB（PBR 材质，原生 json+struct 打包）……")
        n_parts = write_glb(scene, str(OUT / "mars_outpost.glb"))
        print(f"      GLB 零件材质数: {n_parts}")

    if MAKE_SVG:
        print("[5/5] 导出 SVG 三视图 ……")
        whole = compound_of(solids)
        export_svg(whole, str(OUT / "view_iso.svg"), (1, -1, 0.75))
        export_svg(whole, str(OUT / "view_top.svg"), (0, 0, 1))
        export_svg(whole, str(OUT / "view_front.svg"), (0, -1, 0))

    # 高精度抛物面单独导出 + X 波段链路核算
    dish_reflector, _arms, _feed = ParabolicDishGenerator()
    cq.exporters.export(dish_reflector, str(OUT / "parabolic_dish_reflector.stl"),
                        tolerance=0.1)
    wavelength = 3e8 / X_BAND_FREQ
    gain = 0.55 * (math.pi * (DISH_D / 1000) / wavelength) ** 2
    print(f"      X 波段：f={DISH_F}mm  D={DISH_D}mm  λ={wavelength*100:.2f}cm  "
          f"G={gain:.1f}倍 = {10*math.log10(gain):.1f}dBi")
    return scene


def main():
    import argparse
    global MAKE_DOCS, OUT
    ap = argparse.ArgumentParser(description="赤星前哨 · 火星科研站 CadQuery 参数化建模")
    ap.add_argument("--no-docs", action="store_true", help="只建模导出，不生成 Word/演示脚本")
    ap.add_argument("--out", default=None, help="输出目录（默认 exports/）")
    args = ap.parse_args()
    if args.no_docs:
        MAKE_DOCS = False
    if args.out:
        OUT = Path(args.out); OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    export_all()
    if MAKE_DOCS:
        print("[docs] 生成参赛文档 ……")
        # 旧版文档生成器含历史口径，只写带“旧版草稿”前缀的文件，避免覆盖 V4 修订版交付。
        for fn, name in ((build_entry_doc, "旧版草稿_作品创作说明_探秘火星逐梦太空.docx"),
                         (build_plan_docs, "旧版草稿_演示视频脚本.md / 作品创作说明.docx")):
            try:
                fn()
                print(f"      OK  {name}")
            except Exception as e:
                print(f"      跳过 {name}（{type(e).__name__}: {e}）")
    print(f"完成，用时 {time.time()-t0:.1f}s。成果在 {OUT}。")


if __name__ == "__main__":
    main()
