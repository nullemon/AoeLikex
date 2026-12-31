"""Puts a man made by cast.py into the scene and sets him to any picture (between two pictures too)."""
import base, bpy, json, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
import common, move, mh, cloth
FACE={'blink':('eye-left-closure','eye-right-closure'),'slit':('eye-left-slit','eye-right-slit'),'wide':('eye-left-opened-up','eye-right-opened-up'),'frown':('eyebrows-left-down','eyebrows-right-down'),'worry':('eyebrows-left-inner-up','eyebrows-right-inner-up'),'raise':('eyebrows-left-up','eyebrows-right-up'),'open':('mouth-open',),'press':('mouth-compression',),'teeth':('mouth-retraction',)}
class Actor:
    def __init__(s,name,face=None,look=None,col=None):
        """face(t) -> {blink: 0..1, ...}; look(t) -> the place his eyes go to"""
        s.name=name; s.face=face or (lambda t:{}); s.look=look; z=np.load(common.TMP+f'act_{name}.npz'); s.z={k:z[k] for k in z.files}; s.t0=float(z['t0']); s.n=len(s.z['org'])
        with bpy.data.libraries.load(common.TMP+f'act_{name}.blend') as (a,b): b.objects=list(a.objects); b.scenes=a.scenes[:1]
        ls=b.scenes[0]; s.L=json.loads(ls['L']); bpy.data.scenes.remove(ls); s.o={}; s.col=col or bpy.context.scene.collection; NM=[str(x) for x in s.z['names']]; s.rig=move.Rig(s.z['v']); s.head=[]; s.foot=[]; s.eyes={}
        for o in b.objects:
            if o is None: continue
            s.col.objects.link(o); s.o[o.name]=o; p=o.get('part'); o['ref']=0
            if p=='head': s.head.append((o,np.array(o.matrix_basis)))
            elif p=='body': s.body=o; s.lines=[m for m in o.modifiers]
            elif p and p.startswith('foot'): V=cloth.coords(o); w=np.zeros(len(V),'f'); o.data.attributes['toew'].data.foreach_get('value',w); s.foot.append((o,p[4],V,w,np.array(o['ball'][:])))
        s.cl=[]; base_=[(o,o.name) for o in b.objects if o]
        for j,n in enumerate(NM):
            q=next((o for o,m in base_ if m==n or m.rsplit('.',1)[0]==n and o.get('part')=='cloth' and len(o.data.vertices)==s.z['c%d'%j].shape[1]),None); s.cl.append((q,j))
        s.Mh=s.z['Mh']; s.Mi=np.linalg.inv(s.Mh); v=s.z['v']; s.eye={k:np.array(s.L[k+'eye']) for k in 'lr'}; s.V0=v[:13380].copy(); s.shift=np.zeros(3)
    def pose(s,t):
        x=np.clip((t-s.t0)*24,0,s.n-1); i=min(int(x),s.n-2); k=x-i; r=move.mixed((s.z['root'][i],s.z['q'][i]),(s.z['root'][i+1],s.z['q'][i+1]),k); return i,k,*s.rig.matrices(r[0]+s.shift,r[1])
    def shape(s,t):
        V=s.V0.copy()
        for f,k in s.face(t).items():
            for n in FACE[f]:
                a,d=mh.target('expression/units/caucasian/'+n); g=a<13380; V[a[g]]+=k*d[g]
        return V
    def cloth(s,j,i,k): a=s.z['c%d'%j]; o=s.z['org']; return (a[i].astype('f')/16000+o[i])*(1-k)+(a[i+1].astype('f')/16000+o[i+1])*k+s.shift
    def put(s,t,blur=0.):
        """blur: seconds the shutter is open; every point gets its speed (metres a picture)"""
        h=1/24; i,k,G,T=s.pose(t); V=s.shape(t); B=s.rig.skin(V,G,T,s.rig.idx[:13380],s.rig.w[:13380]); D={s.body.name:(s.body,B[s.z['body']])}; ib,kb,G2,T2=s.pose(t+h*.25); _,_,G1,T1=s.pose(t-h*.25)
        J=s.rig.i; fd={'L':J['foot.L'],'R':J['foot.R']}
        def feet(G,T,S,Vf,w,ball): a=Vf@move.qmat(G[fd[S]]).T+T[fd[S]]; q=J['toe2-1.'+S]; pb=move.qmat(G[fd[S]])@ball+T[fd[S]]; Rt=move.qmat(G[q]); c=(Vf-ball)@Rt.T+pb; return a*(1-w[:,None])+c*w[:,None]
        for o,S,Vf,w,ball in s.foot: D[o.name]=(o,feet(G,T,S,Vf,w,ball))
        for o,j in s.cl: D[o.name]=(o,s.cloth(j,i,k))
        E={}
        if blur:
            f=lambda G,T: s.rig.skin(V,G,T,s.rig.idx[:13380],s.rig.w[:13380])[s.z['body']]; E[s.body.name]=(f(G2,T2)-f(G1,T1))*2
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
                c=s.eye['l' if m0[0,3]>0 else 'r'] if abs(m0[0,3])>.005 else s.eye['l' if 'l' in kk[-2:] else 'r']; g=M[:3,:3].T@(gz-(M[:3,:3]@c+M[:3,3])); g/=np.linalg.norm(g); y=np.clip(math.atan2(g[0],-g[1]),-.55,.55); p=np.clip(math.asin(np.clip(g[2],-1,1)),-.35,.35); q=np.array(Matrix.Rotation(y,3,'Z')@Matrix.Rotation(-p,3,'X')); X[:3,:3]=q; X[:3,3]=c-q@c
            if bl and kk.startswith('lash') and kk.endswith(('11g','11m','11d','11')): pass
            def mt(M): return Matrix((M@X@s.Mi@m0).tolist())
            if blur:
                for d,(Ga,Ta) in ((-.5,(G1,T1)),(.5,(G2,T2))):
                    o.matrix_basis=mt(hm(Ga,Ta)); o.rotation_mode='QUATERNION'; [o.keyframe_insert(p_,frame=fr+d*.5) for p_ in ('location','rotation_quaternion','scale')]
            else: o.matrix_basis=mt(M)
