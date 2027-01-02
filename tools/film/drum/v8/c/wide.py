"""The plain on which the two armies run at each other, seen from the side and a little above; ours from the left, warm, theirs from the right, cold.
    python wide.py A first last width samples folder [step]      pictures of c3, 0..47      the whole lines, gap 44 m
    python wide.py E first last width samples folder [step]      pictures 108..203: the end of c3 and all of c4, one camera, nearer; the lines touch at picture 132
Written without dust: fNNN.exr; air.py lays dust and light into them. places.npz keeps where everybody is, for the dust."""
from stage import *
def way(t):
    """metres each side has run since the start; faster and faster"""
    t=np.asarray(t,float); T=5.; q=np.minimum(t,T); return 5.2*q+.55*q*q+10.7*.26*(1-np.exp(-np.maximum(t-T,0)/.26))      # at the meeting nobody gets farther than three metres into the others
def speed(t): return 5.2+1.10*t
TOUCH=dict(A=99.,E=(132-12)/24)
def eye(what,t):
    if what=='A': u=(t+.5)/2.; return (-1.6+1.3*u,-35+2.6*u,4.6-.3*u),(0+.5*u,6.,3.6),33
    u=t-4.0; return (.2+.10*u,-22.5+.75*min(u,3.5),3.5-.10*u),(.1,3.,1.55),33
def land(x,y): x,y=np.asarray(x,float),np.asarray(y,float); return .22*np.sin(x*.11+.6)*np.sin(y*.09+1)+.05*np.sin(x*.7+y*.3)+.03*np.sin(x*1.9-y*1.3)+np.clip(y-150,0,None)**1.2*.032*(1+.35*np.sin(x*.011+1)+.2*np.sin(x*.031))
def lines(what,r):
    """(kind, side, start behind the front line in metres, y, phase, size, colour, own pace): the front of side s stands at s*gap(t)/2"""
    L=[]; near=-15 if what=='A' else -13.; far=150 if what=='A' else 120.; ours=[(.42,.115,.025,1),(.30,.040,.026,1),(.50,.37,.23,1),(.40,.19,.045,1)]; theirs=[(.070,.083,.115,1),(.11,.122,.145,1),(.19,.195,.21,1),(.050,.058,.080,1)]
    for s in (-1,1):
        col=ours if s<0 else theirs
        for row in range(3):      # riders first
            y=near+r.uniform(0,2)
            while y<far: L.append(('gal%d'%(r.choice((6,7,8,4),p=(.34,.28,.26,.12)) if what=='E' and row<2 else r.integers(6)),s,row*4.3+abs(r.normal(0,1.1))+(0 if row else .4*abs(math.sin(y*.21+s))*2.2),y,r.uniform(0,4),r.uniform(.97,1.06),col[int(r.integers(4))],1.)); y+=r.uniform(1.75,2.7)
        for row in range(13 if what=='A' else 9):      # then men on foot
            y=near-.5+r.uniform(0,1.2)
            while y<far: L.append(('run%d'%r.integers(8),s,15.5+row*1.9+r.normal(0,.45)+1.2*math.sin(y*.17+2*s),y,r.uniform(0,3),r.uniform(.95,1.06),col[int(r.integers(4))],.62)); y+=r.uniform(.95,1.55)*(1 if y<60 else 1.25)
    for y,b in ((8,19.),(24,21.),(43,18.),(66,22.),(95,20.)): L.append(('fast%d'%r.integers(2),1,b,y,r.uniform(0,5),r.uniform(1.05,1.15),(.09,.11,.15,1),.45))
    for y,b in ((34,23.),(70,21.)): L.append(('fast0',-1,b,y,r.uniform(0,5),1.1,(.55,.10,.05,1),.45))
    bulls=[q for q in L if q[0][:4]=='fast']; return [q for q in L if q[0][:4]=='fast' or not any(q[1]==b[1] and abs(q[3]-b[3])<1.9 and abs(q[2]-b[2])<4. for b in bulls)]
GAP0=36.
def places(what,L,t):
    """x of everybody and how far he has run; foot and elephants are slower than the horses, so they start nearer to the front than they end"""
    w=float(way(max(t,-.6))); T=TOUCH[what]
    front=GAP0/2-float(way(t)) if what=='A' else float(way(T)-way(t)); out=[]
    for k,s,b,y,ph,sz,col,pace in L:
        run=w*pace; x=s*(front+b+(w*(1-pace) if what=='A' else (w-float(way(4.)))*(1-pace))); out.append((x,run))
    return out
if __name__=='__main__':
    what=sys.argv[1]; a0,a1,w,spp,out=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; st=int(sys.argv[7]) if len(sys.argv)>7 else 1; os.makedirs(out,exist_ok=True)
    sc=start(w,spp,.03); sky((.62,.55,.50),(.26,.34,.50),.75); M=crowdmat(side=2); r=np.random.default_rng(5 if what=='A' else 9); L=lines(what,r); falls=lambda q: what=='E' and q[0][:3]=='gal' and q[2]<6 and (q[4]*7919)%1<.45 and q[3]<26; names=sorted({q[0] for q in L}|{q[0]+c for q in L if falls(q) for c in 'hm'}); C=Cast(names,M); obs=[]
    two={}
    for i,q in enumerate(L):
        o=C.add(q[0]+('h' if falls(q) else ''),q[6]); o.pass_index=int(q[1]>0); obs.append(o)
        if falls(q): two[i]=C.add(q[0]+'m',q[6]); two[i].pass_index=int(q[1]>0)
    print('people',len(L),flush=True); g=earth('plain',(.085,.070,.036),(.215,.160,.085),.5,.25); N=NT.__new__(NT); N.m=g; sheet('near',np.linspace(-70,70,500),np.linspace(-44,60,380),land,g); sheet('far',np.linspace(-500,500,260),np.r_[np.linspace(59,200,120),np.linspace(206,900,60)],land,g)
    class NoAir:
        def veil(s,ms): [passes_on(m,.5) for m in ms]
    # dry grass, trodden bare in patches; trees and bushes at the end of the plain
    n=52000 if what=='A' else 42000; q=r.random((n,2)); W=(34,-38,50) if what=='A' else (20,-21,34); G=np.c_[(q[:,0]-.5)*2*W[0],W[1]+q[:,1]**1.35*(W[2]-W[1]),0*q[:,0]]; G=G[np.sin(G[:,0]*.9+2*np.sin(G[:,1]*.5))+np.sin(G[:,1]*1.1+G[:,0]*.4)+r.normal(0,.8,len(G))>-.2]; G[:,2]=land(G[:,0],G[:,1])-.02
    field.grass(NoAir(),G,.30,3,0.,((.12,.11,.045),(.36,.29,.13)),1.,.006 if what=='A' else .003)
    P=[(x,y,float(land(x,y))-.2,s) for x,y,s in zip(r.uniform(-240,240,150),r.uniform(135,420,150),r.uniform(1.,2.1,150))]; field.trees(NoAir(),P,7,4)
    common.light('SUN',4.6,(1.,.74,.46),(-62,46,27),(0,0,0),math.radians(1.2)); cam=common.camera((0,-40,8),(0,0,1),30)
    for k in range(a0,a1+1,st):
        p=f'{out}/f{k:03d}.exr'
        if os.path.exists(p): continue
        t0=time.time(); t=(k-12)/24; X=places(what,L,t); ys=np.array([q[3] for q in L]); xs=np.array([x for x,_ in X]); zs=land(xs,ys)
        for i,(o,(kind,s,b,y,ph,sz,col,pace),(x,run),z) in enumerate(zip(obs,L,X,zs)):
            C.put(o,kind+('h' if i in two else ''),ph+run,x,y,float(z)-.01,0 if s<0 else 180,sz)
            if i in two:      # who is hit is thrown backwards out of the saddle and lies; his horse goes on without him
                h_=(ph*7919)%1; q_=min(max((t-5.-b/10.7-.25*h_)/.60,0),1); tn=min(q_*1.1,1); sd=1 if h_<.22 else -1
                C.put(two[i],kind+'m',ph+run,x,y,float(z)-.01,0 if s<0 else 180,sz,lean=1.62*tn*(2-tn)*.999,fall=.35*sd*tn,off=(-1.5*q_,sd*.75*q_,1.5*(1-q_*q_)+.35*math.sin(math.pi*q_)+.24*q_*q_) if q_>0 else (0,0,1.5),low=1.5)
        e,at,ln=eye(what,t); cam.data.lens=ln; common.look(cam,e,at); sc.cycles.seed=k; write(p); print('PICTURE',k,round(time.time()-t0,1),'s',field.peak(),'GB',flush=True)
