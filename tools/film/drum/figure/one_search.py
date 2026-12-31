"""python one_search.py part n : the arms at the one drum with the straightest wrists"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import math, time, numpy as np, common, mh, men, body, d_pose, grip, swing
common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v); rng=np.random.default_rng(int(sys.argv[1])); t0=time.time(); best=[]
T=(0,24,33,40,46,48,56,84,90,94)
def ev(p):
    swing.SIDE=dict(R=p[0],L=p[0]+.03); swing.ROLL,swing.ELX,swing.ELY,swing.OPEN,swing.TOP=p[1:6]; b=[]; ms=0
    for f in T:
        C=swing.stance(f/24); P,G=grip.take(arm,C); q=lambda x: np.array(P.head(x+'.R')); a=q('wrist')-q('lowerarm01'); h=(q('finger3-1')+q('finger4-1'))/2-q('wrist'); b.append(math.degrees(math.acos(np.clip(a@h/np.linalg.norm(a)/np.linalg.norm(h),-1,1)))); ms+=C['miss']['R']
        E=[np.array(G[S][0]+G[S][1]*k) for S in 'R' for k in (-.09,.4)]; hc=np.array(P.head('head'))+[0,-.03,.12]; near=np.linalg.norm(E[0]+(E[1]-E[0])*np.linspace(0,1,30)[:,None]-hc,axis=1).min(); ms+=max(0,.21-near)*3+max(0,.05+float(E[1][0]))*2+max(0,float(E[0][0])+.70 and -.62-float(E[0][0]))*1
    b=np.array(b); return float((b**2).mean()**.5+.4*b.max()+2000*ms),b.round()
lo=np.array([.3,-50,-.2,-.4,-.3,-40]); hi=np.array([1.3,50,1.6,.8,1.2,90]); x=np.array([.4,0,.2,.25,.62,40.]); c,b=ev(x); print('now',round(c),b); s=.35
while time.time()-t0<80:
    y=np.clip(x+rng.normal(0,1,6)*(hi-lo)*s*(rng.random(6)<.6),lo,hi); cy,by=ev(y)
    if cy<c: c,x,b=cy,y,by; s=min(.35,s*1.1)
    else: s=max(.02,s*.985)
print('BEST',round(c,1),'SIDE ROLL ELX ELY OPEN TOP',x.round(2).tolist(),b.tolist())
