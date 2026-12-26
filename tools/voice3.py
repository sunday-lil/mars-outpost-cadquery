from pathlib import Path
import asyncio,edge_tts,subprocess,json,hashlib,os
os.chdir(Path(__file__).resolve().parents[1]);p=Path('exports/v3/vo');p.mkdir(exist_ok=True)
# Cut boundaries in 24 fps frames. Each short cue has its own audio file.
script=[
('title',72,'赤星前哨',''),
('orbit',648,'在火星上，怎样建一座家园？','假如你是第一批抵达火星的队员，|走出返回舱，先要解决哪些问题？|火星大气稀薄，地表又冷又干。|氧气、食物和电力，都不能只等地球补给。|我把居住、实验和能源设施放在同一座基地里。|这就是我的设计，赤星前哨。'),
('ch2',86,'谁来托住居住环？',''),
('ring',382,'环形居住舱','基地中央，有一座环形居住舱。|它的中心线直径是六十五米。|我想研究一个问题。|如果让外环转起来，怎样把它和固定的实验舱连在一起？'),
('support',373,'固定支承与旋转外环','我的办法是，把承重和转动分开。|四座格构塔托起外侧的轭环。|沿着圆周，我布置了八组滚轮，每组三只。|这是结构构想，实际运行还要验证间隙和摩擦。'),
('dome',443,'把三角形拼成穹顶','温室为什么选用三角形？|因为三角形的三条边一旦确定，形状也就固定了。|我从正二十面体出发，把每个面分成四份。|再把新的顶点投到球面上，保留上半球的杆件。|这样，就拼出了温室的骨架。'),
('rocket',156,'返回火箭','从着陆平台到顶部的整流罩，这就是返回火箭的全貌。'),
('ch3',80,'一次基地巡检',''),
('site',86,'基地总览','再从高处看看各个分区。'),
('rover',104,'六轮火星车','车头的机械臂向下探出，准备取样。'),
('plant',94,'制氧站','双储罐旁边，是一排散热片。'),
('pipes',89,'低温管路','两条管线沿实验舱外侧铺设。'),
('racks',111,'三层水培架','温室里，六排水培架从中心向外展开。'),
('solar',62,'光伏翼阵','四组光伏板负责供电。'),
('weather',86,'气象站','气象站顶端，是三杯式风速计。'),
('dish',152,'深空通信塔','通信塔顶的反射面像一口锅。|三根支臂把馈源托在焦点附近。'),
('leaves',152,'水培种植区','回到温室。|三层托盘利用了高度，架子之间还留出了过道。'),
('plain',159,'舱外环境','在寒冷的火星表面，|保温和稳定供电，决定了温室能不能持续工作。'),
('launch',169,'返回任务','最后看发射区。|四条斜撑从箭身伸向平台，形成稳定的支撑。'),
('ch4',79,'用代码改变结构',''),
('arch1',291,'从参数到零件','这座基地，是用Python 语言建模的。|先把尺寸写成参数，再封装常用的几何操作。|有了这两层，我就能重复调用同一种部件。'),
('code1',122,'管箍怎样排成一圈？','一圈分成十二份，每隔三十度放一道管箍。'),
('arch2',110,'装配与导出','再把各个设施装配起来，统一导出。'),
('code2',214,'两个端点，确定一根杆','输入两个端点，就能算出杆长和方向。|同一个函数，既能画塔架，也能画着陆腿。'),
('morph',444,'只改环的半径','现在，我把居住环的中心半径，从四十四毫米改到六十毫米。|看，外圈的支架也跟着移动了。|如果想保持相同的向心加速度，|半径越大，需要的转速反而越低。'),
('cli',212,'同一份源码，多种用途','我把设计导出成不同的文件。|有的用来查看外观，有的可以继续编辑，还有的用来制作模型。'),
('summary',256,'改变尺寸，也能检验设计','如果只把圆环放大，支架却留在原地，模型就会出错。|所以，我让环和支架读取同一个半径。'),
('ch5',82,'怎样使用模型？',''),
('usage',230,'复现这座基地','在项目目录下，运行屏幕上的命令。|打开导出的模型，拖动鼠标旋转视角，滚动滚轮查看细节。'),
('outputs',197,'在课堂上做一次对照实验','在课堂上，大家可以各选一个半径。|把两版模型放在一起，比较支架位置和转速的变化。'),
('end',283,'赤星前哨','从一张草图，到一座可以反复修改的火星基地。|我是张莫轩，谢谢大家。')]
async def main():
 sem=asyncio.Semaphore(3)
 async def get(text):
  f=p/(hashlib.md5(text.encode()).hexdigest()+'.mp3')
  async with sem:
   if not f.exists() or f.stat().st_size<1500:
    for i in range(4):
     try:
      await edge_tts.Communicate(text,'zh-CN-YunyangNeural',rate='-6%').save(str(f));break
     except Exception:
      if i==3:raise
      await asyncio.sleep(i+1)
   return [text,str(f),float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))]
 data=[]
 for name,n,title,line in script:
  cues=await asyncio.gather(*[get(t) for t in line.split('|') if t]);duration=sum(c[2] for c in cues);print(name,n/24,round(duration,2),round(duration/(n/24-.15),2),flush=True);data.append([name,n,title,cues])
 assert sum(s[1] for s in data)==6024
 (p/'takes.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':asyncio.run(main())
