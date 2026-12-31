"""The maker's sign before The Drum, style "embers in the night": one ember flies past the lens, a swarm joins it, swings into a ring and settles into the name,
glowing iron that cools to gold; at the great blow the name bursts into sparks that sink on the skin of the drum in the last picture.
    python embers.py <first> <last> <folder> <last picture, 1920x1080>       24 pictures a second, 144 pictures, 1920x1080     (needs numpy scipy pillow numba shapely)
Everything has a true place in space (x right, y up, z away from the lens): lens, focus, trails of light and the letters' thickness follow from it. Letters: our own, tools/blender/glyphs_title.py."""
import math,sys,os,json
import numpy as np
from numba import njit
from scipy import ndimage as nd
from PIL import Image
H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H0,'..','..','..','blender'))
W,H,F=1920,1080,1900.
# where the rim of the drum lies in the last picture, and its horizon: from the .json beside that picture (drum_end.py writes one; for a new picture write it by hand)
_j=os.path.splitext(sys.argv[4])[0]+'.json' if len(sys.argv)>4 else ''; LAST=json.load(open(_j)) if os.path.exists(_j) else dict(rim=[1003,832,918,176,-7.3],sky=170)
rng=np.random.default_rng(11)
def ease(t,p,q): u=np.clip((np.asarray(t,float)-p)/(q-p),0,1); return u*u*u*(u*(6*u-15)+10)
def lin(c): c=np.asarray(c,np.float32); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055).astype(np.float32)
HEAT=np.array([[0,0,0,0],[.22,.10,.006,0],[.45,.75,.10,.008],[.65,1.9,.48,.05],[.85,3.4,1.45,.30],[1.05,4.8,2.7,.85],[1.3,6.6,4.6,2.0]])
def glow(T): T=np.clip(T,0,1.3); return np.stack([np.interp(T,HEAT[:,0],HEAT[:,k]) for k in (1,2,3)],-1).astype(np.float32)
# ---------- the letters: solid, with a chiselled ridge, in units of the world (the name is about 8 wide)
S=172
def letters():
    import glyphs_title as G; from shapely import affinity,contains_xy
    _,chars,sh,kern=G.design(); polys=[]
    def line(text,size,track,y):
        x=0;L=[];last=None
        for ch in text:
            if ch==' ': x+=250+track; last=None; continue
            n=chars[ch]; q,off,adv=sh[n]
            if last: x+=kern.get((last,n),0) if isinstance(kern,dict) else 0
            L.append(affinity.translate(q,x+off,0)); x+=adv+track; last=n
        a=L[0].bounds[0]; b=L[-1].bounds[2]; k=size/700
        return [affinity.scale(affinity.translate(q,-(a+b)/2,0),k,k,origin=(0,0)).__class__ and affinity.translate(affinity.scale(affinity.translate(q,-(a+b)/2,0),k,k,origin=(0,0)),0,y) for q in L]
    polys=line('Kang Way',1.24,30,-.08)+line('GAMES',.47,260,-1.05)
    w,h=int(8.9*S),int(3.6*S); q=3; m=np.zeros((h*q,w*q),bool)
    X=(np.arange(w*q)+.5)/q/S-8.9/2; Y=1.8-(np.arange(h*q)+.5)/q/S
    for p in polys:
        a,b,c,d=p.bounds; i=(X>a-.02)&(X<c+.02); j=(Y>b-.02)&(Y<d+.02); xx,yy=np.meshgrid(X[i],Y[j]); m[np.ix_(j,i)]|=contains_xy(p,xx,yy)
    box=lambda a:a.reshape(h,q,w,q).mean((1,3)).astype(np.float32); d=nd.distance_transform_edt(m)/q
    big=9.; small=4.6; lim=np.where((Y<-.42)[:,None],small,big); z=lim*(1-(1-np.clip(d/lim,0,1))**1.35); z=nd.gaussian_filter(z,1.6)
    def noise(s): a=nd.gaussian_filter(np.random.default_rng(int(s*10)).standard_normal((h*q,w*q)).astype(np.float32),s); return a/a.std()
    n1,n2,n3=noise(3),noise(9),noise(40); z=z+.045*n1+.30*n2
    gy,gx=np.gradient(z,1/q); n=np.stack([-gx,gy,np.ones_like(gx)*1.0],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    return dict(a=box(m),d=box(d),n=np.stack([box(n[...,k]) for k in range(3)],-1),n1=box(n1),n2=box(n2),n3=box(n3),w=w,h=h)
def cached():
    f=os.path.join(os.environ.get('EMBERS_TMP','/tmp'),'embers_letters_%d.npz'%os.stat(__file__).st_mtime)
    try: return dict(np.load(f))
    except Exception: L=letters(); np.savez(f+'%d.npz'%os.getpid(),**L); os.replace(f+'%d.npz'%os.getpid(),f); return L
L=cached(); LW,LH=int(L['w']),int(L['h'])
# ---------- light that flies: every ember is a short stroke of light with the size that lens and focus give it
@njit(fastmath=True,cache=True)
def strokes(im,x,y,r,v,col):
    n,n1=x.shape; h,w,_=im.shape
    for i in range(n):
        if v[i]<=1e-5: continue
        R=r[i]; e=R+1.2; k=n1 if abs(x[i,n1-1]-x[i,0])+abs(y[i,n1-1]-y[i,0])>2.5*R else 2       # a soft disc that hardly moves is one stroke
        for s in range(k-1):
            x0,y0,x1,y1=x[i,s],y[i,s],x[i,s+1],y[i,s+1]
            if k==2: x1,y1=x[i,n1-1],y[i,n1-1]
            a=int(max(0,math.floor(min(x0,x1)-e))); b=int(min(w-1,math.ceil(max(x0,x1)+e))); c=int(max(0,math.floor(min(y0,y1)-e))); d=int(min(h-1,math.ceil(max(y0,y1)+e)))
            if a>b or c>d: continue
            dx,dy=x1-x0,y1-y0; q=dx*dx+dy*dy; I=v[i]; soft=min(1.2,.45+R*.12); 
            for py in range(c,d+1):
                for px in range(a,b+1):
                    u=((px-x0)*dx+(py-y0)*dy)/q if q>1e-9 else 0.
                    if u<0:
                        if s>0: continue
                        u=0.
                    elif u>=1:
                        if s<k-2: continue
                        u=1.
                    ex=px-x0-u*dx; ey=py-y0-u*dy; D=math.sqrt(ex*ex+ey*ey)
                    if D>=R+soft: continue
                    g=1. if D<=R-soft else (R+soft-D)/(2*soft)
                    if g>1: g=1.
                    if R>5: g*=.80+.30*(D/R)**3      # a lens draws the rim of a soft disc a little brighter
                    g*=I
                    im[py,px,0]+=g*col[i,0]; im[py,px,1]+=g*col[i,1]; im[py,px,2]+=g*col[i,2]
@njit(fastmath=True,cache=True)
def tile(T,x,y,out):
    n=T.shape[0]; h,w=x.shape
    for j in range(h):
        for i in range(w):
            a=x[j,i]; b=y[j,i]; u=math.floor(a); v=math.floor(b); f=a-u; g=b-v; f=f*f*(3-2*f); g=g*g*(3-2*g); u=int(u)%n; v=int(v)%n; U=(u+1)%n; V=(v+1)%n
            out[j,i]=(T[v,u]*(1-f)+T[v,U]*f)*(1-g)+(T[V,u]*(1-f)+T[V,U]*f)*g
def fog(n=512):
    g=np.random.default_rng(5); a=np.zeros((n,n),np.float32)
    for s,k in ((64,1.),(32,.55),(16,.30),(8,.17),(4,.09),(2,.05)): b=nd.gaussian_filter(g.standard_normal((n,n)),s,mode='wrap'); a+=k*b/b.std()
    return (a/a.std()).astype(np.float32)
FOG=fog()
def sample(x,y): o=np.empty(x.shape,np.float32); tile(FOG,x.astype(np.float32),y.astype(np.float32),o); return o
# ---------- the lens
def cam(t):
    s=ease(t,-.7,2.15); sink=ease(t,3.98,5.62); hold=np.clip(t,0,6)*(1-sink)+4.5*sink
    x=-13*(1-s)+.55*math.sin((hold-3.1)*.55); y=-2.28+.5*(1-s)-2.35*sink; z=-14.6+2.3*s+.13*hold-.75*sink
    return np.array([x,y,z]),(1-s)*760,830+(1-s)*-90-(830-LAST['sky'])*sink          # place, turn to the side and height of the horizon in picture points
def focus(t): return 2.9+(12.1-2.9)*float(ease(t,.75,1.95))-(3.1)*float(ease(t,4.2,5.4))
def opening(t): return .075+.045*float(ease(t,.9,2.0))
def project(p,t):
    c,px,hy=cam(t); d=p-c; z=np.maximum(d[...,2],.05); return 960+px+F*d[...,0]/z,hy-F*d[...,1]/z,d[...,2]
# ---------- the ways of the embers
KW=rng.normal(size=(5,3))*np.array([.35,.6,.9,1.4,2.2])[:,None]; KP=rng.uniform(0,6.28,(5,3)); KA=np.array([.5,.32,.22,.13,.08])
def curl(p,t):
    o=np.zeros_like(p)
    for k in range(5):
        q=p@KW[k]+t*(1.1+.5*k); o[...,0]+=KA[k]*np.sin(q+KP[k,0]); o[...,1]+=KA[k]*np.sin(q*1.1+KP[k,1]); o[...,2]+=KA[k]*np.sin(q*.9+KP[k,2])
    return o
RA,RB=np.array([5.55,0,0]),np.array([0,2.95,4.4]); RC=np.array([0,.42,0]); OM=2*math.pi/1.05
def slow(t): t=np.asarray(t,float); u=np.maximum(0,t-1.9); return np.minimum(t,1.9)+.03*u+.97*.30*(1-np.exp(-u/.30))
def way(s):
    """where the lead ember is at its time s: past the lens from the left, then round and round the place of the name"""
    s=np.asarray(s,float); e=ease(s,-.7,2.15); z=2.35+.45*np.sin(3*s)+1.5*np.maximum(0,s)**2; q=np.stack([-13*(1-e)+(200+1150*s+120*np.sin(5*s)-960-(1-e)*760)/F*z,-1.72-.30+.55*s+.30*np.sin(4.2*s+.6),-14.6+2.3*e+z],-1)
    a=-2.35+OM*(s-1.0); r=RC+np.cos(a)[...,None]*RA+np.sin(a)[...,None]*RB; k=ease(s,.62,1.42)[...,None]; return q*(1-k)+r*k
def pick(n):
    a=(L['a']>.6)&(L['d']>1); j,i=np.nonzero(a); w=np.where((1.8-j/S)<-.42,1.5,1.); k=rng.choice(len(j),n,p=w/w.sum()); x=(i[k]+rng.random(n))/S-8.9/2; y=1.8-(j[k]+rng.random(n))/S; return np.stack([x,y,rng.uniform(0,.3,n)],1),j[k],i[k]
YY,XX=np.mgrid[0:LH,0:LW].astype(np.float32); LX=XX/S-8.9/2; LY=1.8-YY/S
ARR=(2.12+.17*(np.abs(LX)/4)+.055*L['n3']+.018*L['n2']).astype(np.float32); ARR=np.clip(ARR,2.03,2.44)          # when a spot of the name is there
OFF=np.clip(4.02+.10*np.abs(LX)/4+.045*L['n3']+.03*L['n2'],3.99,4.25).astype(np.float32)                       # and when it flies away
NA,NB,NC,ND=15000,5200,900,17000
A_to,j,i=pick(NA); A_at=ARR[j,i]; A_d=.98*rng.random(NA)**.85; A_o=rng.normal(size=(NA,3)); A_o*=(rng.random((NA,1))**.6*.85+.15); A_j=np.minimum(.50+rng.random(NA)**.7*1.1,1.6); A_s=.0075+.010*rng.random(NA)**3; A_h=.42+.42*rng.random(NA)**1.6
B_d=1.5*rng.random(NB); B_o=rng.normal(size=(NB,3))*1.25; B_j=.28+rng.random(NB)*1.3; B_s=.0065+.013*rng.random(NB)**4; B_h=.42+.5*rng.random(NB); B_f=2.3+1.75*rng.random(NB)**2.6
C_p=np.stack([rng.uniform(-15,11,NC),rng.uniform(-7,6,NC),rng.uniform(-12.5,9,NC)],1); C_s=.006+.010*rng.random(NC)**3; C_h=.35+.45*rng.random(NC); C_v=rng.uniform(.15,.6,NC); C_w=rng.uniform(0,6.28,NC)
D_p,j,i=pick(ND); D_t=OFF[j,i]+rng.random(ND)*.05; g=rng.normal(size=(ND,3)); D_v=np.stack([D_p[:,0]*1.5,(D_p[:,1]+.2)*2.0+1.1,np.full(ND,-1.5)],1)+g*np.array([2.1,2.0,2.8])*(.35+1.25*rng.random((ND,1))**2.2); D_s=.0062+.012*rng.random(ND)**4; D_h=.6+.5*rng.random(ND); D_fall=rng.uniform(.9,2.0,ND)
# the skin of the drum: its rim in the last picture, set into space in front of the lens at rest
END=(*LAST['rim'][:4],math.radians(LAST['rim'][4])); DZ=9.0; CE,PE,HE=cam(6.0)
def skin(r,a,up=0.):
    u=r*END[2]*np.cos(a); v=r*END[3]*np.sin(a); c,s=math.cos(END[4]),math.sin(END[4]); X=END[0]+u*c-v*s; Y=END[1]+u*s+v*c-up; z=DZ-2.6*r*np.sin(a); return np.stack([CE[0]+(X-960)*z/F,CE[1]-(Y-HE)*z/F,CE[2]+z],-1)
D_l=np.sqrt(rng.random(ND))*.93; D_a=rng.uniform(0,6.283,ND); D_land=skin(D_l,D_a); D_when=np.clip(4.98+.62*rng.random(ND)**.9,0,5.62); D_far=rng.random(ND)>.50
def A(t):
    s=slow(t)-A_d; c=way(s); wide=(.20+.30*ease(s,.3,1.2))*(.55+1.7*np.exp(-np.maximum(0,t-A_j)*3.2)); a=4.2*t+A_d*9; o=np.stack([A_o[:,0],A_o[:,1]*np.cos(a)-A_o[:,2]*np.sin(a),A_o[:,1]*np.sin(a)+A_o[:,2]*np.cos(a)],1)*wide[:,None]
    p=c+o; p=p+curl(p,t*1.5)*.42; k=ease(t,A_at-.40,A_at)[:,None]; swirl=np.sin(k*math.pi)*np.stack([A_o[:,1],A_o[:,0],A_o[:,2]-1],1)*.45; return p*(1-k)+A_to*k+swirl
def B(t):
    s=slow(t)-B_d; p=way(s)+B_o*(.24+.36*ease(s,.3,1.2)+.35*max(0,t-2.1)**1.3)[:,None]*(.6+2.6*np.exp(-np.maximum(0,t-B_j)*3.2))[:,None]; return p+curl(p,slow(t)*1.2+.3*t)*(.45+.16*max(0,t-2.))+np.array([0,.28,0])*max(0,t-2.2)**1.5
def C(t): p=C_p+np.stack([.25*np.sin(t*.8+C_w),C_v*t*(1 if t<4 else 1),.2*np.cos(t*.7+C_w)],1); return p+curl(p*.7,t*.7)*.5
def D(t):
    u=np.maximum(0,t-D_t)[:,None]; k=2.6; p=D_p+D_v*(1-np.exp(-k*u))/k; p=p+np.array([0,-1.,0])*(D_fall[:,None]*(u-(1-np.exp(-1.6*u))/1.6))+curl(p,t)*.55*np.minimum(1,u*1.3)
    q=ease(t,D_t+.22,D_when)[:,None]; return np.where(D_far[:,None],p,p*(1-q)+D_land*q)
# the first ember is a little coal: many hot flakes that tumble together
NE=170; E_o=rng.normal(size=(NE,3)); E_o/=np.linalg.norm(E_o,axis=1,keepdims=True); E_o*=np.array([.085,.045,.05])*(rng.random((NE,1))**.35); E_h=np.clip(.34+.50*rng.random(NE)**1.5+.12*(E_o[:,0]>0),0,1.1)
def Ew(t): a,b=7*t,4*t; o=np.stack([E_o[:,0]*math.cos(a)-E_o[:,1]*math.sin(a),E_o[:,0]*math.sin(a)+E_o[:,1]*math.cos(a),E_o[:,2]],1); o=np.stack([o[:,0]*math.cos(b)-o[:,2]*math.sin(b),o[:,1],o[:,0]*math.sin(b)+o[:,2]*math.cos(b)],1); return way(np.full(NE,float(slow(t))))+o*(1-.6*float(ease(t,.6,1.5)))
SH=.42/24; TIMES=(-.5,-.17,.17,.5)
def fly(fn,t,size,heat,bright,front,back,only=None):
    sh=SH*(1-.5*float(ease(t,2.4,2.9)*(1-ease(t,3.9,4.0)))); P=[fn(t+q*sh) for q in TIMES]; Q=[project(p,t+q*sh) for p,q in zip(P,TIMES)]; x=np.stack([q[0] for q in Q],1); y=np.stack([q[1] for q in Q],1); z=np.mean([q[2] for q in Q],0); wz=np.mean([p[:,2] for p in P],0)
    ok=(z>.28)&(bright>1e-3); zz=np.maximum(z,.28); own=size*F/zz; coc=.66*opening(t)*F*np.abs(1/zz-1/focus(t)); r=np.sqrt(own**2+coc**2+.62); length=np.hypot(np.diff(x,axis=1),np.diff(y,axis=1)).sum(1)
    v=bright*own**2*1.5/(r*r+.62*r*length); v=np.minimum(v,3.)*np.clip((zz-.28)/.5,0,1); col=glow(heat)
    for im,s in ((front,ok&(wz<=.05)),(back,ok&(wz>.05))):
        s=s&(x.max(1)>-r-2)&(x.min(1)<W+r+2)&(y.max(1)>-r-2)&(y.min(1)<H+r+2)
        if s.any(): strokes(im,x[s].astype(np.float32),y[s].astype(np.float32),r[s].astype(np.float32),v[s].astype(np.float32),col[s])
def soft(x,s):
    q=max(1,int(s/3)); h,w=H//q,W//q; o=np.empty_like(x)
    for k in range(3): a=np.asarray(Image.fromarray(x[...,k]).resize((w,h),Image.BOX)); o[...,k]=np.asarray(Image.fromarray(nd.gaussian_filter(a,s/q)).resize((W,H),Image.BICUBIC))
    return np.maximum(o,0)
TN=120; tr=np.random.default_rng(23); mid=tr.uniform(-130,130,26); T_x=np.where(tr.random(TN)<.62,mid[tr.integers(0,26,TN)]+tr.normal(0,3.4,TN),tr.uniform(-140,140,TN)); T_p=np.stack([T_x,-2.28-.6+np.abs(tr.normal(0,1.5,TN))*np.where(tr.random(TN)<.3,2.2,.7),tr.uniform(60,100,TN)],1); T_b=tr.uniform(.22,.95,TN)*np.where(T_p[:,1]>-.6,.45,1); T_w=tr.uniform(0,6.28,TN)
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
def tone(x): x=1-np.exp(-np.maximum(x,0)*1.05); return srgb(x*(x+.012)/(x+.030))           # deep shadows, soft lights
def night(t):
    c,px,hy=cam(t); d=(hy-gy[:,:1])/1080; K=[-1.,0,.10,.26,.55,1.0]; col=np.array([[2,3,6],[4,5,9],[38,41,53],[29,37,52],[20,32,48],[10,20,34]])/255; e=.018; y=np.where(d<0,-(1-np.exp(d/e)),d); hill=np.interp(gx[0]+0,np.arange(W),np.zeros(W))
    a=np.stack([np.interp(y[:,0],[-1,-.0001,.05,.26,.55,1.],lin(col)[:,k]) for k in range(3)],-1)*(1-float(ease(t,4.3,5.2))*np.array([.45,.42,.36])); a=nd.gaussian_filter1d(a,9,axis=0); im=np.repeat(a[:,None],W,1).astype(np.float32)
    f=1-float(ease(t,4.35,5.35)); Q=[project(T_p,t+q*SH) for q in TIMES]; x=np.stack([q[0] for q in Q],1); y=np.stack([q[1] for q in Q],1); r=np.full(TN,opening(t)*F*abs(1/75-1/focus(t))+2)
    r=np.minimum(r*(1+.0*T_b),62); fl=T_b*(1+.10*np.sin(9*t+T_w)+.06*np.sin(23*t+2*T_w))*f*(28/np.maximum(r,20))**.7; colr=np.repeat(np.array([[1.25,.36,.045]],np.float32),TN,0); strokes(im,x.astype(np.float32),y.astype(np.float32),r.astype(np.float32),(fl*.55).astype(np.float32),colr); return im
KEY=np.array([-.45,.62,.64]); RIM=np.array([.55,.75,.35]); FIRE=np.array([.1,-.85,.5])
def name(t):
    """the letters as light and cover, on their own sheet"""
    n=L['n']; k=lambda v:np.clip(n@(v/np.linalg.norm(v)),0,1); half=KEY/np.linalg.norm(KEY)+np.array([0,0,1.]); sp=np.clip(n@(half/np.linalg.norm(half)),0,1)
    a=L['a']*np.clip((t-ARR)/.05+.5,0,1); age=np.maximum(0,t-ARR); edge=np.exp(-L['d']/3.2); T=.33+.050*L['n2']+.03*L['n1']-.12*edge+(1.28-.33)*np.exp(-age/(.50+.05*L['n3'].clip(-2,2)-.14*edge))
    if t>3.95: T=T+1.0*float(ease(t,3.955,4.03)); a=a*np.clip((OFF-t)/.05+.5,0,1); T=T+.3*np.exp(-np.maximum(0,OFF-t)/.05)
    face=.30+.50*np.clip(n[...,2],0,1)**2+.45*k(KEY)**2; cold=np.clip((.85-T)/.4,0,1); walk=np.exp(-((LX*.92+LY*.35-(-7.5+(t-2.55)*8.2))/.55)**2)
    gold=np.array([1.,.43,.075]); C1=(k(KEY)**2.6*1.45+.030)[...,None]*gold+(sp**26*1.5+sp**140*3.*0+walk*(.25+2.4*sp**8))[...,None]*np.array([1.,.66,.26])+(k(RIM)**3*.07)[...,None]*np.array([.35,.55,1.])+(k(FIRE)**1.2*.55)[...,None]*np.array([1.,.30,.05])
    return a,glow(T)*face[...,None]*(.62+.38*(1-cold))[...,None]+C1*cold[...,None]*(1+.05*L['n1'])[...,None],T
def lay(sheet,t,z,flt=Image.BILINEAR):
    """a sheet of the letters' plane at depth z, seen through the lens"""
    c,px,hy=cam(t); g=F/(z-c[2]); k=S/g; x0=960+px-c[0]*g; y0=hy+c[1]*g; return np.asarray(Image.fromarray(sheet.astype(np.float32)).transform((W,H),Image.AFFINE,(k,0,-x0*k+8.9/2*S,0,k,-y0*k+1.8*S),flt),np.float32)
def frame(n,real):
    t=n/24; zero=lambda:np.zeros((H,W,3),np.float32); front,back=zero(),zero()
    blink=lambda s,f=9:1+.22*np.sin(f*t+s*6283)
    if t<2.6: b=ease(t,A_j,A_j+.3)*(1-ease(t,A_at-.03,A_at+.05)); fly(A,t,A_s,A_h*(1+.2*float(ease(t,1.8,2.05))),b*blink(A_h)*(.36+.25*float(ease(t,2.02,2.2))),front,back)
    if t<4.6: b=ease(t,B_j,B_j+.3)*(1-ease(t,B_f,B_f+.5)); fly(B,t,B_s,B_h*(1-.25*float(ease(t,2.2,3.4))),b*blink(B_h)*(.45+.4*float(ease(t,2.2,2.8))),front,back)
    if t<2.3: fly(Ew,t,np.full(NE,.0105),E_h+.1*np.sin(t*17+E_o[:,1]*60),np.full(NE,.42*float(1-ease(t,1.9,2.2))),front,back)
    fly(C,t,C_s,C_h,blink(C_h,5)*.8*float(ease(t,-.3,.5))*(1-float(ease(t,4.6,5.5))),front,back)
    if t>3.95:
        u=np.maximum(0,t-D_t); land=np.maximum(0,t-D_when); h=np.clip(D_h*1.15*np.exp(-u*.42)+.12*np.exp(-u*7),.2,1.3); b=(t>D_t)*np.where(D_far,1-ease(t,4.7+D_l*.5,5.2+D_l*.5),1-.45*ease(t,D_when,D_when+.2))*(1-float(ease(t,5.52,5.95))); fly(D,t,D_s,h*np.where(D_far,1,1-.25*ease(land,0,.35)),b*blink(D_h,13)*1.15,front,back)
    img=night(t)+back; hot=back.copy()
    if 2.0<t<4.35:
        a,col,T=name(t); m=(a*255); depth=np.linspace(.34,.03,12)
        for q,z in enumerate(depth):       # the thickness of the letters, from the back to the front
            c=np.clip(lay(m,t,z)/255,0,1)[...,None]; s=q/11; Tm=float(np.clip(.36+.75*math.exp(-max(0,t-2.25)/.5)+1.0*float(ease(t,3.955,4.03)),0,1.3)); side=glow(Tm-.16*(1-s))*(.10+.26*s*s)+np.array([.030,.011,.003])*(.3+s); img=img*(1-c)+side*c; hot=hot*(1-c)+side*c*.8
        c=np.clip(lay(m,t,0,Image.BICUBIC)/255,0,1)[...,None]; f=np.stack([lay(col[...,k],t,0,Image.BICUBIC) for k in range(3)],-1).clip(0); img=img*(1-c)+f*c; hot=hot*(1-c)+np.minimum(f,4)*c*(.55 if t<3.95 else 1)
    img=img+front; hot=hot+front
    g1,g2,g3=soft(hot,5),soft(hot,24),soft(hot,110)
    # thin smoke, lit by the embers, blue where only the night is
    c,px,hy=cam(t); d=0
    for sc,dep,am,sp in ((.0062,16.,.62,.55),(.0100,8.,.45,.95)):
        k=1/2; X=(gx[::2,::2]-960-px)*sc+c[0]*F/dep*sc; Y=(gy[::2,::2]-hy)*sc-c[1]*F/dep*sc; X=X*22; Y=Y*30+t*26*sp; wx=sample(X*.35+40+t*3,Y*.35); wy=sample(X*.35-90,Y*.35+77-t*2.4); q=sample(X+wx*17,Y+wy*17); d=d+am*np.clip(q*.55+.28,0,2)**1.5
    d=np.asarray(Image.fromarray(d.astype(np.float32)).resize((W,H),Image.BICUBIC)).clip(0)[...,None]
    flash=1+.9*math.exp(-max(0,t-2.03)*5)*(t>=2.0)+1.4*math.exp(-max(0,t-4.0)*4.5)*(t>=3.99)
    img=img+d*(g3*.95*flash*np.array([1.,.78,.62],np.float32)+g2*.16+np.array([.0032,.0050,.0085],np.float32)*(1-float(ease(t,4.6,5.5))))+g1*.36+g2*.20+g3*(.20*flash)
    v=1-.30*(((gx-960)/1150)**2+((gy-540)/900)**2)*(1-float(ease(t,4.7,5.8))); img=img*np.clip(v,0,1)[...,None]
    fx=tone(img)
    if t>4.1:                                # the real drum comes up from below into the light of the embers
        P=skin(np.zeros(1),np.zeros(1)); x,y,z=[float(q[0]) for q in project(P,t)]; x2,y2,_=[float(q[0]) for q in project(P,t+SH)]; k=DZ/z; I=(1/k,0,END[0]-x/k+160,0,1/k,END[1]-y/k); R=np.stack([np.asarray(Image.fromarray(np.pad(real[...,q],((0,0),(160,160)),'edge')).transform((W,H),Image.AFFINE,I,Image.BICUBIC),np.float32) for q in range(3)],-1) if n<143 else real
        dy=abs(y2-y); R=nd.uniform_filter1d(R,int(dy),axis=0) if dy>2 else R
        q=(gy-y)/k+END[1]; top=max(0.,-(END[1]-y/k)*k); cut=np.clip((q-0)/max(1.,min(330.,top*1.6)),0,1) if top>.5 else np.ones_like(q); cut=cut*cut*(3-2*cut)
        X=(gx-x)/k; Y=(gy-y)/k; far=np.clip(np.hypot(X/1250,Y/980),0,1); base=ease(t,4.72+.50*far,5.50+.42*far); near=np.clip(g3.sum(-1)*1.9+g2.sum(-1)*.55,0,1.0)*(1-ease(t,5.35,5.94))*np.exp(-np.hypot(X/1000,Y/250)**4); lightm=(base+near*(1-base))*cut; Rl=srgb(lin(np.clip(R,0,1))*lightm[...,None]); w=(cut*ease(t,4.3,5.4))[...,None]
        night_=tone(night(t)); fx=np.clip(fx-night_*w,0,1)
        fx=fx*(1-float(ease(t,5.62,5.95))); fx=1-(1-fx)*(1-Rl)
    fx=fx*float(ease(t,-.12,.30)) if t<.31 else fx                # it begins in the dark
    grain=np.random.default_rng(n).normal(0,.0055,(H,W,1))*(1-float(ease(t,4.8,5.8))); return Image.fromarray((np.clip(fx+grain,0,1)*255+.5).astype('uint8'))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]; st=int(sys.argv[5]) if len(sys.argv)>5 else 1; os.makedirs(out,exist_ok=True); real=np.asarray(Image.open(sys.argv[4]).convert('RGB').resize((W,H)),np.float32)/255
    for n in range(a,b+1,st): frame(n,real).save(f'{out}/{n:04d}.png',compress_level=1); print('PIC',n,flush=True)
