"""Quick clay pictures of moving men, to judge the movement before any cloth.   Used by: python scene9.py clay / python scene10.py clay"""
import base, bpy, math, numpy as np, os
import mh, common
from mathutils import Vector
_F=None
def faces():
    global _F
    if _F is None: _,_,F,_,G=mh.load_obj(); _F=[F[i] for i,g in enumerate(G) if g=='body']
    return _F
def film(poses,times,cam,out,size=(400,226),cols=6,things=None,spp=6,ground=True):
    """poses: {name:(rig,colour,f(t)->(G,t arrays))}; cam(t)->(from,to,lens); things(t)->[(object,4x4)]"""
    from PIL import Image
    O={}
    for n,(r,c,f) in poses.items(): me=bpy.data.meshes.new(n); me.from_pydata(r.v[:13380].tolist(),[],faces()); me.shade_smooth(); me.materials.append(common.plain(n,c)); O[n]=common.link(bpy.data.objects.new(n,me))
    if ground: bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(common.plain('g',(.35,.27,.18)))
    common.testlight(); I=[]
    for t in times:
        for n,(r,c,f) in poses.items(): G,s=f(t); X=r.skin(r.v[:13380],G,s,r.idx[:13380],r.w[:13380]); O[n].data.vertices.foreach_set('co',X.astype('f').ravel()); O[n].data.update()
        for o,M in (things(t) if things else ()):
            from mathutils import Matrix; o.matrix_world=Matrix(np.asarray(M).tolist())
        a,b,l=cam(t); common.shot('clay.png',tuple(a),tuple(b),l,size,spp=spp); I.append(Image.open(common.TMP+'clay.png').convert('RGB'))
    rows=math.ceil(len(I)/cols); W=Image.new('RGB',(size[0]*cols,size[1]*rows))
    for i,q in enumerate(I): W.paste(q,(i%cols*size[0],i//cols*size[1]))
    W.save(out,quality=88)
