# -*- coding: utf-8 -*-
"""参数形变批处理：循环改动 RING_R，对整个模型重构并导出 GLB。
用法: python tools/morph_build.py            # 生成 7 档
输出: exports/morph/ring_<R>.glb
"""
import importlib.util, io, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
STEPS = [44.0, 46.7, 49.3, 52.0, 54.7, 57.3, 60.0]
os.makedirs("exports/morph", exist_ok=True)
for R in STEPS:
    os.environ["OUTPOST_RING_R"] = str(R)
    t0 = time.time()
    spec = importlib.util.spec_from_file_location("mo", os.path.join(ROOT, "src", "mars_outpost.py"))
    mo = importlib.util.module_from_spec(spec); sys.modules["mo"] = mo
    spec.loader.exec_module(mo)
    scene = mo.build_scene()
    out = os.path.join(ROOT, "exports", "morph", f"ring_{R:04.1f}.glb")
    n = mo.write_glb(scene, out)
    print(f"MORPH RING_R={R}  parts={n}  {time.time()-t0:.1f}s  -> {os.path.basename(out)}", flush=True)
    importlib.reload  # noop
print("MORPH_DONE")
