"""python one_search.py seed [seconds] : the arms at the one drum: straight wrists, stick and forearm in one line seen from above.   GRIP=file.npz"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import math, time, numpy as np, common, mh, men, body, d_pose, grip, swing, strong
common.reset(); strong.on(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v); rng=np.random.default_rng(int(sys.argv[1])); t0=time.time(); lim=float(sys.argv[2]) if len(sys.argv)>2 else 70
T=(4,24,31,34,40,46,48,50,56,96); N=('SIDE','ROLL','TOP','OPEN','ELX','ELY','UX','UY','INW'); ang=lambda a,b: math.degrees(math.acos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1)))
def ev(p):
    for n,x in zip(N,p): setattr(swing,n,float(x))
    swing.SIDE=dict(R=p[0],L=p[0]+.02); B=[];A=[];E=[]; ms=0
    for f in T:
        C=swing.stance(f/24); P,G=grip.take(arm,C); q=lambda x: np.array(P.head(x+'.R')); a=q('wrist')-q('lowerarm01'); u=q('lowerarm01')-q('upperarm01'); h=(q('finger3-1')+q('finger4-1'))/2-q('wrist'); s=np.array(G['R'][1]); B.append(ang(a,h)); A.append(ang(a*[1,1,0],s*[1,1,0])); E.append(ang(u,a)); ms+=C['miss']['R']
        k=[np.array(G['R'][0]+G['R'][1]*x) for x in np.linspace(-.09,.4,24)]; hc=np.array(P.head('head'))+[0,-.03,.12]; ms+=max(0,.20-min(np.linalg.norm(x-hc) for x in k))*3+max(0,.05+k[-1][0])*2+max(0,q('lowerarm01')[0]+.25)*.6+max(0,-.40-q('lowerarm01')[0])*.25*(q('lowerarm01')[2]<1.35)
    b,a_=np.array(B),np.array(A); c=(b**2).mean()**.5+.35*b.max()+float(os.environ.get('LINE',.45))*np.mean([a_[0],a_[1],a_[6],a_[7]])+.10*E[4]+.06*E[6]+2000*ms; return float(c),(b.round(),a_.round(),np.array(E).round(),round(ms*1000,1))
lo=np.array([.02,float(os.environ.get('RMIN',-35)),-60,-.4,-.4,-.4,-.2,-1.4,-.08]); hi=np.array([.32,float(os.environ.get('RMAX',40)),60,.4,1.2,1.4,1.6,.6,.12]); x=np.array([.17,0,0,0,.2,.3,.6,-.6,.03]); c,b=ev(x); s=.35
while time.time()-t0<lim:
    y=np.clip(x+rng.normal(0,1,9)*(hi-lo)*s*(rng.random(9)<.5),lo,hi); cy,by=ev(y)
    if cy<c: c,x,b=cy,y,by; s=min(.35,s*1.1)
    else: s=max(.02,s*.987)
print('BEST',round(c,1),x.round(2).tolist()); print('  wrist',b[0].tolist()); print('  from above',b[1].tolist()); print('  elbow',b[2].tolist(),'miss',b[3])
