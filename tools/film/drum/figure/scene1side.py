"""Version B, from the side, of scene 1 of The Drum: only his hands, the sticks and the drum (the owner, night to 2 January 2027). Same movement and beat as scene1.py.   python scene1side.py first last width samples folder [step]"""
"""Scene 1 of "The Drum": 0:00 to 0:05, 24 pictures a second.    python scene1.py first last width samples folder [step]
Pictures -12..131 (12 more before and after). File number = picture + 1000. A picture that exists is not drawn again.
Near the skin of the drum; one stroke at 2.0 s (picture 48); the camera rises to his face; he strikes again at 4.0 s (96) and lifts his eyes.
Everything is built anew for each picture, so any picture can be drawn alone. The graphics card is used by itself if it is there (common.py)."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, time, numpy as np
from mathutils import Vector
import copy, common, men, d_pose, drummer, grip, swing, day, greatdrum, strong, backdrop
backdrop.CALM,backdrop.WIDE=.93,1.75; strong.ARM=1.15; backdrop.things=lambda m: None      # no second drum in this picture
drummer.fires=lambda *a: None      # the waiting army of backdrop.py stands there now
d_pose.take=grip.take      # the solved fist, and his real stroke (swing.py)
from d_pose import HIT,UP,WAIT
E0=np.array([0.,-.10,1.60])          # about where his eyes are; lamp and camera hang on this fixed point
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x)))
def between(A,B,q): return {k:Vector(A[k])*(1-q)+Vector(B[k])*q for k in A}
def track(t,keys):
    """keys: (time, stance, way of moving). 's' soft, 'h' falls faster and faster into the blow, 'r' springs back"""
    if t<=keys[0][0]: return keys[0][1]
    for (a,A,_),(b,B,w) in zip(keys[:-1],keys[1:]):
        if t<=b: x=(t-a)/(b-a); return between(A,B,ease(x) if w=='s' else x**2.4 if w=='h' else 1-(1-x)**2.6)
    return keys[-1][1]
R,L=[{k:s[S] for k,s in (('hit',HIT),('up',UP),('wait',WAIT))} for S in 'RL']
low=between(R['wait'],{**R['wait'],'tip':Vector(R['wait']['tip'])+Vector((-.10,.10,.16))},1)
half=between(R['wait'],R['up'],.62); reb=between(R['hit'],R['wait'],.55); reb2=between(R['hit'],R['wait'],.9)
KR=[(-.6,low,''),(.7,R['wait'],'s'),(1.05,R['wait'],'s'),(1.72,half,'s'),(2.0,R['hit'],'h'),(2.14,reb,'r'),(2.7,reb2,'s'),(3.62,R['up'],'s'),(4.0,R['hit'],'h'),(4.15,reb,'r'),(5.6,R['wait'],'s')]
KL=[(-.6,L['wait'],''),(6,between(L['wait'],L['hit'],.25),'s')]
kf=lambda t,k: (lambda i: k[i][1]+(k[i+1][1]-k[i][1])*ease((t-k[i][0])/(k[i+1][0]-k[i][0])))(max(0,min(len(k)-2,sum(t>=q[0] for q in k)-1)))
_E=os.path.join(_h,'elbow_r.npz')
stance=swing.stance
def ring(t,t0,a): d=t-t0; return a*math.exp(-6.5*d)*math.cos(2*math.pi*7.3*d) if d>=0 else 0.
def dust(t,t0,c,n,seed):
    d=t-t0
    if d<=0 or d>3: return
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); q=np.abs(r.normal(0,.45,n))**.8*.33; z=r.exponential(.30,n)*.42*(1.1-.5*q/.33); up=1-np.exp(-11*d*r.uniform(.7,1.3,n)); k7=.30+.70*(1-np.exp(-7*d*r.uniform(.5,1.6,n))); P=np.c_[np.cos(a)*q*k7+r.normal(0,.012,n),np.sin(a)*q*k7+r.normal(0,.012,n),z*up-.055*d*d*r.uniform(.5,1.6,n)]; P[:,0]+=.05*d*d+.012*np.sin(d*3+a*3)*d; P[:,1]+=.012*np.cos(d*2.6+a*5)*d; k=(P[:,2]>.0)&(r.random(n)>(d-1.2)/1.8); P=P[k]+np.array(c); s=(r.lognormal(math.log(.00042),.45,n))[k]
    o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); V=(P[:,None]+s[:,None,None]*o[None]).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3); me=bpy.data.meshes.new('dust'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(common.plain('dust',(.75,.62,.45),1)); common.link(bpy.data.objects.new('dust',me)).visible_shadow=False
CA=[float(x) for x in os.environ.get('CA','-.40,-2.42,-.16').split(',')]; CB=[float(x) for x in os.environ.get('CB','.0,-.10,-.28').split(',')]; LN0=float(os.environ.get('LN0',27.5))      # from the front, over the skin of the one great drum: both hands and the whole blow
def face(C):
    """the last picture is his face: a full moustache with turned ends, heavy brows drawn together"""
    H=C['hair']; H['moustache']={**H['moustache'],'n':13000,'len':.040,'up':.20,'twist':.34,'drop':.0078,'back':.40,'close':0.}; H['brows']={**H['brows'],'n':4200,'w':1.45,'slope':.0035}
    g=C['shape']['targets']; g['eyebrows/eyebrows-angle-down']=.7; g['eyebrows/eyebrows-trans-down']=.45; g['mouth/mouth-angles-down']=.05
def mix(K,t):
    """smooth way through the keys (time, value...)"""
    from scipy.interpolate import PchipInterpolator as PI
    a=np.array(K,float); return PI(a[:,0],a[:,1:],axis=0)(min(a[-1,0],max(a[0,0],t)))
def camera(t):
    """version B: low at the drum's rim. It creeps nearer over the first blow and falls to the skin with the second; no face"""
    # at the rim, beside him: place, way it looks (degrees: 90 = towards the army's old place, 180 = to his right), up or down, lens.   It follows his right stick up and falls with the blow
    K=[(-1,.47,-1.36,1.045,152,-9.0),(1.10,.465,-1.35,1.042,152,-9.0),(1.62,.46,-1.335,1.038,156,10.0),(1.82,.455,-1.33,1.036,156,10.5),(2.03,.45,-1.325,1.034,152,-9.0),(2.95,.435,-1.305,1.028,152,-8.5),(3.58,.42,-1.29,1.022,156,11.5),(3.80,.415,-1.285,1.020,156,12.0),(4.04,.405,-1.27,1.010,152,-8.0),(5.1,.37,-1.22,.985,153,-5.0)]
    k=mix(K,t); a=k[:3]; z,p=math.radians(k[3]),math.radians(k[4]); return a,a+np.array([math.cos(z)*math.cos(p),math.sin(z)*math.cos(p),math.sin(p)]),21.,np.array(d_pose.skinpt('R',-.05,.01))+[0,0,.02],2.0
TURN=math.radians(60)      # the waiting army stands where this camera looks
def army(t):
    """the same army, turned about the drum so that it waits behind the rim"""
    from mathutils import Matrix
    a,b=camera(t)[:2]; c,q=math.cos(-TURN),math.sin(-TURN); o=np.array([0,-.81]); inv=lambda p: np.array([*(np.array([[c,-q],[q,c]])@(np.asarray(p)[:2]-o)+o),p[2]]); old=set(bpy.data.objects); backdrop.army(t,(inv(a),inv(b),21.,None,2.)); bpy.context.view_layer.update(); M=Matrix.Translation((0,-.81,0))@Matrix.Rotation(TURN,4,'Z')@Matrix.Translation((0,.81,0))
    for ob in set(bpy.data.objects)-old: ob.matrix_world=M@ob.matrix_world
C0=np.array(d_pose.skinpt('R',0.,0.)); NN=np.array(d_pose.DR['n']); EY=np.array([0,NN[2],-NN[1]])
def sand(t,n=15000,G=6.5):
    """sand strewn on the skin: each blow throws it up, it falls back and is thrown again; every grain keeps its own way through the whole scene"""
    r=np.random.default_rng(77); m=n*3//5; S=[np.array(greatdrum.SPOT[k]) for k in 'RL']; p=np.r_[r.normal(0,.17,(m,2)),r.uniform(-.48,.48,(n-m,2))]; p=p[np.hypot(*p.T)<.470]; n=len(p); z=np.zeros(n); s=np.minimum(.0019,r.lognormal(math.log(.00062),.50,n))
    for h in range(2):
        d=np.stack([np.linalg.norm(p-S[k],axis=1) for k in (0,1)],1); k=d.argmin(1); near=d.min(1); th=np.array([swing.HIT['R'][h],swing.HIT['L'][h]])[k]+near/9.; dt=t-th      # the wave runs outward over the skin
        force=(1.,1.45)[h]; vz=force*(.18+1.75*np.exp(-(near/.16)**2))*r.lognormal(-.25,.50,n); out=(p-np.array(S)[k])/np.maximum(near,.02)[:,None]; a=r.normal(0,.9,n); c,q=np.cos(a),np.sin(a); out=np.c_[out[:,0]*c-out[:,1]*q,out[:,0]*q+out[:,1]*c]; vh=out*(vz*r.uniform(.05,.42,n))[:,None]
        fl=2*vz/G; x=np.clip(dt,0,fl); fly=(dt>0)&(dt<fl); z=np.where(fly,vz*x-.5*G*x*x,z); q=p+vh*x[:,None]
        v2=vz*.28; f2=2*v2/G; y=np.clip(dt-fl,0,f2); hop=(dt>fl)&(dt<fl+f2); z=np.where(hop,v2*y-.5*G*y*y,z); z=np.where(dt>=fl+f2,0,z); p=q+vh*.3*y[:,None]
    on=(np.hypot(*p.T)<.485)|(z>.0); p,z,s=p[on],z[on],s[on]; P=C0+p[:,:1]*[1,0,0]+p[:,1:]*EY+(z+.0006)[:,None]*NN; r2=np.random.default_rng(5); o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); A=r2.normal(0,1,(len(P),3,3)); A=np.linalg.qr(A)[0]; V=(P[:,None]+s[:,None,None]*np.einsum('ij,njk->nik',o,A)).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('sand'); me.from_pydata(V.tolist(),[],F.tolist()); m=common.plain('sand',(.80,.64,.42),.85); me.materials.append(m); common.link(bpy.data.objects.new('sand',me))
def camblur(o,t,sh):
    """the camera's own movement during the open shutter (sh: part of a picture), without steps"""
    sc=bpy.context.scene; sc.frame_set(1); q0=None
    for k in (-1,0,1):
        a,b,ln,f,fs=camera(t+k*.5*sh/24); common.look(o,tuple(a),tuple(b)); o.rotation_mode='QUATERNION'; q=(Vector(b)-Vector(a)).to_track_quat('-Z','Y')
        if q0 is not None and q.dot(q0)<0: q.negate()
        q0=q.copy(); o.location=tuple(a); o.rotation_quaternion=q; o.data.lens=ln; fr=1+k*.5
        o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion',frame=fr); o.data.keyframe_insert('lens',frame=fr)
    for d in (o,o.data):
        for c in d.animation_data.action.fcurves if hasattr(d.animation_data.action,'fcurves') else d.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in c.keyframe_points: p.interpolation='LINEAR'
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=1.; sc.render.motion_blur_position='CENTER'; sc.frame_set(1)
def cammove(t): a,b=camera(t-.25/24),camera(t+.25/24); return float(np.linalg.norm(np.array(a[0])-b[0])+np.linalg.norm(np.array(a[1])-b[1]))*1000      # mm in half a picture
def draw(t,w,spp,out,seed,strands=1.,sh=.5):
    common.reset(); strong.FLESH=swing.flesh(t); strong.FORE=1.12; strong.SINEW=.35+.65*max(math.exp(-((t-h)/.13)**2) for h in (2.,4.)); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); face(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz'); g=ease((t-4.12)/.42); far=camera(6)[0]+np.array([0,0,-.20]); down=np.array(d_pose.skinpt('R'))+np.array([0,.06,0])
    # his eyes: on the skin of the drum, then up and past the camera
    I=drummer.build(C,stance(t),gaze=down*.45*(1-g)+far*(.55+.45*g),strands=strands,hit={S:max(swing.press(t,S),ring(t,swing.HIT[S][0],.010)+ring(t,swing.HIT[S][1],.014)) if swing.press(t,S)>0 else ring(t,swing.HIT[S][0],.010)+ring(t,swing.HIT[S][1],.014) for S in 'RL'})
    fl=sum(math.sin(t*k+p)*a for k,p,a in ((7.1,0,.5),(12.3,1,.3),(23.7,2,.2))); jolt=sum(math.exp(-4*(t-h))*math.sin(26*(t-h)) for h in (2.,4.) if t>=h); drummer.FL=(.10*fl+.30*jolt,.07*fl-.12*jolt); os.environ['LAMP']=str(190*(1+.045*fl-.12*jolt)); drummer.light(E0,E0+[-1.27,-.80,-.52]); army(t)
    sand(t)
    for h,n,s in ((0,2200,1),(1,5200,2)): [dust(t,swing.HIT[S][h],d_pose.skinpt(S,*greatdrum.SPOT[S]),n,s+k) for S,l,k in (('R',0.,0),('L',swing.LATE,10))]
    for o in bpy.context.scene.objects:      # no big white cards mirrored in his eyes
        if o.type=='LIGHT' and o.location.y<E0[1]-.5: o.visible_glossy=False
    a,b,ln,f,fs=camera(t); qf=ease((t-3.3)/1.7); only=bpy.data.collections.new('lit'); [only.objects.link(o) for o in bpy.context.scene.objects if o.name.split('.')[0] in ('sand','dust','hide','stick','grip')]; la=[common.light('AREA',15.,(1,.50,.20),(.95,.75,1.16),(0,-.85,.93),.35),common.light('AREA',22.,(1,.52,.22),(-1.35,.30,1.16),(0,-.85,.93),.30)]; [setattr(l.light_linking,'receiver_collection',only) for l in la]      # they light only sand, skin and sticks, not him; the torches behind him shine through the flying sand
    cam_=common.camera(tuple(a),tuple(b),ln,fstop=fs,focus=tuple(f)); sc=common.setup((w,round(w*9/16/2)*2),spp,.015)
    if cammove(t)>1.2: camblur(cam_,t,sh)
    if os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))      # only a part, to look at closely
    if False:      # the glint of the lamp in his eyes: seen by mirrors only
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=tuple(a+np.array([-.42,.05,.34]))); o=bpy.context.object; m=bpy.data.materials.new('glint'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.72,.42,1); e.inputs[1].default_value=30*qf; n.links.new(e.outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
    sc.cycles.seed=seed; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=64; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPO',.22)); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); common.render(); return I
tip=swing.tip
def glow(m,c,e,R):
    """a light out of focus: bright in the middle, melting into the night at its edge"""
    T=m.node_tree; n=T.nodes; n.clear(); q=n.new('ShaderNodeTexCoord'); l=n.new('ShaderNodeVectorMath'); l.operation='LENGTH'; k=n.new('ShaderNodeMapRange'); k.interpolation_type='SMOOTHSTEP'; k.inputs[1].default_value=R*.42; k.inputs[2].default_value=R; k.inputs[3].default_value=1; k.inputs[4].default_value=0
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*c,1); em.inputs[1].default_value=e; tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); L=T.links; L.new(q.outputs['Object'],l.inputs[0]); L.new(l.outputs['Value'],k.inputs[0]); L.new(k.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
def torches(t):
    """the waiting army's torches, out of focus: soft round lights of very different size and height, no row"""
    r=np.random.default_rng(41); 
    for i in range(34):
        y=r.uniform(16,60); x=(((i*.618034)%1)*2-1)*y*.80+r.normal(0,.6); R=y*(.0028+.0125*r.random()**2.2); z=1.25+y*(-.012+.075*r.random()**1.8); k=1+.16*math.sin(t*(6+5*r.random())+i*2.1)+.07*math.sin(t*17+i); e=(1.1+2.4*r.random())*k
        bpy.ops.mesh.primitive_circle_add(vertices=40,radius=R,fill_type='NGON',location=(x,y,z),rotation=(math.pi/2,0,0)); o=bpy.context.object; m=bpy.data.materials.new('torch'); m.use_nodes=True; glow(m,(1,.21+.09*r.random(),.030),e*.62,R); o.data.materials.append(m); o.visible_diffuse=o.visible_glossy=o.visible_shadow=False
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True); blur=int(os.environ.get('BLUR',18)); str_=float(os.environ.get('STRANDS',1))
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time(); t=i/24
        if os.path.exists(o): continue
        v=max(np.linalg.norm(tip(t+.25/24,S)-tip(t-.25/24,S)) for S in 'RL')/(.5/24); n=int(min(blur,max(3,math.ceil(v*.5/24/.026)))) if v>1.1 and blur>1 else 1
        if blur>1 and min(abs(t-h-.10) for h in (2.,4.))<.17: n=max(n,8)      # flying sand draws lines, not dots
        # where the stick is fast, several moments become one picture: real blur
        if n==1: draw(t,w,spp,o+'.part.png',i+500,str_); os.replace(o+'.part.png',o)
        else:
            import moments; md=os.path.join(d,'moments','%04d'%(i+1000)); os.makedirs(md,exist_ok=True)      # each moment is kept; moments.py joins them without steps
            for k in range(n):
                p=os.path.join(md,'%03d.png'%k)
                if not os.path.exists(p): draw(t+(k/(n-1)-.5)*.8*.5/24,w,max(24,spp*2//n),p+'.part.png',i*10+k,str_,.4/n); os.replace(p+'.part.png',p)
            moments.join(md,o)
        print('PICTURE',i,'speed',round(v,1),'camera mm',round(cammove(t),1),'moments',n,'seconds',round(time.time()-t0),flush=True)
