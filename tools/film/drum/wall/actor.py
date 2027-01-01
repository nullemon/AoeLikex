"""Puts a man made by cast.py into the scene and sets him to any picture (between two pictures too)."""
import base, bpy, json, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
import common, move, mh, cloth
FACE={'blink':('eye-left-closure','eye-right-closure'),'slit':('eye-left-slit','eye-right-slit'),'wide':('eye-left-opened-up','eye-right-opened-up'),'frown':('eyebrows-left-down','eyebrows-right-down'),'worry':('eyebrows-left-inner-up','eyebrows-right-inner-up'),'raise':('eyebrows-left-up','eyebrows-right-up'),'open':('mouth-open',),'press':('mouth-compression',),'teeth':('mouth-retraction',),'down':('mouth-depression',),'nose':('nose-compression','nose-left-elevation','nose-right-elevation')}
_Z={}
NECK=.045      # how far below the neck the skin is kept under the coat
LONG=('E1','rider10')      # who kneels: his trousers are kept under the skirt
def opened(name):
    """the movement of his clothes stays on the disk; only the picture that is wanted is read"""
    import os; f=common.TMP+f'act_{name}.npz'; d=common.TMP+f'act_{name}_open'; os.makedirs(d,exist_ok=True); m=os.path.getmtime(f); z={}
    with np.load(f) as q:
        for k in q.files:
            if k[0]=='c' and k[1:].isdigit():
                p=os.path.join(d,k+'.npy')
                if not os.path.exists(p) or os.path.getmtime(p)<m: np.save(p,q[k])
                z[k]=np.load(p,mmap_mode='r')
            else: z[k]=q[k]
    return z
class Actor:
    def __init__(s,name,face=None,look=None,col=None,far=0):
        """far: 0 near, 1 a few metres behind, 2 in the haze: fewer hairs and threads, coarser turban. face(t) -> {blink: 0..1, ...}; look(t) -> the place his eyes go to"""
        s.name=name; s.face=face or (lambda t:{}); s.look=look; z=_Z.get(name)
        if z is None: z=_Z[name]=opened(name)
        s.z=z; s.t0=float(z['t0']); s.n=len(s.z['org'])
        with bpy.data.libraries.load(common.TMP+f'act_{name}.blend') as (a,b): was=list(a.objects); b.objects=list(was); b.scenes=a.scenes[:1]
        ls=b.scenes[0]; s.L=json.loads(ls['L']); bpy.data.scenes.remove(ls); s.o={}; s.col=col or bpy.context.scene.collection; NM=[str(x) for x in s.z['names']]; s.rig=move.Rig(s.z['v']); s.head=[]; s.foot=[]; s.eyes={}
        for o in b.objects:
            if o is None: continue
            s.col.objects.link(o); s.o[o.name]=o; p=o.get('part'); o['ref']=0
            if p=='head': s.head.append((o,np.array(o.matrix_basis)))
            elif p=='body': s.body=o; s.lines=[m for m in o.modifiers]
            elif p and p.startswith('foot'): V=cloth.coords(o); w=np.zeros(len(V),'f'); o.data.attributes['toew'].data.foreach_get('value',w); s.foot.append((o,p[4],V,w,np.array(o['ball'][:])))
        s.skin(far)
        drop=[]
        if far: drop=s.lighter([(o,m) for o,m in zip(b.objects,was) if o and m!='fin_body'],far)
        s.cl=[]; base_={m:o for o,m in zip(b.objects,was) if m!='fin_body' and m not in drop and o}
        for j,n in enumerate(NM):
            if n in base_: s.cl.append((base_[n],j))
        # trousers under the skirt are not seen and would look through its pleats
        import bmesh
        for o,j in s.cl:
            if o.name.split('.')[0]=='fin_trousers':      # (and their last centimetres, which stood round the heel like a lump)
                n=len(o.data.vertices); r_=np.zeros(n*3,'f'); o.data.attributes['rest'].data.foreach_get('vector',r_); up=r_.reshape(-1,3)[:,2]; up=(up>(.68 if s.name not in LONG else 1.2))|(up<.118); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(up[x.index] for x in f.verts)],context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
        import wear; wear.dress(s,float(__import__('people').MEN.get(name if name!='rider10' else 'rider9',{}).get('skirt',{}).get('hem',.5)))
        s.Mh=s.z['Mh']; s.Mi=np.linalg.inv(s.Mh); v=s.z['v']; s.eye={k:np.array(s.L[k+'eye']) for k in 'lr'}; s.V0=v[:13380].copy(); s.shift=np.zeros(3)
        for im in list(bpy.data.images):      # the same skin picture once, not once a man
            r_=bpy.data.images.get(im.name.rsplit('.',1)[0]) if im.name.rsplit('.',1)[-1].isdigit() else None
            if r_ and r_!=im and r_.size[:]==im.size[:]: im.user_remap(r_); bpy.data.images.remove(im)
    def skin(s,far):
        """the skin anew from the plain body (scene 2 bakes it to half a million points, which cannot move): only what coat and shoes leave free"""
        import body, bmesh; v=s.rig.v; o,_=body.make(v,s.body.data.materials[0],'skin_'+s.name); old=s.body; o['part']='body'; J=lambda k: cloth.J(v,k); nz=J('neck')[2]; an=J('l-ankle')[1]; wx=abs(J('l-hand')[0]); wr={q:(J(f'{q}-hand'),J(f'{q}-elbow')) for q in 'lr'}; V=v[:13380]; ax=np.abs(V[:,0]); z=V[:,2]
        h,e=wr['l']; u=(h-e)/np.linalg.norm(h-e); al=(np.c_[ax,V[:,1:]]-h)@u; gone=(ax>.25)&(al<-.035)|(ax<=.25)&(z>.13)&(z<np.where(ax<.088,nz-NECK,nz-.045))|(ax>.082)&(ax<wx-.06)&(z>.5)&(z<nz+.05)|(z<.10)&(V[:,1]<an-.075)|(z<.030)
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); li=bm.verts.layers.int.new('was'); [bv.__setitem__(li,k) for k,bv in enumerate(bm.verts)]; bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(gone[x.index] for x in f.verts)],context='FACES'); s.keep=np.array([bv[li] for bv in bm.verts]); bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('s','SUBSURF'); m.render_levels=(2,1,0)[far] if s.name!='rider10' else 3; m.levels=min(1,m.render_levels)
        for c in list(o.users_collection): c.objects.unlink(o)
        s.col.objects.link(o); s.body=o; me=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me)
    def lighter(s,O,far):
        drop=set()
        for o,m in O:
            k=m.split('.')[0]
            if k.startswith(('down','stub','sweat','drop','cs_','ss_','hs','fs','baldric_','belt_')) or far>1 and k.startswith(('lash','nape','Sphere','buckle','tongue','sash0','sash1','pouch','flap','stud','knot','tail')): drop.add(m); s.head=[h for h in s.head if h[0]!=o]; bpy.data.objects.remove(o); continue
            if o.type=='MESH' and k.startswith('wind') or k=='crown': s.coarse(o,2 if far==1 else 5,2 if far==1 else 4)
            for q in o.modifiers:
                if q.type=='SUBSURF': q.render_levels=q.levels=1 if (k=='fin_body' and far==1) else 0
            if far and o.type=='CURVES' and far>1: n=len(o.data.curves); o.data.remove_curves(indices=[i for i in range(n) if i%5]); o.data.attributes['radius'].data.foreach_set('value',np.full(len(o.data.points),.00011,'f'))
        return drop
    def coarse(s,o,a,b):
        me=o.data; m=60 if o.name.startswith('crown') else 40; n=len(me.vertices)//m; V=cloth.coords(o).reshape(n,m,3); U=np.zeros(len(me.loops)*2,'f'); me.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(n,m-1,4,2); i=np.arange(0,n-n%a,a); j=np.unique(np.r_[np.arange(0,m,b),m-1]); W=V[i][:,j]; c,d=W.shape[:2]; F=[(p*d+q,((p+1)%c)*d+q,((p+1)%c)*d+q+1,p*d+q+1) for p in range(c) for q in range(d-1)]; ue=lambda p,q: U[i[p],min(j[q],m-2),0 if j[q]<m-1 else 3]; nu=lambda p,q: U[min(i[p]+a-1,n-1),min(j[q],m-2),1 if j[q]<m-1 else 2]; uv=[x for p in range(c) for q in range(d-1) for x in (ue(p,q),nu(p,q),nu(p,q+1),ue(p,q+1))]
        me2=bpy.data.meshes.new('t'); me2.from_pydata(W.reshape(-1,3).tolist(),[],F); me2.shade_smooth(); me2.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,'f').ravel()); [me2.materials.append(x) for x in me.materials]; o.data=me2; bpy.data.meshes.remove(me)
    def pose(s,t):
        x=np.clip((t-s.t0)*24,0,s.n-1); i=min(int(x),s.n-2); k=x-i; r=move.mixed((s.z['root'][i],s.z['q'][i]),(s.z['root'][i+1],s.z['q'][i+1]),k); return i,k,*s.rig.matrices(r[0]+s.shift,r[1])
    def shape(s,t):
        V=s.V0.copy()
        F_={'blink':0.,'slit':0.,'frown':0.,**s.face(t)}; F_['blink']=max(F_['blink'],.17); F_['slit']=max(F_['slit'],.24); F_['frown']=max(F_['frown'],.45)      # nobody stares: lids lower, brows drawn
        for f,k in F_.items():
            for n in FACE[f]:
                a,d=mh.target('expression/units/caucasian/'+n); g=a<13380; V[a[g]]+=k*d[g]
        return V
    def cloth(s,j,i,k): a=s.z['c%d'%j]; o=s.z['org']; return (a[i].astype('f')/16000+o[i])*(1-k)+(a[i+1].astype('f')/16000+o[i+1])*k+s.shift
    def put(s,t,blur=0.):
        """blur: seconds the shutter is open; every point gets its speed (metres a picture)"""
        h=1/24; i,k,G,T=s.pose(t); V=s.shape(t); B=s.rig.skin(V,G,T,s.rig.idx[:13380],s.rig.w[:13380]); D={s.body.name:(s.body,B[s.keep])}; ib,kb,G2,T2=s.pose(t+h*.25); _,_,G1,T1=s.pose(t-h*.25)
        J=s.rig.i; fd={'L':J['foot.L'],'R':J['foot.R']}
        def feet(G,T,S,Vf,w,ball): a=Vf@move.qmat(G[fd[S]]).T+T[fd[S]]; q=J['toe2-1.'+S]; pb=move.qmat(G[fd[S]])@ball+T[fd[S]]; Rt=move.qmat(G[q]); c=(Vf-ball)@Rt.T+pb; return a*(1-w[:,None])+c*w[:,None]
        for o,S,Vf,w,ball in s.foot: D[o.name]=(o,feet(G,T,S,Vf,w,ball))
        for o,j in s.cl: D[o.name]=(o,s.cloth(j,i,k))
        E={}
        if blur:
            f=lambda G,T: s.rig.skin(V,G,T,s.rig.idx[:13380],s.rig.w[:13380])[s.keep]; E[s.body.name]=(f(G2,T2)-f(G1,T1))*2
            for o,S,Vf,w,ball in s.foot: E[o.name]=(feet(G2,T2,S,Vf,w,ball)-feet(G1,T1,S,Vf,w,ball))*2
            for o,j in s.cl: a,b=max(0,min(s.n-2,int((t-s.t0)*24-.5))),0; p=s.z['c%d'%j]; q=s.z['org']; E[o.name]=(p[a+1].astype('f')-p[a])/16000+(q[a+1]-q[a])
        for n,(o,X) in D.items():
            o.data.vertices.foreach_set('co',np.asarray(X,'f').ravel()); 
            if blur: at=o.data.attributes.get('velocity') or o.data.attributes.new('velocity','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.asarray(E[n],'f').ravel())
            o.data.update()
        def hm(G,T): j=J['head']; M=np.eye(4); M[:3,:3]=move.qmat(G[j]); M[:3,3]=T[j]; return M
        M=hm(G,T); s.M=M; s.G,s.T=G,T; fr=bpy.context.scene.frame_current
        gz=np.asarray(s.look(t),float) if s.look else None; bl=s.face(t).get('blink',0.)
        for o,m0 in s.head:
            kk=o.name.split('.')[0]; X=np.eye(4)
            if gz is not None and kk.startswith(('eye_','cornea','iris')):
                c=s.eye['l' if m0[0,3]>0 else 'r'] if abs(m0[0,3])>.005 else s.eye['l' if 'l' in kk[-2:] else 'r']; g=M[:3,:3].T@(gz-(M[:3,:3]@c+M[:3,3])); g/=np.linalg.norm(g); y=np.clip(math.atan2(g[0],-g[1]),-.42,.42); p=np.clip(math.asin(np.clip(g[2],-1,1)),-.26,.26); q=np.array(Matrix.Rotation(y,3,'Z')@Matrix.Rotation(-p,3,'X')); X[:3,:3]=q; X[:3,3]=c-q@c
            if bl and kk.startswith('lash') and kk.endswith(('11g','11m','11d','11')): pass
            def mt(M): return Matrix((M@X@s.Mi@m0).tolist())
            if blur:
                for d,(Ga,Ta) in ((-.5,(G1,T1)),(.5,(G2,T2))):
                    o.matrix_basis=mt(hm(Ga,Ta)); o.rotation_mode='QUATERNION'; [o.keyframe_insert(p_,frame=fr+d*.5) for p_ in ('location','rotation_quaternion','scale')]
            else: o.matrix_basis=mt(M)
