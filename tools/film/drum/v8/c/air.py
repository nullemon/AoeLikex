"""Mist, sky, dust and colour for the pictures of part C (no Blender).      library; c1: python air.py c1 <folder with fNNN.exr> <folder for NNNN.png> first last [step]"""
import sys,os,math; import numpy as np, cv2, OpenEXR
cv2.setNumThreads(3)
def S(a,b,x): q=np.clip((x-a)/(b-a),0,1); return q*q*(3-2*q)
def read(p):
    """colour (premultiplied, denoised), coverage, far (metres), high, who"""
    if not os.path.exists(p): z=np.load(p[:-3]+'npz'); return tuple(z[n].astype('f4') for n in ('rgb','a','d','hi','who'))      # tween.py
    with OpenEXR.File(p,separate_channels=True) as f:      # every pass is a part of its own
        P={x.name(): x.channels for x in f.parts}; C=next(v for k,v in P.items() if 'Combined' in k); g=lambda n: next(v.pixels for k,v in C.items() if k.endswith('.'+n) or k==n).astype('f4'); rgb=np.stack([g(c) for c in 'RGB'],-1); a=np.clip(g('A'),0,1); q=lambda n: next(next(iter(v.values())).pixels for k,v in P.items() if k.endswith('.'+n)).astype('f4')
        f=q('far'); hi=q('high'); wh=q('who'); d=np.maximum(a,1e-4); f=np.clip(f/d,0,.9995); return rgb,a,60*f/(1-f),hi/d,np.clip(wh/d,0,1)
def fbm(n=1024,seed=1,beta=1.9,lo=2):
    """a cloud picture that can be laid side by side without a seam, 0..1"""
    r=np.random.default_rng(seed); F=np.fft.rfft2(r.normal(size=(n,n))); k=np.hypot(np.fft.fftfreq(n)[:,None]*n,np.fft.rfftfreq(n)[None]*n); F*=np.where(k<lo,0,1/np.maximum(k,1)**beta); q=np.fft.irfft2(F,(n,n)); q/=q.std(); return (1/(1+np.exp(-1.7*q))).astype('f4')
class Eye:
    def __init__(s,e,at,lens,w,h):
        e,at=np.array(e,float),np.array(at,float); z=at-e; z/=np.linalg.norm(z); x=np.cross(z,(0,0,1)); x/=np.linalg.norm(x); y=np.cross(x,z); u=(np.arange(w)+.5-w/2)/w*36/lens; v=-(np.arange(h)+.5-h/2)/w*36/lens; U,V=np.meshgrid(u,v); D=z+U[...,None]*x+V[...,None]*y; s.D=D.astype('f4'); s.e=e; s.R=np.linalg.norm(D,axis=-1).astype('f4'); s.N=s.D/s.R[...,None]; s.B=(x,y,z); s.f=lens/36*w; s.w,s.h=w,h
    def at(s,P):
        """places in the picture of points in the world, and how far they are"""
        q=np.asarray(P,float)-s.e; d=q@s.B[2]; return q@s.B[0]/d*s.f+s.w/2,-(q@s.B[1])/d*s.f+s.h/2,d
def sample(T,u,v): n=T.shape[0]; return cv2.remap(T,np.mod(u*n,n).astype('f4'),np.mod(v*n,n).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def agx(c,expo=0.,look=1.18,sat=1.06):
    """soft shoulder and toe like the pictures of the other scenes"""
    c=np.maximum(c*2**expo,0); l=c@np.array((.2126,.7152,.0722),'f4'); m=np.array([[.842,.078,.079],[.042,.878,.079],[.042,.078,.879]],'f4'); c=c@m.T; x=np.clip((np.log2(np.maximum(c,1e-9))+12.47393)/16.5,0,1); x2=x*x; x4=x2*x2; y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232; i=np.linalg.inv(m).astype('f4'); y=y@i.T; y=np.maximum(y,0)**1.; g=y@np.array((.2126,.7152,.0722),'f4'); y=g[...,None]+(y-g[...,None])*sat; y=.5+(y-.5)*1.; y=np.where(y<.42,.42*(np.maximum(y,0)/.42)**look,y); return np.clip(y,0,1)
def finish(c,k,grain=.006,vig=.22,tone=None):
    h,w=c.shape[:2]; Y,X=np.mgrid[:h,:w].astype('f4'); r=np.hypot((X/w-.5)*1.1,(Y/h-.5)*.9); c=c*(1-vig*S(.28,.75,r))[...,None]; g=np.random.default_rng(k).normal(0,1,(h,w)).astype('f4'); g=cv2.GaussianBlur(g,(0,0),.7*w/1920)*1.6; return np.clip(c+grain*g[...,None]*(1-.5*c),0,1)
def save(p,c): cv2.imwrite(p+'.part.png',(np.clip(c[...,::-1],0,1)*255+.5).astype('u1')); os.replace(p+'.part.png',p)
def bloom(c,thr,amt,w): b=np.maximum(c-thr,0); o=0
    
def c1(src,out,k):
    rgb,a,d,hi,who=read(f'{src}/f{k:03d}.exr'); h,w=a.shape; t=(float(os.environ.get('AT',k))-12)/24; e=(.15-.02*t,-13.6+.48*t,1.62-.03*t); E=Eye(e,(e[0]+.12+.01*t,0.,1.72),42,w,h); N=E.N; el=N[...,2]; az=np.arctan2(N[...,0],N[...,1]); T=[fbm(1024,i+3,1.75) for i in range(4)] if not hasattr(c1,'T') else c1.T; c1.T=T
    sun=np.array((-.27,.94,.135)); sun/=np.linalg.norm(sun); dt=np.maximum(N@sun.astype('f4'),0)
    low=np.array((.43,.475,.55),'f4'); top=np.array((.17,.215,.31),'f4'); glow=np.array((1.,.80,.58),'f4')
    sky=low+(top-low)*S(.02,.38,el)[...,None]; cl=sample(T[0],az*.45+.004*t,el*1.9); sky=sky*(.86+.34*S(.3,.75,cl))[...,None]; lit=((.34*dt**14+.95*dt**90)*(.35+.65*S(.5,3.2,t)))[...,None]*glow; sky=sky+lit*(.75+.5*cl[...,None]*0)
    fog=low*.84+((.28*dt**10+.42*dt**60)*(.35+.65*S(.5,3.2,t)))[...,None]*glow          # what the mist looks like from here: bright towards the hidden sun
    c=np.where(a[...,None]>1e-3,rgb/np.maximum(a,1e-3)[...,None],0)*(.62-.14*S(25,40,d))[...,None]
    # thin air: the farther, the paler; it clears in the course of the shot
    clear=S(.2,3.6,t); dist=d*E.R**0; tau=np.maximum(dist-22,0)/(50+1000*clear**1.5); Tr=np.exp(-tau)[...,None]; c=c*Tr+fog*(1-Tr)
    c=c*a[...,None]+sky*(1-a[...,None]); d2=np.where(a>.5,dist,1e4)
    # banks that drift between the ranks, far ones first
    for i,D in enumerate((620,430,310,225,165,122,92,70,54,40,27)):
        Xw=E.e[0]+N[...,0]/N[...,1]*D; Zw=E.e[2]+el/N[...,1]*D; gz=-13+72*S(48,470,D); q=Zw-gz; sc=(60+.55*D); n=sample(T[i%4],Xw/sc/2.2+.37*i+t*(1.9+.2*i%3)/sc,-q/sc/.85+.21*i-.006*t); n2=sample(T[(i+1)%4],Xw/sc*1.1-t*1.3/sc+.5*i,-q/sc*2.2+.4*i)
        open_=float(S(.45+.19*(10-i),1.45+.205*(10-i),t)); thick=1.5*(1-open_)+(.0 if D<50 else .42 if D<400 else .30)*open_; lift=S(1.1*(7+.10*D)*1.9*(1-open_)+(2.6+.022*D)*open_,-1.,q); edge=S(.36-.30*(1-open_),.78-.1*(1-open_),.66*n+.34*n2); A=np.clip(thick*edge*((.25*(1-open_)+.02)+.95*lift),0,.985)*S(D*.90,D*1.10,d2)*S(-.22,-.02,el+.10)
        fc=fog*(.90+.22*n2)[...,None]; c=c*(1-A[...,None])+fc*A[...,None]
    # light that leaks round the dark rider
    b=cv2.GaussianBlur(cv2.resize(c,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.012); c=c*.90+cv2.resize(b,(w,h))*.10; g=agx(c,.55,1.22,1.02); g=g*np.array((.975,1.,1.03),'f4'); save(f'{out}/{k:04d}.png',finish(g,k))
def plain(src,out,k,what=None):
    """the charge (A) and the meeting (E): dust stands in the land where it was raised and the riders leave it behind; 26 curtains of it, one behind the other, lit by the low sun on the left"""
    import wide; what=what or ('A' if k<60 else 'E'); rgb,a,d,hi,who=read(f'{src}/f{k:03d}.exr'); h,w=a.shape; t=(float(os.environ.get('AT',k))-12)/24; e,at,ln=wide.eye(what,(k-12)/24); E=Eye(e,at,ln,w,h); N=E.N; D=E.D; T=plain.T=[fbm(1024,i+11,1.72) for i in range(4)] if not hasattr(plain,'T') else plain.T
    el=N[...,2]; sun=np.array((-.62,.72,.24)); sun/=np.linalg.norm(sun); dt=np.maximum(N@sun.astype('f4'),0); warm=S(.55,-.55,N[...,0]/N[...,1])[...,None]          # 1 on our side, 0 on theirs
    gold=np.array((1.,.66,.34),'f4'); steel=np.array((.40,.415,.44),'f4'); hue=steel+(np.array((.95,.68,.40),'f4')-steel)*warm
    low=hue*.60; top=np.array((.13,.19,.30),'f4')+np.array((.06,.03,.0),'f4')*warm; sky=low+(top-low)*S(.0,.42,el)[...,None]; cl=S(.42,.78,sample(T[0],np.arctan2(N[...,0],N[...,1])*.35,el*1.5+.1)); sky=sky*(1-.25*cl[...,None])+cl[...,None]*hue*.22+(.35*dt**6+.9*dt**40)[...,None]*gold
    c=np.where(a[...,None]>1e-3,rgb/np.maximum(a,1e-3)[...,None],0); cold=np.array((.80,.93,1.14),'f4'); c=c*(cold+(np.array((1.10,1.,.86),'f4')-cold)*warm); haze=low*.80+(.22*dt**5)[...,None]*gold; Tr=np.exp(-np.maximum(d-18,0)/340)[...,None]; c=c*Tr+haze*(1-Tr); c=c*a[...,None]+sky*(1-a[...,None]); d2=np.where(a>.5,d,1e4)
    TT=wide.TOUCH[what]; front=float(wide.GAP0/2-wide.way(t)) if what=='A' else float(wide.way(TT)-wide.way(t)); hit=max(t-TT,0.); Y=[175,150,128,110,95,82,71,61,52,44,37,31,26,21.5,17.5,14,11,8.5,6,3.8,1.8,-.2,-2.2,-4.6,-7.5,-11]+([-14,-16.5,-18.5,-20] if hit>0 else [])
    for i,y in enumerate(Y):
        q=(y-E.e[1])/D[...,1]; x=E.e[0]+D[...,0]*q; z=E.e[2]+D[...,2]*q; dist=q*E.R; near=y<30; s1=7.+.03*max(y,0); off=i*.37
        n1=sample(T[i%4],x/s1/2.6+off+.02*t,-z/s1/2.0+off*.7+.05*t); n2=sample(T[(i+1)%4],x/s1*.9-.03*t+off,-z/s1*.75+.10*t); n=.62*n1+.38*n2; nl=.62*sample(T[i%4],(x-.45)/s1/2.6+off+.02*t,-(z+.5)/s1/2.0+off*.7+.05*t)+.38*n2
        A=0
        for s in (-1,1):
            b=s*x-front-.6                                            # metres behind the front of this side
            old=np.clip(b/9.,0,1); top_=(.5+2.9*old**.6)*(1+.5*n)*(1+.012*max(y,0)); A=A+S(-1.2,3.2,b)*S(1.,.12,z/top_)*(.55+.55*old)
        A=A*S(.40,.78,n)*(.40 if near else .34)*(1. if y>-9 else .5)
        if hit>0:      # where they meet the earth goes up
            g=1-math.exp(-hit/.30); wd=.9+10.5*g+9*hit; hh=1.2+6.5*g+5.5*hit; B=S(1.,.05,np.abs(x+.6*(n2-.5)*wd*.5)/wd)*S(1.05,.15,z/hh*(1.25-.5*n1)); A=A+B*S(.50-.34*min(hit/1.5,1),.76-.16*min(hit/1.5,1),n)*min(1.3,4*hit)*(1. if y>-3 else float(S(.10+.02*(-3-y),.62+.03*(-3-y),hit))*.9)
        A=np.clip(A*S(-.15,.12,z),0,.97)*S(dist-1.1-.03*max(y,0),dist+1.1+.03*max(y,0),d2); sh=np.clip(1+3.4*(n-nl),.45,1.7)[...,None]; wx=S(6.,-6.,x-front*0)[...,None]; dc=(steel+(np.array((.86,.55,.29),'f4')-steel)*wx)*(.42+.40*S(.2,5.,z))[...,None]*sh+(.35*dt**4)[...,None]*gold
        if hit>0: dc=dc+(np.exp(-(x/(1.5+7*hit))**2-((z-1.2)/(1.5+6*hit))**2)*(1.25*math.exp(-hit/.45)+.30*S(.2,1.2,hit)))[...,None]*np.array((1.,.76,.45),'f4')
        c=c*(1-A[...,None])+dc*A[...,None]
    if hit>0:      # at last there is nothing but dust with the light in it; it darkens a little, so that words can stand on it
        u=float(S(.5,1.25,hit)); X,Y_=np.meshgrid(np.linspace(-.5,.5,w,dtype='f4'),np.linspace(-.28,.28,h,dtype='f4')); soft=plain.S=[np.clip(.5+.5*np.tanh(.75*np.log(np.clip(fbm(1024,i+31,2.35),1e-4,1-1e-4)/(1-np.clip(fbm(1024,i+31,2.35),1e-4,1-1e-4)))/1.7),0,1) for i in range(3)] if not hasattr(plain,'S') else plain.S; layer=lambda i,sc,dx=0.,dy=0.: sample(soft[i],(X-dx)*sc/(1+.30*hit)+.13*i+.02*hit,(Y_-dy)*sc/(1+.30*hit)+.2*i-.05*hit*sc); g1,g2=layer(0,.50),layer(1,1.0); rel=(g1-layer(0,.50,.02,.02))*1.6+(g2-layer(1,1.,.012,.012))*1.3; q=.6*g1+.4*g2; L=(.10+.34*q+rel)*(1.65-.95*S(.85,2.5,hit))*(1-.62*S(.10,.60,np.hypot(X*.9+.05,Y_))); D_=np.maximum(L,.015)[...,None]*np.array((1.,.52,.20),'f4')+((.20-.08*float(S(1.2,2.6,hit)))*np.exp(-((X+.06)/.20)**2-(Y_/.13)**2))[...,None]*np.array((1.,.62,.28),'f4'); al=np.clip(u*(.75+.9*q)+max(u-.6,0)*3,0,1)[...,None]; c=c*(1-al)+D_*al
        burst=math.exp(-((hit-.10)/.11)**2)*.55; c=c+(burst*np.exp(-(X/.16)**2-((Y_-.03)/.13)**2))[...,None]*np.array((1.,.78,.48),'f4')
    b=cv2.GaussianBlur(cv2.resize(np.maximum(c-.45,0),(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.016); c=c+cv2.resize(b,(w,h))*.35; g=agx(c,.56,1.34,1.14); save(f'{out}/{k:04d}.png',finish(g,k))
def clods(c,E,t,what,V,d2,amt=1.):
    """earth that the hooves throw up: every clod flies its own curve; drawn with the blur of half a picture's time"""
    import near; h,w=c.shape[:2]; r=np.random.default_rng(41); Q=near.SHOT[what]; s=Q['s']; L=np.zeros((h,w),'f4')
    for i,(sd,x0,y0,_) in enumerate(Q['r']):
        per=near.GA[i][0]
        for n in range(-6,40):
            for leg,(land,lx,sy) in enumerate(((0.,-.95,-1),(.13,-.95,1),(.30,.15,-1),(.475,.15,1))):
                tb=Q['t0']-1.2+(n+land+.28+.13*i)*per; rs=np.random.default_rng(1000*i+10*n+leg+60); m=int(26*amt); age=t-tb
                if not 0<age<.9: continue
                v=np.c_[V*(.18+.38*rs.random(m))-V,rs.normal(0,.7,m),1.1+2.6*rs.random(m)**1.4]; p0=np.c_[x0+lx+rs.normal(0,.08,m),(y0+sy*.14+rs.normal(0,.05,m))*s,np.full(m,.03)]; sz=.0025+.0065*rs.random(m)**4
                for a_,k_ in ((age,0),):
                    P0=p0+v*a_+[0,0,-4.9*a_*a_]; P1=p0+v*(a_+.009)+[0,0,-4.9*(a_+.009)**2]; x1,y1,z1=E.at(P0); x2,y2,z2=E.at(P1)
                    for j in range(m):
                        if P0[j,2]<0 or z1[j]<.4 or not(0<=x1[j]<w and 0<=y1[j]<h) or d2[int(y1[j]),int(x1[j])]<z1[j]-.15: continue
                        cv2.line(L,(int(x1[j]*8),int(y1[j]*8)),(int(x2[j]*8),int(y2[j]*8)),float(.9*min(1,1.6-1.7*age)),max(1,int(round(2*sz[j]*E.f/z1[j]))),cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.5*w/1920)[...,None]*.85; return c*(1-L)+np.array((.075,.052,.032),'f4')*L
def close(src,out,k):
    """the near pictures: dust from the hooves, left behind in the land, light in it"""
    import near; what='B' if k<72 else 'C' if k<90 else 'D'; s=near.SHOT[what]['s']; rgb,a,d,hi,who=read(f'{src}/f{k:03d}.exr'); h,w=a.shape; t=(k-12)/24; e,at,ln=near.eye(what,t); E=Eye(e,at,ln,w,h); N=E.N; D=E.D; T=close.T=[fbm(1024,i+11,1.72) for i in range(4)] if not hasattr(close,'T') else close.T; V=near.V
    sun=np.array((-.72,.62,.26)) if s>0 else np.array((-.60,-.74,.26)); sun/=np.linalg.norm(sun); dt=np.maximum(N@sun.astype('f4'),0); el=N[...,2]; gold=np.array((1.,.66,.34),'f4') if s>0 else np.array((.80,.84,.92),'f4'); dust=np.array((.86,.56,.30),'f4') if s>0 else np.array((.46,.47,.49),'f4'); low=(np.array((.66,.47,.29),'f4') if s>0 else np.array((.40,.44,.50),'f4')); top=np.array((.24,.27,.34),'f4') if s>0 else np.array((.17,.22,.31),'f4')
    sky=low+(top-low)*S(.0,.45,el)[...,None]; cl=S(.42,.78,sample(T[0],np.arctan2(N[...,0],N[...,1]*s)*.35,el*1.5+.1)); sky=sky*(1-.42*cl[...,None])+cl[...,None]*low*.16+(.40*dt**6+.8*dt**40)[...,None]*gold
    c=np.where(a[...,None]>1e-3,rgb/np.maximum(a,1e-3)[...,None],0)*(np.array((1.08,1.,.88),'f4') if s>0 else np.array((.82,.94,1.12),'f4')); haze=low*.85+(.25*dt**5)[...,None]*gold; Tr=np.exp(-np.maximum(d-5,0)/95)[...,None]; c=c*Tr+haze*(1-Tr); c=c*a[...,None]+sky*(1-a[...,None]); d2=np.where(a>.5,d,1e4)
    Y=[58,48,40,33,27,22,18,14.5,11.5,9.,7.,5.4,4.1,3.2,2.4,1.6,.9,.2,-.6]
    for i,y in enumerate(Y):
        y_=y*s; q=(y_-E.e[1])/D[...,1]; x=E.e[0]+D[...,0]*q; z=E.e[2]+D[...,2]*q; dist=np.abs(q*E.R); xw=x+V*t; s1=2.2+.10*y; off=i*.37
        n1=sample(T[i%4],xw/s1/2.6+off,-z/s1/2.0+off*.7+.07*t); n2=sample(T[(i+1)%4],xw/s1*.9+off,-z/s1*.75+.13*t); n=.6*n1+.4*n2; nl=.6*sample(T[i%4],(xw-.16)/s1/2.6+off,-(z+.18)/s1/2.0+off*.7+.07*t)+.4*n2
        lead=1.2+.5*math.sin(i*2.3)+(.0 if y<9 else y*.45)+(7 if what=='B' else 0); old=np.clip((lead-x)/7.,0,1); top_=(.45+(1.5 if y<4 else 2.2)*old**.55)*(1+.035*y)*(.7+.6*n); A=S(0,.25,old)*S(1.,.08,z/top_)*S(.38,.74,n)*(.45+.45*old)*(.62 if y>3 else .5)*(.22 if what=='B' and y<1.2 else 1)
        A=np.clip(A*S(-.06,.08,z),0,.95)*S(dist-.35-.03*y,dist+.35+.03*max(y,0),d2); sh=np.clip(1+3.2*(n-nl),.5,1.7)[...,None]; dc=dust*(.50+.40*S(.1,2.2,z))[...,None]*sh+(.40*dt**4)[...,None]*gold; c=c*(1-A[...,None])+dc*A[...,None]
    c=clods(c,E,t,what,V,d2,.7 if what=='B' else .35); b=cv2.GaussianBlur(cv2.resize(np.maximum(c-.45,0),(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.016); c=c+cv2.resize(b,(w,h))*.35; g=agx(c,.53 if s>0 else .46,1.34,1.16); save(f'{out}/{k:04d}.png',finish(g,k))
def fire(c,E,t,tipof,d2,near_=1.,seed=5,v=40.):
    """the burning head: grains of flame that stay behind the arrow, curl and go out, each with the blur of half a picture's time; a few sparks; the glow round it"""
    h,w=c.shape[:2]; n=5200; r=np.random.default_rng(seed); rate=n/.17; i1=int(t*rate); I=np.arange(i1-n,i1); g=lambda a: np.modf(np.sin(I*12.9898+a*78.233)*43758.5453)[0]%1; age=(t-I/rate); life=.045+.125*g(1)**1.3; ok=(age<life)&(age>=0); I=I[ok]; A=age[ok]; Lf=life[ok]; G=[g_[ok] if len(g_)==n else g_ for g_ in (g(2),g(3),g(4),g(5))] if False else [np.modf(np.sin(I*12.9898+a*78.233)*43758.5453)[0]%1 for a in (2,3,4,5)]
    buf=[np.zeros((h//2,w//2,3),'f4') for _ in range(4)]; cols=np.array([(1.5,1.02,.50),(1.35,.62,.16),(.95,.27,.04),(.30,.055,.008)],'f4'); u=A/Lf
    for sb in (0,.35,.7,1.):      # four moments inside the open shutter
        a=A+sb*.011; te=t-A; base=np.array([tipof(x)[0]-tipof(x)[1]*.03 for x in np.linspace(t-.18,t+.02,24)]); tt=np.linspace(t-.18,t+.02,24); H=np.stack([np.interp(te,tt,base[:,j]) for j in range(3)],1); dr=tipof(t)[1]; back=dr[None]*(v*.93*(1-np.exp(-3.5*a))/3.5)[:,None]; off=(G[3]*.13)[:,None]*-dr[None]
        ph=2*math.pi*G[0]; rad=.010+.014*G[1]+.20*a*(.3+G[1]); cu=np.stack([np.cos(ph+9*a*(G[2]-.5)),0*ph,np.sin(ph+9*a*(G[2]-.5))],1)*rad[:,None]+np.array([0,0,1.])*(4.2*a**1.15+.05*np.sin(40*te+I*.001))[:,None]*.5+np.stack([np.sin(te*55+1.3),0*te,np.cos(te*47)],1)*(.34*a)[:,None]; x,y,z=E.at(H+back+off+cu-(tipof(t+sb*.011)[0]-tipof(t)[0])); s=(.006+.008*G[2]+.055*a)*E.f/np.maximum(z,.15)/2*1920/w
        ci=np.clip(u*3.,0,2.999); k0=ci.astype(int); f=(ci-k0)[:,None]; C=(cols[k0]*(1-f)+cols[np.minimum(k0+1,3)]*f)*(1-u)[:,None]**.8
        for b,(lo,hi_) in enumerate(((0,3),(3,7),(7,16),(16,1e9))):
            m=(s>=lo)&(s<hi_)&(z>.15)&(x>=0)&(x<w)&(y>=0)&(y<h)
            if m.any(): np.add.at(buf[b],((y[m]/2).astype(int).clip(0,h//2-1),(x[m]/2).astype(int).clip(0,w//2-1)),C[m])
    F=np.zeros((h//2,w//2,3),'f4')
    for b,sg in enumerate((1.5*w/1920,3.6*w/1920,8.*w/1920,20.*w/1920)): sg=max(sg,.8); F+=cv2.GaussianBlur(buf[b],(0,0),sg)*(.085*near_*(w/960)**2)
    F=cv2.resize(F,(w,h)); F=F/(1+.22*F.max(-1,keepdims=True)); c=c*np.clip(1-.5*F.max(-1,keepdims=True),.25,1)+F*1.55
    gl=cv2.GaussianBlur(cv2.resize(F,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),w/8*.035); g2=cv2.GaussianBlur(cv2.resize(F,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),w/8*.13); c=c+cv2.resize(gl,(w,h))*np.array((.40,.27,.15),'f4')+cv2.resize(g2,(w,h))*np.array((.55,.36,.20),'f4')
    J=np.arange(int(t*95)-90,int(t*95)); L=np.zeros((h,w),'f4')
    for j in J:
        q=np.random.default_rng(j+9999); a=t-j/95.; li=.25+.6*q.random()
        if not 0<a<li: continue
        p0,dr=tipof(t-a); vv=dr*v*q.uniform(.55,.92)+q.normal(0,1.3,3)+[0,0,.8]; P=[p0+vv*(1-math.exp(-2.6*b))/2.6+[.10*math.sin(9*b+j),0,.10*math.cos(8*b+j)] -(tipof(t+b-a)[0]-tipof(t)[0]) for b in (a,a+.007)]; x,y,z=E.at(np.array(P))
        if z.min()>.2 and abs(x[0])<2*w and abs(y[0])<2*h: cv2.line(L,(int(x[0]*8),int(y[0]*8)),(int(x[1]*8),int(y[1]*8)),float(1-a/li),max(1,min(int(.0024*E.f/z[0]),int(2*w/1920))),cv2.LINE_AA,3)
    return c+cv2.GaussianBlur(L,(0,0),.9*w/1920)[...,None]*np.array((2.2,1.0,.30),'f4')+cv2.GaussianBlur(L,(0,0),5*w/1920)[...,None]*np.array((.9,.32,.07),'f4')
def c2(src,out,k):
    import c2_arrow as M
    w,h=(int(os.environ.get('W',1920)),int(os.environ.get('W',1920))*9//16)
    if k>=M.HIT: save(f'{out}/{k:04d}.png',np.zeros((h,w,3))); return
    rgb,a,d,hi,who=read(f'{src}/f{k:03d}.exr'); h,w=a.shape; t=(k-12)/24; e,at,ln=M.eye(k); E=Eye(e,at,ln,w,h); N=E.N; el=N[...,2]; T=c2.T=[fbm(1024,i+51,1.8) for i in range(3)] if not hasattr(c2,'T') else c2.T
    sun=np.array((.42,.90,.06)); sun/=np.linalg.norm(sun); dt=np.maximum(N@sun.astype('f4'),0); low=np.array((.62,.36,.22),'f4'); mid=np.array((.20,.22,.31),'f4'); top=np.array((.055,.085,.17),'f4'); sky=low+(mid-low)*S(.0,.20,el)[...,None]; sky=sky+(top-sky)*S(.15,.75,el)[...,None]; cl=S(.45,.8,sample(T[0],np.arctan2(N[...,0],np.abs(N[...,1]))*.4,el*1.7)); sky=sky*(1-.25*cl[...,None])+cl[...,None]*np.array((.34,.20,.17),'f4')*(.3+dt[...,None]**2); sky=sky+(.55*dt**5+1.3*dt**60)[...,None]*np.array((1.,.55,.28),'f4')
    c=np.where(a[...,None]>1e-3,rgb/np.maximum(a,1e-3)[...,None],0)*np.array((.92,.93,1.),'f4')*1.75; c=c*.62+.38*c.mean(-1,keepdims=True)*np.array((1.06,.98,.96),'f4')*1.; fog=np.array((.085,.095,.150),'f4')+(.22*dt**4+.30*dt**20)[...,None]*np.array((1.,.58,.34),'f4'); far=d>1.8
    P=E.e+N*d[...,None]; n=.6*sample(T[1],P[...,0]/95+.010*t,P[...,1]/95)+.4*sample(T[2],P[...,0]/38-.02*t,P[...,1]/38); away=S(26,80,np.hypot(P[...,0]-3,(P[...,1]-116)*1.1)); dens=np.exp(-np.maximum(hi,0)/3.2)*S(.30,.85,n)*(.16+.84*away)*1.5+np.exp(-np.maximum(hi,0)/14)*.5*S(120,330,d); tau=(np.maximum(d-12,0)/620+dens*np.minimum(np.maximum(d-14,0)/60,1.)*.9*(1. if k<M.CUT else .35))*far; Tr=np.exp(-tau)[...,None]; c=c*Tr+fog*(1-Tr); c=c*a[...,None]+sky*(1-a[...,None]); d2=np.where(a>.5,d,1e4)
    for i,(x0,y0,z0) in enumerate(((5.5,122.,5.),(-4.4,106.,4.6),(15.5,115.,4.4))):      # smoke of the hearths
        q=(y0-E.e[1])/E.D[...,1]
        x=E.e[0]+E.D[...,0]*q; z=E.e[2]+E.D[...,2]*q-z0; zz=np.maximum(z,0); wd=.22+.17*zz; cx=x0+.22*zz+.5*np.sin(zz*.45-1.1*t+i)*zz*.12; n=sample(T[2],x/7+i*.3,-z/9+.10*t); A=np.exp(-((x-cx)/wd)**2)*S(-.1,.4,z)*S(15,2,z)*S(.25,.65,n)*.55*(q>0)*S(-4,-1,d2-q*E.R)*(.6 if k<M.CUT else 1); c=c*(1-A[...,None])+(fog*1.05+.03)*A[...,None]
    tipof=M.arrow if k<M.CUT else M.arrow2; c=fire(c,E,t,tipof,d2,1.35 if k<M.CUT else 1.3)
    b=cv2.GaussianBlur(cv2.resize(np.maximum(c-.5,0),(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/4*.014); c=c+cv2.resize(b,(w,h))*.35; g=agx(c,.60,1.42,1.06); save(f'{out}/{k:04d}.png',finish(g,k))
if __name__=='__main__':
    w,src,out,a,b=sys.argv[1:6]; os.makedirs(out,exist_ok=True)
    for k in range(int(a),int(b)+1,int(sys.argv[6]) if len(sys.argv)>6 else 1): os.path.exists(f'{out}/{k:04d}.png') or globals()[w](src,out,k)
