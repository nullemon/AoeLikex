"""python bake.py <rider> : cloth of the rider's flag on its true, leaning, galloping pole -> flag<rider>.npz (points in the frame that runs with the horse)"""
from geo import *; import time; from scipy.spatial import cKDTree; import opening_cloth as OC
i=3; SEED={3:int(os.environ.get('SEED',53)),7:57}[i]; VXS={3:8.06,7:8.04}; VX=5.9534; DOWNS={3:.66,7:.25}; DOWN=.03; SIZE={3:(1.95,1.22)}; LONG,HIGH=SIZE[i]; NU,NV=67,45; TOPGAP=.06
PF=np.load(os.path.dirname(os.path.abspath(__file__))+'/pfort.npz')
def pole_f(t):
    f=t*24+60; A=PF['m']; k=int(np.clip(np.floor(f),0,len(A)-2)); g=f-k; M=A[k]*(1-g)+A[k+1]*g; u,_,v=np.linalg.svd(M[:3,:3]); M=M.copy(); M[:3,:3]=u@v; return M
def top(t): M=pole_f(t); u=M[:3,2]/np.linalg.norm(M[:3,2]); return (M@[0,0,PF['p']-DOWN,1])[:3]-[VX*t,0,0],u
W=OC.Wind((-4.2,-8.6,-.3),float(os.environ.get('GUST',.09)),SEED); foot=np.mean([top(k/24)[0] for k in range(144)],0)
if __name__=='__main__':
    class Fl(F.Flag):
        def pole(s,t): return np.zeros(3)
        def tie(s,t): a,u=top(t); z=s.rest[s.pins][:,2]; z=-TOPGAP+(z-z[0])*(1-s.slack); return a+z[:,None]*u+np.array([-.018,-.008,0])
    f=Fl(foot=(foot[0],foot[1],foot[2]-3),top=3.,long=LONG,high=HIGH,end=.58,cut=.13,kg=float(os.environ.get('KG',.42)),wind=W,seed=SEED,nu=NU,nv=NV,ties=NV,slack=.0,live=float(os.environ.get('LIVE',.34))); c=f.c; R=.030; I=np.arange(NU*NV); mat=np.stack([I//NV,I%NV],1); pair=[np.zeros((0,2),int),0]
    def own(P,old):
        if pair[1]%3==0: q=cKDTree(P).query_pairs(R+.03,output_type='ndarray'); pair[0]=q[np.abs(mat[q[:,0]]-mat[q[:,1]]).max(1)>2]
        pair[1]+=1; q=pair[0]
        if len(q):
            e=P[q[:,0]]-P[q[:,1]]; l=np.linalg.norm(e,axis=1)+1e-9; h=l<R
            if h.any(): q=q[h]; m=e[h]*((R-l[h])/l[h]*.5)[:,None]; P=P.copy(); n=np.maximum(np.bincount(q.ravel(),minlength=len(P)),1)**.5; np.add.at(P,q[:,0],m/n[q[:,0],None]); np.add.at(P,q[:,1],-m/n[q[:,1],None])
        return P
    def stick(P,old):
        a,u=top(c.t); r=P-a; z=r@u; e=r-z[:,None]*u; l=np.linalg.norm(e,axis=1)+1e-9; h=(l<.034)&(z<.05)&(mat[:,0]>2); P=P.copy(); P[h]+=(e*((.034-l)/l)[:,None])[h]; return P
    c.hits+=[own,stick]; k0=-50; t=k0/24; a,u=top(t); q=f.rest[:,0]; P=np.stack([-.44*q,-.86*q+.04*np.sin(q*7),f.rest[:,2]],1); c.P=P-[0,0,f.rest[f.pins][0,2]]+a+[-.02,0,-TOPGAP]; c.P[f.pins]=f.tie(t); c.goal=c.P.copy(); c.t=t; O=[]; t0=time.time()
    for k in range(k0+1,147):
        t=k/24; G=c.goal.copy(); G[f.pins]=f.tie(t); c.step(1/24,34,f.air,G)
        if k>=-1: O.append(c.P.copy())
        if k%24==0: print(k,round(time.time()-t0),flush=True)
    np.savez_compressed('flagfort.npz',P=np.array(O,'f'),uv=f.uv,rest=f.rest)
