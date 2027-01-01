import sys; w=sys.argv[1]; sys.argv=['x']
import numpy as np; from geo import *; from scipy.spatial import cKDTree
if w=='fort': import bake_fort as B
else: import bake as B
NU,NV=B.NU,B.NV; P_=np.load('flag%s.npz'%w)['P'].astype(float); I=np.arange(NU*NV).reshape(NU,NV); a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel(); T=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; E=np.r_[np.c_[I[:-1].ravel(),I[1:].ravel()],np.c_[I[:,:-1].ravel(),I[:,1:].ravel()]]
def cross(P):
    A,Q=P[E[:,0]],P[E[:,1]]; L=cKDTree(P[T].mean(1)).query_ball_point((A+Q)/2,.045); k=np.repeat(np.arange(len(A)),[len(l) for l in L]); j=np.array([x for l in L for x in l],int); m=(np.abs(E[k,0]//NV-T[j,0]//NV)>2)|(np.abs(E[k,0]%NV-T[j,0]%NV)>2); k,j=k[m],j[m]
    if not len(k): return 0
    o=A[k]; D=Q[k]-o; a,b,c=(P[T[j,i]] for i in range(3)); e1,e2=b-a,c-a; h=np.cross(D,e2); de=(e1*h).sum(1); de=np.where(abs(de)<1e-14,1e-14,de); s=o-a; u=(s*h).sum(1)/de; q=np.cross(s,e1); v=(D*q).sum(1)/de; t=(e2*q).sum(1)/de; return int(((u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=1)).sum())
R=[]
for k in range(len(P_)):
    P=P_[k]; t=(k-1)/24
    if w=='fort': tp,u=B.top(t)
    else:
        i=int(w); M=pole(i,t); u=M[:3,2]/np.linalg.norm(M[:3,2]); tp=(M@[0,0,Z['p%d'%i]-B.DOWNS[i],1])[:3]-[B.VXS[i]*t,0,0]
    r=P-tp; z=r@u; e=np.linalg.norm(r-z[:,None]*u,axis=1); f=np.arange(NU*NV)//NV; R.append((cross(P),e[(f>2)&(z<.05)].min(),e[f==0].max()))
R=np.array(R); print(w,'pictures',len(R),'through itself in',int((R[:,0]>0).sum()),'nearest to the pole %.3f m'%R[:,1].min(),'sewn edge never farther than %.3f'%R[:,2].max())
