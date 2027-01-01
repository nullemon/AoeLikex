"""Scene 10a of "The Drum": 0:40 to 0:41.5, quiet, pale morning.    python scene10a.py first last width samples folder [step]
Pictures 948..1007 of the film (12 more before and after 960..995). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
Near on his hands: he lays the sticks down on the one great drum; his open right hand goes to the trembling skin, touches it at 41.0 s (the soft stroke of the music) and is heavy and still at 41.2 s; the skin and the dust on it come to rest."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Quaternion
import common, men, d_pose, drummer, pose
import day, grip, strong, swing, meadow      # swing.py puts the one great drum before him
from scene1 import ease, kf
d_pose.DR.update(y=-.785,z=.95); d_pose.take=None      # one single great drum; here he stands near it
MID={'R':(-.185,.20),'L':(.185,.20)}      # the places on the one skin from which each arm's places are counted
from day import NRM
strong.ARM=1.      # his arms as they were approved here
SUN=np.array([-.86,-.30,.52]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(.95,.82,.66),top=(.30,.42,.62),sky=.85,fill=.7,dist=60,flat=True,**{'from':8})
LEN=d_pose.LEN; RB=swing.RB
def on(S,u,v,h=0.): s=1 if S=='L' else -1; return np.array(d_pose.skinpt(S,MID[S][0]+s*u,MID[S][1]+v))+NRM*h      # u outward from his middle, v towards him, h above the skin
def unit(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
# the stick at rest: head on the skin, shaft on the rim, only the grip stands over the edge: two thirds of it lie on the drum, so it stays
LIE={'R':(on('R',.205,.236,.0112),on('R',.086,-.104,RB)),'L':(on('L',.240,.328,.0085),on('L',.030,.046,RB))}      # grip, middle of its head
TURN={'R':-30.,'L':-25.}; ELR={'R':(1.,.55,-.5),'L':(1.,.55,-.5)}; PAL=np.array([.62,.10,-1.])      # the stick lies turned inwards and the palm looks a little inwards: so the wrist is not bent sharply
# while he still holds the right stick high (948 to about 966) it lies slanting across the palm and the elbow is out: the wrist is straight; then it goes over into the grip for laying down
EARLY=(39.72,40.28); _G=dict(grip._load()); _B=dict(np.load(os.path.join(_h,'grip7.npz'))); _U=[0.]
grip._load=lambda: {k:(1-_U[0])*_G[k]+_U[0]*_B[k] for k in _G if k in _B} if _U[0]>0 else _G
def stick(t,S):
    off=0. if S=='R' else -.42; h=kf(t-off,[(39.3,.150),(39.55,.135),(40.31,0.),(41,0.)]); g,p=LIE[S]; s=unit(p-g); r=kf(t-off,[(39.3,.10),(40.12,.05),(40.31,0.),(41,0)])      # the head comes down first, then the shaft
    return g+NRM*(h+r*.55)+np.array([0,.02,0])*h/.15,unit(s+NRM*(-r*.9*(h>0)))
def when(t,S):
    """how far the fingers are open, how far the hand is on its way, how high above the straight way, how far it has settled"""
    if S=='L': return kf(t,[(39.5,0),(39.93,0),(40.35,.30),(43,.30)])+.05*math.sin(t*2.3)*ease((t-40)/.6),0.,0.,0.
    return kf(t,[(39,0),(40.29,0),(40.53,1),(43,1)]),kf(t,[(39,0),(40.47,0),(40.95,1),(43,1)]),swing.soft(t,[(39,0),(40.44,0),(40.53,.014),(40.64,.080),(40.72,.105),(40.82,.066),(40.92,.016),(41.0,0),(43,0)]),swing.soft(t,[(39,0),(40.965,0),(41.03,.40),(41.09,.74),(41.15,.94),(41.20,1.015),(41.32,1.),(43,1)])      # it lands softly: the fall dies away, the weight goes a hair too deep and comes back
REST=dict(k=(-.095,.158),d=(.16,-1.,.0),h=.0235,curl={2:(3,2,5),3:(4,2,5),4:(4,1,6),5:(4,-3,7)},spread={2:5,3:1,4:-4,5:-9})      # the open hand on the skin: where its knuckles are, where it points, how high the wrist stands
if os.path.exists(_r:=os.path.join(_h,'rest_hand.npz')): _z=np.load(_r); REST['h']=float(_z['h']); REST['curl']={f:tuple(_z['c%d'%f]) for f in (2,3,4,5)}
PAD={2: 0.0074, 3: 0.0085, 4: 0.0062, 5: 0.0051}      # height of the last finger joints' ends over the skin when the hand lies
def stance(t):
    """the trunk goes a little before the arm: it draws back as he lets go, then bends over the drum, and sinks once more when the hand has its weight; then only his breath"""
    f=lambda *K: swing.soft(t,K); br=(.7+.5*ease((t-41.1)/.5))*math.sin(2*math.pi*(t+.1)/2.1)
    return dict(t=t,lean=f((39,17),(39.7,18),(40.22,19.5),(40.42,18.2),(40.90,27.6),(41.02,28.4),(41.22,30.2),(41.7,29.8),(43,29.4))+br,nod=f((39,20),(40.3,21),(41.05,22),(41.4,25),(43,24))-.5*br,look=f((39,-4),(40.4,-4),(41.2,-7),(43,-7.5)),turn=f((39,0),(40.3,1.5),(40.55,-1.5),(41.1,4),(43,3)))
HANG=[(39,0),(40.42,0),(40.58,-6),(40.70,-10),(40.86,3),(40.93,1),(40.985,-7),(41.09,-3),(41.20,0),(43,0)]      # the hand is drawn after the arm: it hangs when the wrist rises, trails upward when it sinks, the finger tips touch first
def finger(t,f,S): 
    """each finger for itself: the little one lets go first, the first finger and the thumb last"""
    return when(t-({5:0.,4:.022,3:.045,2:.070,1:.055}[f] if S=='R' else 0.),S)[0]
def take(arm,C):
    P=pose.Poser(arm); X,Z=(1,0,0),(0,0,1); t=C['t']
    for b in P.p: b.matrix_basis.identity()
    for b,k in (('spine05',.12),('spine04',.2),('spine03',.24),('spine02',.24),('spine01',.2)): P.axis(b,X,C['lean']*k); P.axis(b,Z,C['look']*.12+C['turn']*k)
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,C['nod']*k); P.axis(b,Z,C['look']*k)
    G={}; k=lambda q: P.head(q+'.'+S)
    for S in 'LR':
        sg=1 if S=='L' else -1; g0,s=stick(t,S); g0,s=Vector(g0),Vector(s); fin=[f'finger{f}-{i}.{S}' for f in range(1,6) for i in (1,2,3)]; chain=['upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']; e=1-ease((t-EARLY[0])/(EARLY[1]-EARLY[0])) if S=='R' else 0.; el=Vector(np.array(P.head('upperarm01.'+S))+10*(np.array(ELR[S])*(1-e)+np.array([1.,.1,.1])*e)*[sg,1,1])
        def clear():
            for b in P.p:
                if b.name.endswith('.'+S) and (b.name.split('.')[0] in chain or b.name in fin or b.name.startswith('metacarpal')): b.matrix_basis.identity()
        n=Vector(PAL*np.array([sg*-1.,1,1])); n=(n-s*n.dot(s)).normalized(); n.rotate(Quaternion(s,math.radians((TURN[S]*(1-e)-45*e)*sg)))
        _U[0]=e; w,d,n,m1=grip.fist(P,S,g0,s,n,el); _U[0]=0.
        o,go,up,st=when(t,S); turn=when(t-.055,S)[1] if S=='R' else go; G[S]=(g0,s,g0+s*LEN); C.setdefault('miss',{})[S]=[m1]
        if o>0 or go>0:
            FG={b:P.p[b].matrix_basis.to_quaternion() for b in fin}; clear(); R=REST; dn=Vector((-sg*R['d'][0],R['d'][1],R['d'][2])); dn=(dn-Vector(NRM)*dn.dot(Vector(NRM))).normalized(); nn=Vector(-NRM); loose=1-st
            for f in (2,3,4,5): lf=1-min(1,when(t-(f-2)*.022,S)[3]); c=R['curl'][f]; P.curl(S,f,[c[0]+lf*(3+1.5*f),c[1]+lf*9,c[2]+lf*6],R['spread'][f]*sg*-1)
            wo=Vector(on(S,*R['k'],R['h']-.0018*st*min(1,max(0,NRM[1])/.156)))-dn*.100      # on a leaning drum the wrist sinks a little more
            if S=='L': dn,nn,wo=d,n,w      # his left hand only loosens round its stick
            m2=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,wo,el); P.hand(S,dn,nn)
            ks=Vector((sg*-1,0,0)); q0=P.head('finger1-1.'+S)
            P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,q0+dn*.050+ks*.034+Vector(NRM)*(.0085+.004*loose-(q0-Vector(on(S,0,0))).dot(Vector(NRM))),q0+dn*.05+ks*.2+Vector(NRM)*.12); a=P.tail('finger1-3.'+S)-P.head('finger1-3.'+S); P.rot('finger1-3.'+S,a.rotation_difference(dn*.030+ks*.010-Vector(NRM)*.001))
            FO={b:P.p[b].matrix_basis.to_quaternion() for b in fin}; clear(); tip=swing.soft(t,HANG) if S=='R' else 0.
            dq=d.rotation_difference(dn); d2=Quaternion().slerp(dq,turn)@d; n2=(nn.copy() if turn>=1 else (Quaternion().slerp(dq,turn)@n).lerp(nn,turn)).normalized()      # the hand turns a little after the arm
            n2=(n2-d2*n2.dot(d2)).normalized()
            ax=d2.cross(n2); qt=Quaternion(ax,math.radians(-tip)); d2=qt@d2; n2=qt@n2
            wf=w.lerp(wo,go)+Vector(NRM)*(up+.036*(1-st)*go)+Vector((sg*.012,.034,.0))*math.sin(math.pi*ease((t-40.33)/.5))*(S=='R'); C['miss'][S]+=[m2,P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,wf,el)]; P.hand(S,d2,n2)
            for b in fin: P.p[b].matrix_basis=FG[b].slerp(FO[b],max(0.,min(1.,finger(t,int(b[6]),S)))).to_matrix().to_4x4()
            if S=='R' and go>.9:      # the finger tips stay on the skin and do not go through: as long as they are bent, the wrist stands higher
                for _ in range(2):
                    low=min(float((P.tail('finger%d-3.R'%f)-Vector(on('R',0,0))).dot(Vector(NRM)))-h+.0045*(1-min(1.,st)) for f,h in PAD.items())
                    if low<-.0002: wf=wf-Vector(NRM)*low; keep={b:P.p[b].matrix_basis.copy() for b in fin}; clear(); P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,wf,el); P.hand(S,d2,n2); [setattr(P.p[b],'matrix_basis',m) for b,m in keep.items()]
    pose.up(); return P,G
d_pose.take=take
def tremble(t): return 1-ease((t-40.97)/.20)
def dent(t,S): return .0016*tremble(t)*math.cos(2*math.pi*7.3*t)+(.0010*ease((t-41.)/.2) if S=='R' else 0)
def grains(t,S,n=1700,seed=3):
    """dust on the skin: it dances as long as the skin trembles, and lies still under his hand"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); q=.46*r.random(n)**.6; f=r.uniform(3.1,5.4,n); ph=r.random(n); e=tremble(t); hop=np.abs(np.sin(np.pi*(f*t+ph)))*r.uniform(0,.011,n)*(r.random(n)<.6)*e; j=.0012*np.floor(f*min(t,41.1)+ph)%.004; s=r.lognormal(math.log(.00034),.45,n); day.specks(day.onskin(S,np.cos(a)*q+j,np.sin(a)*q,.0006+hop),s)
def GRASS(x,y):
    """tall grass behind him; where he and the drum stand it is trodden down"""
    d=np.hypot(x,(y+.35)); return (d>1.45)*(y>-.6)*(y<17)*(x>-5)*(x<17),np.clip((d-1.2)/1.6,.45,1.)
def SHORT(x,y):
    """where the tall grass is trodden down: short grass up to his feet and the drum"""
    return np.where(np.minimum(np.hypot(x-.13,y),np.hypot(x+.13,y))<.17,0.,np.where(np.hypot(x,y+.35)<2.3,1.,.45))
def camera(t):
    q=ease((t-39.3)/2.9); a=np.array([-.86+.07*q,-1.36+.10*q,1.345-.01*q]); b=np.array([-.215+.030*q,-.42,0.968-.030*q]); return a,b,48.
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz'); a,b,ln=camera(t)
    I=drummer.build(C,stance(t),gaze=np.array(on('R',-.03,.0)),strands=strands,hit=dict(R=dent(t,'R'),L=dent(t,'L')))
    day.wet(.75,.24); day.eyes()
    if strands: day.drops(1600)
    day.morning(t,SUN,CFG,5.5,(1,.86,.68),False); meadow.grass(t,SUN,CFG,GRASS,seed=4); meadow.trodden(t,SUN,CFG,SHORT,seed=4,box=(-3.,5.,-2.2,5.)); grains(t,'R')
    q=ease((t-40.4)/.6); f=np.array(on('R',.03-.08*q,.22-.06*q,.03)); day.finish(a,b,ln,4.,f,w,spp,out,seed,.30); return I
_a=[None]
def speed(t):
    """how fast his right hand goes (metres a second)"""
    w=lambda t: (lambda x,u: np.array([.10,.30,0])*x+NRM*u)(*when(t,'R')[1:3]); s=lambda t: stick(t,'R')[0]; return float(max(np.linalg.norm(w(t+.01)-w(t-.01)),np.linalg.norm(s(t+.01)-s(t-.01)))/.02)
if __name__=='__main__': day.film(draw,speed,6)
