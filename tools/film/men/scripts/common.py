import bpy, math, os, sys
if '--' in sys.argv: sys.argv=[sys.argv[0]]+sys.argv[sys.argv.index('--')+1:]      # blender -b -P script.py -- arguments
from mathutils import Vector
TMP=os.environ.get('HERO_TMP') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work'); os.makedirs(TMP,exist_ok=True); TMP=os.path.abspath(TMP)+'/'
GPU=os.environ.get('HERO_GPU','1') in ('1','metal')      # metal: the graphics chip of a Mac
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o): bpy.context.scene.collection.objects.link(o); return o
def plain(n,c,r=.6,metal=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal; return m
def stick(a,b,r,m):
    a=Vector(a);b=Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,location=(a+b)/2,vertices=16); o=bpy.context.object; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); o.data.materials.append(m); return o
def look(o,loc,at): o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def light(t,e,col,loc,at,size):
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=col; o=link(bpy.data.objects.new('l',l)); look(o,loc,at)
    if t=='AREA': l.size=size
    else: l.angle=size
    return o
def testlight():
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.4,1)
    light('SUN',3,(1,.9,.78),(-3,-3,4),(0,0,1),.1); light('SUN',2.5,(1,.75,.5),(2,4,2),(0,0,1),.05)
def gpu():
    """NVIDIA card if there is one, else the processor"""
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in (('METAL',) if os.environ.get('HERO_GPU')=='metal' else ('OPTIX','CUDA')):
            try: p.compute_device_type=t
            except TypeError: continue
            p.get_devices(); d=[x for x in p.devices if x.type==t]
            if d:
                for x in p.devices: x.use=x.type==t
                return True
    except Exception as e: print('no card:',e)
    return False
def setup(res,spp,noise=.02,threads=int(os.environ.get('HERO_THREADS','0'))):
    sc=bpy.context.scene; sc.cycles.device='GPU' if GPU and gpu() else 'CPU'; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=noise; sc.render.threads_mode='FIXED' if threads else 'AUTO'; sc.render.threads=threads or 1
    sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'; return sc
def camera(loc,at,lens,fstop=0,focus=None):
    c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); c.lens=lens; look(o,loc,at); c.clip_start=.01; c.clip_end=5000
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus)-Vector(loc)).dot((Vector(at)-Vector(loc)).normalized())
    bpy.context.scene.camera=o; return o
def shot(name,loc,at,lens,res,spp=24,**k):
    sc=setup(res,spp); camera(loc,at,lens,**k); sc.render.filepath=TMP+name; bpy.ops.render.render(write_still=True)
def sheet(names,out):
    from PIL import Image
    I=[Image.open(TMP+n).convert('RGB') for n in names]; W=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I))); x=0
    for i in I: W.paste(i,(x,0)); x+=i.width
    W.save(TMP+out)

def render():
    """draw; if the graphics card does it, wait for the lock: several programs may build at the same time, but only one is ever on the card"""
    if os.environ.get('HERO_GPU')=='0' or not os.environ.get('CARDLOCK'): bpy.ops.render.render(write_still=True); return
    import msvcrt, time
    with open(os.environ['CARDLOCK'],'a+') as f:
        while True:
            try: f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1); break
            except OSError: time.sleep(.15)
        try: bpy.ops.render.render(write_still=True)
        finally: f.seek(0); msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
