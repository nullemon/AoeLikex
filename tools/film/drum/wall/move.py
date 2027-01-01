"""Moves a man without Blender: his bones by numpy (a hundred times quicker than pose.Poser), the same words (limb, hand, curl, fist), and a walk in which a foot that stands, stands.
A pose is (place of the root, a turn for every bone); poses can be mixed."""
import base, math, numpy as np
from mathutils import Vector, Quaternion, Matrix
from scipy.interpolate import PchipInterpolator
import mh, pose, grip
def qmul(a,b): w,x,y,z=np.moveaxis(a,-1,0); W,X,Y,Z=np.moveaxis(b,-1,0); return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def qmat(q):
    w,x,y,z=np.moveaxis(q,-1,0); return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.clip(np.abs(d),0,1); o=np.arccos(d); s=np.sin(o); k=s<1e-5; s=np.where(k,1,s); r=np.where(k,a*(1-t)+b*t,(np.sin((1-t)*o)*a+np.sin(t*o)*b)/s); return r/np.linalg.norm(r,axis=-1,keepdims=True)
class Rig:
    """bones and weights of one man"""
    def __init__(s,v):
        B,W=mh.rig(v); s.v=v; s.W=W; s.names=[]
        def put(k):
            if k in s.names: return
            p=B[k]['parent']
            if p: put(p)
            s.names.append(k)
        for k in B: put(k)
        s.i={k:j for j,k in enumerate(s.names)}; n=len(s.names); s.H=np.array([B[k]['head'] for k in s.names]); s.T=np.array([B[k]['tail'] for k in s.names]); s.par=np.array([s.i.get(B[k]['parent'],-1) for k in s.names]); s.sub=np.zeros((n,n),bool)
        for j in range(n):
            k=j
            while k>=0: s.sub[k,j]=True; k=s.par[k]
        s.idx,s.w=s.weights(W,len(v))
    def weights(s,W,n,most=6):
        M=np.zeros((n,len(s.names)),'f')
        for k,w in W.items():
            a=np.array(w,float).reshape(-1,2); M[a[:,0].astype(int),s.i[k]]+=a[:,1]
        ix=np.argsort(-M,1)[:,:most]; w=np.take_along_axis(M,ix,1); return ix,w/np.maximum(w.sum(1,keepdims=True),1e-9)
    def matrices(s,root,q):
        """for every bone: turn R and shift t, so that a point p of the unposed man goes to R p + t"""
        n=len(s.names); G=np.zeros((n,4)); t=np.zeros((n,3)); 
        for j in range(n):
            p=s.par[j]
            if p<0: G[j]=q[j]; t[j]=root+s.H[j]-qmat(G[j])@s.H[j]
            else: G[j]=qmul(G[p],q[j]); t[j]=qmat(G[p])@s.H[j]+t[p]-qmat(G[j])@s.H[j]
        return G,t
    def skin(s,V,G,t,idx=None,w=None):
        """dual quaternions, as Blender's 'preserve volume'"""
        idx=s.idx if idx is None else idx; w=s.w if w is None else w; D=.5*qmul(np.c_[np.zeros(len(t)),t],G); q=G[idx]; d=D[idx]; sg=np.sign((q*q[:,:1]).sum(-1)); sg[sg==0]=1; k=(w*sg)[...,None]; q=(q*k).sum(1); d=(d*k).sum(1); n=np.linalg.norm(q,axis=1)[:,None]; q/=n; d/=n; r=np.einsum('nij,nj->ni',qmat(q),V); return r+2*qmul(d,q*[1,-1,-1,-1])[:,1:]
class Poser(pose.Poser):
    def __init__(s,rig): s.r=rig; s.reset()
    def reset(s): n=len(s.r.names); s.G=np.tile([1.,0,0,0],(n,1)); s.t=np.zeros((n,3))
    def save(s): return s.G.copy(),s.t.copy()
    def load(s,a): s.G,s.t=a[0].copy(),a[1].copy()
    def at(s,b,p): j=s.r.i[b]; return Vector(qmat(s.G[j])@np.asarray(p,float)+s.t[j])
    def head(s,b): return s.at(b,s.r.H[s.r.i[b]])
    def tail(s,b): return s.at(b,s.r.T[s.r.i[b]])
    def rot(s,b,q):
        q=np.array(q); k=s.r.sub[s.r.i[b]]; h=np.array(s.head(b)); s.G[k]=qmul(np.broadcast_to(q,(k.sum(),4)),s.G[k]); s.t[k]=(s.t[k]-h)@qmat(q).T+h
    def move(s,b,d): s.t[s.r.sub[s.r.i[b]]]+=np.asarray(d,float)
    def set(s,b,q): q=np.array(q); g=s.G[s.r.i[b]]; s.rot(b,qmul(q,g*[1,-1,-1,-1]))
    def local(s):
        """the pose as (root, turns)"""
        p=s.r.par; q=np.where((p<0)[:,None],s.G,qmul(s.G[p]*[1,-1,-1,-1],s.G)); return np.array(s.head(s.r.names[0]))-s.r.H[0],q/np.linalg.norm(q,axis=1)[:,None]
    def free(s,S):
        """arm S again as it is grown (seen from the collar bone)"""
        a=s.r.i['upperarm01.'+S]; k=s.r.sub[a]; p=s.r.par[a]; s.G[k]=s.G[p]; s.t[k]=s.t[p]
def mixed(a,b,k,only=None):
    """pose a to pose b; only: a mask of bones"""
    k=np.full(len(a[1]),float(k)) if only is None else np.where(only,float(k),0.); return a[0]*(1-k[0])+b[0]*k[0],slerp(a[1],b[1],k[:,None])
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
class Keys:
    """values at times, a calm curve without overshoot between them"""
    def __init__(s,k):
        q=[]
        for x in k:      # where two keys fall on the same moment the later one counts
            while q and q[-1][0]>=x[0]-.004: q.pop()
            q.append(x)
        k=q; t=[float(x[0]) for x in k]; v=np.array([np.atleast_1d(np.asarray(x[1] if len(x)==2 else x[1:],float)) for x in k]); s.a,s.b=t[0],t[-1]; s.f=PchipInterpolator(t,v,axis=0) if len(t)>1 else None; s.v=v[0]
    def __call__(s,t): r=s.v if s.f is None else s.f(np.clip(t,s.a,s.b)); return r if len(r)>1 else float(r[0])
def rz(a): return Quaternion((0,0,1),a)
def rx(a): return Quaternion((1,0,0),a)
class Walk:
    """path [(t,x,y)], face [(t,degrees)] (0 = looks to -Y, + = turns to his left), crouch, stance (left foot before the right, metres). Steps come from the speed; when he stops both feet are down."""
    def __init__(s,rig,path,face,crouch=[(0,.02)],stance=[(0,0)],width=.085,ground=None,shift=0.,cad=1.,kneel=[(0,0.)]):
        s.r=rig; s.path=Keys(path); s.face=Keys(face); s.cr=Keys(crouch); s.st=Keys(stance); s.kn=Keys(kneel); s.w=width; s.g=ground or (lambda x,y:0.); t0,t1=path[0][0],path[-1][0]; dt=1/120; T=s.T=np.arange(t0-.2,t1+.6,dt); X=np.array([s.path(t) for t in T]); V=np.gradient(X,dt,axis=0); v=np.convolve(np.pad(np.linalg.norm(V,axis=1),6,'edge'),np.ones(13)/13,'valid'); s.v=v
        c=np.interp(v,[.08,.3,1.3,2.5,4.5],[0,.62,.95,1.28,1.50])*cad*(v>.08); s.sf=np.interp(v,[.3,1.3,2.5,4.5],[.36,.40,.54,.66]); ph=np.zeros(len(T)); cur=shift; i=0
        while i<len(T):      # each stretch of walking ends with both feet on the ground
            j=i; go=c[i]>0
            while j<len(T) and (c[j]>0)==go: j+=1
            if go: d=np.cumsum(c[i:j])*dt; tot=d[-1]; e=cur+tot; tgt=round((e-.03)*2)/2+.03 if j<len(T) else e; tgt=max(tgt,cur+.5) if j<len(T) else tgt; ph[i:j]=cur+d*(tgt-cur)/tot; cur=ph[j-1]
            else: ph[i:j]=cur
            i=j
        s.ph=ph; H=rig.H; I=rig.i; s.za=H[I['foot.L']][2]; s.hip={S:H[I['upperleg01.'+S]] for S in 'LR'}; s.leg=sum(np.linalg.norm(H[I[b]]-H[I[a]]) for a,b in (('upperleg01.L','lowerleg01.L'),('lowerleg01.L','foot.L'))); s.ball={S:H[I['toe3-1.'+S]]-H[I['foot.'+S]] for S in 'LR'}; s.steps={S:s._steps(S) for S in 'LR'}
        # how high the hips may stand so that both legs reach
        lim=[]; 
        for t in T:
            m=9.
            for S in 'LR': a,_,_,gr=s.foot(S,t); b=s.base(t); h=b[:2]+(rot2(b[2],s.hip[S][:2])); d=np.hypot(*(a[:2]-h)); m=min(m,a[2]+math.sqrt(max(.01,(s.leg*.990)**2-d*d))-s.hip[S][2]+(0 if gr else .05))
            lim.append(m)
        lim=np.array(lim); k=np.ones(17)/17; from_=np.array([min(lim[max(0,i-8):i+9]) for i in range(len(lim))]); s.low=np.convolve(np.pad(from_,8,'edge'),k,'valid')
    def base(s,t): p=s.path(t); return np.array([p[0],p[1],math.radians(s.face(t))])
    def home(s,S,t): b=s.base(t); sg=1 if S=='L' else -1; v=float(np.interp(t,s.T,s.v)); w=s.w*np.interp(v,[0,1,3],[1.15,1,.55])+.05*abs(s.st(t))/.3; o=np.array([sg*w,-sg*s.st(t)*.5]); p=b[:2]+rot2(b[2],o); return np.array([p[0],p[1],b[2]+sg*math.radians(4+14*min(1,abs(s.st(t))/.3)*(1 if sg<0 else .3))*np.interp(v,[0,2],[1,.3])])
    def _steps(s,S):
        q=s.ph+(0 if S=='L' else .5); T=s.T; when=lambda x: float(T[min(len(T)-1,np.searchsorted(q,x))]); n0,n1=math.floor(q[0]),math.floor(q[-1]); O=[]
        for n in range(n0,n1+1):
            on=when(n) if n>n0 else T[0]; sf=float(np.interp(on,T,s.sf)); mid=when(n+(1-sf)/2); 
            sw=q-(n+1)+s.sf; k=np.where((sw>=0)&(q<n+1)&(T>=on))[0]; off=float(T[k[0]]) if len(k) else 1e9
            if n==n1 and q[-1]<n+1-s.sf[-1]: off=1e9
            O.append([on,off,s.home(S,mid if mid<T[-1]-.02 else T[-1]),float(np.interp(on,T,s.v)),float(np.interp(min(off,T[-1]),T,s.v))])
        return O
    def _down(s,S,st,a):
        """ankle when the foot stands at st and is tipped by a (heel up: about the ball, toe up: about the heel)"""
        x,y,yaw=st; z=s.g(x,y); f=rot2(yaw,[0,-1.]); r=-s.ball[S][1] if a>0 else -.045; r=abs(s.ball[S][1]) if a>0 else -.045; h=s.za if a<0 else s.za-.012; h0=s.za-h; ca,sa=math.cos(a),math.sin(a); px,pz=r,h0      # pivot before (+) or behind the ankle
        dx,dz=-px,s.za-pz; X=px+dx*ca+dz*sa; Z=pz-dx*sa+dz*ca; return np.array([x+f[0]*X,y+f[1]*X,z+Z])
    def foot(s,S,t):
        """ankle, turn, tipping, on the ground"""
        O=s.steps[S]; i=0
        while i+1<len(O) and t>=O[i+1][0]: i+=1
        on,off,st,v0,v1=O[i]; up=math.radians(np.interp(v1,[.1,.6,1.3,4],[4,22,38,55])); dn=-math.radians(np.interp(v0,[.2,1.2,2.5,4],[2,17,14,3]))
        if t<off:
            a=dn*(1-ease((t-on)/.09)) if i else 0.
            if off<1e8: g=off-on; a+=up*np.clip((t-(off-.42*g))/(.42*g),0,1)**1.7
            if S=='R': a+=(math.radians(66)-a)*ease(s.kn(t))      # down on his right knee: that foot stands on its toes
            return s._down(S,st,a),st[2],a,True
        nx=O[i+1] if i+1<len(O) else O[i]; x=np.clip((t-off)/max(1e-6,nx[0]-off),0,1); a1=-math.radians(np.interp(nx[3],[.2,1.2,2.5,4],[2,17,14,3])); A=s._down(S,st,up); B=s._down(S,nx[2],a1); e=x*x*(3-2*x)*.55+x*.45; p=A*(1-e)+B*e; p[2]+=np.interp(v1,[0,1,2.5,4.5],[.05,.05,.13,.26])*math.sin(math.pi*x**.8)**1.3; a=up*(1-ease(x*1.35))*(1+.5*math.sin(math.pi*x))+a1*ease((x-.55)/.45); return p,st[2]+(nx[2][2]-st[2])*ease(x),a,False
    def hips(s,P,t,sway=1.):
        """places root and legs"""
        b=s.base(t); v=float(np.interp(t,s.T,s.v)); ph=float(np.interp(t,s.T,s.ph)); m=np.interp(v,[.1,1.],[0,1]); run=np.interp(v,[1.8,3],[0,1]); want=-s.cr(t)-.030*run+m*(.014+.022*run)*math.cos(4*math.pi*(ph-(.29 if run<.5 else .42))); z=min(want,float(np.interp(t,s.T,s.low))); lat=sway*m*.022*(1-.5*run)*math.cos(2*math.pi*(ph-.30)); o=rot2(b[2],[lat,0]); sx=s.st(t); yaw=b[2]-.16*m*math.cos(2*math.pi*(ph-.0))*(1+.3*run)-sx*.9
        P.move('root',(b[0]+o[0],b[1]+o[1],z)); H=np.array(P.r.H[0]); P.move('root',np.r_[rot2(b[2],H[:2])-H[:2],0]); P.rot('root',rz(yaw))
        for S in 'LR':
            a,y,ti,_=s.foot(S,t); sg=1 if S=='L' else -1; k=np.array(P.head('upperleg01.'+S)); f=rot2(y,[sg*.16,-1.]); P.limb('upperleg01.'+S,'lowerleg01.'+S,'foot.'+S,a,tuple(k+np.r_[f*10,0])); P.set('foot.'+S,rz(y)@rx(ti)); 
            if ti>0:
                for j in range(1,6): P.set(f'toe{j}-1.{S}',rz(y)@rx(ti*.10))
        s.now=dict(yaw=b[2],v=v,ph=ph,m=m,run=run,xy=b[:2]); return s.now
def rot2(a,p): c,s=math.cos(a),math.sin(a); p=np.asarray(p,float); return np.array([p[0]*c-p[1]*s,p[0]*s+p[1]*c])
def loc(yaw,p): return np.r_[rot2(yaw,p[:2]),p[2]]
def spine(P,yaw,lean=0,twist=0,side=0):
    """lean forward, twist to his left, bend to his left (degrees), seen from where he goes"""
    X=tuple(loc(yaw,[1,0,0])); Y=tuple(loc(yaw,[0,1,0]))
    for b,k in (('spine05',.12),('spine04',.2),('spine03',.24),('spine02',.24),('spine01',.2)): P.axis(b,X,lean*k); P.axis(b,(0,0,1),twist*k); P.axis(b,Y,side*k)
def look(P,at,k=1.,nod=0.,most=62):
    """neck and head turn to a place"""
    Y=Q=0.
    for _ in range(3):
        e=np.array(P.at('head',P.r.eye)); f=np.array(P.at('head',P.r.eye+np.array([0,-1.,0])))-e; w=np.asarray(at,float)-e; w/=np.linalg.norm(w); dy=math.degrees(math.atan2(f[0]*w[1]-f[1]*w[0],f[0]*w[0]+f[1]*w[1])); dp=math.degrees(math.asin(np.clip(w[2],-1,1))-math.asin(np.clip(f[2],-1,1)))-nod; dy=np.clip(Y+dy,-most,most)-Y; dp=np.clip(Q+dp,-34,30)-Q; Y+=dy*k; Q+=dp*k
        for b,q in (('neck01',.22),('neck02',.26),('head',.52)): f_=np.array(P.at('head',P.r.eye+np.array([0,-1.,0]))-P.at('head',P.r.eye)); r=np.cross(f_,[0,0,1.]); P.axis(b,(0,0,1),dy*q*k); P.axis(b,tuple(r),dp*q*k)
    f=np.array(P.at('head',P.r.eye+np.array([0,-1.,0]))-P.at('head',P.r.eye)); x=np.array(P.at('head',P.r.eye+np.array([1.,0,0]))-P.at('head',P.r.eye)); P.axis('head',tuple(f),-math.degrees(math.asin(np.clip(x[2],-1,1)))*.8)      # the eyes stay level
_A=np.array([(a,b,c) for a in range(15,96,5) for b in range(25,111,5) for c in range(5,72,6)],float)
def fit(rig,stick=.0142):
    """how THIS man's hand closes round a pole (as grip.solve, but for the size of his hand): every part of each finger lies on the wood, none in it"""
    P=Poser(rig); k=lambda q: np.array(P.head(q+'.R')); w=k('wrist'); d=(k('finger3-1')+k('finger4-1'))/2-w; d/=np.linalg.norm(d); ac=k('finger2-1')-k('finger5-1'); n=-np.cross(d,ac); n/=np.linalg.norm(n); cx=np.cross(d,n); x=cx if cx@ac>0 else -cx; Fr=lambda p: np.array([(p-w)@d,(p-w)@n,(p-w)@x]); J={f:np.array([Fr(k(f'finger{f}-{i}')) for i in (1,2,3)]+[Fr(np.array(P.tail(f'finger{f}-3.R')))]) for f in (2,3,4,5)}; big=np.linalg.norm(J[3][0])/.096; T=[np.linspace(.15,1,5),np.linspace(0,1,5),np.linspace(0,1,6)]; PT={}
    for f in J:
        q=[np.tile(J[f][0],(len(_A),1))]; t=np.zeros(len(_A))
        for i in range(3): t=t+np.radians(_A[:,i]); u=J[f][i+1]-J[f][i]; c,s_=np.cos(t),np.sin(t); q.append(q[-1]+np.stack([u[0]*c-u[1]*s_,u[0]*s_+u[1]*c,np.full(len(t),u[2])],1))
        PT[f]=np.concatenate([q[j][:,None]+(q[j+1]-q[j])[:,None]*T[j][None,:,None] for j in range(3)],1)
    RF={f:np.repeat(np.array(grip.RF[f])*big,[5,5,6]) for f in J}; K=np.vstack([J[f][0]*np.array([[.6],[.8],[1.]]) for f in J]); best=None; W8=np.repeat([2.,5.,6.],[5,5,6])
    def cost(g,th):
        s=np.array([math.cos(th),0,math.sin(th)]); tot=0; O={}
        for f in J: D=np.linalg.norm(np.cross(PT[f]-g,s),axis=-1)-stick-RF[f]; c=(6000*np.minimum(D,0)**2+W8*np.maximum(D,0)**2*4).sum(1)+1.2e-6*((_A-np.array([55,62,38]))**2).sum(1)*.35; j=c.argmin(); tot+=c[j]; O[f]=_A[j]
        D=np.linalg.norm(np.cross(K-g,s),axis=1)-stick-.0125*big; return tot+6000*(np.minimum(D,0)**2).sum()+200*max(0,D.min())**2,O
    c0=(.082*big,.034*big)
    for st in (.008,.003):
        R=[(*(lambda r:(r[0],r[1]))(cost(np.array([c0[0]+a*st,c0[1]+b*st,-.016*big]),1.20)),c0[0]+a*st,c0[1]+b*st) for a in range(-3,4) for b in range(-3,4)]; best=min(R,key=lambda r:r[0]); c0=best[2],best[3]
    z={'g':np.array([c0[0],c0[1],-.016*big]),'th':1.20,'thumb':np.array([.040,.021,.010,.35])*[big,1+(stick-.0125)*40,1,1]}; z.update({'c%d'%f:best[1][f] for f in J}); return z
def truefist(P,S,g,s,n,el):
    """the drummer's true fist (figure/grip.py and grip.npz of the laptop's branch, 1de401e4), made as large as THIS man's hand; the thumb closes over the first finger"""
    import os; z=P.r.__dict__.get('_true')
    if z is None: z=P.r.__dict__['_true']={k:v for k,v in np.load(os.path.join(base.HERE,'truefist.npz')).items()}; q=Poser(P.r); z['big']=np.linalg.norm((np.array(q.head('finger3-1.R'))+np.array(q.head('finger4-1.R')))/2-np.array(q.head('wrist.R')))/HAND0
    sg=1 if S=='L' else -1; g,s=Vector(g),Vector(s).normalized(); n=Vector(n); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,-sg*float(z['th']))); ax=d.cross(n)*sg
    if ax.dot(s)<0: ax=-ax
    o=z['g']*z['big']; w=g-d*float(o[0])-n*float(o[1])-ax*float(o[2]); P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,el); P.hand(S,d,n); aim=Vector(w); miss=0.
    for _ in range(6):
        off=P.head('wrist.'+S)-w; miss=off.length
        if miss<.0004: break
        aim=aim-off; P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,aim,el); P.hand(S,d,n)
    for f in (2,3,4,5): P.curl(S,f,z['c%d'%f],float(z['s%d'%f])*(1 if S=='R' else -1))
    M=np.array([d,n,ax]); dt=float(np.linalg.det(M)); W=lambda q: Vector(M.T@np.asarray(q,float)*dt); r=W(z['t']); q1=Quaternion(r.normalized(),r.length); P.rot('finger1-1.'+S,q1); a=W(z['ta']); a.rotate(q1)
    for i,bd in ((2,z['tb'][0]),(3,z['tb'][1])): P.rot('finger1-%d.%s'%(i,S),Quaternion(a.normalized(),float(bd)))
    return w,d,n,miss
HAND0=0.09850      # wrist to knuckles of the drummer
def reach(P,S,g,most=20.):
    """the collar bone goes with a hand that reaches forward, across or up: else the shoulder is wrung"""
    c=np.array(P.head('clavicle.'+S)); h=np.array(P.head('upperarm01.'+S)); d=np.asarray(g,float)-h; sg=1 if S=='L' else -1; o=h-c; o[2]=0; o/=np.linalg.norm(o); q=d/np.linalg.norm(d); f=np.cross([0,0,1.],o)*-sg; fwd=max(0,q@f); acr=max(0,-(q@o)); P.axis('clavicle.'+S,(0,0,1),-sg*min(most,10*fwd+26*acr)); P.axis('clavicle.'+S,tuple(np.cross(o,[0,0,1.])),max(0,22*(q[2]+.05)))
def fist(P,S,g,s,n,el):
    """hand S closed round the wood at g that points along s; n: way the palm looks; el: way the elbow goes, seen from the shoulder"""
    P.free(S); h=np.array(P.head('upperarm01.'+S)); m=truefist(P,S,g,s,n,tuple(h+np.asarray(el,float)*3))[3]; return m
def shield(P,c,nz,el,up=None,n=6,lean=0.):
    """left arm through the straps of the shield (kit.shield: outward +Z, bar at y .188): c its middle, nz the way it looks. Gives its 4x4"""
    nz=np.asarray(nz,float)/np.linalg.norm(nz); Y=np.array(up if up is not None else [0,0,1.]); reach(P,'L',np.asarray(c,float)-nz*.07); keep=P.save()
    for i in range(n):
        Y=Y-nz*(Y@nz); Y/=np.linalg.norm(Y); X=np.cross(Y,nz); R=np.stack([X,Y,nz],1); P.load(keep); g=c+R@np.array([0,.188,-.070]); m=fist(P,'L',g,tuple(X),tuple(-nz),el); f=np.array(P.head('wrist.L')-P.head('lowerarm01.L')); f/=np.linalg.norm(f); f=f if not lean else np.array(Quaternion(Vector(nz),math.radians(lean))@Vector(f)); Y=.5*Y+.5*f      # lean: a fist does not stand square to the forearm
    M=np.eye(4); M[:3,:3]=R; M[:3,3]=c; return M,m
def swing(P,S,now,amp=1.,bend=70,out=.06):
    """a free arm that goes with the step"""
    P.free(S); sg=1 if S=='L' else -1; yaw=now['yaw']; a=-sg*math.cos(2*math.pi*(now['ph']-.02)); run=now['run']; sh=np.array(P.head('upperarm01.'+S)); up=(8+a*(26+14*run)*amp*max(.15,now['m'])); fo=up+18+run*bend+a*12*now['m']; A=lambda d,o: loc(yaw,[sg*o,-math.sin(math.radians(d)),-math.cos(math.radians(d))]); l1=(P.head('lowerarm01.'+S)-P.head('upperarm01.'+S)).length; l2=(P.head('wrist.'+S)-P.head('lowerarm01.'+S)).length; e=sh+A(up-14*run,out+.16)*l1; w=e+A(fo,-.10*run+.02)*l2; P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,tuple(e+(e-(sh+w)/2)*20+loc(yaw,[sg*.02,.05,0]))); d=(w-e)/np.linalg.norm(w-e); P.hand(S,tuple(d),tuple(loc(yaw,[-sg,.25,0])))
    for f in (2,3,4,5): P.curl(S,f,(20+22*run+4*f,28+26*run,16+14*run))
