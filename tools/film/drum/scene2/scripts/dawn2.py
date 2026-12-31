"""The young rider and his horse at grey dawn.   python dawn2.py view width samples out.png      views: face, horse, both"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, json, math, time, numpy as np
from mathutils import Vector, Matrix
import common, world, stand
t0=time.time(); view,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; env=lambda k,d: float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=os.environ.get('INB') or common.TMP+'rider.blend',use_scripts=False); sc=bpy.context.scene; e=np.array(sc['eye']); G=json.loads(sc['G'])
with bpy.data.libraries.load(os.environ.get('HORSE') or common.TMP+'horse.blend') as (a,b): b.collections=['horse']
hc=b.collections[0]; sc.collection.children.link(hc); W=Matrix.Translation(stand.HORSE['at'])@Matrix.Rotation(math.radians(stand.HORSE['yaw']),4,'Z'); bpy.context.view_layer.update()
TM=os.environ.get('T'); SM=None
if TM: import anim; SM=anim.state('rider',float(TM)); e=np.array(G['eye'])
for o in hc.objects:
    X_=Matrix.Identity(4)
    if SM and o.name.startswith('ear'):      # ears: hanging loose to the side and back, then up and forward
        sg=(1 if o.name.split('.')[0] in ('ear1','earfur0') else -1); r=1-SM['ears'][0 if sg<0 else 1]; b0=Vector(stand.horse.hp(.012,.052,sg*.030)); u_=Vector(stand.horse.F*.55-stand.horse.U*.83).normalized(); X_=Matrix.Translation(b0)@Matrix.Rotation(math.radians(-14*r),4,'X')@Matrix.Rotation(math.radians(sg*62*r),4,u_)@Matrix.Translation(-b0)
    o.matrix_world=W@X_@o.matrix_world
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dawn.py'),encoding='utf-8').read(); i=src.index('def sky('); exec(src[i:src.index('world.sky_nodes=sky')]); world.sky_nodes=sky      # the same sky as the gunman's
V=dict(nose=dict(d=(.16,-.62,-.05),at=(.0,-.06,-.075),lens=100,f=8,asp=16/9),both=dict(d=(.42,-1.85,-.02),at=(-.235,-.05,-.096),lens=52,f=3.5,asp=16/9),face=dict(d=(.30,-1.15,-.02),at=(-.02,-.05,-.06),lens=75,f=4,asp=16/9),horse=dict(d=(.35,-1.35,-.05),at=(-.45,-.15,-.22),lens=68,f=5.6,asp=16/9))[view]
if SM: V['d']=tuple(np.array(V['d'])*(1-.05*SM['push']))
a,b=e+np.array(V['d']),e+np.array(V['at']); common.camera(tuple(a),tuple(b),V['lens'],fstop=V['f'],focus=tuple(e+[-.01,-.04,-.01]) if view!='horse' else tuple(stand.world(stand.horse.hp(.13,.02,.05))))
sd=Vector((-.45,.86,.10)).normalized(); LC=dict(sky=env('SKY',.62),dist=env('DIST',13),tufts=60); LC['from']=float(np.linalg.norm(a-e))+.75; world.veil(list(bpy.data.materials),sd,LC); world.world(sd,LC); world.ground(sd,LC); world.trees(sd,LC); at=tuple(e+[-.15,0,-.15])
common.light('AREA',env('RIM',62),(.66,.78,1),tuple(e+[-1.55,1.75,.85]),at,1.1); common.light('AREA',env('FILL',55),(.62,.74,1),tuple(e+[1.7,-1.6,1.2]),at,2.2); common.light('AREA',env('WARM',12),(1,.62,.36),tuple(e+[-1.3,-1.2,-.7]),at,.9)      # a breath of a far fire
for q in sc.objects:
    if q.type=='LIGHT' and q.location.y<0: q.visible_glossy=False
ec=bpy.data.collections.new('eyes_only'); [ec.objects.link(o_) for o_ in sc.objects if o_.name in ('eye_l1','eye_r1')]      # a small sky light only the eyes see: life in the look
bpy.ops.mesh.primitive_uv_sphere_add(radius=env('GLR',.150),location=tuple(e+np.array([.16,-.95,.30]))); o_=bpy.context.object; o_.name='glint'; m_=bpy.data.materials.new('glint'); m_.use_nodes=True; n_=m_.node_tree; n_.nodes.clear(); q_=n_.nodes.new('ShaderNodeEmission'); q_.inputs[0].default_value=(1,.72,.42,1); q_.inputs[1].default_value=env('SHINE',16); n_.links.new(q_.outputs[0],n_.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o_.data.materials.append(m_); o_.visible_camera=o_.visible_diffuse=o_.visible_shadow=o_.visible_transmission=False; [setattr(q_.inputs['Specular IOR Level'],'default_value',.04) for m_ in bpy.data.materials if m_.name=='eyeball' for q_ in m_.node_tree.nodes if q_.type=='BSDF_PRINCIPLED']; sc.world.cycles_visibility.glossy=False      # or the pale sky lies like milk on the eyes
l_=bpy.data.lights.new('eyeglint','AREA'); l_.energy=env('GLINT',85); l_.color=(1,.72,.42); l_.size=.27; l_.diffuse_factor=0; o_=common.link(bpy.data.objects.new('eyeglint',l_)); o_.location=tuple(e+np.array([env('GX',.32),env('GY',-.92),env('GZ',.05)])); o_.rotation_euler=(Vector(tuple(e))-o_.location).to_track_quat('-Z','Y').to_euler(); o_.light_linking.receiver_collection=ec; o_.visible_camera=False      # the full glint only on the wet front of his eyes
fc=bpy.data.collections.new('face_only'); [fc.objects.link(o_) for o_ in sc.objects if o_.name in ('fin_body','down')]; print('face light on',[o_.name for o_ in fc.objects])
l_=bpy.data.lights.new('dawnface','AREA'); l_.energy=env('FACE',21); l_.color=(1,.70,.42); l_.size=.7; o_=common.link(bpy.data.objects.new('dawnface',l_)); o_.location=tuple(e+[-.95,-1.45,.30]); o_.rotation_euler=(Vector(tuple(e))-o_.location).to_track_quat('-Z','Y').to_euler(); o_.light_linking.receiver_collection=fc; o_.visible_glossy=False      # the first warm light of the morning, on his face only
sc=common.setup((w,round(w/V['asp']/2)*2),spp,.012); sc.cycles.max_bounces=7; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.25); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); q_=os.environ.get('PART')
if q_: sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,q_.split(','))
print('built',round(time.time()-t0),flush=True); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0))
