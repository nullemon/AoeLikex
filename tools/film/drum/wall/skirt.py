"""The skirt of the coat, solved here (Blender's cloth let it fly up and crumple when a man runs): heavy cotton, sewn to the waist, in pleats, swinging round two legs. About half a minute a man."""
import base, numpy as np
from scipy.interpolate import CubicSpline
def solve(XT,n,legs,sub=20,mass=.42,pull=(38.,7.),drag=1.5,fps=24,front=False):
    """XT: (pictures,rows*n,3) the skirt carried stiffly along by the hips; legs: list of (A,B,ra,rb), A and B (pictures,3). Gives the same points, moved"""
    N=len(XT); R=XT.shape[1]//n; Xf=XT.reshape(N,R,n,3).astype(float); si=2; js=np.unique(np.r_[np.arange(0,R,2),R-1]); Y=Xf[:,js][:,:,::si]; r,c=Y.shape[1:3]; M=r*c; T=Y.reshape(N,M,3); I=np.arange(M).reshape(r,c); E=[]
    def link(dj,di,al):
        p=I[:r-dj]; q=np.roll(I,-di,1)[dj:]; a=(np.arange(c)//max(1,abs(di))%2 if di and not dj else None)
        if dj==0: 
            for k in (0,1): E.append((p[:,a==k].ravel(),q[:,a==k].ravel(),al))
        else:
            b=np.arange(r-dj)//dj%2
            for k in (0,1): E.append((p[b==k].ravel(),q[b==k].ravel(),al))
    link(0,1,0.); link(1,0,0.); link(1,1,3e-6); link(1,-1,3e-6); link(0,2,3e-5); link(2,0,1e-5); link(0,4,4e-4); link(4,0,1e-4)
    X=T[0].copy(); L=[np.linalg.norm(X[p]-X[q],axis=1) for p,q,_ in E]; d1=np.linalg.norm(Y[0][:,1:2]-Y[0][:,0:1],axis=-1).mean(); d2=np.linalg.norm(Y[0][1:]-Y[0][:-1],axis=-1).mean(); m=mass*d1*d2; w=np.full(M,1/m); w[I[0]]=0; h_=np.repeat(np.linspace(0,1,r),c); k=(pull[0]*(1-h_)+pull[1]*h_)[:,None]; V=np.zeros_like(X); dt=1/fps/sub; O=[X.copy()]; pin=I[0]
    Fq=np.stack([I[:-1],np.roll(I,-1,1)[:-1],np.roll(I,-1,1)[1:],I[1:]],-1).reshape(-1,4); hung=T-np.array([0,0,0.])
    th=np.arange(c)*2*np.pi/c; fc=np.repeat(np.clip((np.cos(th)-.35)/.4,0,1)[None],r,0).ravel()*(h_>.15); FI=np.flatnonzero(fc>0)      # front: these columns never come behind the line of the hips (a runner's knee would slip past them)
    for f in range(1,N):
        for s in range(sub):
            u=(s+1)/sub; tg=T[f-1]*(1-u)+T[f]*u; vt=(T[f]-T[f-1])*fps
            if s%2==0:
                a=np.cross(X[Fq[:,2]]-X[Fq[:,0]],X[Fq[:,3]]-X[Fq[:,1]])*.5; A=np.linalg.norm(a,axis=1); nn=a/np.maximum(A,1e-12)[:,None]; vq=V[Fq].mean(1); pn=(vq*nn).sum(1); fr=-(drag*.6*np.abs(pn)*pn*A)[:,None]*nn; Fo=np.stack([np.bincount(Fq.ravel(),np.repeat(fr[:,z]*.25,4),M) for z in range(3)],1)
            V+=dt*(Fo*w[:,None]+[0,0,-9.81]+k*(tg-X)+3.*(vt-V)); P=X+dt*V; P[pin]=tg[pin]
            for (p,q,al),l in zip(E,L):
                d=P[p]-P[q]; ln=np.linalg.norm(d,axis=1); lam=-(ln-l)/(w[p]+w[q]+al/dt**2+1e-9)/np.maximum(ln,1e-9); d*=lam[:,None]; P[p]+=d*w[p][:,None]; P[q]-=d*w[q][:,None]
            for a,b,ra,rb in legs:
                a_=a[f-1]*(1-u)+a[f]*u; b_=b[f-1]*(1-u)+b[f]*u; ab=b_-a_; t=np.clip((P-a_)@ab/(ab@ab),0,1)[:,None]; c_=a_+t*ab; d=P-c_; ln=np.linalg.norm(d,axis=1)[:,None]; rr=ra*(1-t)+rb*t; hit=(ln<rr)&(w[:,None]>0); P=np.where(hit,c_+d/np.maximum(ln,1e-9)*rr,P)
            if front:
                mid=tg[pin].mean(0); wd=tg[pin][0]-mid; wd[2]=0; wd/=np.linalg.norm(wd); g=(P[FI]-mid)@wd; P[FI]+=np.maximum(.10*fc[FI]-g,0)[:,None]*wd
            V=(P-X)/dt; vm=np.linalg.norm(V-vt,axis=1)[:,None]; V=vt+(V-vt)*np.minimum(1,7/np.maximum(vm,1e-6)); X=P
        O.append(X.copy())
    Z=np.array(O).reshape(N,r,c,3); 
    for _ in range(2): Z[:,1:-1]+=.2*(Z[:,2:]-2*Z[:,1:-1]+Z[:,:-2])
    # back to the fine cloth
    xi=np.arange(c+1)*si; Z=CubicSpline(xi,np.concatenate([Z,Z[:,:,:1]],2),axis=2,bc_type='periodic')(np.arange(n)); Z=CubicSpline(js,Z,axis=1)(np.arange(R)); return Z.reshape(N,R*n,3).astype('f')
