import sys,os,math,json
sys.path.insert(0,'/home/claude/master')
from mlib2 import *
import mlib,bpy
from mathutils import Vector
sku=os.environ['SKU']; yaw=float(os.environ.get('YAW','0')); OUT=os.environ['OUT']
sc=reset(); sc.cycles.samples=int(os.environ.get('SAMP','128')); sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
studio_world(sc)
t=make_tin(sku,(0,0,0),0); t.rotation_euler=(math.radians(90+float(os.environ.get('TILT','0'))),math.radians(float(os.environ.get('ROLL','0'))),math.radians(yaw)); t.location=(0,0,W/2+0.0002)
bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.active_object; p.is_shadow_catcher=True; to_lab(p)
if os.environ.get('FLOAT'): p.hide_render=True; t.location=(0,0,0.03)
def area(loc,look,size,power,col,lab=True):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
# warm key front-left (matches the woman's key), magenta-ish fill left, teal rim right (matches backdrop)
area((-0.45,-0.55,0.35),(0,0,0.03),0.8,9.0,(1.0,0.96,0.92))
area((0.55,-0.35,0.12),(0,0,0.03),0.6,2.2,(0.80,0.95,1.0))
strip((-0.30,0.25,0.12),(0,0,0.03),0.04,0.4,2.6)
strip((0.32,0.22,0.10),(0,0,0.03),0.04,0.4,3.2)
c=cam((0,-0.19,0.03),(0,0,0.03),lens=85,res=(900,900))
bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view
lab=[o for o in bpy.data.objects if o.name.startswith('label')][0]
pts=[world_to_camera_view(sc,c,lab.matrix_world@v.co) for v in lab.data.vertices]
json.dump({'label':[min(p.x for p in pts)*900,(1-max(p.y for p in pts))*900,max(p.x for p in pts)*900,(1-min(p.y for p in pts))*900]},open(OUT+'.json','w'))
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
