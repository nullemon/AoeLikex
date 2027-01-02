"""The moving crowd of part C: loops that fit together without a seam, worked out once without Blender.
    python cast.py <part> ...        run0..7 (running foot), gal0..8 (galloping riders), pace0..1 (elephants, march), fast0..1 (elephants, hurrying), walk0..6 (marching foot)      -> HERO_TMP/c_<part>.npz
Every loop is one stride (elephants: two), v[i] = the figure at phase i/n with its own way taken out, 'L' = metres of the whole loop: phase = way / L, so that no foot ever slides, whatever the speed."""
import sys,os,math,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..','..'),os.path.join(H,'..','..','..','..','blender')]
import numpy as np, host, opening_army as OA, opening_elephant as OE, opening_horse as HO
from opening_elephant import V3,move,rot,about,R
from opening_people import H0,K0,A0
host.SHINE.update(skin=7,eye=8,mail=1,plates=9,wood=10,leather=11,strap=11); TMP=os.environ['HERO_TMP']; _g=host.gather; T0=time.time()
host.SHINE.update(legs=12,turban=13)
def named(st,ats,cell): return _g([{**p,'mat':p['name'] if p.get('name') in ('legs','turban') else 'turban' if p.get('name')=='tail' and p['mat']=='cloth' else p['mat']} for p in st],ats,cell)      # trousers and turbans get a colour of their own
host.gather=named
def save(name,Vs,F,C,G,L):
    Vs=np.array(Vs); lo=Vs.min((0,1)); sc=max((Vs.max((0,1))-lo).max()/65000,1e-6); f=os.path.join(TMP,'c_%s.npz'%name); np.savez(f+'.t.npz',v=np.round((Vs-lo)/sc).astype('u2'),o=np.r_[lo,sc],f=F.astype('i4'),c=C.astype('f4'),g=G.astype('u1'),L=L); os.replace(f+'.t.npz',f); print(name,Vs.shape,len(F),round(time.time()-T0),'s',flush=True)
def curve(w,K):
    K=np.array(K,float); x=K[:,0]; m=np.gradient(K[:,1:],x,axis=0); i=min(max(int(np.searchsorted(x,w,side='right'))-1,0),len(x)-2); h=x[i+1]-x[i]; t=(w-x[i])/h; a,b=K[i,1:],K[i+1,1:]
    return (2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*b+(t**3-t*t)*h*m[i+1]
class Runner(OA.Foot):
    """A man at a run: heel up under the seat, knee high, a moment with both feet in the air; spear levelled, or carried slanting, or a drawn curved blade."""
    LEN=3.05; DUTY=.33
    def __init__(s,seed,arm,cell=.022):
        super().__init__(seed,0,0,1.,cell); g=np.random.RandomState(seed+77); s.arm=arm; s.ph=g.uniform(0,6.28,6); s.leanf=g.uniform(11,19); s.LEN=s.LEN*g.uniform(.95,1.07)*s.m.size; s.hi=g.uniform(.9,1.1)
        if arm=='blade':
            s.th.p=[q for q in s.th.p if q[2]!='spear']; t=np.linspace(0,1,16); P,F=OA.tube(np.stack([.16*t*t-.03*t,0*t,.08+.80*t],1),.021*(1-.75*t**3),8); P[:,1]*=.28; s.th.add('talwar',P,F,'iron','#b9b9b4','spear',dust=.02); s.th.add('hilt',*OA.tube([(0,0,-.08),(0,0,-.06),(0,0,.05),(0,0,.08)],[.028,.012,.013,.030],9),'brass','#a07a35','spear')
    def body(s,p):
        z=s.m.size; c=lambda f,q: math.cos(2*math.pi*f*(p-q)); root=move((s.LEN*p,.018*c(1,.18),-.055*z-.038*c(2,.17)))@about((0,0,.95*z),rot('z',-9*c(1,.0)),rot('x',3*c(1,.2)),rot('y',s.leanf*.45)); B=s.m.spine(root,s.leanf*.75+2*c(2,.2),17*c(1,.02),-5+2*c(2,.3),3*math.sin(s.ph[0]),0)
        K=[(0,-.60,.085,58),(.14,-.72,.26,92),(.30,-.56,.47*s.hi,112),(.48,-.10,.43*s.hi,84),(.64,.30,.31,42),(.80,.56,.17,4),(.92,.55,.055,-10),(1,.42,.0,-8)]
        for k,sd,q in (('L',1,0.),('R',-1,.5)):
            u=(p-q)%1; X=s.LEN*p
            if u<s.DUTY: w=u/s.DUTY; x=.42-1.02*w*(s.LEN*s.DUTY/1.02); up=0.; pt=-8*(1-min(w/.18,1))+58*max((w-.45)/.55,0)**1.5
            else: x,up,pt=curve((u-s.DUTY)/(1-s.DUTY),K); up*=z
            if u>=s.DUTY: up=max(up-(.115*z*math.sin(R(max(pt,0))) if pt>0 else 0)*.55*(1-min((u-s.DUTY)/.12,1)),0)
            e=.115*z if pt>0 else -.062*z; sole=V3(X+x,sd*.062*z,up)+V3(e-e*math.cos(R(pt)),0,e*math.sin(R(pt))); f=move(sole)@rot('z',sd*4)@rot('y',pt); m=lambda v: V3(v[0],v[1]*sd,v[2]); an=m(A0)*z; F=f@move(-V3(0,an[1],0)); a=(F@np.append(an,1))[:3]; lw=s.m.limb(B,B['pelvis'],m(H0),m(K0),m(A0),a,V3(1,.10*sd,.15),('thigh'+k,'shin'+k)); F[:3,3]+=lw-a; B['foot'+k]=F
        C=B['chest']; at=lambda v: (C@np.append(np.array(v,float)*z,1))[:3]; w=c(1,.5); b=.02*c(2,.35)
        if s.arm=='level': s.m.hand(B,-1,at((.17+.05*w,-.25,1.08+b)),(-.75,.35,-.5)); up=V3(1,.10+.04*w,.16+.05*c(2,.3))
        elif s.arm=='slant': s.m.hand(B,-1,at((.25+.06*w,-.25,1.10+b)),(-.6,.5,-.6)); up=V3(.62+.06*w,.05,1)
        elif s.arm=='high': s.m.hand(B,-1,at((.05+.07*w,-.30,1.62+b)),(-.3,1.,-.1)); up=V3(1,.05+.04*w,-.08+.05*c(2,.3))
        else: s.m.hand(B,-1,at((.10+.09*w,-.36,1.66+.05*w)),(-.2,1.,-.1)); up=V3(-.25+.35*w,-.15,1)
        if s.sh: s.m.hand(B,1,at((.29-.05*w,.19,1.16-b)),(-.3,.9,-.5))
        else: s.m.hand(B,1,at((.10-.24*w,.26,1.02+.10*abs(w))),(-1,.3,-.2))
        pl={'spear':s.m.grip(B,-1,up)}; h=(B['lowL']@np.append(V3(.0,.46,1.02)*z,1))[:3]; Q=np.eye(4); Q[:3,:3]=C[:3,:3]; Q[:3,3]=h+C[:3,:3]@V3(.06,.05,0); pl['shield']=Q@rot('z',14)@rot('y',74); pl['sword']=B['pelvis']@move(V3(.02,.175,1.0)*z)@rot('y',-22+10*w); return B,pl
    def at(s,p): B,pl=s.body(p); M=s.m.mesh(B)+s.th.at(pl); return [np.asarray(v)-[s.LEN*p,0,0] for v in M]
def run(i):
    arm=('level','blade','slant','level','high','blade','slant','level')[i]; f=Runner(300+i,arm); host.calm(OA).dress(f,i); n=20; save('run%d'%i,*host.gather(f.static(),[f.at(k/n) for k in range(n)],.019),f.LEN)
GA=[(.500,8.0,'R',dict(),dict(fore=-.14,side=.13)),(.466,7.96,'L',dict(nod=1.35,high=-4,late=.05,rock=1.15,side=1.5,rise=1.1),dict(lean=7,twist=-9,rise=1.4,late=.06,fore=.55,side=.1)),(.474,8.14,'L',dict(nod=.70,high=6,late=-.04,rock=.85,side=.8,rise=.85),dict(lean=-7,twist=6,rise=.8,late=-.04,fore=.9,side=.05)),(.481,8.06,'R',dict(nod=1.15,high=2,late=.03,side=1.3),dict(lean=3,twist=10,rise=1.1,fore=.35,side=.12)),(.531,7.9,'R',dict(nod=1.3,high=-6,rock=1.12,rise=1.12),dict(lean=10,twist=-5,rise=1.5,late=.08,fore=1.6,side=.0)),(.522,7.9,'L',dict(nod=.8,high=4,late=.06,rise=1.1),dict(lean=4,twist=-6,late=.03,fore=1.2,side=.05)),
    (.490,8.0,'R',dict(nod=1.1,high=-3),dict(lean=12,twist=8,rise=1.2,fore=3.6,side=.3)),(.505,8.05,'L',dict(nod=.9,high=3,late=.03),dict(lean=9,twist=3,rise=1.,late=-.03,fore=5.5,side=.5)),(.478,8.,'R',dict(nod=1.25,rock=1.1),dict(lean=14,twist=11,rise=1.3,late=.05,fore=2.6,side=.2))]      # the last three: lance lowered
def gal(i):
    """hair flies by itself: two strides are worked out and run into each other"""
    T,v,ld,ho,ma=GA[i]; n=24; OA.FPS=n/T; wind=lambda P,t: np.array([-1.,.5*math.sin(3*t),0.])
    s=OA.Rider(20+i,0,0,T,v*T,0.,TMP,lance=True,n=2*n+2,wind=wind,cell=.020,lead=ld,horse=ho,man=ma); L=v*T; at=lambda k: [np.asarray(q)-[L*k/n,0,0] for q in s.at(k)]; A=[at(k) for k in range(2*n)]; out=[]
    for k in range(n): w=k/n; w=w*w*(3-2*w); out.append([a*w+b*(1-w) for a,b in zip(A[k],A[k+n])])
    save('gal%d'%i,*host.gather(s.static(),out,.020),L)
def bull(i,fast):
    T,L=(1.16,2.75) if fast else (2.,1.88); per=24*2; OA.FPS=per/2/T; n=per      # two strides in one loop
    keep={}; real=OE.Bull
    w=OE.Walk(T,L,seed=5+i,heavy=.4); w.jit*=0; wind=lambda P,t: np.zeros(3)+[-.5 if not fast else -2.4,.3,0]; b=OE.Bull(w,.03,TMP,OE.Dress(),wind,seed=3+i); b.run(0.,2*n,fps=per/2/T,warm=4.,sub=16); hw=OA.Howdah([r['B'] for r in b.rec],b.J,seed=i)
    lin=OA.lin3; pipe=OA.tube; V=b.S['V']; hx=np.clip(b.S['head']+b.S['trunk'],0,1)[:,None]; base=lin(('#5d534b','#4c443f')[i]); c=base*(.75+.5*OE.speck(V,3.))[:,None]*(1-.45*b.S['fold'])[:,None]; d=np.clip((.8-V[:,2])/.8,0,1)[:,None]*.4; c=c*(1-d)+lin('#97795a')*d
    nu,nv=b.dress.nu,b.dress.nv; q=lambda A: np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],-1).reshape(-1,4); I=np.arange(nu*nv).reshape(nu,nv); u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); ed=np.minimum(np.minimum(u,1-u)*1.6,np.minimum(v,1-v)*3.75); g=lin(('#8a1f16','#23385a')[i]); gold=lin('#c08a34'); rc=np.where(((ed>.05)&(ed<.13)|(ed>.19)&(ed<.21))[...,None],gold,g).reshape(-1,3)
    E=np.arange(OE.EU*OE.EV).reshape(OE.EU,OE.EV); ts=[OE.tusk(sd) for sd in (1,-1)]; st=[dict(F=b.S['faces'],mat='hide',rest=V,col=c)]+[dict(F=q(E),mat='hide',rest=np.zeros((E.size,3)),col=np.tile(base*.95,(E.size,1))) for _ in (0,1)]; hd=b.J.index('head'); tk=[pipe(a,r,10) for a,r in ts]; st+=[dict(F=F_,mat='ivory',rest=V_,col=np.tile(lin('#d8c9a4'),(len(V_),1))) for V_,F_ in tk]; tl=lambda r: (lambda P: pipe(P,np.linspace(.05,.018,len(P)),8))(OE.spline(r['tail'],3)); t0=tl(b.rec[0]); st+=[dict(F=t0[1],mat='hide',rest=t0[0],col=np.tile(base*.8,(len(t0[0]),1))),dict(F=q(I),mat='cloth',rest=np.zeros((nu*nv,3)),col=rc)]+hw.static(); S=2*L
    def at(k):
        r=b.rec[k]; M=r['B'][hd]; A=[b.body(r)]+[np.asarray(e).reshape(-1,3) for e in r['ears']]+[a@M[:3,:3].T+M[:3,3] for a,_ in tk]+[tl(r)[0],np.asarray(r['dress']).reshape(-1,3)]+[np.asarray(z) for z in hw.at(k)]; return [np.asarray(a)-[S*k/n,0,0] for a in A]
    out=[]
    for k in range(0,n,1 if fast else 2): w=k/n; w=w*w*(3-2*w); out.append([a*w+b_*(1-w) for a,b_ in zip(at(k),at(k+n))])
    save(('fast%d' if fast else 'pace%d')%i,*host.gather(st,out,.026),S)
def walk(i):
    Man=host.calm(OA); f=Man.dress(Man(180+i,0,0,1.28,cell=.024),i+1); f.T_=1.; f.how=('upright','shoulder','slant')[i%3]; save('walk%d'%i,*host.gather(f.static(),[[np.asarray(v)-[1.28*k/24,0,0] for v in f.at(k)] for k in range(24)],.020),1.28)
for p in sys.argv[1:]: n=int(p[-1]); dict(run=run,gal=gal,pace=lambda i: bull(i,0),fast=lambda i: bull(i,1),walk=walk)[p[:-1]](n)
