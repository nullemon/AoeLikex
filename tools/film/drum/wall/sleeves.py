"""Sleeves that stay on the arm. In the simulation a fast arm can slip out through its sleeve. Here the sleeve, as it lay on the man when he was dressed, is carried by his own arm; of the simulated movement only as much is laid on top as makes folds."""
import numpy as np, move, cast, cloth
from move import qmul,qmat
from scipy.spatial import cKDTree
ease=lambda x: (lambda q:q*q*(3-2*q))(np.clip(x,0,1))
class Sleeves:
    def __init__(s,rig,parts):
        """parts: {number: points of the garment as it lies on the standing man}"""
        import clay; s.rig=rig; P=cast.stand(move.Poser(rig)); s.G0,s.t0=P.G.copy(),P.t.copy(); v=rig.v[:13380]; B=rig.skin(v,s.G0,s.t0,rig.idx[:13380],rig.w[:13380]); T=cKDTree(B); s.p={}; nm=rig.names
        arm=np.array([n.startswith(('upperarm','lowerarm','wrist','finger','metacarpal')) for n in nm]); low=np.array([n.startswith(('lowerarm','wrist','finger','metacarpal')) for n in nm]); F=[list(f) for f in clay.faces()]; s.F=np.array([f for f in F if len(f)==4])
        for j,X in parts.items():
            X=np.array(X,float)
            for S in 'LR':      # the cuff lies close round the wrist
                e,h=np.array(P.head('lowerarm01.'+S)),np.array(P.head('wrist.'+S)); l=np.linalg.norm(h-e); f=(h-e)/l; x=(X-e)@f/l; c=e+np.outer((X-e)@f,f); o=X-c; rr=np.linalg.norm(o,axis=1); m=(rr<.085)&(x>.6)&(x<1.35); near=T.query(X)[1]; rb=np.linalg.norm((B[near]-c)-np.outer((B[near]-c)@f,f),axis=1); want=np.minimum(rr,rb+.0045+.25*np.maximum(rr-rb-.0045,0)); q=ease((x-.66)/.26); X[m]=(c+o*((rr*(1-q)+want*q)/np.maximum(rr,1e-6))[:,None])[m]
            d,ix=T.query(X,k=8); w=1/(d+.006)**2; w/=w.sum(1)[:,None]; W=np.zeros((len(X),len(nm)),'f'); r=np.arange(len(X))
            for a in range(8):
                for b in range(rig.idx.shape[1]): np.add.at(W,(r,rig.idx[ix[:,a],b]),w[:,a]*rig.w[ix[:,a],b])
            i=np.argsort(-W,1)[:,:6]; q=np.take_along_axis(W,i,1); q/=q.sum(1)[:,None]; A,L=W[:,arm].sum(1),W[:,low].sum(1); s.p[j]=dict(X=X,i=i,w=q,k=np.full(len(X),.97) if len(X)>5000 else ease((A-.12)/.45),lim=.050-.034*ease((A-.05)/.4)-.004*ease(L))      # the coat too: no loose end of cloth can stand off the man
        u=rig.w*np.isin(rig.idx,np.flatnonzero(arm)); s.skin=np.flatnonzero(u[:13380].sum(1)>.25)
    def __call__(s,j,Y,G,T):
        p=s.p[j]; g=qmul(G,s.G0*[1,-1,-1,-1]); t=T-np.einsum('nij,nj->ni',qmat(g),s.t0); S=s.rig.skin(p['X'],g,t,p['i'],p['w']); D=np.asarray(Y,float)-S; l=np.linalg.norm(D,axis=1); S=S+D*np.minimum(1,p['lim']/np.maximum(l,1e-9))[:,None]
        # never into the arm
        B=s.rig.skin(s.rig.v[:13380],G,T,s.rig.idx[:13380],s.rig.w[:13380]); N=np.zeros_like(B); f=s.F; n=np.cross(B[f[:,2]]-B[f[:,0]],B[f[:,3]]-B[f[:,1]]); [np.add.at(N,f[:,a],n) for a in range(4)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; m=np.flatnonzero(p['k']>.02); K=cKDTree(B[s.skin])
        for _ in range(2): d,i=K.query(S[m]); i=s.skin[i]; h=((S[m]-B[i])*N[i]).sum(1); S[m]+=N[i]*(np.clip(.006-h,0,.05)*(d<.06))[:,None]
        Y=Y*(1-p['k'][:,None])+S*p['k'][:,None]
        if len(Y)>5000:      # the coat itself does not sink into breast or back
            m=np.flatnonzero(p['k']<.98); K=cKDTree(B); d,i=K.query(Y[m],k=3); i0=i[:,0]; h=np.median(((Y[m][:,None]-B[i])*N[i]).sum(2),1); Y=np.array(Y,float); Y[m]+=N[i0]*(np.clip(.004-h,0,.06)*(d[:,0]<.07))[:,None]
        return Y
NAMES=('fin_coat','cuff_r','cuff_l')
def of(A): return Sleeves(A.rig,{j:cloth.coords(o) for o,j in A.cl if o.name.split('.')[0] in NAMES})
