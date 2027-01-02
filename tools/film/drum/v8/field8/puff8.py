"""Clouds of smoke and dust, drawn once as real volumes and used many times: three kinds, 14 ages each. In the colours of one picture stand three lamps: red = light from the left, green = from the right, blue = from behind; comp8.py gives them the light of the century.
    python puff8.py first last     -> HERO_TMP/puff/<kind>_<age>.exr"""
import sys; from set8 import *
import draw8
N_=14; KINDS=3; RES=300
def one(kind,age,out):
    common.reset(); u=age/(N_-1); N=NT(bpy.data.materials.new('smoke')); P=N.add('ShaderNodeTexCoord').outputs[3]; q=N.add('ShaderNodeVectorMath',{0:P,1:(kind*7.3,kind*3.1-.25*u,-.55*u)},operation='ADD').outputs[0]; w=N.add('ShaderNodeTexNoise',{'Vector':q,'Scale':1.6,'Detail':2.}).outputs[1]; w=N.add('ShaderNodeVectorMath',{0:w,1:(.5,.5,.5)},operation='SUBTRACT').outputs[0]; q2=N.add('ShaderNodeVectorMath',{0:q,1:N.scale(w,(.55,)*3)},operation='ADD').outputs[0]; n=N.noise(q2,2.1+.5*u,9,.60); r=N.add('ShaderNodeVectorMath',{0:N.scale(P,(1.,1.,1.12))},operation='LENGTH').outputs[1]
    # round heads of smoke: the edge is eaten away by the noise, the more the older the cloud
    d=N.math('SUBTRACT',N.math('ADD',N.rng(r,.18,.98,1.,-.05),N.math('MULTIPLY',N.math('SUBTRACT',n,.5),2.3+1.3*u)),.50+.10*u); d=N.rng(d,0,.30+.35*u,0,1,True); d=N.math('MULTIPLY',d,N.rng(r,.80,1.,1,0,True)); den=N.math('MULTIPLY',d,9.5*(1-u)**1.3+2.6)
    v=N.add('ShaderNodeVolumePrincipled',{'Color':(.96,.96,.96),'Density':den,'Anisotropy':.15}); o=N.add('ShaderNodeOutputMaterial'); N.set(o,1,v.outputs[0]); bpy.ops.mesh.primitive_cube_add(size=2.); bpy.context.object.data.materials.append(N.m)
    for e,c,at in ((9.,(1,0,0),(-5,1.0,3.4)),(9.,(0,1,0),(5,1.0,3.4)),(9.,(0,0,1),(.6,6,1.6))): common.light('SUN',e,c,at,(0,0,0),.1)
    c=common.camera((0,-10,0),(0,0,0),50); c.data.type='ORTHO'; c.data.ortho_scale=2.05; s=common.setup((RES,RES),40,.05); s.render.film_transparent=True; s.cycles.volume_bounces=3; s.cycles.max_bounces=4; s.cycles.volume_step_rate=2.; draw8.exr(s,out)
d=os.path.join(field.TMP,'puff'); os.makedirs(d,exist_ok=True); L=[(k,a) for a in range(N_) for k in range(KINDS)]
for k,a in L[int(sys.argv[1]):int(sys.argv[2])+1]:
    o=os.path.join(d,'%d_%02d.exr'%(k,a))
    if not os.path.exists(o): one(k,a,o); print('PUFF',k,a,flush=True)
