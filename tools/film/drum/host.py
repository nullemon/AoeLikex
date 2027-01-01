"""The great host for scenes 3 and 11 of "The Drum", seen from 25 metres and farther: men on foot (standing, walking), horsemen and war elephants waiting.
    python host.py            once, a few minutes, four parts at a time, no Blender -> host.npz in HERO_TMP (or in the work folder of tools/film/men)
Bodies come from tools/blender/opening_*.py; here they get new stances: the horses and elephants stand, the men walk in a loop of exactly one second. No flags."""
import sys,os,math,time; _h=os.path.dirname(os.path.abspath(__file__)); B_=os.path.join(_h,'..','..','blender'); sys.path.insert(0,B_)
import numpy as np
TMP=os.path.abspath(os.environ.get('HERO_TMP') or os.path.join(_h,'..','men','work')); os.makedirs(TMP,exist_ok=True); FILE=os.path.join(TMP,'host.npz')
KEY=6                                    # a waiting beast is kept every sixth picture; between them the drawing glides
def fewer(Vs,F,C,G,c):
    """the same figure with fewer points: all points of one small cube of the first moment become one, for every moment alike"""
    k=np.floor(Vs[0]/c).astype(int); k=np.c_[k,G,PART[:len(G)]] if len(PART)==len(G) else np.c_[k,G]; _,i=np.unique(k,axis=0,return_inverse=True); i=i.ravel(); n=np.bincount(i); m=lambda A: np.stack([np.bincount(i,A[:,j])/n for j in range(3)],1)
    f=[]
    for q in F: q=i[q]; f.append(q)
    f=np.concatenate([np.r_[q[:,:3],q[:,[0,2,3]]] if q.shape[1]==4 else q for q in f]); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; g=np.zeros(len(n)); np.maximum.at(g,i,G); return [m(v) for v in Vs],f,m(C),g
SHINE=dict(iron=1,brass=2,hair=3,coat=4,hide=5,ivory=6)
PART=[]
def gather(st,ats,cell):
    global PART
    PART=np.concatenate([np.full(len(p['rest']),j) for j,p in enumerate(st)])      # cloth and the body under it are never melted into one
    F,C,G,k=[],[],[],0
    for p in st:
        n=len(p['rest']); q=np.asarray(p['F'])+k
        F.append(q); C.append(np.asarray(p['col'],float)[:,:3]); G.append(np.full(n,SHINE.get(p['mat'],0))); k+=n
    return fewer([np.concatenate([np.asarray(v,float) for v in a]) for a in ats],F,np.concatenate(C),np.concatenate(G),cell)
OUT={}
def keep(name,Vs,F,C,G,z0=None):
    Vs=np.array(Vs); lo=Vs.min((0,1)); sc=max((Vs.max((0,1))-lo).max()/65000,1e-6); OUT[name+'_v']=np.round((Vs-lo)/sc).astype('u2'); OUT[name+'_o']=np.r_[lo,sc]; OUT[name+'_f']=F.astype('i4'); OUT[name+'_c']=C.astype('f4'); OUT[name+'_g']=G.astype('u1'); print(name,Vs.shape,len(F),round(time.time()-T0),'s',flush=True)
def calm(OA):
    """how they carry: the elbows hang close to the body and a little back (they stood out as if the men held their heads); the spear hand at the shaft before the hip or at the shoulder, the shield arm bent before the belly or hanging"""
    from opening_elephant import V3,move,rot
    class Man(OA.Foot):
        def places(s,k):
            t=k/OA.FPS; m=s.m; z=m.size; q=s.w; bob=.015*math.sin(4*math.pi*t/s.T_+q[0]); d=.03*math.sin(q[1]); H={'shoulder':((.19,-.15,1.26+bob),(-.35,.10,-1.)),'upright':((.27,-.24+d,1.13+.06*math.sin(q[2])+bob),(-.45,.06,-1.)),'slant':((.24,-.21,1.04+bob),(-.5,.08,-1.))}[s.how]; c={-1:H}
            if s.sh: c[1]=((.13+.05*math.sin(q[3]),.27,1.00+.05*math.sin(q[2])-bob),(-.55,.10,-1.))
            B=m.march(t,s.x,s.y,s.v,s.T_,carry=c); C=B['chest']; sw=math.sin(2*math.pi*t/s.T_+q[1]); up=V3(*{'shoulder':(-.42,.10,1),'upright':(.03,0,1),'slant':(.30,-.06,1)}[s.how])+[s.lean[0]+.03*sw,s.lean[1]+.02*sw,0]; pl={'spear':m.grip(B,-1,up)}
            if s.sh: h=(B['lowL']@np.append(V3(.0,.46,1.02)*z,1))[:3]; Q=np.eye(4); Q[:3,:3]=C[:3,:3]; Q[:3,3]=h+C[:3,:3]@V3(.03,.07,0); pl['shield']=Q@rot('x',-80)@rot('y',14)
            pl['sword']=B['pelvis']@move(V3(.02,.175,1.0)*z)@rot('y',-18+8*sw); return B,pl
    def dress(f,i):
        """without the plate over the chest (from behind it is a square board); instead a waistcoat with soft edges on some, a leather strap across the back on others"""
        P=f.m.parts; j=[k for k,p in enumerate(P) if p[0]!='coat']; sk=f.m.skins; f.m.parts=[P[k] for k in j]; f.m.skins=[sk[k] for k in j]; r=np.random.default_rng(900+i); sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
        for k,p in enumerate(f.m.parts):
            if p[0] not in ('tunic','coat_'): continue
            V,c=p[1],np.array(p[5],float); z=V[:,2]; y=V[:,1]
            if i%3==0: m=(sm(1.07,1.10,z)*sm(.205,.180,np.abs(y)-.05*np.clip((1.33-z)/.25,0,1)))[:,None]; q=np.array([(.16,.045,.030),(.055,.075,.13),(.20,.12,.045),(.075,.085,.045)][int(r.integers(0,4))]); c=c*(1-m)+q*m*(c.mean(1,keepdims=True)/c.mean())
            if i%5 in (1,3): d=np.abs((y*.80+(z-1.26)*.60)*(1 if i%2 else -1) if i%2 else (-y*.80+(z-1.26)*.60)); m=(sm(.030,.018,d)*(z>1.06))[:,None]; c=c*(1-m)+np.array((.055,.028,.016))*m
            f.m.parts[k]=(*p[:5],c,*p[6:])
        return f
    Man.dress=staticmethod(dress); return Man
def foot():
    import opening_army as OA; Man=calm(OA)
    for i in range(12):
        f=Man.dress(Man(140+i,0,0,.02,cell=.020),i); f.how=('upright','upright','slant','upright')[i%4]; Vs,F,C,G=gather(f.static(),[f.at(3)],.016); V=Vs[0]; V[:,:2]-=np.median(V[:,:2],0); keep('foot%d'%i,[V],F,C,G)
    for i in range(7):
        f=Man.dress(Man(180+i,0,0,1.28,cell=.024),i+1); f.T_=1.; f.how=('upright','shoulder','slant')[i%3]; at=[]
        for k in range(24): at.append([np.asarray(v)-[1.28*k/24,0,0] for v in f.at(k)])
        keep('walk%d'%i,*gather(f.static(),at,.020))
def horsemen(which=range(6)):
    import opening_army as OA, opening_horse as HO
    class Stand(HO.Canter):
        def foot(s,leg,t): fore=leg[0]=='F'; sd=1 if leg[1]=='L' else -1; c=HO.HO if fore else HO.HF; q=s.ph; dx=.05*(q[2 if fore else 3]-.5)*sd; return np.array([s.x0+c[0]+dx,s.y0+sd*c[1]*.9,0.]),0.,.55,-1
    old=HO.Canter; HO.Canter=Stand; 
    wind=lambda P,t: np.array([-1.1+.5*math.sin(1.3*t),.8+.4*math.sin(2.1*t+1),0.])
    try:
        for i in which:
            r=np.random.default_rng(40+i)
            s=OA.Rider(20+i,0,0,1e9,1e-6,0.,TMP,lance=True,n=126,wind=wind,cell=.020,horse=dict(nod=.2,high=float(r.uniform(4,20)),rock=0.,side=.3,rise=3.6),man=dict(rise=.3,lean=float(r.uniform(-26,-18)),twist=float(r.uniform(-8,8)),fore=-.55,side=float(r.uniform(-.2,.05)))); at=[[np.asarray(v) for v in s.at(k)] for k in range(0,121,KEY)]; keep('horse%d'%i,*gather(s.static(),at,.020))
    finally: HO.Canter=old
def elephants(which=range(2)):
    import opening_army as OA, opening_elephant as OE, opening_cloth as OC
    class Stand(OE.Walk):
        def foot(s,leg,t): fore=leg[0]=='F'; sd=1 if leg[1]=='L' else -1; r=(OE.FORE if fore else OE.HIND)[3]; k=dict(HL=0,FL=1,HR=2,FR=3)[leg]; return np.array([s.x0+r[0]+.10*s.jit[3,k],sd*(r[1]-.02),0.]),0.,.8,-1
    lin=OA.lin3; pipe=OA.tube
    for i in which:
        w=Stand(1e9,1e-6,seed=5+i,heavy=.4); b=OE.Bull(w,.03,TMP,OE.Dress(),lambda P,t: np.zeros(3)+[-.5,.3,0],seed=3+i); b.run(.7*i,126,warm=4.); hw=OA.Howdah([r['B'] for r in b.rec],b.J,seed=i); V=b.S['V']; hx=np.clip(b.S['head']+b.S['trunk'],0,1)[:,None]; base=lin(('#5d534b','#4c443f')[i]); c=base*(.75+.5*OE.speck(V,3.))[:,None]*(1-.45*b.S['fold'])[:,None]; d=np.clip((.8-V[:,2])/.8,0,1)[:,None]*.4; c=c*(1-d)+lin('#97795a')*d; pk=(OE.speck(V,9.)>.62)[:,None]*hx*.35; c=c*(1-pk)+lin('#a37a6a')*pk
        nu,nv=b.dress.nu,b.dress.nv; I=np.arange(nu*nv).reshape(nu,nv); q=lambda A: np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],-1).reshape(-1,4); u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); ed=np.minimum(np.minimum(u,1-u)*1.6,np.minimum(v,1-v)*3.75); g=lin(('#8a1f16','#23385a')[i]); gold=lin('#c08a34'); rc=np.where(((ed>.05)&(ed<.13)|(ed>.19)&(ed<.21))[...,None],gold,g).reshape(-1,3)
        E=np.arange(OE.EU*OE.EV).reshape(OE.EU,OE.EV); ts=[OE.tusk(sd) for sd in (1,-1)]; st=[dict(F=b.S['faces'],mat='hide',rest=V,col=c)]+[dict(F=q(E),mat='hide',rest=np.zeros((E.size,3)),col=np.tile(base*.95,(E.size,1))) for _ in (0,1)]
        H=b.J.index('head'); tk=[pipe(a,r,10) for a,r in ts]; st+=[dict(F=F_,mat='ivory',rest=V_,col=np.tile(lin('#d8c9a4'),(len(V_),1))) for V_,F_ in tk]; t0=pipe(OE.spline(b.rec[0]['tail'],3),np.linspace(.05,.018,len(OE.spline(b.rec[0]['tail'],3))),8); st+=[dict(F=t0[1],mat='hide',rest=t0[0],col=np.tile(base*.8,(len(t0[0]),1))),dict(F=q(I),mat='cloth',rest=np.zeros((nu*nv,3)),col=rc)]+hw.static(); ats=[]
        for k in range(0,121,KEY):
            r=b.rec[k]; M=r['B'][H]; P=OE.spline(r['tail'],3); ats.append([b.body(r)]+[np.asarray(e).reshape(-1,3) for e in r['ears']]+[a@M[:3,:3].T+M[:3,3] for a,_ in tk]+[pipe(P,np.linspace(.05,.018,len(P)),8)[0],np.asarray(r['dress']).reshape(-1,3)]+[np.asarray(z) for z in hw.at(k)])
        keep('bull%d'%i,*gather(st,ats,.026))
if __name__=='__main__':
    T0=time.time(); parts=['foot']+['horse%d'%i for i in range(6)]+['bull%d'%i for i in range(2)]; path=lambda p: os.path.join(TMP,'host_%s.npz'%p)
    if len(sys.argv)>1:      # one part
        p=sys.argv[1]; foot() if p=='foot' else horsemen([int(p[5:])]) if p[:5]=='horse' else elephants([int(p[4:])]); np.savez_compressed(path(p)+'.tmp.npz',**OUT); os.replace(path(p)+'.tmp.npz',path(p))
    else:
        import subprocess, opening_elephant as OE, opening_horse as HO; OE.shape(.03,TMP); HO.shape(.010,TMP); todo=[p for p in parts if not os.path.exists(path(p))]; run=[]; env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
        while todo or run:
            while todo and len(run)<4: run.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),todo.pop(0)],env=env))
            run=[r for r in run if r.poll() is None]; time.sleep(.3)
        A={}
        for p in parts: A.update(np.load(path(p)))
        np.savez_compressed(FILE,**A); [os.remove(path(p)) for p in parts]; print('written',FILE,round(os.path.getsize(FILE)/1e6),'MB',round(time.time()-T0),'s')
