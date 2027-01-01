"""Scene 1 of The Drum, version B: only the skin of the great drum from very near, fists, sticks, sand; no face.   python scene1near.py first last width samples folder [step]
Movement and beat of swing.py: blows at 2.0 s (48) and 4.0 s (96, right a hair before left). Nearness, light and grain after tools/film/opening2/shot1.py, but from his right side, lower, both sticks."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import scene1side as B
import bpy, math, time, copy, numpy as np
from mathutils import Vector, Matrix
import common, men, d_pose, drummer, swing, day, greatdrum, strong, backdrop
ease,mix,ring=B.ease,B.mix,B.ring; backdrop.CALM,backdrop.WIDE,backdrop.TORN=.80,1.75,True
E=lambda k,d: float(os.environ.get(k,d))
MID=np.array(d_pose.skinpt('R',0,0)); TILT=math.radians(swing.TILT); UP=np.array(d_pose.DR['n']); FW=np.array([0,math.cos(TILT),-math.sin(TILT)])      # the skin's own axes: x to his left, FW towards him, UP
on=lambda x,y,z: MID+np.array([x,0,0])+FW*y+UP*z
# time, place, aim (skin axes), lens: it creeps on over the skin and falls to it with the second blow
KEYS=[(-1,-.620,-.235,.098, .03,.020,.090, 30),(1.25,-.598,-.228,.095, .03,.020,.092, 30),(1.62,-.590,-.225,.094, .03,.020,.150, 30),(1.84,-.586,-.223,.093, .03,.020,.155, 30),(2.03,-.580,-.221,.090, .03,.020,.078, 30),(3.0,-.545,-.208,.086, .03,.018,.082, 30),(3.25,-.537,-.206,.085, .03,.017,.084, 30),(3.62,-.524,-.201,.083, .03,.016,.142, 30),(3.84,-.515,-.198,.082, .03,.016,.146, 30),(4.05,-.500,-.192,.074, .02,.012,.062, 30),(5.1,-.440,-.170,.060, .02,.005,.070, 30)]
from scipy.interpolate import CubicHermiteSpline as _CH
_U=[(1.0,.870,.12),(1.2,.915,.40),(1.4,1.10,1.60),(1.6,1.47,1.95)]; _W=np.array([(-1,-1,1),(.35,.35,1)]+_U+[(1.84,1.84,1),(2.70,2.70,1)]+[(a+2,b+2,c) for a,b,c in _U]+[(3.84,3.84,1),(9,9,1)],float); _T=_CH(_W[:,0],_W[:,1],_W[:,2])
def tau(t):
    """he waits longer, then raises the sticks gently at first and faster and faster: they are out of the picture for eleven pictures only; from just before each blow on everything is as in swing.py"""
    return float(_T(t))
_right=swing.right
def _soft(t):
    """the stroke of swing.py without the small kick with which the hands left their rest"""
    w=max(ease((t-h+1.35)/.15)*(1-ease((t-h+.80)/.15)) for h in (2.,4.))
    if w<=0: return _right(t)
    q=[_right(t+d*w) for d in np.linspace(-.12,.12,13)]; g=np.hanning(15)[1:-1]; g/=g.sum(); return sum(a*o for a,(o,_) in zip(g,q)),float(sum(a*p for a,(_,p) in zip(g,q)))
swing.right=_soft
def camera(t): k=mix(KEYS,t); return on(*k[:3]),on(*k[3:6]),float(k[6]),on(-.085,.0,.02),E('STOP',5.0)
B.camera=camera
def shine():
    """grains let the light behind them through: they glitter instead of standing dark before the bright skin"""
    m=bpy.data.materials.new('dust'); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); a,b,x,e,y,o=[n.new('ShaderNode'+k) for k in ('BsdfDiffuse','BsdfTranslucent','MixShader','Emission','AddShader','OutputMaterial')]; a.inputs[0].default_value=b.inputs[0].default_value=(.95,.82,.64,1); x.inputs[0].default_value=.7; e.inputs[0].default_value=(1,.60,.30,1); e.inputs[1].default_value=.07; L=T.links
    L.new(a.outputs[0],x.inputs[1]); L.new(b.outputs[0],x.inputs[2]); L.new(x.outputs[0],y.inputs[0]); L.new(e.outputs[0],y.inputs[1]); L.new(y.outputs[0],o.inputs[0]); return m
def sand(t,n=26000,G=6.0):
    """sand strewn on the skin: each blow throws it up, it falls back, hops, lies, and is thrown again; every grain keeps its own way through the whole scene"""
    r=np.random.default_rng(77); S=np.array([greatdrum.SPOT[k] for k in 'RL']); m=n*3//4; p=np.r_[S[r.integers(0,2,m)]+r.normal(0,.085,(m,2)),r.uniform(-.48,.48,(n-m,2))]; p=p[np.hypot(*p.T)<.470]; n=len(p); z=np.zeros(n); s=np.minimum(.0014,r.lognormal(math.log(E('GRAIN',.00036)),.55,n)); shown=r.random(n)<.35; flew=np.zeros(n,bool)
    for h in range(2):
        d=np.stack([np.linalg.norm(p-S[k],axis=1) for k in (0,1)],1); k=d.argmin(1); near=d.min(1); th=np.array([swing.HIT['R'][h],swing.HIT['L'][h]])[k]+near/9.; dt=t-th
        vz=(1.,1.5)[h]*(.10+1.75*np.exp(-(near/.12)**2))*r.lognormal(-.35,.55,n); out=(p-S[k])/np.maximum(near,.02)[:,None]; a=r.normal(0,.8,n); c,q=np.cos(a),np.sin(a); out=np.c_[out[:,0]*c-out[:,1]*q,out[:,0]*q+out[:,1]*c]; vh=out*(vz*r.uniform(.05,.40,n))[:,None]
        fl=2*vz/G; x=np.clip(dt,0,fl); z=np.where((dt>0)&(dt<fl),vz*x-.5*G*x*x,z); q=p+vh*x[:,None]; v2=vz*.25; f2=2*v2/G; y=np.clip(dt-fl,0,f2); hop=(dt>fl)&(dt<fl+f2); z=np.where(hop,v2*y-.5*G*y*y,z); z=np.where(dt>=fl+f2,0,z); p=q+vh*.3*y[:,None]
    # before each blow the skin hums with the far drum of the waiting army: the grains tremble, a few begin to dance
    q=max(ease((t-T0)/.75)*min(1,max(0,(T1-t)/.05)) for T0,T1 in ((1.05,1.985),(3.10,3.955)))
    if q>0:
        r=np.random.default_rng(31); w,f,u=r.uniform(6.5,10.5,n),r.random(n),(r.random(n)<.30); beat=.55+.45*math.cos(2*math.pi*t*3)**2; x=(t*w+f)%1; z=z+(z<1e-5)*u*q*beat*np.minimum(.011,r.exponential(.0032,n))*4*x*(1-x); a=r.uniform(0,6.283,n); p=p+(.00035*q*np.sin(2*np.pi*t*w+a))[:,None]*np.c_[np.cos(a),np.sin(a)]
    P=np.array([on(0,0,0)])+p[:,:1]*[1,0,0]+p[:,1:]*FW+(z+.0004)[:,None]*UP; P=P[(np.hypot(*p.T)<.485)|(z>0)]; s=s[(np.hypot(*p.T)<.485)|(z>0)]
    o=np.random.default_rng(5).normal(size=(len(P),6,3)); o/=np.linalg.norm(o,axis=2)[...,None]; base=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]); V=(P[:,None]+s[:,None,None]*(base+.35*o)).reshape(-1,3); T=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    me=bpy.data.meshes.new('sand'); me.from_pydata(V.tolist(),[],(np.arange(len(P))[:,None,None]*6+T).reshape(-1,3).tolist()); me.materials.append(shine()); common.link(bpy.data.objects.new('sand',me)).visible_shadow=False
def veil(t,n=5200):
    """the second, great blow throws a veil of fine sand against the lens: it shoots up, then floats nearer and nearer, until the cut to the next scene"""
    d=t-4.02
    if d<=0: return
    r=np.random.default_rng(91); a,b,ln,_,_=camera(5.0); f=(b-a)/np.linalg.norm(b-a); q=np.cross(f,[0,0,1.]); q/=np.linalg.norm(q); u=np.cross(q,f); z=.045+.42*r.random(n)**1.25; x,y=r.uniform(-1.15,1.15,n)*z*18/ln,r.uniform(-.75,1.25,n)*z*18/ln*9/16; G=a+f*z[:,None]+q*x[:,None]+u*y[:,None]
    k=np.array([greatdrum.SPOT[s] for s in 'RL'])[r.integers(0,2,n)]+r.normal(0,.05,(n,2)); S0=MID+k[:,:1]*[1,0,0]+k[:,1:]*FW; c=r.uniform(2.6,6.,n); w=(1-np.exp(-c*d))/(1-np.exp(-c*.98)); P=S0+(G-S0)*w[:,None]; P+=np.c_[.006*np.sin(2.1*t+x*40),.006*np.sin(1.7*t+y*50),-.05*(d*d-.96)*r.uniform(.3,1.5,n)]*np.minimum(1,d/.4)
    h=(P-MID)@UP; ok=(h>.001)&(((P-camera(t)[0])@f)>.02); P=P[ok]; s=np.minimum(.0011,r.lognormal(math.log(.00036),.5,n)); fewer=(z<.24)&(r.random(n)<.38); s=np.where(fewer,s*max(.02,ease((t-4.84)/.11)),s)[ok]; o=np.random.default_rng(6).normal(size=(len(P),6,3)); o/=np.linalg.norm(o,axis=2)[...,None]; base=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]); V=(P[:,None]+s[:,None,None]*(base+.35*o)).reshape(-1,3); T=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    me=bpy.data.meshes.new('veil'); me.from_pydata(V.tolist(),[],(np.arange(len(P))[:,None,None]*6+T).reshape(-1,3).tolist()); m=shine(); e=[q for q in m.node_tree.nodes if q.type=='EMISSION'][0]; e.inputs[1].default_value=E('VEIL',.20); e.inputs[0].default_value=(1,.50,.20,1); me.materials.append(m); common.link(bpy.data.objects.new('veil',me)).visible_shadow=False
def draw(t,w,spp,out,seed,strands=.4,sh=.5):
    common.reset(); strong.ARM=1.0; strong.FLESH=swing.flesh(t); strong.FORE=.84; strong.SINEW=max(math.exp(-((t-h)/.13)**2) for h in (2.,4.)); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['waist']=os.path.join(_h,'waist1one.npz')
    drummer.build(C,B.stance(tau(t)),strands=strands,hit={S:max(swing.press(t,S),0)+B.ring(t,swing.HIT[S][0],.011)+B.ring(t,swing.HIT[S][1],.015) for S in 'RL'}); drummer.night(); old=set(bpy.data.objects); a,b,ln,f,fs=camera(t)
    R=Matrix.Translation(Vector(MID))@Matrix.Rotation(math.radians(E('ARMY',-80)),4,'Z')@Matrix.Translation(-Vector(MID)); inv=R.inverted(); backdrop.army(t,(np.array(inv@Vector(a)),)); bpy.context.view_layer.update(); new=set(bpy.data.objects)-old
    for o in new: o.matrix_world=R@o.matrix_world
    sand(t); veil(t); fl=sum(math.sin(t*k+p)*q for k,p,q in ((7.1,0,.5),(12.3,1,.3),(23.7,2,.2)))
    common.light('AREA',E('KEY',17.)*(1+.04*fl),(1,.56,.27),tuple(on(.90,.02,.20)),tuple(on(0,0,0)),.10)      # a torch beyond the drum: it grazes the skin and shines through the sand
    common.light('AREA',E('SKY',9.),(.38,.56,1),tuple(on(-.2,-1.3,1.1)),tuple(on(0,0,0)),1.2); common.light('AREA',E('NEAR',2.),(1,.66,.40),tuple(on(-.8,-.75,.45)),tuple(on(-.1,0,0)),.3)
    c_=common.camera(tuple(a),tuple(b),ln,fstop=fs,focus=tuple(f)); c_.data.clip_start=.005; sc=common.setup((w,round(w*9/16/2)*2),spp,.012)
    if B.cammove(t)>1.2: B.camblur(c_,t,sh)
    if os.environ.get('PART'): r=sc.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['PART'].split(','))
    sc.cycles.seed=seed; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=64; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=E('EXPO',.6); sc.cycles_curves.shape='RIBBONS'; sc.render.filepath=os.path.abspath(out); common.render()
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True); blur=int(E('BLUR',16))
    sys.modules['scene1near']=sys.modules['__main__']; import near_count; SEEN=near_count.seen
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time(); t=i/24
        if os.path.exists(o): continue
        v=max(np.linalg.norm(swing.tip(tau(t+.25/24),S)-swing.tip(tau(t-.25/24),S)) for S in 'RL')/(.5/24); n=int(min(blur,max(3,math.ceil(v*.5/24/.014)))) if v>.45 and blur>1 else 1
        if blur>1 and (min(abs(t-h-.10) for h in (2.,4.))<.17 or t>4.2): n=max(n,8)
        if blur>8 and min(abs(t-h-.05) for h in (2.,4.))<.07: n=max(n,16)      # the first moments of the sand: fast, so many
        elif n>3 and not any(x for u in (-.4,0,.4) for x in SEEN(t+u/24).values()): n=3      # hands and sticks are out of the picture: only the camera moves
        # flying sand draws lines, not dots
        if n==1: draw(t,w,spp,o+'.part.png',i+500); os.replace(o+'.part.png',o)
        else:
            import moments; md=os.path.join(d,'moments','%04d'%(i+1000)); os.makedirs(md,exist_ok=True)
            for k in range(n):
                p=os.path.join(md,'%03d.png'%k)
                c={48:2.0+.2*.5/24*2,95:swing.HIT['R'][1]+.2/24}.get(i,t)      # at the blow the shutter opens with the stick in the skin: it stands solid
                if not os.path.exists(p): draw(c+(k/(n-1)-.5)*.8*.5/24,w,max(16,spp*2//n),p+'.part.png',i*10+k,sh=.4/n); os.replace(p+'.part.png',p)
            moments.join(md,o)
        print('PICTURE',i,'speed',round(v,1),'camera mm',round(B.cammove(t),1),'moments',n,'seconds',round(time.time()-t0),flush=True)
