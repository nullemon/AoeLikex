"""The shadow theatre: a cloth, a lamp behind it, leather puppets between.  python stage.py first last width samples folder [step]   (30 pictures a second; env FIG=folder with the puppets' png)
The lamp is a real light, the leather lets its colours through, the cloth glows: nearer to the lamp a puppet grows and blurs, as in the real theatre."""
import sys,os,math,time,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]
import bpy, numpy as np
from mathutils import Vector
FIG=os.path.abspath(os.environ.get('FIG','.')); FPS=30
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def kf(t,K):
    if t<=K[0][0]: return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: return x+(y-x)*ease((t-a)/(b-a))
    return K[-1][1]
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,k,**i):
        x=s.t.nodes.new(k)
        for a,b in i.items(): s.put(x,a,b)
        return x
    def put(s,x,a,b):
        q=x.inputs[int(a[1:]) if a[0]=='_' and a[1:].isdigit() else a.replace('_',' ')]
        if hasattr(b,'is_output'): s.t.links.new(b,q)
        else: q.default_value=b
def link(o): bpy.context.scene.collection.objects.link(o); return o
def grid(name,nx,ny,f,mat):
    V=[tuple(f(i/nx,j/ny)) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); uv=me.uv_layers.new(); 
    for p in me.polygons:
        for li,vi in zip(p.loop_indices,p.vertices): uv.data[li].uv=((vi%(nx+1))/nx,(vi//(nx+1))/ny)
    me.materials.append(mat); me.shade_smooth(); return link(bpy.data.objects.new(name,me))
def cloth_mat():
    N=NT('cloth'); tc=N.n('ShaderNodeTexCoord').outputs['UV']; w=[]
    for d in ('X','Y'):
        x=N.n('ShaderNodeTexWave',Vector=tc,Scale=150. if d=='X' else 95.,Distortion=1.2,Detail=2.,Detail_Scale=3.); x.bands_direction=d; w.append(x.outputs[1])
    a=N.n('ShaderNodeMath',_0=w[0],_1=w[1]); a.operation='ADD'; no=N.n('ShaderNodeTexNoise',Vector=tc,Scale=5.,Detail=8.,Roughness=.6); r=N.n('ShaderNodeMapRange',Value=no.outputs[0]); r.inputs[3].default_value=.72; r.inputs[4].default_value=1.05
    r2=N.n('ShaderNodeMapRange',Value=a.outputs[0]); r2.inputs[1].default_value=0.; r2.inputs[2].default_value=2.; r2.inputs[3].default_value=.80; r2.inputs[4].default_value=1.; mu=N.n('ShaderNodeMath',_0=r.outputs[0],_1=r2.outputs[0]); mu.operation='MULTIPLY'
    c=N.n('ShaderNodeVectorMath'); c.operation='SCALE'; c.inputs[0].default_value=(.93,.84,.70); N.put(c,'Scale',mu.outputs[0]); t=N.n('ShaderNodeBsdfTranslucent',Color=c.outputs[0]); d=N.n('ShaderNodeBsdfDiffuse',Color=c.outputs[0]); m=N.n('ShaderNodeMixShader',Fac=.22); N.t.links.new(t.outputs[0],m.inputs[1]); N.t.links.new(d.outputs[0],m.inputs[2]); tp=N.n('ShaderNodeBsdfTransparent',Color=(1,.86,.68,1)); m2=N.n('ShaderNodeMixShader',Fac=.0); N.t.links.new(m.outputs[0],m2.inputs[1]); N.t.links.new(tp.outputs[0],m2.inputs[2]); N.t.links.new(m2.outputs[0],N.n('ShaderNodeOutputMaterial').inputs[0]); return N.m
_mats={}
def leather(name):
    """what is not leather lets all light through; the leather lets its dye through"""
    if name in _mats: return _mats[name]
    im=bpy.data.images.load(next(p for p in (os.path.join(FIG,name+e) for e in ('.webp','.png')) if os.path.exists(p)),check_existing=True); _mats[name]=(_let(name,im),im.size[0],im.size[1]); return _mats[name]
def _let(name,im,veil=1.):
    N=NT(name); i=N.n('ShaderNodeTexImage'); i.image=im; i.extension='CLIP'; i.interpolation='Cubic'; mx=N.n('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=0; al=N.n('ShaderNodeMath',_0=i.outputs[1],_1=veil); al.operation='MULTIPLY'; N.t.links.new(al.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(1,1,1,1); N.t.links.new(i.outputs[0],mx.inputs[7]); tr=N.n('ShaderNodeBsdfTransparent',Color=mx.outputs[2]); N.t.links.new(tr.outputs[0],N.n('ShaderNodeOutputMaterial').inputs[0]); return N.m
M=.262            # metres on the cloth for one unit of the game's world
def piece(img,x0,y0,x1,y1,o,k,par,dy=0.):
    """one cut of leather; o: the picture point that becomes its turning point; k: metres per picture point"""
    m,_,_=leather(img); me=bpy.data.meshes.new(img); q=[(x0,y1),(x1,y1),(x1,y0),(x0,y0)]; me.from_pydata([((x-o[0])*k,0,-(y-o[1])*k) for x,y in q],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for l,c in zip(uv.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    me.materials.append(m); ob=link(bpy.data.objects.new(img,me)); ob.parent=par; ob.location.y=dy; return ob
def prop(img,x,z,y=.03,width=1.,flip=False,tilt=0.,hang=False):
    """a cut without joints, standing at x,z (hang=True: x,z is the middle of its upper edge)"""
    _,w,h=leather(img); e=link(bpy.data.objects.new('e',None)); e.location=(x,y,z); e.scale.x=-1 if flip else 1; e.rotation_euler=(0,tilt,0); return piece(img,0,0,w,h,(w/2,0 if hang else h*.952),width/w,e)
import walk, tempfile
from PIL import Image as PI, ImageDraw as PD
_im={}; FAR=walk.FAR; TMPD=tempfile.mkdtemp(prefix='shadow'); _n=[0]
def _pic(name,q):
    """a piece of leather; what lies on the far side is a shade darker"""
    if (name,q) not in _im:
        m=PI.open(os.path.join(FIG,f'{name}_{q}.webp')).convert('RGBA')
        if FAR(q): v=np.array(m).astype('f4'); v[...,:3]*=.60; m=PI.fromarray(v.astype('u1'),'RGBA')
        _im[name,q]=m
    return _im[name,q]
def pose(name,move,phase,shoot=None):
    """places of all pieces. phase: rounds of the walk, or for 'attack' the number of the picture (0..). shoot: the same for the archers on the elephant"""
    j=walk.kind(FIG,name.split('_')[0]); n=len(next(iter(j['moves'][move].values()))); loop=n==24; P=walk.stand(j,move,phase if loop else phase/max(1,n-1),loop)
    if shoot is not None:
        m=len(j['moves']['attack']['tower']); Q=walk.stand(j,'attack',shoot/(m-1),False); (x0,z0,a0,_),(x1,z1,a1,_)=Q['tower'],P['tower']; d=a1-a0; c,s=math.cos(d),math.sin(d)
        for q in P:
            if q[:2] in('a_','b_'): x,z,a,k=Q[q]; P[q]=(x1+c*(x-x0)-s*(z-z0),z1+s*(x-x0)+c*(z-z0),a+d,k)
    if name.startswith('elephant'):      # the trunk swings from its root to its tip, always a little later further down
        w=2*math.pi*(phase if loop else phase/6); turn=0.; old=None
        for i,q in enumerate(('n0','n1','n3','n5')):
            x,z,a,k=P[q]
            if old: (ox,oz),(nx,nz),d=old; c,s=math.cos(d),math.sin(d); X,Z=nx+c*(x-ox)-s*(z-oz),nz+s*(x-ox)+c*(z-oz)
            else: X,Z=x,z
            turn+=(.05,.10,.17,.20)[i]*math.sin(w-.75*i)+(0,.02,.05,.08)[i]*math.sin(2*w-i); old=((x,z),(X,Z),turn); P[q]=(X,Z,a+turn,k)
    return j,P
def _bow(j,P,pre,at,off):
    """ends of the bow, and the hand if it holds the string"""
    r=np.array(j['strings']['attack'][pre]); i=min(len(r)-1,max(0,int(at))); k=min(len(r)-1,i+1); T=r[i]+(r[k]-r[i])*(at-i); q=P[pre+'handn']; held=j['drawn']['attack'][min(len(r)-1,int(at+.35))]>0 and at<2.65 and pre!='b_'      # the man at the back waits for his turn
    if off is not None: (x0,z0,_,_),(x1,z1,a1,_)=off,P['tower']; d=a1-off[2]; c,s=math.cos(d),math.sin(d); T=np.array([[x1+c*(x-x0)-s*(z-z0),z1+s*(x-x0)+c*(z-z0)] for x,z in T])
    return T,(q[0]+.05,q[1]) if held else None
def compose(name,move,phase,shoot=None,res=430):
    """the whole puppet as one picture: what is near covers what is far. -> picture, its corner (left, top) in units, points per unit"""
    j,P=pose(name,move,phase,shoot); f=res/j['ppu']; L=[]; lo=np.array([1e9,1e9]); hi=-lo
    for q in j['order']:
        x,z,a,s=P[q]; I=j['pieces'][q]; s,R=walk.axis(q,a,s); r0=I['ang']; U=np.array([[math.cos(r0),-math.sin(r0)],[math.sin(r0),math.cos(r0)]]); M=R@U@np.diag([s,1.])@U.T; fl=np.diag([1.,-1.]); M=fl@M@fl*f; w,h=_pic(name,q).size; at=np.array(I['at']); c=(np.array([[0,0],[w,0],[0,h],[w,h]])-at)@M.T+np.array([x*res,-z*res]); lo=np.minimum(lo,c.min(0)); hi=np.maximum(hi,c.max(0)+(res*.42 if q.endswith('handf') and (move=='attack' or shoot is not None) else 0)); L.append((q,M,at,np.array([x*res,-z*res]),c))
    lo=np.floor(lo)-60; W_,H_=(np.ceil(hi-lo)+60).astype(int); C=PI.new('RGBA',(int(W_),int(H_)),(0,0,0,0)); g=PD.Draw(C); shots={}
    if (move=='attack' and 'strings' in j and name.startswith('archer')): shots['']=(phase,None)
    if shoot is not None: m=len(j['moves']['attack']['tower']); t0=walk.stand(j,'attack',shoot/(m-1),False)['tower']; shots={'a_':(shoot,t0),'b_':(shoot,t0)}
    for q,M,at,o,c in L:
        if q=='r_ann':      # the reins, from the bit to the hand that leads the horse
            x,z,a,_=P['head']; c_,s_=math.cos(a),math.sin(a); u,v=.199,-.249; b=np.array([x+c_*u-s_*v,z+s_*u+c_*v]); h=np.array(P['r_handf'][:2]); m_=(b+h)/2+np.array([0,-.10]); C_=[tuple((((1-t)**2*h+2*t*(1-t)*m_+t*t*b)*np.array([1,-1])*res-lo)) for t in np.linspace(0,1,16)]; g.line(C_,fill=(16,11,9,255),width=max(4,round(res*.024)),joint='curve'); g.line(C_,fill=(170,40,26,255),width=max(2,round(res*.011)),joint='curve')
        for pre,(k,t0) in shots.items():
            if q==pre+'armn':      # string and arrow lie behind the near arm
                T,hand=_bow(j,P,pre,k,t0); T=[(x*res-lo[0],-z*res-lo[1]) for x,z in T]; lw=max(2,round(res*.011))
                if hand:
                    h_=np.array([hand[0]*res-lo[0],-hand[1]*res-lo[1]]); g.line([T[0],tuple(h_),T[1]],fill=(20,14,10,255),width=lw); b=P[pre+'handf']; d=np.array([b[0]*res-lo[0],-b[1]*res-lo[1]])-h_; d/=np.linalg.norm(d)+1e-6; e=h_+d*res*.86; n=np.array([-d[1],d[0]])
                    g.line([tuple(h_),tuple(e)],fill=(70,34,16,255),width=max(3,round(res*.016))); g.polygon([tuple(e+d*res*.09),tuple(e+n*res*.024),tuple(e-n*res*.024)],fill=(16,11,9,255)); g.polygon([tuple(h_+d*res*.02),tuple(h_+d*res*.05+n*res*.028),tuple(h_+d*res*.16+n*res*.028),tuple(h_+d*res*.19),tuple(h_+d*res*.16-n*res*.028),tuple(h_+d*res*.05-n*res*.028)],fill=(200,48,32,255))
                else: g.line([T[0],T[1]],fill=(20,14,10,255),width=lw)
        a,b=np.floor(c.min(0)-lo)-2,np.ceil(c.max(0)-lo)+2; Mi=np.linalg.inv(M); off=at-Mi@(o-lo-a); C.alpha_composite(_pic(name,q).transform((int(b[0]-a[0]),int(b[1]-a[1])),PI.AFFINE,(Mi[0,0],Mi[0,1],off[0],Mi[1,0],Mi[1,1],off[1]),PI.BICUBIC),(int(max(0,a[0])),int(max(0,a[1]))))
        if q=='r_handn':      # the fist closes round the spear
            x,z=P[q][:2]; e=np.array([x*res-lo[0],-z*res-lo[1]])+np.array([0,.02*res]); r_=.050*res; g.ellipse([e[0]-r_*1.05,e[1]-r_*.85,e[0]+r_*1.05,e[1]+r_*.85],fill=(244,186,92,255),outline=(16,11,9,255),width=max(2,round(res*.012))); [g.line([e[0]-r_*.15,e[1]+r_*y_,e[0]+r_*.85,e[1]+r_*y_],fill=(16,11,9,255),width=max(1,round(res*.007))) for y_ in(-.35,0,.35)]
    return C,lo/res,res,P
def figure(name,x,z,y=.03,move='walk',phase=0.,size=1.,flip=False,shoot=None,res=430,stick=.10,lean=0.,veil=1.):
    """a jointed puppet; x,z: the ground under its middle. A thin stick leads it from below, seen as a soft shadow (stick: how far behind). veil: 0..1, how much of the light it takes"""
    if LAMP: z=LAMP[2]+(z-LAMP[2])*(1-y/LAMP[1])/(1-.012/LAMP[1])      # further from the cloth a shadow falls lower: hung a little higher, all soles stand on the same line
    C,lo,res,P=compose(name,move,phase,shoot,res); _n[0]+=1; key='fig%d'%_n[0]; f=os.path.join(TMPD,key+'.png'); C.save(f,compress_level=1); im=bpy.data.images.load(f); im.pack(); os.remove(f); _mats[key]=(_let(key,im,veil),C.width,C.height); k=M*size/res
    e=link(bpy.data.objects.new('e',None)); e.location=(x,y,z); e.scale.x=-1 if flip else 1; e.rotation_euler=(0,lean,0); piece(key,0,0,C.width,C.height,(-lo[0]*res,-lo[1]*res),k,e)
    if stick:
        b=P.get('trunk') or P['torso']; m=bpy.data.materials.get('stick') or bpy.data.materials.new('stick'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); s=t.nodes.new('ShaderNodeBsdfTransparent'); s.inputs[0].default_value=(.10,.06,.04,1); t.links.new(s.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
        u=(b[0] if 'torso' in P and 'trunk' not in P else .1)*M*size; h=(1.0 if 'trunk' in P else .75)*M*size; q=.0042; v=.045*math.sin(phase*6.283+1)*size; me=bpy.data.meshes.new('st'); me.from_pydata([(u-q,0,h),(u+q,0,h),(u-.10*size+v+q,0,-.40),(u-.10*size+v-q,0,-.40)],[],[(0,1,2,3)]); me.materials.append(m); o=link(bpy.data.objects.new('st',me)); o.parent=e; o.location.y=stick
    return e
def round_(name,move='walk',size=1.):
    """metres on the cloth that a puppet covers in one round without its feet sliding"""
    return walk.kind(FIG,name.split('_')[0])['go'][move]*M*size
def bow_at(name,x,z,move,phase,size,pre='',shoot=2.):
    """from where, and in which direction, an arrow leaves the bow: x, z, angle"""
    j,P=pose(name,move,phase,shoot if pre else None); h,b=P[pre+'handn'],P[pre+'handf']; return x+b[0]*M*size,z+b[1]*M*size,math.atan2(b[1]-h[1],b[0]-h[0])
CW,CH=3.6,1.72      # the cloth
def stage(sway=0.,cloth=True):
    c=cloth and grid('cloth',150,72,lambda u,v: ((u-.5)*CW,.010*math.sin(u*19+sway)*(1-.6*v)*.6+.006*math.sin(u*41+v*5-sway*1.4),v*CH),cloth_mat())
    N=NT('border'); tc=N.n('ShaderNodeTexCoord').outputs['UV']; N2=N.n('ShaderNodeBsdfTranslucent',Color=(.34,.020,.012,1)); d=N.n('ShaderNodeBsdfDiffuse',Color=(.30,.03,.02,1)); m=N.n('ShaderNodeMixShader',Fac=.5); N.t.links.new(N2.outputs[0],m.inputs[1]); N.t.links.new(d.outputs[0],m.inputs[2]); N.t.links.new(m.outputs[0],N.n('ShaderNodeOutputMaterial').inputs[0])
    for a,b,e,f in ((-CW/2-.4,CW/2+.4,CH-.02,CH+.5),(-CW/2-.5,-CW/2+.03,-.1,CH),(CW/2-.03,CW/2+.5,-.1,CH)): grid('border',60,20,lambda u,v,a=a,b=b,e=e,f=f:(a+(b-a)*u,-.02+.012*math.sin(u*50*(b-a)),e+(f-e)*v),N.m)
    K=NT('dark'); K.t.links.new(K.n('ShaderNodeBsdfDiffuse',Color=(.02,.013,.009,1)).outputs[0],K.n('ShaderNodeOutputMaterial').inputs[0]); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.05,-.17),scale=(6,.30,.36)); bpy.context.object.data.materials.append(K.m); return c
def torn(c0,op,sway=0.,seed=5):
    """the cloth when it is torn from the middle outwards: two halves that fly aside; op: 0..1"""
    rng=np.random.default_rng(seed); hh=np.interp(np.linspace(0,1,121),np.linspace(0,1,25),rng.uniform(-.055,.055,25))+rng.uniform(-.008,.008,121); m=cloth_mat(); edge=lambda v:c0+hh[int(round(v*120))]
    def gap(v): x=(op*1.25-abs(v-.50)*.55)/.62; return .95*ease(x)*(1-.25*abs(v-.5))
    def f(s): 
        def g(u,v):
            e=edge(v); far=(-CW/2 if s<0 else CW/2); x=e+(far-e)*u; d=abs(x-e); G=gap(v); q=math.exp(-d/.55); return (x+s*G*q*(1-.25*q)+0*far, .010*math.sin(u*19+sway)-G*(.42*math.exp(-d/.20)+.10*math.sin(d*21+v*6+sway)*math.exp(-d/.5)), v*CH+G*.05*math.sin(d*9+v*9)*q)
        return g
    out=[grid('half',170,120,f(s),m) for s in (-1,1)]
    cu=bpy.data.curves.new('threads','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0011; 
    for i in range(230):
        s=-1 if i%2 else 1; v=rng.random(); G=gap(v)
        if G<.01: continue
        p=np.array(f(s)(0.,round(v*120)/120)); L=rng.uniform(.02,.11); sp=cu.splines.new('POLY'); sp.points.add(5); a=rng.uniform(-.8,.8); [setattr(sp.points[q],'co',(p[0]-s*L*t*math.cos(a),p[1]-.3*L*t+.01*math.sin(t*5+i),p[2]+L*t*math.sin(a)-.35*L*t*t,1)) for q,t in enumerate(np.linspace(0,1,6))]
    cu.materials.append(m); link(bpy.data.objects.new('threads',cu)); return out
LAMP=[]
def lamp(x,y,z,e,r=.028):
    LAMP[:]=(x,y,z)
    l=bpy.data.lights.new('lamp','POINT'); l.energy=e; l.color=(1,.43,.12); l.shadow_soft_size=r; o=link(bpy.data.objects.new('lamp',l)); o.location=(x,y,z); o.visible_camera=False; return o
def setup(w,spp,seed):
    LAMP.clear()
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.seed=seed; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=64; sc.cycles.diffuse_bounces=2; sc.render.resolution_x=w; sc.render.resolution_y=round(w*9/16/2)*2; sc.view_settings.view_transform='Filmic'; sc.view_settings.look='Very High Contrast'; sc.view_settings.exposure=.55; wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.004,.005,.009,1); th=int(os.environ.get('HERO_THREADS',0))
    if th: sc.render.threads_mode='FIXED'; sc.render.threads=th
    d=os.environ.get('CARD')
    if d: p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type=d; p.get_devices(); [setattr(x,'use',True) for x in p.devices]; sc.cycles.device='GPU'
    return sc
def camera(loc,at,lens):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=link(bpy.data.objects.new('c',c)); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
