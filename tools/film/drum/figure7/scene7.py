"""Scene 7 of "The Drum": 0:29 to 0:30.833, a low sun behind the army.    python scene7.py first last width samples folder [step]
Pictures 684..751 of the film (12 more before and after 696..739). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
The daylight sister of scene 1 B (scene1side.py): the camera lies at the rim of the one great drum, beside the drummer. One sees his forearms, fists and sticks, never his face. The sticks rise, hang at the upper edge of the picture and come down at 30.0 s (picture 720):
both sticks fall on the one skin, the right a hair before the left; the sand on the skin leaps into the light. Behind the rim, out of focus: tall grass, spears, the front row as soft shapes."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Matrix, Quaternion
import common, men, d_pose, drummer
import day, grip, strong, ranks, swing, greatdrum, meadow
from skin import NT
d_pose.take=grip.take
from scene1 import ease, ring
E=lambda k,d: float(os.environ.get(k,d))
BEAR=(E('BEAR',191.),E('HIGH',15.)); _a,_e=(math.radians(x) for x in BEAR); SUN=np.array([math.cos(_a)*math.cos(_e),math.sin(_a)*math.cos(_e),math.sin(_e)])      # behind the army at the upper left, as low as in scene 9: everything is lit from behind
T0=30.; CFG=dict(haze=(1.0,.69,.34),top=(.15,.37,.74),sky=E('SKY',.72),fill=.8,dist=150,flat=True,mist=E('MIST',95),**{'from':6})
strong.ARM,strong.FORE=1.,.84      # the natural forearms of scene1near.py
swing.AHEAD=swing.BEHIND=.004; swing.HIT={'R':(swing.H1,swing.H2-swing.AHEAD),'L':(swing.H1,swing.H2+swing.BEHIND)}      # the right a tenth of a picture before the beat, the left as much after it: at 720 both stand in the skin
def own(t): return t-T0+swing.H2      # his second, great blow in swing.py
# lower than there, so that the sticks' heads stay in the picture and hang at its upper edge before the blow; and they leave their rest softly, not with a kick
_S=swing._S[2]; swing._S[2]=(*_S[:3],swing._sp([(-1.12,0,.008,.052,-6),(-1.06,.002,.009,.056,-5),(-.98,.010,.013,.078,0),(-.89,.022,.026,.130,10),(-.80,.034,.045,.190,22),(-.69,.042,.066,.240,34),(-.55,.044,.080,.268,41),(-.40,.044,.088,.282,45),(-.25,.044,.096,.294,49),(-.16,.044,.100,.300,52),(-.112,.040,.088,.286,52),(-.072,.028,.050,.200,41),(-.036,.012,.008,.085,18),(0,0,0,0,-17)]))
_O=swing._S[3]; swing._S[3]=(*_O[:3],swing._sp([(0,0,0,0,-17),(.012,0,0,-.003,-17),(.040,0,.002,.006,0),(.095,.003,.008,.036,26),(.18,.010,.018,.082,38),(.31,.015,.026,.104,31),(.46,.016,.027,.098,17),(.62,.013,.022,.080,4),(.80,.007,.014,.062,-7),(1.15,0,.006,.045,-13),(2.2,0,.006,.045,-13)]))      # after the rebound the sticks sink in one calm arc; they fell, stopped at 731 and rose again
_L=swing.left
def left(t):
    """the near stick hangs lower than the far one: both heads stay in the picture, one behind the other"""
    o,ph=_L(t); w=ease((t-2.85)/.35)*(1-ease((t-4.0)/.01)) if t<4.05 else 0.; q=max(0.,ph+17)/69; return o*np.array([1,1,1-.34*w]),ph-20*w*min(1.,q)
swing.left=left
_A=swing.arm; _G=dict(grip._load()); _B=dict(np.load(os.environ.get('SLANT') or os.path.join(_h,'grip7.npz'))); _U=[0.]
grip._load=lambda: {k:(1-_U[0])*_G[k]+_U[0]*_B[k] for k in _G if k in _B}
def arm(t,S):
    """at the blow the wrist was bent like a goose's neck. From 716 to 729 the stick lies slanting across the palm (grip7.npz, made with grip.py and thumb_solve.py), the fist rolls a little round it and the elbow moves, until forearm and back of the hand are nearly one line. The stick's way is the same"""
    c=_A(t,S); f=(t-swing.H2)*24; w=ease((f+5.)/4.5)*(1-ease((f-1.)/9.)); _U[0]=w
    if w>0:
        s=1 if S=='L' else -1; d=c['dir'].normalized(); p=Vector(c['palm']); p.rotate(Quaternion(d,math.radians(-s*ROLL*w))); b=Vector((s*.2,-.05,1.42)); e=(Vector(c['elbow'])-b).normalized(); g=Vector((s*math.sin(math.radians(OUT)),BACK,-math.cos(math.radians(OUT)))).normalized(); c['palm'],c['elbow']=p,b+10*e.lerp(g,w)
    r=ease((f-10.3)/REST['n'])      # from 731 he holds the sticks a little higher and the hands a little inwards, away from his hips: at rest the wrist is straight too
    if r>0:
        s=1 if S=='L' else -1; z=Quaternion((0,0,1),math.radians(s*REST['yaw']*r)); _U[0]=max(w,REST['grip']*ease((f-10.3)/REST['ng'])); b=Vector((s*.2,-.05,1.42)); e=(Vector(c['elbow'])-b).normalized(); o=math.radians(REST['out']); c['dir']=z@Vector(c['dir']).normalized(); c['palm']=z@Vector(c['palm']); c['tip']=np.array(c['tip'])+np.array([s*REST['x'],-REST['y'],REST['z']])*r; c['elbow']=b+10*e.lerp(Vector((s*math.sin(o),.1,-math.cos(o))).normalized(),r)
    return c
REST=dict(n=11.,ng=5.,yaw=11.,x=.03,y=0.,z=.055,out=62.,grip=1.)
ROLL,OUT,BACK=(float(os.environ.get(k,d)) for k,d in (('FIST',20),('ELBOW',45),('ELBACK',.1))); swing.arm=arm
def mix(t,K): a=np.array(K,float); from scipy.interpolate import PchipInterpolator as PI; return PI(a[:,0],a[:,1:],axis=0)(min(a[-1,0],max(a[0,0],t)))
def camera(t):
    """at the rim, a hand above the skin: place, way it looks (degrees: 90 = away from us behind him, 180 = to his right), up or down. It looks up a little after the rising sticks and falls back with the blow"""
    k=mix(t-T0,[(-1.5,.875,-1.085,1.080,176.2,-6.4),(-1.05,.868,-1.082,1.078,176.2,-6.4),(-.52,.856,-1.078,1.074,176.3,2.6),(-.20,.850,-1.075,1.070,176.4,3.2),(-.10,.848,-1.074,1.067,176.4,1.8),(.02,.845,-1.072,1.072,177.3,-6.8),(.14,.842,-1.070,1.076,177.5,-6.8),(.55,.834,-1.066,1.070,177.3,-6.6),(1.3,.820,-1.060,1.060,177.,-6.6)]); z,p=math.radians(k[3]),math.radians(k[4]); a=k[:3]; return a,a+np.array([math.cos(z)*math.cos(p),math.sin(z)*math.cos(p),math.sin(p)]),25.
EYE=np.array([.85,-1.07]); LOOK=math.radians(176)      # fixed: grass and army are counted from here, never from the moving camera
def polar(x,y): d=np.hypot(x-EYE[0],y-EYE[1]); a=np.arctan2(y-EYE[1],x-EYE[0])-LOOK; return d,np.abs((a+np.pi)%(2*np.pi)-np.pi)
def GRASS(x,y):
    """all round, trodden down where he and the drum stand"""
    d=np.minimum(np.hypot(x,y+.80),np.hypot(x,y-.10)); q,a=polar(x,y); d=d+1.1*(meadow.ground.rough(x,y,.9,60,2)-.5); return (d>.72)*(q<26)*(a<math.radians(52)),np.clip((d-.55)/2.1,.02,1.)*(.62+.80*meadow.ground.rough(x,y,2.6,70,2))
WHITE,RED,SAFFRON=(.66,.61,.52),(.42,.035,.022),(.78,.30,.030); DRESS=[(WHITE,RED,RED),(WHITE,SAFFRON,RED),((.36,.045,.03),WHITE,WHITE),(WHITE,WHITE,SAFFRON),((.62,.27,.05),RED,WHITE),((.13,.16,.24),SAFFRON,SAFFRON)]      # coat, turban, sash
def dye(c):
    """thin cloth: the sun behind shines through it"""
    N=NT(bpy.data.materials.new('dye')); N.out(N.add('ShaderNodeMixShader',{0:.38,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9}),2:N.add('ShaderNodeBsdfTranslucent',{0:c})})); return N.m
def wound(i):
    """a full, round turban of many turns, wound a little aslant: as a dark shape the low one of ranks.py looked like a cap. Its middle is 0,0,0"""
    import bmesh; me=bpy.data.meshes.new('wound'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=56,v_segments=36,radius=1.); s=1 if i%2 else -1
    for v in bm.verts:
        a=math.atan2(v.co.y,v.co.x); k=1+.045*abs(math.sin(4.5*v.co.z+.9*s*v.co.x+.5*math.sin(a+i))); w=(1-abs(v.co.z)**3.2)**.42/max(1e-4,math.sqrt(max(1e-8,1-v.co.z**2))) if abs(v.co.z)<.999 else 1.; v.co=Vector((v.co.x*.143*k*w,v.co.y*.155*k*w,v.co.z*(.128 if v.co.z>0 else .080)+.030*v.co.x*s))
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(None); return me
def army(t):
    """the army as soft shapes, some nearer, most farther, in loose groups with gaps, up to the thighs in the grass; behind them a thin wood of spears that never stands quite still"""
    ranks.FILE=os.path.join(common.TMP,'ranks.blend')
    if not os.path.exists(ranks.FILE): raise SystemExit('first: python ranks.py')
    with bpy.data.libraries.load(ranks.FILE) as (a,b): b.collections=sorted(x for x in a.collections if x.startswith('man'))
    import gun; men_=list(b.collections); wood=gun.wood(); iron=gun.iron('speariron',.25,(.32,.32,.33)); sp=[ranks.spear(L,wood,iron) for L in (2.5,2.8,3.1,3.5)]; [bpy.data.objects.remove(o) for q in sp for o in q[2]]; air=meadow.Air(SUN,CFG); cloth={c:dye(c) for d in DRESS for c in d}; old=[]
    for c in men_:
        for o in c.objects: old+=[m for m in o.data.materials if m and m not in old and not m.name.startswith(('coat','msash','turbanc'))]
    air.veil(old+list(cloth.values())+[wood,iron]); cols=[]
    for i,c in enumerate(men_):      # each of the six men in three dresses
        W=wound(i); T=[o for o in c.objects if o.type=='MESH' and any(m and m.name.startswith('turbanc') for m in o.data.materials)]; P=np.concatenate([np.array([o.matrix_world@Vector(q) for q in o.bound_box]) for o in T]); lo,hi=P.min(0),P.max(0)
        for h in range(3):
            d=DRESS[(i+2*h+(h==2))%6]; n=bpy.data.collections.new('dressed'); cols.append((n,c['grip'][:]))
            for o in c.objects:
                if o in T: continue
                q=o.copy(); n.objects.link(q)
                for g in q.material_slots:
                    k=g.material.name if g.material else ''; u=d[0] if k.startswith('coat') else d[2] if k.startswith('msash') else None
                    if u: g.link='OBJECT'; g.material=cloth[u]
            q=bpy.data.objects.new('wound',W); n.objects.link(q); q.location=((lo[0]+hi[0])/2,(lo[1]+hi[1])/2+.010,lo[2]+.038); q.material_slots[0].link='OBJECT'; q.material_slots[0].material=cloth[d[1]]
    r=np.random.default_rng(int(E('SEED',31)))
    def put(x,y,yaw,sc,li,tilt,ph,k=None):
        sway=.008*math.sin(t*1.5+ph); M=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(sway,4,'Y')@Matrix.Rotation(.010*math.sin(t*1.1+2*ph),4,'X')@Matrix.Scale(sc,4)
        if k is not None: o=common.link(bpy.data.objects.new('stand',None)); o.instance_type='COLLECTION'; o.instance_collection=cols[k][0]; o.matrix_world=M@Matrix.Diagonal((.85,.92,1.,1.))      # the arms held forward and the thick coats made them broad lumps
        T=M@Matrix.Translation(Vector(cols[k or 0][1]))@Matrix.Rotation(tilt[0]+1.6*sway,4,'Y')@Matrix.Rotation(tilt[1]+.010*math.sin(t*1.9+ph*3),4,'X')@Matrix.Translation((0,0,-ranks.GRIPZ+.02))
        for d in sp[li][:2]: q=common.link(bpy.data.objects.new('spear',d)); q.matrix_world=T
    at=lambda d,a: (EYE[0]+d*math.cos(LOOK+a),EYE[1]+d*math.sin(LOOK+a)); got=[]; last=-1
    for lo,hi,n in ((7.6,9.5,5),(10.5,14.,10),(15.,21.,16),(22.,32.,26)):
        for _ in range(4000):
            if n==0: break
            d=r.uniform(lo,hi); a=math.radians(r.uniform(-45,40)); x,y=at(d,a)
            if min([abs(a-b)*min(d,e) for e,b in got if abs(e-d)<4.5],default=9)<(.62 if r.random()<.35 else .95): continue      # loose: seldom shoulder to shoulder
            got.append((d,a)); n-=1; k=int(r.integers(0,len(cols))); k=(k+7)%len(cols) if k//3==last//3 else k; last=k
            put(x,y,LOOK+a-math.pi/2+math.radians(r.uniform(-58,58)),r.uniform(.92,1.08),int(r.integers(0,4)),r.normal(0,.075,2),r.uniform(0,6.28),k)
    for i in range(170): a=math.radians(r.uniform(-47,47)); d=r.uniform(20,48); put(*at(d,a),0.,r.uniform(.95,1.1),int(r.integers(0,4)),r.normal(0,.075,2),r.uniform(0,6.28))
C0=np.array(d_pose.skinpt('R',0.,0.)); NN=np.array(d_pose.DR['n']); EY=np.array([0,NN[2],-NN[1]])
def gold():
    """grains in the air, the sun behind them: each is a little window for its light"""
    m=bpy.data.materials.get('goldsand')
    if m: return m
    N=NT(bpy.data.materials.new('goldsand')); N.m.name='goldsand'; N.out(N.add('ShaderNodeAddShader',{0:N.add('ShaderNodeBsdfTranslucent',{0:(1.,.78,.34)}),1:N.add('ShaderNodeEmission',{0:(1.,.64,.16),1:E('GOLD',.62)})})); return N.m
def sand(t,n=42000,G=6.5):
    """sand strewn on the skin (after scene1side.py): each blow throws it up, it falls back; every grain keeps its own way through the whole scene"""
    t=own(t); r=np.random.default_rng(77); m=n*3//5; S=[np.array(greatdrum.SPOT[k]) for k in 'RL']; p=np.r_[r.normal(0,.17,(m,2)),r.uniform(-.48,.48,(n-m,2))]; p=p[np.hypot(*p.T)<.470]; n=len(p); z=np.zeros(n); s=np.minimum(.0019,r.lognormal(math.log(.00068),.50,n))
    for h in range(2):
        d=np.stack([np.linalg.norm(p-S[k],axis=1) for k in (0,1)],1); k=d.argmin(1); near=d.min(1); th=np.array([swing.HIT['R'][h],swing.HIT['L'][h]])[k]+near/9.; dt=t-th      # the wave runs outward over the skin
        force=(1.,1.95)[h]; vz=force*(.18+1.75*np.exp(-(near/.16)**2))*r.lognormal(-.25,.50,n); out=(p-np.array(S)[k])/np.maximum(near,.02)[:,None]; a=r.normal(0,.9,n); c,q=np.cos(a),np.sin(a); out=np.c_[out[:,0]*c-out[:,1]*q,out[:,0]*q+out[:,1]*c]; vh=out*(vz*r.uniform(.05,.42,n))[:,None]
        fl=2*vz/G; x=np.clip(dt,0,fl); fly=(dt>0)&(dt<fl); z=np.where(fly,vz*x-.5*G*x*x,z); q=p+vh*x[:,None]
        v2=vz*.28; f2=2*v2/G; y=np.clip(dt-fl,0,f2); hop=(dt>fl)&(dt<fl+f2); z=np.where(hop,v2*y-.5*G*y*y,z); z=np.where(dt>=fl+f2,0,z); p=q+vh*.3*y[:,None]
    on=(np.hypot(*p.T)<.485)|(z>.0); p,z,s=p[on],z[on],s[on]; P=C0+p[:,:1]*[1,0,0]+p[:,1:]*EY+(z+.0006)[:,None]*NN; o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); A=np.linalg.qr(np.random.default_rng(5).normal(0,1,(len(s),3,3)))[0]; V=(P[:,None]+s[:,None,None]*np.einsum('ij,njk->nik',o,A)).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('sand'); me.from_pydata(V.tolist(),[],F.tolist()); m=NT(bpy.data.materials.new('sand')); m.out(m.add('ShaderNodeMixShader',{0:.72,1:m.add('ShaderNodeBsdfDiffuse',{0:(.80,.64,.42)}),2:m.add('ShaderNodeBsdfTranslucent',{0:(1.,.74,.38)})})); me.materials.append(m.m); me.materials.append(gold()); me.polygons.foreach_set('material_index',np.repeat((z>.012).astype('i4'),4)); common.link(bpy.data.objects.new('sand',me))
def dent(t,S):
    """how deep the blow of this stick pushes the skin in: as far as the stick presses it, then it swings by itself"""
    p=swing.press(own(t),S); r=ring(own(t),swing.HIT[S][1],.014); return max(p,r) if p>0 else r
def draw(t,w,spp,out,seed,strands=1.):
    o=own(t); common.reset(); strong.FLESH=swing.flesh(o); strong.SINEW=.35+.65*math.exp(-((o-4.)/.13)**2); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz'); a,b,ln=camera(t)
    drummer.build(C,swing.stance(o),gaze=tuple(d_pose.skinpt('R')),strands=strands,hit={S:dent(t,S) for S in 'RL'}); day.wet(1.,.22)
    if strands: day.drops(2600)
    day.morning(t,SUN,CFG,E('SONNE',21.),(1,.72,.38),False); army(t); meadow.grass(t,SUN,CFG,GRASS,seed=7,box=(-26,6,-14,20),dens=6.5,tall=.80); sand(t)
    for S,s in (('R',1),('L',2)): day.leap(t,T0+swing.HIT[S][1]-swing.H2,S,8000,s,1.6,greatdrum.SPOT[S])
    for q in bpy.data.objects:
        if q.type=='MESH' and q.name.split('.')[0]=='dust' and len(q.data.vertices)>4:      # the finest dust melts into the air within half a second, or it lies on hand and sticks like a crust
            q.data.materials[0]=gold(); V=np.zeros(len(q.data.vertices)*3); q.data.vertices.foreach_get('co',V); V=V.reshape(-1,4,3); m=V.mean(1,keepdims=True); q.data.vertices.foreach_set('co',(m+(V-m)*(1-.80*ease((t-T0-.10)/.50))).ravel()); q.data.update()
    L=common.light('AREA',E('FILL',9.),(1,.86,.70),(1.1,-2.3,1.9),(0.,-.55,1.05),1.3); L.visible_glossy=False      # the bright ground before the drum throws light back on hands and skin
    day.finish(a,b,ln,1.5,np.array(d_pose.skinpt('R',-.03,.06))+[0,0,.03],w,spp,out,seed,E('EXPO',-.25),'AgX - Medium High Contrast')
def speed(t):
    v=max(float(np.linalg.norm(swing.tip(own(t)+.25/24,S)-swing.tip(own(t)-.25/24,S)))/(.5/24) for S in 'RL'); return max(v,3.8) if -.02<t-T0<.95 else v      # flying sand draws lines, not dots
def when(i):
    """when the shutter opens (pictures later) and how long: at the blow it opens with both sticks in the skin, so they stand solid; while they fall it is short, or the stick is only a breath"""
    return {717:(0,.30),718:(0,.22),719:(0,.20),720:(.20,.20),721:(.10,.36)}.get(i,(0.,.5))
if __name__=='__main__': day.film(draw,speed,12,.5,.5,.016,when)
