"""Land, morning mist, sky and the waiting host for scenes 3 and 11 of "The Drum".
Mist is one formula: thin air everywhere and a layer that lies on the plain and thins upwards, worked out along each line of sight (camera rays only), so it costs no volume and no noise.
Direction in both scenes: the camera looks towards -Y; right in the picture is -X; the sun stands at the left."""
import sys,os,math; _h=os.path.dirname(os.path.abspath(__file__)); _r=os.path.join(_h,'..','..','..')
for p in (os.path.join(_h,'scene2','scripts'),os.environ.get('SCENE2','')):      # young rider, horse, dawn: made by the laptop
    if os.path.exists(os.path.join(p,'stand.py')): RIDER=p
sys.path[:0]=[_h,RIDER]
import bpy, numpy as np
from mathutils import Vector, Matrix
import common, hair, skin
from skin import NT
TMP=common.TMP
class Air:
    """sun: direction to the sun; far: metres of clear air; mist: how thick the layer is at its foot (1/m); high: metres in which it thins; foot: height of the plain; low, mid, top: colours of the sky"""
    def __init__(s,sun,**k): s.sun=np.array(sun,float)/np.linalg.norm(sun); s.t=0.; s.__dict__.update({**dict(far=900.,mist=.010,high=3.,foot=0.,low=(.66,.47,.36),mid=(.40,.41,.47),top=(.13,.20,.36),glow=1.,sky=1.,disc=30.,cloud=.5,start=2.6,patch=.75,mistcol=(1.,.93,.86)),**k})
    def colour(s,N,d,ground=False):
        e=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs[2]; e=N.math('MAXIMUM',e,0); dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='DOT_PRODUCT').outputs[1],0)
        c=N.mix(N.rng(e,0,.16,0,1,True),s.low,s.mid); c=N.mix(N.rng(e,.10,.62,0,1,True),c,s.top); c=N.mix(N.rng(dt,.15,.95,.55,0,True),c,N.mix(1,c,(.70,.80,1.02),'MULTIPLY')); add=lambda c,f,q: N.mix(1,c,N.mix(1,q,f,'MULTIPLY'),'ADD'); g=lambda n,k: N.math('MULTIPLY',N.math('POWER',dt,n),k*s.glow)
        c=add(c,g(7,.42),(1.,.55,.24)); c=add(c,g(45,.55),(1.,.62,.28)); c=add(c,g(420,.9),(1.,.74,.42))
        return c
    def world(s):
        w=bpy.data.worlds.new('morning'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); N=NT(w); d=N.add('ShaderNodeTexCoord').outputs[0]; c=s.colour(N,d); e=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs[2]
        q=N.add('ShaderNodeVectorMath',{0:N.scale(d,(1.6,1.6,11)),1:(.010*s.t,.004*s.t,0)},operation='ADD').outputs[0]; n=N.noise(q,1.9,8,.62,.5); k=N.math('MULTIPLY',N.rng(n,.50,.74,0,s.cloud,True),N.math('MULTIPLY',N.rng(e,.015,.09,0,1,True),N.rng(e,.35,.85,1,.25,True))); lit=N.mix(N.rng(N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='DOT_PRODUCT').outputs[1],.55,1.,0,1,True),(.62,.52,.52),(1.45,.88,.50)); c=N.mix(k,c,lit)
        if s.disc:
            dt=N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='DOT_PRODUCT').outputs[1]; r=math.cos(math.radians(.42)),math.cos(math.radians(.36)); c=N.mix(1,c,N.mix(1,(1.,.72,.36),N.math('MULTIPLY',N.rng(dt,r[0],r[1],0,1),N.math('MULTIPLY',N.add('ShaderNodeLightPath').outputs[0],s.disc)),'MULTIPLY'),'ADD')
        N.set(N.add('ShaderNodeOutputWorld'),0,N.add('ShaderNodeBackground',{0:c,1:s.sky})); return w
    def through(s,N,shader,thin=1.,layer=True):
        """the shader as one sees it through air and mist"""
        P=N.add('ShaderNodeNewGeometry').outputs[0]; dist=N.add('ShaderNodeCameraData').outputs[2]; dist=N.math('MAXIMUM',N.math('SUBTRACT',dist,s.start),0); tau=N.math('DIVIDE',dist,s.far)
        zc=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeVectorTransform',{0:(0,0,0)},vector_type='POINT',convert_from='CAMERA',convert_to='WORLD').outputs[0]}).outputs[2]; zp=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]
        if layer:
            ex=lambda z: N.math('EXPONENT',N.math('DIVIDE',N.math('SUBTRACT',s.foot,N.math('MAXIMUM',z,s.foot-1)),s.high)); dz=N.math('SUBTRACT',zc,zp); sg=N.math('ADD',N.math('MULTIPLY',N.math('GREATER_THAN',dz,0),.04),-.02); dz=N.math('ADD',dz,sg); m=N.math('ABSOLUTE',N.math('DIVIDE',N.math('MULTIPLY',N.math('SUBTRACT',ex(zp),ex(zc)),s.high),dz)); q=N.add('ShaderNodeVectorMath',{0:N.scale(P,(.011,.017,.05)),1:(.012*s.t,.005*s.t,0)},operation='ADD').outputs[0]; n=N.rng(N.noise(q,1.,4,.55),.30,.70,1-s.patch,1+s.patch,True); n=N.mix(N.rng(dist,350,900,0,1,True),n,1.); tau=N.math('ADD',tau,N.math('MULTIPLY',N.math('MULTIPLY',m,N.math('MULTIPLY',dist,s.mist)),n))
        f=N.math('SUBTRACT',1,N.math('EXPONENT',N.math('MULTIPLY',tau,-thin))); I=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeNewGeometry').outputs[4],1:(-1,-1,0)},operation='MULTIPLY').outputs[0]; d=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:I},operation='NORMALIZE').outputs[0],1:(0,0,.03)},operation='ADD').outputs[0]; c=N.mix(1,s.colour(N,d),s.mistcol,'MULTIPLY'); f=N.math('MULTIPLY',f,N.add('ShaderNodeLightPath').outputs[0])
        return N.add('ShaderNodeMixShader',{0:f,1:shader,2:N.add('ShaderNodeEmission',{0:c,1:s.sky})})
    def veil(s,mats,thin=1.,layer=True):
        for m in mats:
            if not m or not m.node_tree or m.get('air'): continue
            N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; o=next((n for n in N.n if n.type=='OUTPUT_MATERIAL'),None)
            if o and o.inputs[0].links: l=o.inputs[0].links[0].from_socket; N.set(o,0,s.through(N,l,thin,layer).outputs[0]); m['air']=1
def mesh(name,V,F,mats=(),smooth=True,**at):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f'); F=np.asarray(F,'i4'); n=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,n,dtype='i4')); me.update(calc_edges=True); smooth and me.shade_smooth(); [me.materials.append(m) for m in mats]
    for k,a in at.items(): a=np.asarray(a,'f'); a.ndim==1 and me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',a); a.ndim==2 and me.attributes.new(k,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[a,np.ones(len(a),'f')].astype('f').ravel())
    return me
def quads(a,b): i=np.arange(a*b).reshape(a,b); return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
# ---- the host
def hostmat(air):
    N=NT(bpy.data.materials.new('host')); c=N.attr('c').outputs[0]; g=N.attr('g').outputs['Fac']; r=N.add('ShaderNodeObjectInfo').outputs['Random']; r2=N.math('FRACT',N.math('MULTIPLY',r,17.31)); P=N.add('ShaderNodeTexCoord').outputs[3]; k=N.rng(N.noise(P,38,4,.6),.3,.7,.72,1.22); cloth=N.math('MULTIPLY',N.math('LESS_THAN',g,.1),1.); h=N.add('ShaderNodeHueSaturation',{'Hue':N.rng(r,0,1,.478,.522),'Saturation':N.rng(r2,0,1,.55,1.05),'Value':N.math('MULTIPLY',k,N.rng(r2,0,1,.70,1.20)),'Color':c}).outputs[0]
    iron=N.math('MULTIPLY',N.math('GREATER_THAN',g,.1),N.math('LESS_THAN',g,.5)); iron=N.math('MULTIPLY',iron,N.rng(N.add('ShaderNodeCameraData').outputs[2],30,130,1,.12)); hide=N.math('MULTIPLY',N.math('GREATER_THAN',g,.75),N.math('LESS_THAN',g,.9)); b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(cloth,N.mix(1,c,k,'MULTIPLY'),h),'Roughness':N.math('SUBTRACT',.82,N.math('MULTIPLY',iron,.34)),'Metallic':N.math('MULTIPLY',iron,.9),'Sheen Weight':.10,'Normal':N.mix(hide,N.bump(N.noise(N.scale(P,(1.,1.,.28)),19,4,.6),.030,.8),N.bump(N.math('ADD',N.noise(N.scale(P,(1.,1.,2.6)),7,6,.7),N.math('MULTIPLY',N.noise(P,38,4,.7),.35)),.055,1.))}); N.out(b); air.veil([N.m]); return N.m
class Host:
    def __init__(s,air,t):
        f=os.path.join(TMP,'host.npz')
        if not os.path.exists(f): raise SystemExit('first: python host.py')
        s.z=np.load(f); s.m=hostmat(air); s.t=t; s.have={}; s.names={k[:-2] for k in s.z.files}; s.spots=[]
    def at(s,name,k):
        """the shape of this figure at its own picture k (waiting beasts glide between the kept moments; walkers have 24 moments, a loop)"""
        if (name,k) in s.have: return s.have[name,k]
        if name not in s.__dict__: s.__dict__[name]=[s.z[name+q] for q in ('_v','_o','_f','_c','_g')]
        v,o,F,c,g=s.__dict__[name]; n=len(v); u=lambda a: a.astype('f')*o[3]+o[:3]
        if n==1: V=u(v[0])
        elif n==24: V=u(v[int(k)%24])
        else: q=abs((k/6)%(2*n-2)-(n-1)); q=n-1-q; a=min(int(q),n-2); w=q-a; w=w*w*(3-2*w) if False else w; V=u(v[a])*(1-w)+u(v[a+1])*w
        if name[0] in 'fw': V[:,2]=np.maximum(V[:,2],.002)      # no spear goes into the ground
        s.have[name,k]=mesh(name,V,F,[s.m],c=c,g=g/6.); return s.have[name,k]
    def put(s,name,k,x,y,z,yaw,size=1.,lean=(0,0)):
        """yaw: degrees, 0 = towards -Y (into the picture)"""
        name[0]!='w' and s.spots.append((x,y))
        o=bpy.data.objects.new(name,s.at(name,k)); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw-90),4,'Z')@Matrix.Rotation(lean[0],4,'X')@Matrix.Rotation(lean[1],4,'Y')@Matrix.Scale(size,4); bpy.context.scene.collection.objects.link(o); return o
def crowd(r,x0,x1,y0,y1,gap=(.95,1.30),deep=1.35,loose=.16,miss=.07):
    """places of a company: rows that bend a little, uneven gaps, some places empty, the edge frayed"""
    out=[]; y=y0; bend=r.uniform(-.0035,.0035); w=x1-x0; ph=r.uniform(0,6)
    while y<y1:
        a,b=x0+r.uniform(-1.7,1.7),x1+r.uniform(-1.7,1.7); x=a+r.uniform(0,.8)
        while x<b:
            if r.random()>miss: out.append((x+r.normal(0,loose*.6),y+bend*(x-(x0+x1)/2)**2+.22*math.sin(x*.31+ph+y*.2)+r.normal(0,loose)))
            x+=r.uniform(*gap)*(1.9 if r.random()<.035 else 1)
        y+=deep*r.uniform(.85,1.2)*(1.8 if r.random()<.08 else 1)
    return out
# ---- far things
def treemesh(seed):
    """a neem or mango tree: trunk, limbs, a loose crown of leaf tufts"""
    r=np.random.default_rng(seed); V=[];F=[];C=[]; cnt=0
    def seg(a,b,r0,r1):
        nonlocal cnt
        d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[.3,.9,.2]); u/=np.linalg.norm(u); w=np.cross(d,u); an=np.arange(6)*np.pi/3; V.extend([a+r0*(np.outer(np.cos(an),u)+np.outer(np.sin(an),w)),b+r1*(np.outer(np.cos(an),u)+np.outer(np.sin(an),w))]); C.append(np.tile((.055,.040,.028),(12,1))); F.extend((cnt+i,cnt+(i+1)%6,cnt+6+(i+1)%6,cnt+6+i) for i in range(6)); cnt+=12
    def leaves(p,rad,n):
        nonlocal cnt
        d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; q=p+d*rad*[1,1,.62]*r.uniform(.45,1.,(n,1)); a=r.normal(0,1,(n,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,r.normal(0,1,(n,3))); b/=np.linalg.norm(b,axis=1)[:,None]; l=r.uniform(.10,.20,(n,1)); V.append(np.stack([q-a*l,q+b*l*.45,q+a*l,q-b*l*.45],1).reshape(-1,3)); c=np.array((.040,.055,.018))*r.uniform(.6,1.5,(n,1))*(.65+.5*(d[:,2:]*.5+.5)); C.append(np.repeat(c,4,0)); F.extend((cnt+4*i,cnt+4*i+1,cnt+4*i+2,cnt+4*i+3) for i in range(n)); cnt+=4*n
    def grow(p,d,l,q,k):
        e=p+d*l; m=(p+e)/2+r.normal(0,.05,3)*l; seg(p,m,q,q*.86); seg(m,e,q*.86,q*.68)
        if k<=1: leaves(e,r.uniform(.75,1.25),300)
        if k==0: return
        for _ in range(int(r.integers(3,5))): f=d*.75+r.normal(0,.55,3)+[0,0,.12]; f/=np.linalg.norm(f); grow(e,f,l*r.uniform(.62,.88),q*.60,k-1)
    grow(np.array([0,0,-.3]),np.array([r.normal(0,.10),r.normal(0,.10),1.]),r.uniform(1.9,2.6),.26,3); return np.vstack(V),np.array(F),np.vstack(C)
def leafmat(air):
    N=NT(bpy.data.materials.new('leaf')); c=N.attr('c').outputs[0]; N.out(N.add('ShaderNodeMixShader',{0:.35,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.7}),2:N.add('ShaderNodeBsdfTranslucent',{0:c})})); air.veil([N.m]); return N.m
def trees(air,places,seed=3,kinds=4):
    m=leafmat(air); T=[mesh('tree%d'%i,*(lambda q:(q[0],q[1],[m],False))(treemesh(seed+i)),c=treemesh(seed+i)[2]) for i in range(kinds)]; r=np.random.default_rng(seed)
    for x,y,z,s in places: o=common.link(bpy.data.objects.new('tree',T[int(r.integers(0,kinds))])); o.location=(x,y,z); o.rotation_euler=(0,0,r.uniform(0,6.28)); o.scale=(s*r.uniform(.9,1.2),s*r.uniform(.9,1.2),s)
def fort(air,at,yaw,scale=1.,thin=1.):
    """the great fort on its hill, as city.py built it for the opening; the lamps are out, it is day"""
    with bpy.data.libraries.load(os.path.join(_r,'tools','film','greatfort.blend')) as (a,b): b.objects=a.objects
    M=Matrix.Translation(at)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(scale,4); new=[]
    for o in b.objects: bpy.context.scene.collection.objects.link(o); o.matrix_world=M@o.matrix_world; new.append(o)
    for m in {m for o in new for m in o.data.materials}:
        if m.name.split('.')[0]=='lamp_windows': m.use_nodes=True; m.node_tree.nodes.clear(); N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.020,.016,.014),'Roughness':.4}))
    air.veil([m for o in new for m in o.data.materials],thin); return new
def wisps(air,places,t,seed=1,flat=False):
    """drifting shreds of mist: upright sheets, densest near their foot, soft at every edge, seen by the camera only.  places: (x, y, z of the foot, width, height, strength)"""
    for i,(x,y,z,w,h,k) in enumerate(places):
        N=NT(bpy.data.materials.new('wisp%d'%i)); u=N.add('ShaderNodeTexCoord').outputs[2]; s=N.add('ShaderNodeSeparateXYZ',{0:u}).outputs; q=N.add('ShaderNodeVectorMath',{0:N.scale(u,(w/h*.16,1.25,1) if flat else (w/h*.55,1.,1)),1:(t*.010*(1+.3*(i%3))+i*3.7+seed,t*.006,i*1.3)},operation='ADD').outputs[0]; n=N.rng(N.noise(q,2.3,4 if flat else 6,.46 if flat else .58,.12 if flat else .6),.30 if flat else .36,.76 if flat else .72,0,1,True); e=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(s[0],0,.25,0,1,True),N.rng(s[0],.75,1,1,0,True)),N.math('MULTIPLY',N.rng(s[1],.02,.34,0,1,True),N.math('POWER',N.rng(s[1],.20,1,1,0,True),1.3))); a=N.math('MULTIPLY',N.math('MULTIPLY',n,e),k)
        I=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeNewGeometry').outputs[4],1:(-1,-1,0)},operation='MULTIPLY').outputs[0]; d=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:I},operation='NORMALIZE').outputs[0],1:(0,0,.03)},operation='ADD').outputs[0]; c=N.mix(1,air.colour(N,d),tuple(1.08*q_ for q_ in air.mistcol),'MULTIPLY'); N.out(N.add('ShaderNodeMixShader',{0:a,1:N.add('ShaderNodeBsdfTransparent'),2:N.add('ShaderNodeEmission',{0:c,1:air.sky})}))
        me=mesh('wisp',[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],[N.m],False); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); o=common.link(bpy.data.objects.new('wisp',me)); o.location=(x,y,z); o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
def grass(air,P,length,seed,t,col=((.14,.13,.050),(.34,.27,.12)),wind=1.,rad=.0011):
    """blades standing at the points P (n,3), bending in the wind"""
    r=np.random.default_rng(seed); n=len(P); az=r.uniform(0,6.28,n); le=length*r.uniform(.45,1.25,n); op=r.uniform(.05,.55,n); u=np.linspace(0,1,6)[None,:,None]; d=np.stack([np.cos(az),np.sin(az),0*az],1)[:,None]; gust=wind*(.10+.09*np.sin(1.9*t+P[:,0]*.9+P[:,1]*.5)+.05*np.sin(4.3*t+P[:,0]*2.7+az)); Q=P[:,None]+d*(op*le)[:,None,None]*u**1.8+np.array([-1.,.15,0])*(gust*le)[:,None,None]*u**2+np.array([0,0,1.])*(le[:,None,None]*(u-.22*op[:,None,None]*u**2))
    M=NT(bpy.data.materials.new('grass')); i=M.add('ShaderNodeHairInfo'); c=M.mix(i.outputs['Random'],*col); M.out(M.add('ShaderNodeMixShader',{0:.45,1:M.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.6}),2:M.add('ShaderNodeBsdfTranslucent',{0:c})})); air.veil([M.m]); hair.curves('grass',Q,rad*r.uniform(.6,1.3,n),M.m,.15)
def finish(a,b,ln,fs,focus,w,spp,out,seed,expo,look='AgX - Medium High Contrast',noise=.015,part=True,clamp=0.):
    common.camera(tuple(a),tuple(b),ln,fstop=fs,focus=tuple(focus)); sc=common.setup((w,round(w*9/16/2)*2),spp,noise)
    if part and os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))
    c=sc.cycles; c.seed=seed; c.max_bounces=6; c.transparent_max_bounces=int(os.environ.get('SHEER',24)); c.sample_clamp_indirect=4; c.sample_clamp_direct=clamp; c.denoising_prefilter='ACCURATE'; sc.view_settings.look=look; sc.view_settings.exposure=expo; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out)
    if os.environ.get('STATS'): bpy.app.handlers.render_stats.append(lambda *a: print('STATS',a[0] if isinstance(a[0],str) else a,flush=True))
    __import__("cardlock").render()
def tidy():
    """gives the memory of the finished picture back, so that a long row of pictures does not grow"""
    import gc; common.reset(); gc.collect()
    try: import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0)
    except OSError: pass
def peak():
    try: import resource; return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576,1)
    except ImportError: return '?'      # Windows
def film(draw):
    """python sceneN.py first last width samples folder [step]"""
    import time; a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time()
        if os.path.exists(o): continue
        draw(i/24,w,spp,o+'.part.png',i+500,float(os.environ.get('STRANDS',1))); os.replace(o+'.part.png',o); tidy(); print('PICTURE',i,'seconds',round(time.time()-t0),'most memory',peak(),'GB',flush=True)
