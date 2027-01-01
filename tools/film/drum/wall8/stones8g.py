"""The giant's wall (2 January 2027): as order26/wall/stones.py, the same stones, but the blows sit where his brow strikes (giant_way.npz from giant8.py), and head, breast, back and feet of the giant push the stones.
The rampart as single stones: two skins and a rubble core, torn open by three blows; falling worked out by Blender's rigid bodies.
python stones.py  ->  stones.npz (shapes, colours, places of every piece in every picture).  Frame: the inner face of the wall is x = 0, inside is +x."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Matrix, Quaternion
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),os.environ.get('SOUT','stones8g.npz')); g=np.random.default_rng(6); FPS=24; BLOW=(8,30,50); H=.66; DS,DC=.62,.66; TH=2*DS+DC; NC=14
def grid(m):
    u=np.linspace(-1,1,m); U,V=np.meshgrid(u,u,indexing='ij'); P=[];F=[];k=0; q=np.arange(m*m).reshape(m,m); f=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4)
    for ax in range(3):
        for sd in (1,-1): Q=np.zeros((m,m,3)); Q[...,ax]=sd; Q[...,(ax+1)%3]=U; Q[...,(ax+2)%3]=V; P.append(Q.reshape(-1,3)); F.append((f if sd>0 else f[:,::-1])+k); k+=m*m
    return np.concatenate(P),np.concatenate(F)
def lattice(seed):
    r=np.random.default_rng(seed); A=r.random((32,32,32)); 
    def n(p):
        p=np.asarray(p,float); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); o=0
        for a in (0,1):
            for b in (0,1):
                for c in (0,1): o=o+A[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
        return o-.5
    return n
N1=lattice(1); fbm=lambda p,k,o=3: sum(N1(p*k*2**i+17*i)/2**i for i in range(o))
class Piece:
    pid=-1; lay=0
    """a convex body: middle, planes (normal, distance from the middle), which planes are broken faces"""
    def __init__(s,c,half,kind,col): s.c=np.array(c,float); s.h=np.array(half,float); s.n=np.vstack([np.eye(3),-np.eye(3)]); s.d=np.r_[s.h,s.h]; s.b=np.zeros(6,bool); s.kind=kind; s.col=np.array(col,float); s.off=g.normal(size=3)*4
    def cut(s,p,n):
        """two pieces, on both sides of the plane through p (world) with normal n"""
        n=np.asarray(n,float)/np.linalg.norm(n); X=g.uniform(-1,1,(4000,3))*s.h*1.0; X=X[(X@s.n.T<=s.d+1e-9).all(1)]; e=(np.asarray(p)-s.c)@n; o=[]
        for sg in (1,-1):
            k=(X@n-e)*sg<0
            if k.mean()<.06: o.append(None); continue
            q=object.__new__(Piece); m=X[k].mean(0); q.c=s.c+m; q.n=np.vstack([s.n,sg*n]); q.d=np.r_[s.d-s.n@m,sg*(e-n@m)]; q.b=np.r_[s.b,True]; q.h=np.maximum(X[k].max(0)-X[k].min(0),.02)/2; q.kind=s.kind; q.col=s.col; q.off=s.off; 
            if (q.d<=.004).any(): o.append(None); continue
            o.append(q)
        return o
    def mesh(s,G,rough=1.):
        D=G*s.h; D/=np.linalg.norm(D,axis=1)[:,None]; a=np.maximum(D@s.n.T,1e-6)/s.d; k=a.argmax(1); p=80.; r=((a/a.max(1)[:,None])**p).sum(1)**(-1/p)/a.max(1); V=D*r[:,None]; br=s.b[k].astype(float); W=V+s.c+s.off; srt=np.sort(a,1); edge=np.clip(1-(1-srt[:,-2]/srt[:,-1])/.10,0,1); nrm=s.n[k]; sz=min(1.,float(s.h.min())/.25)
        dsp=(1-br)*(.020*fbm(W,3.2)+.010*fbm(W,11.))+br*(.095*fbm(W,3.4)+.050*fbm(W,9.)+.026*fbm(W,24.,2)); chip=np.maximum(fbm(W,5.5)-.10,0)*edge*.16*(1-.3*br); return V+(nrm*(dsp*rough*sz)[:,None])-V/np.maximum(np.linalg.norm(V,axis=1),1e-6)[:,None]*(chip*sz)[:,None],br,edge*(1-br)
lin=lambda h: np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5)])
SH=[lin(c) for c in ('#a58763','#97795a','#ac9270','#8d7257','#b39a78','#9c8468')]
edge=lambda z: 2.30+.055*z+.55*N1(np.stack([z*0+3.3,z*.55,z*0+7.1],-1))
E=lambda y,z: (y-.10)*(1 if y>.10 else -1)-float(edge(np.array(z+ (50 if y>.1 else 0)*0.)+ (0 if y<.1 else 9.))) 
SLIT=(-6.4,-4.05,4.35,6.7); stay,free=[],[]
def put(P,lay):
    """whole, torn or broken"""
    y,z=P.c[1],P.c[2]; hw=P.h[1]; P.pid=-1; e0,e1=E(y-hw,z),E(y+hw,z)
    if min(e0,e1)<0: P.pid=len(origs); P.lay=lay; origs.append(P); globals()['PP']=P.pid
    if max(e0,e1)<=0: free.append(P) if lay==0 or g.random()<.10 else None; return
    if min(e0,e1)>=0: stay.append(P); P.lay=lay; return
    s_=1 if y>.1 else -1; q=.10+s_*(float(edge(np.array(z+(0 if y<.1 else 9.))))+g.uniform(-.12,.12)); q=np.clip(q,y-hw*.72,y+hw*.72); a,b=P.cut((P.c[0],q,z),(g.uniform(-.45,.45),1.,g.uniform(-.55,.55))); inn,out=(a,b) if s_>0 else (b,a)      # a: below the plane = smaller y
    for x,L in ((inn,free),(out,stay)):
        if x is not None and (L is stay or lay==0 or g.random()<.10): x.lay=lay; x.pid=P.pid; L.append(x)
pid=[0]; origs=[]
for lay,(x,dp) in enumerate(((-DS/2,DS),(-DS-DC-DS/2,DS))):
    for c in range(NC):
        y=-11.+(.6 if (c+lay)%2 else 0)+g.uniform(-.12,.12); z=H*(c+.5)
        while y<11.:
            w=g.uniform(.80,1.5); cy=y+w/2; y+=w; col=SH[g.integers(6)]*g.uniform(.84,1.12); j=.0085; parts=[(cy,w,z,H)]
            if lay==0 and ((abs(cy+5.6)<1.3 and 1<=c<=3) or (abs(cy-5.4)<1.0 and 5<=c<=6)): parts=[(cy-w/4,w/2,z-H/4,H/2),(cy+w/4,w/2,z-H/4,H/2),(cy-w/5,w*.6,z+H/4,H/2),(cy+w*.3,w*.4,z+H/4,H/2)]; col=col*1.18      # mended places: smaller stones
            for py,pw,pz,ph in parts:
                P=Piece((x+g.normal()*.010*(lay==0),py,pz),(dp/2-.004,pw/2-j,ph/2-j),'stone',col*(g.uniform(.9,1.1) if len(parts)>1 else 1)); sl=[s for s in SLIT if abs(s-py)<pw/2+.07 and c in (8,9)] if lay==0 else []
                if sl:
                    for a,b in ((py-pw/2,sl[0]-.075),(sl[0]+.075,py+pw/2)):
                        if b-a>.10: q=Piece((P.c[0],(a+b)/2,pz),(dp/2-.004,(b-a)/2-j*.6,ph/2-j),'stone',col); q.lay=0; stay.append(q)
                    continue
                put(P,lay)
for y in np.arange(-10.4,10.9,1.62): P=Piece((-.36,y,H*NC+.55),(.30,.49,.54),'stone',SH[g.integers(6)]*g.uniform(.86,1.1)); put(P,0)
# the free ones break
def shatter(P,k):
    L=[P]
    for _ in range(k):
        i=int(np.argmax([np.prod(q.h) for q in L])); q=L.pop(i); a=q.cut(q.c+g.normal(size=3)*q.h*.35,g.normal(size=3)*(.7,1.2,.7)); a=[x for x in a if x is not None]; [(setattr(x,'lay',P.lay),setattr(x,'pid',P.pid)) for x in a]; L+=a or [q]
    return L
for P in free:
    if P.lay==0: P.c=P.c+[.10,0,0]; P.d=P.d.copy(); P.d[3]-=.20; P.d[0]-=.10*0+.10; P.h=P.h*[.68,1,1]
fr=[]
for P in free: d=math.hypot(P.c[1]-.1,P.c[2]-2.3); fr+=shatter(P,int(g.choice([0,1,2,3],p=(.22,.38,.27,.13))) + (1 if d<1.3 else 0))
core=[]; stc=[]; tries=0
def rock(c,r,kind,lay): P=Piece(c,(r*1.05,r*1.05,r*1.05),kind,lin('#b59f80')*g.uniform(.72,1.1)); n=g.normal(size=(9,3)); n/=np.linalg.norm(n,axis=1)[:,None]; P.n=np.vstack([P.n,n]); P.d=np.r_[P.d,r*g.uniform(.62,1.,9)]; P.b=np.ones(15,bool); P.lay=lay; P.pid=-1; return P
from scipy.spatial import cKDTree
pts=[]; rad=[]
for r0,n in ((.30,900),(.20,3000),(.13,7000)):
    for _ in range(n):
        r=r0*g.uniform(.8,1.1); c=np.array([g.uniform(-DS-DC+r,-DS-r) if DC>2*r else -DS-DC/2,g.uniform(-3.7,3.9),g.uniform(r,H*NC-r)]); e=E(c[1],c[2])
        if e>.62 or (e<-.35 and g.random()<.80): continue
        if pts and (np.linalg.norm(np.array(pts)-c,axis=1)<(np.array(rad)+r)*.86).any(): continue
        pts.append(c); rad.append(r)
for c,r in zip(pts,rad): (core if E(c[1],c[2])<-.02 else stc).append(rock(c,r,'core',2))
# splinters lie in the joints until they fly
spl=[]
for _ in range(620): P=free[g.integers(len(free))]; r=.022*g.gamma(2.2,1.)+.014; spl.append(rock((g.uniform(-TH,-.05) if g.random()<.4 else -.02-r,P.c[1]+g.uniform(-1,1)*P.h[1],P.c[2]+g.choice([-1,1])*P.h[2]*.9),min(r,.10),'splinter',3))
fr=[p for p in fr if np.prod(p.h*2)>4e-4]; mov=fr+core+spl; print('stay',len(stay),'core stays',len(stc),'moving stones',len(fr),'core',len(core),'splinters',len(spl),flush=True)
# ------------------------------------------------------------------ rigid bodies
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.frame_start=0; sc.frame_end=110; bpy.ops.rigidbody.world_add(); sc.gravity=(0,0,-12.2); w=sc.rigidbody_world; w.substeps_per_frame=12; w.solver_iterations=20; w.point_cache.frame_start=0; w.point_cache.frame_end=110; col=bpy.data.collections.new('rb'); w.collection=col; G3,_=grid(4)
def body(name,V,kind,**k):
    from scipy.spatial import ConvexHull
    h=ConvexHull(V); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],h.simplices.tolist()); me.update(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); col.objects.link(o); r=o.rigid_body; r.type=kind; r.collision_shape='CONVEX_HULL'; r.use_margin=True; r.collision_margin=.002; [setattr(r,a,b) for a,b in k.items()]; return o
box=lambda c,h: np.array(c)+np.array([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)])*np.array(h)
body('ground',box((0,0,-1),(40,40,1)),'PASSIVE',friction=.85,restitution=.05)
for i,P in enumerate(stay):
    if abs(P.c[1])<4.2: 
        V,_,_=P.mesh(G3,0); o=body('s%d'%i,V,'PASSIVE',friction=.7,restitution=.05); o.location=P.c
sm=lambda x,a,b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
import json; SP_=OUT[:-4]+'_slow.json'; SLOW={int(a):b for a,b in json.load(open(SP_)).items()} if os.path.exists(SP_) else {}
HP_=OUT[:-4]+'_hang.json'; HANG=set(json.load(open(HP_))) if os.path.exists(HP_) else set()
ob=[]; rel=[]
W_=np.load(os.path.join(os.path.dirname(OUT),'giant_way.npz')); HZ=float(W_['brow'][30+12][2])-.12; print('brow strikes at',HZ)
hole=lambda y,z: HZ-2.60<z<HZ+.85 and abs(y)<(.95 if z<HZ-.3 else .95-.5*max(0,(z-HZ)/.85)**2)      # brow, trunk and tusks break out together
AIM=(3.3,6.6); BACK=.66      # where the big stones come down beside him, and how many fall outside, behind him
zig=lambda z: .10+.55*math.sin(2.1*z+.6)+.20*math.sin(5.3*z)
for i,P in enumerate(mov):
    y,z=P.c[1]-.1,P.c[2]; d=math.hypot(y,z-HZ); wt=math.exp(-(d/2.5)**2); vol=np.prod(P.h*2); V,_,_=P.mesh(G3,0); small=P.kind=='splinter'; V=V*(.78 if P.kind=='core' else .93)
    o=body('m%d'%i,V,'ACTIVE',friction=.80,restitution=.08 if small else .03,mass=max(.05,2400*vol),linear_damping=.04,angular_damping=.42); r=o.rigid_body; r.kinematic=True; o.rotation_mode='QUATERNION'
    second=(small and g.random()<.35 and d<2.6) or (P.kind!='splinter' and vol<.045 and abs(P.c[1]-zig(z))<.24 and .9<z<4.6) or (abs(P.c[1]-zig(z))<.20 and abs(z-2.7)<.45 and vol<.16)
    second=second or (hole(y,z) and (not small or g.random()<.6)); deep=P.lay in (1,2) and abs(y)<1.5 and z<HZ+(2.7 if abs(y)<1. else 1.7) and not small
    first=small and P.c[0]>-.2 and g.random()<.24 and abs(y)<1.3 and abs(z-HZ)<1.6
    f0=(BLOW[0] if first else BLOW[1] if second else BLOW[2])+(1.5*min(max(d-.8,0),3.2) if not (first or second) else 1.2*d)*(1.) + 0*np.clip(z-4.0,0,9)*(0 if first or second else 1)+abs(g.normal())*1.0; rl=int(round(f0))+2
    if deep: P.c=P.c-[0,0,40.]; first=second=False; f0=107; rl=109      # the core where he stands is gone from the beginning: he has dug it out from behind
    if not (first or second or small) and abs(y)<.9 and HZ+.5<z<HZ+2.4: f0=min(f0,BLOW[2]+1.); rl=int(round(f0))+2      # out of the way before the driver comes
    if hole(y,z) and second and not small: f0=28.6+.5*abs(g.normal()); rl=int(round(f0))+2
    if P.kind=='stone' and vol>.1 and 5.0<z<6.6 and y<-1.5 and not globals().get('late'): late=i; rl=82; f0=80; print('late stone',P.c,vol)
    if not (first or second): sp=max(.5,4.3-.62*d)*g.uniform(.6,1.2); v=np.array([sp*(1. if P.lay in (0,3) else .95 if P.lay==2 else .9),(1 if y>0 else -1)*(2.0+1.7*max(0,1.9-abs(y)))*g.uniform(.75,1.3),max(-1.6,2.3-.75*d)*g.uniform(.6,1.2)])
    else: v=np.array([g.uniform(1.2,4.2) if small else g.uniform(1.6,2.8),g.normal()*.7+(.7 if y>0 else -.7),g.uniform(-.3,1.2)])
    if hole(y,z) and second and not small: v=np.array([g.uniform(2.2,4.2),g.normal()*.35+(.5 if y>0 else -.5),g.uniform(-.2,1.2)])
    if deep: v=np.zeros(3)
    elif not (first or second or small):
        if z<1.6: v[2]=g.uniform(1.6,3.0)
        tf=(v[2]+math.sqrt(max(0,v[2]**2+19.6*max(z-.3,0))))/9.8; aim=g.uniform(*AIM) if vol>.006 or g.random()<.8 else g.uniform(.3,3.); v[1]=(1 if y>0 else -1)*float(np.clip((aim-abs(y))/tf,.2,7.)); v[0]=(g.uniform(.3,2.6) if vol>.03 else g.uniform(.3,4.))/max(tf,.35)
        if z>1.2 and g.random()<BACK:      # falls outside, behind him: meets ground and other fallen stones, not his unseen bodies, which would throw it forward again
            v[0]=-g.uniform(3.2,6.)/max(tf,.35); r.collision_collections=[False,True]+[False]*18
    else: tf=(v[2]+math.sqrt(max(0,v[2]**2+19.6*max(z-.3,0))))/9.8; v[0]=min(v[0],5.5/max(tf,.3)*g.uniform(.55,1.))
    if not (first or second or small or deep) and z>HZ+.7 and abs(y)<1.4: v[1]*=1.8; v[2]=max(v[2],.6)      # past the riders, to both sides
    if first: v[1]*=.4
    if i in SLOW: v[:2]*=.35**min(SLOW[i],2); v[2]=min(v[2],.2)
    if i in HANG: r.collision_collections=[False,True]+[False]*18; v[0]=max(v[0],2.4); v[2]=min(v[2],.3)      # got stuck in the hole and hung there: now it falls free of its neighbours
    if SLOW.get(i,0)>=2: v[0]=-1.5; r.collision_collections=[False,True]+[False]*18      # keeps coming at the lens: falls outside instead
    if i==globals().get('late'): v=np.array([.5,.15,-.4])
    ax=g.normal(size=3)*(.3,1.,.6); ax/=np.linalg.norm(ax); wsp=g.uniform(.6,2.6)*(2.2 if small else 1); r1=g.normal(size=3); q=Quaternion((1,0,0,0))
    def at(f):
        b1=1-math.exp(-max(0,f-BLOW[0])*.75); b2=1-math.exp(-max(0,f-BLOW[1])*.6); p=P.c+[wt*(.055*b1+(.20*math.exp(-((f-9.2)/1.3)**2) if f>=8 else 0)+.115*b2)*(.7+.5*abs(r1[0])),wt*b2*(.045*y+.012*r1[1]),wt*b2*.012*max(0,z-2)]; an=math.radians(wt*(1.6*b1+2.6*b2)*r1[2]); return p,Quaternion(ax.tolist(),an)
    for f in sorted({0,7,8,9,10,11,12,13,15,20,29,30,31,32,34,37,42,49,*range(rl-1-1,rl+1)}):
        if f>rl: continue
        p,q=at(min(f,rl-2))
        if f>rl-2: t=(f-rl+2)/FPS; p=p+v*t-[0,0,4.9*t*t]; q=Quaternion(ax.tolist(),wsp*t)@q
        o.location=p; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    r.kinematic=True; r.keyframe_insert('kinematic',frame=0); r.keyframe_insert('kinematic',frame=rl-1); r.kinematic=False; r.keyframe_insert('kinematic',frame=rl); ob.append(o); rel.append(rl)
for o in ob:
    from bpy_extras import anim_utils as au
    ad=o.animation_data
    for c in au.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points: k.interpolation='CONSTANT' if 'kinematic' in c.data_path else 'LINEAR'
for o_ in col.objects:
    if o_.rigid_body.type=='PASSIVE': o_.rigid_body.collision_collections=[True,True]+[False]*18
    elif o_.rigid_body.collision_collections[0]: o_.rigid_body.collision_collections=[True,False]+[False]*18
# what walks through the breach keeps its lane free: a blunt wedge for the elephant and one for the men on each side
def lane(name,y,hw,h,x0,x1,f0,f1,nose):
    V=np.array([(-1.6,-hw,-.0),(-1.6,hw,0),(-1.6,-hw,h),(-1.6,hw,h),(nose*.0,-hw,0),(0,hw,0),(0,-hw,h),(0,hw,h),(nose,-hw*.12,0),(nose,hw*.12,0),(nose*.7,-hw*.12,h),(nose*.7,hw*.12,h)])
    if name=='ram': V=np.array([(x_,y_,z_) for x_ in (-5.,0.) for y_,z_ in ((-hw,0),(hw,0),(-hw,.35),(hw,.35),(0,h+.5))]+[(nose,-.1,0),(nose,.1,0),(nose*.7,0,h)])      # like a roof: nothing can ride on it
    o=body(name,V,'PASSIVE',friction=.02,restitution=0.); o.rigid_body.kinematic=True
    for f,x in (((0,-40.),(43,-40.),(44,-8.5),(50,-5.6),(68,.9),(80,1.4),(110,1.9)) if name=='ram' else ((0,-40.),(f0-1,-40.),(f0,x0),(56,{'bull':-3.4,'left':-2.1,'right':-1.9}[name]),(f1,x1))): o.location=(x,y,.03); o.keyframe_insert('location',frame=f)
    ad=o.animation_data
    from bpy_extras import anim_utils as au
    for c in au.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
lane('ram',.05,1.95,1.3,-7.5,6.,44,76,3.3); lane('left',-1.85,.34,1.2,-4.0,2.2,30,109,.5); lane('right',1.98,.34,1.2,-3.8,2.45,30,109,.5)
for o_ in col.objects:
    if o_.name in ('left','right'): o_.rigid_body.collision_collections=[True,True]+[False]*18
def part(name,V,key):
    o=body(name,np.array(V,float),'PASSIVE',friction=.02,restitution=.05); o.rigid_body.kinematic=True; P=W_[key]; p0=np.zeros(3)
    for f in range(0,111): q=P[min(f+12,len(P)-1)]; o.location=q.tolist(); o.keyframe_insert('location',frame=f)
    from bpy_extras import anim_utils as au
    ad=o.animation_data
    for c in au.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
bx=lambda x0,x1,hw,z0,z1: [(x,y,z) for x in (x0,x1) for y in (-hw,hw) for z in (z0,z1)]
part('head',bx(-1.5,-.12,.50,-1.1,.80)+[(.04,y,z) for y in (-.28,.28) for z in (-.7,.35)]+[(.38,0,-.25),(-1.5,0,1.7),(-.35,0,1.25)],'brow')
part('crew',[(x,y,z) for x in (-5.2,-1.3) for y,z in ((-.9,.1),(.9,.1),(-.55,2.0),(.55,2.0),(0,3.1))],'brow')
for o_ in col.objects:
    if o_.name=='crew': o_.rigid_body.collision_collections=[True,True]+[False]*18
part('trunk',[(x,y,z) for x in (-.9,-.1) for y,z in ((-.42,-1.9),(.42,-1.9),(-.42,-1.0),(.42,-1.0),(0,-.6))]+[(.35,0,-1.9),(.2,0,-.7),(-.3,0,-2.9)],'brow')
def chain(name,keys,hull):      # trunk, tusks and ears as they really move
    o=body(name,np.array(hull,float),'PASSIVE',friction=.02,restitution=.05); o.rigid_body.kinematic=True; o.rigid_body.collision_collections=[True,True]+[False]*18
    for f in range(0,111): o.location=keys[min(f+12,len(keys)-1)].tolist(); o.keyframe_insert('location',frame=f)
    from bpy_extras import anim_utils as au
    ad=o.animation_data
    for c in au.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
ball=lambda r,s=(1,1,1): [(r*s[0]*math.cos(a)*math.cos(e),r*s[1]*math.sin(a)*math.cos(e),r*s[2]*math.sin(e)) for a in np.arange(8)*math.pi/4 for e in (-1.2,-.5,.3,1.2)]
Kt=W_['trunk']; nk=Kt.shape[1]
for k in range(1,nk): chain('tr%d'%k,(Kt[:,k-1]+Kt[:,k])/2,ball(.46-.27*k/nk))
for k in range(W_['tusk'].shape[1]): chain('tk%d'%k,W_['tusk'][:,k],ball(.17))
for k in (0,1): chain('ear%d'%k,W_['ear'][:,k],[(x,y,z) for x in (-.42,.42) for y in (-.38,.38) for z in (-.8,.8)]+[(0,0,1.15)])
part('breast',bx(-4.2,-.35,1.05,1.35,3.7)+[(.05,y,z) for y in (-.55,.55) for z in (1.7,3.2)]+[(-4.2,0,4.75),(-.6,0,4.3)],'breast')
part('feet',[(x,y,z) for x in (-4.2,-.35) for y,z in ((-.98,.03),(.98,.03),(-.98,.4),(.98,.4),(0,1.9))]+[(.75,-.12,.03),(.75,.12,.03),(.35,0,1.2)],'breast')
T=np.zeros((111,len(ob),7),'f'); t0=time.time(); dg=bpy.context.evaluated_depsgraph_get()
for f in range(111):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for i,o in enumerate(ob): m=o.evaluated_get(dg).matrix_world; l,q,_=m.decompose(); T[f,i]=(*l,*q)
    if f%10==0: print('picture',f,round(time.time()-t0),'s',flush=True)
def pack(L,m,rough=1.):
    G,F=grid(m); n=len(G); A=[P.mesh(G,rough) for P in L]; return dict(V=np.array([a[0] for a in A],'f'),br=np.array([a[1] for a in A],'f'),ed=np.array([a[2] for a in A],'f'),F=F.astype('i'),c=np.array([P.c for P in L],'f'),off=np.array([P.off for P in L],'f'),pid=np.array([P.pid for P in L],"i"),col=np.array([P.col for P in L],'f'))
out={}
for nm,L,m in (('in',[p for p in stay if p.lay==0],19),('out',[p for p in stay if p.lay==1 and abs(p.c[1])<5],9),('stc',stc,8),('fr',fr,19),('core',core,8),('spl',spl,4),('orig',[p for p in origs if p.lay==0],19)):
    for k,v in pack(L,m).items(): out[nm+'_'+k]=v
half_=np.concatenate([out[k_+'_V'] for k_ in ('fr',)]); mx=np.abs(half_).max(1).max(1); T_=T[:,:len(fr),2]; R_=np.array(rel)[:len(fr)]; stuck=[int(i) for i in range(len(fr)) if R_[i]<46 and mx[i]>.16 and T_[min(R_[i]+11,110),i]>T_[R_[i],i]-1.0 and T_[R_[i],i]>1.6]; HANG|=set(stuck); json.dump(sorted(HANG),open(HP_,'w')); print('stuck in the hole',stuck)
np.savez(OUT,T=T,rel=np.array(rel),nfr=len(fr),ncore=len(core),**out); e=T[108,:,:3]; big=np.arange(len(ob))<len(fr); cam=np.array([10.2,-1.95,.85]); allc=np.linalg.norm(T[:,:,:3]-cam,axis=2).min(0); bad=[int(i) for i in np.flatnonzero(allc<np.where(np.arange(len(ob))<len(fr)+len(core),3.0,1.4))]; [SLOW.__setitem__(i,SLOW.get(i,0)+1) for i in bad]; json.dump(SLOW,open(SP_,'w')); print('too near',len(bad)); dc=np.linalg.norm(T[:,:len(fr),:3]-cam,axis=2).min(0); print('nearest to the lens',np.sort(dc)[:6],'stones beyond x 5 at the end',int((T[108,:len(fr),0]>5).sum()),'still moving at 104',int((np.linalg.norm(T[106,:,:3]-T[104,:,:3],axis=1)[:len(fr)]>.05).sum()),'above 2.5 m at 95',int((T[95,:len(fr),2]>2.5).sum())); print('in the lane at 108 (big, |y|<.8, x -4..2):',int((big&(np.abs(e[:,1])<.8)&(e[:,0]>-4)&(e[:,0]<2)).sum()),'highest',e[:,2].max(),'farthest x',e[big,0].max(),'y',e[big,1].min(),e[big,1].max(),'saved',round(time.time()-t0))
