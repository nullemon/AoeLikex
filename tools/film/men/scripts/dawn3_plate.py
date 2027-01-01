"""Scene 2b in the blue hour: the young rider and his horse, men with spears in the mist behind them, a warm streak where the sun will come.   python dawn3.py view width samples out.png      views: face, horse, both"""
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
H_=stand.horse; ez=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x))); TT=float(TM or 7.2); fl=lambda t0: ez((TT-t0)/.11)*(1-ez((TT-t0-.30)/.45))
def move(objs,fun):
    for o in objs:
        if o.type=='MESH': c=o.data.vertices; n=len(c); q=np.empty(n*3,'f'); c.foreach_get('co',q)
        elif o.type=='CURVES': c=o.data.attributes['position'].data; n=len(c); q=np.empty(n*3,'f'); c.foreach_get('vector',q)
        else: continue
        M=np.array(o.matrix_world); P=fun(q.reshape(-1,3)@M[:3,:3].T+M[:3,3]); I=np.linalg.inv(M); P=(P@I[:3,:3].T+I[:3,3]).astype('f').ravel(); c.foreach_set('co' if o.type=='MESH' else 'vector',P); o.data.update_tag()
def ear_shape(sg):
    """a horse's ear and no horn: broad and open like a leaf, its tip only a little inwards"""
    up=H_.F*.55-H_.U*.83; up=up/np.linalg.norm(up); sd_=H_.X*sg; b_=H_.hp(.012,.052,sg*.030)
    def f(P): x=np.clip((P-b_)@up/.188,0,1); q=P+np.outer(.027*x**3.2,sd_); ax=b_+np.outer((P-b_)@up,up)+np.outer(.024*np.sin(np.pi*x)-.013*x**3.2,sd_); w=1+.55*np.sin(np.pi*np.clip(x*.94+.03,0,1))**.8; v=q-ax; return ax+v*w[:,None]
    return f
for o in hc.objects:
    if o.name.startswith('ear'): move([o],ear_shape(1 if o.name.split('.')[0] in ('ear1','earfur0') else -1))
for o in hc.objects:
    X_=Matrix.Identity(4)
    if o.name.startswith('ear'):      # the ears of scene 3: shorter than they were made, apart; only the far one turns a little to a sound, the other stands still
        sg=(1 if o.name.split('.')[0] in ('ear1','earfur0') else -1); q=.42*fl(6.86) if sg<0 else 0.; b0=Vector(H_.hp(.012,.052,sg*.030)); u_=Vector(H_.F*.55-H_.U*.83).normalized(); X_=Matrix.Translation(b0)@Matrix.Rotation(math.radians(-14*q),4,'X')@Matrix.Rotation(math.radians(sg*62*q),4,u_)@Matrix.Rotation(math.radians(sg*(13. if sg>0 else 10.)),4,'Y')@Matrix.Rotation(math.radians(24. if sg>0 else -9.),4,u_)@Matrix.Rotation(math.radians(-6. if sg>0 else 4.),4,'X')@Matrix.Scale(.735,4)@Matrix.Translation(-b0)
    o.matrix_world=W@X_@o.matrix_world
sm=lambda a,b,x: (lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def chest(P):
    """his chest and shoulders follow the head, a little later and far less; he breathes. Hand and forearm stay on the horse's cheek"""
    k=sm(.95,1.38,P[:,2])*sm(-.46,-.20,P[:,0]-e[0]); a=np.radians(CH*ez((TT-7.12)/.80)-.5*CH)*k; x,y=P[:,0]-e[0],P[:,1]-.02; c,d=np.cos(a),np.sin(a); Q=P.copy(); Q[:,0]=e[0]+x*c-y*d; Q[:,1]=.02+x*d+y*c; br=math.sin(2*math.pi*(TT+.4)/3.3); b=sm(.95,1.25,P[:,2])*sm(.45,.25,np.abs(P[:,0]-e[0])); up=sm(1.44,1.60,P[:,2]); Q[:,2]+=.0035*br*b; Q[:,1]+=(Q[:,1]+.02)*.012*br*b*(1-up); return Q
CH=env('CHEST',2.8); hs=set(hc.objects); move([o for o in sc.objects if o not in hs and o.type in ('MESH','CURVES')],chest)
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dawn.py'),encoding='utf-8').read(); i=src.index('def sky('); exec(src[i:src.index('world.sky_nodes=sky')]); 
def blue(N,d,sun,cfg):
    """the hour before sunrise: deep blue above, mauve below, one warm streak low over the land where the sun will come; the mist itself stays blue"""
    z=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs; el=N.math('MAXIMUM',z[2],0); dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(sun)},operation='DOT_PRODUCT').outputs[1],0)
    c=N.mix(N.rng(el,.0,.40,0,1,True),(.105,.118,.168),(.026,.046,.108)); m=N.math('MULTIPLY',N.math('POWER',dt,3),N.math('MULTIPLY',N.rng(el,.0,.055,.10,1,True),N.rng(el,.055,.24,1,0,True)));
    if os.environ.get('SOFT')=='1':      # the mist goes over into the rose sky three times softer, in torn banks
        n1=N.noise(N.scale(d,(1,1,7)),2.6,5,.6); n2=N.noise(N.scale(d,(1,1,10)),9.,4,.6); k=N.math('ADD',N.math('MULTIPLY',N.rng(n1,.30,.70,.45,1.55,True),.72),N.math('MULTIPLY',N.rng(n2,.30,.70,.45,1.55,True),.28)); e2=N.math('MULTIPLY',el,k); m=N.math('MULTIPLY',N.math('POWER',dt,3),N.math('MULTIPLY',N.rng(e2,.0,.165,.10/1.25,1,True),N.rng(el,.12,.42,1.25,0,True)))
    return N.mix(1,c,N.mix(1,(.46,.215,.120),N.math('MULTIPLY',m,env('STREAK',1.)),'MULTIPLY'),'ADD')
world.sky_nodes=blue
V=dict(nose=dict(d=(.16,-.62,-.05),at=(.0,-.06,-.075),lens=100,f=8,asp=16/9),both=dict(d=(.42,-1.85,-.02),at=(-.235,-.05,-.096),lens=52,f=3.5,asp=16/9),face=dict(d=(.30,-1.15,-.02),at=(-.02,-.05,-.06),lens=75,f=4,asp=16/9),horse=dict(d=(.35,-1.35,-.05),at=(-.45,-.15,-.22),lens=68,f=5.6,asp=16/9))[view]
if SM: V['d']=tuple(np.array(V['d'])*(1-.05*SM['push']))
a,b=e+np.array(V['d']),e+np.array(V['at']); common.camera(tuple(a),tuple(b),V['lens'],fstop=V['f'],focus=tuple(e+[-.01,-.04,-.01]) if view!='horse' else tuple(stand.world(stand.horse.hp(.13,.02,.05))))
with bpy.data.libraries.load(env_blower:=(os.environ.get('BLOWER') or common.TMP+'blower.blend')) as (a_,b_): b_.collections=['man']
far_=b_.collections[0]; bpy.context.view_layer.update(); print('comrades',len(far_.objects),far_.instance_offset[:])
vw=Vector(tuple(b-a)); vw.z=0; vw.normalize(); rt=Vector((vw.y,-vw.x,0)); hw=18/V['lens']; rng=np.random.default_rng(12); pale=bpy.data.materials.new('shaft'); pale.use_nodes=True; pale.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.035,.024,.016,1); pale.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7
def spot(u,dep): p=Vector(tuple(a))+vw*dep+rt*((2*u-1)*hw*dep); return p.x,p.y
def spear(x,y,h,lx,ly):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.014,depth=h,location=(x,y,h/2)); o=bpy.context.object; o.data.materials.append(pale); o.rotation_euler=(lx,ly,0); q=Vector((x,y,h/2))+o.rotation_euler.to_matrix()@Vector((0,0,h/2+.11)); bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=.030,depth=.26,location=q,rotation=(lx,ly,0)); bpy.context.object.scale=(1,.35,1); bpy.context.object.data.materials.append(pale)
col=[((.62,.58,.50),(.55,.36,.08)),((.16,.22,.15),(.60,.55,.46)),((.38,.10,.07),(.56,.52,.42)),((.55,.40,.16),(.30,.05,.03)),((.60,.56,.48),(.22,.05,.10)),((.20,.24,.33),(.55,.36,.10))]
for i,(u,dep,rz) in enumerate(((.515,7.2,.2),(.585,9.0,-.3),(.885,6.6,.35),(.965,8.0,-.1),(1.03,6.9,.2),(.06,8.4,.1),(-.01,7.1,-.2),(.47,10.6,.1),(.80,10.2,.3),(.13,11.,.2))):      # his own people, pale in the mist
    x,y=spot(u,dep); o=bpy.data.objects.new('comrade',None); o.instance_type='COLLECTION'; o.instance_collection=far_; o.location=(x,y,0); o.rotation_euler=(0,0,rz); o.scale=(1,1,1+.035*rng.normal()); o['dyek']=1.; o['dye_c'],o['dye_t']=[list(c) for c in col[i%6]]; sc.collection.objects.link(o); spear(x+.33,y+.1,2.75+.12*rng.normal(),.04*rng.normal(),.05*rng.normal())
for i in range(26):      # rows behind: only their spears stand out of the mist
    u,dep=rng.uniform(-.1,1.1),rng.uniform(11,19); x,y=spot(u,dep); spear(x,y,rng.uniform(2.7,3.3),.05*rng.normal(),.06*rng.normal())
sd=Vector((-.45,.86,.10)).normalized(); LC=dict(sky=env('SKY',.62),dist=env('DIST',13),tufts=60); LC['from']=float(np.linalg.norm(a-e))+.75; world.veil([m for m in bpy.data.materials if m.name.split('.')[0]!='ember' and m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].links for n in m.node_tree.nodes)],sd,LC); import inspect; ws=inspect.getsource(world.world); z_='N.rng(cl,.48,.72,0,.22)'; assert z_ in ws; exec(ws.replace(z_,"N.math('MULTIPLY',N.rng(cl,.48,.72,0,.22),N.rng(N.add('ShaderNodeSeparateXYZ',{0:d}).outputs[2],.01,.12,0,1,True))"),world.__dict__); world.world(sd,LC); world.ground(sd,LC); world.trees(sd,LC); fo=bpy.data.objects['far'].data; co=np.empty(len(fo.vertices)*3,'f'); fo.vertices.foreach_get('co',co); co=co.reshape(-1,3); co[np.linalg.norm(co[:,:2],axis=1)>250,2]=-3; fo.vertices.foreach_set('co',co.ravel()); fo.update(); at=tuple(e+[-.15,0,-.15])
common.light('AREA',env('EDGE',120),(1,.56,.28),tuple(e+[-1.5,2.0,.80]),at,.7); common.light('AREA',env('RIM',26),(.50,.66,1),tuple(e+[-1.55,1.75,.85]),at,1.1); common.light('AREA',env('FILL',26),(.52,.68,1),tuple(e+[1.7,-1.6,1.2]),at,2.2); common.light('AREA',env('WARM',16),(1,.62,.36),tuple(e+[-1.3,-1.2,-.7]),at,.9)      # a breath of a far fire
for q in sc.objects:
    if q.type=='LIGHT' and q.location.y<0: q.visible_glossy=False
ec=bpy.data.collections.new('eyes_only'); [ec.objects.link(o_) for o_ in sc.objects if o_.name in ('eye_l1','eye_r1')]      # a small sky light only the eyes see: life in the look
bpy.ops.mesh.primitive_uv_sphere_add(radius=env('GLR',.150),location=tuple(e+np.array([.16,-.95,.30]))); o_=bpy.context.object; o_.name='glint'; m_=bpy.data.materials.new('glint'); m_.use_nodes=True; n_=m_.node_tree; n_.nodes.clear(); q_=n_.nodes.new('ShaderNodeEmission'); q_.inputs[0].default_value=(1,.72,.42,1); q_.inputs[1].default_value=env('SHINE',16); n_.links.new(q_.outputs[0],n_.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o_.data.materials.append(m_); o_.visible_camera=o_.visible_diffuse=o_.visible_shadow=o_.visible_transmission=False; [setattr(q_.inputs['Specular IOR Level'],'default_value',.04) for m_ in bpy.data.materials if m_.name=='eyeball' for q_ in m_.node_tree.nodes if q_.type=='BSDF_PRINCIPLED']; sc.world.cycles_visibility.glossy=False      # or the pale sky lies like milk on the eyes
l_=bpy.data.lights.new('eyeglint','AREA'); l_.energy=env('GLINT',85); l_.color=(1,.72,.42); l_.size=.27; l_.diffuse_factor=0; o_=common.link(bpy.data.objects.new('eyeglint',l_)); o_.location=tuple(e+np.array([env('GX',.32),env('GY',-.92),env('GZ',.05)])); o_.rotation_euler=(Vector(tuple(e))-o_.location).to_track_quat('-Z','Y').to_euler(); o_.light_linking.receiver_collection=ec; o_.visible_camera=False      # the full glint only on the wet front of his eyes
fc=bpy.data.collections.new('face_only'); [fc.objects.link(o_) for o_ in sc.objects if o_.name in ('fin_body','down')]; print('face light on',[o_.name for o_ in fc.objects])
l_=bpy.data.lights.new('dawnface','AREA'); l_.energy=env('FACE',23); l_.color=(1,.70,.42); l_.size=.7; o_=common.link(bpy.data.objects.new('dawnface',l_)); o_.location=tuple(e+[-.95,-1.45,.30]); o_.rotation_euler=(Vector(tuple(e))-o_.location).to_track_quat('-Z','Y').to_euler(); o_.light_linking.receiver_collection=fc; o_.visible_glossy=False      # the first warm light of the morning, on his face only
sc=common.setup((w,round(w/V['asp']/2)*2),spp,.012); sc.cycles.max_bounces=7; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.25); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); q_=os.environ.get('PART')
if q_: sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,q_.split(','))
MODE=os.environ.get('MODE')
if MODE:
    sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.cycles.max_bounces=0 if MODE=='sky' else 8; sc.render.image_settings.color_depth='16'
    if MODE=='sky': [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type!='CAMERA']
    else:
        sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; [setattr(o,'hide_render',True) for o in sc.objects if o.type=='LIGHT']
print('built',round(time.time()-t0),flush=True); __import__('cardlock').render(); print('done',round(time.time()-t0))
