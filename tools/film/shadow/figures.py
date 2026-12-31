"""The army of the shadow theatre, first step: a unit of the game seen exactly from the side, as flat colour, depth and edges.
   python figures.py <folder> <unit> <anim:frame,anim:frame..> [pixels per metre-like unit]   -> <folder>/<unit>_<anim>_<n>.npz   (colour, normal, depth, cover)"""
import sys,os
out,unit,want=sys.argv[1:4]; PPU_=float(sys.argv[4]) if len(sys.argv)>4 else 420
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','blender'); sys.path.insert(0,B); os.makedirs(out,exist_ok=True); sys.argv=['pixel_art.py',out,unit+':0']; src=open(os.path.join(B,'pixel_art.py')).read(); cut=src.index("def render_dir(kind, d):"); G={'__name__':'px','__file__':os.path.join(B,'pixel_art.py')}; exec(compile(src[:cut],'pixel_art.py','exec'),G); globals().update({k:v for k,v in G.items() if not k.startswith('__')})
import numpy as np, bpy, math
from mathutils import Vector
import gunpowder
MW=int(os.environ.get('W',1600)); MH=int(os.environ.get('H',1500)); g=scene(MW,MH,MW//2,MH-60); sc=bpy.context.scene; g.hide_render=True
J=gunpowder.Cannon() if unit=='cannon' else Mounted(unit) if unit in MOUNTED else soldier(unit); fr=frames_of(unit); names={}
for f,x in enumerate(fr): names.setdefault(x[0],[]).append(f)
print(unit,{k:len(v) for k,v in names.items()},flush=True)
cam=sc.camera; d=int(os.environ.get('D',7)); 
sc.render.resolution_x,sc.render.resolution_y=MW,MH; cam.data.ortho_scale=max(MW,MH)/PPU_; az=math.radians(float(os.environ.get('AZ',45))); el=math.radians(float(os.environ.get('EL',4))); at=Vector((0,0,(MH/2-60)/PPU_)); v=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); cam.location=at+v*60; cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
sc.cycles.samples=4; vl=bpy.context.view_layer; sc.render.use_compositing=False; vl.use_pass_diffuse_color=vl.use_pass_normal=vl.use_pass_z=True; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER' if hasattr(sc.render.image_settings,'media_type')==False else 'PNG'
im=sc.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'
import OpenEXR
for w in want.split(','):
    a,n=w.split(':')
    if '/' in n: anim,_,_,item,keys=fr[names[a][0]]; i,k=map(int,n.split('/')); n='%02d'%i      # finer steps than the game's: 3/24
    else: anim,i,k,item,keys=fr[names[a][int(n)]]
    if unit in MOUNTED or unit=='cannon': J.pose(anim,i,k,d)
    else: apply(J,frame_pose(unit,anim,i,k,keys),d,anim,i,item)
    p=os.path.join(out,'%s_%s_%s.exr'%(unit,a,n)); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    F=OpenEXR.File(p); ch={}
    for q in F.parts:
        for c in q.channels: ch[q.name()+'/'+c]=np.asarray(q.channels[c].pixels)
    
    def get(key):
        q=[c for c in ch if key in c]; m={c.rsplit('.',1)[-1][-1]:ch[c] for c in q}
        return ch[q[0]] if ch[q[0]].ndim==3 or len(q)==1 else np.dstack([m[x] for x in ('XYZ' if 'X' in m else 'RGB')])
    A=get('Combined'); cov=A[...,3]; col=get('DiffCol') if any('DiffCol' in c for c in ch) else get('Diffuse Color'); nrm=get('Normal'); dep=get('Depth'); dep=dep if dep.ndim==2 else dep[...,0]
    np.savez_compressed(p[:-4]+'.npz',lit=A[...,:3].astype('f2'),cov=cov.astype('f2'),col=col[...,:3].astype('f2'),nrm=nrm[...,:3].astype('f2'),dep=np.minimum(dep,99).astype('f4')); os.remove(p); print(p,cov.mean().round(3),flush=True)
