# -*- coding: utf-8 -*-
"""生成 V4 的 Word 说明、可编辑答辩 PPT、海报。需在带 python-docx/python-pptx/Pillow 的 Python 中运行。"""
from pathlib import Path
import json, math, os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from docx import Document
from docx.shared import Cm, Pt as DPt, RGBColor as DRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'exports/v4'; OUT.mkdir(exist_ok=True)
F = json.loads((ROOT / 'docs/project_facts.json').read_text('utf8'))
R = F['ring']; G = F['artificial_gravity']; G_ = F['glb']
IMG = ROOT / 'exports/v3'

# ---------- poster ----------
def make_poster():
    src = IMG / 'orbit/f_0001.png'
    if not src.exists(): src = IMG / 'rocket/f_0078.png'
    im = Image.open(src).convert('RGB').resize((1920, 1080), Image.Resampling.LANCZOS).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); px = ov.load()
    for y in range(420, 1080):
        a = int(205 * ((y - 420) / 660) ** 1.5)
        for x in range(1920): px[x, y] = (5, 9, 16, a)
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    d.rectangle((80, 785, 92, 990), fill=(255, 176, 120))
    d.text((125, 752), '探秘火星逐梦太空 · 三维设计项目 · 初中组', font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 40), fill=(255, 190, 140))
    d.text((122, 815), '赤星前哨 · 火星科研站', font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 94), fill=(244, 241, 235))
    d.text((125, 950), 'CadQuery 参数化建模    |    七年级  张莫轩    指导教师  董红涛', font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 32), fill=(205, 214, 224))
    im.convert('RGB').save(OUT / 'poster.jpg', quality=95, optimize=True)

# ---------- PPT ----------
W, H = Inches(13.333), Inches(7.5)
BG = RGBColor(11, 22, 36); PANEL = RGBColor(20, 39, 60); TXT = RGBColor(244, 241, 235); MUT = RGBColor(173, 191, 209); ACC = RGBColor(255, 176, 120); AQUA = RGBColor(120, 223, 207)

def add_rect(slide, x, y, w, h, color, line=None):
    from pptx.enum.shapes import MSO_SHAPE
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line: sh.line.color.rgb = line
    else: sh.line.fill.background()
    return sh

def tb(slide, x, y, w, h, text, size=20, color=TXT, bold=False, font='Microsoft YaHei', align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(x, y, w, h); tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(0); tf.margin_top = tf.margin_bottom = Pt(0)
    lines = text if isinstance(text, list) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(9)
        run = p.add_run(); run.text = line; run.font.size = Pt(size); run.font.bold = bold; run.font.name = font; run.font.color.rgb = color
        run.font._element.rPr.set(qn('a:ea'), font) if False else None
    return box

def make_ppt():
    prs = Presentation(); prs.slide_width = W; prs.slide_height = H
    blank = prs.slide_layouts[6]
    slides_data = [
        ('赤星前哨 · 火星科研站', ['探秘火星逐梦太空 · 三维设计项目 · 初中组', '作者：张莫轩　指导教师：董红涛', '河北省秦皇岛市经济技术开发区第一中学'], '封面。介绍作品名称、组别和作者信息。', 'orbit/f_0001.png'),
        ('问题与设计任务', ['火星地面环境：低温、干燥、大气稀薄、重力约为地球 3/8', '设计目标：把居住、实验、温室、能源、通信、探测与返回设施组织为可读的整体方案', '作品定位：CadQuery 参数化概念模型，重点展示结构关系与计算思维'], '说明项目要解决的真实情境，强调这是概念设计，不是飞行器认证方案。', None),
        ('总体布局与功能分区', ['中央：环形居住舱、科研实验舱、加压廊道', '北侧：测地线温室（三层水培架 + 程序化叶菜）', '西/南：光伏翼阵与气象站；东/东南：深空通信塔、发射区、ISRU 制氧站、六轮火星车', '模型同时保留地形、道路、人物比例尺，便于建立空间尺度感'], '按方位讲清分区，避免逐件罗列。所有设施都在同一CAD坐标系装配。', 'orbit/f_0648.png'),
        ('旋转居住舱：人工重力研究构想', [f"中心线半径 R = {R['centreline_radius_m']} m；环管外径 {2*R['outer_radius_m']:.3f} m；环心高 {R['centreline_height_m']} m", '运动学：a_rot = ω²R；按径向目标 3.72 m/s² 计算约需 3.23 rpm', '火星地面：竖直火星重力与水平径向惯性效应合成，约 5.26 m/s²、方向偏离竖直约 45°', '停转后径向效应消失，但火星重力仍存在；以上是运动学概念计算，不是舒适性或安全认证'], '这里主动纠正网络流传的“停转就无重力”。地面基座始终受火星重力。若达到地球等效重力需要重新选参数，且结构/生理需要另行验证。', None),
        ('承载与运动如何分离', ['4 座格构塔 → 不转的静态轭环', '轭环与转环之间：8 组 × 3 排 = 24 只滚轮，上下排错位 7.5°', '24 只独立圆柱滚轮带伸出轮轴，单独亮钢材质；半径按环管外壁、轭环弦杆内表面相切求解', 'CAD 实测：滚轮↔环壳、滚轮↔支承间隙 <1e-4 模型 mm；下一步仍需摩擦、驱动、疲劳与热设计'], '说明本版将原先脱开约 8.15 mm 的示意球改为亮钢色圆柱滚轮组件，并消除黑球观感；几何接触成功不等于整机可运行。', 'support/f_0186.png'),
        ('参数化建模与核心算法', ['唯一参数区：RING_R / RING_TUBE / RING_Z / SUN_ELEV / EARTH_ELEV 等集中管理', '部件类：Hoop（管箍）、Porthole（舷窗）、SolarArray（光伏）、Collar（加强箍）', 'strut(p0,p1,r)：由两点差向量求长度与方向；8 组滚轮与杆件共用同一数据源', '测地线：正二十面体 2V 细分后投影到球面，保留上半球；机械臂：余弦定理逆运动学', '七档 RING_R=44→60 mm 离线重建对照；不是实时参数化仿真'], '展示代码如何把几何规律抽象成函数和类。参数化价值在于可重复、可比较。', 'rocket/f_0078.png'),
        ('关键连接修复与验证证据', ['机械臂：法兰落在前甲板，肩轴按 pivot_z 抬升；新增肩/肘/腕贯穿销轴，夹爪朝前下方', '通信天线：桁架下收 40 mm，球铰 + 背板连接；盘背加强板嵌入 0.9 mm 不穿正面', '制氧站：重建储罐封头、鞍座与管桥支腿；低温管路沿实验舱外侧铺设', '自动检查：五组关键界面最短距离 < 1e-4 模型 mm，所测实体 isValid 且机械臂合并为 1 个实体'], '讲“发现问题→分析几何→修复→自动验证”的闭环，而不是只说模型好看。', 'dish/f_0077.png'),
        ('交付物与使用说明', ['查看模型：exports/v4/station.glb（离线 viewer 同目录）', '可编辑交换：station.step；打印/高精度网格：station.stl', '演示成片：4 分 11 秒 / 1080p24 / ≤50 MB；附独立字幕', '完整体验：运行 start_viewer.py，浏览器打开 http://127.0.0.1:<port>/3D_Viewer.html', '复现：.venv/Scripts/python.exe src/mars_outpost.py --no-docs --out <dir>'], '现场演示网页；说明不能直接双击 HTML，需通过本地HTTP服务查看GLB。', None),
        ('总结与下一步', ['已交付：修正模型、统一事实表、可编辑答辩 PPT、离线网页、视频与海报', '当前定位：初中组概念设计与课堂演示作品，重点是计算思维、空间表达和诚实的技术边界', '下一步：滚轮驱动与摩擦/疲劳试验、热控/辐射/生命保障方案细化、网页 LOD 与更完整交互演示', '谢谢各位评委，欢迎提问'], '结语保持简洁，留出答辩时间。', None),
    ]
    for idx, (title, bullets, notes, img) in enumerate(slides_data, 1):
        s = prs.slides.add_slide(blank)
        add_rect(s, 0, 0, W, H, BG)
        add_rect(s, 0, 0, Inches(0.12), H, ACC)
        if idx == 1:
            tb(s, Inches(0.9), Inches(2.2), Inches(11.5), Inches(1.2), title, 46, TXT, True)
            add_rect(s, Inches(0.95), Inches(3.62), Inches(2.0), Pt(4), ACC)
            tb(s, Inches(0.95), Inches(4.0), Inches(11), Inches(2.0), bullets, 22, MUT)
            if img and (IMG / img).exists(): s.shapes.add_picture(str(IMG / img), Inches(8.2), Inches(0.3), width=Inches(4.6))
        else:
            tb(s, Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.8), title, 32, TXT, True)
            tb(s, Inches(12.15), Inches(0.38), Inches(0.6), Inches(0.3), f'{idx:02d}', 12, ACC, True, align=PP_ALIGN.RIGHT)
            body_x = Inches(0.75); body_w = Inches(7.0) if img and (IMG / img).exists() else Inches(11.8)
            tb(s, body_x, Inches(1.55), body_w, Inches(5.2), ['•  ' + b for b in bullets], 20, TXT)
            if img and (IMG / img).exists():
                s.shapes.add_picture(str(IMG / img), Inches(8.05), Inches(1.65), width=Inches(4.65))
            add_rect(s, Inches(0.75), Inches(6.95), Inches(11.8), Pt(1), PANEL)
            tb(s, Inches(0.75), Inches(7.05), Inches(11.8), Inches(0.3), '赤星前哨 · 火星科研站　|　探秘火星逐梦太空 · 初中组', 10, MUT)
        s.notes_slide.notes_text_frame.text = notes
    prs.save(OUT / '赤星前哨_答辩汇报.pptx')

# ---------- Word ----------
def make_word():
    doc = Document()
    st = doc.styles['Normal']; st.font.name = 'Microsoft YaHei'; st.font.size = DPt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    sec = doc.sections[0]; sec.top_margin = Cm(2.1); sec.bottom_margin = Cm(2.0); sec.left_margin = Cm(2.3); sec.right_margin = Cm(2.2)
    def head(txt, size=18):
        p = doc.add_paragraph(); r = p.add_run(txt); r.bold = True; r.font.size = DPt(size); r.font.name = 'Microsoft YaHei'; r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei'); r.font.color.rgb = DRGB(0x20, 0x3A, 0x55); p.space_after = DPt(6)
    def para(txt):
        p = doc.add_paragraph(txt); p.paragraph_format.space_after = DPt(5); p.paragraph_format.line_spacing = 1.25
    def bullet(txt): para('• ' + txt)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = p.add_run('赤星前哨 · 火星科研站'); r.bold = True; r.font.size = DPt(24); r.font.name = 'Microsoft YaHei'; r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run('探秘火星逐梦太空 · 三维设计项目 · 初中组\n作者：张莫轩　指导教师：董红涛\n河北省秦皇岛市经济技术开发区第一中学')
    if (IMG / 'orbit/f_0001.png').exists(): doc.add_picture(str(IMG / 'orbit/f_0001.png'), width=Cm(15.2))
    doc.add_page_break()
    head('摘要'); para('“赤星前哨·火星科研站”是一个用 Python/CadQuery 编写的参数化三维概念模型。作品把居住环、科研实验舱、加压廊道、测地线温室、光伏翼阵、气象站、深空通信塔、制氧站、六轮火星车、返回火箭等设施组织在同一火星地面基地中。本文说明设计目标、结构关系、计算原理、已完成的几何修复与验证，以及尚需工程验证的边界。')
    head('一、设计背景与目标'); para('火星表面低温、干燥，大气稀薄，重力约为地球的 3/8。面向初中阶段的 STEM 探究，本作品不把模型定位为可执行任务或在轨飞行器认证，而是作为基地概念方案、参数化建模与课堂比较实验的载体。')
    head('二、总体布局与几何单位'); para(f"CAD 模型以模型毫米建模，Blender 展示按 1 模型 mm = {F['unit']['display_scale_m_per_model_mm']} m 换算。居住环中心线半径 RING_R={R['RING_R_mm']} mm，即 {R['centreline_radius_m']} m；管半径 {R['RING_TUBE_mm']} mm，壁厚 {R['RING_WALL_mm']} mm；环心高 {R['RING_Z_mm']} mm，即 {R['centreline_height_m']} m。展示比例下环外径 {2*R['outer_radius_m']:.3f} m。模型含 {G_['meshes']} 个网格、{G_['triangles']:,} 个三角面、{G_['materials']} 种材质。各设施位置和建模函数集中在 src/mars_outpost.py。")
    head('三、旋转居住环与人工重力研究'); para('必须区分两种背景：轨道自由落体空间站可以用旋转惯性效应提供等效重力；本项目是火星地面基地，竖直向下的火星重力始终存在。')
    para(f"运动学模型：径向向心加速度 a_rot = ω²R；取中心线半径 R={R['centreline_radius_m']} m，若以径向加速度 3.72 m/s² 为目标，ω≈{math.sqrt(3.72/R['centreline_radius_m']):.4f} rad/s，约 {G['rpm_for_target_radial']} rpm。实际站人地板半径与中心线不同，按内壁外表面约 {R['floor_radius_m']} m 估计，径向加速度会更高。")
    para(f"若环轴竖直，火星地面重力 g=3.72 m/s² 与径向惯性效应垂直，静止站立者的等效重力大小为 sqrt(g²+a_rot²)。在 3.2307 rpm、中心线参考半径 32.5 m 下约为 {G['resultant_m_s2']:.2f} m/s²，方向与竖直方向夹角约 {G['tilt_from_vertical_deg']:.1f}°。环停转时径向效应消失，但火星重力仍然存在，结果为 3.72 m/s²。因此本作品把它定位为人工重力研究构想，不宣称已经实现舒适载人重力环境。")
    head('四、承载与运动分离：轭环与滚轮'); para('四座格构塔托住静态轭环；环体作为转动研究部件位于中央回转支承上。轭环与转环之间布置 8 组 × 3 排滚轮。旧版用半径 0.55 mm 的示意球，球心位于 R_SUP−0.9 mm，实测与环壳脱开约 8.15 模型 mm。V4 根据环管圆截面和轭环 48 段直弦中点位置求解每排滚轮半径，V4.1 改为独立圆柱滚轮组件（轮轴沿切线方向、带伸出端轴、亮钢色独立材质），轮面与环管外壁和弦杆内表面相切；上下排错开 7.5° 相邻弦中点以避免互穿。CAD 实测滚轮-环壳、滚轮-轭环支承间隙均小于 1e-4 模型 mm。滚轮仅做几何接触验证，摩擦、驱动、疲劳和热变形仍需后续研究。')
    head('五、关键连接修复'); bullet('火星车机械臂：基座落在前甲板，肩轴以 pivot_z 抬升；新增肩/肘/腕贯穿销轴，夹爪朝前下方。'); bullet('通信天线：桁架下收 40 mm，新增法兰、球铰与随盘倾转的背板；盘背加强板嵌入 0.9 mm 不穿正面。'); bullet('制氧站：重建储罐封头、鞍座与管桥支腿；低温管路从制氧站北壁引出沿实验舱外侧接向平台。'); para('tools/verify_mounts.py 检查车体↔机械臂、塔架↔天线座、制氧站↔管路、环壳↔滚轮、滚轮↔轭环五组界面，均要求 isValid 且最短距离 < 1e-4 模型 mm。')
    head('六、参数化建模与计算思维'); para('源码按“唯一参数区→几何工具→部件类→分区设施函数→整站装配→导出→文档”组织。Hoop、Porthole、SolarArray、Collar 四个类封装重复部件；strut(p0,p1,r) 用两点差向量求长度和方向，服务塔架、桁架和辐条；calculate_inverse_kinematics 用余弦定理求机械臂关节角；测地线温室使用正二十面体 2V 细分并投影到球面。tools/stages3.py 对 RING_R=44、46.7、49.3、52、54.7、57.3、60 mm 做七档全模型离线重建，属于离线对照，不是实时形变仿真。')
    head('七、交付物与复现'); para('V4 交付：station.glb（查看）、station.step（可编辑交换）、station.stl（网格）；离线 3D 查看器（3D_Viewer.html + vendor/model-viewer.min.js + start_viewer.py）；可编辑答辩 PPT；演示成片（4 分 11 秒、1080p24、47,596,179 字节）；海报与形变 GIF。源码运行：.venv/Scripts/python.exe src/mars_outpost.py --no-docs --out <目录>。模型查看：在本目录执行 python start_viewer.py，浏览器访问打印出的本地 HTTP 地址，不要直接双击 HTML（file:// 会被浏览器跨域策略拦截）。')
    head('八、局限与后续工作'); para('本作品是初中组概念设计与课堂演示，不是载人航天器认证设计。旋转人工重力的地面合力、舒适性、科里奥利效应和结构承载仍需工程验证；返回火箭动力段为概念外形，不代表离子推进已完成火星起飞验证；天线增益计算采用缩尺口径，不能直接等同展示尺寸实物；网页与视频面向科普展示。后续重点是驱动/热控/辐射/生命保障方案细化、滚轮摩擦与疲劳试验、网页模型 LOD 与交互增强。')
    doc.save(OUT / '作品创作说明_探秘火星逐梦太空_修订版.docx')

if __name__ == '__main__':
    make_poster(); make_ppt(); make_word(); print('release docs built')
