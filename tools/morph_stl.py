# -*- coding: utf-8 -*-
"""高精度形变 STL 序列：tolerance=0.001 mm, angularTolerance=0.1 rad（按提示词强制）。
用法: python tools/morph_stl.py <RING_R> [full|ring]
输出: exports/morph/morph_frame_XX.stl
"""
import importlib.util, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
R = float(sys.argv[1]); MODE = sys.argv[2] if len(sys.argv) > 2 else "full"
STEPS = [44.0, 46.7, 49.3, 52.0, 54.7, 57.3, 60.0]
idx = STEPS.index(R) + 1
os.environ["OUTPOST_RING_R"] = str(R)
spec = importlib.util.spec_from_file_location("mo", os.path.join(ROOT, "src", "mars_outpost.py"))
mo = importlib.util.module_from_spec(spec); sys.modules["mo"] = mo; spec.loader.exec_module(mo)
t0 = time.time()
if MODE == "full":
    scene = mo.build_scene()
    solids = [s.moved(loc) for s, _, loc, _ in scene]
else:
    solids = []
    for fn in ("build_dome", "build_hi_support"):
        solids += [sh for _, sh in getattr(mo, fn)()]
whole = mo.compound_of(solids)
out = os.path.join(ROOT, "exports", "morph", f"morph_frame_{idx:02d}.stl")
mo.cq.exporters.export(whole, out, tolerance=0.001, angularTolerance=0.1)
print(f"STL_OK idx={idx} R={R} mode={MODE} {time.time()-t0:.1f}s {os.path.getsize(out)/1048576:.1f} MB")
