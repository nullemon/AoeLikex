"""The commander of the other side: his coat falls on him once.   python commander_coat.py  -> <HERO_TMP>/commander_coat.blend   (made from stage1.py and stage2.py of the men)"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, json, math, time, numpy as np
from mathutils import Vector
import common, mh, men, body, cloth, pose, fabric, gun
def stand(arm,look=0.,nod=0.,tilt=0.):
    """arms down, a little forward, elbows out; only neck and head move"""
    P=pose.Poser(arm)
    for b in P.p: b.matrix_basis.identity()
    for S,s in (('L',1),('R',-1)):
        P.axis('clavicle.'+S,(0,1,0),4*s); P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,(s*.285,-.20,.98),(s*.95,.55,1.15))
    for b,k in (('neck01',.22),('neck02',.26),('head',.52)): P.axis(b,(1,0,0),nod*k); P.axis(b,(0,0,1),look*k); P.axis(b,(0,1,0),tilt*k)
    pose.up(); return P
if __name__=='__main__':
    t0=time.time(); common.reset(); sc=bpy.context.scene; C=men.MEN['commander']; v0=mh.shape(**C['shape']); b,L=body.make(v0,common.plain('clay',(.4,.3,.2))); arm,W=body.armature(v0); body.bind(b,arm,W); stand(arm,look=8); pose.key(arm,1)
    sc.frame_start=1; sc.frame_end=N=int(os.environ.get('FRAMES',45)); top,zw=cloth.coat_top(v0,arm,W,C['coat']); sc.frame_set(1); b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6
    m=cloth.cloth_mod(top,rest='rest',**C.get('stuff',{})); m.point_cache.frame_start=1; m.point_cache.frame_end=N; print('points',len(top.data.vertices),flush=True)
    for f in range(1,N+1):
        sc.frame_set(f)
        if f%10==0: print('frame',f,round(time.time()-t0),flush=True)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(top.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); coat=common.link(bpy.data.objects.new('fin_coat',me)); r=np.zeros(len(top.data.vertices)*3,'f'); top.data.shape_keys.key_blocks['rest'].data.foreach_get('co',r); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',r)
    B={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}; ob={'coat':coat}
    for o in (top,b,arm): o.hide_render=True; o.hide_viewport=True
    bpy.context.view_layer.update(); nz=cloth.J(v0,'neck')[2]
    def mat(o,m): o.data.materials.clear(); o.data.materials.append(m)
    def subs(o,n): m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=n
    co=lambda o: cloth.coords(o)
    def attr(o,n,k=3): a=np.zeros(len(o.data.vertices)*k,'f'); o.data.attributes[n].data.foreach_get('vector' if k==3 else 'value',a); return a.reshape(-1,3) if k==3 else a
    # ---- cloth pictures on the coat
    coat=ob['coat']; R=attr(coat,'rest'); S=attr(coat,'s',1); me=coat.data; n=len(me.loops); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); uv=np.zeros((n,2)); J=lambda k: cloth.J(v0,k)
    th=np.arctan2(R[:,0],-(R[:,1]+.02))*.155; U=np.c_[th,R[:,2]]; per=np.full(len(R),2*math.pi*.155)
    for s in 'lr':
        a,e,h=J(s+'-shoulder'),J(s+'-elbow'),J(s+'-hand'); u0=(e-a)/np.linalg.norm(e-a); w=(S>-.5)&((R[:,0]>0)==(s=='l'))&((R-a)@u0>.035); q=R[w]; ss,l1,l2,u1,u2=cloth.limb_s(q,a,e,h); k=np.clip((ss-l1+.06)/.12,0,1)[:,None]; k=k*k*(3-2*k); ax=u1*(1-k)+u2*k; ax/=np.linalg.norm(ax,axis=1)[:,None]; cen=np.where((ss>l1)[:,None],e+(ss-l1)[:,None]*u2,a+ss[:,None]*u1); r=q-cen; r=r-ax*(r*ax).sum(1)[:,None]; up=np.cross(ax,[0,1.,0]); up/=np.linalg.norm(up,axis=1)[:,None]; sd=np.cross(ax,up); an=np.arctan2((r*sd).sum(1),(r*up).sum(1)); U[w]=np.c_[an*.0538,ss+.3]; per[w]=2*math.pi*.0538
    lp=U[li]; 
    for p in me.polygons:
        ix=list(p.loop_indices); r0=lp[ix[0],0]; pr=per[li[ix[0]]]
        for i in ix[1:]: lp[i,0]-=pr*round((lp[i,0]-r0)/pr)
        if S[li[ix]].min()<0<=S[li[ix]].max(): pass
    (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data.foreach_set('uv',lp.astype('f').ravel())
    cm=fabric.cotton('coat_cloth',C['coat_col'],pattern=fabric.PATTERNS[C.get('pattern',('stripes',{}))[0]](**C.get('pattern',('stripes',{}))[1]),dust=.55,dye='dye_c'); mat(coat,cm); subs(coat,1)
    for o in (coat,): m=o.modifiers.new('thick','SOLIDIFY'); m.thickness=.0011; m.offset=-1; o.modifiers.move(len(o.modifiers)-1,0)
    # ---- borders, seams, stitches
    trim=fabric.cotton('trim',C.get('trim_col',(.30,.045,.028)),pattern=fabric.border(col=(.60,.42,.17),hi=.018,edge=.004,wide=.006),dust=.4,trans=0); thread=fabric.cotton('thread',(.62,.52,.36),dust=.2,trans=0,weave=.0004)
    OC=fabric.OnCloth(coat); P=co(coat)
    def on(path,closed=False,smooth=2):
        q=[OC.at(p) for p in path]; Q=np.array([a for a,_ in q]); N=np.array([b for _,b in q]); k=np.array([1,2,3,2,1])/9
        for _ in range(smooth):
            for A in (Q,N):
                for c in range(3):
                    if closed: A[:,c]=np.convolve(np.r_[A[-2:,c],A[:,c],A[:2,c]],k,'valid')
                    else: A[2:-2,c]=np.convolve(A[:,c],k,'valid')
        N/=np.linalg.norm(N,axis=1)[:,None]; return Q,N
    def loop_order(o,sel):
        adj={}
        from collections import Counter
        c=Counter(e for p in o.data.polygons for e in p.edge_keys)
        for (a,d),n in c.items():
            if n==1 and a in sel and d in sel: adj.setdefault(a,[]).append(d); adj.setdefault(d,[]).append(a)
        s=next(iter(adj)); o_=[s]; pv=None
        while True:
            x=[y for y in adj[o_[-1]] if y!=pv]; pv=o_[-1]
            if not x or x[0]==s: break
            o_.append(x[0])
        return o_
    ed=cloth.boundary(coat); VN=cloth.normals(coat)
    for s in 'lr':
        k=loop_order(coat,{i for i in ed if S[i]>.8 and (R[i,0]>0)==(s=='l')}); Q=P[k]; N=VN[k]; ax=(np.array(B['lowerarm01.'+s.upper()][0])-np.array(B['wrist.'+s.upper()][0])); ax/=np.linalg.norm(ax); 
        Q2=fabric.ribbon('cuff_'+s,Q+ax*.009,N,.019,.0010,trim,off=.0022,closed=True); fabric.stitches('cs_'+s,np.vstack([Q,Q[:1]])+ax*.021,np.vstack([N,N[:1]]),thread,off=.0022)
    nk=[i for i in ed if S[i]<0 and R[i,2]>nz-.06]; k=loop_order(coat,set(nk)); Q=P[k]; N=VN[k]; dn=np.array(B['spine01'][0])-np.array(B['neck01'][1]); dn/=np.linalg.norm(dn); fabric.ribbon('collar',Q+dn*.006,N,.016,.0016,trim,off=.0016,closed=True,puff=.0012)
    # the crossing front: from the neck in a curve to his right armpit, then ties
    def front(x,z): return np.array([x,-.40,z])
    from mathutils.bvhtree import BVHTree
    bv=OC.b; pts=[]; ctl=gun.spline([(.012,nz+.075),(.040,nz+.030),(.052,nz-.028),(.040,nz-.075),(.005,nz-.135),(-.055,nz-.185),(-.120,nz-.215),(-.158,nz-.235)],150)
    for x,z in ctl: h=bv.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0]; pts.append(np.array(h) if h is not None else np.array([x,-.05,z]))
    Q,N=on(pts); fabric.ribbon('front',Q,N,.017,.0012,trim,off=.0012); BT=np.cross(N,np.gradient(Q,axis=0)); BT/=np.linalg.norm(BT,axis=1)[:,None]
    for e in (-.0105,.0105): fabric.stitches('fs%g'%e,Q+BT*e,N,thread,off=.0008)
    # shoulder and sleeve seams (a fold with stitches beside it)
    for s in 'lr':
        a,e,h=J(s+'-shoulder'),J(s+'-elbow'),J(s+'-hand'); u=(e-a)/np.linalg.norm(e-a); u2=np.cross(u,[0,1,0]); u3=np.cross(u,u2); c=a+u*.036; pa=[]
        for an in np.linspace(0,2*np.pi,110,endpoint=False): 
            d=u2*math.cos(an)+u3*math.sin(an); q=bv.ray_cast(Vector(c+d*.35),Vector(-d))[0]
            if q is not None and np.linalg.norm(np.array(q)-c)<.13: pa.append(np.array(q))
        if len(pa)>60: Q,N=on(pa,True); fabric.ribbon('seam_'+s,Q,N,.0060,.0002,cm,off=.0002,closed=True,puff=.0008,nu=5); fabric.stitches('ss_'+s,np.vstack([Q,Q[:1]])+u*.0045,np.vstack([N,N[:1]]),thread,off=.0006,r=.0002)

    for o in (top,b,arm): bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=common.TMP+'commander_coat.blend'); print('done',round(time.time()-t0))
