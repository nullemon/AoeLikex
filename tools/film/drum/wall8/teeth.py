"""stones with saw teeth on a broken edge: finds them and lays the teeth flat.  python teeth.py [out.npz ids]"""
import numpy as np, sys
from proj import S,T,V,verts,P,nf,nc
F=S['fr_F']; n=S['fr_V'].shape[1]
import scipy.sparse as sp
_,one,idx=np.unique(np.round(np.concatenate([S['fr_V'][k] for k in (0,7,31)],1),4),axis=0,return_index=True,return_inverse=True); idx=idx.ravel(); J=sp.coo_matrix((np.ones(n),(np.arange(n),idx)),(n,len(one))).tocsr()      # the six sides meet: their border points count as one
e=np.vstack([F[:,[i,(i+1)%4]] for i in range(4)]); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); A=((J.T@A@J)>0).astype(float); A.setdiag(0); A.eliminate_zeros(); W=J@(sp.diags(1/np.asarray(A.sum(1)).ravel())@A)@sp.diags(1/np.asarray(J.sum(0)).ravel())@J.T
def saw(v): l=v-W@v; return np.linalg.norm(l-W@l,axis=1)      # a tooth: neighbours bend the other way
if __name__=='__main__':
    sc=np.array([np.percentile(saw(v.astype(float)),98) for v in S['fr_V']]); o=np.argsort(-sc); print('worst',[(int(i),round(float(sc[i]),3)) for i in o[:25]],'middle',np.median(sc).round(3))
    X=[]
    for i in range(nf+nc):
        p,z=P(verts(i,107),107); a,b=p.min(0)*3,p.max(0)*3
        for nm,x,y in (('slab',1740,1000),('block',1220,985),('small',930,1030)):
            if a[0]<x<b[0] and a[1]<y<b[1] and z.min()>.3 and (b-a).max()<900: X.append((nm,i,a.round().astype(int).tolist(),b.round().astype(int).tolist(),round(float(z.mean()),1),round(float(sc[i]),3) if i<nf else 'core', S['fr_V'][i].std(0).round(2).tolist() if i<nf else ''))
    print(*sorted(X),sep='\n')

