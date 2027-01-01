"""python bake.py <rider> : cloth of the rider's flag on its true, leaning, galloping pole -> flag<rider>.npz (points in the frame that runs with the horse)"""
from geo import *; import time; from scipy.spatial import cKDTree; import opening_cloth as OC
i=int(sys.argv[1]) if __name__=='__main__' else 3; SEED={3:int(os.environ.get('SEED',53)),7:57}[i]; VXS={3:8.06,7:8.04}; VX=VXS[i]; DOWNS={3:.66,7:.25}; DOWN=DOWNS[i]; SIZE={3:(1.64,1.06),7:(2.20,1.34)}; LONG,HIGH=SIZE[i]; NU,NV=67,45; TOPGAP=.06
def top(t): M=pole(i,t); u=M[:3,2]/np.linalg.norm(M[:3,2]); return (M@[0,0,Z['p%d'%i]-DOWN,1])[:3]-[VX*t,0,0],u
W=OC.Wind((-8.6,.9,0),float(os.environ.get('GUST',.13)),SEED); foot=np.mean([top(k/24)[0] for k in range(96)],0)
if __name__=='__main__':
    class Fl(F.Flag):
        def pole(s,t): return np.zeros(3)
        def tie(s,t): a,u=top(t); z=s.rest[s.pins][:,2]; z=-TOPGAP+(z-z[0])*(1-s.slack); return a+z[:,None]*u+np.array([-.020,0,0])
    f=Fl(foot=(foot[0],foot[1],foot[2]-3),top=3.,long=LONG,high=HIGH,end=.58,cut=.13,kg=float(os.environ.get('KG',.24)),wind=W,seed=SEED,nu=NU,nv=NV,ties=NV,slack=.0,live=float(os.environ.get('LIVE',.42))); c=f.c; R=.030; I=np.arange(NU*NV); mat=np.stack([I//NV,I%NV],1); pair=[np.zeros((0,2),int),0]
    def own(P,old):
        if pair[1]%3==0: q=cKDTree(P).query_pairs(R+.03,output_type='ndarray'); pair[0]=q[np.abs(mat[q[:,0]]-mat[q[:,1]]).max(1)>2]
        pair[1]+=1; q=pair[0]
        if len(q):
            e=P[q[:,0]]-P[q[:,1]]; l=np.linalg.norm(e,axis=1)+1e-9; h=l<R
            if h.any(): q=q[h]; m=e[h]*((R-l[h])/l[h]*.5)[:,None]; P=P.copy(); n=np.maximum(np.bincount(q.ravel(),minlength=len(P)),1)**.5; np.add.at(P,q[:,0],m/n[q[:,0],None]); np.add.at(P,q[:,1],-m/n[q[:,1],None])
        return P
    def stick(P,old):
        a,u=top(c.t); r=P-a; z=r@u; e=r-z[:,None]*u; l=np.linalg.norm(e,axis=1)+1e-9; h=(l<.034)&(z<.05)&(mat[:,0]>2); P=P.copy(); P[h]+=(e*((.034-l)/l)[:,None])[h]; return P
    c.hits+=[own,stick]; k0=-50; t=k0/24; a,u=top(t); P=f.rest*[-.8,1,1]; P[:,1]+=.06*np.sin(P[:,0]*7+2*P[:,2])*np.clip(-P[:,0]*3,0,1); c.P=P-[0,0,f.rest[f.pins][0,2]]+a+[-.02,0,-TOPGAP]; c.P[f.pins]=f.tie(t); c.goal=c.P.copy(); c.t=t; O=[]; t0=time.time()
    for k in range(k0+1,98):
        t=k/24; G=c.goal.copy(); G[f.pins]=f.tie(t); c.step(1/24,34,f.air,G)
        if k>=-1: O.append(c.P.copy())
        if k%24==0: print(k,round(time.time()-t0),flush=True)
    np.savez_compressed('flag%d.npz'%i,P=np.array(O,'f'),uv=f.uv,rest=f.rest)
