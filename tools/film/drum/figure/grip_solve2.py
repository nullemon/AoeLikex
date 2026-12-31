"""A fist that really closes: every finger hugs the wood and lies beside its neighbour (the first solution was spread like a claw).   python grip_solve2.py -> grip.npz (keeps the stick's place, new bends and spreads)"""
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
WR=.0136; T=np.repeat([0,1,2],9); done={}
def dist(f,q): S=seg(q); r=S-g; return np.linalg.norm(np.cross(r,s),axis=1)-WR-np.array(grip.RF[f])[T],S
def cost(p,f,near):
    q=fk(f,p); D,S=dist(f,q); m=T>0; c=9000*(np.minimum(D[3:],0)**2).sum()+ 60*(np.maximum(D[m],0)**2).sum()+25*(np.maximum(D[4:9],0)**2).sum()+4e-6*(p[3]-.62*p[2])**2+3e-6*p[0]**2
    if near is not None:      # beside its neighbour: touching, not through
        o,rs=near; E=np.linalg.norm(S[:,None]-seg(o)[None],axis=2).min(1); g0=np.array(grip.RF[f])[T]+np.array(rs)[T]-.0008; c+=6000*(np.minimum(E[5:]-g0[5:],0)**2).sum()+70*(np.maximum(E[5:]-g0[5:]-.001,0)**2).sum()
    return c
for f,o,lim in ((3,None,(-2,3)),(2,3,(-6,24)),(4,3,(-14,14)),(5,4,(-20,14))):
    r=differential_evolution(cost,[lim,(15,95),(20,110),(8,75)],args=(f,(done[o][1],grip.RF[o]) if o else None),maxiter=160,popsize=16,seed=2,tol=1e-9); q=fk(f,r.x); done[f]=(r.x,q); D,S=dist(f,q); print(f,'spread and bends',r.x.round(0),'from the wood, three parts (mm)',[round(float(D[T==i].min())*1000,1) for i in range(3)],'along the wood',[round(float((p-g)@s)*1000) for p in q])
for f in (2,3,4,5): z['c%d'%f]=done[f][0][1:]; z['s%d'%f]=done[f][0][0]
np.savez(os.path.join(_h,'grip_new.npz'),**z)
