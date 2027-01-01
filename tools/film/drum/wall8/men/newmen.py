"""Puts a man of stage1m/stage2m into a scene and moves everything on him: cloth from the simulation, seams, belts and buckles carried by the cloth, turban, hair and eyes by the head, shoes by the feet."""
import bpy, os, math
import numpy as np
from mathutils import Matrix
from scipy.spatial import cKDTree
TMP=os.environ['HERO_TMP'].rstrip('/')+'/'
def anim(ad):
    from bpy_extras import anim_utils as au
    for c in au.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        c.extrapolation='LINEAR'
        for p in c.keyframe_points: p.interpolation='LINEAR'
class Mesh:
    """points given for this picture and the next (shape key, so that the shutter blurs)"""
    def __init__(s,o):
        s.o=o; o.shape_key_clear() if o.data.shape_keys else None; o.shape_key_add(name='now'); k=o.shape_key_add(name='next'); k.value=0; k.keyframe_insert('value',frame=1); k.value=1; k.keyframe_insert('value',frame=2); anim(o.data.shape_keys.animation_data)
    def to(s,a,b):
        kb=s.o.data.shape_keys.key_blocks; a=np.asarray(a,'f').ravel(); kb[0].data.foreach_set('co',a); kb[1].data.foreach_set('co',np.asarray(b,'f').ravel()); s.o.data.vertices.foreach_set('co',a); s.o.data.update(); s.o.data.shape_keys.update_tag()
def rail(o,A,B):
    o.rotation_mode='QUATERNION'; q0=None; o.parent=None
    for f,M in ((1,A),(2,B)):
        l,q,s=Matrix(np.asarray(M).tolist()).decompose()
        if q0 is not None: q.make_compatible(q0)
        q0=q; o.location,o.rotation_quaternion,o.scale=l,q,s; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    anim(o.animation_data)
def co(o): a=np.zeros(len(o.data.vertices)*3,'f'); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(float)
def tris(me): me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',t); return t.reshape(-1,3)
class Skin:
    """frames on the points of a moving cloth"""
    def __init__(s,X,T): s.T=T; e=np.vstack([T[:,:2],T[:,1:],T[:,::2]]); e=np.vstack([e,e[:,::-1]]); s.nb=np.zeros(len(X),int); s.nb[e[:,0]]=e[:,1]; s.X=X; s.F=s.frames(X)
    def frames(s,X):
        n=np.zeros_like(X); a,b,c=(X[s.T[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(n,s.T[:,i],g) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; t=X[s.nb]-X; t-=n*(t*n).sum(1)[:,None]; t/=np.maximum(np.linalg.norm(t,axis=1),1e-12)[:,None]; return np.stack([n,t,np.cross(n,t)],2)
    def pose(s,X): return X,np.einsum('nij,nkj->nik',s.frames(X),s.F)
class Wrap:
    def __init__(s,V,X,ok,k=8,p=2.): i=np.flatnonzero(ok); d,j=cKDTree(X[i]).query(V,k=k); w=1/(d+.004)**p; s.w=w/w.sum(1)[:,None]; s.j=i[j]; s.d=V[:,None]-X[s.j]
    def at(s,P): X,R=P; return (s.w[...,None]*(X[s.j]+np.einsum('nkij,nkj->nki',R[s.j],s.d))).sum(1)
HEAD=('eye_','crown','wind','fan','drops')
class Moving:
    def __init__(s,who,place,hair=1.,shift=0):
        with bpy.data.libraries.load(TMP+who+'.blend',link=False) as (a,b): b.collections=['man']
        c=b.collections[0]; c.name=who; bpy.context.scene.collection.children.link(c); s.c=c; s.D=dict(np.load(TMP+who+'.npz')); D=s.D; s.f0=int(D['f'][0]); s.f1=int(D['f'][-1]); s.shift=shift; s.P=np.asarray(place,float); bpy.context.view_layer.update(); ob={o.name.split('.')[0] if o.name.startswith('fin_') else o.name:o for o in c.objects}; coat,skirt=ob['fin_coat'],ob['fin_skirt']; nc=len(coat.data.vertices)
        S=np.zeros(nc,'f'); coat.data.attributes['s'].data.foreach_get('value',S); s.both=lambda i: np.vstack([D['coat'][i],D['skirt'][i]]).astype(float); T=np.vstack([tris(coat.data),tris(skirt.data)+nc]); X0=s.both(0); s.skin=Skin(X0,T); tor=np.r_[S<0,np.ones(len(X0)-nc,bool)]; all_=np.ones(len(X0),bool); all_[nc:]=False; sk=~all_; s.items=[]; H0i=np.linalg.inv(D['head'][0]); import mh; _,_,F_,_,G_=mh.load_obj(); q4=np.array([f for f,g in zip(F_,G_) if g=='body' and len(f)==4]); s.bodyskin=Skin(D['body'][0].astype(float),np.vstack([q4[:,:3],q4[:,[0,2,3]]])); X0b=D['body'][0].astype(float); A_=__import__('cloth').dominant(mh.rig(mh.load_obj()[0])[1])[0][:13380]; torb=(A_<.35)&(X0b[:,2]>.55*X0b[:,2].max())&(X0b[:,2]<X0b[:,2].max()-.24)
        for o in list(c.objects):
            n=o.name; mw=np.array(o.matrix_world)
            if n.startswith('fin_'):
                k=n.split('.')[0][4:]; m=Mesh(o)
                if k=='body': vid=np.zeros(len(o.data.vertices),'i'); o.data.attributes['vid'].data.foreach_get('value',vid); s.items.append((m,lambda i,ctx,vid=vid: D['body'][i][vid]))
                else: s.items.append((m,lambda i,ctx,k=k: D[k][i]))
                rail(o,s.P,s.P); 
                for q in o.modifiers:
                    if q.type=='SUBSURF': q.render_levels=1
            elif o.type=='CURVES' and 'rigid' not in o or n.startswith(HEAD): s.items.append((o,lambda i,ctx,mw=mw: D['head'][i]@H0i@mw))
            elif 'rigid' in o: s.items.append((o,lambda i,ctx,mw=mw,k=o['rigid']: D[k][i]@mw))
            elif 'toe' in o:
                V=co(o)@mw[:3,:3].T+mw[:3,3]; w=np.zeros(len(V),'f'); o.data.attributes['toew'].data.foreach_get('value',w); S_='L' if V[:,0].mean()>0 else 'R'; h=np.c_[V,np.ones(len(V))]; s.items.append((Mesh(o),lambda i,ctx,h=h,w=w[:,None],S_=S_: (h@D['foot_'+S_][i].T)[:,:3]*(1-w)+(h@D['toe3_1_'+S_][i].T)[:,:3]*w)); rail(o,s.P,s.P)
            elif o.type=='MESH':
                V=co(o)@mw[:3,:3].T+mw[:3,3]; b_=n.split('.')[0]
                if b_=='necktail':
                    W_=Wrap(V,X0,np.r_[S<0,np.zeros(len(X0)-nc,bool)],16); z=V[:,2]; u=np.clip((z-z.min())/np.ptp(z),0,1); u=np.clip((u-.50)/.35,0,1)[:,None]; u=u*u*(3-2*u); h=np.c_[V,np.ones(len(V))]; fn=lambda i,ctx,W_=W_,u=u,h=h: W_.at(ctx[0])*(1-u)+(h@(D['head'][i]@H0i).T)[:,:3]*u
                else:
                    small=len(V)<1200 and np.ptp(V,0).max()<.16 and not b_.startswith(('cuff','cs_','seam','ss_','collar','front','fs')); ok=sk if b_.startswith(('hem','hs','tail')) else all_ if b_.startswith(('cuff','cs_','seam','ss_','collar','front','fs')) else None
                    if small:      # buckle, studs, pouch: stay stiff
                        W_=Wrap(V.mean(0)[None],X0b if ok is None else X0,torb if ok is None else ok,30,1.); on=ok is None; 
                        def fn(i,ctx,W_=W_,V=V,on=on):
                            ctx=ctx[1] if on else ctx[0]; X,R=ctx; q=(W_.w[0][:,None,None]*R[W_.j[0]]).sum(0); a,_,b2=np.linalg.svd(q); return (V-V.mean(0))@(a@b2).T+W_.at(ctx)[0]
                    elif ok is None: W_=Wrap(V,X0b,torb,24,1.5); fn=lambda i,ctx,W_=W_: W_.at(ctx[1])
                    else: W_=Wrap(V,X0,ok,26 if b_.startswith('tail') else 6,1. if b_.startswith('tail') else 2.); fn=lambda i,ctx,W_=W_: W_.at(ctx[0])
                o.matrix_world=Matrix.Identity(4); s.items.append((Mesh(o),fn)); rail(o,s.P,s.P)
    def to(s,f):
        D=s.D
        i=int(np.clip(f-s.shift,s.f0,s.f1)-s.f0); j=min(i+1,s.f1-s.f0); C=[(s.skin.pose(s.both(k)),s.bodyskin.pose(D['body'][k].astype(float))) for k in (i,j)]
        for o,fn in s.items:
            a,b=fn(i,C[0]),fn(j,C[1])
            if isinstance(o,Mesh): o.to(a,b)
            else: rail(o,s.P@a,s.P@b)
    def check(s,f):
        i=int(f-s.shift-s.f0); return s.D['body'][i].min(0),s.D['body'][i].max(0)
