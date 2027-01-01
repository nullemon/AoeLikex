"""The great street of the royal city, laid with old hand-cut slabs: one plan for the whole street, the same from near and from above.

    python paving.py <folder>        cuts the slabs and keeps the plan (near.npz, *.png); only numpy, scipy, pillow
Across the street: a roadway of large slabs in uneven courses, a shallow gutter at both sides, a low kerb of long stones, behind it earth with single slabs, weeds and grass up to the houses.
Before the gate and in its passage the slabs run from wall to wall. x along the street (0: the gate), y across, metres."""
import os,sys,math,numpy as np
ROAD,GUT,KERB,SIDE=3.42,3.80,4.12,7.6          # half the roadway, outer edge of the gutter, of the kerb, of the whole plan
NEAR=(-21.,60.,.012); FAR=(60.,0.,.035)          # from, to, size of a point
STONE=('#978468','#8f7b60','#a89171','#857459','#947a60','#94826a','#a69a80','#8a7764','#98806a')
lin=lambda h: np.array([(lambda c: c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (1,3,5)])
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))


def fog(shape,px,size,seed,stretch=(1,1)):
    """Smooth patches -1..1; size in metres."""
    from scipy.ndimage import zoom
    g=np.random.RandomState(seed); a=[max(2,int(s*px/size/k)+3) for s,k in zip(shape,stretch)]; q=zoom(g.uniform(-1,1,a).astype(np.float32),[(s+8)/(v-1) for s,v in zip(shape,a)],order=3 if max(shape)<9000 else 1,mode='nearest',grid_mode=False); return q[:shape[0],:shape[1]]
def fine(shape,px,size,seed,n=4,rough=.55,stretch=(1,1)): return sum(rough**i*fog(shape,px,size/2.03**i,seed+31*i,stretch) for i in range(n))/sum(rough**i for i in range(n))


class Courses:
    """Rows of stones laid by hand: every row has its own depth, its ends wander, its stones have their own lengths; some are two smaller ones."""
    def __init__(s,x0,x1,deep,long,seed,swing=.05,split=.16):
        g=s.g=np.random.RandomState(seed); n=int((x1-x0)/deep[0])+4; s.x=x0-deep[1]+np.r_[0,np.cumsum(g.uniform(*deep,n))]; s.sw,s.ph=swing,g.uniform(0,6.28,(n+1,3)); s.seed=seed; s.cut=[]
        for i in range(n): c=-9.+np.r_[0,np.cumsum(g.uniform(*long,int(20/long[0])))]; s.cut.append(c[c<9.5])
        m=max(len(c) for c in s.cut)+2; s.C=np.array([np.r_[c,np.full(m-len(c),99.)+np.arange(m-len(c))] for c in s.cut]); s.R=g.rand(n,m,8); s.split=split
    def edge(s,i,y): p=s.ph[i]; return s.x[i]+s.sw*(np.sin(1.1*y+p[...,0])+.6*np.sin(2.7*y+p[...,1])+.25*np.sin(6.1*y+p[...,2]))/1.85
    def at(s,X,Y):
        """for every place: how far to the nearest joint, chance numbers of its stone, the place on the stone (from its middle)"""
        i=np.clip(np.searchsorted(s.x,X)-1,0,len(s.x)-2); i=np.where(X<s.edge(i,Y),np.maximum(i-1,0),i); i=np.where(X>=s.edge(np.minimum(i+1,len(s.x)-1),Y),np.minimum(i+1,len(s.x)-2),i); a,b=s.edge(i,Y),s.edge(i+1,Y)
        sl=.10*(X-(a+b)/2)*np.sin(i*7.3); y=Y+sl; C=s.C[i]; j=np.clip((C<=y[...,None]).sum(-1)-1,0,s.C.shape[1]-2); c0,c1=np.take_along_axis(C,j[...,None],-1)[...,0],np.take_along_axis(C,j[...,None]+1,-1)[...,0]; r=s.R[i,j]; d=np.minimum(np.minimum(X-a,b-X),np.minimum(y-c0,c1-y)); mx,my=(a+b)/2,(c0+c1)/2
        t=r[...,6]<s.split; q=X-(a+(b-a)*(.38+.24*r[...,7])); d=np.where(t,np.minimum(d,np.abs(q)),d); r=np.where((t&(q>0))[...,None],np.roll(r,3,-1),r); return d.astype(np.float32),r.astype(np.float32),(X-mx).astype(np.float32),(y-my).astype(np.float32)


def plan(x0,x1,px_,seed=3,log=print):
    """colour (linear), height (m), smoothness 0..1, green 0..1 on a grid (x, y)"""
    nx,ny=int(round((x1-x0)/px_)),int(round(2*SIDE/px_)); px=px_; y=((np.arange(ny)+.5)*px-SIDE).astype(np.float32); road=Courses(-22,700,(.55,1.12),(.62,1.75),seed,.045); kerb=[Courses(-22,700,(.80,1.7),(30,31),seed+1+50*i,.0,0.) for i in (0,1)]; slab=Courses(-22,700,(.5,.95),(.5,1.2),seed+2,.07,.2); pal=np.array([lin(h) for h in STONE],np.float32); out=[]
    for a in range(0,nx,1500):
        n=min(1500,nx-a); x=((np.arange(n)+a+.5)*px+x0).astype(np.float32); X,Y=np.meshgrid(x,y,indexing='ij'); A=abs(Y); sh=X.shape; s0=int((a*px+x0)*10)+977
        wob=lambda k,s: np.interp(X[:,0],np.arange(-30,760,s),np.random.RandomState(seed*10+k).uniform(-1,1,len(np.arange(-30,760,s))))[:,None]
        f=lambda size,k,**q: world(X,Y,size,seed*100+k,**q)
        d,r,u,v=road.at(X+.035*f(.5,1),Y+.035*f(.5,2)); K_=[q.at(X+.02*f(.5,3),0*Y+.5) for q in kerb]; dk,rk,uk,vk=[np.where((Y>0)[...,None] if K_[0][i].ndim==3 else Y>0,K_[1][i],K_[0][i]) for i in range(4)]; ds,rs,us,vs=slab.at(X+.05*f(.5,4),Y+.05*f(.5,5))
        half=ROAD+.03*wob(1,.9); inside=(X<5.6)&(X>-1.9); front=X<-1.0; wide=np.where(front,9.,np.where(inside,9.,half)); isroad=A<wide; isgut=~isroad&(A<GUT+.02*wob(2,.7)); iskerb=~isroad&~isgut&(A<KERB+.03*wob(3,1.1)); isside=~(isroad|isgut|iskerb)
        mx,my=X-us,Y-vs; near_=.5+.5*np.sin(mx*1.9/2.6+3*np.sin(mx*.37)+np.sign(my)*1.3)*np.cos(my*.8+mx*.21); here=(rs[...,0]<.10+.62*near_**1.5)&(np.abs(my)-KERB>.42); single=isside&here&(A>KERB+.34+.10*f(.4,40))          # single slabs on the earth beside the road
        D=np.where(isroad,np.minimum(d,np.where(front|inside,9.,half-A)),np.where(iskerb,np.minimum(dk,np.minimum(A-GUT,KERB-A)+.01),np.where(single,ds,-.02))); Q=np.where(iskerb[...,None],rk,np.where(single[...,None],rs,r)); U=np.where(iskerb,uk,np.where(single,us,u)); V=np.where(iskerb,0,np.where(single,vs,v))
        gap=.010+.012*Q[...,1]; cart=np.exp(-((A-.78)/.24)**2)*(.75+.25*f(5.,9))*isroad; walk_=np.exp(-((A-2.2)/1.2)**2)*isroad; chip=f(.16,10)+.6*f(.07,11); e=np.clip((D-gap+.010*np.minimum(chip,0))/(.045+.035*Q[...,2]),0,1); stone=D>gap
        H=-.030*(1-e)**2.2+(-.016*(Q[...,3]>.86)-.007*Q[...,4]+.010*(Q[...,5]-.5)*U+.014*(Q[...,0]-.5)*V)*e+.0035*f(.35,12)+.0016*f(.05,13)-.008*cart; ear=.010*f(.8,14)+.004*f(.12,15)
        H=np.where(isgut,-.055-.030*np.cos((A-(half+GUT)/2)/(GUT-half)*math.pi)+.3*ear,H); H=np.where(iskerb,H+.085+.012*(Q[...,5]-.5),H); H=np.where(isside,np.where(single&stone,H+.022,.012+ear-.02*sm(.6,0.,A-KERB)),H); H=np.where(isroad&~stone,-.030+.006*f(.1,16),H)
        k=(Q[...,0]*len(pal)).astype(int)%len(pal); C=pal[k]*(.80+.42*Q[...,1:2]); C=C*(1+.20*f(.6,17)+.10*f(.09,18)+.08*f(.03,19))[...,None]; vein=np.exp(-(np.abs(f(.9,20,stretch=(1,3)))/.05)**2)[...,None]; C=C*(1-.14*vein)
        grime=np.clip(.30*(1-e)+.26*sm(-.1,.7,f(1.4,21))+.10*walk_*0,0,.7)[...,None]; C=C*(1-grime)+lin('#6a5439')*grime; dust=np.clip(.10+.30*sm(.0,.8,f(3.,22))+.30*sm(2.,3.4,A)*isroad,0,.55)[...,None]; C=C*(1-dust)+lin('#a98a64')*dust; C=C*(1+.10*cart[...,None])
        earth=(lin('#7d6143')*(1+.25*f(.7,23)+.18*f(.10,24))[...,None]); damp=sm(.1,.8,f(1.7,25))[...,None]*.35; earth=earth*(1-damp)+lin('#4f3d2a')*damp; joint=lin('#4a3a28')*(1+.3*f(.08,26))[...,None]
        soil=~stone&~isgut; C=np.where((isside&~(single&stone))[...,None],earth,np.where(soil[...,None],joint,C)); C=np.where(isgut[...,None],C*.55+lin('#5c4a35')*.35,C)
        # green: moss and small grass where nobody treads: joints near the sides, gutter, along the kerb, patches on the earth
        calm=np.clip(.16+1.05*sm(1.3,2.7,A)+.25*(X<-2)*sm(3.,4.8,A),0,1)*np.clip(1-cart*1.5,0,1); pat=f(1.1,27)*.7+f(.3,28)*.5; G=np.where(isroad&~stone,calm*sm(-.15,.45,pat),0)+np.where(isgut,.5*sm(.1,.6,pat),0)+np.where((iskerb|single)&~stone,sm(-.3,.3,pat),0)+np.where(isside&~(single&stone),sm(-.05,.45,f(1.9,29)*.8+f(.35,30)*.45+.35*sm(5.4,6.3,A)+.25*np.exp(-((A-KERB)/.25)**2)),0); G=np.where(isside&(A<KERB+.62)&~single,np.maximum(G,.95*sm(-.75,-.15,f(1.3,41)+.4*f(.3,42))*sm(.62,.40,A-KERB)),G); G=np.where(isgut&(A>GUT-.13),np.maximum(G,.6*sm(-.2,.3,f(.7,43))),G); G=np.clip(G,0,1)
        mo=(G*(.55+.25*f(.06,31)))[...,None]; C=C*(1-mo)+lin('#4c5526')*mo; S=np.clip(np.where(stone&isroad,.18+.45*cart+.22*walk_*e+.15*Q[...,2],.03),0,1)*(1-.6*dust[...,0]); out.append((np.clip(C,.01,.9).astype(np.float32),H.astype(np.float32),S.astype(np.float32),G.astype(np.float32))); log('street',round(float(x[-1]),1),flush=True)
    return [np.concatenate([o[i] for o in out]) for i in range(4)]


_N={}
def world(X,Y,size,seed,stretch=(1,1)):
    """Smooth noise -1..1 that belongs to the place, so that every piece of the street fits the next one."""
    from scipy.ndimage import map_coordinates
    if seed not in _N: g=np.random.RandomState(seed); _N[seed]=(g.uniform(-1,1,(256,256)).astype(np.float32),g.uniform(0,256,2))
    T,o=_N[seed]; x=X[:,0]/size/stretch[0]+o[0]; y=Y[0]/size/stretch[1]+o[1]; i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; w=lambda t: t*t*t*(t*(6*t-15)+10); a,b=w(a)[:,None].astype(np.float32),w(b)[None].astype(np.float32); t=lambda p,q: T[np.ix_((i+p)%256,(j+q)%256)]; return ((t(0,0)*(1-a)+t(1,0)*a)*(1-b)+(t(0,1)*(1-a)+t(1,1)*a)*b)*1.35


def make(folder,end):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None; os.makedirs(folder,exist_ok=True); srgb=lambda c: np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
    for name,(a,b,p) in (('near',NEAR),('far',(FAR[0],end,FAR[2]))):
        C,H,S,G=plan(a,b,p); from scipy.ndimage import gaussian_filter; B=gaussian_filter(H,.04/p); Image.fromarray((np.clip(srgb(C),0,1)*255+.5).astype(np.uint8)).save(folder+'/%s_c.png'%name); Image.fromarray(np.clip((H-B+.05)/.1*65535,0,65535).astype(np.uint16)).save(folder+'/%s_h.png'%name); Image.fromarray((S*255).astype(np.uint8)).save(folder+'/%s_s.png'%name); q=max(1,int(round(.05/p))); n,m=G.shape[0]//q*q,G.shape[1]//q*q; np.savez_compressed(folder+'/%s.npz'%name,x0=a,x1=b,px=p,q=q,G=(G[:n,:m].reshape(n//q,q,m//q,q).mean((1,3))*255).astype(np.uint8),H=B[:n,:m].reshape(n//q,q,m//q,q).mean((1,3)).astype(np.float16)); print(name,C.shape,flush=True)
if __name__=='__main__': make(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 640.)
