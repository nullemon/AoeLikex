"""Scene 9 of "The Drum" once more, moved by recorded people (motion capture, see HOW-MOCAP.md). Place, light, camera, clothes, colours and figures are those of scene9.py; only the men are new.
    python scene9m.py bake                    once, only after a change here: takes the recordings (CMU) and writes scene9m_men.npz
    python scene9m.py cast [name ...]         once: the clothes of all men (act_*.npz in HERO_TMP; own folder, not that of scene9.py!)
    python scene9m.py first last width samples folder [step]
    python scene9m.py clay file.jpg [first last step]
The young rider runs through the gap, catches a cut on his shield, steps in and cuts: it lands on the other's shield, who stumbles back. Two throw down their arms, turn and run. Every edge ends on a shield."""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import scene9 as S, math, numpy as np
from scene9 import *
import mocap
from mocap import Fighter, Blow
HEADS=os.path.join(HERE,'scene9m_heads.npz'); FILE=os.path.join(HERE,'scene9m_men.npz'); B0,B1=35.15,40.60
TP=37.0       # the other's cut on the young rider's shield (the camera's push is there: scene9.TC)
TH=37.80      # his cut on the other's shield
def run(t,end,n,x0,x1,cyc,sp=1.,m=False):
    """a run made longer: the same take again one pair of steps earlier, until 'end'"""
    o=[(t,n,x0,sp,m,.16)]; x=x0
    while t+(x1-x)/sp<end: t+=(x1-x)/sp; x=x1-cyc; o.append((t,n,x,sp,m,.16))
    return o
def flee(t,m=False,sp=1.): return [(t,'77_10',2.80,1.45*sp,m,.24),(t+.70/sp,'143_03',1.10,1.0*sp,m,.22)]+[(t+.70/sp+.80/sp,'09_01',.66 ,1.35*sp,m,.16),(t+.70/sp+1.12/sp,'09_01',.35,1.35*sp,not m,.16)]
def wayt(*k): return [(t,*(U*a+V*b)) for t,a,b in k]
def men_():
    L=S._L
    if L: return L
    if os.path.exists(FILE) and not os.environ.get('LIVE'): L.update(mocap.baked(FILE,look_())); return L
    sh=lambda *k: dict(shield=list(k))
    L['rider9']=Fighter('rider9',run(35.15,36.78,'09_01',.10,1.04,.745,1.08)+[(36.78,'16_57',.05,1.05,True,.16),(37.06,'02_08',3.50,1.25,False,.28)],wayt((35.15,-6.75,0),(36.0,-3.75,0),(36.95,-.74,0),(37.3,-.70,0),(37.8,-.58,0),(38.4,-.25,.0),(39.2,.40,-.02),(40.0,.85,-.05),(40.6,1.05,-.05)),[(35.2,ON),(36.9,ON)]+[(t,ON,28) for t in (37.4,38.,38.6,39.2,39.8,40.5)],None,sword=True,wood=[(35.1,-.16,-.22,1),(40.6,-.16,-.22,1)],tip=[(36,0,0),(37.2,10,0),(37.8,52,0),(38.2,28,0),(40.6,25,0)],free=(.25,1),shield=[(35.1,.15,-.34,1.14),(36.6,.13,-.36,1.18),(36.96,.08,-.50,1.40),(37.14,.10,-.44,1.38),(37.5,.24,-.30,1.16),(38.3,.22,-.32,1.14),(40.6,.20,-.34,1.18)],turn=[(35.1,.35,-1,.05),(36.6,.25,-1,.10),(36.96,.0,-1,.42),(37.14,.05,-1,.40),(37.5,.55,-1,.05),(40.6,.45,-1,.06)])
    L['rider9'].gaze=.97; L['E1']=Fighter('E1',[(35.15,'76_04',.95,1.,True),(36.38,'02_08',1.145,1.28,False,.30),(37.16,'76_04',1.22,1.1,True,.34),(37.80,'76_11',.42,1.22,False,.16),(39.02,'76_03',1.62,1.,True,.34)],wayt((35.15,.72,.02),(36.6,.66,.02),(37.0,.60,.02),(37.75,.84,.02),(38.3,1.55,-.02),(39.0,2.45,-.10),(40.6,3.15,-.12)),[(35.2,OFF),(36.3,OFF),(36.7,OFF,22),(37.0,OFF,22),(37.5,OFF,0),(37.8,OFF),(39.1,OFF+6),(40.5,OFF)],None,sword=True,wood=[(35.1,-.12,-.32,1),(40.6,-.15,-.30,1)],tip=[(36.2,15,0),(37.0,36,0),(37.4,20,0),(40.6,20,0)],free=(.30,1),shield=[(35.1,.13,-.36,1.20),(36.5,.16,-.34,1.18),(37.0,.26,-.28,1.14),(37.2,.24,-.30,1.16),(37.45,.08,-.38,1.46),(37.72,.03,-.39,1.62),(37.84,.03,-.39,1.60),(38.25,.20,-.32,1.28),(38.7,.20,-.32,1.18),(39.2,.08,-.38,1.34),(40.6,.10,-.38,1.30)],turn=[(35.1,.15,-1,.08),(36.5,.2,-1,.06),(37.0,.5,-1,.05),(37.4,.05,-1,.30),(37.8,0,-1,.40),(38.3,.35,-1,.15),(39.2,.05,-1,.25),(40.6,.1,-1,.2)],tilt=[(37.7,0),(37.98,-13),(38.35,9),(38.7,-5),(39.1,-5),(40.6,-8)],lower=[(37.7,0),(38.05,.07),(38.4,.02),(38.75,.11),(39.15,.02),(40.6,.02)])
    carry=[(35.1,-.30,-.24,1.27),(36.6,-.30,-.24,1.27),(37.6,-.30,-.20,1.20),(40.6,-.31,-.20,1.20)]; low=lambda t0,e,d=1.1,m=.95: [(35.1,-.05,-.34,1),(t0-.5,-.03,-.40,1),(t0+.35,.02,-1,m),(t0+d,.03,-1,e),(40.6,.03,-1,e*.92)]      # the spears come down as they come on, but pass over every head
    press=lambda tc,g: dict(shield=[(35.1,.16,-.35,1.14),(tc-.35,.15,-.36,1.16),(tc-.03,.11,-.39,1.20),(tc+.35,.12,-.41,1.20),(g,.13,-.39,1.19),(g+.5,.12,-.39,1.24),(40.6,.12,-.40,1.25)],turn=[(35.1,.30,-1,.06),(tc-.2,.15,-1,.06),(tc,0,-1,.05),(g,0,-1,.05),(g+.6,.12,-1,.10),(40.6,.14,-1,.10)],hand=carry)
    L['A1']=Fighter('A1',run(35.15,36.95,'35_17',.02,.98,.75,1.05)+[(36.95,'16_57',.06,1.,False,.16),(37.95,'77_14',1.55,1.2,False,.34)],wayt((35.15,-7.55,-1.20),(36.95,-2.45,-1.20),(37.6,-1.75,-1.20),(38.2,-1.52,-1.19),(39.0,-1.28,-1.22),(39.6,-.98,-1.22),(40.6,-.35,-1.20)),[(35.2,ON),(40.5,ON)],None,elbow=(-.50,.90,-.45),free=(.35,.45),wood=low(37.5,.66),**press(37.6,38.5))
    L['A2']=Fighter('A2',run(35.15,36.9,'35_17',.20,1.00,.75,1.0,True)+[(36.9,'16_57',.08,1.,False,.16),(38.02,'77_14',5.35,1.25,True,.34)],wayt((35.15,-6.1,1.27),(36.9,-1.35,1.27),(37.25,-.50,1.27),(37.8,-.12,1.27),(38.3,.04,1.46),(39.0,.42,1.74),(40.6,1.30,1.84)),[(35.2,ON),(40.5,ON)],None,elbow=(-.50,.90,-.45),free=(.25,.40),tilt=[(36.8,0),(37.25,7),(37.9,9),(38.5,0)],wood=low(37.3,.74,2.2,1.9),**press(37.25,38.3))
    L['A3']=Fighter('A3',run(35.15,37.15,'35_22',.10,1.05,.735,1.)+[(37.15,'16_08',.0,1.,False,.16),(38.25,'77_14',2.15,1.25,True,.36)],wayt((35.15,-7.2,2.45),(37.1,-1.30,2.45),(37.45,-.52,2.45),(38.2,-.25,2.50),(39.0,.08,2.78),(40.6,1.05,2.95)),[(35.2,ON),(40.5,ON)],None,elbow=(-.50,.90,-.45),free=(.30,.40),wood=low(37.5,1.0,2.2,1.7),**press(37.45,38.3))
    wait=lambda tc,d: dict(shield=[(35.1,.13,-.37,1.19),(tc-.1,.09,-.42,1.23),(tc+.3,.10,-.38,1.22),(d,.12,-.37,1.18),(d+.3,.26,-.34,1.04),(40.6,.26,-.34,1.04)],turn=[(35.1,.10,-1,.07),(tc,0,-1,.05),(d,.1,-1,.04),(d+.3,.5,-1,-.05),(40.6,.5,-1,-.05)],hand=[(35.1,-.30,-.27,1.31),(d,-.31,-.24,1.30),(d+.2,-.44,-.14,1.14),(40.6,-.44,-.14,1.14)])
    L['E2']=Fighter('E2',[(35.15,'77_03',2.1,1.,False),(37.27,'76_11',.55,1.20,True,.18)]+flee(38.02,True,1.02),wayt((35.15,.55,1.20),(37.22,.52,1.20),(37.8,.92,1.20),(38.05,1.20,1.20),(38.6,1.62,1.20),(39.1,3.2,1.25),(39.6,5.2,1.3),(40.4,8.7,1.4)),[(35.2,OFF),(38.05,OFF),(38.75,OFF-180),(40.5,OFF-180)],None,drop=38.10,elbow=(-.50,.90,-.45),fall=U,throw=U*.5-V*.6,free=(.30,.35),tilt=[(37.2,0),(37.42,-11),(37.75,8),(38.2,0)],lower=[(37.2,0),(37.5,.05),(37.9,.02)],wood=[(35.1,-.05,-.22,1),(40.6,-.12,-.14,1)],**wait(37.25,38.10))
    w5=wait(36.8,37.70); w5['shield'][-2:]=[(38.,.20,-.33,1.16),(40.6,.20,-.33,1.16)]; L['E5']=Fighter('E5',[(35.15,'76_02',3.1,1.,True)]+flee(37.42,False,1.0),wayt((35.15,2.30,-1.05),(37.4,2.35,-1.05),(38.05,2.75,-1.05),(38.6,4.4,-1.15),(39.1,6.6,-1.3),(40.6,13.,-1.9)),[(35.2,OFF),(37.45,OFF),(38.15,OFF+180),(40.5,OFF+172)],None,elbow=(-.50,.90,-.45),free=(.30,.35),wood=[(35.1,-.03,-.20,1),(40.6,-.14,-.14,1)],**w5)
    L['E3']=Fighter('E3',[(35.15,'76_02',4.9,1.05,True),(37.46,'76_11',.60,1.05,False,.20),(38.75,'76_03',4.45,1.,True,.35)],wayt((35.15,.62,2.50),(37.42,.56,2.50),(38.2,1.12,2.50),(39.0,2.10,2.56),(40.6,3.55,2.75)),[(35.2,OFF),(40.5,OFF)],None,elbow=(-.50,.90,-.45),free=(.30,.35),tilt=[(37.4,0),(37.62,-8),(38.0,5),(38.5,0)],wood=[(35.1,-.06,-.24,1),(40.6,-.04,-.18,1)],shield=[(35.1,.13,-.37,1.19),(37.4,.09,-.42,1.23),(38.,.10,-.38,1.24),(40.6,.11,-.37,1.24)],turn=[(35.1,.10,-1,.07),(37.4,0,-1,.05),(40.6,.1,-1,.1)],hand=[(35.1,-.29,-.28,1.33),(40.6,-.30,-.26,1.30)])
    L['E4']=Fighter('E4',[(35.15,'77_03',4.6,1.,True)]+flee(38.36,False,.98),wayt((35.15,1.95,2.05),(38.0,2.05,2.05),(38.35,2.2,2.05),(39.05,2.7,2.1),(39.65,4.4,2.2),(40.4,7.5,2.35)),[(35.2,OFF),(38.4,OFF),(39.12,OFF+180),(40.5,OFF+180)],None,drop=38.46,elbow=(-.50,.90,-.45),fall=U,throw=-V*.5,free=(.30,.35),wood=[(35.1,-.04,-.25,1),(40.6,-.02,-.30,1)],shield=[(35.1,.13,-.37,1.16),(38.3,.12,-.36,1.18),(39.0,.22,-.33,1.10),(40.6,.22,-.33,1.10)],turn=[(35.1,.12,-1,.05),(38.5,.15,-1,.05),(39.2,.5,-1,0),(40.6,.5,-1,0)],hand=[(35.1,-.31,-.25,1.28),(38.3,-.31,-.25,1.28),(38.6,-.38,-.14,1.16),(40.6,-.38,-.14,1.16)])
    for n,(lk,fc) in look_().items(): L[n].look,L[n].mimic=lk,fc
    R,E=L['rider9'],L['E1']; R.mend=Blow(R,E,TH); E.mend=Blow(E,R,TP,r=.63,up=.10); R.kick=[(TP,-np.r_[U,.35]*.055,.35)]; E.kick=[(TH,np.r_[U*.9,-.45]*.15,.55)]; d=np.r_[U,0]
    L['E2'].kick=[(37.25,d*.10,.5)]; L['A2'].kick=[(37.25,-d*.05,.3)]; L['E3'].kick=[(37.45,d*.07,.5)]; L['A3'].kick=[(37.45,-d*.04,.3)]
    return L
def look_():
    """where everyone looks, and his face"""
    L=S._L; H=np.load(HEADS) if os.path.exists(HEADS) else {}
    def hd(n,dz=0.):      # his face, as it was at the last baking (heads.npz); before that a place above his hips
        if n in H: a=H[n]; return lambda t: np.array([np.interp(t,a[:,0],a[:,i]) for i in (1,2,3)])+[0,0,dz]
        return lambda t: np.array([*L[n].walk.path(t),1.50-.8*max(0,L[n].walk.cr(t))+dz])
    to=lambda f,g,t0,d=.45: (lambda t: f(t)*(1-ease((t-t0)/d))+g(t)*ease((t-t0)/d)); far=lambda a,b,z=1.45: (lambda t: pt(a,b,z))
    fight=lambda t: ease((t-35.6)/.4); bl=lambda t,*c: sum(.9*math.exp(-((t-x)/.045)**2) for x in c)
    def grim(c,hit=()): return lambda t: dict(frown=.7+1.5*fight(t),slit=.22+.06*fight(t)+.5*bl(t,*hit),nose=.85*fight(t),press=.25+.75*fight(t),down=.25+.85*fight(t),blink=min(.9,bl(t,*c)),teeth=.35*bl(t-.05,*hit))
    def fear(d,c): return lambda t: dict(slit=.35*(1-ease((t-d+.3)/.3)),press=.75*(1-ease((t-d+.25)/.3)),down=1.1,frown=1.0*(1-ease((t-d+.3)/.3)),worry=.9*ease((t-d+.3)/.3),wide=.28*ease((t-d+.35)/.25),open=.30*ease((t-d+.1)/.3),blink=min(.9,bl(t,c)))
    return dict(rider9=(hd('E1',.05),grim((36.3,38.55),(37.0,37.82))),A1=(to(hd('E5'),hd('E1'),38.0),grim((36.6,38.9))),A2=(to(hd('E2'),far(9,1.2),39.3),grim((37.9,),(37.25,))),A3=(hd('E3'),grim((36.1,38.3),(37.45,))),E1=(hd('rider9'),fear(37.75,39.1)),E2=(to(hd('A2'),far(15,1.4),38.10),fear(38.0,37.7)),E3=(hd('A3'),fear(37.6,38.4)),E4=(to(hd('E2'),far(15,2.4),38.42),fear(38.4,37.2)),E5=(to(hd('rider9'),far(18,-2.),37.68),fear(37.4,36.6)))
_cam=S.camera
def camera(t):
    """that of scene 9; while the other stumbles back it draws off a little and goes with them to the right"""
    a,b,l=_cam(t); q=ease((t-37.75)/1.5); f=(b-a)*[1,1,0]; f/=np.linalg.norm(f); u=np.r_[U,0]; w=ease((t-36.75)/.55)*(1-ease((t-37.62)/.5)); return a-f*(.95*q+.45*w)+u*.42*q,b+u*(1.12*q-.20*w)-np.array([0,0,.10])*q,l
S.camera=camera; S.men_=men_; import actor; actor.LONG=('rider10',); actor.NECK=.17      # nobody kneels here; who bends far forward shows skin in his collar, not a hole
HITS=S.Grit
def grit(hits,sun,cfg,spark=False):
    """a few grains and sparks where the two cuts and the shields really meet"""
    L=men_(); sw=lambda n,t,r=.5: (lambda W: W[:3,3]+W[:3,2]*r)(L[n].spear(t)); mid=lambda n,t: (lambda M: M[:3,3]+M[:3,2]*.07)(L[n].shield_at(t))
    return HITS([(TP,sw('E1',TP,.63),22),(TH,sw('rider9',TH,.52),34)] if spark else [(TP,sw('E1',TP,.63),500),(TH,sw('rider9',TH,.52),900),(37.25,mid('A2',37.25),500),(37.45,mid('A3',37.45),300)],sun,cfg,spark)
S.Grit=grit
import dress9; dress9.put_on(S)      # wall, ground and trees: one place with scene 8
def blade():
    """the young rider's blade is polished along its edge, and a lamp that lights nothing but this blade gives it a bright line against wall and trees"""
    from skin import NT; W=next(o for o in bpy.data.objects if o.name.split('.')[0]=='swblade'); N=NT(bpy.data.materials.new('polished')); P=N.add('ShaderNodeTexCoord').outputs[3]; L=N.noise(N.scale(P,(1,.05,1)),700,3); g=N.add('ShaderNodeNewGeometry').outputs; e=N.rng(g[7],.505,.55); c=N.mix(e,(.62,.63,.65),(.92,.91,.88)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':.86,'Roughness':N.math('ADD',.20,N.math('MULTIPLY',L,.14)),'Specular IOR Level':.6})); W.data=W.data.copy(); W.data.materials.clear(); W.data.materials.append(N.m)
    col=bpy.data.collections.new('onlyblade'); col.objects.link(W)
    for p,power in (((-3.2,-1.2,4.6),170),((1.6,-5.2,3.4),90)): a=common.light('AREA',power,(1,.93,.80),p,(0.,-.2,1.6),2.6); a.light_linking.receiver_collection=col; a.visible_camera=False
SHUTTER=.28; SMEAR=.026      # the eye is open a good quarter of a picture; a sword's tip smears by less than its own breadth, so the steel and its edge are always seen
def sharper(shoot):
    key0=shoot.key
    def key(o,M0,M1,M2,blur):
        if blur and o.name.split('.')[0] in ('swblade','swgrip','disc','pommel','cross'):
            tip=lambda M: np.asarray(M)[:3,:3]@np.array([0,-.08,.75])+np.asarray(M)[:3,3]; way=np.linalg.norm(tip(M2)-tip(M0))*SHUTTER/.5; k=min(1.,SMEAR/max(way,1e-6))
            def near(M): R=np.asarray(M1,float)*(1-k)+np.asarray(M,float)*k; U_,sc,Vt=np.linalg.svd(R[:3,:3]); R=R.copy(); R[:3,:3]=U_@Vt*np.cbrt(abs(np.linalg.det(np.asarray(M1)[:3,:3]))); return R
            M0,M2=near(M0),near(M2)
        key0(o,M0,M1,M2,blur)
    shoot.key=key
def full(s,o,j,keep=.28):
    """trousers keep the fullness of the leg: the simulated cloth fell flat on some legs (5 cm instead of 12). They go with the leg as they were dressed on it, folds and all; of the simulated movement a part is kept"""
    import cloth; from scipy.spatial import cKDTree; R0=cloth.coords(o).astype(float); v=s.rig.v[:13380]; d,ix=cKDTree(v).query(R0,k=6); w=1/(d+.004)**2; w/=w.sum(1)[:,None]; W=np.zeros((len(R0),len(s.rig.names)),'f'); r=np.arange(len(R0))
    for a in range(6):
        for b in range(s.rig.idx.shape[1]): np.add.at(W,(r,s.rig.idx[ix[:,a],b]),w[:,a]*s.rig.w[ix[:,a],b])
    idx=np.argsort(-W,1)[:,:6]; ww=np.take_along_axis(W,idx,1); ww/=ww.sum(1)[:,None]
    return lambda X,G,T: s.rig.skin(R0,G,T,idx,ww)*(1-keep)+X*keep
_build=S.build
def build(strands=1.):
    """as scene 9, but lighter: the men far behind without the fine cut of cloth and skin (3 GB less); before each picture the memory of the last one is handed back"""
    import actor; men=[]; i0=actor.Actor.__init__
    def note(s,*a,**k): i0(s,*a,**k); men.append(s)
    actor.Actor.__init__=note; up=_build(strands); actor.Actor.__init__=i0; bpy.ops.outliner.orphans_purge(do_recursive=True)
    blade(); bpy.context.view_layer.update()
    for c in S.COL:
        for o in c.objects:
            for m in o.modifiers:
                if m.type=='SUBSURF': m.render_levels=0
    for a in men:      # only the two in front keep the fine cut of their clothes; 20000 points a coat are enough for the others
        if a.name in ('rider9','E1'): continue
        for o in a.o.values():
            try: ms=list(o.modifiers)
            except ReferenceError: continue
            for m in ms:
                if m.type=='SUBSURF': m.render_levels=0
    c0=actor.Actor.cloth
    def dressed(s,j,i,k):
        X=c0(s,j,i,k); f=s.__dict__.setdefault('_full',{o_[1]:full(s,*o_) for o_ in s.cl if o_[0].name.split('.')[0]=='fin_trousers'}).get(j)
        if f is None: return X
        q=move.mixed((s.z['root'][i],s.z['q'][i]),(s.z['root'][i+1],s.z['q'][i+1]),k); return f(np.asarray(X,float),*s.rig.matrices(q[0]+s.shift,q[1])).astype('f')
    actor.Actor.cloth=dressed
    for a in men: a._full={o_[1]:full(a,*o_) for o_ in a.cl if o_[0].name.split('.')[0]=='fin_trousers'}
    def up_(t,blur):
        bpy.context.scene.cycles.debug_use_compact_bvh=True; bpy.context.scene.render.motion_blur_shutter=SHUTTER      # half a GB less, the same picture
        if sys.platform.startswith('linux'): import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0)
        return up(t,blur)
    return up_
S.build=build
def heads():
    """where everybody's face is, so that the next baking can look at it"""
    np.savez_compressed(HEADS,**{n:np.array([[t,*s.motion(t).at('head',s.rig.eye)] for t in np.arange(846,974)/24],'f') for n,s in men_().items()}); print('written',HEADS)
def report():
    """feet, hands, blades, distances: numbers before pictures"""
    L=men_(); T=np.arange(848,972)/24
    for n,s in L.items():
        if not hasattr(s,'sc'): continue
        s.miss.clear(); [s.arms(t) for t in np.arange(35.3,(s.drop or 40.45),1/12)]; sk=mocap.skate(s,35.33,40.45); print(n,'foot slides mm %.1f, deepest %.1f'%sk,'hands miss mm',np.round(np.max(s.miss,0)*1000,1),'led m/s max %.1f'%s.sc.led.max(),'hips lowered %.3f'%s.sc.cut.max(),'over the end' if s.sc.over[20:-20].any() else '','' if not isinstance(s.mend,Blow) else 'blade led %.2f pushed %.2f'%s.mend.big,flush=True)
    from scipy.spatial import cKDTree; R,E=L['rider9'],L['E1']; w=[]
    for t in np.arange(36.3,40.4,1/24):      # how near a blade comes to the other man himself
        for a,b in ((R,E),(E,R)): W=a.spear(t); P=b.motion(t); X=b.rig.skin(b.rig.v[:13380:7],P.G,P.t,b.rig.idx[:13380:7],b.rig.w[:13380:7]); w.append((cKDTree(X).query(W[:3,3]+W[:3,2]*np.linspace(.1,.79,12)[:,None])[0].min(),a.name,t))
    print('blade to man, nearest:',*[(n,min((round(float(d),2),round(t,2)) for d,m,t in w if m==n)) for n in ('rider9','E1')])
    for n in ('A1','A2','A3','E1','E2','E3','E4','E5'):      # how near a spear comes to any other man, while it is held
        s=L[n]; best=(9,'',0)
        if s.sword: continue
        for t in np.arange(36.8,min(s.drop or 40.3,40.3),1/8):
            W=s.spear(t); pts=W[:3,3]+W[:3,2]*np.linspace(-1.05,1.66,40)[:,None]
            for m,q in L.items():
                if m==n or np.linalg.norm(q.walk.path(t)-s.walk.path(t))>2.6: continue
                P=q.motion(t); X=q.rig.skin(q.rig.v[:13380:9],P.G,P.t,q.rig.idx[:13380:9],q.rig.w[:13380:9]); best=min(best,(round(float(cKDTree(X).query(pts)[0].min()),2),m,round(float(t),2)))
        print('spear of',n,'nearest to',best)
    N=list(L); X={n:np.array([s.walk.path(t) for t in T]) for n,s in L.items()}
    for i,a in enumerate(N):
        for b in N[i+1:]: d=np.linalg.norm(X[a]-X[b],axis=1); k=d.argmin(); print('near:',a,b,round(d[k],2),'m at',round(T[k],2)) if d[k]<1.0 else None
if __name__=='__main__':
    k=sys.argv[1]; sys.modules['scene9']=sys.modules['__main__']
    if k=='clay': S.clay_film(sys.argv[2],*(int(x) for x in sys.argv[3:]))
    elif k=='report': report()
    elif k=='bake': os.environ['LIVE']='1'; report(); mocap.bake(FILE,men_(),846/24,973/24); heads()
    elif k=='cast':
        import cast
        for n in sys.argv[2:] or list(men_()):
            if not os.path.exists(common.TMP+f'act_{n}.npz'): cast.cast(n,people.MEN[n],men_()[n].motion,T0-1/24,T1+1/24,near=n in ('rider9','A1','E1','E5'))
    else:
        import subprocess; A=sys.argv[1:]; st=int(A[5]) if len(A)>5 else 1; todo=[i for i in range(int(A[0]),int(A[1])+1,st) if not os.path.exists(os.path.join(A[4],'%04d.png'%(i+1000)))]; n=int(os.environ.get('PORTION',16))
        if len(todo)<=n: import shoot; sharper(shoot); shoot.film(9)
        else:      # the renderer's memory grows a little with every picture: a fresh process after every 16
            for k in range(0,len(todo),n):
                r=subprocess.run([sys.executable,os.path.abspath(__file__),str(todo[k]),str(todo[min(k+n,len(todo))-1]),*A[2:5],str(st)])
                if r.returncode: raise SystemExit('stopped near picture %d, code %d (the same command goes on from here)'%(todo[k],r.returncode))
