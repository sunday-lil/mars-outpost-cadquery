"""Per-wheel CAD validation; ideal tangency is not engineering qualification."""
from pathlib import Path
import sys,math,json,itertools
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'));import mars_outpost as m
out=root/'exports/v5';out.mkdir(exist_ok=True)
wheels=m.ring_wheel_parts();bases=m.ring_bogie_parts();track=m.build_ring_track();dome=m.build_dome()[0][1].val();yoke=m.build_hi_support(False)[0][1];yoke=yoke.val() if hasattr(yoke,'val') else yoke
records=[]
for i,(w,b) in enumerate(zip(wheels,bases)):
 rr,rc,dz,off=m.support_roller_specs()[i%3];th=math.radians(45*(i//3)+off);axis=(math.cos(th),math.sin(th),0);travel=(-math.sin(th),math.cos(th),0)
 r={'index':i,'diameter_m':2*rr*m.MODEL_TO_METRE,'axle_dot_travel':sum(a*v for a,v in zip(axis,travel)),'wheel_track_gap':w.distance(track),'wheel_track_overlap':w.intersect(track).Volume(),'wheel_bearing_gap':w.distance(b),'wheel_bearing_overlap':w.intersect(b).Volume(),'bearing_track_gap':b.distance(track),'bearing_yoke_gap':b.distance(yoke),'bearing_dome_overlap':b.intersect(dome).Volume(),'valid':w.isValid() and b.isValid()}
 assert r['valid'] and abs(r['axle_dot_travel'])<1e-8 and r['diameter_m']<=1.01,r
 for k in ['wheel_track_gap','wheel_bearing_gap','bearing_yoke_gap']:assert r[k]<1e-5,r
 for k in ['wheel_track_overlap','wheel_bearing_overlap','bearing_dome_overlap']:assert abs(r[k])<1e-5,r
 assert r['bearing_track_gap']>.2,r
 records.append(r);print('wheel',i,'OK',flush=True)
for i,j in itertools.combinations(range(24),2):
 if i//3==j//3:assert wheels[i].intersect(wheels[j]).Volume()<1e-6,(i,j)
assert track.isValid() and track.distance(dome)<1e-5
(out/'bearing_checks.json').write_text(json.dumps({'wheels':records,'track_shell_join_volume_mm3':track.intersect(dome).Volume(),'limitations':['Load-bearing concept, radial thrust guidance and drive not qualified','Ideal zero-clearance shaft/bore shown; manufacturing fits and material analysis not included']},indent=2),'utf8')
if '--export' in sys.argv:
 scene=m.build_scene();m.write_glb(scene,str(out/'station.glb'));scene.export(str(out/'station.step'));m.cq.exporters.export(scene.toCompound(),str(out/'station.stl'),tolerance=.001,angularTolerance=.1)
 print('EXPORTED',out,flush=True)
