"""Offline photography for the corrected CAD export. No live scene or file saves."""
import sys, math, os, bpy, json
from pathlib import Path
from mathutils import Vector as V
import numpy as np
root=Path(__file__).resolve().parents[1]; out=Path(os.environ.get('OUTPOST_RENDER_DIR',str(root/'exports/v3')));out=(root/out).resolve() if not out.is_absolute() else out.resolve();sys.path.insert(0,str(root/'blender'))
import overlay
args=sys.argv[sys.argv.index('--')+1:];overlay.SRC_GLB=str(out/'station.glb'); overlay.import_model();overlay.build_terrain();overlay.build_crops()
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.eevee.shadow_pool_size='1024';s.eevee.shadow_resolution_scale=.5
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.45
world=bpy.data.worlds.new('Mars');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.38,.38,.47,1);bg.inputs[1].default_value=.68
for k,az,alt,power,col in [(5500,35,43,4.1,(1,.88,.74)),(3200,162,29,1.3,(1,.46,.18)),(7000,-115,20,1.6,(.78,.86,1))]:
 l=bpy.data.lights.new(str(k),'SUN');l.energy=power;l.color=col;l.use_shadow=k==5500;l.angle=.06;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.rotation_euler=(math.radians(90-alt),0,math.radians(az))
cam=bpy.data.cameras.new('Survey');ob=bpy.data.objects.new('Survey',cam);s.collection.objects.link(ob);s.camera=ob;cam.type='ORTHO';cam.clip_end=4000;cam.clip_start=1;ob.rotation_mode='QUATERNION'
meshes={o.name:o for o in s.objects if o.type=='MESH'}
for o in meshes.values():
 for mat in o.data.materials:
  if not mat or not mat.node_tree:continue
  for bs in mat.node_tree.nodes:
   if bs.type=='BSDF_PRINCIPLED':
    bs.inputs['Roughness'].default_value=max(.39,bs.inputs['Roughness'].default_value)
    if o.name=='温室玻璃':bs.inputs['Alpha'].default_value=.12;mat.surface_render_method='BLENDED';o.visible_shadow=False
ring='居住穹顶 穹顶肋 轭环支承 观察舷窗 顶部信标 滚轮 环形跑道 滚轮支座';rocket='返回火箭 推进器机身 加速器喷管 散热格栅 发动机喷管 着陆平台';green='温室框架 温室玻璃 水培架 叶菜';rover='火星车体 车轮 机械臂 车顶帆板 相机镜片';dish='塔架 抛物面反射器 天线馈源臂';solar='能源边框 太阳能板'
# name: subjects | frame count | bearing and elevation | scale | centre | horizontal offset
shots={
 'orbit':('*',648,218,578,48,48,910,(14,12,76),0),
 'ring':(ring+' 科研实验舱 加压廊道 '+solar,382,121,102,29,34,232,(-34,0,24),0),
 'support':(ring,373,194,210,13,17,196,(-37.5,0,25),0),
 'dome':(green,443,144,171,20,28,141,(-70,130,11),0),
 'rocket':(rocket,156,-34,-24,10,10,625,(122,65,125),.155),
 'site':('*',86,-115,-112,64,59,820,(10,16,74),0),
 'rover':(rover,104,-67,-60,17,20,115,(56,-75,17),0),
 'plant':('ISRU站 低温管路',94,-116,-109,24,26,58,(84,-120,8),0),
 'pipes':('ISRU站 低温管路 科研实验舱 着陆平台',89,-26,-23,75,74,530,(95,-22,8),0),
 'racks':('水培架 叶菜 温室框架',111,80,84,26,24,135,(-70,130,10),0),
 'solar':(solar,62,-79,-76,15,16,188,(-43,-107,26),0),
 'weather':('气象站',86,-46,-40,15,15,123,(-98,62,25),0),
 'dish':(dish,152,78,91,21,24,388,(59,100,74),0),
 'leaves':('水培架 叶菜',152,-78,-70,21,20,87,(-70,130,4),0),
 'plain':('*',159,218,226,38,40,920,(14,12,85),0),
 'launch':(rocket+' '+dish+' 科研实验舱',169,-62,-55,16,20,659,(122,65,120),.15),
 'braces':(ring,214,152,163,11,14,163,(-37.5,0,31),0),
 'hoops':(ring,122,320,327,47,48,180,(-37.5,0,38),0)}
# isolate subjects as engineering plates; preserve terrain and actual world coordinates
for name in args[0].split(','):
 group,n,a,b,h,j,width,target,xshift=shots[name];folder=out/name;folder.mkdir(exist_ok=True)
 chosen=set(meshes) if group=='*' else {x.replace('ISRU站','ISRU 站') for x in group.split()};assert not chosen-set(meshes),chosen-set(meshes)
 for key,o in meshes.items():o.hide_render=key not in chosen and key!='地形'
 s.eevee.use_shadows=name not in ('leaves','racks');cam.ortho_scale=width
 primary={'rocket':rocket,'launch':rocket,'dish':dish,'weather':'气象站','solar':solar,'rover':rover,'dome':'温室框架','support':ring,'ring':ring}.get(name)
 bounds=[]
 if primary:
  pts=[]
  for key in primary.split():
   o=meshes[key];v=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',v);p=v.reshape(-1,3);pts.append(p)
  xyz=np.concatenate(pts)-np.array(target)
 for i in range(n):
  t=i/(n-1);u=t if name=='orbit' else t*t*(3-2*t);az=math.radians(a+(b-a)*u);el=math.radians(h+(j-h)*u);d=V((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));q=(-d).to_track_quat('-Z','Y');right=q@V((1,0,0));up=q@V((0,1,0));ob.location=V(target)+d*1100-right*(width*xshift);ob.rotation_quaternion=q
  if primary:
   x=xyz@np.array(right)/width+.5+xshift;y=.5-(xyz@np.array(up))/(width*9/16);bounds.append([x.min(),x.max(),y.min(),y.max()])
  if '--check' in args:continue
  if '--preview' in args and i not in (0,n//2,n-1):continue
  fp=folder/f'f_{i+1:04}.png'
  if not ('--force' in args) and fp.exists() and fp.stat().st_size>10000:continue
  s.render.filepath=str(fp);bpy.ops.render.render(write_still=True)
 if bounds:
  v=np.array(bounds);print('BOUNDS',name,v.min(0)[0],v.max(0)[1],v.min(0)[2],v.max(0)[3],flush=True);(folder/'bounds.json').write_text(json.dumps(bounds))
 print('READY',name,n,flush=True)
