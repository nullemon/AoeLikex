"""Movement for the new men: watchmen who start at a blow, throw up the shield and run; attackers who come in over the stones.
Own forward kinematics in numpy (all bones), feet planted by a list of steps, so that no foot slides.
Local frame: he first looks along -Y (his left is +X). Times are pictures of the film (24 a second)."""
import bpy, math
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from pose import Poser
FPS=24.
sm=lambda x,a,b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def Rx(d): return np.array(Matrix.Rotation(math.radians(d),3,'X'))
def Ry(d): return np.array(Matrix.Rotation(math.radians(d),3,'Y'))
def Rz(d): return np.array(Matrix.Rotation(math.radians(d),3,'Z'))
def slerp(A,B,t): return np.array(Matrix(A.tolist()).to_quaternion().slerp(Matrix(B.tolist()).to_quaternion(),float(t)).to_matrix())
unit=lambda v: np.asarray(v,float)/np.linalg.norm(v)
class Rig(Poser):
    """the same words as Poser (head, rot, axis, limb, hand, curl), without asking Blender each time"""
    def __init__(s,arm):
        s.a=arm; s.names=[b.name for b in arm.data.bones]; s.ix={n:i for i,n in enumerate(s.names)}; s.par=[s.ix[b.parent.name] if b.parent else -1 for b in arm.data.bones]
        s.R0=[np.array(b.matrix_local) for b in arm.data.bones]; s.len=[b.length for b in arm.data.bones]; s.rel=[np.linalg.inv(s.R0[p])@m if p>=0 else m for m,p in zip(s.R0,s.par)]
        s.kids=[[] for _ in s.names]
        for i,p in enumerate(s.par):
            if p>=0: s.kids[p].append(i)
        s.clear()
    def clear(s): s.B=[np.eye(4) for _ in s.names]; s.M=[m.copy() for m in s.R0]
    def down(s,i):
        st=[i]
        while st:
            k=st.pop(); p=s.par[k]; s.M[k]=(s.M[p]@s.rel[k] if p>=0 else s.rel[k])@s.B[k]; st+=s.kids[k]
    def head(s,b): return Vector(s.M[s.ix[b]][:3,3])
    def tail(s,b): i=s.ix[b]; return Vector(s.M[i][:3,3]+s.M[i][:3,1]*s.len[i])
    def setm(s,b,M): i=s.ix[b]; p=s.par[i]; A=s.M[p]@s.rel[i] if p>=0 else s.rel[i]; s.B[i]=np.linalg.inv(A)@M; s.down(i)
    def rot(s,b,q): M=s.M[s.ix[b]].copy(); M[:3,:3]=np.array(q.to_matrix())@M[:3,:3]; s.setm(b,M)
    def move(s,b,d): M=s.M[s.ix[b]].copy(); M[:3,3]+=np.array(d); s.setm(b,M)
    def turn(s,b,R):
        """the bone stands as in the rest pose, turned by R (world)"""
        i=s.ix[b]; M=s.M[i].copy(); M[:3,:3]=np.asarray(R)@s.R0[i][:3,:3]; s.setm(b,M)
    def soft(s,S,d,n,most=80):
        """the hand as wanted, but the forearm is never wrung: beyond 'most' degrees the palm gives way"""
        k=lambda q: q+'.'+S; w=np.array(s.head(k('wrist'))); kn=(np.array(s.head(k('finger3-1')))+np.array(s.head(k('finger4-1'))))/2; ac=np.array(s.head(k('finger2-1')))-np.array(s.head(k('finger5-1'))); n0=np.cross(kn-w,ac)*(-1 if S=='R' else 1); q=Vector(unit(kn-w)).rotation_difference(Vector(unit(d))); n0=np.array(q@Vector(n0)); d=unit(d); n0=unit(n0-d*(n0@d)); n=np.asarray(n,float); n1=unit(n-d*(n@d)); a=math.degrees(math.atan2(np.cross(n0,n1)@d,n0@n1)); b=float(np.clip(a,-most,most)); n2=np.array(Quaternion(Vector(d),math.radians(b))@Vector(n0)); s.hand(S,d,n2,(.40,.45)); return a
    def delta(s,b): i=s.ix[b]; return s.M[i]@np.linalg.inv(s.R0[i])
# ---------------------------------------------------------------- steps
class Steps:
    """plants: for each foot a list (from, to, x, y, yaw); between two plants the foot swings"""
    def __init__(s): s.p={'L':[],'R':[]}
    def add(s,S,a,b,xy,yaw): s.p[S].append((a,b,np.array(xy,float),yaw))
    def at(s,S,f,run):
        """ankle ground position, height of swing 0..1 phase, yaw, pitch (heel up +), of foot S"""
        P=s.p[S]
        for i,(a,b,xy,yw) in enumerate(P):
            if a<=f<=b: u=(f-a)/max(1e-6,b-a); heel=run*46*float(sm(u,.52,1.)) if i+1<len(P) else 0.; toe=-14*run*(1-float(sm(u,0,.18))) if i else 0.; return xy,0.,yw,heel+toe,None
            if i+1<len(P) and b<f<P[i+1][0]:
                q=P[i+1]; u=(f-b)/(q[0]-b); e=float(sm(u,0,1))*.65+u*.35; pit=run*np.interp(u,[0,.28,.62,.88,1],[46,74,26,-12,-14]); return xy*(1-e)+q[2]*e,math.sin(math.pi*u**.85),yw+(q[3]-yw)*e,pit,u
        return (P[-1][2],0.,P[-1][3],0.,None) if f>P[-1][1] else (P[0][2],0.,P[0][3],0.,None)
def way(kind,A):
    """returns pos(f) -> (x,y), yaw(f), speed(f) and the steps"""
    st=Steps(); h=A.get('hip',.095); X0=np.array([0.,0.])
    if kind=='watch':
        turn=A['turn']; d=Rz(turn)@[0,-1,0]; d=d[:2]; sd=np.array([-d[1],d[0]]); t0=A['go']; v1=A.get('v',4.1); T=A.get('step',8.0)
        ff=np.arange(-60,140,.25); vel=v1*sm(ff,t0-1,t0+15); X=np.cumsum(vel)*.25/FPS; Xp=lambda f: np.interp(f,ff,X)
        bk=A.get('back',.13)*float(1); away=-np.array(A['wall'][:2]); away=away/np.linalg.norm(away)
        pos=lambda f: X0+away*bk*float(sm(f,A['start'],A['start']+7))+d*float(Xp(f)); yaw=lambda f: turn*float(sm(f,t0-5,t0+9)); v=lambda f: float(np.interp(f,ff,vel))
        l0,r0=np.array([h+.015,-.03]),np.array([-h-.02,.05]); a=A['start']; F=A.get('first','R'); O='L' if F=='R' else 'R'; p0={'L':(l0,10.),'R':(r0,-16.)}
        # the start: the one foot goes a short step back from the wall
        q=p0[F][0]+away*(bk*1.9); st.add(F,-99,a+1,p0[F][0],p0[F][1]); st.add(F,a+7,t0+T*.55,q,p0[F][1]); st.add(O,-99,t0,p0[O][0],p0[O][1])
        k,S,f=0,O,t0
        while f<130:
            land=f+T*(.95 if k<1 else 1.18); con=T*.66; mid=land+con*.42; c=pos(mid); s_=1 if S=='L' else -1; st.add(S,land,land+con,c+sd*(-s_)*.055*(-1)+d*.02,turn+(4 if S=='L' else -4)); k+=1; S='R' if S=='L' else 'L'; f+=T
        # the lift of a foot follows from the plant before; keep plants in order
        run=lambda f: float(sm(f,t0-2,t0+8))
    else:
        v1=A.get('v',1.05); T=A.get('step',12.5); t0=A.get('t0',-20); pos=lambda f: X0+np.array([0,-v1*(f-A['f0'])/FPS]); yaw=lambda f: 0.; v=lambda f: v1; f=A['f0']-46; S=A.get('first','L')
        while f<140: con=T*1.24; mid=f+con*.45; s_=1 if S=='L' else -1; st.add(S,f,f+con,pos(mid)+[s_*.075,0],7*s_); S='R' if S=='L' else 'L'; f+=T
        run=lambda f: .42
    return pos,yaw,v,st,run
# ---------------------------------------------------------------- the whole man
def act(arm,A,L):
    """returns {picture: (basis list, spear 4x4, shield 4x4)} for the pictures A['f0']..A['f1'], and 'rest' for the fitting (legs straight)"""
    r=Rig(arm); s=r; r.tw=[]; kind=A['kind']; pos,yaw,vel,st,run=way(kind,A); out={}; rng=np.random.default_rng(A.get('seed',1)); w=rng.normal(size=8); hipz=(r.head('upperleg01.L').z+r.head('upperleg01.R').z)/2; ank=r.head('foot.L').z; root0=np.array(r.head('root')); toe=np.array(r.head('toe3-1.L'))-np.array(r.head('foot.L')); ball=float(np.hypot(toe[0],toe[1])); size=hipz/.93
    fl=A.get('fit',18); wall=unit(A['wall']) if 'wall' in A else np.array([0,-1.,0])
    def pose(f,legs=1.):
        r.clear(); t=f/FPS; y=yaw(f); p=pos(f); ru=run(f); s0=A.get('start',-99); jolt=float(sm(f,s0,s0+3)*(1-.55*sm(f,s0+5,s0+16))) if kind=='watch' else 0.; look=float(sm(f,s0+1,s0+9)) if kind=='watch' else 0.; up=float(sm(f,A['go']-5,A['go']+4)) if kind=='watch' else 0.
        if kind=='watch' and f>s0+20: jolt*=1-ru
        T=A.get('step',8.); ph=2*math.pi*((f-A.get('go',A['f0']))/(2*T)); amp=ru if kind=='watch' else .55
        bob=.030*amp*math.cos(2*ph+.5) if kind=='watch' else .014*math.cos(2*ph); z=-.030-.075*jolt-(.080*ru if kind=='watch' else .035)+bob+.004*math.sin(1.6*t+w[0])
        lean=(3*w[1]*.3+1)+(-7*jolt+13*ru if kind=='watch' else 7)
        R=Rz(y+(7*amp*math.sin(ph) if kind=='watch' else 5*math.sin(ph)))@Rx(lean*.45)@Ry(2.5*amp*math.cos(ph)); M=r.M[r.ix['root']].copy(); M[:3,:3]=R@r.R0[r.ix['root']][:3,:3]; M[:3,3]=[p[0],p[1],root0[2]+z*legs]; r.setm('root',M)
        # turned to the wall while he looks; ducks under the shield while he runs
        wy=math.degrees(math.atan2(wall[0],-wall[1])); rel=(wy-y+180)%360-180; ch=float(np.clip(rel,-34,34))*look*(1-.75*ru); C=Rz(y+ch-9*amp*math.sin(ph))@Rx(lean+5*up*(1-ru)+9*ru)
        for b,k in (('spine05',.15),('spine04',.35),('spine03',.6),('spine02',.85),('spine01',1.)): r.turn(b,slerp(R,C,k))
        hy=float(np.clip(rel*look,-78,78)); back=float(sm(f,A.get('go',99)+4,A.get('go',99)+16)); hy=hy*(1-back*A.get('ahead',.85))+w[2]*5*(1-look)+A.get('glance',0)*(1-look); el=20*look*(1-up)+6*up*(1-back)-3*back+(2*w[3] if kind=='watch' else -2)
        H=Rz(y+hy)@Rx(-el)
        for b,k in (('neck01',.25),('neck02',.5),('neck03',.75),('head',1.)): r.turn(b,slerp(C,H,k))
        # shoulders come up at the blow
        for S,s_ in (('L',1),('R',-1)): r.axis('clavicle.'+S,C@[0,1,0],-s_*(9*jolt+(10*up if S=='L' else 3*up)))
        # legs
        for S,s_ in (('L',1),('R',-1)):
            xy,h,fy,pit,u=st.at(S,f,ru); fy=y+float(np.clip((fy-y+180)%360-180,-38,38)); hp=(.19 if kind=='watch' else .15)*(ru if kind=='watch' else 1)+.05; q=Rz(fy)@Rx(-0.); d=Rz(fy)@[0,-1,0]; F=Rz(fy)@Rx(max(pit,0)+min(pit,0)); an=np.array([xy[0],xy[1],ank])
            if pit>0: an=an+d*ball*(1-math.cos(math.radians(pit)))*(1 if u is None else 0)+np.array([0,0,1])*ball*math.sin(math.radians(pit))*(1 if u is None else max(0,1-2*u)+.0)
            an[2]+=hp*h*(1.25 if u is not None else 1); knee=Rz((fy*.6+y*.4)+s_*6)@[0,-1,0]; hipp=np.array(r.head('upperleg01.'+S)); 
            if legs<1: an=an*legs+np.array([hipp[0],hipp[1],ank])*(1-legs)
            r.limb('upperleg01.'+S,'lowerleg01.'+S,'foot.'+S,an,hipp*.5+an*.5+knee*2); r.turn('foot.'+S,F)
            if pit>12 and u is None:      # the toes stay on the ground when the heel rises
                for q_ in range(1,6): r.turn(f'toe{q_}-1.{S}',Rz(fy)@Rx(pit*.25))
        # right hand: the spear, upright at rest, trailed level while he runs
        Y=Rz(y); tr=float(sm(f,A.get('go',999)-3,A.get('go',999)+9)) if kind=='watch' else 0.; swing=math.sin(ph)
        if kind=='watch': hand=np.array([-.325,-.20,1.10*size])*(1-tr)+np.array([-.375,-.03-.13*swing,.90*size])*tr; th=(2+2*w[4]+7*jolt)*(1-tr)+(66+5*swing)*tr; ti=-3+w[5]*1.5
        else: hand=np.array([-.27,-.25+.02*swing,1.09*size]); th=A.get('tilt',24)+2*swing; ti=-4+w[5]*2
        sp=np.array(r.head('spine03')); o=np.array([p[0],p[1],0.]); hand[2]+=bob*.8-.05*jolt; wr=o+Y@hand+np.r_[(sp-o)[:2]-(Y@[0,.0,0])[:2],0]*.55; Q=Y@Rz(-ti*0)@Ry(ti)@Rx(th); sha=Q@[0,0,1.]; dirn=Q@Rz(-14)@[0,-1.,0]; n=Q@Rz(-14)@[1.,0,0]
        sh=np.array(r.head('upperarm01.R')); r.limb('upperarm01.R','lowerarm01.R','wrist.R',wr-dirn*.02,sh+Y@np.array([-.75,1.1,-.9])); s.tw.append(('R',f,r.soft('R',dirn,n)))
        for k,a in ((2,(52,66,38)),(3,(58,70,40)),(4,(62,72,42)),(5,(64,72,42))): r.curl('R',k,a)
        for k,a in ((1,16),(2,26),(3,26)): r.axis(f'finger1-{k}.R',sha,-a*.8)
        kn=(np.array(r.head('finger3-1.R'))+np.array(r.head('finger4-1.R')))/2; wri=np.array(r.head('wrist.R')); dd=unit(kn-wri); g=wri+dd*(np.linalg.norm(kn-wri)*.93)+n*.030; SP=np.eye(4); SP[:3,:3]=Q; SP[:3,3]=g
        # left arm: the shield, at his side, then against the wall and over the head
        side=float(np.sign((Rz(-A.get('turn',0))@wall)[0])) if kind=='watch' else 1.
        lo=(np.array([.36,-.23,1.08*size]),np.array([.50,.55,.55]),np.array([.86,-.46,.10])) if kind=='watch' else (np.array([.20,-.43,1.24*size]),np.array([.75,.1,.6]),np.array([.32,-.94,.10]))
        hi=(np.array([.26,-.31,1.70*size]),np.array([1.1,-.25,1.15]),np.array([.80,-.18,.58])) if side>0 else (np.array([-.03,-.30,1.80*size]),np.array([.9,-.45,1.55]),np.array([-.42,-.22,.88])); e=up
        wl=lo[0]*(1-e)+hi[0]*e+np.array([.10,-.10,-.0])*math.sin(math.pi*e); po=lo[1]*(1-e)+hi[1]*e; nn=unit(lo[2]*(1-e)+hi[2]*e); wl=wl+[0,0,bob*.8+.10*jolt*(1-e)-.07*ru*0]; wl=o+Y@wl+np.r_[(sp-o)[:2],0]*(.55+.35*e); po=o+Y@po; nn=Y@nn
        r.limb('upperarm01.L','lowerarm01.L','wrist.L',wl,po); a,b=np.array(r.head('lowerarm01.L')),np.array(r.head('wrist.L')); fa=unit(b-a); nn=unit(nn-fa*(nn@fa)); s.tw.append(('L',f,r.soft('L',unit(fa+.05*nn),-nn)))
        for k,c in ((2,(60,75,40)),(3,(64,78,42)),(4,(68,78,42)),(5,(70,78,42))): r.curl('L',k,c)
        r.axis('finger1-1.L',fa,22); r.axis('finger1-2.L',np.cross(fa,nn),18); r.axis('finger1-3.L',np.cross(fa,nn),22)
        X=np.eye(4); X[:3,2]=nn; X[:3,0]=unit(np.cross(fa,nn)); X[:3,1]=np.cross(nn,X[:3,0]); X[:3,3]=a*.42+b*.58+nn*.075
        return [m.copy() for m in r.B],SP,X
    out['rest']=pose(A['f0'],0.)
    for f in range(A['f0'],A['f1']+1): out[f]=pose(f)
    print('twist wanted L',[round(a) for S,f,a in r.tw if S=='L'][1::6],'R',[round(a) for S,f,a in r.tw if S=='R'][1::6]); return r,out
def keys(arm,r,out,A,fit):
    """writes the movement on the bones; 'fit' pictures before f0 the legs step from straight into the first pose"""
    P=arm.pose.bones; prev={}; f0=A['f0']; seq=[(f0-fit-12,out['rest'][0]),(f0-12,out[f0][0])]+[(f,out[f][0]) for f in range(f0,A['f1']+1)]; use=[i for i in range(len(r.names)) if any(np.abs(B[i]-np.eye(4)).max()>1e-5 for _,B in seq)]
    act_=bpy.data.actions.new('act'); arm.animation_data_create(); arm.animation_data.action=act_
    for i in use:
        pb=P[r.names[i]]; pb.rotation_mode='QUATERNION'; q0=None
        for f,B in seq:
            q=Matrix(B[i].tolist()).to_quaternion()
            if q0 is not None and q0.dot(q)<0: q.negate()
            q0=q; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=f+50)
            if r.par[i]<0: pb.location=B[i][:3,3]; pb.keyframe_insert('location',frame=f+50)
    from bpy_extras import anim_utils as au
    cb=au.action_get_channelbag_for_slot(act_,arm.animation_data.action_slot)
    for c in cb.fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
    print('bones moved',len(use),flush=True)
