from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageOps
import numpy as np,os,sys,subprocess as sp,math,wave,json,functools,ast
os.chdir(Path(__file__).resolve().parents[1]);p=Path(os.environ.get('OUTPOST_EDIT_DIR','exports/v3'));p.mkdir(parents=True,exist_ok=True);fallback=Path('exports/v3');takes=json.loads((fallback/'vo/takes.json').read_text('utf8'));fps=24;rate=48000
src=Path('src/mars_outpost.py').read_text('utf8').splitlines();ff=['ffmpeg','-v','error','-y'];raw=p/'final_demo_raw.mp4';output=p/'探秘火星逐梦太空_作品演示视频.mp4'
def clock(t):
 ms=round(t*1000);return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
def score():
 mix=np.zeros(251*rate,np.float32); t=np.arange(rate*251)/rate
 for j,chord in enumerate([(110,164.81,246.94),(87.31,130.81,220),(98,146.83,220),(82.41,123.47,196)]*8):
  a=j*8*rate;b=min(a+rate*10,len(t));u=t[a:b]-j*8;env=np.minimum(1,u/2)*np.clip((10-u)/2,0,1)
  for k,hz in enumerate(chord):mix[a:b]+=env*(.009*np.sin(2*np.pi*hz*u)+.004*np.sin(2*np.pi*hz*1.002*u)+.003*np.sin(2*np.pi*hz*2*u))
  for k,hz in enumerate(chord[::-1]):
   v=np.maximum(0,u-k*2-.5);mix[a:b]+=.011*np.sin(2*np.pi*hz*4*v)*np.exp(-v*1.7)*np.minimum(v*9,1)
 mix*=np.clip((251-t)/5,0,1);del t
 lines=[];tm=0;story=['# 赤星前哨 · 第三版配音与分镜','', '初中组 ｜ 24 fps ｜ 251 秒 ｜ 时间由最终剪辑帧号换算','']
 for key,n,title,cues in takes:
  span=n/24;story.append(f'## {clock(tm)} — {clock(tm+span)}　{title} / {key}\n');dur=sum(x[2] for x in cues);tempo=max(1,dur/(span-.22));samples=[]
  for text,f,d in cues:
   x=np.frombuffer(sp.check_output(ff+['-i',f,'-af',f'atempo={tempo},aresample=48000','-ac','1','-f','f32le','-']),'<f4');samples.append(x)
  rem=span-sum(len(x)/rate for x in samples);assert rem>-.01,(key,rem);pause=min(.48,max(0,rem)/(len(samples)+1));start=tm+pause
  for (text,f,d),x in zip(cues,samples):
   k=round(start*rate);mix[k:k+len(x)]+=x*min(3,.135/max(.001,np.sqrt(np.mean(x*x))));stop=start+len(x)/rate
   lines.append((start,stop,text));story.append(f'{clock(start)}　{text}  \n');start=stop+pause
  tm+=span
 with wave.open(str(p/'mix.wav'),'wb') as wav:
  wav.setparams((1,2,rate,0,'NONE','NONE'));wav.writeframes((np.tanh(mix)*30200).astype('<i2').tobytes())
 (p/'解说.srt').write_text('\n'.join(f'{i}\n{clock(a)} --> {clock(b)}\n{s}\n' for i,(a,b,s) in enumerate(lines,1)),'utf8');(p/'storyboard.md').write_text('\n'.join(story),'utf8');print('cues',len(lines),flush=True);return lines
@functools.lru_cache(None)
def font(sz,style):return ImageFont.truetype('C:/Windows/Fonts/'+['msyh.ttc','msyhbd.ttc','consola.ttf'][style],sz)
white='#F4F1EB';muted='#ADBFD1';gold='#FFB078';aqua='#78DFCF';dark='#0C1624';panel='#15263A'
def txt(d,x,y,s,size=40,color=white,style=0,anchor='lm',limit=1740):
 while font(size,style).getlength(s)>limit:size-=1
 assert size>=19,(size,s);d.text((x,y),s,font=font(size,style),fill=color,anchor=anchor)
def frame(key,i):
 base=p if (p/key).exists() else fallback
 if key in ('orbit','ring','support','braces','hoops','site','plain') and p!=fallback:assert base==p,('new scene frame missing',key)
 with Image.open(base/key/f'f_{i+1:04}.png') as im:return im.convert('RGB')
def plate(key,title,i):
 im=Image.new('RGB',(1920,1080),dark);d=ImageDraw.Draw(im)
 def text(*x,**kw):txt(d,*x,**kw)
 for x in range(0,1920,80):d.line((x,0,x,925),'#101E2E')
 for y in range(45,925,80):d.line((0,y,1920,y),'#101E2E')
 if key in ('title','ch2','ch3','ch4','ch5','end'):
  num={'title':1,'end':5}.get(key,int(key[-1]) if key.startswith('ch') else 1);c=(1490,512)
  for r in (153,241,370,414):d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),outline='#344758',width=2)
  d.ellipse((1210,232,1770,792),fill='#B75336');d.arc((1235,253,1783,790),109,266,gold,8)
  for dy in range(-190,201,21):
   dx=math.sqrt(262**2-dy**2);d.line((1490-dx,512+dy,1490+dx,512+dy),'#C96343',2)
  d.ellipse((1076,410,1904,614),outline=aqua,width=3)
  text(116,168,'MARS    /    FIELD NOTES      %02d   —   05'%num,33,gold,2);text(110,418,title,90,white,1,limit=925)
  d.rectangle((116,522,286,529),fill=gold)
  sub={'title':'火星科研站   /   探秘火星逐梦太空 · 初中组','ch2':'居住环     /     测地线温室     /     返回火箭','ch3':'采样、制氧、供电与通信','ch4':'从一根杆件，到七种半径','ch5':'复现设计，比较不同的方案','end':'七年级   张莫轩     /     指导教师   董红涛'}[key];text(116,615,sub,39,muted,limit=930)
  if key=='end':text(116,712,'河北省秦皇岛市经济技术开发区第一中学',36,white)
  return im
 text(106,99,'MARS    /    CAD LAB                                  '+key.upper(),30,gold,2);text(102,210,title,68,white,1)
 if key in ('code1','code2'):
  first=key=='code1';tree=ast.parse('\n'.join(src));fn={x.name:x for x in ast.walk(tree) if isinstance(x,ast.FunctionDef)}
  def code_lines(name):
   node=fn[name];return [node.lineno]+[i+1 for i in range(node.lineno,node.end_lineno) if src[i].strip() and not src[i].lstrip().startswith(('"""','#'))]
  nums=(code_lines('_angles')+code_lines('evenly'))[:8] if first else [fn['strut'].lineno]+[x.lineno for x in fn['strut'].body if not isinstance(x,ast.Expr)]+[fn['strut'].end_lineno-3,fn['strut'].end_lineno-2,fn['strut'].end_lineno-1]
  if first:
   hoop=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Hoop');even=next(x for x in hoop.body if isinstance(x,ast.FunctionDef) and x.name=='evenly');nums=code_lines('_angles')+[even.lineno,even.end_lineno-1,even.end_lineno]
  nums=nums[:8];pic='hoops' if first else 'braces';d.rounded_rectangle((98,315,1205,867),18,fill=panel)
  for j,no in enumerate(nums):
   y=366+62*j;line=src[no-1].rstrip();text(120,y,str(no),24,muted,2);text(208,y,line[4:] if first and no!=507 else line,32,aqua if j==2 or j==5 else white,0 if any(ord(c)>255 for c in line) else 2,limit=965)
  im.paste(frame(pic,i).resize((596,336)),(1232,372));text(1232,775,'360° ÷ 12  =  30°' if first else '端点坐标  →  长度与方向',40,gold,1);text(1232,843,'src/mars_outpost.py',27,muted,2)
 elif key in ('morph','summary'):
  radii=[44,46.7,49.3,52,54.7,57.3,60];k=min(6,i*7//444) if key=='morph' else (0 if i<110 else 6);r=radii[k];m=r*.625
  obj=Image.open(p/'variants'/f'{k}.png').convert('RGBA').resize((1160,653),Image.Resampling.LANCZOS);im.paste(obj,(708,260),obj)
  for j,(a,b) in enumerate([('模型中心半径',f'RING_R = {r:.1f} mm'),('按比例换算',f'{m:.2f} m'),('目标向心加速度 3.72 m/s²',f'{30/math.pi*math.sqrt(3.72/m):.2f} rpm')]):
   text(108,352+163*j,a,30,muted);text(106,413+163*j,b,52,gold if j==0 else white,2)
  for j in range(7):d.rectangle((110+j*76,854,172+j*76,862),fill=aqua if j<=k else panel)
  text(1770,851,f'{k+1:02} / 07',30,muted,2,'rm')
 else:
  rows={'arch1':[('参数','RING_R   /   RING_Z','统一管理环的半径和高度'),('几何工具','strut()   /   polar()','把空间计算封装成函数'),('部件类','Hoop   /   Porthole','让同类零件共享建模规则')], 'arch2':[('分区','build_dome()','分别生成各区零件'),('总装','build_scene()','装入同一坐标系'),('输出','export_all()','模型与视图分开保存')], 'cli':[('浏览','GLB','旋转查看整站布局'),('编辑','STEP','继续修改实体结构'),('制作','STL','检查网格后准备切片')], 'usage':[('生成','python src/mars_outpost.py','在项目虚拟环境中运行'),('打开','exports/mars_outpost.glb','用三维查看器打开模型'),('查看','旋转  /  缩放','依次检查塔架、舱体和机械臂')], 'outputs':[('第一组','44.0 mm','记录环与塔架的位置'),('第二组','60.0 mm','保持目标向心加速度不变'),('比较','3.51  →  3.01 rpm','半径增大，所需转速降低')]}[key]
  for j,(a,b,c) in enumerate(rows):
   y=370+j*184;d.rounded_rectangle((100,y-71,1815,y+70),16,fill=panel);text(142,y,'0'+str(j+1),34,gold,2);text(245,y,a,42,white,1);text(510,y,b,43,aqua,0 if key=='usage' and j==2 else 2,limit=680);text(1230,y,c,34,muted,limit=535)
 return im

def make():
 lines=score();proc=sp.Popen(ff+['-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',str(p/'mix.wav'),'-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',str(raw)],stdin=sp.PIPE);nframe=0
 for index,(key,n,title,cues) in enumerate(takes):
  photo=(p/key/'f_0001.png').exists() or (fallback/key/'f_0001.png').exists();last=None;print('cut',key,nframe,n,flush=True)
  for i in range(n):
   t=nframe/24;sub=next((s for a,b,s in lines if a<=t<b),'');marker=(i if photo or key in ('code1','code2') else i*7//444 if key=='morph' else i>=110 if key=='summary' else 0,sub)
   if marker!=last:
    im=frame(key,i) if photo else plate(key,title,i);d=ImageDraw.Draw(im,'RGBA')
    if photo:
     special=key in ('rocket','launch');x=96;y=411 if special else 48;w=font(36,1).getlength(title)+129;d.rounded_rectangle((x,y,x+w,y+75),8,fill=(7,17,29,221));d.rectangle((x,y,x+6,y+75),fill=gold);txt(d,x+26,y+36,f'{index:02}',28,gold,2);txt(d,x+92,y+36,title,36,white,1)
     if special:txt(d,105,540,'LAUNCH   /   MARS',29,dark,2)
    if sub:
     sz=43
     while font(sz,1).getlength(sub)>1640:sz-=1
     w=font(sz,1).getlength(sub)/2+33;d.rounded_rectangle((960-w,970,960+w,1047),14,fill=(5,11,19,209));txt(d,960,1007,sub,sz,white,1,'mm')
    payload=im.tobytes();last=marker
   proc.stdin.write(payload);nframe+=1
 proc.stdin.close();assert proc.wait()==0 and nframe==6024

def encode():
 for br in [1370,1290]:
  for step in [1,2]:
   sp.run(ff+['-i',str(raw),'-map','0:v:0','-c:v','libx264','-b:v',f'{br}k','-preset','medium','-pix_fmt','yuv420p','-profile:v','main','-level:v','4.1','-refs','3','-bf','2','-g','48','-maxrate','3200k','-bufsize','4800k','-pass',str(step),'-passlogfile',str(p/'pass'),'-fps_mode','cfr','-r','24']+(['-an','-f','null','-'] if step==1 else ['-map','0:a:0','-tag:v','avc1','-c:a','aac','-b:a','128k','-ac','2','-ar','48000','-movflags','+faststart',str(output)]),check=True)
  if output.stat().st_size<48000000:break
 assert output.stat().st_size<50000000;print('bytes',output.stat().st_size)
if __name__=='__main__':
 if 'encode' not in sys.argv:make()
 encode()
