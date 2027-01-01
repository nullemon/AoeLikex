"""Dresses a man and lets his clothes fall and fly over the whole scene, once. Result in HERO_TMP: act_<name>.blend (what he wears, materials) and act_<name>.npz (where every point of it is in every picture).
cast(name,man,motion,t0,t1): motion(t) -> move.Poser; t in seconds of the film. Before t0 he stands, then goes into the first pose.
The cutting, sewing and hair are those of scene 2 (stage1/stage2 in scene2/scripts); new is that the cloth is moved through all pictures and that belt, sash, seams, turban and shoes go with it."""
import base, bpy, json, math, os, sys, time, runpy, struct, numpy as np
from mathutils import Matrix
import mh, body, cloth, common, men, pose, move
FPS=24; HOLDS=(.05,.34,.90)      # how firmly trunk, sleeve, shoulder of the coat keep to the body
WARM,HOLD,GO=14,12,18      # pictures: from the cut of the cloth to standing, standing still, into the first pose
def stand(P):
    """as he is dressed: arms down, a little out and bent"""
    for S,s in (('L',1),('R',-1)): P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,(s*.33,-.15,1.02 if P.head('upperarm01.L').z>1.45 else .98),(s*.95,.55,1.15))
    return P
def pc2(path,X): 
    with open(path,'wb') as f: f.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,X.shape[1],1.,1.,len(X))); f.write(X.astype('<f4').tobytes())
def follow(o,X,path):
    pc2(path,X); m=o.modifiers.new('way','MESH_CACHE'); m.cache_format='PC2'; m.filepath=path; m.frame_start=1; m.interpolation='NONE'; m.forward_axis='POS_Y'; m.up_axis='POS_Z'; o.modifiers.move(len(o.modifiers)-1,0)
def groups(o,rig):
    """weights of a garment out of its vertex groups"""
    W={g.name:[] for g in o.vertex_groups if g.name in rig.i}; nm={g.index:g.name for g in o.vertex_groups if g.name in rig.i}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in nm and g.weight>0: W[nm[g.group]].append((v.index,g.weight))
    return rig.weights({k:w for k,w in W.items() if w},len(o.data.vertices))
def frames(rig,motion,t0,t1):
    a=stand(move.Poser(rig)).local(); r=(np.zeros(3),np.tile([1.,0,0,0],(len(rig.names),1))); M=[motion(t0+i/FPS).local() for i in range(round((t1-t0)*FPS)+1)]; root=M[0][0]*[1,1,0]; y=M[0][1][0].copy(); y[1:3]=0; y/=np.linalg.norm(y)
    def seat(p):      # standing where the scene will begin
        q=p[1].copy(); q[0]=move.qmul(y,q[0]); H=rig.H[0]; return (root+p[0],q)
    r,a=seat(r),seat(a); O=[move.mixed(r,a,move.ease(i/(WARM-1))) for i in range(WARM)]+[a]*HOLD+[move.mixed(a,M[0],move.ease((i+1)/(GO+1))) for i in range(GO)]; return O+M,len(O)
def quick(o): o.data.update()
def coords(o,dg): e=o.evaluated_get(dg); m=e.to_mesh(); a=np.zeros(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',a); e.to_mesh_clear(); return a.reshape(-1,3)
def turns(A,X,nb):
    """for every point the turn of its neighbourhood from A to X"""
    a=A[nb]-A[nb].mean(1,keepdims=True); x=X[nb]-X[nb].mean(1,keepdims=True); U,_,V=np.linalg.svd(np.einsum('nki,nkj->nij',a,x)); d=np.sign(np.linalg.det(np.einsum('nij,njk->nik',U,V))); V[:,2]*=d[:,None]; return np.einsum('nij,njk->nik',U,V).transpose(0,2,1)
HEAD=('eye','beard','moust','stub','brow','lash','nape','down','wind','crown','sweat','drop','cornea','iris'); RIGID=('pouch','flap','buckle','tongue','Sphere','knot'); FINE=('cs_','ss_','hs','fs','baldric_','belt_')
BRIDGE=()
def cast(name,C,motion,t0,t1,near=True,quality=None):
    st=time.time(); T=common.TMP; men.MEN[name]=C=dict(C,stance='stand'); common.reset(); sc=bpy.context.scene; v=mh.shape(**C['shape']); b,L=body.make(v,common.plain('clay',(.45,.3,.22))); arm,W=body.armature(v); body.bind(b,arm,W); rig=move.Rig(v); F,first=frames(rig,motion,t0,t1); N=len(F); REF=WARM+HOLD-1; GT=[rig.matrices(*p) for p in F]
    skin=lambda V,ix=None,w=None: np.stack([rig.skin(V,g,t,ix,w) for g,t in GT]).astype('f')
    cf=dict(C.get('coat',{})); tc=dict(C.get('trousers',{}))
    if not near: cf['fine']=1
    top,zw=cloth.coat_top(v,arm,W,cf); sk=cloth.skirt(v,arm,zw,{**({} if near else dict(n=240)),**C.get('skirt',{})}); tr=cloth.trousers(v,arm,W,tc); lc=cloth.legs(v,arm,W,.034); lc.hide_render=True
    for o,k in ((b,'b'),(top,'c'),(sk,'s'),(tr,'t'),(lc,'l')):
        ix,w=(rig.idx[:13380],rig.w[:13380]) if o is b else groups(o,rig); X=skin(cloth.coords(o),ix,w); [o.modifiers.remove(m) for m in list(o.modifiers) if m.type=='ARMATURE']; follow(o,X,T+f'{name}_{k}.pc2'); 
        if o is b: BX=X
        if o is sk: SX=X
    sc.frame_start=1; sc.frame_end=N; sc.frame_set(1); b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6; lc.modifiers.new('hit','COLLISION'); lc.collision.thickness_outer=.003; cb=bpy.data.collections.new('hb'); cb.objects.link(b); cl=bpy.data.collections.new('hl'); cl.objects.link(lc)
    stuff={**dict(quality=quality or (7 if near else 6)),**C.get('stuff',{})}; G=[(top,cb),(tr,cb)]
    for o,c in G: m=cloth.cloth_mod(o,rest=None if o is sk else 'rest',**{'self':o is sk,**stuff,**(dict(air=C.get('air',.45),mass=C.get('skirtmass',.42),bend=.12) if o is sk else {})}); m.point_cache.frame_start=1; m.point_cache.frame_end=N; m.collision_settings.collection=c
    # the coat is held a little by the body everywhere, most at the shoulders: no sleeve can slip off, the folds stay free
    g=top.vertex_groups['pin']; sv=np.zeros(len(top.data.vertices),'f'); top.data.attributes['s'].data.foreach_get('value',sv); cw=cloth.coords(top); xs=abs(cloth.J(v,'l-shoulder')[0]); zs=cloth.J(v,'l-shoulder')[2]; near_=np.exp(-(((np.abs(cw[:,0])-xs)/.075)**2+((cw[:,2]-zs-.02)/.085)**2)); hw=HOLDS[0]*(sv<0)+HOLDS[1]*(sv>=0); hw=hw+(HOLDS[2]-hw)*near_
    for k_ in range(len(cw)):
        try: old=g.weight(k_)
        except RuntimeError: old=0.
        if hw[k_]>old: g.add([k_],float(hw[k_]),'REPLACE')
    print(name,'pictures',N,'points',[len(o.data.vertices) for o,_ in G],round(time.time()-st),'s',flush=True); out=[[],[]]
    import skirt; J=lambda bn: np.array([move.qmat(g[rig.i[bn]])@rig.H[rig.i[bn]]+t[rig.i[bn]] for g,t in GT]); LG=[]
    for S_ in 'LR': hp,kn,ft=J('upperleg01.'+S_),J('lowerleg01.'+S_),J('foot.'+S_); LG+=[(hp,kn,.112,.076),(kn,ft,.074,.058)]
    if name in BRIDGE:      # long strides: the front of the skirt must not sag between the legs, where the next knee would catch it from behind
        (h1,k1,*_),(h2,k2,*_)=LG[0],LG[2]; LG=[(k1,k2,.070,.070),((h1+k1)/2,(h2+k2)/2,.090,.090),(k1*.75+h1*.25,k2*.75+h2*.25,.078,.078)]+LG
    KS=skirt.solve(SX,240 if not near else 360,LG,mass=C.get('skirtmass',.42),front=name in BRIDGE); print(' skirt',round(time.time()-st),'s',flush=True)
    if os.environ.get('SKIRT'): np.savez(T+'skirt.npz',s=KS,b=BX,Fs=np.array([list(p.vertices) for p in sk.data.polygons])); return
    if os.environ.get('TRY'): N=int(os.environ['TRY'])
    for f in range(1,N+1):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); [out[i].append(coords(o,dg)) for i,(o,_) in enumerate(G)]
        if f%20==0: print(' picture',f,round(time.time()-st),'s',flush=True)
    # what the collisions leave ragged is made calm: a little everywhere, more round the shoulders
    from scipy.sparse import csr_matrix, diags
    e=np.array([x_.vertices[:] for x_ in top.data.edges]); e=np.r_[e,e[:,::-1]]; Ad=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(cw),)*2); Ad=diags(1/np.maximum(Ad.sum(1).A1,1))@Ad; edge_=np.ones(len(cw)); edge_[cloth.boundary(top)]=0
    for a in out[0]:
        for it in range(8): lam=(np.where(it<3,.35,0)+.5*np.clip(near_*1.5,0,1)*(it>=3))*edge_; a+=((Ad@a-a)*lam[:,None]).astype('f')
    X3=[np.stack(a) for a in out]+[KS]
    if os.environ.get('TRY'): np.savez(T+'try.npz',c=X3[0][N-1],s=X3[2][N-1],t=X3[1][N-1],b=BX[N-1],Fc=np.array([list(p.vertices) for p in top.data.polygons]),Fs=np.array([list(p.vertices) for p in sk.data.polygons]),Ft=np.array([list(p.vertices) for p in tr.data.polygons])); return
    # he stands still in picture REF: here he is dressed, in his own place and turned back to the front
    g0=rig.matrices(*F[REF]); a=stand(move.Poser(rig)); R0,t0_=move.qmat(g0[0][0]),g0[1][0]; R1,t1_=move.qmat(a.G[0]),a.t[0]; R=R1@R0.T; back=lambda X:(X-t0_)@R.T+t1_; ref=[back(x[REF].astype(float)) for x in X3]
    for o,nm,x in ((b,'body',None),(top,'coat',ref[0]),(sk,'skirt',ref[2]),(tr,'trousers',ref[1])):
        me=o.data.copy(); me.name='fin_'+nm; q=bpy.data.objects.new('fin_'+nm,me); 
        if me.shape_keys: q.shape_key_clear()
        common.link(q)
        if x is not None: cloth.put(q,x); r=np.zeros(len(me.vertices)*3,'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co',r); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',r)
        for g in list(q.vertex_groups): q.vertex_groups.remove(g)
    for o in (top,sk,tr,lc): bpy.data.objects.remove(o)
    for m in list(b.modifiers): b.modifiers.remove(m)
    m=b.modifiers.new('rig','ARMATURE'); m.object=arm; m.use_deform_preserve_volume=True; P=stand(pose.Poser(arm)); pose.up(); hd=arm.pose.bones['head']; e=(np.array(L['leye'])+np.array(L['reye']))/2; far=np.array(hd.matrix@hd.bone.matrix_local.inverted()@__import__('mathutils').Vector(e))+[0,-5,0]
    sc['info']=json.dumps(dict(G=dict(x=0,z=float(e[2]),yb=0,gaze=far.tolist()),zw=float(zw),who=name,head=[list(r) for r in hd.matrix@hd.bone.matrix_local.inverted()],L={k:(x.tolist() if hasattr(x,'tolist') else float(x)) for k,x in L.items()})); sc['bones']=json.dumps({p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}); Mh=np.array(hd.matrix@hd.bone.matrix_local.inverted())
    for f in ('b','c','s','t','l'): os.remove(T+f'{name}_{f}.pc2')
    bpy.ops.wm.save_as_mainfile(filepath=T+name+'_1.blend',compress=False); print(' cloth done',round(time.time()-st),'s',flush=True)
    av=sys.argv; sys.argv=['stage2.py',name]; os.environ['OUTB']=T+f'act_{name}.blend'; runpy.run_path(os.path.join(base.S2,'stage2.py'),run_name='stage2'); sys.argv=av; bpy.context.view_layer.update(); O={o.name:o for o in bpy.data.objects}
    A=np.vstack([ref[0],ref[2]]); X=np.concatenate([X3[0],X3[2]],1)[REF+1:]; from scipy.spatial import cKDTree; nb=cKDTree(A).query(A,k=24)[1]; keep={}; todo=[]
    v0=v[:13380]; kv=cKDTree(v0)
    for nme,o in list(O.items()):
        k=nme.split('.')[0]
        if o.type not in ('MESH','CURVES') or k in ('necktail','fan') or k.startswith(('seam_','ss_')) or (not near and k.startswith(FINE)): bpy.data.objects.remove(o); continue
        Mw=np.array(o.matrix_world); 
        if o.type=='CURVES' or k.startswith(HEAD): o['part']='head'; continue
        o.matrix_world=Matrix(); n=len(o.data.vertices); V=np.zeros(n*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]
        if k.startswith(('shoe','sole')): o['part']='foot'+k[4]; cloth.put(o,V); continue
        if k=='fin_body':      # what lies under coat and shoe is not needed and could look through
            import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); la=bm.verts.layers.float_vector['rest']; nz=cloth.J(v,'neck')[2]; an=cloth.J(v,'l-ankle')[1]; wx=abs(cloth.J(v,'l-hand')[0]); gone=lambda p:(abs(p[0])<=.25 and .13<p[2]<nz-.045) or (.082<abs(p[0])<wx-.06 and p[2]>.5 and p[2]<nz+.05) or (p[2]<.10 and p[1]<an-.075) or p[2]<.030; bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(gone(x[la]) for x in f.verts)],context='FACES'); bm.to_mesh(o.data); bm.free(); n=len(o.data.vertices)
        if k=='fin_body': r=np.zeros(n*3); o.data.attributes['rest'].data.foreach_get('vector',r); o['part']='body'; ix=kv.query(r.reshape(-1,3))[1]; keep['body']=ix; continue
        o['part']='cloth'; todo.append((o.name,k,V))
    KA=cKDTree(A); print(' dressed',round(time.time()-st),'s',flush=True); BI=[]
    for nme,k,V in todo:
        if k in ('fin_coat','fin_skirt','fin_trousers'): BI.append(None); continue
        st_=k.startswith(('baldric','belt','sash','buckle','tongue','Sphere')); d,ix=KA.query(V,k=36 if st_ else 6); w=np.exp(-(d/.035)**2)+1e-9 if st_ else 1/(d+.004)**2; w/=w.sum(1)[:,None]; BI.append((ix,w))
    res=[[] for _ in todo]; org=[]; need=np.unique(np.concatenate([b_[0].ravel() for b_ in BI if b_]+[np.arange(len(A))[:0]])) ; po=np.full(len(A),-1); po[need]=np.arange(len(need))
    dc=[V-(ref[0] if k=='fin_coat' else ref[2] if k=='fin_skirt' else ref[1]) if k.startswith('fin_') else None for _,k,V in todo]; nbt=cKDTree(ref[1]).query(ref[1],k=16)[1]
    for f in range(len(X)):
        Y=X[f].astype(float); Rn=turns(A,Y,nb[need]); c=np.array(F[REF+1+f][0]); org.append(c)
        for j,(nme,k,V) in enumerate(todo):
            if k.startswith('fin_'):
                Z=Y[:len(ref[0])] if k=='fin_coat' else Y[len(ref[0]):] if k=='fin_skirt' else X3[1][REF+1+f]; u=np.where(np.linalg.norm(dc[j],axis=1)>1e-5)[0]
                if len(u) and k!='fin_trousers': g=u+(0 if k=='fin_coat' else len(ref[0])); Z=Z.copy(); Z[u]+=np.einsum('nij,nj->ni',turns(A,Y,nb[g]),dc[j][u])
            else:
                ix,w=BI[j]; Z=(w[...,None]*(Y[ix]+np.einsum('nkij,nkj->nki',Rn[po[ix]],V[:,None]-A[ix]))).sum(1)
                if k.startswith(RIGID): a_=V-V.mean(0); z_=Z-Z.mean(0); U,_,Vt=np.linalg.svd(a_.T@z_); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); Z=a_@(U@D@Vt)+Z.mean(0)
            res[j].append(np.round((Z-c)*16000).astype('i2'))
    skip=first-(REF+1); out={'c%d'%j:np.stack(r[skip:]) for j,r in enumerate(res)}      # from the first picture of the scene on
    np.savez(T+f'act_{name}.npz',names=np.array([a_[0] for a_ in todo]),org=np.array(org[skip:]),root=np.array([p[0] for p in F[first:]]),q=np.array([p[1] for p in F[first:]]),v=v,body=keep['body'],Mh=Mh,t0=t0,**out)
    bpy.context.scene['L']=json.dumps({k:(x.tolist() if hasattr(x,'tolist') else float(x)) for k,x in L.items()}); bpy.ops.wm.save_as_mainfile(filepath=T+f'act_{name}.blend',compress=False); os.remove(T+name+'_1.blend'); print(name,'finished',round(time.time()-st),'s',flush=True)
