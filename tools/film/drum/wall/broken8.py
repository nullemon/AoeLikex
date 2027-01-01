"""The broken stones of scene 8 (grid, lattice, Piece and rock are taken over from wall8/old/stones.py, branch claude/legends-handover-laptop, f06b60ac): convex bodies with sharp edges, old dressed faces and rough broken ones. With them the torn edge of the wall of scene 9 and the heap at its foot.
Here x runs along the wall, y into it (0 = its near face), z up."""
import base, bpy, math, numpy as np
import common, ruin
def grid(m):
    u=np.linspace(-1,1,m); U,V=np.meshgrid(u,u,indexing='ij'); P=[];F=[];k=0; q=np.arange(m*m).reshape(m,m); f=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4)
    for ax in range(3):
        for sd in (1,-1): Q=np.zeros((m,m,3)); Q[...,ax]=sd; Q[...,(ax+1)%3]=U; Q[...,(ax+2)%3]=V; P.append(Q.reshape(-1,3)); F.append((f if sd>0 else f[:,::-1])+k); k+=m*m
    return np.concatenate(P),np.concatenate(F)
_g={}
def G(m):
    if m not in _g: _g[m]=grid(m)
    return _g[m]
def lattice(seed):
    r=np.random.default_rng(seed); A=r.random((32,32,32))
    def n(p):
        p=np.asarray(p,float); i=np.floor(p).astype(int); f=p-i; f=f*f*(3-2*f); o=0
        for a in (0,1):
            for b in (0,1):
                for c in (0,1): o=o+A[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
        return o-.5
    return n
N1=lattice(1); fbm=lambda p,k,o=3: sum(N1(p*k*2**i+17*i)/2**i for i in range(o))
class Piece:
    """a convex body: middle, planes (normal, distance from the middle), which planes are broken faces"""
    def __init__(s,c,half,g): s.c=np.array(c,float); s.h=np.array(half,float); s.n=np.vstack([np.eye(3),-np.eye(3)]); s.d=np.r_[s.h,s.h]; s.b=np.zeros(6,bool); s.g=g; s.off=g.normal(size=3)*4
    def cut(s,p,n):
        """two pieces, on both sides of the plane through p (world) with normal n: (below, above)"""
        n=np.asarray(n,float)/np.linalg.norm(n); X=s.g.uniform(-1,1,(4000,3))*s.h; X=X[(X@s.n.T<=s.d+1e-9).all(1)]; e=(np.asarray(p)-s.c)@n; o=[]
        for sg in (1,-1):
            k=(X@n-e)*sg<0
            if k.mean()<.06: o.append(None); continue
            q=object.__new__(Piece); m=X[k].mean(0); q.c=s.c+m; q.n=np.vstack([s.n,sg*n]); q.d=np.r_[s.d-s.n@m,sg*(e-n@m)]; q.b=np.r_[s.b,True]; q.h=np.maximum(X[k].max(0)-X[k].min(0),.02)/2; q.off=s.off; q.g=s.g
            if (q.d<=.004).any(): o.append(None); continue
            o.append(q)
        return o
    def mesh(s,m,rough=1.):
        g_,F=G(m); D=g_*s.h; D/=np.linalg.norm(D,axis=1)[:,None]; a=np.maximum(D@s.n.T,1e-6)/s.d; k=a.argmax(1); p=80.; r=((a/a.max(1)[:,None])**p).sum(1)**(-1/p)/a.max(1); V=D*r[:,None]; br=s.b[k].astype(float); W=V+s.c+s.off; srt=np.sort(a,1); edge=np.clip(1-(1-srt[:,-2]/srt[:,-1])/.10,0,1); nrm=s.n[k]; sz=min(1.,float(s.h.min())/.25)
        dsp=(1-br)*(.020*fbm(W,3.2)+.010*fbm(W,11.))+br*(.095*fbm(W,3.4)+.050*fbm(W,9.)+.026*fbm(W,24.,2)); chip=np.maximum(fbm(W,5.5)-.10,0)*edge*.16*(1-.3*br); return V+(nrm*(dsp*rough*sz)[:,None])-V/np.maximum(np.linalg.norm(V,axis=1),1e-6)[:,None]*(chip*sz)[:,None],F,br
def rock(c,r,g): P=Piece(c,(r*1.05,)*3,g); n=g.normal(size=(9,3)); n/=np.linalg.norm(n,axis=1)[:,None]; P.n=np.vstack([P.n,n]); P.d=np.r_[P.d,r*g.uniform(.62,1.,9)]; P.b=np.ones(15,bool); return P
class Lot:
    """many pieces in one mesh"""
    def __init__(s): s.V=[];s.F=[];s.O=[];s.T=[];s.B=[];s.n=0
    def add(s,P,m,M,tint,R=None,at=None,rough=1.):
        V,F,br=P.mesh(m,rough); X=V@R.T+at if R is not None else V+P.c; s.V.append(X@M[:3,:3].T+M[:3,3]); s.O.append(V+P.off*9); s.T.append(np.full(len(V),tint)); s.B.append(br); s.F.append(F+s.n); s.n+=len(V)
    def make(s,name,mat):
        me=bpy.data.meshes.new(name); me.from_pydata(np.vstack(s.V).tolist(),[],np.vstack(s.F).tolist()); me.attributes.new('own','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.vstack(s.O).astype('f').ravel())
        for k,a in (('tint',s.T),('br',s.B)): me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.concatenate(a).astype('f'))
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); me.materials.append(mat); print(name,'points',s.n); return common.link(bpy.data.objects.new(name,me))
def torn_wall(M,u0,u1,z1,gap,mat,clean,mortar,seed=3,deep=1.1,n=9):
    """ruin.wall, but torn open as in scene 8: two skins of dressed stone that end at different lengths, some stones gone, between them the core of rubble and lime"""
    M=np.asarray(M,float); g=np.random.default_rng(606); r=np.random.default_rng(seed+100); H=ruin.Heap(); L=Lot(); mid=lambda z: sum(gap(z))/2; wob=lambda z,s: .62*float(N1(np.array([3.3+9*s,z*.62,7.1])))+.50*float(N1(np.array([1.3+9*s,z*1.9,2.1])))
    def edge(z,s): a,b=gap(z); return (b if s>0 else a)+s*(.18+wob(z,s))      # the line of the break, for the right (+1) and left (-1) side
    for i,(u,z,l,h) in enumerate(ruin.courses(u0,u1,z1,lambda z:(1e9,1e9),seed,deep)):
        s=1 if u>mid(z) else -1; e=edge(z,s); a,b=sorted((s*(u-l/2-e),s*(u+l/2-e)))      # how far its two ends are inside the standing wall
        if b<=.03: continue
        if a>1.15: X,F=ruin.block((l-.012,deep*r.uniform(.99,1.01),h-.012),1000*seed+i,.62,0,n,.011,.035); T=np.eye(4); T[:3,3]=[u,deep/2+r.normal(0,.007),z]; H.add(X,F,M@T,r.random(),i); continue
        tint=r.random()
        for front in (True,False):
            if a<.30 and g.random()<(.20 if front else .30) and z>.5: continue      # it has fallen out
            d=g.uniform(.34,.50); y=d/2+g.normal(0,.010) if front else deep-d/2; P=Piece((u,y,z),(l/2-.006,d/2,h/2-.006),g)
            if a<0: q=e+s*g.uniform(-.16,.20); q=float(np.clip(q,u-l*.36,u+l*.36)); x=P.cut((q,y,z),(1.,g.uniform(-.75,.75),g.uniform(-.65,.65))); P=x[1] if s>0 else x[0]
            if P is not None and a<.35 and g.random()<.75: w=np.array([-s*P.h[0],g.choice([-1,1])*P.h[1],g.choice([-1,1])*P.h[2]])*.62; x=P.cut(P.c+w,w/P.h**1.); P=x[0] or P      # a corner gone
            if P is not None: L.add(P,23 if front else 15,M,tint)
    pts=[];rad=[]
    for r0,k in ((.24,900),(.16,2600),(.10,4200)):
        for _ in range(k):
            q=r0*g.uniform(.75,1.15); z=g.uniform(q,z1-.2); s=g.choice([-1,1]); x=g.uniform(-.12,.62); c=np.array([edge(z,s)+s*(x+.10),g.uniform(.34,deep-.30),z])
            if pts and (np.linalg.norm(np.array(pts)-c,axis=1)<(np.array(rad)+q)*.84).any(): continue
            pts.append(c); rad.append(q)
    for c,q in zip(pts,rad): L.add(rock(c,q,g),10 if q>.14 else 7,M,g.uniform(.2,1.),rough=.8)
    for s in (1,-1):      # the lime that held the core, an uneven face a hand behind the stones
        Z,Y=np.meshgrid(np.linspace(0,z1-.15,240),np.linspace(.06,deep-.05,36),indexing='ij'); e=np.array([edge(z,s) for z in Z[:,0]]); e=np.convolve(np.pad(e,6,'edge'),np.ones(13)/13,'valid'); P=np.stack([e[:,None]+s*.24+0*Y,Y,Z],-1).reshape(-1,3); P[:,0]-=s*(.30*fbm(P,2.2)+.16*fbm(P,7.)+.05*fbm(P,22.,2)); j=np.arange(240*36).reshape(240,36); F=np.stack([j[:-1,:-1],j[1:,:-1],j[1:,1:],j[:-1,1:]],-1).reshape(-1,4); me=bpy.data.meshes.new('lime'); me.from_pydata((P@M[:3,:3].T+M[:3,3]).tolist(),[],F.tolist()); me.shade_smooth(); me.materials.append(mortar); common.link(bpy.data.objects.new('lime',me))
    print('core stones',len(pts)); return [H.make('wall',mat),L.make('walledge',mat)]
def heap(places,mat,name='rubble',seed=9,n=14):
    """ruin.rubble with the blocks of scene 8: each was a dressed stone, one to three breaks went through it"""
    g=np.random.default_rng(seed+70); L=Lot(); E=np.eye(4)
    from mathutils import Matrix
    for i,p in enumerate(places):
        x,y,s=p[:3]; z=p[3] if len(p)>3 else None
        if s<.20 and g.random()<.55: P=rock((0,0,0),s*.62,g); m=10
        else:
            P=Piece((0,0,0),np.array([1.45,.95,.85])*s*g.uniform(.75,1.2,3)*.62,g); m=27 if s>.45 else 19 if s>.25 else 10
            for _ in range(int(g.integers(1,4))):
                o=[q for q in P.cut(P.c+g.normal(size=3)*P.h*.42,g.normal(size=3)*(1.2,.8,.8)) if q is not None]
                if o: P=max(o,key=lambda q:np.prod(q.h))
        P.c=np.zeros(3); R=np.array(Matrix.Rotation(g.uniform(0,6.283),3,'Z')@Matrix.Rotation(g.normal(0,.55),3,'X')@Matrix.Rotation(g.normal(0,.55),3,'Y')); V=P.mesh(8)[0]@R.T; L.add(P,m,E,g.uniform(.2,1),R,np.array([x,y,(z if z is not None else 0)-V[:,2].min()-.10*s]))
    return L.make(name,mat)
