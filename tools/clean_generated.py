"""User-authorized cleanup: retain V5 deliverables and tracked evidence; no source deletion."""
from pathlib import Path
import subprocess,json,hashlib,shutil,datetime,os
root=Path(__file__).resolve().parents[1];ex=root/'exports';v5=ex/'v5'
tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0'))
keep={'3D_Viewer.html','V5支承轮组修正汇报.pptx','bearing_checks.json','manifest.json','morph.gif','qc.log','stability.json','start_viewer.py','station.glb','station.step','station.stl','storyboard.md','vendor','vlc.log','vlc_retry.log','启动查看器.bat','探秘火星逐梦太空_作品演示视频.mp4','支承轮组修正说明.docx','网页使用说明.md','解说.srt','设计变更说明.md'}
targets=[p for p in ex.iterdir() if p.name!='v5' and p.relative_to(root).as_posix() not in tracked]
targets += [p for p in v5.iterdir() if p.name not in keep]
targets += [root/'blender/habitat_final.blend',root/'blender/habitat_final.blend1']
def size(p):return sum(f.stat().st_size for f in p.rglob('*') if f.is_file()) if p.is_dir() else p.stat().st_size
plan=[]
for p in targets:
 if not p.exists():continue
 p=p.resolve();assert p.is_relative_to(root)
 assert p.is_relative_to(ex) or p in [root/'blender/habitat_final.blend',root/'blender/habitat_final.blend1']
 rel=p.relative_to(root).as_posix();assert not any(x==rel or x.startswith(rel+'/') for x in tracked)
 assert not p.is_symlink()
 plan.append({'path':str(p),'bytes':size(p)})
report=root/'docs/execution/cleanup_20261227.json';data={'created':datetime.datetime.now().isoformat(),'targets':plan,'deleted':[],'errors':[]}
report.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
for r in plan:
 p=Path(r['path'])
 try:
  shutil.rmtree(p) if p.is_dir() else p.unlink();data['deleted'].append(r);print('DELETED',p.name,r['bytes'],flush=True)
 except OSError as e:data['errors'].append({'path':str(p),'error':str(e)})
 report.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
files={}
for f in v5.rglob('*'):
 if f.is_file() and f.name!='manifest.json':
  files[f.relative_to(v5).as_posix()]={'bytes':f.stat().st_size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
(v5/'manifest.json').write_text(json.dumps({'version':'V5 cleaned deliverables','files':files},ensure_ascii=False,indent=2),'utf8')
print('FREED_BYTES',sum(x['bytes'] for x in data['deleted']),'ERRORS',data['errors'])
assert not data['errors']
