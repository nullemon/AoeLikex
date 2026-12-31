"""Scene 10 of "The Drum", after the drummer's hand (figure/scene10a.py): quiet, pale morning. The young rider on the broken wall sets the plain flag, the wind takes it.
    python scene10.py first last width samples folder [step]          pictures 984..1055 of the film (scene10a ends with 995), file number = picture + 1000
    python scene10.py cast | flag | clay file.jpg                     once before: his clothes, the flag; a quick look at the movement
Environment: BLUR=0 without blur, PART=x0,x1,y0,y1 a part only, STRANDS=0 without hair. See wall/HOW.md"""
import sys, os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(_h,'wall'))
import base, bpy, math, time, numpy as np
from mathutils import Vector
import mh, body, move, people, common
from move import Keys, ease
T0,T1=984/24,1055/24
SUN=np.array([-.86,-.30,.52]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(1.0,.72,.44),top=(.16,.32,.66),sky=1.0,fill=.75,dist=95,**{'from':8})      # as in scene 10a
FOOT=np.array([.02,-.05,-.16]); LEN=3.88      # the cleft between two blocks into which the pole goes; how far the pole reaches above its foot
_lift=Keys([(30,.27),(41.10,.27),(41.45,.18),(41.68,.015),(41.76,0),(50,0)]); _tilt=Keys([(30,5.5),(41.0,5.5),(41.35,5.2),(41.70,2.6),(42.05,-1.1),(42.35,.5),(42.7,0),(50,0)]); _side=Keys([(30,5),(41.2,5),(41.7,2),(42.1,-.5),(42.5,0),(50,0)])
def wind(t): return float(np.interp(t,[0,41.3,41.8,42.3,43.3,50],[1.3,1.3,3.4,7.8,6.3,6.3]))
def pole(t):
    """foot, way up, how far to the top"""
    g=float(np.interp(t,[41.9,42.6],[0,1])); a=math.radians(_tilt(t)+g*.32*math.sin(t*6.1)); b=math.radians(_side(t)+g*.18*math.sin(t*4.3+1)); u=np.array([math.sin(a),math.sin(b),math.cos(a)*math.cos(b)]); u/=np.linalg.norm(u); return FOOT+u*_lift(t),u,LEN
_R=[None]
def rig():
    if _R[0] is None: v=mh.shape(**people.RIDER['shape']); L=body.landmarks(v); r=move.Rig(v); r.eye=(L['leye']+L['reye'])/2; r.L=L; _R[0]=r; r.walk=move.Walk(r,[(30,-.185,.325),(50,-.185,.325)],[(30,52),(50,52)],crouch=[(30,.035),(41.2,.05),(41.72,.095),(42.05,.05),(42.6,.020),(50,.018)],stance=[(30,.28),(50,.28)],width=.10)
    return _R[0]
FIELD=np.array([-3.6,-6.5,.9])
def gaze(t):
    f,u,_=pole(t); a=np.array(FOOT)+[0,0,.05]; b=f+u*2.75; c=FIELD+[.6*math.sin(t*.9),0,.15*math.sin(t*1.3)]; k1=ease((t-41.80)/.20); k2=ease((t-42.42)/.22); p=a*(1-k1)+b*k1; d=np.array([-.4,-.3,1.65]); q=c*k2+p*(1-k2); return q
def motion(t):
    r=rig(); P=move.Poser(r); n=r.walk.hips(P,t); y=n['yaw']; br=math.sin(2*math.pi*(t+.3)/2.9); f,u,_=pole(t); down=float(Keys([(30,.5),(41.2,.6),(41.72,1),(42.1,.45),(42.6,0),(50,0)])(t))
    move.spine(P,y,3+13*down+.7*br,-4-13*ease((t-42.45)/.7),0); [P.axis('clavicle.'+S,(0,1,0),(-1 if S=='L' else 1)*(.8*br)) for S in 'LR']
    far=lambda t: gaze(t); g=.5*(gaze(t-.10)+gaze(t-.20)); move.look(P,g,.86,most=58)      # the eyes go first, the head comes after
    hold=lambda z: FOOT+u*_lift(t)+u*z
    hi=1.43-.02*down; lo=1.04-.02*down; L=lambda *p: tuple(move.loc(y,p))
    move.reach(P,'R',hold(hi)); move.reach(P,'L',hold(lo))
    P.miss=[move.fist(P,'R',hold(hi),tuple(u),L(.60,-.62,0),L(-.62,.12,-1.3)),move.fist(P,'L',hold(lo),tuple(u),L(-.60,-.62,0),L(.70,.10,-1.2))]
    # when the pole stands, the left hand lets go and sinks to his side
    k=ease((t-42.55)/.75)
    if k>0:
        a=P.local(); move.swing(P,'L',n,1.); b=P.local(); m=np.array([P.r.sub[P.r.i['upperarm01.L'],j] for j in range(len(P.r.names))]); f_=np.array([nm.startswith(('finger','metacarpal')) for nm in P.r.names])&m
        q=move.mixed(a,b,k,m); q=(q[0],np.where(f_[:,None],move.mixed(a,b,ease((t-42.45)/.22),f_)[1],q[1])); P.G,P.t=P.r.matrices(*q)
    return P
def face(t): b=lambda c: math.exp(-((t-c)/.045)**2); return dict(blink=.92*max(b(42.36),b(43.62)),slit=.22*ease((t-42.5)/.3),press=.35*float(np.interp(t,[41.3,41.7,42.1],[.2,1,0])),frown=.4*float(np.interp(t,[41.3,41.7,42.2],[.3,1,0])))
def camera(t):
    """one calm move: from his hands and face back and up until the whole flag stands in the sky"""
    q=.95*ease((t-41.15)/2.05)+.05*(t-41)/3; a=np.array([-1.25,-3.05,1.10])*(1-q)+np.array([-1.40,-7.5,1.04])*q; b=np.array([.10,0,1.38])*(1-q)+np.array([.55,0,1.80])*q; return a,b,36.
def clay_film(out):
    import clay; common.reset(); r=rig(); m=common.plain('pole',(.25,.13,.06)); bpy.ops.mesh.primitive_cylinder_add(radius=.0135,depth=1,vertices=16); o=bpy.context.object; o.data.materials.append(m); miss=[]
    def f(t): P=motion(t); miss.append(P.miss); return P.G,P.t
    def things(t): p,u,l=pole(t); M=np.eye(4); q=np.array(Vector(u).to_track_quat('Z','Y').to_matrix()); M[:3,:3]=q*[1,1,l]; M[:3,3]=p+u*l/2; return [(o,M)]
    clay.film({'a':(r,(.5,.35,.25),f)},[T0+i*4/24 for i in range(18)],camera,out,(420,236),6,things); print('hands miss (mm)',np.round(np.max(miss,0)*1000,1))
def thicket(z):
    """the plain under the wall: grass in patches, bushes at the wall's foot, neem, babul and palms in groups; dry tufts in the joints of the broken wall"""
    import green; G=green.Plants(tuple(SUN),CFG,CFG['dist']*1.7); r=np.random.default_rng(5); n=60000; P=np.c_[r.uniform(-60,26,n),r.uniform(8,95,n)]; k=green.patch(P,3,.16)+r.uniform(-.2,.2,n)>.42; P=P[k]; green.scatter(G.tall,np.c_[P,np.full(len(P),z)],r.uniform(1.3,2.6,len(P)),1); P=np.c_[r.uniform(-58,24,170),r.uniform(14,92,170)]; green.scatter(G.bush,np.c_[P,np.full(170,z)],r.uniform(1.2,3.0,170),2)
    def grove(kind,L,seed): Q=np.array([(x+r.normal(0,4.5),y+r.normal(0,4.5),z) for x,y,m in L for _ in range(m)]); green.scatter(kind,Q,r.uniform(.75,1.2,len(Q)),seed,.04)
    grove(G.neem,[(-14,58,5),(-34,74,6),(3,66,4),(-46,48,3)],3); grove(G.babul,[(-9,34,3),(-26,46,4),(10,50,3),(-38,30,2)],4); grove(G.palm,[(-20,66,4),(6,58,2),(-44,84,4)],5)
    Q=np.array([(-1.25,.55,-.02),(-1.18,-.30,-.06),(1.27,.75,-.03),(-1.32,.10,-.25),(.02,-.36,-.10),(-.45,-.36,-.10),(1.30,-.33,-.12),(.55,-.40,-.13),(2.28,-.18,-.05),(3.1,-.18,.44),(1.55,-.22,-.08),(-.95,.92,-.03),(.85,.94,-.03),(-1.7,-.62,-.28)]); green.scatter(G.short+G.tall[:1],Q,r.uniform(.45,.95,len(Q)),6,.25)
def pole_mesh():
    import gun; z=np.linspace(0,LEN+.05,60); W=gun.wood(); o=gun.tube('pole',np.c_[.004*np.sin(z*2.3),.003*np.sin(z*3.1+1),z],np.interp(z,[0,LEN],[.0158,.0125]),W,20); b=gun.tube('poleknob',[(0,0,LEN+.03),(0,0,LEN+.045),(0,0,LEN+.065),(0,0,LEN+.095),(0,0,LEN+.12),(0,0,LEN+.127)],[.014,.0185,.0165,.026,.016,.002],gun.brass('knobbrass',False),24); return [o,b]
EXPO=.22; FSTOP=4.
def focus(t): r=rig(); q=ease((t-41.15)/2.4); return np.array([-.18,.0,1.62])*(1-q)+np.array([.0,-.03,1.9])*q
def build(strands=1.):
    import ruin, shoot, actor, flag, day
    st=ruin.stone('sandstone',SUN,{**CFG,'dist':160}); shoot.sky(SUN,CFG); common.light('SUN',5.5,(1,.86,.68),tuple(SUN*50),(0,0,0),math.radians(1.2))
    # the top of the broken wall: he stands on two big blocks, the pole goes into the cleft between them; to the right the wall climbs in torn steps, behind it runs on into the haze
    H=ruin.Heap(); r=np.random.default_rng(12); add=lambda c,s,cuts,seed,tz=0,tilt=(0,0),rough=.7: H.add(*(lambda X,F:(X@np.array(__import__('mathutils').Euler((tilt[0],tilt[1],tz)).to_matrix()).T+np.array(c),F))(*ruin.block(s,seed,rough,cuts,26,.03,.05)),None,r.random(),seed)
    add((-.62,.30,-.255),(1.22,1.25,.5),0,1); add((.68,.32,-.27),(1.22,1.22,.5),0,2,.03); add((-.66,-.86,-.36),(1.15,.95,.55),1,3,.05); add((.60,-.92,-.42),(1.1,.95,.6),1,4,-.08); add((-1.95,.1,-.52),(1.25,1.5,.6),1,5,.04); add((-2.1,-1.0,-.80),(1.2,1.,.6),2,6,.2,(.05,.1))
    for i in range(46):      # below and in front, torn courses and loose blocks
        x,y=r.uniform(-7,6),r.uniform(-2.6,1.4); z=-.95-.34*max(0,-1.1-y)-.10*abs(x+.2)+r.uniform(-.2,.1); add((x,y,z),(r.uniform(.6,1.2),r.uniform(.6,1.1),r.uniform(.4,.6)),int(r.integers(0,3)),20+i,r.uniform(-.3,.3),(r.normal(0,.08),r.normal(0,.08)),1.)
    k=100
    for j,(z,x0) in enumerate(((.22,2.25),(.70,3.05),(1.16,3.75),(1.62,5.3),(2.1,7.2))):      # the wall that still stands, to the right
        x=x0
        while x<13: l=r.uniform(.8,1.4); k+=1; add((x+l/2,.45+r.normal(0,.01),z),(l-.012,1.3,.47),2 if x==x0 else 0,k,r.normal(0,.01)); x+=l
    x=1.32
    while x<13: l=r.uniform(.8,1.4); k+=1; add((x+l/2,.45,-.26),(l-.012,1.3,.47),0,k); x+=l
    H.make('top',st); r=np.random.default_rng(3); G=ruin.Heap()
    for i in range(420):
        s=.010+.05*r.random()**3; x,y=r.uniform(-1.18,1.24),r.uniform(-.27,.85)
        if (s>.02 and np.hypot(x+.2,y-.2)<.55) or np.hypot(x-.02,y+.05)<.05: continue
        G.add(*ruin.block(np.array([1.3,1,.7])*s,500+i,.1,2,4,.2*s,0),np.array([[1,0,0,x],[0,1,0,y],[0,0,1,(-.004 if x>-1.25 and y>-.32 else -.09)+s*.25],[0,0,0,1.]]),r.random(),i)
    G.make('grit',st); ruin.land(SUN,CFG,-11.); thicket(-11.)
    # the fort goes on behind him, tower after tower, into the haze
    far=ruin.stone('farstone',SUN,{**CFG,'dist':CFG['dist']*1.5}); F_=ruin.Heap(); r=np.random.default_rng(21); way_=[np.array([13.,1.5]),np.array([26.,16.]),np.array([30.,44.]),np.array([12.,84.]),np.array([-30.,120.])]
    for i in range(4):
        a,b=way_[i],way_[i+1]; n=int(np.linalg.norm(b-a)/2.1); d=(b-a)/np.linalg.norm(b-a); q=math.atan2(d[1],d[0]); Rz=np.array([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]])
        for m_,(u_,z_,l_,h_) in enumerate(ruin.courses(0,np.linalg.norm(b-a),13.5,lambda z:(9e9,9e9),70+i)):
            f_=1.0; X,Fc=ruin.block((l_-.02,1.6,h_-.02),9000+i*4000+m_,1.,0,4,.03,.04); p=a+d*u_; F_.add(X@Rz.T+[p[0],p[1],z_-11],Fc,None,r.random(),i*9999+m_)
        for j in range(n):
            p=a+d*2.1*(j+.5); top_=2.62; X,Fc=ruin.block((2.09,1.8,.62),52000+i*400+j,1.,0,5,.05,.05); F_.add(X@Rz.T+[p[0],p[1],2.86],Fc,None,r.random(),i*77+j)
            for m in (-.52,.52): X,Fc=ruin.block((.72,.5,1.0),19000+i*400+j*9,1.,0,5,.12,.05); F_.add(X@Rz.T+[*(p+d*m),top_+.95],Fc,None,r.random(),j)
        for z in np.arange(-11,3.6,.9):      # a round tower at each bend
            for w_ in np.linspace(0,2*np.pi,15)[:-1]: X,Fc=ruin.block((1.75,1.2,.89),29000+int(z*10)+int(w_*10)+i,1.,0,5,.03,.05); c_,s_=math.cos(w_),math.sin(w_); T_=np.array([[-s_,-c_,0],[c_,-s_,0],[0,0,1]]); F_.add(X@T_.T+[b[0]+3.7*c_,b[1]+3.7*s_,z+.4],Fc,None,r.random(),i)
        for w_ in np.linspace(0,2*np.pi,15)[:-1]: c_,s_=math.cos(w_),math.sin(w_); X,Fc=ruin.block((.8,.5,1.),39000+i,1.,0,5,.12,.05); T_=np.array([[-s_,-c_,0],[c_,-s_,0],[0,0,1]]); F_.add(X@T_.T+[b[0]+3.9*c_,b[1]+3.9*s_,4.6],Fc,None,r.random(),i)
    F_.make('fort',far)
    A=actor.Actor('rider10',face,gaze); Fl=flag.Flag('flag10.npz'); P=pole_mesh()
    def pm(t): p,u,_=pole(t); M=np.eye(4); M[:3,:3]=np.array(Vector(u).to_track_quat('Z','Y').to_matrix()); M[:3,3]=p; return M
    day.glint((-1.6,-3.2,2.6),60,.05)
    def up(t,blur):
        A.put(t,blur); Fl.put(t,blur); [shoot.key(o,pm(t-.25/24),pm(t),pm(t+.25/24),blur) for o in P]
    return up
if __name__=='__main__':
    k=sys.argv[1]
    if k=='clay': clay_film(sys.argv[2])
    elif k=='cast': import cast; cast.cast('rider10',people.RIDER,motion,T0-1/24,T1+1/24)
    elif k=='flag': import flag; flag.make(pole,T0-1/24,T1+1/24,wind,'flag10.npz')
    else: import shoot; shoot.film(10)
