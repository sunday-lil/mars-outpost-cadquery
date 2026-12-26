from pptx import Presentation
from pptx.util import Inches
from pathlib import Path
import math, os
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]; v=root/'exports/v3'; cards=root/'exports/cards'
# 16:9 PPT，图片全幅
prs=Presentation();prs.slide_width=Inches(13.333333);prs.slide_height=Inches(7.5)
for f in ['act1_title.png','act2_ch.png','act3_ch.png','act4_arch.png','act5_outputs.png']:
 s=prs.slides.add_slide(prs.slide_layouts[6]);s.shapes.add_picture(str(cards/f),0,0,width=prs.slide_width,height=prs.slide_height)
prs.save(v/'赤星前哨_答辩汇报.pptx')
# HTML viewer
(v/'3D_Viewer.html').write_text('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>赤星前哨 3D 交互模型</title><script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.3.0/model-viewer.min.js"></script><style>body{margin:0;background:#0b0d14;font-family:"Microsoft YaHei",sans-serif;overflow:hidden}model-viewer{width:100vw;height:100vh}.label{position:absolute;left:40px;bottom:40px;pointer-events:none;text-shadow:0 2px 12px #000}</style><model-viewer src="station.glb" camera-controls auto-rotate shadow-intensity="1" exposure="1.2" environment-image="neutral" ar ar-modes="webxr scene-viewer quick-look"></model-viewer><div class="label"><h1 style="color:#fff;margin:0">赤星前哨 3D 交互模型</h1><p style="color:#aaa">探秘火星逐梦太空 · 拖拽旋转 / 滚轮缩放</p></div></html>''',encoding='utf8')
# poster
for shot,frame in [('orbit',648),('site',86),('rocket',156)]:
 p=v/shot/f'f_{frame:04}.png'
 if p.exists():src=p;break
im=Image.open(src).convert('RGB').resize((1920,1080),Image.Resampling.LANCZOS)
# gradient bottom overlay
ov=Image.new('RGBA',im.size,(0,0,0,0)); pix=ov.load()
for y in range(500,1080):
 a=round(185*((y-500)/(1080-500))**1.6)
 for x in range(1920):pix[x,y]=(5,9,16,a)
im=Image.alpha_composite(im.convert('RGBA'),ov);d=ImageDraw.Draw(im)
font='C:/Windows/Fonts/msyhbd.ttc';fr='C:/Windows/Fonts/msyh.ttc'
d.text((100,740),'探秘火星逐梦太空 · 初中组',font=ImageFont.truetype(fr,45),fill=(255,176,120),stroke_width=1,stroke_fill=(0,0,0,140))
d.text((100,820),'赤星前哨 · 火星科研站',font=ImageFont.truetype(font,90),fill='white',stroke_width=2,stroke_fill=(0,0,0,160))
d.text((100,950),'参赛作品演示视频',font=ImageFont.truetype(fr,35),fill=(200,200,200))
im.convert('RGB').save(v/'poster.jpg',quality=95,optimize=True)
print('created')
