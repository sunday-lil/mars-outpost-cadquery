import sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,'src')
import mars_outpost as m
from cadquery import Shape

def shape(x):return x if isinstance(x,Shape) else x.val()
rover=list(map(lambda x:shape(x[1]),m.build_rover()))
tower=[shape(x) for _,x in m.build_tower()]
station=shape(m.build_hi_isru()[0][1]);pipes=shape(m.build_hi_pipes()[0][1])
for a,b in [(rover[0],rover[-1]),(tower[0],tower[1]),(station,pipes)]:
 print('gap mm',a.distance(b),'valid',a.isValid(),b.isValid(),flush=True);assert a.distance(b)<1e-4
print('arm solids',len(rover[-1].Solids()),'arm bottom',rover[-1].BoundingBox().zmin)
assert rover[-1].BoundingBox().zmin>=-.01
if '--export' in sys.argv:
 scene=m.build_scene();p=Path('exports/v3');p.mkdir(exist_ok=True)
 m.write_glb(scene,str(p/'station.glb'));scene.export(str(p/'station.step'))
 m.cq.exporters.export(scene.toCompound(),str(p/'station.stl'),tolerance=.001,angularTolerance=.1)
