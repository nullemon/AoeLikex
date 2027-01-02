"""The great wall breaks: every stone of the gap is a body of its own.   python fall8.py   -> HERO_TMP/fall8.npz: shapes and places of all stones for the pictures 0 to 130 (century 6; the guns fire from picture 0)"""
import sys; from things8 import *
from people8 import FIRE6
def sim():
    common.reset(); r=np.random.default_rng(12); P=np.array(WALL); a,b=P[1],P[2]; S_=[]
    ins=lambda u,z: GAP[0]<u<GAP[1]
    # the same stones as in the standing wall: the random row must run as in things8.wall
    for i in range(2):
        q=P[i],P[i+1]; o,mid,d,n,L=stones(*q,-1.,HI,r,skip=None if i==0 else None); cr=crown(q[0],d,n,L,HI,r)
    face=[(x,c[2]) for x,c in zip(mid,o) if ins((x[0][:2]-a)@d,x[0][2])]; M=[(c,ax,ay*1.25,az,t,0) for (c,ax,ay,az),t in face]; r=np.random.default_rng(77)
    o2,mid2,_,_,_=stones(a,b,-1.,HI,r); M+=[(c-np.r_[n*(TH-.5),0],ax,ay*1.2,az,t[2],1) for (c,ax,ay,az),t in zip(mid2,o2) if ins((c[:2]-a)@d,c[2])]
    for z in np.arange(-.2,HI-.9,1.15):      # the rubble inside
        for u in np.arange(GAP[0]+.5,GAP[1]-.3,1.25): s=r.uniform(.42,.56,3); M.append((np.array([*(a+d*(u+r.uniform(-.1,.1))-n*.16),z+.5]),np.r_[d*s[0],0],np.r_[n*s[1]*1.0,0],np.array([0,0,s[2]]),np.array([.30,.215,.14])*r.uniform(.8,1.15),2))
    for x in np.arange(GAP[0]+.5,GAP[1]+.3,2.0): M.append((np.array([*(a+d*x+n*(TH/2-.35)),HI+.62]),np.r_[d*.42,0],np.r_[n*.3,0],np.array([0,0,.62]),tint(r,1)[0],3))
    sc=bpy.context.scene; bpy.ops.rigidbody.world_add(); W=sc.rigidbody_world; W.substeps_per_frame=6; W.solver_iterations=12; sc.frame_start=0; sc.frame_end=130; W.point_cache.frame_start=0; W.point_cache.frame_end=130; sc.render.fps=24; col=bpy.data.collections.new('rb'); W.collection=col; G=lawn(6)
    def passive(o,shape='BOX'): col.objects.link(o); o.rigid_body.type='PASSIVE'; o.rigid_body.collision_shape=shape; o.rigid_body.friction=.9
    X,Y=np.meshgrid(np.linspace(-75,-5,120),np.linspace(-160,-90,120),indexing='ij'); g=common.link(bpy.data.objects.new('g',field.mesh('g',np.stack([X,Y,G.height(X,Y)],-1).reshape(-1,3),field.quads(120,120)[:,::-1]))); hz=float(np.median(G.height(np.linspace(-46,-34,12),np.linspace(-118,-128,12)))); print('ground',hz,X.size and [round(float(q),2) for q in G.height(np.array([-36.,-42,-46,-38]),np.array([-118.,-115,-124,-110]))]); bpy.ops.mesh.primitive_cube_add(size=1,location=(-46,-128,hz-3)); q=bpy.context.object; q.scale=(240,240,6); bpy.ops.object.transform_apply(location=False,rotation=False); passive(q)
    for i,rad in ((1,4.2),(2,4.4)): bpy.ops.mesh.primitive_cylinder_add(radius=rad*.98,depth=16,location=(*P[i],7.5)); passive(bpy.context.object,'CONVEX_HULL')
    B=[]; mu=(GAP[0]+GAP[1])/2
    for j,(c,ax,ay,az,t,k) in enumerate(M):
        V,F=box(np.zeros(3),ax,ay,az); V*=.93; o=common.link(bpy.data.objects.new('s%d'%j,field.mesh('s%d'%j,V,F))); o.location=c; col.objects.link(o); q=o.rigid_body; q.type='ACTIVE'; q.collision_shape='BOX'; q.mass=max(20,8*2400*np.linalg.norm(ax)*np.linalg.norm(ay)*np.linalg.norm(az)); q.friction=.75; q.restitution=.03; q.linear_damping=.28; q.angular_damping=.25; q.collision_margin=.01
        u=(c[:2]-a)@d; z=c[2]; far=math.hypot((u-mu)/1.15,(z-4.6)/1.0); rel=16+far*2.1+r.uniform(0,1.6)+(1.5 if k==1 else 0); rel=int(round(rel)); out=(1.15 if k==0 else .5 if k==2 else .3)*math.exp(-(far/5.)**2)+.10; q.kinematic=True; o.keyframe_insert('location',frame=max(rel-4,0)); q.keyframe_insert('kinematic',frame=0)
        if c[2]-abs(az[2])<.15: B.append(o); continue
        q.keyframe_insert('kinematic',frame=rel); o.location=np.asarray(c)+np.r_[n*out*.17,0]; o.keyframe_insert('location',frame=rel); o.rotation_euler=(0,0,0); q.kinematic=False; q.keyframe_insert('kinematic',frame=rel+1); B.append(o)
    R=[]
    for f in range(0,131): sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); R.append([np.array(o.evaluated_get(dg).matrix_world) for o in B])
    R=np.array(R,'f'); p0=R[:1,:,:3,3]; e=R[:,:,:3,3]-p0; h=np.linalg.norm(e[...,:2],axis=-1,keepdims=True); e[...,:2]*=9*(1-np.exp(-h/9))/np.maximum(h,1e-6); e[...,2]=np.where(e[...,2]>0,np.minimum(e[...,2],.25*e[...,2]+.05),e[...,2]); R[:,:,:3,3]=p0+e      # a stone that the others push too hard is held back
    np.savez_compressed(os.path.join(field.TMP,'fall8.npz'),M=R,V=np.array([box(np.zeros(3),ax,ay,az)[0] for _,ax,ay,az,_,_ in M],'f'),C=np.array([m[4] for m in M],'f'),K=np.array([m[5] for m in M])); print('stones',len(M),'still at 0:',np.abs(R[0,:,:3,3]-np.array([m[0] for m in M])).max(),'lowest at 80',R[80,:,2,3].min(),'mean height',[round(float(R[q,:,2,3].mean()),2) for q in (0,20,30,40,50,60,80,110)])
if __name__=='__main__': sim()
