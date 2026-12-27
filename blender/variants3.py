import bpy,sys,os
from pathlib import Path
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'blender'));import overlay
p=Path(os.environ.get('OUTPOST_VARIANTS_DIR',str(root/'exports/v3/variants')));p=(root/p).resolve() if not p.is_absolute() else p.resolve()
for i in range(7):
 overlay.SRC_GLB=str(p/f'{i}.glb');overlay.import_model();s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.use_shadows=False
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=True
 w=bpy.data.worlds.new('Sky');w.color=(.38,.46,.55);s.world=w
 for a,e in [((.65,.5,1),3.2),((-.7,.1,-1),1.6)]:
  l=bpy.data.lights.new('Sun','SUN');l.energy=e;o=bpy.data.objects.new('Sun',l);s.collection.objects.link(o);o.rotation_euler=a
 c=bpy.data.cameras.new('Measure');c.type='ORTHO';c.ortho_scale=192;o=bpy.data.objects.new('Cam',c);s.collection.objects.link(o);s.camera=o;o.location=(-112,-185,128);o.rotation_euler=(Vector((-37.5,0,27))-o.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(p/f'{i}.png');bpy.ops.render.render(write_still=True)
