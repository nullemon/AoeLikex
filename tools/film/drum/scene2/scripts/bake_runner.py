"""bake2.py man out : a running man of scene 9r (commit 71b13388) as plain moving points, one set for each picture, standing at 0,0 and running towards +y; materials stay those of act_r_<man>.blend"""
import sys,os; OUT=os.path.abspath(sys.argv[2]); D='C:/Users/Admin/AgeOfIndiaWork/order30/src_9r/tools/film/drum'; sys.path.insert(0,D); os.chdir(D)
import scene9r as R, scene9m as M, scene9 as S, numpy as np, bpy, common, actor, people, time, math, move, seat
from mathutils import Matrix
t0=time.time(); n=sys.argv[1]; common.reset(); actor.LONG=(*actor.LONG,*('r_'+k for k in R.RUN)); L=R.men_(); s=L[n]; people.MEN['r_'+n]=people.MEN[n]; c=bpy.data.collections.new('man'); bpy.context.scene.collection.children.link(c)
a,b=(R.F0 if n[0]!='E' else R.G0),956; a=int(os.environ.get('FROM',a)); b=int(os.environ.get('TO',b))
A=actor.Actor('r_'+n,s.mimic,lambda t: s.look(t),far=1,col=c); A.shift=np.zeros(3); O,Wp=S.props(s,None); E0=[(o,np.array(o.matrix_basis),s.shield_at) for o in O]+[(o,np.array(o.matrix_basis),s.spear) for o in Wp]
q_=seat.Seat(A); A._full={o_[1]:M.full(A,*o_) for o_ in A.cl if o_[0].name.split('.')[0]=='fin_trousers'}; c0=actor.Actor.cloth
def dressed(s_,j,i,q):
    Y=c0(s_,j,i,q); f=s_._full.get(j)
    if f is None: return Y
    g=move.mixed((s_.z['root'][i],s_.z['q'][i]),(s_.z['root'][i+1],s_.z['q'][i+1]),q); m_=s_.rig.matrices(g[0]+s_.shift,g[1]); return q_.tubes(f(np.asarray(Y,float),*m_),*m_).astype('f')
actor.Actor.cloth=dressed
SKIP=('eye_l1','eye_r1','lash','nape','down','cs_','ss_','hs','fs','tassel','browg','browm','ember'); CELL=dict(fin_coat=.012,fin_skirt=.013,fin_trousers=.014,sash=.014,wind=.012,crown=.014,tail=.010,skin=.0055,shield=.0035,rim=.004,boss=.004,Sphere=.003,shoe=.008,sole=.010,pole=.008,collar=.009,hem=.011,eye=.003)
def cell(nm): return next((v for k,v in CELL.items() if nm.startswith(k)),.009)
obs=[o for o in bpy.data.objects if o.type in('MESH','CURVES') and not o.hide_render and not o.name.startswith(SKIP)]
for o in obs:
    for m in o.modifiers: m.show_viewport=m.show_render=False if m.type in('SUBSURF','SOLIDIFY') else m.show_render
def place(f):
    u=f/24; A.put(u,0.); q_.put(u,0.)
    for o,m,g in E0: o.matrix_basis=Matrix((g(u)@m).tolist())
    bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
def points(o,dg):
    if o.type=='CURVES': me=o.data; X=np.zeros(len(me.points)*3,'f'); me.attributes['position'].data.foreach_get('vector',X); return X.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
    e=o.evaluated_get(dg); me=e.to_mesh(); X=np.zeros(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',X); Mw=np.array(e.matrix_world); e.to_mesh_clear(); return X.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]
dg=place(a+12); K=[]; F4=[];UV=[];MI=[]; mats=[]; AT={k:[] for k in ('rest','polar','mask','lines','eyeco')}; off=0; w0=s.walk.path((a+12)/24)
for o in obs:
    X=points(o,dg); nm=o.name; m=o.data.materials[0].name if o.data.materials and o.data.materials[0] else 'none'
    if m not in mats: mats.append(m)
    if o.type=='CURVES':      # a beard: one hair in some, as a flat blade
        cu=o.data.curves; st=np.array([q.first_point_index for q in cu]); ln=np.array([q.points_length for q in cu]); st,ln=st[::max(1,len(st)//420)],ln[::max(1,len(ln)//420)]; idx=np.stack([st+np.round((ln-1)*k).astype(int) for k in (0,.35,.7,1.)],1); K.append(('hair',idx)); m_=len(idx); g=np.arange(m_)[:,None,None]*8+np.array([[2*k,2*k+1,2*k+3,2*k+2] for k in range(3)])[None]; F=g.reshape(-1,4); F4.append(F+off); UV.append(np.zeros((len(F),4,2),'f')); MI.append(np.full(len(F),mats.index(m))); nv=m_*8
        for k in AT: AT[k].append(np.zeros((nv,3),'f'))
        off+=nv; continue
    me=o.data; h=cell(nm); body=nm.startswith('skin'); c_=np.full(len(X),h)
    R0=X
    if body:      # fine only in the face
        z=np.zeros(len(X)*3,'f'); me.attributes['rest'].data.foreach_get('vector',z); z=z.reshape(-1,3); c_=np.where(z[:,2]>z[:,2].max()-.30,.0055,.013)
    key=np.c_[np.floor(R0/c_[:,None]),c_*1e4].astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); nv=inv.max()+1; cnt=np.bincount(inv,minlength=nv); K.append(('mesh',inv,cnt))
    nl=len(me.loops); lv=np.zeros(nl,'i4'); me.loops.foreach_get('vertex_index',lv); uv=np.zeros(nl*2,'f'); (me.uv_layers.active.data.foreach_get('uv',uv) if me.uv_layers.active else None); uv=uv.reshape(-1,2); ls=np.zeros(len(me.polygons),'i4'); lt=ls.copy(); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt); out=[];ou=[]
    for k in (3,4):
        i=ls[lt==k][:,None]+np.arange(k); f=inv[lv[i]]; u=uv[i]
        if k==3: f=np.c_[f,f[:,2:]]; u=np.concatenate([u,u[:,2:]],1)
        out.append(f);ou.append(u)
    f=np.concatenate(out); u=np.concatenate(ou); d=np.array([len(set(q))>=3 for q in f.tolist()]) if len(f) else np.zeros(0,bool); f,u=f[d],u[d]; _,i=np.unique(np.sort(f,1),axis=0,return_index=True); f,u=f[i],u[i]; F4.append(f+off);UV.append(u.astype('f'));MI.append(np.full(len(f),mats.index(m)))
    for k in AT:
        at=me.attributes.get(k); v=np.zeros((len(X),3),'f')
        if at and at.domain=='POINT':
            if at.data_type=='FLOAT_VECTOR': z=np.zeros(len(X)*3,'f'); at.data.foreach_get('vector',z); v=z.reshape(-1,3)
            else: z=np.zeros(len(X)*4,'f'); at.data.foreach_get('color',z); v=z.reshape(-1,4)[:,:3]
        AT[k].append(np.stack([np.bincount(inv,v[:,j],nv) for j in range(3)],1)/cnt[:,None])
    off+=nv
print(n,'points',off,'faces',sum(map(len,F4)),'materials',mats,round(time.time()-t0),'s',flush=True)
P=np.array([s.walk.path(f/24) for f in range(a,b+1)]); d=P[-1]-P[0]; d/=np.linalg.norm(d); Rz=np.array([[d[1],-d[0],0],[d[0],d[1],0],[0,0,1.]])      # his way becomes +y
V=[]
for j,f in enumerate(range(a,b+1)):
    dg=place(f); Y=[]
    for o,k in zip(obs,K):
        X=points(o,dg)-np.r_[P[j],0]
        if k[0]=='hair': p=X[k[1]]; hd=p[:,0].mean(0); t_=p[:,3]-p[:,0]; w=np.cross(t_,(p[:,0]-hd)); w=w/np.maximum(np.linalg.norm(w,axis=1),1e-6)[:,None]; r=np.array([.0026,.0030,.0024,.0006]); Y.append(np.stack([p-w[:,None]*r[None,:,None],p+w[:,None]*r[None,:,None]],2).reshape(-1,3))
        else: Y.append(np.stack([np.bincount(k[1],X[:,i],len(k[2])) for i in range(3)],1)/k[2][:,None])
    V.append(np.round(np.concatenate(Y)@Rz.T*8000).clip(-32767,32767).astype(np.int16))
    if j%20==0: print('picture',f,round(time.time()-t0),'s',flush=True)
np.savez(OUT,V=np.array(V),F=np.concatenate(F4).astype('i4'),UV=np.concatenate(UV),MI=np.concatenate(MI).astype('i2'),mats=np.array(mats),path=(P-P[0])@Rz[:2,:2].T,a=a,**{k:np.concatenate(v).astype('f4') for k,v in AT.items()}); print('written',OUT,os.path.getsize(OUT)//1000000,'MB',round(time.time()-t0),'s')
