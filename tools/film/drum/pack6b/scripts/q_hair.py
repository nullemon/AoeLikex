"""Her hair: combed back from the brow over the skull to a knot low at the back; loose strands at the temple."""
import numpy as np, common, hair
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def tied(D,L,M,n=42000,seed=4,grey=.05,only_front=False):
    P,N,R,T=D; rng=np.random.default_rng(seed); ey=np.array(L['leye']); H=np.array(M)[:3,:3]; t0=np.array(M)[:3,3]
    ax=np.abs(R[:,0]); z=R[:,2]-ey[2]; y=R[:,1]-ey[1]
    line=np.interp(y,[-.01,.01,.03,.05,.07,.085,.100,.125,.15,.20],[.060,.060,.057,.050,.034,.012,.020,.030,-.03,-.055])-.10*np.clip(ax-.02,0,.03)*(y<.03)
    m=hair.sm(z-line,-.003,.005)*(z>-.07)*(ax<.12)*(1-((ax>.068)&(y>.082)&(y<.135)&(z<.035)))
    m=m*(1+2.2*(y<.075))*(1+2.5*(ax<.006)*(y<.12)); r,nn,q=hair.sample(D,m,n,rng); tree=BVHTree.FromPolygons(R.tolist(),T.tolist())
    top=R[(ax<.1)&(z>-.02)]; bun=np.array([0,top[:,1].max()+.004,ey[2]-.012]); k=26; X=q.copy(); out=[X]; lift=.0012+.0065*rng.random(n)**1.4
    d0=np.linalg.norm(bun-q,axis=1); step=np.maximum(d0*1.6,.02)/(k-1); wob=rng.normal(0,.10,(n,3)); cur=X.copy(); dirs=None
    for i in range(1,k):
        to=bun-cur; dist=np.linalg.norm(to,axis=1); d=to/np.maximum(dist,1e-6)[:,None]; d=d+np.c_[0*d[:,0],np.full(n,.25)*(cur[:,1]<bun[1]-.06),.35*(cur[:,1]<bun[1]-.08)*(np.abs(cur[:,0])>.045)]+wob*(1-i/k)
        fz=np.clip((.060-np.abs(cur[:,0]))/.03,0,1)*np.clip((bun[1]-.075-cur[:,1])/.045,0,1); d=d+np.c_[np.where(q[:,0]>=0,1.,-1.)*1.55*fz,-.15*fz,-.25*fz]
        new=cur+d/np.linalg.norm(d,axis=1)[:,None]*np.minimum(step,dist*.8+1e-5)[:,None]; h=np.minimum(1,i/4)*lift
        for j in range(n):
            loc,no,_,_=tree.find_nearest(Vector(new[j])); new[j]=np.array(loc)+np.array(no)*h[j]
        cur=new; out.append(cur.copy())
    Q=np.stack(out,1)@H.T+t0; dk=hair.hairmat('q_dark',.985,.22,.28,.10); gr=hair.hairmat('q_grey',.15,.2,.35,.3); g=rng.random(n)<grey; O=[]
    for tag,s,mt in (('d',~g,dk),('g',g,gr)): O.append(hair.curves('qhair'+tag,Q[s],rng.uniform(.000045,.00007,s.sum()),mt,.6))
    # loose strands at the temples, bent by wind
    w=np.exp(-((ax-.062)/.012)**2-((z-line)/.008)**2)*(y<.08); r,nn,q=hair.sample(D,w,150,rng); s=np.sign(q[:,0]); comb=hair.norm(np.c_[s*.25,.45+0*s,-1+0*s]+rng.normal(0,.18,(150,3)))@H.T
    O.append(hair.curves('qloose',hair.grow(r,nn,comb,rng.uniform(.02,.09,150),rng,18,.35,.05,.30,clump=9,clumpk=.5),rng.uniform(.00003,.00005,150),dk,.2))
    # the knot
    c=bun+np.array([0,.022,0]); K=[]; m_=7000; a=rng.random(m_)*6.28; tt=np.linspace(0,1,30)
    rr=.026*np.sqrt(rng.uniform(.55,1,m_)); hz=rng.uniform(-1,1,m_); an=a[:,None]+tt[None]*4.2; p=np.stack([rr[:,None]*np.sqrt(1-.55*hz[:,None]**2)*np.cos(an),hz[:,None]*.020+.004*np.sin(an*2),rr[:,None]*np.sqrt(1-.55*hz[:,None]**2)*np.sin(an)],2)+c
    O.append(hair.curves('qknot',p@H.T+t0,.00006,dk,.8)); return O
