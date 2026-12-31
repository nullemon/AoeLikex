"""The plain flag of scene 10 in the wind: one cloth of deep red with a gold edge as in scene 11, no sign on it.   python flag.py  -> flag10.npz in HERO_TMP (about a minute)
W,H: length and height; it is sewn to a sleeve round the pole. The pole's way comes from scene10.pole(t)."""
import base, bpy, math, sys, os, time, numpy as np
from mathutils import Vector
import common, cloth, fabric
WL,HT=2.15,1.24; NX,NZ=107,62; COL=(.225,.014,.010); SLACK=np.array([1.,1.,.90])      # sewn to the pole a little shorter than it is: so it swells in folds
def lattice(foot,u,top,side):
    """flat cloth beside the pole: hoist edge on it"""
    x=np.linspace(0,1,NX); z=np.linspace(0,1,NZ); return np.array([foot+u*(top-HT*b)+side*(.017+WL*a) for b in z for a in x])
def make(pole,t0,t1,wind,file,before=2.6,sub=26):
    """own solver: many small steps, the threads keep their length, the air presses on every little piece of cloth (0.13 kg a square metre)"""
    st=time.time(); I=lambda j,i: j*NX+i; J,K=np.meshgrid(np.arange(NZ),np.arange(NX),indexing='ij'); E=[]
    def links(dj,di,stiff):
        ok=(J+dj<NZ)&(K+di<NX)&(K+di>=0); p,q=I(J,K)[ok],I(J+dj,K+di)[ok]; key=(J[ok]//max(1,dj)%2) if dj else (K[ok]//max(1,abs(di))%2)
        for c in (0,1): E.append((p[key==c],q[key==c],stiff))
    links(0,1,0.); links(1,0,0.); links(1,1,6e-7); links(1,-1,6e-7); links(0,2,2e-5); links(2,0,2e-5); links(0,6,4e-4); links(6,0,4e-4)
    f0,u0,top=pole(t0-before); s0=np.array([1.,.05,0]); side=lambda u:(lambda s:s/np.linalg.norm(s))(s0-u*(s0@u)); X=lattice(f0,u0,top,side(u0)); r=np.random.default_rng(4); X+=np.c_[np.zeros(len(X)),.03*np.sin(X[:,0]*7+X[:,2]*3),np.zeros(len(X))]*np.clip((X[:,0:1]-X[:,0].min())*3,0,1)
    L=[np.linalg.norm(lattice(f0,u0,top,side(u0))[p]-lattice(f0,u0,top,side(u0))[q],axis=1) for p,q,_ in E]; m=.13*WL*HT/(NX*NZ); w=np.full(len(X),1/m); pin=np.array([I(j,i) for j in range(NZ) for i in (0,1)]); w[pin]=0; V=np.zeros_like(X); F=np.array([(I(j,i),I(j,i+1),I(j+1,i+1),I(j+1,i)) for j in range(NZ-1) for i in range(NX-1)]); fps=48; n=round((t1-t0+before)*fps)+1; dt=1/fps/sub; O=[]; ph=r.uniform(0,6.28,(7,3))
    for k in range(n):
        O.append(X.astype('f').copy())
        for h in range(sub):
            t=t0-before+k/fps+h*dt; fo,u,tp=pole(max(t,t0-.6)); Lp=lattice(fo,u,tp,side(u)); 
            if h%2==0:      # the air: gusts that travel with the wind
                S=wind(t); c=X[F].mean(1); vq=V[F].mean(1); d1=X[F[:,2]]-X[F[:,0]]; d2=X[F[:,3]]-X[F[:,1]]; N=.5*np.cross(d1,d2); A=np.linalg.norm(N,axis=1); N/=np.maximum(A,1e-12)[:,None]; a_=c[:,0]-S*.75*t; g=lambda i,f1,f2: np.sin(a_*f1+c[:,2]*f2+ph[i,0]+t*2.1)
                Wd=np.c_[S*(1+.16*g(0,3.1,.8)),S*(.10+1.35*g(1,2.3,1.3)+.60*g(2,4.7,-2.4)+.08*np.sin(t*3.3)),S*(.09+.20*g(3,4.3,1.9))]; vr=Wd-vq; pn=(vr*N).sum(1); f=(.5*1.2*1.9*np.abs(pn)*pn*A)[:,None]*N+.5*1.2*.055*A[:,None]*np.linalg.norm(vr,axis=1)[:,None]*vr; Fo=np.zeros_like(X); 
                for q in range(4): Fo+=np.stack([np.bincount(F[:,q],f[:,z]*.25,len(X)) for z in range(3)],1)
            V+=dt*(Fo*w[:,None]+[0,0,-9.81]); V[pin]=0; P=X+dt*V; P[pin]=Lp[pin]+[0,0,0]; zc=Lp[pin].mean(0); P[pin]=zc+(Lp[pin]-zc)*SLACK
            for (p,q,al),l in zip(E,L):
                d=P[p]-P[q]; ln=np.linalg.norm(d,axis=1); C=ln-l; 
                if al>1e-5: C=np.minimum(C,0)      # only against folding too sharply
                ww=w[p]+w[q]; lam=-C/(ww+al/dt**2+1e-9)/np.maximum(ln,1e-9); d*=lam[:,None]; P[p]+=d*w[p][:,None]; P[q]-=d*w[q][:,None]
            V=(P-X)/dt*.9995; X=P
    k=round(before*fps); np.savez(common.TMP+file,X=np.array(O[k:],'f'),t0=t0,fps=fps); print('flag',n,'pictures',round(time.time()-st),'s')
class Flag:
    def __init__(s,file):
        z=np.load(common.TMP+file); s.X=z['X']; s.t0=float(z['t0']); s.fps=float(z['fps']); F=[(j*NX+i,j*NX+i+1,(j+1)*NX+i+1,(j+1)*NX+i) for j in range(NZ-1) for i in range(NX-1)]; o=s.o=cloth.mesh_obj('flag',s.X[0],F); uv=o.data.uv_layers.new(name='UVMap'); U=np.array([(i/(NX-1)*WL,(1-j/(NZ-1))*HT) for j in range(NZ) for i in range(NX)]); uv.data.foreach_set('uv',U[np.array(F).ravel()].astype('f').ravel())
        def hem(N,q):
            e=N.math('MINIMUM',N.math('SUBTRACT',WL,q[0]),N.math('MINIMUM',q[1],N.math('SUBTRACT',HT,q[1]))); e=N.math('MINIMUM',e,N.math('ADD',q[0],.0)); gold=(.46,.23,.045); return [(fabric.line(N,e,.040,.040,.05),gold),(fabric.line(N,e,.073,.007,.1),gold),(fabric.line(N,e,.008,.0022),(.16,.012,.008))]
        o.data.materials.append(fabric.cotton('flagcloth',COL,pattern=hem,dust=.05,trans=.52,sheen=.15,crease=.35,weave=.0011)); m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=2
        A=s.X.reshape(len(s.X),NZ,NX,3)      # ripples as small as the net itself are taken out
        for _ in range(5):
            B=A.copy(); B[:,1:-1]+=.25*(A[:,2:]-2*A[:,1:-1]+A[:,:-2]); A=B.copy(); A[:,:,1:-1]+=.25*(B[:,:,2:]-2*B[:,:,1:-1]+B[:,:,:-2])
        s.X=A.reshape(s.X.shape)
    def at(s,t): x=np.clip((t-s.t0)*s.fps,0,len(s.X)-1.001); i=int(x); return s.X[i]*(1-x+i)+s.X[i+1]*(x-i)
    def put(s,t,blur=0):
        s.o.data.vertices.foreach_set('co',s.at(t).ravel())
        if blur: v=(s.at(t+1/96)-s.at(t-1/96))*2; at=s.o.data.attributes.get('velocity') or s.o.data.attributes.new('velocity','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',v.astype('f').ravel())
        s.o.data.update()
if __name__=='__main__': sys.path.insert(0,os.path.join(base.HERE,'..')); import scene10; make(scene10.pole,scene10.T0-1/24,scene10.T1+1/24,scene10.wind,'flag10.npz')
