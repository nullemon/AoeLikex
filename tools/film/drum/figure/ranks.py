"""The rows of spearmen close behind the drummer in scene 7.   python ranks.py  (once, about two minutes) -> ranks.blend in HERO_TMP: six different men, each with coat, skirt, beard, turban, right hand closed round the spear.
place(t) puts about ninety of them behind him; no flags."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import common, mh, men, skin, body, hair, fabric, grip, pose
FILE=os.path.join(common.TMP,'ranks.blend')
KIND=[('gunner',(.060,.085,.150),(.34,.21,.075),0),('scarred',(.115,.120,.130),(.050,.075,.135),1),('youth',(.30,.28,.235),(.115,.120,.130),2),('elder',(.050,.062,.090),(.40,.375,.31),3),('commander',(.150,.150,.145),(.24,.225,.19),4),('scarred',(.080,.105,.125),(.085,.10,.15),5)]
GRIPZ=1.18
def folds(P,rng,a,sc): 
    f=np.zeros(len(P))
    for i in range(9): k=rng.normal(0,1,3); k/=np.linalg.norm(k); w=rng.uniform(.5,1.6)*sc; f+=np.sin(P@k*w+rng.uniform(0,6)+1.7*np.sin(P@rng.normal(0,1,3)*sc*.35))/9**.5
    return a*f
def man(i):
    who,coat,turb,seed=KIND[i]; C=men.MEN[who]; rng=np.random.default_rng(50+i); col=bpy.data.collections.new('man%d'%i); had=set(bpy.data.objects); v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**{**C['skin'],'name':'skin%d'%i})); arm,W=body.armature(v); body.bind(b,arm,W); P=pose.Poser(arm); S='R'
    P.axis('spine02',(0,0,1),float(rng.uniform(-6,6))); P.axis('neck02',(1,0,0),4); P.axis('head',(0,0,1),float(rng.uniform(-9,9))); sh=P.head('upperarm01.R'); g=Vector((sh.x-.11,sh.y-.30,GRIPZ)); m=grip.fist(P,'R',g,(0,0,1),(.9,.35,0),(-3,2.5,-3.5)); h=P.head('upperarm01.L'); P.limb('upperarm01.L','lowerarm01.L','wrist.L',(h.x+.10,h.y-.02,h.z-.50),(2,2.5,.2)); print(who,'reach',round(m[3]*1000),'mm')
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('m%d_skin'%i,me)); hd=arm.pose.bones['head']; M=np.array(hd.matrix@hd.bone.matrix_local.inverted()); J={k:v[mh.group('joint-'+k)].mean(0) for k in ('neck','l-hand','l-elbow','spine-4','l-knee')}; hip=arm.pose.bones['spine05'].head.copy(); bpy.data.objects.remove(b); bpy.data.objects.remove(arm); b=q; D=hair.dense(b); at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]; em=skin.eye_material(C.get('iris',(.03,.012,.005)),white=.62)
    for k in 'lr': c=at(L[k+'eye']); skin.make_eye('m%d_eye%s'%(i,k),c,L[k+'eyeR'],np.array([float(rng.uniform(-.3,.3)),-3,1.6])-c,em)
    hc=dict(C['hair']); hc['beard']=hc.get('beard') and {**hc['beard'],'n':7000}; hair.face_hair(D,L,M,hc); tm=fabric.cotton('turbanc%d'%i,turb,dust=.3,crease=.3); fabric.turban(D[2],L,M,{**C.get('turban',{}),'seed':60+7*i},tm); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.split('.')[0]=='fan']
    # coat: the skin of trunk and arms once more, farther out, in folds; below the sash an open skirt in flutes
    n=len(b.data.vertices); X=np.zeros(n*3); b.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); N=np.zeros(n*3); b.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); R=np.zeros(n*3); b.data.attributes['rest'].data.foreach_get('vector',R); R=R.reshape(-1,3); ax=np.abs(R[:,0]); w=J['l-hand']; e=J['l-elbow']; u=(w-e)/np.linalg.norm(w-e); al=(np.c_[ax,R[:,1:]]-e)@u; nz=J['neck'][2]; hz=J['spine-4'][2]
    on=(R[:,2]<nz+.012)&((ax<.24)&(R[:,2]>hz-.12)|(ax>=.17)&(al<np.linalg.norm(w-e)-.012)&(R[:,2]>hz-.30)); ok=[f for f in b.data.polygons if all(on[k] for k in f.vertices)]; use=sorted({k for f in ok for k in f.vertices}); ix={k:j for j,k in enumerate(use)}; off=.022+.016*np.clip((ax-.2)/.1,0,1)*np.clip(1-np.abs(al-.05)/.25,0,1)-.012*np.clip((al-.12)/.10,0,1)
    # the cloth hangs from chest and shoulders and does not follow every muscle: the shape under it is made even first
    E=np.array([(ix[x],ix[y]) for f in ok for x,y in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]])]); E=np.r_[E,E[:,::-1]]; dg_=np.bincount(E[:,0],minlength=len(use))[:,None]; XS=X[use].copy(); NS=N[use].copy(); tr=((ax<.21)[use])[:,None]
    def even(A,k): 
        for _ in range(k): m_=np.stack([np.bincount(E[:,0],A[E[:,1],c],minlength=len(use)) for c in range(3)],1)/dg_; A=A+(m_-A)*(.6*tr+.12*(~tr))
        return A
    XS=even(XS,120); NS=even(NS,60); NS/=np.linalg.norm(NS,axis=1)[:,None]; RU=R[use]; Y=XS+NS*(off[use]+.010*tr[:,0]+folds(RU*[1.5,1.5,.45],rng,.0075,46)+folds(RU*[1,1,.8],rng,.0028,110))[:,None]; Y=Y+N[use]*np.maximum(0,.013-((Y-X[use])*N[use]).sum(1))[:,None]
    FF=[[ix[k] for k in f.vertices] for f in ok]; import bmesh; bm=bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[k] for k in np.where((ax<.25)&(R[:,2]<hz-.02)&(R[:,2]>.42)|on&(R[:,2]<nz-.045)&((ax<.17)|(al<np.linalg.norm(w-e)-.05)))[0]],context='VERTS'); bm.to_mesh(b.data); bm.free()
    cm=fabric.cotton('coat%d'%i,coat,dust=.55,crease=.7); me=bpy.data.meshes.new('m%d_coat'%i); me.from_pydata(Y.tolist(),[],FF); uv=me.uv_layers.new(name='UVMap'); me.shade_smooth(); me.materials.append(cm); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',(Y[vi][:,[0,2]]*1.).ravel()); o=common.link(bpy.data.objects.new('m%d_coat'%i,me)); s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=1
    c0=np.array([hip.x,hip.y]); a=np.linspace(0,2*np.pi,360,endpoint=False); rows=[]; ph=rng.uniform(0,6)
    for t in np.linspace(0,1,40): r=.178+.105*t**.8; f=(.004+.030*t)*np.sin(a*13+ph+1.2*np.sin(a*3+ph))+.012*t*np.sin(a*29+3*np.sin(a*2)); rows.append(np.c_[c0[0]+np.cos(a)*(r+f),c0[1]+np.sin(a)*(r*.80+f),np.full(360,hip.z+.07-.62*t)])
    fabric.band_mesh('m%d_skirt'%i,np.array(rows).transpose(1,0,2),.62,cm); sm=fabric.cotton('msash%d'%i,turb,dust=.5,crease=.6); rows=[]
    for j in range(5):
        fo=fabric.folds(rng,360,24,3.,.007,.5); Q=np.zeros((360,24,3)); z0=hip.z+.055+.022*(j-2)*.9
        for k,x in enumerate(np.linspace(0,1,24)): rr=.186+(.014+fo[:,k])*np.sin(np.pi*x)**.5+.003*j; Q[:,k]=np.c_[c0[0]+np.cos(a)*rr,c0[1]+np.sin(a)*rr*.80,z0+.008*np.sin(a+j*2)-.030*np.cos(np.pi*x)]
        fabric.band_mesh('m%d_sash%d'%(i,j),Q,.12,sm)
    new=[o for o in bpy.data.objects if o not in had]
    for o in new:
        for k in list(o.users_collection): k.objects.unlink(o)
        o.name='m%d_%s'%(i,o.name); col.objects.link(o)
    col['grip']=[float(x) for x in g]; return col
def make():
    common.reset(); cols=[man(i) for i in range(len(KIND))]; bpy.data.libraries.write(FILE,set(cols),fake_user=True,compress=True); print('written',FILE,round(os.path.getsize(FILE)/1e6),'MB')
def spear(L,wood,iron):
    import gun
    r=lambda z,q,k=14,f=1.: np.c_[np.cos(np.linspace(0,2*np.pi,k,endpoint=False))*q,np.sin(np.linspace(0,2*np.pi,k,endpoint=False))*q*f,np.full(k,z)]
    a=gun.loft('shaft',[r(0,.013),r(1.2,.0145),r(L,.0115)],wood); b=gun.loft('blade',[r(L-.10,.0145),r(L-.02,.0165),r(L,.0125),r(L+.03,.016,14,.6),r(L+.075,.031,14,.24),r(L+.13,.029,14,.20),r(L+.22,.017,14,.20),r(L+.31,.0006,14,.3)],iron); return a.data,b.data,[a,b]
def place(t):
    """rows from 2.9 m behind him to 16 m; he himself stands free, the first row leaves a gap behind his back"""
    if not os.path.exists(FILE): raise SystemExit('first: python ranks.py')
    have=[c for c in bpy.data.collections if c.name.startswith('man')]
    with bpy.data.libraries.load(FILE) as (a,b): b.collections=sorted(x for x in a.collections if x.startswith('man'))
    cols=list(b.collections); import gun; wood=gun.wood(); iron=gun.iron('speariron',.25,(.32,.32,.33)); sp=[spear(L,wood,iron) for L in (2.55,2.75,2.95)]; [bpy.data.objects.remove(o) for s in sp for o in s[2]]; r=np.random.default_rng(77); last=-1
    for j,y in enumerate((2.9,3.9,5.0,6.3,7.8,9.6,11.8,14.5)):
        half=1.05*(y+1.6)*.80; x=-half+r.uniform(0,.4)
        while x<half:
            k=int(r.integers(0,len(cols))); k=(k+1)%len(cols) if k==last else k; last=k; X=x+r.uniform(-.07,.07); Y=y+r.uniform(-.16,.16); yaw=math.radians(r.uniform(-9,9)); sc=r.uniform(.965,1.035); ph=r.uniform(0,6.28); sway=.006*math.sin(t*1.5+ph); lean=.010*math.sin(t*1.1+ph*2); li=int(r.integers(0,3)); tilt=r.normal(0,.030,2); x+=r.uniform(.60,.78)+.02*j
            if j==0 and abs(X)<.30: continue
            Mx=Matrix.Translation((X,Y,0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(sway,4,'Y')@Matrix.Rotation(lean,4,'X')@Matrix.Scale(sc,4); o=common.link(bpy.data.objects.new('stand',None)); o.instance_type='COLLECTION'; o.instance_collection=cols[k]; o.matrix_world=Mx
            g=Vector(cols[k]['grip'][:]); T=Mx@Matrix.Translation(g)@Matrix.Rotation(tilt[0]+.5*sway,4,'Y')@Matrix.Rotation(tilt[1],4,'X')@Matrix.Translation((0,0,-GRIPZ+.02))@Matrix.Rotation(r.uniform(0,3),4,'Z')
            for d in sp[li][:2]: q=common.link(bpy.data.objects.new('spear',d)); q.matrix_world=T
if __name__=='__main__': make()
