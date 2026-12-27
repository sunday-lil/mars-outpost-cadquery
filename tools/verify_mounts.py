"""CAD checks for key mechanical interfaces. Exit non-zero on failure."""
import sys, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1]); sys.path.insert(0, 'src')
import mars_outpost as m
from cadquery import Shape

def shape(x):
    return x if isinstance(x, Shape) else x.val()

rover = list(map(lambda x: shape(x[1]), m.build_rover()))
tower = [shape(x) for _, x in m.build_tower()]
station = shape(m.build_hi_isru()[0][1]); pipes = shape(m.build_hi_pipes()[0][1])
dome = shape([x for x in m.build_dome() if x[0] == '居住穹顶'][0][1])
rollers = m.build_ring_rollers()
track = m.build_ring_track()
bearing_seats = m.compound_of(m.ring_bogie_parts())
support = shape(m.build_hi_support(include_rollers=False)[0][1])
checks = [
    ("rover body <-> arm", rover[0], rover[-1]),
    ("tower truss <-> dish/heart mount", tower[0], tower[1]),
    ("ISRU station <-> cryo pipe", station, pipes),
    ("ring shell <-> rotating track", dome, track),
    ("24 load wheels <-> track", rollers, track),
    ("24 load wheels <-> bearing seats", rollers, bearing_seats),
    ("bearing seats <-> yoke/towers", bearing_seats, support),
]
for label, a, b in checks:
    gap = a.distance(b)
    print(f"{label}: gap={gap:.6g} model mm, valid={a.isValid()}/{b.isValid()}", flush=True)
    assert a.isValid() and b.isValid(), label
    assert gap < 1e-4, f"{label} gap={gap}"
assert len(rollers.Solids()) == 24, len(rollers.Solids())
assert rover[-1].BoundingBox().zmin >= -0.01
if '--export' in sys.argv:
    scene = m.build_scene(); p = Path('exports/v3'); p.mkdir(exist_ok=True)
    m.write_glb(scene, str(p / 'station.glb')); scene.export(str(p / 'station.step'))
    m.cq.exporters.export(scene.toCompound(), str(p / 'station.stl'), tolerance=0.001, angularTolerance=0.1)
    print("exported", p / 'station.glb')
