"""Read-only project inventory; writes evidence JSON only under docs/audit/."""
from pathlib import Path
import ast,json,struct,hashlib,subprocess,sys,platform,importlib.metadata as md
root=Path(__file__).resolve().parents[1];p=root/'exports/v3';out=root/'docs/audit';out.mkdir(exist_ok=True)
src=ast.parse((root/'src/mars_outpost.py').read_text('utf8'));decs={}
for node in src.body:
 if isinstance(node,(ast.FunctionDef,ast.ClassDef)):decs[node.name]=node.lineno
ff='D:/ffmpeg/bin/ffprobe.exe'
files={}
for name in ['station.glb','station.step','station.stl','探秘火星逐梦太空_作品演示视频.mp4','final_demo_raw.mp4','3D_Viewer.html','赤星前哨_答辩汇报.pptx','poster.jpg','morph.gif','解说.srt']:
 f=p/name;files[name]={'bytes':f.stat().st_size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
with (p/'station.glb').open('rb') as f:
 f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4);g=json.loads(f.read(n))
meshes=[]
for mesh in g['meshes']:
 tris=sum(g['accessors'][x['indices']]['count']//3 for x in mesh['primitives']);meshes.append({'name':mesh.get('name'),'triangles':tris})
takes=json.loads((p/'vo/takes.json').read_text('utf8'));shots={};frame_total=0
for node in ast.parse((root/'blender/director.py').read_text('utf8')).body:
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='shots' for t in node.targets):
  for k,v in zip(node.value.keys,node.value.values):
   name=ast.literal_eval(k);n=ast.literal_eval(v.elts[1]);fs=list((p/name).glob('f_*.png'));frame_total+=n;shots[name]={'expected':n,'present':len(fs),'bytes':sum(f.stat().st_size for f in fs)}
probe=json.loads(subprocess.check_output([ff,'-v','error','-show_streams','-show_format','-of','json',str(p/'探秘火星逐梦太空_作品演示视频.mp4')]))
report={'python':sys.executable,'version':platform.python_version(),'packages':{k:md.version(k) for k in ['numpy','pillow','python-docx','python-pptx'] if md.packages_distributions().get(k.replace('-','_'))},'files':files,'glb':{'meshes':len(meshes),'triangles':sum(x['triangles'] for x in meshes),'materials':len(g.get('materials',[])),'animations':len(g.get('animations',[])),'detail':meshes},'shots':shots,'render_frames_total':frame_total,'edit_segments':len(takes),'edit_frames':sum(x[1] for x in takes),'narration_sentences':sum(len(x[3]) for x in takes),'source_symbols':decs,'ffprobe':probe}
from pptx import Presentation
from docx import Document
from PIL import Image
prs=Presentation(p/'赤星前哨_答辩汇报.pptx');report['ppt']={'slides':len(prs.slides),'layout':[{'shapes':len(s.shapes),'pictures':sum(x.shape_type==13 for x in s.shapes),'text':sum(bool(x.has_text_frame) for x in s.shapes)} for s in prs.slides]}
for name in ['poster.jpg','morph.gif']:
 im=Image.open(p/name);report[name]={'size':im.size,'frames':getattr(im,'n_frames',1)}
doc=Document(root/'docs/作品创作说明_探秘火星逐梦太空.docx');text='\n'.join([x.text for x in doc.paragraphs]+[c.text for t in doc.tables for row in t.rows for c in row.cells]);(out/'word_text.txt').write_text(text,'utf8')
(out/'handoff_evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print(json.dumps({k:report[k] for k in ['glb','render_frames_total','edit_segments','edit_frames','narration_sentences','ppt','poster.jpg','morph.gif']},ensure_ascii=False))
