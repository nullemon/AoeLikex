"""Scene 7 of "The Drum": 0:29 to 0:30.833, low warm morning sun.    python scene7.py first last width samples folder [step]
Pictures 684..751 of the film (12 more before and after 696..739). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
The daylight sister of scene 1 B (scene1side.py): the camera lies at the rim of the one great drum, beside the drummer. One sees his forearms, fists and sticks, never his face. They rise out of the picture and come down at 30.0 s (picture 720):
both sticks fall on the one skin, the right a hair before the left; the sand on the skin leaps into the light. Behind the rim, out of focus: tall grass, spears, the front row as soft shapes."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Matrix
import common, men, d_pose, drummer
import day, grip, strong, ranks, swing, greatdrum, meadow
from skin import NT
d_pose.take=grip.take
from scene1 import ease, ring
T0=30.; SUN=np.array([-.76,-.58,.30]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(1.0,.80,.55),top=(.10,.27,.68),sky=1.25,fill=.60,dist=150,flat=True,mist=60,**{'from':6})
strong.ARM,strong.FORE=1.15,1.12      # the forearms of scene 1 B
swing.AHEAD=swing.BEHIND=.004; swing.HIT={'R':(swing.H1,swing.H2-swing.AHEAD),'L':(swing.H1,swing.H2+swing.BEHIND)}      # the right a tenth of a picture before the beat, the left as much after it: at 720 both stand in the skin
def own(t): return t-T0+swing.H2      # his second, great blow in swing.py
# there the sticks left their rest with a kick (from 2 to 64 mm in one picture): here they start softly
_S=swing._S[2]; swing._S[2]=(*_S[:3],swing._sp([(-1.12,0,.008,.052,-6),(-1.06,.002,.009,.056,-5),(-.98,.015,.018,.092,2),(-.89,.035,.038,.190,16),(-.80,.062,.090,.400,42),(-.69,.083,.190,.715,82)]+swing._UP[3:]))
def mix(t,K): a=np.array(K,float); from scipy.interpolate import PchipInterpolator as PI; return PI(a[:,0],a[:,1:],axis=0)(min(a[-1,0],max(a[0,0],t)))
def camera(t):
    """at the rim, a hand above the skin: place, way it looks (degrees: 90 = away from us behind him, 180 = to his right), up or down. It looks up a little after the rising sticks and falls back with the blow"""
    k=mix(t-T0,[(-1.5,.690,-1.045,1.045,172,-5.0),(-1.05,.680,-1.040,1.042,172,-5.0),(-.42,.668,-1.032,1.036,173,6.0),(-.20,.664,-1.030,1.034,173.5,6.5),(.0,.656,-1.026,1.024,172.6,-3.5),(.14,.652,-1.024,1.030,172.6,-2.2),(.55,.644,-1.019,1.024,172.4,-2.6),(1.3,.628,-1.010,1.016,172,-3.4)]); z,p=math.radians(k[3]),math.radians(k[4]); a=k[:3]; return a,a+np.array([math.cos(z)*math.cos(p),math.sin(z)*math.cos(p),math.sin(p)]),25.
EYE=np.array([.66,-1.03]); LOOK=math.radians(170)      # fixed: grass and army are counted from here, never from the moving camera
def polar(x,y): d=np.hypot(x-EYE[0],y-EYE[1]); a=np.arctan2(y-EYE[1],x-EYE[0])-LOOK; return d,np.abs((a+np.pi)%(2*np.pi)-np.pi)
def GRASS(x,y):
    """all round, trodden down where he and the drum stand"""
    d=np.minimum(np.hypot(x,y+.80),np.hypot(x,y-.10)); q,a=polar(x,y); d=d+1.1*(meadow.ground.rough(x,y,.9,60,2)-.5); return (d>.72)*(q<26)*(a<math.radians(52)),np.clip((d-.55)/2.1,.02,1.)*(.62+.80*meadow.ground.rough(x,y,2.6,70,2))
def army(t):
    """the front rows, far enough to be soft shapes only, up to the thighs in the grass; behind and between them a wood of spears that never stands quite still"""
    ranks.FILE=os.path.join(common.TMP,'ranks.blend')
    if not os.path.exists(ranks.FILE): raise SystemExit('first: python ranks.py')
    with bpy.data.libraries.load(ranks.FILE) as (a,b): b.collections=sorted(x for x in a.collections if x.startswith('man'))
    import gun; cols=list(b.collections); wood=gun.wood(); iron=gun.iron('speariron',.25,(.32,.32,.33)); sp=[ranks.spear(L,wood,iron) for L in (2.5,2.8,3.1,3.5)]; [bpy.data.objects.remove(o) for s in sp for o in s[2]]; r=np.random.default_rng(31); last=-1
    for c in cols:
        for o in c.objects:
            for m in o.data.materials:
                if m and not m.get('air'): meadow.Air(SUN,CFG).veil([m]); m['air']=1
    meadow.Air(SUN,CFG).veil([wood,iron])
    for i,c in enumerate(cols):      # as dark shapes their low turbans looked like caps: here each has a full, round one, wound a little aslant
        T=[o for o in c.objects if o.type=='MESH' and any(m and m.name.startswith('turbanc') for m in o.data.materials)]
        if not T: continue
        P=np.concatenate([np.array([o.matrix_world@Vector(q) for q in o.bound_box]) for o in T]); lo,hi=P.min(0),P.max(0); me=bpy.data.meshes.new('wound'); import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1.)
        for v in bm.verts: a_=math.atan2(v.co.y,v.co.x); k=1+.035*math.sin(9*v.co.z+1.3*math.sin(a_+i)); v.co=Vector((v.co.x*.116*k,v.co.y*.132*k,v.co.z*(.118 if v.co.z>0 else .085)+.012*v.co.x*(1 if i%2 else -1)))+Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2+.008,lo[2]+.058))
        bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(next(m for m in T[0].data.materials if m)); c.objects.link(bpy.data.objects.new('wound',me))
    def put(x,y,yaw,sc,li,tilt,ph,k=None):
        sway=.008*math.sin(t*1.5+ph); M=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(sway,4,'Y')@Matrix.Rotation(.010*math.sin(t*1.1+2*ph),4,'X')@Matrix.Scale(sc,4)
        if k is not None: o=common.link(bpy.data.objects.new('stand',None)); o.instance_type='COLLECTION'; o.instance_collection=cols[k]; o.matrix_world=M
        g=Vector(cols[k or 0]['grip'][:]); T=M@Matrix.Translation(g)@Matrix.Rotation(tilt[0]+1.6*sway,4,'Y')@Matrix.Rotation(tilt[1]+.010*math.sin(t*1.9+ph*3),4,'X')@Matrix.Translation((0,0,-ranks.GRIPZ+.02))
        for d in sp[li][:2]: q=common.link(bpy.data.objects.new('spear',d)); q.matrix_world=T
    for j,d in enumerate((8.6,9.9,11.5,13.6,16.)):
        a=-math.radians(47)+r.uniform(0,.05)
        while a<math.radians(47):
            q=d+r.normal(0,.35)+.9*math.sin(a*3.1+j); x,y=EYE[0]+q*math.cos(LOOK+a),EYE[1]+q*math.sin(LOOK+a); k=int(r.integers(0,len(cols))); k=(k+1)%len(cols) if k==last else k; last=k
            put(x,y,LOOK+a-math.pi/2+math.radians(r.uniform(-32,32)),r.uniform(.90,1.09),int(r.integers(0,4)),r.normal(0,.05,2),r.uniform(0,6.28),k); a+=r.uniform(.56,.92)/d
    for i in range(520): a=math.radians(r.uniform(-47,47)); d=r.uniform(11,42); put(EYE[0]+d*math.cos(LOOK+a),EYE[1]+d*math.sin(LOOK+a),0.,r.uniform(.95,1.1),int(r.integers(0,4)),r.normal(0,.06,2),r.uniform(0,6.28))
C0=np.array(d_pose.skinpt('R',0.,0.)); NN=np.array(d_pose.DR['n']); EY=np.array([0,NN[2],-NN[1]])
def sand(t,n=42000,G=6.5):
    """sand strewn on the skin (after scene1side.py): each blow throws it up, it falls back; every grain keeps its own way through the whole scene"""
    t=own(t); r=np.random.default_rng(77); m=n*3//5; S=[np.array(greatdrum.SPOT[k]) for k in 'RL']; p=np.r_[r.normal(0,.17,(m,2)),r.uniform(-.48,.48,(n-m,2))]; p=p[np.hypot(*p.T)<.470]; n=len(p); z=np.zeros(n); s=np.minimum(.0019,r.lognormal(math.log(.00068),.50,n))
    for h in range(2):
        d=np.stack([np.linalg.norm(p-S[k],axis=1) for k in (0,1)],1); k=d.argmin(1); near=d.min(1); th=np.array([swing.HIT['R'][h],swing.HIT['L'][h]])[k]+near/9.; dt=t-th      # the wave runs outward over the skin
        force=(1.,1.95)[h]; vz=force*(.18+1.75*np.exp(-(near/.16)**2))*r.lognormal(-.25,.50,n); out=(p-np.array(S)[k])/np.maximum(near,.02)[:,None]; a=r.normal(0,.9,n); c,q=np.cos(a),np.sin(a); out=np.c_[out[:,0]*c-out[:,1]*q,out[:,0]*q+out[:,1]*c]; vh=out*(vz*r.uniform(.05,.42,n))[:,None]
        fl=2*vz/G; x=np.clip(dt,0,fl); fly=(dt>0)&(dt<fl); z=np.where(fly,vz*x-.5*G*x*x,z); q=p+vh*x[:,None]
        v2=vz*.28; f2=2*v2/G; y=np.clip(dt-fl,0,f2); hop=(dt>fl)&(dt<fl+f2); z=np.where(hop,v2*y-.5*G*y*y,z); z=np.where(dt>=fl+f2,0,z); p=q+vh*.3*y[:,None]
    on=(np.hypot(*p.T)<.485)|(z>.0); p,z,s=p[on],z[on],s[on]; P=C0+p[:,:1]*[1,0,0]+p[:,1:]*EY+(z+.0006)[:,None]*NN; o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); A=np.linalg.qr(np.random.default_rng(5).normal(0,1,(len(s),3,3)))[0]; V=(P[:,None]+s[:,None,None]*np.einsum('ij,njk->nik',o,A)).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('sand'); me.from_pydata(V.tolist(),[],F.tolist()); m=NT(bpy.data.materials.new('sand')); m.out(m.add('ShaderNodeMixShader',{0:.45,1:m.add('ShaderNodeBsdfDiffuse',{0:(.80,.64,.42)}),2:m.add('ShaderNodeBsdfTranslucent',{0:(.90,.70,.42)})})); me.materials.append(m.m); common.link(bpy.data.objects.new('sand',me))
def dent(t,S):
    """how deep the blow of this stick pushes the skin in: as far as the stick presses it, then it swings by itself"""
    p=swing.press(own(t),S); r=ring(own(t),swing.HIT[S][1],.014); return max(p,r) if p>0 else r
def draw(t,w,spp,out,seed,strands=1.):
    o=own(t); common.reset(); strong.FLESH=swing.flesh(o); strong.SINEW=.35+.65*math.exp(-((o-4.)/.13)**2); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz'); a,b,ln=camera(t)
    drummer.build(C,swing.stance(o),gaze=tuple(d_pose.skinpt('R')),strands=strands,hit={S:dent(t,S) for S in 'RL'}); day.wet(1.,.22)
    if strands: day.drops(2600)
    day.morning(t,SUN,CFG,float(os.environ.get('SONNE',13.)),(1,.72,.42),False); army(t); meadow.grass(t,SUN,CFG,GRASS,seed=7,box=(-26,6,-14,20),dens=6.5,tall=.80); sand(t)
    for S,s in (('R',1),('L',2)): day.leap(t,T0+swing.HIT[S][1]-swing.H2,S,20000,s,1.6,greatdrum.SPOT[S])
    L=common.light('AREA',float(os.environ.get('FILL',9.)),(1,.86,.70),(1.1,-2.3,1.9),(0.,-.55,1.05),1.3); L.visible_glossy=False      # the bright ground before the drum throws light back on hands and skin
    day.finish(a,b,ln,1.5,np.array(d_pose.skinpt('R',-.03,.06))+[0,0,.03],w,spp,out,seed,float(os.environ.get('EXPO',-.15)),'AgX - Medium High Contrast')
def speed(t):
    v=max(float(np.linalg.norm(swing.tip(own(t)+.25/24,S)-swing.tip(own(t)-.25/24,S)))/(.5/24) for S in 'RL'); return max(v,3.8) if -.02<t-T0<.26 else v      # flying sand draws lines, not dots
def when(i):
    """when the shutter opens (pictures later) and how long: at the blow it opens with both sticks in the skin, so they stand solid; while they fall it is short, or the stick is only a breath"""
    return {717:(0,.30),718:(0,.22),719:(0,.20),720:(.20,.20),721:(.10,.36)}.get(i,(0.,.5))
if __name__=='__main__': day.film(draw,speed,12,.5,.5,.016,when)
