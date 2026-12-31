"""The gunman at grey dawn, scene 2 of "The Drum".   python dawn.py view width samples out.png     views: face, half, feet, fan, hand
Cold light from the sky before sunrise, mist, and only one warm thing: the glowing match."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, json, math, time, numpy as np
from mathutils import Vector
import common, world
t0=time.time(); view,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; env=lambda k,d: float(os.environ.get(k,d))
bpy.ops.wm.open_mainfile(filepath=os.environ.get('INB') or common.TMP+'blower.blend',use_scripts=False); sc=bpy.context.scene; e=np.array(sc['eye']); G=json.loads(sc['G']); em=np.array(G['ember'])
def sky(N,d,sun,cfg):
    """before sunrise: pale at the edge of the land, a breath of rose where the sun will come, slate blue above"""
    s=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs; el=N.math('MAXIMUM',s[2],0); dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(sun)},operation='DOT_PRODUCT').outputs[1],0)
    c=N.mix(N.rng(el,.0,.50,0,1,True),(.30,.335,.385),(.085,.125,.205)); near=N.math('MULTIPLY',N.math('POWER',dt,5),N.rng(el,.0,.30,1,0,True)); return N.mix(1,c,N.mix(1,(.20,.125,.085),near,'MULTIPLY'),'ADD')
world.sky_nodes=sky
V=dict(nose=dict(d=(-.16,-.62,-.05),at=(.0,-.06,-.075),lens=100,f=8,asp=16/9),face=dict(d=(-.52,-1.50,-.05),at=(.110,-.05,-.075),lens=60,f=2.8,asp=16/9),half=dict(d=(-1.05,-2.55,-.10),at=(.10,-.05,-.36),lens=52,f=4,asp=16/9),eyes=dict(d=(-.30,-.90,-.02),at=(.0,-.05,-.045),lens=88,f=5.6,asp=16/9),palm=dict(d=(.75,-.55,-.10),at=(-.03,-.17,-.24),lens=80,f=8,asp=16/9),feet=dict(d=(-1.2,-1.9,-1.05),at=(.05,-.05,-1.47),lens=60,f=8,asp=16/9),fan=dict(d=(-1.05,-.62,.12),at=(0,0,.05),lens=85,f=8,asp=16/9),grip=dict(d=(-.30,-.88,-.03),at=(.035,-.10,-.165),lens=125,f=9,asp=1.2),hand=dict(d=(-.42,-.85,-.02),at=(-.02,-.10,-.20),lens=70,f=6,asp=16/9))[view]
TM=os.environ.get('T'); SM=None
if TM:      # one moment of the film: the camera hangs on a fixed point and creeps nearer
    import anim; SM=anim.state('blower',float(TM)); e=np.array(G['eye']); os.environ['GLOW']=str(env('GLOW',.23)*SM['glow']); os.environ['EMBER']=str(env('EMBER',.05)*(.45+.55*SM['glow'])); V['d']=tuple(np.array(V['d'])*(1-.05*SM['push']))
a,b=e+np.array(V['d']),e+np.array(V['at']); common.camera(tuple(a),tuple(b),V['lens'],fstop=V['f'],focus=tuple(e+[-.01,-.035,-.01]) if view!='feet' else tuple(b))
for m in bpy.data.materials:      # the lamp of the glow must not bleach the glowing end itself
    if m.name.startswith('ember'):
        p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); [m.node_tree.links.remove(l_) for l_ in list(p.inputs['Base Color'].links)]; p.inputs['Base Color'].default_value=(.004,.0035,.003,1); p.inputs['Specular IOR Level'].default_value=0; [setattr(x.inputs[1],'default_value',env('EMBER',.16)) for x in m.node_tree.nodes if x.type=='MATH' and x.operation=='MULTIPLY' and not x.inputs[1].is_linked and abs(x.inputs[1].default_value-.075)<1e-4]
sd=Vector((-.45,.86,.10)).normalized(); LC=dict(sky=env('SKY',.62),dist=env('DIST',13),tufts=60); LC['from']=float(np.linalg.norm(a-e))+.45; mats=[m for m in bpy.data.materials if m.name!='ember']; world.veil(mats,sd,LC); world.world(sd,LC); world.ground(sd,LC); world.trees(sd,LC)
d=np.array(V['d']); d[2]=0; d/=np.linalg.norm(d); s=np.array([-d[1],d[0],0]); at=tuple(e+[0,0,-.12])
lc_=(np.array(G['lip']) if not SM else np.array(G['lip'])); mm=bpy.data.materials.new('mouth_in'); mm.use_nodes=True; pb_=mm.node_tree.nodes['Principled BSDF']; pb_.inputs['Base Color'].default_value=(.20,.045,.035,1); pb_.inputs['Roughness'].default_value=.35; pb_.inputs['Emission Color'].default_value=(.020,.0035,.0025,1); pb_.inputs['Emission Strength'].default_value=1.
if sc.get('mouth'): bpy.ops.mesh.primitive_uv_sphere_add(radius=.019,location=tuple(sc['mouth']),segments=48,ring_count=24); bpy.context.object.data.shade_smooth(); bpy.context.object.data.materials.append(mm)
common.light('AREA',env('RIM',62),(.62,.76,1),tuple(e+[-1.35,1.75,.75]),at,1.1)            # the pale east behind his left shoulder
common.light('AREA',env('FILL',30),(.60,.73,1),tuple(e+[-1.7,-1.5,1.3]),at,2.4)             # open sky from the front
f=np.array(G['face']); l=bpy.data.lights.new('glow','POINT'); l.energy=env('GLOW',.23); l.color=(1,.36,.085); l.shadow_soft_size=.013; o=common.link(bpy.data.objects.new('glow',l)); o.location=tuple(em+f*-.014+[0,0,.013])
for q in bpy.context.scene.objects:
    if q.type=='LIGHT': q.visible_glossy=q.name.startswith('glow')
if view in ('face','half') and not os.environ.get('ALONE'):      # his row: other colours, pale in the mist
    man=bpy.data.collections['man']; rng=np.random.default_rng(5); col=[((.62,.58,.50),(.55,.36,.08)),((.16,.22,.15),(.60,.55,.46)),((.38,.10,.07),(.56,.52,.42)),((.55,.40,.16),(.30,.05,.03)),((.60,.56,.48),(.22,.05,.10)),((.20,.24,.33),(.55,.36,.10))]
    for i in range(7):
        o=bpy.data.objects.new('comrade',None); o.instance_type='COLLECTION'; o.instance_collection=man; o.location=(1.15+1.05*i,2.6+1.05*i+rng.uniform(-.2,.2),0) if i<4 else (-1.0-1.15*(i-4),4.4+1.3*(i-4),0); o.rotation_euler=(0,0,rng.uniform(-.45,.35)); o.scale=(1,1,rng.uniform(.95,1.04)); o['dyek']=1.0; o['dye_c'],o['dye_t']=[list(c) for c in col[i%6]]; sc.collection.objects.link(o)
sc=common.setup((w,round(w/V['asp']/2)*2),spp,.012); sc.cycles.max_bounces=7; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.25); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); print('built',round(time.time()-t0),flush=True); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0))
