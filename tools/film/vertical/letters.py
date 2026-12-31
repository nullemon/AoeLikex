"""The words of the tall films, in the game's own golden letters: shapes of tools/blender/glyphs_title.py, each stroke rising to a ridge (relief in ../drum/title_letters.py), drawn in Blender as polished old gold on a clear ground.
    python letters.py OUT_FOLDER NAME "TEXT|SECOND LINE" [pictures] [wide]        -> NAME_00.png ... : see-through pictures 1080 wide; with more than one picture a light runs once along the letters
Needs bpy, numpy, scipy, shapely, pillow. wide: how much of the 1080 points the longest line takes (0.86)."""
import os,sys,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+'/../drum']
import numpy as np, bpy
import title_letters as T
out,name,text=sys.argv[1:4]; n=int(sys.argv[4]) if len(sys.argv)>4 else 1; wide=float(sys.argv[5]) if len(sys.argv)>5 else .86; os.makedirs(out,exist_ok=True)
L=[T.line(t,1.,7.,13.) for t in text.split('|')]; W=[np.ptp(q[0][:,0]) for q in L]; big=max(W)/wide; lead=1.42       # one line = 1.42 capitals
rows=[big*1.0 if len(L)>1 and w>.6*max(W) and False else None for w in W]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(nm,col,metal,rough,bump=0):
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if bump:
        N=m.node_tree; t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=7; t.inputs['Detail'].default_value=8; c=N.nodes.new('ShaderNodeMapRange'); c.inputs['To Min'].default_value=rough-.1; c.inputs['To Max'].default_value=rough+.13; N.links.new(t.outputs['Fac'],c.inputs['Value']); N.links.new(c.outputs['Result'],b.inputs['Roughness'])
    return m
gold,dark=mat('gold',(.95,.56,.16),1,.27,1),mat('dark',(.018,.009,.004),0,.8)
for k,(V,F,_,_,P,Q,M) in enumerate(L):
    y=-k*lead+(len(L)-1)*lead/2-.5
    for nm,v,f,m,z in (('l',V,F,gold,0),('p',np.c_[P[:,:2],np.zeros(len(P))],Q,dark,-.02)):
        me=bpy.data.meshes.new(nm); me.from_pydata((v+[0,y,z]).tolist(),[],f.tolist()); me.materials.append(m); o=bpy.data.objects.new(nm,me); S.collection.objects.link(o)
        if nm=='l': me.shade_smooth(); me.normals_split_custom_set_from_vertices(M.tolist())
h=len(L)*lead+.5; px=1080; ph=int(px*h/big)//2*2
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(big,big*ph/px); co=bpy.data.objects.new('c',c); co.location=(0,0,6); S.collection.objects.link(co); S.camera=co
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; N=w.node_tree      # what the gold mirrors: warm sky above, dark earth below, a bright band
g=N.nodes.new('ShaderNodeTexGradient'); tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.pi/2-.75); r=N.nodes.new('ShaderNodeValToRGB'); mp.inputs['Location'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(.5,.5,.5)
for p_,col in ((.0,(.03,.014,.006)),(.32,(.20,.09,.03)),(.5,(.62,.38,.16)),(.66,(1.5,1.12,.66)),(.78,(.55,.36,.18)),(1,(1.9,1.6,1.1))):
    e=r.color_ramp.elements.new(p_) if 0<p_<1 else r.color_ramp.elements[int(p_)]; e.color=(*col,1)
N.links.new(tc.outputs['Generated'],mp.inputs['Vector']); N.links.new(mp.outputs['Vector'],g.inputs['Vector']); N.links.new(g.outputs['Fac'],r.inputs['Fac']); N.links.new(r.outputs['Color'],N.nodes['Background'].inputs['Color']); N.nodes['Background'].inputs['Strength'].default_value=.95
def lamp(x,y,z,e,s,col=(1,.86,.6)):
    d=bpy.data.lights.new('a','AREA'); d.energy=e; d.size=s; d.color=col; o=bpy.data.objects.new('a',d); o.location=(x,y,z); o.rotation_euler=(np.array([0,0,0])).tolist(); S.collection.objects.link(o); return o
lamp(-big*.35,h*.7+1.2,3.2,170,2.2); run=lamp(0,.8,1.6,0,.55,(1,.95,.82))
S.render.engine='CYCLES'; S.cycles.samples=40; S.cycles.use_denoising=True; S.render.film_transparent=True; S.render.resolution_x=px; S.render.resolution_y=ph; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Standard'; S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('THREADS','4')); S.cycles.max_bounces=4
for k in range(n):
    if n>1: q=k/(n-1); run.location.x=(q*1.5-.75)*big; run.data.energy=150*math.sin(math.pi*q)**.6
    S.render.filepath=os.path.join(out,f'{name}_{k:02d}.png'); bpy.ops.render.render(write_still=True)
print(name,px,ph)
