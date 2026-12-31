"""python fist2.py out.npz slant seed : the wood deep in the hand, every finger round it with all its parts, the thumb across the fingers.   WR=thickness GRIP=start.npz"""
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

from scipy.spatial.transform import Rotation as RO
B=np.array([F(k(f'finger1-{i}')) for i in (1,2,3)]+[F(np.array(P.tail('finger1-3.R')))]); e=np.diff(B,axis=0); ln=np.linalg.norm(e,axis=1); ax0=np.cross(e[0]/ln[0],e[2]/ln[2]); print('thumb parts (mm)',(ln*1000).round(1),'bent at rest',round(math.degrees(math.asin(np.linalg.norm(ax0))),1)); ax0/=np.linalg.norm(ax0)
TR=np.array([.0120,.0108,.0092]); out=np.array([0,1.,0])
def chain(p):
    r=RO.from_rotvec(np.radians(p[:3])); a=r.apply(ax0); q=[B[0],B[0]+r.apply(e[0])]; q.append(q[1]+RO.from_rotvec(a*math.radians(p[3])).apply(r.apply(e[1]))); q.append(q[2]+RO.from_rotvec(a*math.radians(p[3]+p[4])).apply(r.apply(e[2]))); return np.array(q),a

from scipy.optimize import least_squares

import time
TT=np.array([.0120,.0108,.0092]); FF=(2,3,4,5); th=float(sys.argv[2]); s_=np.array([math.cos(math.radians(th)),0,math.sin(math.radians(th))]); RT={f:np.array(grip.RF[f])[T] for f in FF}; KN=np.array([J[f][0]*[k,1,1] for f in FF for k in (.55,.7,.85,1.)])
A0={2:[2,42,72,42],3:[0,48,74,42],4:[-3,52,74,40],5:[-6,54,70,38]}; LO=[-8,8,20,8]; HI=[8,95,112,72]; WRAP=float(os.environ.get('WRAP',3.7))
wood=lambda S,g: np.linalg.norm(np.cross(S-g,s_),axis=1)-WR
uu=np.array([s_[2],0,-s_[0]])
def turn(S,g):      # how far a finger goes round the wood, in radians; 0 if it stays beside or behind it
    a=(S-g)@uu; b=(S-g)[:,1]; return float(np.arctan2(a[:-1]*b[1:]-b[:-1]*a[1:],a[:-1]*a[1:]+b[:-1]*b[1:]).sum())
def fr(p,f,g):
    S_=seg(fk(f,p)); D=wood(S_,g)-RT[f]; return np.concatenate([150*np.minimum(D[4:],0),[22*max(0,D[3:9].min()),26*max(0,D[9:18].min()),26*max(0,D[20:].min()),30*max(0,D[-1]-.0005),22*max(0,D[-4]-.0005)],[.0016*(p[1]-A0[f][1]),.0016*(p[2]-A0[f][2]),.0040*(p[3]-.52*p[2]),.012*(p[0]-A0[f][0]),.55*max(0,WRAP-turn(S_,g))]])
def solve_f(f,g,p0=None):
    best=None
    for q in ([A0[f],[A0[f][0],20,60,45]] if p0 is None else [p0,A0[f]]):
        o=least_squares(fr,np.clip(q,np.array(LO)+.1,np.array(HI)-.1),args=(f,g),bounds=(LO,HI),x_scale=[3,10,10,10],diff_step=1e-4,max_nfev=14)
        if best is None or o.cost<best.cost: best=o
    return best
def total(q,full=False):
    g=np.array([q[0],q[1],0]); K=wood(KN,g)-.0125; o={f:solve_f(f,g) for f in FF}; c=sum(k.cost for k in o.values())+.5*((150*np.minimum(K,0))**2).sum()+.5*(16*max(0,K.min()))**2; return (c,g,o,K) if full else c
t0=time.time(); r=differential_evolution(total,[(.050,.105),(.026,.046)],maxiter=int(os.environ.get('IT',7)),popsize=7,seed=int(sys.argv[3]),polish=False); c,g,o,K=total(r.x,True); print('cost',round(c,4),'g',g.round(4),'palm free',round(K.min()*1000,1),'seconds',round(time.time()-t0))
X={f:o[f].x.copy() for f in FF}
for it in range(3):      # neighbours lie side by side, not in each other
    for a,b in ((3,2),(3,4),(4,5)):
        Sa=seg(fk(a,X[a]))
        def rr(p,b=b,Sa=Sa,a=a): E=np.linalg.norm(seg(fk(b,p))[:,None]-Sa[None],axis=2)-RT[b][:,None]-RT[a][None]; e=E[6:].min(1); return np.concatenate([fr(p,b,g),90*np.minimum(e+.0012,0),[14*max(0,e[3:12].min()-.0005),10*max(0,e[13:].min()-.001)]])
        X[b]=least_squares(rr,X[b],bounds=(LO,HI),x_scale=[3,10,10,10],diff_step=1e-4,max_nfev=30).x
for f in FF: D=wood(seg(fk(f,X[f])),g)-RT[f]; print(f,X[f].round().tolist(),'free of the wood, three parts',[round(float(D[k].min()*1000),1) for k in (slice(3,9),slice(9,18),slice(18,27))],'round it',round(math.degrees(turn(seg(fk(f,X[f])),g))))
q=np.mean([np.array(J[f][0]) for f in FF],0); g=g-s_*((g-q)@s_)
# the thumb: across the outside of the first and second finger, or along the wood
SF=np.concatenate([seg(fk(f,X[f])) for f in FF]); RR=np.concatenate([RT[f] for f in FF]); mid=fk(2,X[2])[2]*.5+fk(2,X[2])[3]*.5; mid3=fk(3,X[3])[2]*.5+fk(3,X[3])[3]*.5; far=lambda m: (lambda v: v/np.linalg.norm(v))((m-g)-s_*((m-g)@s_)); goal=(mid*.45+mid3*.55)+far(mid)*.0185
def tc(p):
    Q,a=chain(p); S=seg(Q); D=wood(S,g)-TT[T]; E=(np.linalg.norm(S[:,None]-SF[None],axis=2)-TT[T][:,None]-RR[None]).min(1); return 9000*((np.minimum(D[10:],0)**2).sum()+(np.minimum(E[11:],0)**2).sum())+70*np.linalg.norm((Q[2]*.35+Q[3]*.65)-goal)**2+90*(max(0,E[19:].min())**2+max(0,min(D[9:18].min(),E[9:18].min()))**2)+.004*max(0,.6+turn(S[4:],g))**2+6e-7*(p[:3]**2).sum()+2e-6*(max(0,p[3]-50)**2+max(0,p[4]-65)**2+min(0,p[3])**2+min(0,p[4])**2)
u=differential_evolution(tc,[(-75,75)]*3+[(-8,65),(-8,80)],maxiter=170,popsize=14,seed=3,tol=1e-10); Q,a=chain(u.x); S=seg(Q); D=wood(S,g)-TT[T]; E=(np.linalg.norm(S[:,None]-SF[None],axis=2)-TT[T][:,None]-RR[None]).min(1); print('thumb',u.x.round().tolist(),'cost',round(u.fun,5),'wood',[round(float(D[T==i].min()*1000),1) for i in (0,1,2)],'fingers',[round(float(E[T==i].min()*1000),1) for i in (0,1,2)],'tip from goal',round(float(np.linalg.norm(Q[3]-goal)*1000)))
y=dict(z); y['g']=g; y['th']=math.radians(th); y['t']=np.radians(u.x[:3]); y['ta']=ax0; y['tb']=np.radians(u.x[3:])
for f in FF: y['s%d'%f]=X[f][0]; y['c%d'%f]=X[f][1:]
np.savez(sys.argv[1],**y)
