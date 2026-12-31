"""Scene 10a of "The Drum": 0:40 to 0:41.5, quiet, pale morning.    python scene10a.py first last width samples folder [step]
Pictures 948..1007 of the film (12 more before and after 960..995). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
Near on his hands: he lays the sticks down on the drums; his open right hand goes to the trembling skin, touches it at 41.0 s (the soft stroke of the music) and is heavy and still at 41.2 s; the skin and the dust on it come to rest."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Quaternion
import common, men, d_pose, drummer, pose
d_pose.DR['n']=Vector((0,-.004,1)).normalized()       # level, as in scene 7
import day
from scene1 import ease, kf
from day import NRM
SUN=np.array([-.86,-.30,.52]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(.95,.82,.66),top=(.30,.42,.62),sky=.85,fill=.7,dist=60,**{'from':8})
LEN=d_pose.LEN; RB=.0215
def on(S,u,v,h=0.): s=1 if S=='L' else -1; return np.array(d_pose.skinpt(S))+np.array([s*u,0,0])+np.array([0,1,0])*v+NRM*h      # u outward from his middle, v towards him, h above the skin
def unit(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
# the stick at rest: head on the skin, shaft on the rim, the grip stands over the edge
LIE={S:(on(S,.040,.398,.0068),on(S,.085,0.,RB)) for S in 'LR'}      # grip, middle of its head
PAL=np.array([0,.10,-1.]); 
def stick(t,S):
    off=0. if S=='R' else -.42; h=kf(t-off,[(39.3,.150),(39.55,.135),(40.31,0.),(41,0.)]); g,p=LIE[S]; s=unit(p-g); r=kf(t-off,[(39.3,.10),(40.12,.05),(40.31,0.),(41,0)])      # the head comes down first, then the shaft
    return g+NRM*(h+r*.55)+np.array([0,.02,0])*h/.15,unit(s+NRM*(-r*.9*(h>0)))
def when(t,S):
    """how far the fingers are open, how far the hand is on its way, how high above the straight way, how far it has settled"""
    if S=='L': return kf(t,[(39.5,0),(39.93,0),(40.35,.30),(43,.30)]),0.,0.,0.
    return kf(t,[(39,0),(40.36,0),(40.66,1),(43,1)]),kf(t,[(39,0),(40.46,0),(40.93,1),(43,1)]),.080*math.sin(math.pi*ease((t-40.40)/.60)),kf(t,[(39,0),(40.98,0),(41.20,1),(43,1)])
REST=dict(k=(-.055,.120),d=(.16,-1.,.0),h=.0235,curl={2:(3,2,5),3:(4,2,5),4:(4,1,6),5:(4,-3,7)},spread={2:5,3:1,4:-4,5:-9})      # the open hand on the skin: where its knuckles are, where it points, how high the wrist stands
if os.path.exists(_r:=os.path.join(_h,'rest_hand.npz')): _z=np.load(_r); REST['h']=float(_z['h']); REST['curl']={f:tuple(_z['c%d'%f]) for f in (2,3,4,5)}
def stance(t):
    br=.8*math.sin(2*math.pi*(t+.1)/1.9); return dict(t=t,lean=kf(t,[(39,17),(40.3,19),(41.02,26),(41.3,26.5),(43,26)])+br,nod=kf(t,[(39,20),(43,23)])-.5*br,look=kf(t,[(39,-4),(43,-7)]))
def take(arm,C):
    P=pose.Poser(arm); X,Z=(1,0,0),(0,0,1); t=C['t']
    for b in P.p: b.matrix_basis.identity()
    for b,k in (('spine05',.12),('spine04',.2),('spine03',.24),('spine02',.24),('spine01',.2)): P.axis(b,X,C['lean']*k); P.axis(b,Z,C['look']*.12)
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,C['nod']*k); P.axis(b,Z,C['look']*k)
    G={}; k=lambda q: P.head(q+'.'+S)
    for S in 'LR':
        sg=1 if S=='L' else -1; g0,s=stick(t,S); g0,s=Vector(g0),Vector(s); fin=[f'finger{f}-{i}.{S}' for f in range(1,6) for i in (1,2,3)]; chain=['upperarm01','upperarm02','lowerarm01','lowerarm02','wrist']; el=Vector(np.array(P.head('upperarm01.'+S))+10*np.array([sg*1.,.55,-.50]))
        def clear():
            for b in P.p:
                if b.name.endswith('.'+S) and (b.name.split('.')[0] in chain or b.name in fin or b.name.startswith('metacarpal')): b.matrix_basis.identity()
        n=Vector(PAL*np.array([sg*-1.,1,1])); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,math.radians(-46*sg)))
        for f,a in ((2,(56,82,48)),(3,(58,80,44)),(4,(64,82,44)),(5,(68,82,42))): P.curl(S,f,a)
        w=g0-d*.085
        for i in range(5):
            m1=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,el); P.hand(S,d,n); kn=sum((k(f'finger{f}-1') for f in (2,3,4,5)),Vector())/4; mid=sum((k(f'finger{f}-2') for f in (2,3,4,5)),Vector())/4; w+=g0-(kn*.45+mid*.55+n*.012-d*.014)
        t3=g0+s*.046+n*.021-d*.010; P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,t3,g0+s*.16-d*.06); a=P.tail('finger1-3.'+S)-P.head('finger1-3.'+S); P.rot('finger1-3.'+S,a.rotation_difference((g0+s*.040+n*.019+d*.022)-P.head('finger1-3.'+S)))
        o,go,up,st=when(t,S); G[S]=(g0,s,g0+s*LEN); C.setdefault('miss',{})[S]=[m1]
        if o>0 or go>0:
            FG={b:P.p[b].matrix_basis.to_quaternion() for b in fin}; clear(); R=REST; dn=Vector((-sg*R['d'][0],R['d'][1],R['d'][2])).normalized(); nn=Vector(-NRM); loose=1-st
            for f in (2,3,4,5): c=R['curl'][f]; P.curl(S,f,[c[0]+loose*(3+1.5*f),c[1]+loose*9,c[2]+loose*6],R['spread'][f]*sg*-1)
            wo=Vector(on(S,*R['k'],R['h']))-dn*.100
            if S=='L': dn,nn,wo=d,n,w      # his left hand only loosens round its stick
            m2=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,wo,el); P.hand(S,dn,nn)
            ks=Vector((sg*-1,0,0)); q0=P.head('finger1-1.'+S)
            P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,q0+dn*.050+ks*.034+Vector(NRM)*(.0085+.004*loose-(q0-Vector(on(S,0,0))).dot(Vector(NRM))),q0+dn*.05+ks*.2+Vector(NRM)*.12); a=P.tail('finger1-3.'+S)-P.head('finger1-3.'+S); P.rot('finger1-3.'+S,a.rotation_difference(dn*.030+ks*.010-Vector(NRM)*.001))
            FO={b:P.p[b].matrix_basis.to_quaternion() for b in fin}; clear(); tip=-10*math.sin(math.pi*go)-7*(1-st)*go      # on the way the hand hangs a little from the wrist, the finger tips touch first
            dq=d.rotation_difference(dn); d2=Quaternion().slerp(dq,go)@d; n1=dq@n; n2=(n1.lerp(nn,1) if go>=1 else (Quaternion().slerp(dq,go)@n).lerp(nn,go)).normalized(); n2=(n2-d2*n2.dot(d2)).normalized()
            ax=d2.cross(n2); qt=Quaternion(ax,math.radians(-tip)); d2=qt@d2; n2=qt@n2
            wf=w.lerp(wo,go)+Vector(NRM)*(up+.036*(1-st)*go)+Vector((sg*.012,.034,.0))*math.sin(math.pi*ease((t-40.33)/.5))*(S=='R'); C['miss'][S]+=[m2,P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,wf,el)]; P.hand(S,d2,n2)
            for b in fin: P.p[b].matrix_basis=FG[b].slerp(FO[b],o).to_matrix().to_4x4()
    pose.up(); return P,G
d_pose.take=take
def tremble(t): return 1-ease((t-40.97)/.20)
def dent(t,S): return .0016*tremble(t)*math.cos(2*math.pi*7.3*t+(1 if S=='L' else 0))+(.0010*ease((t-41.)/.2) if S=='R' else 0)
def grains(t,S,n=900,seed=3):
    """dust on the skin: it dances as long as the skin trembles, and lies still under his hand"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); q=.30*r.random(n)**.65; f=r.uniform(3.1,5.4,n); ph=r.random(n); e=tremble(t); hop=np.abs(np.sin(np.pi*(f*t+ph)))*r.uniform(0,.011,n)*(r.random(n)<.6)*e; j=.0012*np.floor(f*min(t,41.1)+ph)%.004; s=r.lognormal(math.log(.00034),.45,n); day.specks(day.onskin(S,np.cos(a)*q+j,np.sin(a)*q,.0006+hop),s)
def camera(t):
    q=ease((t-39.3)/2.9); a=np.array([-.98+.07*q,-1.36+.10*q,1.215-.01*q]); b=np.array([-.322+.016*q,-.42,1.000-.014*q]); return a,b,57.
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); C=copy.deepcopy(men.MEN['drummer']); C['hair']['lash']=.000012; C['waist']=os.path.join(common.TMP,'waist1.npz'); a,b,ln=camera(t)
    I=drummer.build(C,stance(t),gaze=np.array(on('R',-.03,.0)),strands=strands,hit=dict(R=dent(t,'R'),L=dent(t,'L')))
    day.wet(.75,.24); day.eyes()
    if strands: day.drops(1600)
    day.morning(t,SUN,CFG,5.5,(1,.86,.68)); grains(t,'R'); grains(t,'L',seed=4)
    q=ease((t-40.4)/.6); f=np.array(on('R',.03-.08*q,.22-.06*q,.03)); day.finish(a,b,ln,4.,f,w,spp,out,seed,.30); return I
_a=[None]
def speed(t):
    """how fast his right hand goes (metres a second)"""
    w=lambda t: (lambda x,u: np.array([.10,.30,0])*x+NRM*u)(*when(t,'R')[1:3]); s=lambda t: stick(t,'R')[0]; return float(max(np.linalg.norm(w(t+.01)-w(t-.01)),np.linalg.norm(s(t+.01)-s(t-.01)))/.02)
if __name__=='__main__': day.film(draw,speed,6)
