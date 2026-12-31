"""Draws the pictures of scene 9 and 10: the scene is built once, then set to every picture. Command line as in scene2c.py."""
import base, bpy, math, os, sys, time, importlib, numpy as np
from mathutils import Matrix, Vector
import common, world, ruin
from skin import NT
def setup(w,spp,expo,look='AgX - Medium High Contrast',blur=True):
    sc=common.setup((w,round(w*9/16/2)*2),spp,.015)
    if os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))
    c=sc.cycles; c.max_bounces=6; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.denoising_prefilter='ACCURATE'; sc.view_settings.look=look; sc.view_settings.exposure=expo; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.use_motion_blur=blur; sc.render.motion_blur_shutter=.5; sc.render.use_persistent_data=False; return sc
def sky(sun,cfg,fill=None):
    """what the sky gives as light is less than what one sees of it; mirrors (eyes) see less still"""
    w=world.world(sun,cfg); N=NT.__new__(NT); N.t=w.node_tree; N.n=w.node_tree.nodes; b=next(n for n in N.n if n.type=='BACKGROUND'); lp=N.add('ShaderNodeLightPath').outputs; f=fill if fill is not None else cfg.get('fill',.7); N.set(b,1,N.math('MULTIPLY',N.rng(lp[0],0,1,cfg['sky']*f,cfg['sky']),N.rng(lp[3],0,1,1,.35)))
def evening(sun,power=24.,clouds=.8,seed=5.,air=.32,fill=1.,warm=7600):
    """the sky of scenes 4 and 5 (tools/blender/opening_film.py): a real low sun, blue above, thin combed clouds. sun: bearing (0 = +X, 90 = +Y) and height in degrees. Gives the way to the sun"""
    sys.path.append(os.path.join(base.FILM,'..','blender')); [os.environ.pop(k,None) for k in ('W','H')]; import opening_film as OF; s=bpy.context.scene; w=bpy.data.worlds.new('sky'); s.world=w; w.use_nodes=True; t=w.node_tree; k=t.nodes.new('ShaderNodeTexSky'); OF.sky_like(k,sun,1.); bg=next(n for n in t.nodes if n.type=='BACKGROUND'); t.links.new(k.outputs[0],bg.inputs[0]); OF.thin_clouds(t,k,bg,clouds,seed); N=NT.__new__(NT); N.t=t; N.n=t.nodes; lp=N.add('ShaderNodeLightPath').outputs; N.set(bg,1,N.math('MULTIPLY',N.rng(lp[0],0,1,air*fill,air),N.rng(lp[3],0,1,1,.45)))
    e=math.radians(sun[1]); a=math.radians(sun[0]); q=math.exp(-.22/(math.sin(e)+.05)); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); common.light('SUN',power*q,(1,.50+.42*q,.20+.62*q),tuple(d*50),(0,0,0),math.radians(.9)); s.view_settings.use_white_balance=True; s.view_settings.white_balance_temperature=warm; return d
def sky_nodes(N,d,sun,cfg):
    """the colour of far air for the haze on things: warm towards the sun, blue away from it"""
    dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(sun)},operation='DOT_PRODUCT').outputs[1],0); return N.mix(N.math('POWER',dt,1.6),cfg.get('cool',(.40,.47,.58)),cfg.get('warm',(1.25,.80,.46)))
world.sky_nodes=sky_nodes
def eyes(shine=.22):
    for m in bpy.data.materials:
        if m.name.startswith('cornea'):
            for n in m.node_tree.nodes:
                if n.type=='MATH' and n.operation=='MULTIPLY' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='FRESNEL': n.inputs[1].default_value=shine
def key(o,M0,M1,M2,blur):
    """a rigid thing with its movement: places a quarter of a picture before, now and after"""
    f=bpy.context.scene.frame_current; o.rotation_mode='QUATERNION'
    if not blur: o.matrix_basis=Matrix(np.asarray(M1).tolist()); return
    for d,M in ((-.25,M0),(.25,M2)): o.matrix_basis=Matrix(np.asarray(M).tolist()); [o.keyframe_insert(p,frame=f+d) for p in ('location','rotation_quaternion','scale')]
def film(n):
    S=importlib.import_module('scene%d'%n); a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True); blur=os.environ.get('BLUR','1')!='0'; todo=[i for i in range(a,b+1,st) if not os.path.exists(os.path.join(d,'%04d.png'%(i+1000)))]
    if not todo: return
    t0=time.time(); common.reset(); up=S.build(float(os.environ.get('STRANDS',1))); sc=setup(w,spp,S.EXPO,blur=blur); eyes(); cam=common.camera((0,0,1),(0,1,1),50,fstop=5.6,focus=(0,1,1)); print('built',round(time.time()-t0),'s',flush=True)
    for i in todo:
        t0=time.time(); t=i/24; o=os.path.join(d,'%04d.png'%(i+1000)); sc.frame_set(i); up(t,1. if blur else 0.); C=[S.camera(t+k) for k in (-.25/24,0,.25/24)]; Ms=[]
        for p,q,l in C: common.look(cam,tuple(p),tuple(q)); bpy.context.view_layer.update(); Ms.append(np.array(cam.matrix_basis if False else Matrix.LocRotScale(cam.location,cam.rotation_euler,None)))
        key(cam,*Ms,blur); p,q,l=C[1]; cam.data.lens=l; f=np.asarray(S.focus(t)); v=(q-p)/np.linalg.norm(q-p); cam.data.dof.focus_distance=float((f-p)@v); cam.data.dof.aperture_fstop=S.FSTOP; sc.cycles.seed=i+500; sc.render.filepath=os.path.abspath(o)+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(o+'.part.png',o); print('PICTURE',i,'seconds',round(time.time()-t0),flush=True)
