from pathlib import Path
import json,struct,hashlib,shutil
from PIL import Image,ImageDraw,ImageFont
from docx import Document
from docx.shared import Cm
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
root=Path(__file__).resolve().parents[1];p=root/'exports/v5'
for name in ['3D_Viewer.html','start_viewer.py','启动查看器.bat','网页使用说明.md']:
 shutil.copyfile(root/'exports/v4'/name,p/name)
shutil.copytree(root/'exports/v4/vendor',p/'vendor',dirs_exist_ok=True)
text=(p/'设计变更说明.md').read_text('utf8')
d=Document();d.add_heading('V5 支承轮组修正说明',0)
for l in text.splitlines()[2:]:
 if l.startswith('## '):d.add_heading(l[3:],1)
 elif l:d.add_paragraph(l)
d.add_picture(str(p/'support/f_0187.png'),width=Cm(16));d.save(p/'支承轮组修正说明.docx')
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
data=[('V5：小轮、支座与跑道',['取消巨型黑球/滚筒','24只同高承重轮，展示直径1米','旧版保留，新版独立导出'],'ring/f_0192.png'),('运动方向先正确',['轮轴沿径向，运动方向沿圆周','轴线与运动方向点积为0','轮体不再沿车轴方向侧滑'],'support/f_0187.png'),('力从哪里传过去',['环壳 → 连接颈 → 水平环形跑道','轮面 → 轮轴 → 带孔轴承座','悬臂与斜撑 → 固定轭环'],'support/f_0001.png'),('逐个轮组验收',['24组分别检查，不只查复合体最近一点','轮轨相切；轮轨与轴承座无非法体积交集','未验证驱动、侧向限位、疲劳及制造公差'],'ring/f_0001.png')]
for title,bullets,image in data:
 s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=RGBColor(12,22,36)
 box=s.shapes.add_textbox(Inches(.6),Inches(.5),Inches(12),Inches(.9));r=box.text_frame.paragraphs[0].add_run();r.text=title;r.font.size=Pt(32);r.font.color.rgb=RGBColor(255,180,120);r.font.name='Microsoft YaHei'
 box=s.shapes.add_textbox(Inches(.6),Inches(1.8),Inches(5.5),Inches(4.5))
 for i,t in enumerate(bullets):
  a=box.text_frame.paragraphs[0] if i==0 else box.text_frame.add_paragraph();a.text=t;a.space_after=Pt(20);a.font.size=Pt(23);a.font.color.rgb=RGBColor(244,241,235);a.font.name='Microsoft YaHei'
 s.shapes.add_picture(str(p/image),Inches(6.4),Inches(2),width=Inches(6.3));s.notes_slide.notes_text_frame.text='本页为V5修正说明。理想几何接触不等于机构工程认证。'
prs.save(p/'V5支承轮组修正汇报.pptx')
frames=[];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
for i in range(7):
 im=Image.open(p/f'variants/{i}.png').convert('RGBA').resize((960,540));b=Image.new('RGBA',im.size,(12,22,36,255));b.alpha_composite(im);draw=ImageDraw.Draw(b);draw.text((24,20),f'V5 小轮支承 / 离线重建 {i+1}/7',font=font,fill='white');frames.append(b.convert('RGB'))
frames[0].save(p/'morph.gif',save_all=True,append_images=frames[1:],duration=900,loop=0)
files={}
for f in p.iterdir():
 if f.is_file() and f.suffix in ['.glb','.step','.stl','.mp4','.docx','.pptx','.gif','.srt','.md']:
  files[f.name]={'bytes':f.stat().st_size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
(p/'manifest.json').write_text(json.dumps({'version':'V5 radial load wheels','files':files},ensure_ascii=False,indent=2),'utf8')
