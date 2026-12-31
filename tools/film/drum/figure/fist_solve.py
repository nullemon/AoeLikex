"""fist_solve.py : a true closed fist (knuckles in a row, all fingers wrapped). GRIP=start.npz python fist_solve.py out.npz slant.   Before: From the good closed fist the stick is turned slowly in the hand (towards the line of the forearm); all fingers and the thumb follow, step by step.   GRIP=start.npz python grip_follow.py out_ 58 54 50 46 42"""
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
TT=np.array([.0120,.0108,.0092]); FF=(2,3,4,5); th0=math.degrees(float(z['th'])); A0=np.array([3,60,84,34, 0,66,86,36, -4,68,86,38, -8,66,82,36.]); T0=np.r_[np.degrees(z['t']),np.degrees(z['tb'])]; x0=np.r_[z['g']*1000,A0,T0]; print('start',round(th0,1),A0.round(),T0.round())
RT={f:np.array(grip.RF[f])[T] for f in FF}; KN=np.array([J[f][0]*[k,1,1] for f in FF for k in (.6,.8,1.)])
def res(x,th,parts=False):
    g_=x[:3]/1000; s_=np.array([math.cos(math.radians(th)),0,math.sin(math.radians(th))]); wood=lambda S: np.linalg.norm(np.cross(S-g_,s_),axis=1)-WR; r=[]; S={}; info={}
    for i,f in enumerate(FF):
        p=x[3+4*i:7+4*i]; S[f]=seg(fk(f,p)); D=wood(S[f])-RT[f]; r+=[95*np.minimum(D[3:],0),[9*max(0,D[9:18].min()),9*max(0,D[18:].min()),5*max(0,D[3:9].min())],.0042*(p-A0[4*i:4*i+4])*[1.6,1,1,.8],[.0008*(p[3]-.62*p[2])],.02*np.minimum(p[1:]-[0,12,6],0),.02*np.maximum(p[1:]-[88,105,70],0)]; info[f]=[round(float(D[k].min()*1000),1) for k in (slice(0,9),slice(9,18),slice(18,27))]
    for a,b in ((2,3),(3,4),(4,5)): E=np.linalg.norm(S[a][:,None]-S[b][None],axis=2)-RT[a][:,None]-RT[b][None]; e=E[5:].min(1); r+=[80*np.minimum(e+.0008,0),[7*max(0,e[4:].min()-.001),5*max(0,e[13:].min()-.002)]]
    K=wood(KN)-.0125; r+=[60*np.minimum(K,0),[4*max(0,K.min())]]
    t=x[19:]; q,a=chain(t); Q=seg(q); D=wood(Q)-TT[T]; E=np.stack([(np.linalg.norm(Q[:,None]-S[f][None],axis=2)-TT[T][:,None]-RT[f][None]).min(1) for f in FF]); r+=[95*np.minimum(D[11:],0),95*np.minimum(E[:,11:].ravel(),0),[9*max(0,D[9:18].min()),9*max(0,E[0,18:].min()),5*max(0,D[18:].min()-.004)],.0010*(t-T0),.02*np.minimum(t[3:]+5,0)]; info['thumb']=[round(float(D[9:].min()*1000),1),round(float(E.min()*1000),1)]
    return (np.concatenate([np.ravel(k) for k in r]),info) if parts else np.concatenate([np.ravel(k) for k in r])

th=float(sys.argv[2]); best=None
for gx in (.055,.068,.080):
    for gy in (.022,.030):
        for dt in (0,40):
            y0=x0.copy(); y0[:3]=[gx*1000,gy*1000,-12]; y0[19]+=dt*.5; o=least_squares(res,y0,args=(th,),x_scale=np.r_[np.full(3,3.),np.full(16,8.),np.full(5,8.)],diff_step=1e-4,max_nfev=40)
            if best is None or o.cost<best.cost: best=o
x=best.x; i=res(x,th,True)[1]; s_=np.array([math.cos(math.radians(th)),0,math.sin(math.radians(th))]); g=x[:3]/1000; q=np.mean([np.array(J[f][0]) for f in FF],0); g=g-s_*((g-q)@s_)      # middle of the hold lies under the middle of the knuckles
print('slant',th,'cost',round(best.cost,4),'g',g.round(4),'free',i); print(x[3:19].reshape(4,4).round().tolist(),'thumb',x[19:].round().tolist()); y=dict(z); y['g']=g; y['th']=math.radians(th)
for k,f in enumerate(FF): y['s%d'%f]=x[3+4*k]; y['c%d'%f]=x[4+4*k:7+4*k]
y['t']=np.radians(x[19:22]); y['tb']=np.radians(x[22:]); np.savez(sys.argv[1],**y)
