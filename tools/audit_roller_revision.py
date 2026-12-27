"""Read-only CAD audit of cylinder replacement; no model export."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import mars_outpost as m
rollers=m.build_ring_rollers().Solids()
dome=m.build_dome()[0][1].val()
yoke=m.build_hi_support(False)[0][1]
yoke=yoke.val() if hasattr(yoke,'val') else yoke
rows=[]
for i,w in enumerate(rollers[:3]):
 rr,rc,dz,off=m.support_roller_specs()[i]
 th=math.radians(off);axis=(math.cos(th+math.pi/2),math.sin(th+math.pi/2),0);velocity=(-math.sin(th),math.cos(th),0)
 row={'row':i,'diameter_model_mm':rr*2,'display_diameter_m':rr*2*.625,'axis_dot_travel':sum(a*b for a,b in zip(axis,velocity)),'gap_shell_mm':w.distance(dome),'overlap_shell_mm3':w.intersect(dome).Volume(),'gap_yoke_mm':w.distance(yoke),'overlap_yoke_mm3':w.intersect(yoke).Volume()}
 rows.append(row);print(json.dumps(row),flush=True)
for i in range(3):
 for j in range(i+1,3):print('wheel_pair',i,j,'intersection',rollers[i].intersect(rollers[j]).Volume(),flush=True)
p=Path(__file__).resolve().parents[1]/'docs/execution/evidence/roller_revision_audit.json';p.write_text(json.dumps(rows,indent=2),encoding='utf8')
