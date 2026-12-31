"""Makes the man's body: shape -> mesh with UV, masks, armature and weights."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector
import mh
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def landmarks(v):
    L={}
    for s in 'lr':
        e=v[mh.group(f'helper-{s}-eye')]; c=(e.min(0)+e.max(0))/2; L[s+'eye']=c; L[s+'eyeR']=(e.max(0)-e.min(0))[0]/2
    L['mouth']=v[mh.group('joint-mouth')].mean(0); L['jaw']=v[mh.group('joint-jaw')].mean(0)
    b=v[:13380]; f=(np.abs(b[:,0])<.012)
    H=b[f&(b[:,2]>L['leye'][2]-.075)&(b[:,2]<L['leye'][2]-.01)]; L['nose']=H[H[:,1].argmin()]
    L['lip']=v[5342] ; L['headtop']=b[:,2].max()
    return L
def make(v,mat,name='body'):
    _,vt,F,T,G=mh.load_obj()
    keep=[i for i,g in enumerate(G) if g=='body']
    me=bpy.data.meshes.new(name); me.from_pydata(v[:13380].tolist(),[],[F[i] for i in keep]); me.update()
    uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',vt[np.concatenate([T[i] for i in keep])].astype('f').ravel())
    me.shade_smooth(); me.materials.append(mat)
    b=v[:13380]; me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',b.astype('f').ravel())
    L=landmarks(v); m=np.zeros((13380,4),'f'); m[:,3]=1
    n=L['nose']; d=lambda p,s: np.exp(-(((b-np.array(p))/np.array(s))**2).sum(1))
    ez=L['leye'][2]; ex=L['leye'][0]; ey=L['leye'][1]
    r=1.15*d(n+[0,.01,.005],(.021,.03,.024))+.8*(d((ex+.012,ey+.005,ez-.035),(.026,.05,.020))+d((-ex-.012,ey+.005,ez-.035),(.026,.05,.020)))+.7*d((0,ey-.01,ez+.055),(.05,.05,.025))
    for sx in (1,-1): r+=.95*d((sx*.078,ey+.095,ez-.01),(.016,.03,.035))
    g=np.zeros(len(b))
    for sx in (1,-1): g+=.95*d((sx*ex,ey-.012,ez-.012),(.020,.03,.009))+.6*d((sx*(ex-.014),ey-.01,ez-.004),(.008,.03,.012))+.7*d((sx*ex,ey-.01,ez+.012),(.022,.03,.008))
    head=b[:,2]>L['nose'][2]-.12
    m[:,0]=np.clip(r,0,1)*head; m[:,1]=np.clip(g,0,1)*head
    bz=smooth(-(b[:,2]-(n[2]-.004)),0,.02)*smooth(b[:,2],n[2]-.115,n[2]-.085)*smooth(-(b[:,1]-(ey+.085)),-.0,.02)
    m[:,2]=bz
    me.attributes.new('mask','FLOAT_COLOR','POINT').data.foreach_set('color',m.ravel())
    # where the fine lines run: angle and distance round the nearer eye, and how strong crow's feet, brow lines and lid lines are
    sx=np.where(b[:,0]>=0,1.,-1.); X=b[:,0]*sx-ex; Z=b[:,2]-ez; th=np.arctan2(Z,X); rr=np.hypot(X,Z)/L['leyeR']; fr=head*(b[:,1]<ey+.075)
    pol=np.stack([th,rr,b[:,2]-ez],1); q=np.zeros((len(b),4),'f'); q[:,3]=1; q[:,0]=fr*np.exp(-(th/.55)**2)*smooth(rr,1.15,1.5)*smooth(-rr,-3.0,-1.9); q[:,1]=fr*smooth(Z,.022,.034)*smooth(-np.abs(b[:,0]),-.055,-.03); q[:,2]=fr*np.exp(-((th+1.35)/.75)**2)*smooth(rr,1.0,1.2)*smooth(-rr,-2.1,-1.4)
    me.attributes.new('polar','FLOAT_VECTOR','POINT').data.foreach_set('vector',pol.astype('f').ravel()); me.attributes.new('lines','FLOAT_COLOR','POINT').data.foreach_set('color',q.ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o,L
def armature(v,name='rig'):
    B,W=mh.rig(v); a=bpy.data.armatures.new(name); o=bpy.data.objects.new(name,a); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    for k,b in B.items():
        e=a.edit_bones.new(k); e.head=b['head']; e.tail=b['tail']; e.roll=b['roll']
        if (e.tail-e.head).length<1e-3: e.tail=e.head+Vector((0,0,.01))
    for k,b in B.items():
        if b['parent']: a.edit_bones[k].parent=a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT'); return o,W
def bind(o,arm,W,index=None):
    """index: for a garment made from base vertices, which base vertex each one was"""
    inv={}
    if index is not None:
        for j,i in enumerate(index): inv.setdefault(int(i),[]).append(j)
    n=len(o.data.vertices)
    for k,w in W.items():
        vg=o.vertex_groups.new(name=k)
        for i,x in w:
            if index is None:
                if i<n: vg.add([i],x,'REPLACE')
            elif i in inv: vg.add(inv[i],x,'REPLACE')
    m=o.modifiers.new('rig','ARMATURE'); m.object=arm; m.use_deform_preserve_volume=True
