# -*- coding: utf-8 -*-
"""唯一的文档内容源：生成 Markdown 与 LaTeX 两种版本，保证内容不漂移。

用法：
    python tools/doc_source.py            # 同时生成 docs/作品创作说明.md 与 .tex
"""

import io
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
IMG = "../exports"          # 文档在 docs/，图片在 exports/

TITLE = "作品创作说明"
PROJECT = "赤星前哨 · 火星科研站"
SUBTITLE = "探秘火星逐梦太空 · 三维设计项目"
META = [
    ("作品名称", PROJECT),
    ("参赛组别", "初中组（七年级）"),
    ("作品类型", "三维模型 + 代码编程综合制作"),
    ("姓　　名", "张莫轩"),
    ("学　　校", "河北省秦皇岛市经济技术开发区第一中学"),
    ("指导教师", "董红涛"),
    ("提交日期", "＿＿＿＿年＿＿月＿＿日"),
]

# ══════════════════════════════════════════════════════════════
#  正文：block = (类型, 内容)
#    h1 / h2 / p / ul / table / figure / code
# ══════════════════════════════════════════════════════════════
BLOCKS = [
    ("h1", "一、我为什么想做这个"),
    ("p", "我从小就想知道人在火星上怎么活。查完资料发现火星有三个大麻烦："),
    ("ul", ["没有空气，人出去几分钟就不行；",
            "重力小，只有地球的三分之一，人在上面待久了骨头会变脆；",
            "特别冷，白天零下二十度，晚上零下八十度。"]),
    ("p", "所以我做的不是一个好看的火星房子，而是想办法把这三点都解决掉的基地。我的办法是："
          "让人住在一个会转的大圆环里，用转出来的力补上重力；把房子都做成密封的管子，用走廊连起来；"
          "空气不靠从地球运，而是用火星上的冰和二氧化碳自己做；吃的靠温室种菜。"
          "这四件事凑齐，人才可能长期待下去。"),
    ("p", "还有一点是我自己没想到的收获：整个基地是「用代码画」的。所有尺寸都写在文件开头，"
          "改几个数、重新跑一遍，60 秒后就是一个新方案。以后要设计 200 米、400 米不同大小的基地，不用重画。"),

    ("h1", "二、基地长什么样"),
    ("p", "我把基地摆成一个「中间一个大环、四周六个区」的样子。中间那个环就是住人的地方，直径 65 米，"
          "挂在离地 55 米高的地方，靠 4 座铁塔托着。往外一圈是实验舱、温室、制氧站、太阳能板、通信塔、火箭发射台。"
          "再用一条条路把它们连起来，人可以从住的地方走到任何一个区。"),
    ("p", "我特意做了三种大小的东西放在一起：大环（65 米）、铁塔（47 米）、人（1.8 米）。"
          "这样看图的人一眼就知道这个基地有多大——如果只有环和塔，看不出 scale。"),
    ("table", [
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
    ]),
    ("figure", ("final_overview.png", "图 1　我做好的基地（带地形和温室里的菜）")),

    ("h1", "三、我算过的几个数"),
    ("p", "老师说过一句话：不计算的模型就是画着玩。所以下面这几个数我是一步步算出来的，不是随便填的。"),

    ("h2", "3.1 环要转多快"),
    ("p", "人站在环里，是被「甩」着贴在墙上的。转得越快，感觉越重。公式是："),
    ("code", "a = ω² × R\n\nω 是转多快（角速度），R 是环的半径"),
    ("p", "我的环绕一圈半径 33.2 米。如果每分钟转 3.2 圈，算出来人被甩的力度是 3.72 米每二次方秒——"
          "正好是火星表面的重力。这样人在环里和在火星地面上，体重感觉一样，不用来回适应。"
          "转太快人会头晕，转太慢又不够重，3.2 圈是算出来的中间值。"),

    ("h2", "3.2 大锅盖为什么是弯的"),
    ("p", "通信用的抛物面天线（就是那个大锅盖），弯的形状不是随便弯的，是一条数学曲线："),
    ("code", "z = r² ÷ (4f)\n\nr 是离中心的距离，f 是焦点距离"),
    ("p", "我取焦点 45 毫米、口径 120 毫米，这样所有反射来的信号都会聚到同一个点上，接收器就放在那个点。"
          "按 8.4 GHz 算，这个锅盖能把信号放大 61 倍（17.9 dBi）。如果口径改成 200 毫米，还能更强，"
          "代码里改一个数就行。"),

    ("h2", "3.3 环会不会被自己转散"),
    ("p", "环转起来，管壁一直被往外拉。这个拉力可以用一个很简单的式子估："),
    ("code", "σ = ρ × a × R\n\nρ 是面密度，a 是环缘加速度，R 是环半径"),
    ("p", "算出来大约是 0.97 兆帕。这个数其实很小——铝能承受两三百兆帕，所以环不会被拉断。"
          "真正危险的是另一种情况：管壁太薄，会被压瘪（叫屈曲）。所以我把壁厚留到 1 米，"
          "这样被压瘪的临界值大约是工作受力的 6 倍，够安全。"),
    ("p", "这也是我改了很多次的地方：一开始壁厚只画了 0.3 米，算完发现太危险，最后定在 1 米。"),

    ("h2", "3.4 主要参数表"),
    ("table", [
        ["东西", "代码里的名字", "我用的值", "可以改的范围", "改了会怎样"],
        ["环的半径", "RING_R", "52（模型里的毫米）", "40 – 70", "环变大，重力变大，塔要加高"],
        ["环管子的粗细", "RING_TUBE", "13", "9 – 18", "管子粗，里面空间大，但更重"],
        ["环挂多高", "RING_Z", "74", "60 – 90", "挂得高，下面能过车，但塔更费料"],
        ["转多快", "算出来的", "3.2 圈/分钟", "2.5 – 4.5", "转快重力大，但人容易晕"],
        ["锅盖焦点", "DISH_F", "45 毫米", "30 – 80", "影响锅盖深浅"],
        ["锅盖口径", "DISH_D", "120 毫米", "80 – 200", "越大信号越强"],
        ["太阳能板数量", "PANEL_N", "5 块", "3 – 8", "多了电够用，少了省钱"],
        ["太阳高度角", "SUN_ELEV", "30 度", "15 – 60", "决定板子斜多少度"],
    ]),

    ("h1", "四、代码是怎么写的"),
    ("h2", "4.1 我先写了一堆重复的东西"),
    ("p", "最开始我是一块一块画的：画完环，再照着抄一遍画箍；画完一个塔，复制四份。"
          "结果文件 1800 多行，改一个尺寸要改十几处，经常漏改。"),
    ("p", "后来老师让我「包一下」，我才知道可以把重复的东西写成「类」。现在代码分成下面几层，"
          "一层用一层，不会绕回来："),
    ("table", [
        ["第几层", "放什么", "举例", "作用"],
        ["第 1 层", "所有数字", "环半径、板子数量、每个区放在哪", "改这里就能重建整个基地"],
        ["第 2 层", "小工具函数", "两点之间连一根杆、把零件摆到某个角度", "所有部件都能用"],
        ["第 3 层", "类（打包好的部件）", "管箍、舷窗、太阳能板、加强箍", "写一次，到处用"],
        ["第 4 层", "每个区一个函数", "画环的、画温室的、画制氧站的……一共 16 个", "每个函数只管一个区"],
        ["第 5 层", "拼起来", "把所有区放到一起", "变成一个完整基地"],
        ["第 6 层", "导出文件", "存成 GLB、STEP、STL、三视图", "给别人看或拿去打印"],
        ["第 7 层", "写文档", "自动生成本文档和演示脚本", "不用手打"],
    ]),
    ("h2", "4.2 我用了哪些办法"),
    ("table", [
        ["办法", "用在哪", "解决什么麻烦", "省了多少"],
        ["循环 + 算角度", "管箍 12 道、舷窗 8 扇、轮子 24 个", "把它们转着圈摆好", "12 段重复代码变成 1 行"],
        ["两点连线", "所有铁塔、桁架、辐条", "在任意两个点之间放一根杆", "所有杆共用一个函数"],
        ["旋转成形", "抛物面锅盖、环管子、喷管", "把一条曲线转一圈变成实体", "换口径只改一个数"],
        ["挖掉一块", "舷窗挖孔、散热格栅开槽", "在实体上开洞", "一次挖完，不用手工补面"],
        ["三角形细分", "温室穹顶", "把球面分成大小差不多的三角形", "杆子长度差不到 3%，能预制"],
        ["程序画贴图", "36 张贴图", "不用找图片素材，代码直接生成", "不用管版权，也不占文件夹"],
        ["用类打包", "箍、窗、板、加强环", "同一套尺寸反复传参", "重复参数从 93 处减到 29 处"],
    ]),

    ("h2", "4.3 两段我自己写的代码"),
    ("p", "第一段是「管箍」的类。以前我要写 12 遍几乎一样的代码，现在写一次，然后说「给我 12 个」就行。"),
    ("code", '''class Hoop(Part):
    """环上的箍：套在环管子外面，把长管子分成一段一段。"""

    def __init__(self, major_r, tube_r, thickness=0.7, offset_r=0.9, z=0.0, count=12):
        super().__init__(center=(0.0, 0.0), z=z)
        self.major_r = major_r        # 环的中心半径
        self.tube_r = tube_r          # 环管子多粗
        self.thickness = thickness    # 箍本身多粗
        self.offset_r = offset_r      # 箍比管子凸出多少
        self.count = count            # 一共要几个

    def at(self, angle_deg):
        """在某个角度放一个箍"""
        r = self.tube_r + self.offset_r
        return (cq.Solid.makeTorus(r, self.thickness)
                .rotate((0, 0, 0), (0, 1, 0), 90)              # 先立起来
                .rotate((0, 0, 0), (0, 0, 1), angle_deg + 90)  # 再转到这个角度
                .translate(self._polar(self.major_r, angle_deg)))

    def evenly(self, count=None):
        """把一圈平分，每个位置放一个"""
        return [self.at(a) for a in self._angles(count or self.count)]

# 用的时候就这样，一行出 12 个箍
hoops = Hoop(major_r=R_MAJ, tube_r=R_TUBE, thickness=0.7, offset_r=0.9, z=Z_RING).evenly(12)'''),
    ("p", "第二段是「两点之间连一根杆」。所有塔、所有桁架、所有辐条都用它，"
          "所以只要把这个函数写对，全站的杆件都不会歪。"),
    ("code", '''def strut(p0, p1, r, r_end=None):
    """在 p0 和 p1 两个点之间放一根圆柱，用来做杆子。"""

    dx, dy, dz = (p1[i] - p0[i] for i in range(3))     # 算出两点差多少
    length = math.sqrt(dx * dx + dy * dy + dz * dz)     # 杆子多长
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
            .translate(p0))'''),

    ("h1", "五、别人怎么用我这个作品"),
    ("h2", "5.1 需要装什么"),
    ("table", [
        ["要装的东西", "版本", "说明"],
        ["Python", "3.12（我打包在 .venv 里了）", "不用另装，直接用"],
        ["cadquery", "2.8.0", "画三维用的"],
        ["cadquery-ocp", "7.9.3.1.1", "cadquery 的内核，不能升到 8.0，升了会跑不起来"],
        ["python-docx / Pillow", "1.2.0 / 13.0.0", "生成这份文档和图片"],
        ["Blender（可选）", "5.3", "加地形、种菜、做动画"],
    ]),
    ("h2", "5.2 三步就能出结果"),
    ("p", "第一步，打开项目文件夹，运行："),
    ("code", ".venv\\Scripts\\python.exe src\\mars_outpost.py"),
    ("p", "等大约 60 秒，exports 文件夹里就会出现模型文件（GLB）和能编辑的 STEP 文件，"
          "还有正面、上面、侧面三张图，同时这份文档也会自动重新生成。"),
    ("p", "第二步（想更好看再做），加上地形和温室里的菜："),
    ("code", "blender -b -P blender/overlay.py"),
    ("p", "第三步（想交视频再做），生成演示片："),
    ("code", "blender -b -P blender/film.py     # 先渲染镜头\nbash tools/make_film.sh           # 再剪成视频"),
    ("h2", "5.3 想让环变大？改一个数"),
    ("p", "打开 src/mars_outpost.py，最上面有一段「参数区」。比如我想让环大一点："),
    ("code", "RING_R, RING_TUBE, RING_WALL, RING_Z = 62.0, 15.0, 1.2, 82.0   # 原来是 52.0 / 13.0 / 1.6 / 74.0"),
    ("p", "保存，再跑一次第一步。环、箍、舷窗、铁塔、轮子会一起跟着变，不用我一个个挪。"
          "这就是我最得意的地方——改数字比改模型快多了。"),
    ("h2", "5.4 做完了的东西在哪"),
    ("table", [
        ["想干什么", "打开哪个文件"],
        ["在网页上看模型", "exports/mars_outpost.glb（任何看 3D 的软件都能开）"],
        ["去工程软件里改", "exports/mars_outpost.step（SolidWorks、Fusion、FreeCAD 都行）"],
        ["想 3D 打印", "exports/mars_outpost.stl"],
        ["看平面图", "exports/view3_front / top / right.png"],
        ["重新生成文档", "跑一次第一步，文档会自动更新"],
    ]),

    ("h1", "六、我觉得最拿得出手的三件事"),
    ("h2", "6.1 第一件：转的环，用不转的圈托住"),
    ("p", "**麻烦在哪**：环要一直转，可它又很重。如果四座塔直接顶在环上，环就被卡死了，转不动。"
          "如果完全不托着，65 米大的环自己都会被压弯。"),
    ("p", "**我怎么解决的**：在环外面再套一个圈，这个圈不转，用四座塔托住它。"
          "然后在两个圈中间放 24 个小轮子，会转的环就在轮子上滚。这样塔只管承重，不管卡死。"),
    ("p", "**结果**：我算过轮子压在钢上的力大约是 250 兆帕，安全倍数 6 到 12 倍；"
          "塔的主杆算下来安全倍数 10.6 倍。不是「看起来能转」，是算出来确实能转。"),
    ("h2", "6.2 第二件：温室用三角形拼，不用经纬线"),
    ("p", "**麻烦在哪**：如果像地球仪那样用经纬线画半球，越靠顶上杆子挤得越密，"
          "而且每根长度都不一样，工厂没法批量做。"),
    ("p", "**我怎么解决的**：先做一个二十面体（像足球那样），再把每个三角形中间再分一次，"
          "最后得到 80 个小三角形、42 个接头。所有杆子长度差不到 3%，可以用同一种杆、同一种接头。"),
    ("p", "**结果**：温室直径 76 米，只需要一种零件，运费和施工都省了；外壳和骨架同心，采光不受遮挡。"),
    ("h2", "6.3 第三件：一套代码，能出任意大小的基地"),
    ("p", "**麻烦在哪**：设计的时候经常要比 200 米、400 米两种场地哪个好。以前每换一个尺寸就要重画一遍。"),
    ("p", "**我怎么解决的**：把所有尺寸都提成变量，每个区放在哪也用坐标算出来，不是硬画的。"),
    ("p", "**结果**：改 3 个数字（环半径、场地半径、板子数量），60 秒就能看到新方案，"
          "相当于把「改图纸」变成「改数字」。"),
    ("h2", "6.4 我对着评分表检查了一遍"),
    ("table", [
        ["评分项", "要求是什么", "我做到了吗", "我给自己打"],
        ["计算思维·算法", "用两种以上算法", "循环算角度、两点连线、旋转成形、挖洞、三角细分、程序画贴图 6 种", "4 级"],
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
    ]),
]


# ══════════════════════════════════════════════════════════════
#  Markdown
# ══════════════════════════════════════════════════════════════
def to_md():
    out = [f"# {TITLE}", "", f"## {PROJECT}", "", f"*{SUBTITLE}*", ""]
    out += ["| | |", "|---|---|"]
    for k, v in META:
        out.append(f"| {k} | **{v}** |")
    out.append("")
    for kind, val in BLOCKS:
        if kind == "h1":
            out += ["", f"## {val}", ""]
        elif kind == "h2":
            out += ["", f"### {val}", ""]
        elif kind == "p":
            out += [val, ""]
        elif kind == "ul":
            out += [f"- {x}" for x in val] + [""]
        elif kind == "table":
            head, *body = val
            out.append("| " + " | ".join(head) + " |")
            out.append("|" + "|".join(["---"] * len(head)) + "|")
            for row in body:
                out.append("| " + " | ".join(str(c) for c in row) + " |")
            out.append("")
        elif kind == "figure":
            fn, cap = val
            out += [f"![{cap}]({IMG}/{fn})", "", f"*{cap}*", ""]
        elif kind == "code":
            out += ["```python" if "class " in val or "def " in val else "```text",
                    val, "```", ""]
    return "\n".join(out).rstrip() + "\n"


# ══════════════════════════════════════════════════════════════
#  LaTeX
# ══════════════════════════════════════════════════════════════
def _tex_escape(s):
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
           "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(c, c) for c in str(s))


def _tex_inline(s):
    """把 **粗体** 转成 \\textbf{}，其余转义"""
    parts = str(s).split("**")
    buf = []
    for i, seg in enumerate(parts):
        seg = _tex_escape(seg)
        buf.append(r"\textbf{" + seg + "}" if i % 2 else seg)
    return "".join(buf)


def to_tex():
    head = r"""% !TEX program = xelatex
\documentclass[11pt,a4paper]{ctexart}
\usepackage[margin=2.3cm]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{listings}
\usepackage{xcolor}
\usepackage{caption}
\usepackage{hyperref}
\usepackage{enumitem}
\setlist[itemize]{leftmargin=1.6em,itemsep=2pt}
\captionsetup{font=small,labelsep=quad}
\renewcommand{\arraystretch}{1.25}
\definecolor{codebg}{HTML}{F6F7F9}
\definecolor{accent}{HTML}{B45F2A}
\lstset{basicstyle=\ttfamily\footnotesize,backgroundcolor=\color{codebg},
        frame=single,rulecolor=\color{gray!40},framesep=6pt,
        breaklines=true,columns=fullflexible,keepspaces=true,
        showstringspaces=false,extendedchars=true,
        literate={·}{{\textperiodcentered}}1 {²}{{$^2$}}1 {³}{{$^3$}}1 {σ}{{$\sigma$}}1 {ρ}{{$\rho$}}1 {ω}{{$\omega$}}1 {÷}{{$\div$}}1 {＝}{{=}}1 {—}{{---}}1}
\title{\vspace{-1.2cm}\Huge 作品创作说明\\[6pt]
       \Large ^{\textcolor{accent}{探秘火星逐梦太空 · 三维设计项目}}}
\author{}
\date{}
\begin{document}
\maketitle
\thispagestyle{empty}
\begin{center}
\begin{tabular}{r l}
"""
    for k, v in META:
        head += f"{_tex_escape(k)} & \\textbf{{{_tex_escape(v)}}} \\\\[2pt]\n"
    head += r"""\end{tabular}
\end{center}
\vspace{6pt}
\begin{center}
\includegraphics[width=0.86\textwidth]{../exports/final_overview.png}\\[2pt]
{\small 赤星前哨 · 火星科研站\quad 整体效果}
\end{center}
\newpage
\tableofcontents
\newpage
"""

    body = []
    for kind, val in BLOCKS:
        if kind == "h1":
            body.append(f"\n\\section*{{{_tex_escape(val)}}}\n"
                        f"\\addcontentsline{{toc}}{{section}}{{{_tex_escape(val)}}}\n")
        elif kind == "h2":
            body.append(f"\n\\subsection*{{{_tex_escape(val)}}}\n"
                        f"\\addcontentsline{{toc}}{{subsection}}{{{_tex_escape(val)}}}\n")
        elif kind == "p":
            body.append(_tex_inline(val) + "\n")
        elif kind == "ul":
            body.append("\\begin{itemize}\n" +
                        "".join("  \\item " + _tex_inline(x) + "\n" for x in val) +
                        "\\end{itemize}\n")
        elif kind == "table":
            head_row, *rows = val
            ncol = len(head_row)
            spec = "p{" + str(round(16.0 / ncol, 2)) + "cm}" * ncol
            body.append("\\begin{center}\\small\n")
            body.append(f"\\begin{{tabular}}{{{spec}}}\n\\toprule\n")
            body.append(" & ".join("\\textbf{" + _tex_escape(h) + "}" for h in head_row) + r" \\" + "\n\\midrule\n")
            for row in rows:
                body.append(" & ".join(_tex_escape(c) for c in row) + r" \\" + "\n")
            body.append("\\bottomrule\n\\end{tabular}\n\\end{center}\n")
        elif kind == "figure":
            fn, cap = val
            body.append("\\begin{figure}[htbp]\n\\centering\n"
                        f"\\includegraphics[width=0.86\\textwidth]{{../exports/{fn}}}\n"
                        f"\\caption{{{_tex_escape(cap)}}}\n\\end{{figure}}\n")
        elif kind == "code":
            body.append("\\begin{lstlisting}\n" + val + "\n\\end{lstlisting}\n")
    return head + "\n".join(body) + "\n\\end{document}\n"


def main():
    DOCS.mkdir(exist_ok=True)
    md = DOCS / "作品创作说明.md"
    tex = DOCS / "作品创作说明.tex"
    io.open(md, "w", encoding="utf-8").write(to_md())
    io.open(tex, "w", encoding="utf-8").write(to_tex())
    print("生成:", md.name, f"{md.stat().st_size/1024:.0f} KB")
    print("生成:", tex.name, f"{tex.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
