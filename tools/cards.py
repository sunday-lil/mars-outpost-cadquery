# -*- coding: utf-8 -*-
"""五幕演示片 2D 图形卡片生成（PIL → 1920×1080 PNG）。
输出: exports/cards/
"""
import os, re, io, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "exports", "cards"); os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
BG = (13, 16, 21); PANEL = (22, 27, 35); TXT = (244, 239, 230); DIM = (150, 143, 130)
AMBER = (198, 124, 68); GREEN = (126, 205, 150); BLUE = (128, 176, 226); RED = (232, 128, 112); PURPLE = (176, 150, 228)

F_B = "C:/Windows/Fonts/msyhbd.ttc"; F_R = "C:/Windows/Fonts/msyh.ttc"
F_M = "C:/Windows/Fonts/consola.ttf"; F_MB = "C:/Windows/Fonts/consolab.ttf"
_cache = {}
def font(path, px):
    k = (path, px)
    if k not in _cache: _cache[k] = ImageFont.truetype(path, px)
    return _cache[k]

def is_cjk(ch): return ord(ch) > 0x2E7F

def draw_mixed(d, x, y, s, px, fill):
    """代码行：ASCII 用 Consolas，中文注释落到微软雅黑（保持等宽对齐）"""
    fm = font(F_M, px); fc = font(F_R, int(px * 0.92))
    for ch in s:
        f = fc if is_cjk(ch) else fm
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch)

def base():
    im = Image.new("RGB", (W, H), BG); return im, ImageDraw.Draw(im)

def pill(d, x, y, text, px, fg, bg=None):
    f = font(F_B, px); w = f.getlength(text) + px * 1.2
    if bg: d.rounded_rectangle([x, y, x + w, y + px * 1.9], radius=px * 0.5, fill=bg)
    d.text((x + px * 0.6, y + px * 0.32), text, font=f, fill=fg)
    return w

# ══════════ 1. 片头 ══════════
im, d = base()
d.text((W // 2, 96), "河北省中小学「人工智能 +」科学教育实践活动", font=font(F_R, 34), fill=DIM, anchor="mm")
d.line([(W // 2 - 320, 150), (W // 2 + 320, 150)], fill=(60, 52, 44), width=2)
d.text((W // 2, 400), "赤星前哨 · 火星科研站", font=font(F_B, 132), fill=TXT, anchor="mm")
d.text((W // 2, 540), "探秘火星逐梦太空 · 三维设计项目 · 初中组", font=font(F_R, 48), fill=AMBER, anchor="mm")
d.line([(W // 2 - 90, 612), (W // 2 + 90, 612)], fill=AMBER, width=4)
d.text((W // 2, 706), "CadQuery 参数化建模  ·  235 万面  ·  60 秒一键重建", font=font(F_R, 32), fill=DIM, anchor="mm")
d.text((W // 2, 1000), "参赛作品演示视频", font=font(F_R, 28), fill=(110, 104, 94), anchor="mm")
im.save(os.path.join(OUT, "act1_title.png"))

# ══════════ 2. 章节卡通用 ══════════
def chapter(no, title, sub, fname, color=AMBER):
    im, d = base()
    d.rectangle([0, 0, 14, H], fill=color)
    d.text((150, 380), no, font=font(F_MB, 120), fill=color)
    d.text((150, 540), title, font=font(F_B, 92), fill=TXT)
    d.line([(156, 676), (156 + 740, 676)], fill=(70, 62, 52), width=3)
    d.text((156, 712), sub, font=font(F_R, 38), fill=DIM)
    im.save(os.path.join(OUT, fname))

chapter("ACT 02", "核心结构与创新", "静态轭环与滚轮  ·  2V 测地线温室  ·  离子推进动力段", "act2_ch.png")
chapter("ACT 03", "辅助细节与空间美学", "俯冲 · 温室内漫游 · 制氧站与火星车 · 气象与能源 · 收束", "act3_ch.png")
chapter("ACT 04", "极客代码与参数形变", "七层结构  ·  核心算法  ·  改一个数，整站自动重构", "act4_ch.png", PURPLE)
chapter("ACT 05", "实用价值与总结", "一条命令出全部成果  ·  从模型到文档的完整复现", "act5_ch.png", GREEN)

# ══════════ 3. Act4 代码卡 ══════════
src = io.open(os.path.join(ROOT, "src", "mars_outpost.py"), encoding="utf-8").read().splitlines()
def excerpt(start_pat, n):
    i = next(k for k, l in enumerate(src) if l.startswith(start_pat))
    return [l.rstrip() for l in src[i:i + n]]

def code_card(title, tag, lines, footer, fname, accent=BLUE, px=23, top=206, hl=()):
    im, d = base()
    d.rectangle([0, 0, 12, H], fill=accent)
    d.text((110, 62), tag, font=font(F_B, 30), fill=accent)
    d.text((110, 108), title, font=font(F_B, 62), fill=TXT)
    # 面板
    step = px + 13
    d.rounded_rectangle([96, top - 34, 1340, top - 34 + len(lines) * step + 52], radius=18, fill=PANEL, outline=(52, 60, 72), width=2)
    y = top
    for k, l in enumerate(lines):
        d.text((134, y + 2), f"{k + 1:2d}", font=font(F_M, px - 4), fill=(86, 92, 104))
        col = TXT
        st = l.strip()
        if st.startswith("#") or st.startswith('"""') or st.startswith("'''"): col = (132, 148, 128)
        if hl and (k + 1) in hl:
            d.rounded_rectangle([122, y - 3, 1330, y + px + 20], radius=8, fill=(40, 46, 58))
        draw_mixed(d, 196, y, l, px, col)
        y += step
    d.text((110, H - 234), footer, font=font(F_R, 32), fill=DIM)
    d.text((W - 70, H - 234), "src/mars_outpost.py", font=font(F_M, 26), fill=(110, 114, 124), anchor="ra")
    im.save(os.path.join(OUT, fname))

hoop = [
 "class Hoop(Part):",
 '    """环向管箍：套在环管外的一圈细圆环，把长管分成若干舱段。"""',
 "    def __init__(self, major_r, tube_r, thickness=0.7, offset_r=0.9,",
 "                 z=0.0, center=(0.0, 0.0), count=12):",
 "        super().__init__(center, z)",
 "        self.major_r = major_r        # 环体的中心半径",
 "        self.tube_r = tube_r          # 环管半径",
 "        self.thickness = thickness    # 箍的截面半径",
 "        self.offset_r = offset_r      # 箍相对外壁的凸出量",
 "        self.count = count            # 均布数量",
 "    def at(self, angle_deg):",
 "        r = self.tube_r + self.offset_r",
 "        pos = self._polar(self.major_r, angle_deg)",
 "        return (cq.Solid.makeTorus(r, self.thickness)",
 "                .rotate((0, 0, 0), (0, 1, 0), 90)              # 立起来",
 "                .rotate((0, 0, 0), (0, 0, 1), angle_deg + 90)  # 转到该方位",
 "                .translate(pos))",
 "    def evenly(self, count=None):",
 "        return [self.at(a) for a in self._angles(count or self.count)]",
]
code_card("部件类 · Hoop 管箍", "算法 ①  循环 + 三角函数 · 极坐标阵列", hoop,
          "写一次  →  Hoop(...).evenly(12)  →  12 道管箍沿环均布（节选，空行略）", "act4_code1.png", accent=BLUE, px=19, top=214,
          hl=(11, 12, 13, 14, 15, 16, 17, 18, 19))

strut = [
 "def strut(p0, p1, r, r_end=None):",
 '    """连接空间两点的斜杆（三角函数定向）。"""',
 "    dx, dy, dz = (p1[i] - p0[i] for i in range(3))",
 "    length = math.sqrt(dx * dx + dy * dy + dz * dz)",
 "    if r_end is None:",
 '        body = cq.Workplane("XY").circle(r).extrude(length)',
 "    else:",
 '        body = (cq.Workplane("XY").circle(r)',
 '                .workplane(offset=length).circle(r_end).loft())',
 "    return (body",
 "            .rotate((0, 0, 0), (0, 1, 0),",
 "                    math.degrees(math.atan2(math.hypot(dx, dy), dz)))",
 "            .rotate((0, 0, 0), (0, 0, 1),",
 "                    math.degrees(math.atan2(dy, dx)))",
 "            .translate(p0))",
]
code_card("工具函数 · strut 两点连一杆", "算法 ②  向量 + 反正切 · 任意方向定向", strut,
          "所有塔架、桁架、辐条共用这一个函数 —— 写对一次，全站不歪", "act4_code2.png", accent=AMBER, px=24, top=214,
          hl=(10, 11, 12, 13, 14, 15))

# ══════════ 4. Act4 分层架构图 ══════════
im, d = base()
d.rectangle([0, 0, 12, H], fill=PURPLE)
d.text((110, 62), "ARCHITECTURE", font=font(F_MB, 30), fill=PURPLE)
d.text((110, 108), "一份源码 · 七层单向调用", font=font(F_B, 62), fill=TXT)
layers = [("① 参数区", "RING_R · PANEL_N · POS_*", AMBER),
          ("② 几何工具", "polar() · strut() · post() · revolve_z()", BLUE),
          ("③ 部件类", "Part / Hoop / Porthole / SolarArray / Collar", PURPLE),
          ("④ 设施函数", "build_dome() · build_hi_support() … 共 16 个", GREEN),
          ("⑤ 装配", "build_scene() → cq.Assembly", BLUE),
          ("⑥ 导出", "tessellate() · write_glb() · export_svg()", AMBER),
          ("⑦ 文档", "build_entry_doc() → 参赛 Word", DIM)]
y = 226
for name, desc, col in layers:
    d.rounded_rectangle([120, y, 1290, y + 80], radius=14, fill=PANEL, outline=(50, 56, 68), width=2)
    d.rounded_rectangle([120, y, 136, y + 80], radius=14, fill=col)
    d.text((166, y + 40), name, font=font(F_B, 38), fill=TXT, anchor="lm")
    draw_mixed(d, 470, y + 23, desc, 29, (196, 192, 184))
    y += 86
d.text((110, H - 234), "改一处，全链自动跟随：参数 → 几何 → 装配 → 导出 → 文档", font=font(F_R, 32), fill=DIM)
d.text((W - 70, H - 234), "调用方向严格单向，无循环依赖", font=font(F_R, 30), fill=(140, 134, 122), anchor="ra")
im.save(os.path.join(OUT, "act4_arch.png"))

# ══════════ 5. Act4 命令行卡 ══════════
im, d = base()
d.rounded_rectangle([120, 150, 1800, 838], radius=20, fill=(10, 12, 16), outline=(56, 62, 74), width=2)
for i, c in enumerate(((232, 96, 88), (230, 190, 90), (110, 200, 120))):
    d.ellipse([160 + i * 44, 186, 182 + i * 44, 208], fill=c)
d.text((960, 197), "终端 — 一键出全部成果", font=font(F_R, 28), fill=(120, 124, 134), anchor="mm")
lines = [("$ .venv\\Scripts\\python.exe src\\mars_outpost.py", TXT),
         ("[1/5] 构建模型 ……", (170, 200, 180)), ("[2/5] 导出 STEP（彩色分层）……", (170, 200, 180)),
         ("[3/5] 导出 STL ……", (170, 200, 180)), ("[4/5] 导出 GLB（PBR 材质）……    GLB 零件材质数: 36", (170, 200, 180)),
         ("[5/5] 导出 SVG 三视图 ……", (170, 200, 180)),
         ("      X 波段：f=45mm  D=120mm  λ=3.57cm  G=61.3倍 = 17.9dBi", (206, 190, 130)),
         ("[docs] 生成参赛文档 ……", (170, 200, 180)),
         ("完成，用时 60.6s。成果在 exports/ 与 docs/。", GREEN)]
y = 252
for s, col in lines:
    draw_mixed(d, 190, y, s, 36, col); y += 64
d.text((120, H - 234), "同一个脚本：建模 → 导出 → 文档，中间不需要人参与", font=font(F_R, 32), fill=DIM)
im.save(os.path.join(OUT, "act4_cli.png"))

# ══════════ 6. Act5 使用说明 & 成果 ══════════
im, d = base()
d.rectangle([0, 0, 12, H], fill=GREEN)
d.text((110, 62), "QUICK START", font=font(F_MB, 30), fill=GREEN)
d.text((110, 108), "三步复现 · 任何人都能跑起来", font=font(F_B, 62), fill=TXT)
steps = [("①", "生成模型与文档", ".venv\\Scripts\\python.exe src\\mars_outpost.py", "约 60 秒 → GLB / STEP / STL / 三视图 / Word"),
         ("②", "叠加地形与叶菜", "blender -b -P blender\\overlay.py", "导入高模 + 地形 + 664 株叶菜 → 出定片"),
         ("③", "渲染运镜与成片", "blender -b -P blender\\make_film2.py", "13 个机位 → tools/assemble_final.py → MP4")]
y = 218
for no, t, cmd, out in steps:
    d.rounded_rectangle([110, y, 1810, y + 160], radius=18, fill=PANEL, outline=(50, 58, 68), width=2)
    d.text((170, y + 80), no, font=font(F_B, 70), fill=GREEN, anchor="lm")
    d.text((290, y + 34), t, font=font(F_B, 40), fill=TXT, anchor="lm")
    d.text((290, y + 83), cmd, font=font(F_M, 33), fill=BLUE, anchor="lm")
    d.text((290, y + 129), out, font=font(F_R, 29), fill=DIM, anchor="lm")
    y += 176
d.text((110, H - 234), "环境：项目自带 .venv（Python 3.12 · cadquery 2.8 · OCP 7.9.3.1.1）＋ Blender 5.3", font=font(F_R, 30), fill=DIM)
im.save(os.path.join(OUT, "act5_usage.png"))

im, d = base()
d.rectangle([0, 0, 12, H], fill=GREEN)
d.text((110, 62), "DELIVERABLES", font=font(F_MB, 30), fill=GREEN)
d.text((110, 108), "一个模型，六种交付形态", font=font(F_B, 62), fill=TXT)
cards = [("32 个网格", "235 万三角面", "GLB 最终高模", BLUE), ("11 mm", "全站 .step 可编辑", "STEP 工程文件", AMBER),
         ("0.2", "公差 .stl", "STL 打印文件", PURPLE), ("4 张", "正/俯/侧/等轴", "三视图", GREEN),
         ("10 页", "6 章 · 8 表 · 4 图", "作品创作说明 .docx", AMBER), ("1080P", "≤ 5 分钟 · ≤ 50 MB", "演示视频 .mp4", RED)]
for i, (big, mid, name, col) in enumerate(cards):
    x = 110 + (i % 3) * 580; y = 232 + (i // 3) * 318
    d.rounded_rectangle([x, y, x + 545, y + 280], radius=20, fill=PANEL, outline=(50, 58, 68), width=2)
    d.rectangle([x, y + 24, x + 8, y + 256], fill=col)
    d.text((x + 40, y + 74), big, font=font(F_B, 68), fill=TXT, anchor="lm")
    d.text((x + 40, y + 156), mid, font=font(F_R, 33), fill=DIM, anchor="lm")
    d.text((x + 40, y + 224), name, font=font(F_B, 35), fill=col, anchor="lm")
d.text((110, H - 234), "全部成果由同一份源码与同一套脚本生成，可完整复现", font=font(F_R, 30), fill=DIM)
im.save(os.path.join(OUT, "act5_outputs.png"))

im, d = base()
d.rectangle([0, 0, 12, H], fill=AMBER)
d.text((W // 2, 300), "赤星前哨 · 火星科研站", font=font(F_B, 120), fill=TXT, anchor="mm")
d.text((W // 2, 440), "探秘火星逐梦太空 · 三维设计项目 · 初中组", font=font(F_R, 44), fill=AMBER, anchor="mm")
d.line([(W // 2 - 120, 512), (W // 2 + 120, 512)], fill=AMBER, width=4)
d.text((W // 2, 600), "七年级  张莫轩", font=font(F_B, 52), fill=TXT, anchor="mm")
d.text((W // 2, 682), "指导教师  董红涛", font=font(F_R, 42), fill=DIM, anchor="mm")
d.text((W // 2, 762), "河北省秦皇岛市经济技术开发区第一中学", font=font(F_R, 38), fill=DIM, anchor="mm")
d.text((W // 2, 836), "谢 谢 观 看", font=font(F_B, 54), fill=(170, 158, 138), anchor="mm")
im.save(os.path.join(OUT, "act5_end.png"))
print("CARDS_OK")
