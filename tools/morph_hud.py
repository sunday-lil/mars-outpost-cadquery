# -*- coding: utf-8 -*-
"""给 7 张形变静帧烘焙 HUD（顶部标题 + 底部三指标 + 进度条），并生成金句卡。
输入: exports/morph/morph_frame_01..07.png
输出: exports/cards/act4_morph_01..07.png, act4_summary.png
"""
import os, math, glob, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MORPH = os.path.join(ROOT, "exports", "morph")
OUT = os.path.join(ROOT, "exports", "cards"); os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
F_B = "C:/Windows/Fonts/msyhbd.ttc"; F_R = "C:/Windows/Fonts/msyh.ttc"; F_M = "C:/Windows/Fonts/consola.ttf"; F_MB = "C:/Windows/Fonts/consolab.ttf"
_f = {}
def font(p, px):
    if (p, px) not in _f: _f[(p, px)] = ImageFont.truetype(p, px)
    return _f[(p, px)]

STEPS = [44.0, 46.7, 49.3, 52.0, 54.7, 57.3, 60.0]
TX = (244, 239, 230); AMBER = (232, 150, 90); DIM = (200, 194, 182); GREEN = (130, 214, 158)

def metrics(R):
    Rm = R * 0.625
    rpm = 60 * math.sqrt(3.72 / Rm) / (2 * math.pi)
    sig = 0.97 * Rm / 32.5
    return Rm, rpm, sig

frames = sorted(glob.glob(os.path.join(MORPH, "morph_frame_*.png")))
assert len(frames) == 7, frames
for i, f in enumerate(frames):
    R = STEPS[i]; Rm, rpm, sig = metrics(R)
    im = Image.open(f).convert("RGB")
    # 顶部 & 底部渐变压暗（提高文字可读性）
    grad = Image.new("L", (1, H), 0)
    px = grad.load()
    for y in range(H):
        if y < 330: v = int(165 * (1 - y / 330))
        elif y > H - 230: v = int(190 * ((y - (H - 230)) / 230))
        else: v = 0
        px[0, y] = v
    mask = grad.resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), (6, 8, 12)), im, mask)
    d = ImageDraw.Draw(im)

    # 顶部标题
    d.rectangle([64, 54, 72, 142], fill=AMBER)
    d.text((96, 50), "参数形变  ·  一个全局变量驱动整站重构", font=font(F_B, 44), fill=TX)
    d.text((96, 112), "PARAMETRIC MORPH   RING_R  44 mm  →  60 mm", font=font(F_M, 26), fill=DIM)
    d.text((96 + font(F_M, 26).getlength("PARAMETRIC MORPH   RING_R  44 mm  →  60 mm") + 28, 108), "重新运行 60 秒完成", font=font(F_R, 26), fill=DIM)

    # 右上角当前参数
    d.text((W - 70, 54), f"RING_R = {R:.1f} mm", font=font(F_MB, 54), fill=AMBER, anchor="ra")
    d.text((W - 70, 122), f"STEP {i + 1} / 7", font=font(F_M, 28), fill=DIM, anchor="ra")

    # 底部三指标面板
    panel_y = 176
    d.rounded_rectangle([64, panel_y, W - 64, panel_y + 152], radius=18, fill=(14, 17, 23), outline=(64, 60, 54), width=2)
    cols = [("环半径  R", f"{Rm:4.1f} m"), ("所需转速  n", f"{rpm:.2f} rpm"), ("环向应力  σ", f"{sig:.2f} MPa")]
    x0 = 104
    for k, (name, val) in enumerate(cols):
        x = x0 + k * 356
        d.text((x, panel_y + 22), name, font=font(F_R, 28), fill=DIM)
        d.text((x, panel_y + 66), val, font=font(F_MB, 54), fill=TX)
    # 进度条 7 档
    bx0, bx1, by = 1216, W - 108, panel_y + 84
    d.line([(bx0, by), (bx1, by)], fill=(74, 70, 64), width=4)
    for k in range(7):
        x = bx0 + (bx1 - bx0) * k / 6
        r = 9 if k == i else 5
        col = AMBER if k <= i else (90, 86, 80)
        d.ellipse([x - r, by - r, x + r, by + r], fill=col)
    d.text((bx0, by + 16), "44 mm", font=font(F_M, 24), fill=DIM)
    d.text((bx1, by + 16), "60 mm", font=font(F_M, 24), fill=DIM, anchor="ra")
    d.text(((bx0 + bx1) / 2, by - 32), "实时重构进度", font=font(F_R, 26), fill=DIM, anchor="mm")
    im.save(os.path.join(OUT, f"act4_morph_{i + 1:02d}.png"))

# 金句卡：用最后一帧暗化做底
last = Image.open(frames[-1]).convert("RGB").filter(ImageFilter.GaussianBlur(1.2))
dark = Image.new("RGB", (W, H), (8, 10, 14))
last = Image.blend(last, dark, 0.62)
d = ImageDraw.Draw(last)
d.text((W // 2, H // 2 - 74), "改数字，就是改设计。", font=font(F_B, 108), fill=TX, anchor="mm")
d.line([(W // 2 - 110, H // 2 + 26), (W // 2 + 110, H // 2 + 26)], fill=AMBER, width=4)
d.text((W // 2, H // 2 + 96), "RING_R 一处修改  →  环体 · 轭环 · 塔架 · 舷窗 · 滚轮 · 转速 全自动跟随", font=font(F_R, 38), fill=DIM, anchor="mm")
last.save(os.path.join(OUT, "act4_summary.png"))
print("HUD_OK")
