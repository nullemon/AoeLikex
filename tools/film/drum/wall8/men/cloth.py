"""Coat, skirt of the coat and trousers: cut from the body's own surface, then real cloth simulation."""
import bpy, math
import numpy as np
from mathutils import Vector
import mh
J=lambda v,n: v[mh.group('joint-'+n)].mean(0)
def dominant(W,n=19158):
    arm=np.zeros(n); leg=np.zeros(n); tot=np.zeros(n)+1e-9
    for k,w in W.items():
        a=np.array(w,float).reshape(-1,2); i=a[:,0].astype(int); tot[i]+=a[:,1]
        if k.startswith(('upperarm','lowerarm','wrist','finger','metacarpal')): arm[i]+=a[:,1]
        if k.startswith(('upperleg','lowerleg','foot','toe')): leg[i]+=a[:,1]
    return arm/tot,leg/tot
def cut(v,W,sel):
    """faces of the close-fitting suit of the base for which sel(centre, armweight, legweight) holds"""
    _,_,F,_,G=mh.load_obj(); A,Lg=dominant(W); fs=[]
    for f,g in zip(F,G):
        if g=='helper-tights' and sel(v[f].mean(0),A[f].mean(),Lg[f].mean()): fs.append(f)
    idx=np.unique(np.concatenate(fs)); re={int(i):k for k,i in enumerate(idx)}
    return idx,[[re[i] for i in f] for f in fs],A[idx],Lg[idx]
def mesh_obj(name,V,F,mat=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V],[],F); me.update(); me.shade_smooth()
    if mat: me.materials.append(mat)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def normals(o): 
    n=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',n); return n.reshape(-1,3)
def coords(o):
    n=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',n); return n.reshape(-1,3)
def put(o,V): o.data.vertices.foreach_set('co',np.asarray(V,'f').ravel()); o.data.update()
def sub(o,n):
    m=o.modifiers.new('cut','SUBSURF'); m.levels=n; m.subdivision_type='CATMULL_CLARK'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=m.name)
def limb_s(p,a,b,c):
    """distance along the arm a-b-c for points p, with its direction there"""
    u1=(b-a)/np.linalg.norm(b-a); l1=np.linalg.norm(b-a); u2=(c-b)/np.linalg.norm(c-b); s1=(p-a)@u1; s2=(p-b)@u2
    return np.where(s2>0,l1+s2,np.minimum(s1,l1)),l1,np.linalg.norm(c-b),u1,u2
def cloth_mod(o,rest=None,quality=7,mass=.22,tension=35,comp=35,shear=9,bend=.05,self=True,air=1.2,goal=1.0,shrink=0):
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=quality; s.mass=mass; s.tension_stiffness=tension; s.compression_stiffness=comp; s.shear_stiffness=shear; s.bending_stiffness=bend; s.bending_model='ANGULAR'
    s.tension_damping=8; s.compression_damping=8; s.shear_damping=8; s.bending_damping=.6; s.air_damping=air; s.vertex_group_mass='pin'; s.pin_stiffness=goal
    if shrink: s.shrink_min=shrink
    if rest: s.rest_shape_key=o.data.shape_keys.key_blocks[rest]
    c=m.collision_settings; c.collision_quality=3; c.distance_min=.0035; c.use_self_collision=self; c.self_distance_min=.0022; c.self_friction=4
    return m
def pin(o,w):
    g=o.vertex_groups.new(name='pin')
    for x in np.unique(np.round(w,3)):
        if x>0: g.add([int(i) for i in np.where(np.abs(np.round(w,3)-x)<1e-6)[0]],float(x),'REPLACE')
def coat_top(v,arm,W,cfg):
    zw=J(v,'pelvis')[2]+cfg.get('waist',.105)
    idx,F,A,_=cut(v,W,lambda c,a,l: (a>.35 or c[2]>zw-.05) and l<.5 and not (a>.35 and False))
    o=mesh_obj('coat',v[idx],F); import body as B; B.bind(o,arm,W,idx); arm_m=o.modifiers['rig']; o.modifiers.remove(arm_m)
    P=coords(o); N=normals(o); off=np.full(len(P),cfg.get('torso',.013)); sleeve=cfg.get('sleeve',.0125)
    s_all=np.zeros(len(P))-1; EXT=np.zeros_like(P)
    for S in 'lr':
        a,b,c=(J(v,f'{S}-{k}') for k in ('shoulder','elbow','hand')); side=(P[:,0]>0)==(S=='l'); s,l1,l2,u1,u2=limb_s(P,a,b,c); w=(A>.3)&side
        off[w]=np.interp(s[w],[0,l1*.5,l1,l1+l2*.5,l1+l2],[sleeve*1.15,sleeve,sleeve*.95,sleeve*.55,.0042]); s_all[w]=s[w]/(l1+l2)
        e1,e2=cfg.get('long',(.10,.55)); t=np.clip(s,0,None); ex=np.where(t<l1,t*e1,l1*e1+(t-l1)*e2)
        EXT[w]=(np.where(t[w,None]<l1,ex[w,None]*u1,l1*e1*u1+(ex[w,None]-l1*e1)*u2))
    P2=P+N*off[:,None]
    # rest shape: sleeves cut longer than the arm, chest a little fuller and longer (it bags over the sash)
    R=P2+EXT; tor=A<.3; zc=J(v,'spine-1')[2]; R[tor,2]+=(R[tor,2]-zw)*cfg.get('bag',.18); full=1+cfg.get('full',.14)*np.clip((zc+.05-R[:,2])/.25,0,1); 
    R[tor,0]*=full[tor]; R[tor,1]*=full[tor]; R[~tor,2]+=np.clip(J(v,'l-shoulder')[2]-zw,0,None)*cfg.get('bag',.18)
    put(o,P2); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); k.data.foreach_set('co',R.astype('f').ravel()); k.value=0
    at=o.data.attributes.new('s','FLOAT','POINT'); at.data.foreach_set('value',s_all.astype('f'))
    # finer mesh; shape keys and weights go with it
    refine(o,cfg.get('fine',2))
    P=coords(o); s=np.zeros(len(P)); o.data.attributes['s'].data.foreach_get('value',s)
    nz=J(v,'neck')[2]; w=np.zeros(len(P)); w=np.maximum(w,np.clip((zw+.012-P[:,2])/.02,0,1)*(s<0)); w=np.maximum(w,np.clip((s-.965)/.02,0,1)*.98)
    # neck edge
    dn=np.linalg.norm(P-np.array([0,P[:,1].mean()*0-.02,nz+.03]),axis=1); edge=boundary(o); 
    nb=[i for i in edge if P[i,2]>nz-.03 and abs(P[i,0])<.12]; dd=np.min(np.linalg.norm(P[:,None]-P[nb][None],axis=2),axis=1); w=np.maximum(w,np.clip(1-dd/.03,0,1)*.9)
    crumple(o,v,s,zw,cfg.get('crumple',1.)); pin(o,w); m=o.modifiers.new('rig','ARMATURE'); m.object=arm; m.use_deform_preserve_volume=True
    return o,zw
def boundary(o):
    from collections import Counter
    c=Counter(tuple(sorted(e)) for p in o.data.polygons for e in p.edge_keys); return sorted({i for e,n in c.items() if n==1 for i in e})
def refine(o,n):
    """subdivides a mesh that has shape keys (Blender will not apply a modifier there): each key separately"""
    keys=o.data.shape_keys.key_blocks; data=[]
    names=[g.name for g in o.vertex_groups]; V=[]
    for k in keys:
        a=np.zeros(len(k.data)*3,'f'); k.data.foreach_get('co',a); data.append((k.name,a.reshape(-1,3)))
    o.shape_key_clear(); out=[]
    for i,(nm,co) in enumerate(data[1:],1):
        q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); put(q,co); sub(q,n); out.append((nm,coords(q))); bpy.data.objects.remove(q)
    put(o,data[0][1]); sub(o,n); o.shape_key_add(name='Basis')
    for nm,co in out:
        k=o.shape_key_add(name=nm); k.data.foreach_set('co',co.astype('f').ravel()); k.value=0
def hull(p):
    from scipy.spatial import ConvexHull
    return p[ConvexHull(p).vertices]
def ring(p,n):
    """closed curve through p, n points evenly"""
    q=np.vstack([p,p[:1]]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,d[-1],n,endpoint=False); return np.stack([np.interp(t,d,q[:,k]) for k in range(q.shape[1])],1)
def skirt(v,arm,zw,cfg):
    b=v[:13380]; b=b[(np.abs(b[:,2]-zw)<.02)&(np.abs(b[:,0])<.23)][:,:2]; h=ring(hull(b),720); c=h.mean(0); h=(h-c)
    n=cfg.get('n',360); h=ring(h,n); h=h*(1+.010/np.linalg.norm(h,axis=1))[:,None]
    a0=np.argmin(h[:,1]); h=np.roll(h,-a0,0)
    hem=cfg.get('hem',.40); m=int((zw-hem)/.0105); fl=cfg.get('flutes',27); full=cfg.get('fullness',3.4); rng=np.random.default_rng(cfg.get('seed',3))
    ph=np.linspace(0,2*np.pi,n,endpoint=False); wob=ph*fl+1.1*np.sin(ph*3+1)+.7*np.sin(ph*5+2)+.35*np.sin(ph*11)
    amp0=np.interp(np.arange(n)/n,np.linspace(0,1,40),rng.uniform(.5,1.35,40),period=1)
    V=[];u=np.stack([h/np.linalg.norm(h,axis=1)[:,None]][0:1])[0]
    for j in range(m+1):
        t=j/m; r=1+t*cfg.get('flare',1.25); a=np.interp(t,[0,.03,.15,1],[.0022,.004,.013,.050])*full/3.4
        rr=h*r+u*(a*amp0*np.sin(wob))[:,None]+u*.012*min(1,t*12); V.append(np.c_[rr+c,np.full(n,zw+.015-t*(zw-hem))])
    V=np.concatenate(V); F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m) for i in range(n)]
    o=mesh_obj('skirt',V,F); g=o.vertex_groups.new(name='spine05'); g2=o.vertex_groups.new(name='root'); 
    g.add(list(range(n*(m+1))),.5,'REPLACE'); g2.add(list(range(n*(m+1))),.5,'REPLACE')
    w=np.zeros(len(V)); w[:n*3]=1; w[n*3:n*5]=.6; pin(o,w); md=o.modifiers.new('rig','ARMATURE'); md.object=arm
    uv=o.data.uv_layers.new(name='UVMap'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[m*n:(m+1)*n],axis=0),axis=1))]; L=np.r_[L,L[-1]*(1+1/n)]
    U=[]
    for j in range(m):
        for i in range(n): U+=[(L[i],zw-j*.0105),(L[i],zw-(j+1)*.0105),(L[i+1],zw-(j+1)*.0105),(L[i+1],zw-j*.0105)]
    uv.data.foreach_set('uv',np.array(U,'f').ravel()); return o
def trousers(v,arm,W,cfg):
    zt=J(v,'l-knee')[2]+.16
    idx,F,_,_=cut(v,W,lambda c,a,l: a<.3 and l>.4 and c[2]<zt and c[2]>.075)
    o=mesh_obj('trousers',v[idx],F); import body as B; B.bind(o,arm,W,idx); o.modifiers.remove(o.modifiers['rig'])
    P=coords(o); N=normals(o); kz=J(v,'l-knee')[2]; off=np.interp(P[:,2],[.08,.2,kz,zt],[.010,.020,.026,.028]); P2=P+N*off[:,None]; R=P2.copy(); R[:,2]=.08+(R[:,2]-.08)*(1+cfg.get('long',.35))
    put(o,P2); o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); k.data.foreach_set('co',R.astype('f').ravel()); refine(o,2)
    P=coords(o); w=np.maximum(np.clip((P[:,2]-zt+.05)/.03,0,1),np.clip((.095-P[:,2])/.012,0,1)); rng=np.random.default_rng(2); q=lambda f: sum(np.sin((P@rng.normal(0,1,3))*f+rng.uniform(0,6)) for _ in range(5))/2.2
    kz=J(v,'l-knee')[2]; A=np.interp(P[:,2],[.09,.12,.30,kz-.05,kz+.05,zt],[0,.0042,.0034,.0024,.0040,0])*cfg.get('crumple',1); put(o,P+normals(o)*(A*np.sin(2*np.pi*P[:,2]/np.interp(P[:,2],[.1,kz],[.026,.05])+2.2*q(13)))[:,None]); a_=coords(o); o.data.shape_keys.key_blocks[0].data.foreach_set('co',a_.astype('f').ravel()); pin(o,w); m=o.modifiers.new('rig','ARMATURE'); m.object=arm; m.use_deform_preserve_volume=True; return o

def legs(v,arm,W,off):
    """thicker hips and legs, only for the skirt to rest on"""
    idx,F,_,_=cut(v,W,lambda c,a,l: a<.3 and c[2]<J(v,'pelvis')[2]+.10 and c[2]>.1); o=mesh_obj('legs',v[idx],F); import body as B; B.bind(o,arm,W,idx); P=coords(o); put(o,P+normals(o)*np.interp(P[:,2],[.8,1.04],[off,.006])[:,None]); return o

def crumple(o,v,s,zw,k,seed=5):
    """the start is not smooth: pushed-up rings on the forearm, slanting folds at the elbow, bagging over the sash; the simulation then settles them"""
    rng=np.random.default_rng(seed); P=coords(o); N=normals(o); d=np.zeros(len(P))
    def nz(x,f,n=6): 
        a=0
        for i in range(n): q=rng.normal(0,1,3); q/=np.linalg.norm(q); a=a+np.sin((x@q)*f*rng.uniform(.6,1.6)+rng.uniform(0,6.28))
        return a/n**.5
    for S in 'lr':
        a,b,c=(J(v,f'{S}-{q}') for q in ('shoulder','elbow','hand')); w=(s>=0)&((P[:,0]>0)==(S=='l')); p=P[w]; ss,l1,l2,u1,u2=limb_s(p,a,b,c); ax=np.where((ss>l1)[:,None],u2,u1); cen=np.where((ss>l1)[:,None],b+(ss-l1)[:,None]*u2,a+ss[:,None]*u1); r=p-cen; r1=np.cross(ax,[0,1.,0]); r1/=np.linalg.norm(r1,axis=1)[:,None]; an=np.arctan2((r*np.cross(ax,r1)).sum(1),(r*r1).sum(1))
        t=(ss-l1)/l2; fore=np.sin(2*np.pi*(ss+.010*nz(p,17)+.006*np.sin(an*1+2.1*ss/.05))/.031+1.3*nz(p,34)); el=np.sin(2*np.pi*(ss+.018*np.sin(an+1))/.042+1.6*nz(p,22)); up_=np.sin(2*np.pi*(ss*.7+an*.030)/.052+1.8*nz(p,18))
        A=np.interp(t,[-1,-.55,-.25,.12,.35,.88,.97],[.0008,.0022,.0040,.0046,.0044,.0044,0]); m1=np.clip((t-.10)/.2,0,1); m2=np.clip((t+.55)/.3,0,1)*(1-m1); d[w]=A*(fore*m1+el*m2+up_*(1-m1-m2))*np.clip(.55+.60*nz(p,24),-.1,1.6)
    T=s<0; p=P[T]; z=p[:,2]-zw; bag=np.interp(z,[0,.02,.05,.12,.2],[0,.006,.008,.004,0]); d[T]=bag*np.sin(2*np.pi*z/.045+1.8*nz(p,14))+np.interp(z,[.05,.15,.3,.42],[.002,.0045,.0040,0])*np.sin(2*np.pi*(p[:,0]*.75*np.sign(p[:,0])+z*.55)/.050+2.0*nz(p,13))
    put(o,P+N*(d*k)[:,None]); K=o.data.shape_keys.key_blocks[0]; K.data.foreach_set('co',(P+N*(d*k)[:,None]).astype('f').ravel())
