"""Teeth and a soft light for the faces of men who shout."""
import bpy, numpy as np, mh, common, math
from skin import NT
def _tooth():
    m=bpy.data.materials.get('tooth')
    if m: return m
    N=NT(bpy.data.materials.new('tooth')); P=N.attr('across').outputs[2]; gap=N.math('PINGPONG',P,.5); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(gap,.0,.09),(.16,.09,.06),(.44,.36,.255)),'Roughness':.30})); return N.m
class Teeth:
    """the upper row of the body's own model (helper-upper-teeth), which is otherwise never drawn; fixed to the head, its edge a little below the upper lip"""
    def __init__(s,A,below=.0036,low=False):
        import cloth; s.A=A; v=np.asarray(A.rig.v,float); _,_,F,_,G=mh.load_obj(); F=[list(F[i]) for i,g in enumerate(G) if g==('helper-lower-teeth' if low else 'helper-upper-teeth')]; ix=np.unique(np.concatenate([np.array(f) for f in F])); new={int(k):i for i,k in enumerate(ix)}; X=v[ix].copy()
        s.lip=float(v[474,2])      # the lower edge of the upper lip, always this point
        s.X=X; s.info=(X.min(0).round(4),X.max(0).round(4),s.lip); X[:,2]+=s.lip-below-.0006-X[:,2].max() if low else s.lip-below-X[:,2].min()
        me=bpy.data.meshes.new('teeth'); me.from_pydata(X.tolist(),[],[[new[int(k)] for k in f] for f in F]); me.shade_smooth(); me.materials.append(_tooth()); at=me.attributes.new('across','FLOAT','POINT'); at.data.foreach_set('value',(np.arctan2(X[:,0],-(X[:,1]-X[:,1].max()))*.032/.0085).astype('f')); s.ob=bpy.data.objects.new('teeth',me); A.col.objects.link(s.ob)
    def put(s,t,blur):
        import move, shoot; j=s.A.rig.i['head']; h=.25/24
        def M(t): _,_,G,T=s.A.pose(t); m=np.eye(4); m[:3,:3]=move.qmat(G[j]); m[:3,3]=T[j]; return m
        shoot.key(s.ob,M(t-h),M(t),M(t+h),blur)
SHOW=('skin_','eye','cornea','iris','teeth','beard','moust','brow','lash','stub','nape','wind','crown')
class Fill:
    """a large soft lamp beside the camera that lights nothing but heads and hands: about half a stop, the sky and the clothes stay as they are"""
    def __init__(s,men,power,size=1.6):
        c=bpy.data.collections.new('faces')
        for A in men:
            for o in list(A.col.objects):
                if o.name.startswith(SHOW): c.objects.link(o)
        s.ob=common.light('AREA',power,(1.,.92,.83),(0,0,3),(0,0,0),size); s.ob.light_linking.receiver_collection=c; s.ob.visible_camera=False; s.power=power
    def put(s,cam,head,far=2.6):
        d=np.asarray(cam,float)-head; d[2]=0; d/=np.linalg.norm(d); p=head+d*far+[0,0,.45]; common.look(s.ob,tuple(p),tuple(head)); s.ob.data.energy=s.power*(far/2.6)**2
