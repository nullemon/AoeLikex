"""The marching host for scene 3: 14 men on foot, 5 horsemen and 2 war elephants, all WALKING with true steps.
    python march_host.py            once; the parts four at a time, no Blender -> march.npz in HERO_TMP (beside host.npz, which stays as it is)
Every figure walks on the spot here (its way is taken out); scene3m.py moves the place by exactly the same way, so no foot slides.
foot: loop of 24 moments, 1.28 m.  horse: every picture, WALK_H metres a second.  bull: every second picture, WALK_B metres a second."""
import sys,os,math,time,inspect; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import host as H, numpy as np
TMP=H.TMP; FILE=os.path.join(TMP,'march.npz')
HT,HL=27/24,1.40; BT,BL=42/24,1.88; NH=NB=152                  # one whole stride: seconds, metres; how many pictures are kept
def horse_walk():
    """the canter of opening_horse with other numbers: four beats, hind left, fore left, hind right, fore right; always two or three hooves on the ground; the hooves pass low, the back hardly moves, the head nods twice a stride"""
    import opening_horse as HO
    src=inspect.getsource(HO.Canter)
    def put(a,b):
        nonlocal src
        assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
    put('class Canter:','class Pace:')
    put("o['rise'] * .050 * c(.84) - .100 + .008 * c(.10, 2)","-.056 + .010 * c(.12, 2)")
    put("-3.4 * o['rock'] * c(.16) - slope",".7 * c(.30, 2) - slope")
    put("-7.5 * c(.93) - 1","1.0 * c(.10, 2) - .5"); put("3.2 * c(.93)",".6 * c(.30, 2)"); put("6 * o['nod'] * c(.50 + o['late'])","2.6 * o['nod'] * c(.06, 2)"); put("-nod * .90 - 6 + 2 * c(.2)","-nod * .90 - 6 + 1.2 * c(.25, 2)")
    put("[(0, z0)] + [(a, z) for a, _, z in air] + [(1, 0)], .9, -.62)","[(0, z0)] + [(a, z0 * (1 - a) + LOW[k] * z) for a, _, z in air] + [(1, 0)], .25, -.14)")
    put("pitch = through(w, turn, 300, -40)","pitch = through(w, [(a, 52 + (b - 52) * .45 if b > 52 else b) for a, b in turn], 120, -40)")
    G=dict(HO.__dict__); G['LOW']={'F':.44,'H':.30}; G['MID']={'F':.39,'H':-.68}; exec(src,G); P=G['Pace']
    class Walk(P):
        def __init__(s,*a,**k): super().__init__(*a,**k); s.land={'HL':0.,'FL':.25,'HR':.50,'FR':.75}; s.duty={'H':.63,'F':.61}
    return Walk
def foot():
    import opening_army as OA; Man=H.calm(OA)
    for i in range(14):
        f=Man.dress(Man(180+i,0,0,1.28,cell=.024),i+1); f.T_=1.; f.how=('upright','shoulder','slant','upright','upright')[i%5]; f.m.ph[4]=0      # the slow turn of the head does not fit into the loop of one second: it would jump
        H.keep('walk%d'%i,*H.gather(f.static(),[[np.asarray(v)-[1.28*k/24,0,0] for v in f.at(k)] for k in range(24)],.020))
def horsemen(which):
    import opening_army as OA, opening_horse as HO
    old=HO.Canter; HO.Canter=horse_walk(); v=HL/HT; wind=lambda P,t: np.array([-1.1+.5*math.sin(1.3*t)+v,.8+.4*math.sin(2.1*t+1),0.])
    try:
        for i in which:
            r=np.random.default_rng(40+i); s=OA.Rider(20+i,0,0,HT,HL,0.,TMP,lance=True,n=NH,wind=wind,cell=.020,horse=dict(nod=float(r.uniform(.8,1.3)),high=float(r.uniform(2,14)),rock=0.,side=.5,rise=0.),man=dict(rise=.35,lean=float(r.uniform(-26,-18)),twist=float(r.uniform(-8,8)),fore=-.55,side=float(r.uniform(-.2,.05))))
            H.keep('horse%d'%i,*H.gather(s.static(),[[np.asarray(q)-[v*k/24,0,0] for q in s.at(k)] for k in range(NH)],.024)); print('reach',{k:round(max(q),3) for k,q in s.gait.reach.items()})
    finally: HO.Canter=old
def elephants(which):
    """as in host.py, but they walk"""
    import opening_elephant as OE
    src=inspect.getsource(H.elephants); a=src.index('class Stand'); b=src.index('lin=OA.lin3'); src=src[:a]+src[b:]
    def put(x,y):
        nonlocal src
        assert src.count(x)==1,x; src=src.replace(x,y)
    put('Stand(1e9,1e-6,seed=5+i,heavy=.4)','OE.Walk(BT,BL,seed=5+i,heavy=.55)'); put(',126,warm=4.)',',NB+2,warm=4.)'); put('range(0,121,KEY)','range(0,NB+1,2)'); put("keep('bull%d'%i,*gather(st,ats,.026))","ats=[[np.asarray(z)-[BL/BT*(.7*i+2*n/24),0,0] for z in q] for n,q in enumerate(ats)]; keep('bull%d'%i,*gather(st,ats,.032))")
    G=dict(H.__dict__); G.update(OE=OE,BT=BT,BL=BL,NB=NB); exec(src,G); G['elephants'](which)
if __name__=='__main__':
    H.T0=T0=time.time(); parts=['foot']+['horse%d'%i for i in range(5)]+['bull0','bull1']; path=lambda p: os.path.join(TMP,'march_%s.npz'%p)
    if len(sys.argv)>1: p=sys.argv[1]; foot() if p=='foot' else horsemen([int(p[5:])]) if p[:5]=='horse' else elephants([int(p[4:])]); np.savez(path(p)+'.tmp.npz',**H.OUT); os.replace(path(p)+'.tmp.npz',path(p))
    else:
        import subprocess, opening_elephant as OE, opening_horse as HO; OE.shape(.03,TMP); HO.shape(.010,TMP); todo=[p for p in parts if not os.path.exists(path(p))]; run=[]; env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
        while todo or run:
            while todo and len(run)<5: p=todo.pop(0); run.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),p],env=env,stdout=open(path(p)+'.log','w'),stderr=subprocess.STDOUT))
            run=[r for r in run if r.poll() is None]; time.sleep(.3)
        bad=[p for p in parts if not os.path.exists(path(p))]; print('missing',bad)
        if not bad: A={}; [A.update(np.load(path(p))) for p in parts]; np.savez(FILE,**A); print('written',FILE,round(os.path.getsize(FILE)/1e6),'MB',round(time.time()-T0),'s')
