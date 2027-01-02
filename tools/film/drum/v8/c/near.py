"""The near pictures of the charge.   python near.py bake B0 B1 ... once, then  near.py B|C|D first last width samples folder [step]      B 48..71 hooves of ours, C 72..89 our riders, D 90..107 theirs (pictures of c3)
Everything is drawn in the measure of the first rider, so the land runs past: riders, ground and grass have true blur. Dressed riders of people.py; behind them the crowd of cast.py."""
from stage import *
import people, opening_army as OA, opening_film as OF, opening_land as LA, opening_dress as OD, opening_cloth as OC
GA=[(.480,9.0,'R',dict(nod=1.1,high=-2),dict(lean=8,twist=4,rise=1.1,fore=1.9,side=.16)),(.455,9.05,'L',dict(nod=1.35,high=-4,late=.05,rock=1.15,side=1.5,rise=1.1),dict(lean=12,twist=-4,rise=1.3,late=.06,fore=2.9,side=.22)),(.466,8.95,'L',dict(nod=.8,high=5,late=-.04,rock=.9,side=.8,rise=.9),dict(lean=4,twist=8,rise=.9,late=-.04,fore=1.2,side=.10)),(.492,9.,'R',dict(nod=1.2,high=1,late=.03,side=1.3),dict(lean=10,twist=9,rise=1.2,fore=3.6,side=.28)),(.470,9.02,'L',dict(nod=1.,high=3),dict(lean=6,twist=0,fore=2.2,side=.2))]
#      seed of horse and man, x, y, clothes
SHOT=dict(B=dict(r=[(2,0.,0.,0),(0,-2.9,1.5,2),(4,2.7,2.3,7),(6,-5.6,3.2,5),(3,5.0,4.2,3)],eye=(1.0,-4.4,.50),to=(.75,0.,.83),lens=33,f=5.6,foc=4.3,s=1,t0=3.0),
          C=dict(r=[(2,0.,0.,0),(1,-1.5,1.75,1),(4,-3.5,-.15,7),(5,-3.9,2.9,5),(3,1.2,3.4,3)],eye=(4.35,-3.05,1.62),to=(.15,.25,1.84),lens=46,f=4.,foc=4.5,s=1,t0=4.0),
          D=dict(r=[(4,0.,0.,people.FIRST),(1,-1.6,1.8,people.FIRST+1),(7,-3.3,-.3,people.FIRST+2),(0,-3.8,3.0,people.FIRST+3),(3,1.1,3.5,people.FIRST+1)],eye=(4.5,-2.85,1.50),to=(.15,.3,1.86),lens=46,f=4.,foc=4.6,s=-1,t0=4.6))
V=9.
def land(x,y): x,y=np.asarray(x,float),np.asarray(y,float); return .03*np.sin(x*1.1+y)+.02*np.sin(x*2.9-y*1.7)+.10*np.sin(x*.13)*np.sin(y*.15)*np.clip(np.abs(y)-4,0,6)/6
def eye(what,t):
    q=SHOT[what]; u=t-q['t0']; e=np.array(q['eye'],float); a=np.array(q['to'],float)
    if what=='B': e[0]+=.35*u-.2; a[0]+=.25*u-.2
    else: e=e+(a-e)*(.055*u); e[2]+=.012*math.sin(11*t); a[2]+=.014*math.sin(12.3*t+1)
    if q['s']<0: e[1]*=-1; a[1]*=-1          # theirs run to the left: seen from the other side of the field
    return e,a,q['lens']
LEN=34
def bake(what,i):
    """one rider, worked out once without drawing (a minute)"""
    import pickle; Q=SHOT[what]; s=Q['s']; sd,x,y,cl=Q['r'][i]; per,v,ld,ho,ma=GA[i]; R=OA.Rider(sd,x,y*s,per,V*per,-(.13*i%1)*per,TMP,lance=True,n=LEN,wind=OC.Wind((-1.,.5,0),.35,40+i),lead=ld,horse=ho,man=ma,ground=lambda a,b: float(land(a,b)),dress=(cl,.0085)); R.gait.x0=x-V*(.13*i%1)*per
    if s<0: people.cold(R)
    pickle.dump((R.static(),[[np.asarray(p,np.float32)-np.float32([V*j/24,0,0]) for p in R.at(j)] for j in range(LEN)]),open(f'{TMP}/c_near_{what}{i}.pk','wb')); print('baked',what,i,flush=True)
class Baked:
    def __init__(s,what,i): import pickle; s.st,s.fr=pickle.load(open(f'{TMP}/c_near_{what}{i}.pk','rb'))
    def static(s): return s.st
    def at(s,k): return s.fr[k]
if __name__=='__main__' and sys.argv[1]=='bake': [bake(q[0],int(q[1])) for q in sys.argv[2:]]
elif __name__=='__main__':
    what=sys.argv[1]; a0,a1,w,spp,out=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; st=int(sys.argv[7]) if len(sys.argv)>7 else 1; os.makedirs(out,exist_ok=True); Q=SHOT[what]; s=Q['s']; n0=dict(B=48,C=72,D=90)[what]-12-3
    sc=start(w,spp,.03,bounces=4); sky((.66,.56,.47) if s>0 else (.50,.54,.60),(.28,.36,.50),.80); sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.42; rr=np.random.default_rng(3); mats=OD.stuffs(LA.stuffs()); [passes_on(m,1.) for m in mats.values()]; T=[]
    for i in range(len(Q['r'])): T.append(LA.Troupe(Baked(what,i),mats,'r%d'%i)); T[-1].dx=dict(B=(0,-.25,.9,1.2,1.2),C=(0,.5,.5,1.7,1.2),D=(0,.5,.5,1.7,1.2))[what][i]; T[-1].hair=V*((.13*i)%1)*GA[i][0]; T[-1].mane=[p['name'] for p in T[-1].e.static()].index('mane')      # the baked hair was hung before the rider was set back in his stride: bring it to him
    def put(tr,k):
        A=[]
        for j in (k,k+1): A.append([np.asarray(p,float)+[tr.dx-(tr.hair if n==tr.mane else 0),0,0] for n,p in enumerate(tr.e.at(j))])
        for ids,m in tr.g: m.to(np.concatenate([A[0][i] for i in ids]),np.concatenate([A[1][i] for i in ids]))
    rig=bpy.data.objects.new('rig',None); common.link(rig); rig.rotation_euler=(0,0,0)
    go=[sheet('ground',np.linspace(-40,70,900),np.sort(s*np.linspace(-6,26,240)),land,earth('dry',(.085,.065,.036),(.23,.17,.095),1.6,.3,own=True)),sheet('plain',np.linspace(-500,500,60),np.sort(s*np.linspace(-6,900,80)),lambda x,y:-.35+0*x+np.clip(s*y-140,0,None)**1.2*.03*(1+.3*np.sin(x*.012)),earth('far',(.10,.085,.045),(.20,.155,.085),.3,.2,own=True))]
    class NoAir:
        def veil(s,ms): [passes_on(m,.5) for m in ms]
    q=rr.random((60000,2)); G=np.c_[-16+60*q[:,0],s*(-3.9+q[:,1]**1.3*18),0*q[:,0]]; G=G[np.sin(G[:,0]*1.3+2*np.sin(G[:,1]*.9))+np.sin(G[:,1]*2.1+G[:,0]*.5)+rr.normal(0,.8,len(G))>.1]; G[:,2]=land(G[:,0],G[:,1])-.02; before=set(bpy.data.objects); field.grass(NoAir(),G,.22,3,0.,((.12,.10,.045),(.36,.28,.13)),1.,.0022); go+=list(set(bpy.data.objects)-before)
    M=crowdmat(side=2); C=Cast(['gal%d'%i for i in range(6)],M); L=[]; cols=[(.42,.115,.025,1),(.30,.040,.026,1),(.50,.37,.23,1),(.40,.19,.045,1)] if s>0 else [(.060,.085,.14,1),(.10,.125,.165,1),(.17,.19,.22,1),(.045,.06,.095,1)]
    for y in np.arange(5.2,60,2.1):
        for x in np.arange(-26-y*.5,(7. if what!='B' else 14.)+y*.35,3.9):
            if rr.random()<.85: k_='gal%d'%rr.integers(6); o=C.add(k_,cols[int(rr.integers(4))]); o.pass_index=int(s<0); L.append((o,k_,x+rr.normal(0,.8),s*(y+rr.normal(0,.35)),rr.uniform(0,4),rr.uniform(.97,1.05)))
    P=[(x,s*y,-.4+max(y-140,0)**1.2*.03,z) for x,y,z in zip(rr.uniform(-200,200,110),rr.uniform(95,330,110),rr.uniform(1.,2.,110))]; field.trees(NoAir(),P,7,4)
    common.light('SUN',5.,(1.,.74,.46) if s>0 else (.96,.90,.82),(-50,34,22) if what=='B' else (34,14,24) if s<0 else (-20,-26,24),(0,0,0),math.radians(1.5)); s>0 and what=='C' and common.light('SUN',3.2,(1.,.66,.36),(-40,30,16),(0,0,0),math.radians(1.5)); s<0 and common.light('SUN',2.6,(.75,.86,1.),(-40,-30,18),(0,0,0),math.radians(3))
    cam=common.camera((0,-5,1),(0,0,1),40); cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=Q['f']; cam.data.dof.focus_distance=Q['foc']
    for k in range(a0,a1+1,st):
        p=f'{out}/f{k:03d}.exr'
        if os.path.exists(p): continue
        t0=time.time(); t=(k-12)/24; j=k-12-n0; [put(tr,j) for tr in T]
        for o in go: o.location=(-V*(t-Q['t0']),0,0); o.keyframe_insert('location',frame=1); o.location=(-V*(t+1/24-Q['t0']),0,0); o.keyframe_insert('location',frame=2); [[setattr(q_,'interpolation','LINEAR') for q_ in c.keyframe_points] or setattr(c,'extrapolation','LINEAR') for c in OF.curves(o.animation_data)]
        for o,k_,x,y,ph,sz in L: C.put(o,k_,ph+V*t,x,y,-.1,0,sz)
        e,at,ln=eye(what,t); cam.data.lens=ln; common.look(cam,tuple(e),tuple(at)); sc.frame_set(1); sc.cycles.seed=k; write(p); print('PICTURE',k,round(time.time()-t0,1),'s',field.peak(),'GB',flush=True)
