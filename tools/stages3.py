from pathlib import Path
import os,sys
os.chdir(Path(__file__).resolve().parents[1]);sys.path.insert(0,'src')
import mars_outpost as m
out=Path(os.environ.get('OUTPOST_VARIANTS_DIR','exports/v3/variants'));out.mkdir(parents=True,exist_ok=True)
base={fn:fn() for fn in m.BUILDERS if fn not in (m.build_dome,m.build_hi_support)}
for i,r in enumerate([44,46.7,49.3,52,54.7,57.3,60]):
 m.RING_R=r;scene=m.cq.Assembly();detail=m.cq.Assembly()
 for fn in m.BUILDERS:
  for name,sh in (base[fn] if fn in base else fn()):
   scene.add(sh,name=name,color=m.cq.Color(*m.mat_of(name)['color']))
   if fn not in base:detail.add(sh,name=name,color=m.cq.Color(*m.mat_of(name)['color']))
 m.cq.exporters.export(scene.toCompound(),str(out/f'morph_frame_{i:02}.stl'),tolerance=.001,angularTolerance=.1)
 m.write_glb(detail,str(out/f'{i}.glb'));print('variant',i,r,flush=True)
