"""The waiting army behind the drummer (scene 1): dark men with spears in low mist, torches with a warm halo, a hint of the horizon.
    import backdrop; backdrop.army(t,camera(t))      instead of drummer.fires and scene1.torches
Nothing here lights the drummer or casts a shadow: all of it is seen by the camera only, so it costs next to nothing. Men: backdrop.npz (foot0..11 of drum/host.py)."""
import os, math, numpy as np, bpy
from mathutils import Matrix
import common
_h=os.path.dirname(os.path.abspath(__file__)); _Z={}
COOL=np.array([.0095,.0135,.0245]); WARM=np.array([1.,.26,.050])
def lone(o): o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False; return common.link(o)
def paint():
    """emission from the corner colours, see-through by their alpha"""
    m=bpy.data.materials.get('bd_mist')
    if m: return m
    m=bpy.data.materials.new('bd_mist'); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; c=n.new('ShaderNodeVertexColor'); c.layer_name='col'; e=n.new('ShaderNodeEmission'); tr=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); L.new(c.outputs[0],e.inputs[0]); L.new(c.outputs[1],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def grid(name,P,C):
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.vertices.add(a*b); me.vertices.foreach_set('co',P.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.update(calc_edges=True); q=me.color_attributes.new('col','FLOAT_COLOR','POINT'); q.data.foreach_set('color',C.astype('f4').ravel()); me.materials.append(paint()); return lone(bpy.data.objects.new(name,me))
def soft(u,v,s):
    """slow, soft noise 0..1"""
    r=np.random.default_rng(s); f=0; w=0
    for k in range(9): a=r.uniform(0,6.283); q=1.55**(k*.62); f=f+np.sin(q*(u*math.cos(a)+v*math.sin(a))+r.uniform(0,6.283))/q**.8; w+=1/q**.8
    return np.clip(.5+.9*f/w,0,1)
def fires(t):
    """x, depth, height, size, light now"""
    r=np.random.default_rng(7); L=[]
    for x,y,z,s in ((-9.6,14.5,2.25,1.25),(-4.6,23,2.2,1.0),(-14.5,27,2.4,1.15),(-23,38,2.4,1.2),(-10.5,41,2.2,.9),(-1.2,47,2.1,.95),(9.8,19.5,2.3,1.25),(16.5,24,2.2,.95),(13.0,36,2.5,1.1),(23,33,2.3,1.2),(30,52,2.4,1.1),(20,58,2.2,.95),(-31,60,2.5,1.1),(-17,66,2.2,.9),(11.5,62,2.3,1.0),(38,64,2.4,1.1),(6.6,30,2.15,.8)):
        w,p=r.uniform(5,9),r.uniform(0,6.283); u=r.random()<.35; f=1+(.20 if u else .08)*math.sin(t*w+p)+(.13 if u else .05)*math.sin(t*w*2.3+2*p)+.05*math.sin(t*21+p); L.append((x+.03*math.sin(t*3+p),y,z,s,f))
    return L
def glow(name,at,R,c,e,rot,k=2.):
    """a round light that melts into the night; added to what lies behind it"""
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; q=n.new('ShaderNodeTexCoord'); l=n.new('ShaderNodeVectorMath'); l.operation='LENGTH'; d=n.new('ShaderNodeMapRange'); d.interpolation_type='SMOOTHERSTEP'; d.inputs[1].default_value=0; d.inputs[2].default_value=1; d.inputs[3].default_value=1; d.inputs[4].default_value=0; p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=k; s=n.new('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=e
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*c,1); tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); o=n.new('ShaderNodeOutputMaterial'); L.new(q.outputs['Object'],l.inputs[0]); L.new(l.outputs['Value'],d.inputs[0]); L.new(d.outputs[0],p.inputs[0]); L.new(p.outputs[0],s.inputs[0]); L.new(s.outputs[0],em.inputs[1]); L.new(tr.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],o.inputs[0])
    a=np.linspace(0,2*math.pi,41)[:-1]; me=bpy.data.meshes.new(name); me.from_pydata([(math.cos(b),0,math.sin(b)) for b in a],[],[list(range(40))]); me.materials.append(m); o=lone(bpy.data.objects.new(name,me)); o.matrix_world=Matrix.Translation(at)@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((R[0],1,R[1],1)); return o
def shade():
    """a dark man: nearly black, the farther the more he takes the colour of the mist; a thin warm edge towards the nearest torch"""
    m=bpy.data.materials.new('bd_man'); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; A=lambda k: (lambda a:(setattr(a,'attribute_type','OBJECT'),setattr(a,'attribute_name',k),a)[2])(n.new('ShaderNodeAttribute')); g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(g.outputs['Normal'],d.inputs[0]); L.new(A('to').outputs['Vector'],d.inputs[1]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.15; r.inputs[2].default_value=1.; L.new(d.outputs['Value'],r.inputs[0]); x=n.new('ShaderNodeVectorMath'); x.operation='SCALE'; L.new(A('warm').outputs['Vector'],x.inputs[0]); L.new(r.outputs[0],x.inputs['Scale']); s=n.new('ShaderNodeVectorMath'); s.operation='ADD'; L.new(x.outputs[0],s.inputs[0]); L.new(A('base').outputs['Vector'],s.inputs[1]); e=n.new('ShaderNodeEmission'); L.new(s.outputs[0],e.inputs[0]); o=n.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0],o.inputs[0]); return m
ROWS=((14.5,8),(19.5,13),(26,17),(34,19),(44,21),(57,22))
def places():
    r=np.random.default_rng(23); P=[]
    for y0,n in ROWS:
        k=0; m_=max(4,n//4); mid=[(-1+2*(j+r.uniform(.15,.85))/m_)*y0*.70 for j in range(m_)]
        for _ in range(400):
            if k>=n: break
            x=mid[int(r.integers(len(mid)))]+r.normal(0,1.5+.02*y0); y=y0+r.normal(0,1.1+.02*y0); ax=-.40+.165*(y+2.5)      # ax: the line from the camera over his head
            if abs(x-ax)<.085*(y+2.5) or any((x-a)**2+(y-b)**2<.85**2 for a,b,*_ in P): continue
            P.append((x,y,int(r.integers(12)),-math.pi/2+r.normal(0,.28),r.uniform(.95,1.06))); k+=1
    return P
def army(t,cam):
    loc=np.array(cam[0],float); T=fires(t); tx=np.array([(q[0],q[1]) for q in T]); te=np.array([q[3]*q[4] for q in T])
    if not _Z: z=np.load(os.path.join(_h,'backdrop.npz')); _Z.update({k:z[k] for k in z.files})
    def warm(x,y,s): return sum(e*np.exp(-((x-a)**2+(1.7*(y-b))**2)/(2*(s*(1+.012*b))**2)) for (a,b),e in zip(tx,te))
    # men
    m=shade(); ME={}
    for i,(x,y,k,rz,s) in enumerate(places()):
        if k not in ME:
            V,F=_Z['foot%d_v'%k],_Z['foot%d_f'%k]; me=bpy.data.meshes.new('bd%d'%k); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); ME[k]=me
        o=lone(bpy.data.objects.new('bd_man',ME[k])); o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(rz+.012*math.sin(t*.9+i),4,'Z')@Matrix.Rotation(.006*math.sin(t*.7+i*1.7),4,'Y')@Matrix.Diagonal((s,s,s,1))
        d=tx-[x,y]; q=te/(1.5+(d**2).sum(1)); j=int(np.argmax(q)); v=np.array([d[j][0],d[j][1],.7]); v/=np.linalg.norm(v); f=min(1.,y/95); o['to']=[float(a) for a in v]; o['warm']=[float(a) for a in WARM*min(.075,.42*q[j])]; o['base']=[float(a) for a in COOL*(.08+.62*f)]
    # torches: a pole, a flame, a near and a wide halo
    pole=bpy.data.materials.new('bd_pole'); pole.use_nodes=True; b=pole.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.008,.006,1)
    for i,(x,y,z,s,f) in enumerate(T):
        rot=math.atan2(-(x-loc[0]),y-loc[1]); far=min(1.,y/90)
        me=bpy.data.meshes.new('bd_pole'); me.from_pydata([(-.018,0,0),(.018,0,0),(.022,0,z-.05),(-.022,0,z-.05)],[],[(0,1,2,3)]); me.materials.append(pole); o=lone(bpy.data.objects.new('bd_pole',me)); o.location=(x,y,0); o.rotation_euler=(0,.03*math.sin(i*2.1),rot)
        glow('bd_core%d'%i,(x,y-.02,z+.10*s),(.085*s,.20*s*(.92+.10*f)),(1,.42,.12),7.5*f*(1-.45*far),rot,1.2); glow('bd_halo%d'%i,(x,y+.05,z+.10*s),(.62*s,.66*s),(1,.27,.055),.50*f*(1-.3*far),rot,2.2); glow('bd_wide%d'%i,(x,y+.4,z-.25),(2.9*s,2.1*s),(1,.24,.050),.075*f,rot,1.8)
    # far camp: a few small groups of fires at the foot of the hills
    r=np.random.default_rng(5); V=[];F=[]
    for g in range(11):
        gx=r.uniform(-1,1); gy=r.uniform(95,230)
        for _ in range(int(r.integers(2,6))): y=gy+r.normal(0,9); x=gx*y*.78+r.normal(0,3.2); R=r.uniform(.10,.24)*(.6+y/220); z=1.1+r.uniform(-.5,1.0)+max(0,y-140)*.012; k=len(V); V+=[(x+R*math.cos(a),y,z+R*1.3*math.sin(a)) for a in np.linspace(0,2*np.pi,17)[:-1]]; F.append(list(range(k,k+16)))
    fm=bpy.data.materials.new('bd_far'); fm.use_nodes=True; b=fm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(1,.27,.05,1); b.inputs['Emission Strength'].default_value=1.5*(1+.05*math.sin(t*7)); me=bpy.data.meshes.new('bd_far'); me.from_pydata(V,[],F); me.materials.append(fm); lone(bpy.data.objects.new('bd_far',me))
    # mist: upright sheets between the rows, low, thicker towards the ground, warm about the torches; the last one lifts the horizon out of the night
    for i,(y,h,a) in enumerate(((11.5,.42,.30),(16.2,.55,.36),(22,.75,.40),(29.5,.95,.42),(38.5,1.25,.46),(50,1.7,.50),(74,2.9,.62))):
        X,Z=np.meshgrid(np.linspace(-1.05*y-6,1.05*y+6,260),np.linspace(0,1,30)**1.6*h*5); q=soft(X*.55/(1+.02*y)+.16*t,Z*1.4,30+i); al=a*np.exp(-(Z/(h*(.62+.85*q)))**1.35)*(.50+.60*q); C=COOL*(1.55+.60*i/6)+WARM*(.150*warm(X,y,2.7)*np.exp(-np.maximum(0,Z-2.4)/1.2))[...,None]; edge=np.clip(1-Z/(h*5),0,1); grid('bd_mist%d'%i,np.stack([X,np.full_like(X,y),Z],-1),np.dstack([C,np.clip(al*edge,0,1)]))
    # the ground: low mist lying over dark grass, with pools of light under the torches
    v=np.linspace(0,1,150)**1.8; Y,U=np.meshgrid(-4+v*94,np.linspace(-1,1,220),indexing='ij'); X=U*(1.05*np.maximum(Y,0)+7); q=soft(X*.42+.14*t,Y*.80,51); C=COOL*(.45+1.05*q)[...,None]+WARM*(.095*warm(X,Y,2.5)*(.45+.8*q))[...,None]; grid('bd_ground',np.stack([X,Y,np.full_like(X,.02)],-1),np.dstack([C,np.ones_like(X)]))
    r=np.random.default_rng(61); n=26000; y=1.6+r.random(n)**1.5*15; x=(r.random(n)*2-1)*(1.0*y+3); k=soft(x*.8,y*.8,62)>.30; x,y=x[k],y[k]; n=len(x); h=r.uniform(.05,.20,n); b=r.normal(0,.05,n)+.015*np.sin(t*1.3+x); w=.0045+.0006*y; V=np.stack([np.c_[x-w,y,0*x],np.c_[x+w,y,0*x],np.c_[x+b,y,h]],1).reshape(-1,3); F=np.arange(3*n).reshape(-1,3); me=bpy.data.meshes.new('bd_grass'); me.from_pydata(V.tolist(),[],F.tolist()); gm=bpy.data.materials.new('bd_grass'); gm.use_nodes=True; g=gm.node_tree.nodes['Principled BSDF']; g.inputs['Base Color'].default_value=(.004,.006,.003,1); g.inputs['Roughness'].default_value=1; g.inputs['Specular IOR Level'].default_value=0; me.materials.append(gm); lone(bpy.data.objects.new('bd_grass',me))
