"""Generate the single factual baseline used by docs, PPT and checks."""
import sys, os, json, math, hashlib, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; os.chdir(ROOT); sys.path.insert(0, 'src')
import mars_outpost as m
r_m = m.RING_R * m.MODEL_TO_METRE; floor_m = (m.RING_R + m.RING_TUBE - m.RING_WALL) * m.MODEL_TO_METRE
g = m.calculate_artificial_gravity_rpm(r_m, 3.72); state = m.ring_gravity_state(r_m, g['rpm'])
facts = {
  'project': '赤星前哨 · 火星科研站', 'grade': '初中组', 'author': m.STUDENT_NAME, 'advisor': m.ADVISOR_NAME,
  'unit': {'cad': '模型 mm', 'display_scale_m_per_model_mm': m.MODEL_TO_METRE},
  'ring': {'RING_R_mm': m.RING_R, 'RING_TUBE_mm': m.RING_TUBE, 'RING_WALL_mm': m.RING_WALL, 'RING_Z_mm': m.RING_Z,
           'centreline_radius_m': r_m, 'outer_radius_m': (m.RING_R + m.RING_TUBE) * m.MODEL_TO_METRE,
           'floor_radius_m': floor_m, 'centreline_height_m': m.RING_Z * m.MODEL_TO_METRE},
  'artificial_gravity': {'model': '火星地面旋转环（非轨道自由空间）', 'target_radial_accel_m_s2': 3.72,
           'rpm_for_target_radial': g['rpm'], 'radial_at_rpm_m_s2': state['radial_accel_m_s2'],
           'mars_g_m_s2': state['mars_g_m_s2'], 'resultant_m_s2': state['resultant_m_s2'],
           'tilt_from_vertical_deg': state['tilt_from_vertical_deg'], 'stop_resultant_m_s2': 3.72,
           'status': '概念计算，不是舒适性、结构或安全认证'},
  'disclosure': ['旋转环为人工重力研究构想；地面基座始终受火星重力。', '返回火箭动力段为概念外形，不宣称离子推进已完成火星起飞验证。',
                 '离线七档重建对照，不是实时参数化仿真。', '滚轮接触为 CAD 几何接触验证，不含疲劳/摩擦/驱动设计。'],
  'environment': {'python': sys.version.split()[0], 'cadquery': m.cq.__version__ if hasattr(m.cq, '__version__') else '2.8.0'}
}
for p in ['exports/v4/station.glb','exports/v3/station.glb']:
 f=ROOT/p
 if f.exists(): facts.setdefault('files',{})[p]={'bytes':f.stat().st_size,'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
 if p.endswith('.glb'):
  with open(ROOT/p,'rb') as f:
   f.seek(12); n=struct.unpack('<I',f.read(4))[0]; f.read(4); gj=json.loads(f.read(n))
  tris=sum(gj['accessors'][pr['indices']]['count']//3 for me in gj['meshes'] for pr in me['primitives'])
  facts['glb']={'meshes':len(gj['meshes']),'triangles':tris,'materials':len(gj.get('materials',[])),'animations':len(gj.get('animations',[])),'tessellation_tol_model_mm':m.GLB_TESSELLATION_TOL}
  break
(ROOT/'docs/project_facts.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(facts['ring'],ensure_ascii=False)); print(json.dumps(facts['artificial_gravity'],ensure_ascii=False))
