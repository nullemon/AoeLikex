"""Version 5, Director's Cut: the land of the sunrise scene (scene3.py: same hill, fort, trees and camera) by night, without people.
    python nightland.py t width samples folder what...      t: time of the scene 3 camera (14 = end, 10 = begin)
what: moon (moonlight, sky light, mist), fire (only torches and lit windows), deep (distance to the camera), day (check only), grass:a:b (the near grass, pictures a..b-1, with alpha)
Linear EXR with alpha; film.py puts sky, moving mist, flicker and flag together. SCENE2 = folder with an empty stand.py, HERO_TMP, HERO_GPU=0."""
import sys,os,math,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','..','men','scripts')]
sys.path[:0]=[os.environ['SCENE2']]
import mh
import scene3 as S, field, fort, common, bpy, numpy as np
from mathutils import Vector
from skin import NT
from scipy.spatial import cKDTree
T0=time.time(); say=lambda *a: print(round(time.time()-T0),*a,flush=True)
t,w,spp,out=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; WHAT=sys.argv[5:]; os.makedirs(out,exist_ok=True)
MOON=np.array([.95,.12,.62]); MOON/=np.linalg.norm(MOON)      # from the left, high: every wall gets a light and a dark side
common.reset(); only=all(x.startswith('grass') for x in WHAT)
air=field.Air(MOON,foot=S.FOOT,mist=.0050,high=3.2,far=2600,start=5.,disc=0.,cloud=0.,glow=0.,low=(.060,.092,.155),mid=(.030,.050,.095),top=(.012,.022,.050),mistcol=(.95,1.,1.05)); air.t=3.; air.world(); sc=bpy.context.scene
def tufts(tm,strands=1.):
    r=np.random.default_rng(9); L=[]
    for n,far,ln,sd,rad in ((170000,9.5,.12,4,.0012),(26000,16,.27,5,.0011),(90000,9.,.115,41,.0012),(15000,9.,.24,42,.0011)):
        g=r.random((int(n*strands),2)); f=.5+far*g[:,0]**.85; x=.4+(g[:,1]-.5)*2*(1.5+f*.95); k=np.sin(x*1.9+f*.7)+np.sin(x*.8-f*1.6)+r.normal(0,.9,len(x))>-.9 if sd<10 else np.sin(x*1.9+f*.7)+np.sin(x*.8-f*1.6)+r.normal(0,.55,len(x))<-.45
        P=np.c_[x,-f,0*x][k]; P[:,2]=S.land(P[:,0],P[:,1])-.01; L.append(field.grass(air,P,ln,sd,tm,((.10,.105,.035),(.30,.25,.10)),1.,rad))
a,b,ln=S.camera(t); cam=common.camera(tuple(a),tuple(b),ln,fstop=5.6,focus=(0,-26,-5.)); common.setup((w,round(w*9/16/2)*2),spp,.02); c=sc.cycles; c.max_bounces=5; c.transparent_max_bounces=16; c.sample_clamp_indirect=3; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
I=sc.render.image_settings; I.file_format='OPEN_EXR'; I.color_mode='RGBA'; I.color_depth='16'; sc.render.use_persistent_data=True
def shoot(name): sc.render.filepath=os.path.abspath(f'{out}/{name}.exr'); bpy.ops.render.render(write_still=True); say('drawn',name)
moon=common.light('SUN',2.6,(.60,.76,1.),tuple(MOON*50),(0,0,0),math.radians(.6))
if not only:
    S.ground(air); F=S.hill(); F.build(air,0.); say('fort stands')
    TR=[(x,y,float(S.land(x,y)),s) for x,y,s in ((-39,-58,1.5),(-52,-92,1.7),(66,-96,1.6),(78,-72,1.4),(-88,-128,1.9),(98,-150,1.8),(34,-205,1.8),(-104,-190,1.7),(-20,-262,1.9),(120,-240,2.),(-150,-250,2.),(70,-300,2.),(-70,-330,2.),(160,-330,2.1),(-180,-380,2.2),(-230,-470,2.4),(190,-450,2.3),(110,-540,2.4),(-170,-620,2.4),(60,-640,2.5),(250,-640,2.6))]; field.trees(air,TR)
    field.wisps(air,[(10,-210,S.FOOT,420,13,.35),(-20,-330,S.FOOT-.5,620,12,.40),(-60,-478,S.FOOT-.5,1000,22,.75)],3.,1,True)
    # torches: on the walls where the camera sees them, along the road, before the gate
    dg=bpy.context.evaluated_depsgraph_get(); rng=np.random.default_rng(3); M=np.array(F.M); W=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]; eye=np.array(a); fires=[]; A=[]
    hid=[o for o in sc.objects if o.name.startswith('wisp')]; [setattr(o,'hide_viewport',True) for o in hid]; dg.update()
    import bpy_extras.object_utils as bu
    def ray(p,d): h=sc.ray_cast(dg,Vector(p),Vector(d)); return (np.array(h[1]),np.array(h[2]),h[4].name if h[4] else '') if h[0] else None
    import colorsys
    bpy.context.view_layer.update(); f_=(b-a)/np.linalg.norm(b-a); rt=np.cross(f_,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,f_); k=ln/36*2
    def pix(u,v): d=f_+rt*((u-960)/960/k)-up*((v-540)/960/k); return d/np.linalg.norm(d)
    # seen from the camera: the top of the wall in each direction, a torch a few metres below it
    def top(u,v0=120,v1=330,st=2):
        for v in np.arange(v0,v1,st):
            h=ray(a,pix(u,v))
            if h is not None and h[2].startswith('fort') and h[0][1]>-1200: return v,h
    sky=[]
    for u in np.arange(700,1560,3.): q=top(u); sky.append((u,q[0] if q else np.nan,*(q[1][0] if q else (np.nan,)*3)))
    sky=np.array(sky); np.save(out+'/skyline.npy',sky); say('wall seen from',np.nanmin(sky[~np.isnan(sky[:,1]),0]),'to',np.nanmax(sky[~np.isnan(sky[:,1]),0]),'highest',np.nanmin(sky[:,1]))
    ok=sky[~np.isnan(sky[:,1])]; u=ok[0,0]+10
    while u<ok[-1,0]-6:
        v=np.interp(u,ok[:,0],ok[:,1]); h=ray(a,pix(u,v+rng.uniform(13,20)))
        if h and h[2].startswith('fort'): d=(a-h[0]); d/=np.linalg.norm(d); fires.append((h[0]+d*1.7,1.)); 
        u+=rng.uniform(24,44)
    for u,v,z in [(u,v,1.) for u in np.arange(930,1330,46.) for v in (300,)]:      # half way up the great wall: the lower gallery
        h=ray(a,pix(u+rng.uniform(-12,12),v+rng.uniform(-6,6)))
        if h and h[2].startswith('fort'): d=(a-h[0]); d/=np.linalg.norm(d); fires.append((h[0]+d*1.7,.8))
    n0=len(fires); wy=F.way
    for i in range(20,900,34): p=W(wy[i])+np.array([0,0,3.2]); fires.append((p,.35))
    say('torches on the walls',n0,'on the road',len(fires)-n0)
    E=NT(bpy.data.materials.new('flame')); E.out(E.add('ShaderNodeEmission',{0:(1.,.42,.10),1:60.})); E.m.diffuse_color=(1,0,0,1)
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.55); me=bpy.data.meshes.new('flame'); bm.to_mesh(me); me.materials.append(E.m); FO=[]; PX=[]
    for p,s in fires:
        o=common.link(bpy.data.objects.new('flame',me)); o.location=p; o.scale=(s**.5,)*3; o.visible_diffuse=o.visible_glossy=o.visible_shadow=False; L=bpy.data.lights.new('f','POINT'); L.energy=9000*s; L.color=(1.,.50,.17); L.shadow_soft_size=.5; q=common.link(bpy.data.objects.new('f',L)); q.location=p; FO+=[o,q]; d=p-a; PX.append((960+960*k*(d@rt)/(d@f_),540-960*k*(d@up)/(d@f_),s))
    np.save(out+'/torches.npy',np.array(PX)); [setattr(o,'hide_viewport',False) for o in hid]
    win=[m for m in bpy.data.materials if m.name.split('.')[0]=='lamp_windows']; say('windows',len(win))
    for m in win: N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; N.n.clear(); e=N.add('ShaderNodeEmission',{0:(1.,.50,.17),1:5.}); e.name='lamp'; N.out(e)
airs=lambda: [(n,x) for m in [*bpy.data.materials,sc.world] if m.node_tree and m.name not in('flame','lamp_windows') for n in m.node_tree.nodes if n.type in('EMISSION','BACKGROUND') and n.name!='lamp' for x in [n.inputs[1]]]
for x in WHAT:
    if x=='moon':
        for o in FO: o.hide_render=True
        for m in win: m.node_tree.nodes['lamp'].inputs[1].default_value=0
        shoot('moon')
        for o in FO: o.hide_render=False
        for m in win: m.node_tree.nodes['lamp'].inputs[1].default_value=5.
    if x=='fire':
        old=[(s,s.default_value) for _,s in airs()]; moon.hide_render=True
        for s,_ in old: s.default_value=0
        shoot('fire'); moon.hide_render=False
        for s,v in old: s.default_value=v
    if x=='deep':
        N=NT(bpy.data.materials.new('deep')); N.out(N.add('ShaderNodeEmission',{0:N.add('ShaderNodeCameraData').outputs[1],1:1.})); vl=bpy.context.view_layer; vl.material_override=N.m; q=(c.samples,c.use_denoising); c.samples=8; c.use_denoising=False; c.use_adaptive_sampling=False; I.color_depth='32'; hid=[o for o in sc.objects if o.name.startswith('wisp')]; [setattr(o,'hide_render',True) for o in hid]; cam.data.dof.use_dof=False; shoot('deep'); cam.data.dof.use_dof=True; vl.material_override=None; c.samples,c.use_denoising=q; c.use_adaptive_sampling=True; I.color_depth='16'; [setattr(o,'hide_render',False) for o in hid]
    if x.startswith('grass'):
        _,i0,i1=x.split(':'); hide=[o for o in sc.objects if o.type not in('CAMERA','LIGHT')]; [setattr(o,'hide_render',True) for o in hide]; sc.render.use_persistent_data=False
        if os.environ.get('CROP'): sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_y=0; sc.render.border_max_y=float(os.environ['CROP'])
        for i in range(int(i0),int(i1)):
            if os.path.exists(f'{out}/g{i:03d}.exr'): continue
            n0=set(bpy.data.objects); tufts(i/24+10,float(os.environ.get('STRANDS',1))); c.seed=i; shoot('g%03d'%i)
            for o in set(bpy.data.objects)-n0: d=o.data; bpy.data.objects.remove(o); d.users==0 and bpy.data.batch_remove([d])
say('most memory',field.peak())
