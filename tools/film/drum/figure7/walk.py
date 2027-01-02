"""The army of scenes 7 and 10a on the march, away from us.   python walk.py  (once, a few minutes) -> walk.blend and walk.npz in HERO_TMP: the six men of ranks.py, each at 24 moments of one true step loop.
army(t,s7) puts them into the picture instead of scene7.stand: everyone his own start moment, pace (0.9 to 1.15) and way (a few degrees). The way a man makes is exactly what his standing foot moves back under him: nothing slides."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
import common, mh, men, skin, body, hair, fabric, grip, pose, ranks
BLEND=os.path.join(common.TMP,'walk.blend'); DATA=os.path.join(common.TMP,'walk.npz')
N=24                    # moments of the loop
STEP=1.24               # metres in one loop (two steps) in the man's own measure; he looks along -y
STAND=.60               # part of the loop in which a foot is on the ground
def hermite(a,b,va,vb,x): return (2*x**3-3*x*x+1)*a+(x**3-2*x*x+x)*va+(3*x*x-2*x**3)*b+(x**3-x*x)*vb
def ease(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
def foot(u,ank,toe):
    """ankle and way of the sole for one leg at the moment u (0: the heel comes down). ank, toe: height of the ankle, and the ball of the foot seen from it (forward, down) when he stands. Gives forward, up, pitch (degrees, toes up +)"""
    u%=1.; A=STAND*STEP/2; r=math.hypot(*toe); b=math.atan2(toe[1],toe[0])
    def off(x):      # from 0.36 the heel rises and the foot rolls over the ball, which stays where it is on the ground
        p=-34*ease((x-.36)/(STAND-.36)); f=A-STEP*x; c=b+math.radians(p); return f+toe[0]-r*math.cos(c),ank+toe[1]-r*math.sin(c),p
    if u<STAND:
        if u>.36: return off(u)
        return A-STEP*u,ank,15*(1-ease(u/.10))
    x=(u-STAND)/(1-STAND); f0,z0,p0=off(STAND); d=.01; f1,z1,_=off(STAND-d); v0=(f0-f1)/d*(1-STAND); vz=(z0-z1)/d*(1-STAND)
    return hermite(f0,A,v0,-STEP*(1-STAND),x),hermite(z0,ank,vz,0.,x)+.045*math.sin(math.pi*x)**2,hermite(p0,15,-40,0,x)
def loop(P,arm,L0):
    """the pose at the moment u; the spear hand goes with the trunk"""
    base={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    def put(u):
        for b in arm.pose.bones: b.matrix_basis=base[b.name]
        pose.up(); w=2*math.pi; cl,cr=math.cos(w*(u-.02)),math.cos(w*(u-.52))      # +1 when that leg is in front
        P.move('root',(.020*math.sin(w*(u-.02)),0,-.045-.019*math.cos(2*w*(u-.05)))); P.axis('root',(0,0,1),-5.0*cl); P.axis('root',(0,1,0),2.6*math.sin(w*(u-.02))); P.axis('root',(1,0,0),2.2)
        for b,k in (('spine04',.3),('spine03',.3),('spine02',.5),('spine01',.5)): P.axis(b,(0,0,1),6.5*cl*k)      # the shoulders turn against the hips
        for b,k in (('spine04',.5),('spine03',.5)): P.axis(b,(0,1,0),-2.9*math.sin(w*(u-.02))*k)
        P.axis('neck02',(0,0,1),-4.*cl)
        for S,o in (('L',0.),('R',.5)):
            a,t,x0=L0[S]; f,z,p=foot(u+o,a.z,(a.y-t.y,t.z-a.z)); tgt=Vector((x0,L0['hip']-f,z)); miss=P.limb('upperleg01.'+S,'lowerleg01.'+S,'foot.'+S,tgt,(x0*1.25,-6.,.5))
            d=P.head('toe3-1.'+S)-P.head('foot.'+S); q=math.radians(p); h=Vector((0,t.y-a.y,t.z-a.z)); h.rotate(Quaternion((1,0,0),-q)); P.rot('foot.'+S,d.rotation_difference(h)); MISS.append(miss)
        h=P.head('upperarm01.L'); s=cr      # the free arm swings with the other leg
        P.limb('upperarm01.L','lowerarm01.L','wrist.L',(h.x+.085,h.y+.03-.19*s,h.z-.515+.045*max(0,s)+.02*max(0,-s)),(2.,3.,.2))
        pose.up()
    return put
MISS=[]
def man(i):
    """ranks.man with its bones kept: the same man, coat and cloth, then 24 times in another pose"""
    who,coat,turb,seed=ranks.KIND[i]; C=men.MEN[who]; rng=np.random.default_rng(50+i); col=bpy.data.collections.new('walk%d'%i); had=set(bpy.data.objects); v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**{**C['skin'],'name':'skin%d'%i})); arm,W=body.armature(v); body.bind(b,arm,W); P=pose.Poser(arm)
    L0={S:(P.head('foot.'+S),P.head('toe3-1.'+S),P.head('foot.'+S).x*.80) for S in 'LR'}; L0['hip']=P.head('upperleg01.L').y
    P.axis('spine02',(0,0,1),float(rng.uniform(-6,6))*.5); P.axis('neck02',(1,0,0),4); P.axis('head',(0,0,1),float(rng.uniform(-9,9))); sh=P.head('upperarm01.R'); g=Vector((sh.x-.11,sh.y-.30,ranks.GRIPZ)); grip.fist(P,'R',g,(0,0,1),(.9,.35,0),(-3,2.5,-3.5)); h=P.head('upperarm01.L'); P.limb('upperarm01.L','lowerarm01.L','wrist.L',(h.x+.10,h.y-.02,h.z-.50),(2,2.5,.2))
    def body_now():
        dg=bpy.context.evaluated_depsgraph_get(); e=b.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices); X=np.zeros(n*3); m.vertices.foreach_get('co',X); K=np.zeros(n*3); m.vertices.foreach_get('normal',K); e.to_mesh_clear(); return X.reshape(-1,3),K.reshape(-1,3)
    J={k:v[mh.group('joint-'+k)].mean(0) for k in ('neck','l-hand','l-elbow','spine-4','l-knee')}; hd=arm.pose.bones['head']; root=arm.pose.bones['spine05']; wr=arm.pose.bones['wrist.R']; mat=lambda p: np.array(p.matrix@p.bone.matrix_local.inverted())
    put=loop(P,arm,L0); pose.up(); M=mat(hd); WR=mat(wr); RO=mat(root); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('skin',me)); D=hair.dense(q); at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]; em=skin.eye_material(C.get('iris',(.03,.012,.005)),white=.62)
    for k in 'lr': c=at(L[k+'eye']); skin.make_eye('eye'+k,c,L[k+'eyeR'],np.array([float(rng.uniform(-.3,.3)),-3,1.6])-c,em)
    hc=dict(C['hair']); hc['beard']=hc.get('beard') and {**hc['beard'],'n':7000}; hair.face_hair(D,L,M,hc); tm=fabric.cotton('turbanc%d'%i,turb,dust=.3,crease=.3); fabric.turban(D[2],L,M,{**C.get('turban',{}),'seed':60+7*i},tm); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.split('.')[0]=='fan']
    headed=[o for o in bpy.data.objects if o not in had and o not in (b,arm,q)]; [o.__setitem__('head',1) for o in headed]
    n=len(me.vertices); R=np.zeros(n*3); me.attributes['rest'].data.foreach_get('vector',R); R=R.reshape(-1,3); ax=np.abs(R[:,0]); w=J['l-hand']; e=J['l-elbow']; u=(w-e)/np.linalg.norm(w-e); al=(np.c_[ax,R[:,1:]]-e)@u; nz=J['neck'][2]; hz=J['spine-4'][2]; fl=np.linalg.norm(w-e)
    on=(R[:,2]<nz+.012)&((ax<.24)&(R[:,2]>hz-.12)|(ax>=.17)&(al<fl-.012)&(R[:,2]>hz-.30)); ok=[f for f in me.polygons if all(on[k] for k in f.vertices)]; use=np.array(sorted({k for f in ok for k in f.vertices})); ix={k:j for j,k in enumerate(use)}; off=.022+.016*np.clip((ax-.2)/.1,0,1)*np.clip(1-np.abs(al-.05)/.25,0,1)-.012*np.clip((al-.12)/.10,0,1)
    E=np.array([(ix[x],ix[y]) for f in ok for x,y in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]])]); E=np.r_[E,E[:,::-1]]; dg_=np.bincount(E[:,0],minlength=len(use))[:,None]; tr=((ax<.21)[use])[:,None]; RU=R[use]; F1=ranks.folds(RU*[1.5,1.5,.45],rng,.0075,46); F2=ranks.folds(RU*[1,1,.8],rng,.0028,110)
    def even(A,k):
        for _ in range(k): m_=np.stack([np.bincount(E[:,0],A[E[:,1],c],minlength=len(use)) for c in range(3)],1)/dg_; A=A+(m_-A)*(.6*tr+.12*(~tr))
        return A
    def coat_of(X,K):
        XS=even(X[use].copy(),120); NS=even(K[use].copy(),60); NS/=np.linalg.norm(NS,axis=1)[:,None]; Y=XS+NS*(off[use]+.010*tr[:,0]+F1+F2)[:,None]; return Y+K[use]*np.maximum(0,.013-((Y-X[use])*K[use]).sum(1))[:,None]
    FF=[[ix[k] for k in f.vertices] for f in ok]; gone=(ax<.25)&(R[:,2]<hz-.02)&(R[:,2]>.62)|on&(R[:,2]<nz-.045)&((ax<.17)|(al<fl-.05)); stay=~gone      # the shins and knees stay: they come out under the cloth
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[k] for k in np.where(gone)[0]],context='VERTS'); bm.to_mesh(me); bm.free(); assert len(me.vertices)==stay.sum()
    cm=fabric.cotton('coat%d'%i,coat,dust=.55,crease=.7); X,K=body_now(); Y=coat_of(X,K); mc=bpy.data.meshes.new('coat'); mc.from_pydata(Y.tolist(),[],FF); uv=mc.uv_layers.new(name='UVMap'); mc.shade_smooth(); mc.materials.append(cm); vi=np.zeros(len(mc.loops),int); mc.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',(Y[vi][:,[0,2]]).ravel()); o=common.link(bpy.data.objects.new('coat',mc)); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=1
    hip=root.head.copy(); c0=np.array([hip.x,hip.y]); a=np.linspace(0,2*np.pi,360,endpoint=False); T=np.linspace(0,1,40); ph=rng.uniform(0,6); ca,sa=np.cos(a),np.sin(a)
    flute=np.array([(.004+.030*t)*np.sin(a*13+ph+1.2*np.sin(a*3+ph))+.012*t*np.sin(a*29+3*np.sin(a*2)) for t in T])
    def skirt(legs=None,Q=np.eye(4)):
        """an open skirt in flutes. It hangs from the hips and is pushed out where a leg is"""
        out=[]; push=np.zeros((40,360)); ways=[]
        for k,t in enumerate(T):
            r=.178+.105*t**.8; z=hip.z+.07-.62*t; B=np.c_[c0[0]+ca*r,c0[1]+sa*r*.80,np.full(360,z)]@Q[:3,:3].T+Q[:3,3]
            if legs is not None:
                zz=B[:,2].mean(); C_=B[:,:2].mean(0); V=B[:,:2]-C_; rr=np.linalg.norm(V,axis=1); d=V/rr[:,None]; need=np.zeros(360)
                for pts in legs:      # hip, knee, ankle of one leg: where it is at this height, and how thick
                    for p0,p1,t0,t1 in ((pts[0],pts[1],.092,.068),(pts[1],pts[2],.068,.050)):
                        if p1[2]-.02<=zz<=p0[2]: x=(p0[2]-zz)/(p0[2]-p1[2]); c=p0[:2]+(p1[:2]-p0[:2])*x-C_; rho=t0+(t1-t0)*min(1,x)+.018; j=d@c; h=rho**2-(c@c-j**2); need=np.maximum(need,np.where((h>0),j+np.sqrt(np.maximum(h,0)),0))
                x=np.maximum(0,need-rr); g=np.fft.irfft(np.fft.rfft(np.maximum(x,0))*np.exp(-(np.arange(181)/15.)**2/2),360); m=max(1e-6,g.max()); g=g*(x.max()/m if x.max()>0 else 0); push[k]=np.maximum(g,0)
            V=B[:,:2]-B[:,:2].mean(0); ways.append(V/np.linalg.norm(V,axis=1)[:,None]); out.append(B)
        if legs is not None:
            from scipy.ndimage import gaussian_filter1d as even_; push=np.maximum.accumulate(push*.9,0)*.5+push*.5; push=even_(push,3.,axis=0,mode='nearest')*1.08
        for k in range(40): out[k][:,:2]+=ways[k]*(push[k]+flute[k])[:,None]
        return np.array(out).transpose(1,0,2)
    ks=fabric.band_mesh('skirt',skirt(),.62,cm); ks=ks or bpy.data.objects['skirt']; sm=fabric.cotton('msash%d'%i,turb,dust=.5,crease=.6)
    for j in range(5):
        fo=fabric.folds(rng,360,24,3.,.007,.5); Q=np.zeros((360,24,3)); z0=hip.z+.055+.022*(j-2)*.9
        for k,x in enumerate(np.linspace(0,1,24)): rr=.186+(.014+fo[:,k])*np.sin(np.pi*x)**.5+.003*j; Q[:,k]=np.c_[c0[0]+ca*rr,c0[1]+sa*rr*.80,z0+.008*np.sin(a+j*2)-.030*np.cos(np.pi*x)]
        fabric.band_mesh('sash%d'%j,Q,.12,sm)
    new=[o for o in bpy.data.objects if o not in had and o not in (b,arm)]
    for o in new:
        k0=o.name.split('.')[0]; o['part']='skin' if o is q else 'coat' if o.data is mc else 'skirt' if k0=='skirt' else 'sash' if k0.startswith('sash') else 'head'
        for k in list(o.users_collection): k.objects.unlink(o)
        o.name='w%d_%s'%(i,o.name); col.objects.link(o)
    assert len(ks.data.vertices)==360*40,(len(ks.data.vertices),'skirt')
    # the loop
    S_,C_2,K_,H_,R_,G_=[],[],[],[],[],[]; inv=np.linalg.inv; old=[]; leg=[]
    for k in range(N+2):
        put((k-2)/N); leg.append([[np.array(P.head(x+S)) for x in ('upperleg01.','lowerleg01.','foot.')] for S in 'LR'])
        if k<2: continue
        X,K=body_now(); S_.append(X[stay]); C_2.append(coat_of(X,K)); RM=mat(root)@inv(RO); H_.append(mat(hd)@inv(M)); R_.append(RM); lag=[[ (x+y)/2 for x,y in zip(l0,l1)] for l0,l1 in zip(leg[k],leg[k-1])]; K_.append(skirt(lag,RM).reshape(-1,3)); G=mat(wr)@inv(WR); G_.append(G[:3,:3]@np.array(g)+G[:3,3])
    bpy.data.objects.remove(b); bpy.data.objects.remove(arm); print('MAN',i,who,'foot misses at most %.0f mm'%(max(MISS)*1000),'lowest point %.3f'%min(x[:,2].min() for x in S_),'verts',len(S_[0]),len(C_2[0]),flush=True); MISS.clear(); f4=lambda x: np.array(x,'f4')
    return col,{'skin%d'%i:f4(S_),'coat%d'%i:f4(C_2),'skirt%d'%i:f4(K_),'head%d'%i:f4(H_),'root%d'%i:f4(R_),'grip%d'%i:f4(G_)}
def make():
    common.reset(); A={}; cols=[]
    for i in range(len(ranks.KIND)): c,d=man(i); cols.append(c); A.update(d)
    bpy.data.libraries.write(BLEND,set(cols),fake_user=True,compress=True); np.savez(DATA,**A); print('written',round(os.path.getsize(BLEND)/1e6),'and',round(os.path.getsize(DATA)/1e6),'MB')
def clock(t):
    """seconds of marching at the film time t. Scene 7: from 0 in the middle of the shot; scene 10a, ten seconds later in the film: a little farther on, slower and calmer"""
    return t-29.9 if t<35 else AGAIN+(t-40.73)*CALM
NEARER,AGAIN,CALM=(float(os.environ.get(k,d)) for k,d in (('NEARER',.7),('AGAIN',2.1),('CALM',.72)))
WIDE=(.85,.92,1.)       # as in scene7.stand: the men a little slimmer
def paces(P0,SC,LOOK,seed=5):
    """pace and way for everybody, drawn again until nobody comes nearer than he may to another at any time of both scenes. P0: places, SC: sizes"""
    r=np.random.default_rng(seed); T=np.arange(-1.3,3.3,.1); got=[]; out=[]
    for p,sc in zip(P0,SC):
        for k in range(400):
            pace=r.uniform(.90,1.15); w=LOOK+math.radians(float(np.clip(r.normal(0,2.2),-5,5))); v=STEP*WIDE[1]*sc*pace; X=np.array(p)+np.outer(T*v,(math.cos(w),math.sin(w))); near=min((np.linalg.norm(X-q,axis=1).min() for q in got),default=9.)
            if near>.72 or k>250 and near>.60: break
        else: print('MARCH: no free way, nearest %.2f m'%near)
        got.append(X); out.append((pace,w,v))
    d=min((np.linalg.norm(a-b,axis=1).min() for i,a in enumerate(got) for b in got[:i]),default=9.); print('MARCH',len(got),'men, never nearer to each other than %.2f m'%d); return out,got
def army(t,s7):
    """scene7.stand with living men: same places (a little nearer), same dresses, sizes and spears; they turn their backs to us and march away"""
    if not os.path.exists(DATA): raise SystemExit('first: python walk.py')
    with bpy.data.libraries.load(BLEND) as (a,b): b.collections=sorted(x for x in a.collections if x.startswith('walk'))
    import gun; D=np.load(DATA); D={k:D[k] for k in D.files}; E,LOOK,EYE,DRESS=s7.E,s7.LOOK,s7.EYE,s7.DRESS; men_=list(b.collections); wood=gun.wood(); iron=gun.iron('speariron',.25,(.32,.32,.33)); sp=[ranks.spear(L,wood,iron) for L in (2.5,2.8,3.1,3.5)]; [bpy.data.objects.remove(o) for q in sp for o in q[2]]; air=s7.meadow.Air(s7.SUN,s7.CFG); cloth={c:s7.dye(c) for d in DRESS for c in d}; old=[]
    for c in men_:
        for o in c.objects: old+=[m for m in o.data.materials if m and m not in old and not m.name.startswith(('coat','msash','turbanc'))]
    air.veil(old+list(cloth.values())+[wood,iron]); parts=[]
    for i,c in enumerate(men_):
        Tu=[o for o in c.objects if o.type=='MESH' and any(m and m.name.startswith('turbanc') for m in o.data.materials)]; P=np.concatenate([np.array([o.matrix_basis@Vector(q) for q in o.bound_box]) for o in Tu]); lo,hi=P.min(0),P.max(0); parts.append(([o for o in c.objects if o['part']!='head'],s7.wound(i),Matrix.Translation(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2+.010,lo[2]+.038))))
    for o in [o for c in men_ for o in c.objects if o['part']=='head']:      # beards, lashes, eyes: nobody sees them from behind, and they fill the memory
        d=o.data; bpy.data.objects.remove(o); d.users or bpy.data.batch_remove([d])
    now=clock(t); r=np.random.default_rng(int(E('SEED',31))); r2=np.random.default_rng(909); at=lambda d,a: (EYE[0]+d*math.cos(LOOK+a),EYE[1]+d*math.sin(LOOK+a)); got=[]; last=-1; who=[]; poles=[]
    for lo,hi,n in ((7.6,9.5,5),(10.5,14.,10),(15.,21.,16),(22.,32.,26)):      # the draws of scene7.stand in the same order: the same men at the same places
        for _ in range(4000):
            if n==0: break
            d=r.uniform(lo,hi); a=math.radians(r.uniform(-45,40)); x,y=at(d,a)
            if min([abs(a-b)*min(d,e) for e,b in got if abs(e-d)<4.5],default=9)<(.62 if r.random()<.35 else .95): continue
            got.append((d,a)); n-=1; k=int(r.integers(0,18)); k=(k+7)%18 if k//3==last//3 else k; last=k; r.uniform(-58,58); who.append(dict(p=(x,y),sc=r.uniform(.92,1.08),li=int(r.integers(0,4)),tilt=r.normal(0,.075,2),ph=r.uniform(0,6.28),k=k))
    for i in range(170): a=math.radians(r.uniform(-47,47)); d=r.uniform(20,48); poles.append(dict(p=at(d,a),sc=r.uniform(.95,1.1),li=int(r.integers(0,4)),tilt=r.normal(0,.075,2),ph=r.uniform(0,6.28),k=None))
    back=-NEARER*np.array([math.cos(LOOK),math.sin(LOOK)]); ways,_=paces([np.array(m['p'])+back for m in who],[m['sc'] for m in who],LOOK); sc_=bpy.context.scene.collection
    def spear(m,Mx,g,u):
        w=2*math.pi; T=Mx@Matrix.Translation(Vector(g))@Matrix.Rotation(m['tilt'][0]+.016*math.sin(w*u+m['ph'])+.008*math.sin(now*1.5+m['ph']),4,'Y')@Matrix.Rotation(m['tilt'][1]+.020*math.sin(2*w*u+.6*math.sin(m['ph']))+.010*math.sin(now*1.9+3*m['ph']),4,'X')@Matrix.Translation((0,0,-ranks.GRIPZ+.02))
        for d in sp[m['li']][:2]: q=common.link(bpy.data.objects.new('spear',d)); q.matrix_world=T
    for m,(pace,w,v) in zip(who,ways):
        u=r2.uniform(0,1)+pace*now; x=(u%1.)*N; k0=int(x)%N; k1=(k0+1)%N; f=x-int(x); mix=lambda key: (1-f)*D[key][k0]+f*D[key][k1]; i=m['k']//3; h=m['k']%3; dr=DRESS[(i+2*h+(h==2))%6]; p=np.array(m['p'])+back+v*now*np.array([math.cos(w),math.sin(w)])
        B=Matrix.Translation((*p,0.))@Matrix.Rotation(w+math.pi/2,4,'Z')@Matrix.Scale(m['sc'],4)@Matrix.Diagonal((*WIDE,1.)); HD=Matrix(mix('head%d'%i).tolist()); RT=Matrix(mix('root%d'%i).tolist()); objs,W,pl=parts[i]
        for o in objs:
            q=o.copy(); sc_.objects.link(q); part=o['part']
            if part=='coat' and math.hypot(p[0]-EYE[0],p[1]-EYE[1])>13.: q.modifiers.clear()
            if part in ('skin','coat','skirt'): q.data=o.data.copy(); q.data.vertices.foreach_set('co',mix(part+str(i)).astype('f4').ravel()); q.data.update(); q.matrix_world=B
            else: q.matrix_world=B@(HD if part=='head' else RT)@o.matrix_basis
            for g in q.material_slots:
                nm=g.material.name if g.material else ''; c=dr[0] if nm.startswith('coat') else dr[2] if nm.startswith('msash') else None
                if c: g.link='OBJECT'; g.material=cloth[c]
        q=bpy.data.objects.new('wound',W); sc_.objects.link(q); q.matrix_world=B@HD@pl; q.material_slots[0].link='OBJECT'; q.material_slots[0].material=cloth[dr[1]]
        spear(m,Matrix.Translation((*p,0.))@Matrix.Rotation(w+math.pi/2,4,'Z')@Matrix.Scale(m['sc'],4)@Matrix.Diagonal((*WIDE,1.)),mix('grip%d'%i),u)
    g0=D['grip0'].mean(0)
    for m in poles:      # the thin wood of spears farther back: nobody is seen under them, but they go and rise and sink as the others do
        pace=r2.uniform(.90,1.15); w=LOOK+math.radians(r2.normal(0,2.2)); u=r2.uniform(0,1)+pace*now; v=STEP*WIDE[1]*m['sc']*pace; p=np.array(m['p'])+back+v*now*np.array([math.cos(w),math.sin(w)]); spear(m,Matrix.Translation((*p,-.019*math.cos(4*math.pi*(u-.05))))@Matrix.Rotation(w+math.pi/2,4,'Z')@Matrix.Scale(m['sc'],4),g0,u)
if __name__=='__main__': make()
