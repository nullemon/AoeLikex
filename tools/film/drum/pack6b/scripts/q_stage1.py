"""Her body, stance, and the falling of coat, mail skirt and the helmet's mail curtain (real cloth simulation) -> q_1.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, time, json, numpy as np
import mh, body, q_pose, common, cloth, q_helm; from q_who import QUEEN as C
t0=time.time(); common.reset(); sc=bpy.context.scene; v=mh.shape(**C['shape']); clay=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,clay); arm,W=body.armature(v); body.bind(b,arm,W)
P,F=q_pose.stand(arm,C,L); N=C.get('frames',46); sc.frame_start=1; sc.frame_end=N
top,zw=cloth.coat_top(v,arm,W,C['coat']); sk=cloth.skirt(v,arm,zw,C['skirt'])
hd=arm.pose.bones['head']; M=np.array(hd.matrix@hd.bone.matrix_local.inverted())
# the mail curtain: a sheet with a wide hem hung from the helmet's edge
H=q_helm.measure(v,L); a0=C.get('open',1.27); n,m=300,64; ph=np.linspace(a0,2*np.pi-a0,n); V=np.zeros((m,n,3)); r0=q_helm.rim(H,ph,.002,.004); dr=np.stack([np.sin(ph),-np.cos(ph),0*ph],-1); side=np.abs(np.sin(ph)); ln=C.get('curtain',.275)
for i,t in enumerate(np.linspace(0,1,m)): s=t*ln; V[i]=r0+dr*(.80*s)+np.array([0,0,-.60*s])+dr*0
gath=.0035*np.sin(ph*26)*1.0; V+=dr[None]*(gath[None]*np.linspace(0,1,m)[:,None])[...,None]
U=np.zeros((m,n,3)); per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[m//2],axis=0),axis=1))]; U[...,0]=per[None]; U[...,1]=(np.linspace(0,1,m)*ln)[:,None]
X=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; Fc=[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(m-1) for j in range(n-1)]; av=cloth.mesh_obj('curtain',X,Fc); av.data.attributes.new('flat','FLOAT_VECTOR','POINT').data.foreach_set('vector',U.astype('f').ravel())
w=np.zeros(m*n); w[:n*2]=1; cloth.pin(av,w)
sc.frame_set(1)
b.modifiers.new('hit','COLLISION'); b.collision.thickness_outer=.004; b.collision.cloth_friction=6
lc=cloth.legs(v,arm,W,.034); lc.modifiers.new('hit','COLLISION'); lc.collision.thickness_outer=.003
cb=bpy.data.collections.new('hit_body'); cb.objects.link(b); cl=bpy.data.collections.new('hit_legs'); cl.objects.link(lc)
sh=b.copy(); sh.data=b.data.copy(); common.link(sh); [sh.modifiers.remove(x) for x in list(sh.modifiers) if x.type!='ARMATURE']; B0=v[:13380]; nz=cloth.J(v,'neck')[2]; cloth.put(sh,B0+cloth.normals(b)*np.interp(B0[:,2],[nz-.02,nz+.05,L['leye'][2]-.03,L['leye'][2]+.03],[.0235,.010,.004,.009])[:,None]); sh.name='shell'; sh.modifiers.new('hit','COLLISION'); sh.collision.thickness_outer=.003; sh.collision.cloth_friction=9; ch=bpy.data.collections.new('hit_shell'); ch.objects.link(sh)
mods=[(top,cloth.cloth_mod(top,rest='rest',bend=.25)),(sk,cloth.cloth_mod(sk,air=2.,bend=.02,mass=.6)),(av,cloth.cloth_mod(av,bend=.01,mass=.7,air=2.,tension=25,comp=8,shear=3))]
for o,q in mods: q.point_cache.frame_start=1; q.point_cache.frame_end=N; q.collision_settings.collection=cl if o is sk else ch if o is av else cb
mods[2][1].collision_settings.distance_min=.006
print('verts',[len(o.data.vertices) for o,_ in mods],flush=True)
for f in range(1,N+1):
    sc.frame_set(f)
    if f%10==0: print('frame',f,round(time.time()-t0),'s',flush=True)
dg=bpy.context.evaluated_depsgraph_get()
for o in (b,top,sk,av):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('fin_'+o.name,me))
    if o is not b:
        r=np.zeros(len(o.data.vertices)*3,'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co',r); me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',r)
gR=[x.tolist() for x in q_pose.grip(arm,'R')]; gL=[x.tolist() for x in q_pose.grip(arm,'L')]
sc['info']=json.dumps(dict(zw=zw,head=M.tolist(),F=F,H=H,gR=gR,gL=gL,bones={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}))
for o in list(sc.objects):
    if o.name in ('coat','skirt','curtain','legs','shell'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=common.TMP+'q_1.blend',compress=False); print('done',round(time.time()-t0))
