"""The thumb of the fist: it goes round the wood and closes over the first finger, inside what a real joint can do.   python thumb_solve.py -> grip_new.npz (adds t: turn of the first joint, ta: axis, tb: two bends)"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from scipy.optimize import differential_evolution
import grip,pose,mh,men,body,common
z=dict(np.load(grip.FILE)); common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); b,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v); P=pose.Poser(arm)
k=lambda q: np.array(P.head(q+'.R')); w=k('wrist'); d=(k('finger3-1')+k('finger4-1'))/2-w; d/=np.linalg.norm(d); ac=k('finger2-1')-k('finger5-1'); n=-np.cross(d,ac); n/=np.linalg.norm(n); cx=np.cross(d,n); x=cx if cx@ac>0 else -cx
M=np.array([d,n,x]); F=lambda p: M@(p-w); J={f:np.array([F(k(f'finger{f}-{i}')) for i in (1,2,3)]+[F(np.array(P.tail(f'finger{f}-3.R')))]) for f in (2,3,4,5)}
AX=M@cx; N=np.array([0,1.,0]); g=z['g']; s=np.array([math.cos(float(z['th'])),0,math.sin(float(z['th']))]); hand=np.linalg.det(M)      # the frame may be a mirror: then turns go the other way
def R(ax,a): a=a*hand; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def fk(f,p):
    S=R(N,math.radians(p[0])); q=[J[f][0]]; t=0
    for i in range(3): t+=math.radians(p[1+i]); q.append(q[-1]+R(AX,t)@S@(J[f][i+1]-J[f][i]))
    return np.array(q)
def seg(q): return np.concatenate([q[j]+(q[j+1]-q[j])*np.linspace(0,1,9)[:,None] for j in range(3)])
WR=float(os.environ.get('WR',.0136)); T=np.repeat([0,1,2],9); done={}
def dist(f,q): S=seg(q); r=S-g; return np.linalg.norm(np.cross(r,s),axis=1)-WR-np.array(grip.RF[f])[T],S
def cost(p,f,near):
    q=fk(f,p); D,S=dist(f,q); m=T>0; c=9000*(np.minimum(D[3:],0)**2).sum()+ 60*(np.maximum(D[m],0)**2).sum()+25*(np.maximum(D[4:9],0)**2).sum()+4e-6*(p[3]-.62*p[2])**2+3e-6*p[0]**2
    if near is not None:      # beside its neighbour: touching, not through
        o,rs=near; E=np.linalg.norm(S[:,None]-seg(o)[None],axis=2).min(1); g0=np.array(grip.RF[f])[T]+np.array(rs)[T]-.0008; c+=6000*(np.minimum(E[5:]-g0[5:],0)**2).sum()+70*(np.maximum(E[5:]-g0[5:]-.001,0)**2).sum()
    return c

if 's2' not in z:      # first the fingers, one after the other: each bends and spreads until it lies on the wood and beside its neighbour
    near=None
    for f in (2,3,4,5):
        c0=z['c%d'%f]; r=differential_evolution(cost,[(-12,12),(5,95),(15,105),(5,70)],args=(f,near),x0=np.r_[0,np.clip(c0,[5,15,5],[95,105,70])],maxiter=300,popsize=16,seed=2,tol=1e-9); z['s%d'%f]=r.x[0]; z['c%d'%f]=r.x[1:]; q=fk(f,r.x); D_,_=dist(f,q); near=(q,grip.RF[f]); print('finger',f,r.x.round(),'cost',round(r.fun,4),'free of the wood (mm)',[round(D_[T==i].min()*1000,1) for i in (0,1,2)])

from scipy.spatial.transform import Rotation as RO
B=np.array([F(k(f'finger1-{i}')) for i in (1,2,3)]+[F(np.array(P.tail('finger1-3.R')))]); e=np.diff(B,axis=0); ln=np.linalg.norm(e,axis=1); ax0=np.cross(e[0]/ln[0],e[2]/ln[2]); print('thumb parts (mm)',(ln*1000).round(1),'bent at rest',round(math.degrees(math.asin(np.linalg.norm(ax0))),1)); ax0/=np.linalg.norm(ax0)
FI={f:fk(f,np.r_[z['s%d'%f],z['c%d'%f]]) for f in (2,3,4,5)}; FS={f:seg(FI[f]) for f in FI}; FR={f:np.array(grip.RF[f])[T] for f in FI}; TR=np.array([.0120,.0108,.0092]); out=np.array([0,1.,0])
def chain(p):
    r=RO.from_rotvec(np.radians(p[:3])); a=r.apply(ax0); q=[B[0],B[0]+r.apply(e[0])]; q.append(q[1]+RO.from_rotvec(a*math.radians(p[3])).apply(r.apply(e[1]))); q.append(q[2]+RO.from_rotvec(a*math.radians(p[3]+p[4])).apply(r.apply(e[2]))); return np.array(q),a
def gaps(q):
    S=seg(q); r=S-g; D=np.linalg.norm(np.cross(r,s),axis=1)-WR-TR[T]; E=np.stack([(np.linalg.norm(S[:,None]-FS[f][None],axis=2)-TR[T][:,None]-FR[f][None]).min(1) for f in (2,3,4,5)]); return S,D,E
WO=float(os.environ.get('OVER',0)); dd=FI[2][3]-FI[2][2]; dd/=np.linalg.norm(dd); rad=(FI[2][2]+FI[2][3])/2-g; rad=rad-s*(rad@s); rad/=np.linalg.norm(rad); goal=(FI[2][2]*.45+FI[2][3]*.55)+rad*.0185*WO; print('from the thumb root to the goal (mm)',round(float(np.linalg.norm(goal-B[0]))*1000),'reach',round(float(ln.sum())*1000))
def cost(p):
    q,a=chain(p); S,D,E=gaps(q); m=T>0; mid=(q[2]+q[3])/2;
    if os.environ.get('HUG'):      # the thumb lies round the wood, no light between them, its tip on or beside the first finger
        c=9000*((np.minimum(D[10:],0)**2).sum()+(np.minimum(E[:,10:],0)**2).sum())+90*(np.maximum(D[13:],0)**2).sum()+30*np.maximum(E[0,20:].min()-.001,0)**2*9+7e-7*(p[:3]**2).sum()+2e-6*(max(0,p[3]-45)**2+max(0,p[4]-60)**2)+2e-6*(min(0,p[3]-8)**2+min(0,p[4]-8)**2); return c
    pen=9000*((np.minimum(D[12:],0)**2).sum()+(np.minimum(E[:,12:],0)**2).sum()); touch=np.minimum(D,E.min(0)); return pen+60*(np.maximum(touch[18:],0)**2).sum()+(60*np.linalg.norm(q[3]-goal)**2 if WO else 14*np.linalg.norm(mid-goal)**2)+7e-7*(p[:3]**2).sum()+2e-6*(max(0,p[3]-35)**2+max(0,p[4]-45)**2)
r=differential_evolution(cost,[(-70,70)]*3+[(-10,60),(-10,75)],maxiter=260,popsize=18,seed=3,tol=1e-10); q,a=chain(r.x); S,D,E=gaps(q); print('turn',r.x[:3].round(),'size',round(float(np.linalg.norm(r.x[:3]))),'bends',r.x[3:].round(),'cost',r.fun); print('free of the wood (mm)',[round(D[T==i].min()*1000,1) for i in (0,1,2)],'of the fingers',{f:round(E[j,9:].min()*1000,1) for j,f in enumerate((2,3,4,5))},'middle of the end part from the goal',round(np.linalg.norm((q[2]+q[3])/2-goal)*1000,1))
print('hand',hand); z['t']=np.radians(r.x[:3]); z['ta']=ax0; z['tb']=np.radians(r.x[3:]); np.savez(os.path.join(_h,os.environ.get('OUT','grip_new.npz')),**z)
