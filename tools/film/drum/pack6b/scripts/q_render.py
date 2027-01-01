"""q_render.py view width samples [out]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common, world, math, numpy as np
from mathutils import Vector
os.makedirs(common.TMP+'q',exist_ok=True)
view,w,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); out=sys.argv[4] if len(sys.argv)>4 else common.TMP+f'q/v_{view}.png'
bpy.ops.wm.open_mainfile(filepath=common.TMP+'q.blend',use_scripts=False); sc=bpy.context.scene; e=np.array(sc['eye'])
SUN=eval(os.environ.get('SUN','(-.85,-.40,.23)'))
V={'half':dict(d=(.02,-2.45,-.27),at=(-.085,0,-.180),lens=60,asp=16/9,f=2.2),'face':dict(d=(.05,-1.15,-.05),at=(-.02,0,-.03),lens=70,asp=16/9,f=4),'eyes':dict(d=(-.05,-.75,.0),at=(-.0,0,-.005),lens=150,asp=2,f=11),'close':dict(d=(.03,-1.9,-.12),at=(-.035,0,-.030),lens=80,asp=16/9,f=3.2),'fc':dict(d=(.03,-1.9,-.12),at=(-.0,0,-.015),lens=190,asp=1.1,f=8),'neck':dict(d=(.02,-1.3,-.15),at=(0,0,-.17),lens=110,asp=4/3,f=9),'blade':dict(d=(.02,-2.45,-.27),at=(-.40,-.1,-.0),lens=110,asp=3/4,f=9),'sleeve':dict(d=(.5,-1.2,-.3),at=(.16,0,-.38),lens=90,asp=4/3,f=9),'hand':dict(d=(-.45,-1.25,-.20),at=(-.30,-.1,-.32),lens=70,asp=4/3,f=5.6),'low':dict(d=(.2,-1.5,-.4),at=(.02,0,-.55),lens=60,asp=4/3,f=8)}[view]
at=e+np.array(V['at']); loc=e+np.array(V['d']); common.camera(tuple(loc),tuple(at),V['lens'],fstop=V['f'],focus=tuple(e+np.array([0,-.03,0])))
LC=dict(sky=.80,haze=(.86,.62,.38),dist=15); LC['from']=float(np.linalg.norm(V['d']))+.55; sl=Vector(SUN).normalized(); sd=Vector((-.80,.54,.25)).normalized(); world.veil(list(bpy.data.materials),sd,LC); world.world(sd,LC); world.ground(sd,LC); world.trees(sd,LC); world.sun(sl,9)
if '--riders' in sys.argv or view in ('half','close'):
    try: import q_riders; q_riders.line(sd,LC)
    except ImportError: pass
if os.environ.get('NOCORNEA'): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in ('eye_l1','eye_r1')]
d=np.array(V['d'],float); d[2]=0; d/=np.linalg.norm(d); s=np.array([-d[1],d[0],0])   # s: image left is negative
common.light('AREA',34,(1,.88,.74),tuple(e+d*1.5-s*-1.5*-1+[0,0,.85]),tuple(e+[0,0,-.12]),.42); common.light('AREA',9,(.95,.74,.54),tuple(e+d*1.2+[0,0,-1.4]),tuple(e+[0,0,-.2]),1.6)
common.light('AREA',float(os.environ.get('RIM','26')),(1,.70,.42),tuple(e+[1.15,1.15,.45]),tuple(e),.5)
em=bpy.data.materials.new('glint'); em.use_nodes=True; nt=em.node_tree; nt.nodes.clear(); en=nt.nodes.new('ShaderNodeEmission'); en.inputs[0].default_value=(1,.90,.76,1); en.inputs[1].default_value=float(os.environ.get('CATCH','2.0')); nt.links.new(en.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
for k in 'lr':      # small light in both eyes: a bright spot laid on the wet front of each eye, seen by the camera only
    pa=bpy.data.objects['eye_%s1'%k].data.polygons[0]; g=Vector(pa.normal); p=Vector(pa.center)+Vector((-.0017,0,.0007))+g*-.0001; r_=.00055
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r_,location=p); o=bpy.context.object; o.scale=(.8,.6,1.15); o.data.materials.append(em); o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False
sc=common.setup((w,round(w/V['asp']/2)*2),spp,.012); sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=5; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.05
sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=out
if os.environ.get('CROP'):      # left,top,right,bottom in the finished picture (pixels)
    x0,y0,x1,y1=(float(c) for c in os.environ['CROP'].split(',')); W_,H_=sc.render.resolution_x,sc.render.resolution_y; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x=x0/W_; sc.render.border_max_x=x1/W_; sc.render.border_min_y=1-y1/H_; sc.render.border_max_y=1-y0/H_
bpy.ops.render.render(write_still=True)
