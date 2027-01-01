"""Tall grass for scenes 7 and 10a: the tufts of ../ground.py (scenes 3 and 11), shown many times, in the air of day.py.
grass(t,sun,cfg,area,seed): area(x,y) -> (True where it grows, how tall 0..1). The same place always carries the same tuft; it bends in the waves of the wind, t = seconds of the film."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__))
import bpy, math, numpy as np
import common, world, day
from skin import NT
# ground.py takes only these two functions from field.py, and field.py needs the rider's folder: so they are given to it here
def mesh(name,V,F,mats=(),smooth=True,**at):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f'); F=np.asarray(F,'i4'); n=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,n,dtype='i4')); me.update(calc_edges=True); smooth and me.shade_smooth(); [me.materials.append(m) for m in mats]
    for k,a in at.items(): a=np.asarray(a,'f'); a.ndim==1 and me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',a); a.ndim==2 and me.attributes.new(k,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[a,np.ones(len(a),'f')].astype('f').ravel())
    return me
def quads(a,b): i=np.arange(a*b).reshape(a,b); return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
# ---- the host
if 'field' not in sys.modules: import types; field=types.ModuleType('field'); field.mesh,field.quads=mesh,quads; sys.modules['field']=field
sys.path.append(os.path.join(_h,'..'))
import ground
if sys.modules['field'].__dict__.get('__file__') is None: del sys.modules['field']
class Air:
    """the haze of world.py for the materials of ground.py"""
    def __init__(s,sun,cfg): s.sun,s.cfg=sun,cfg
    def veil(s,mats):
        for m in mats: N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; o=next(n for n in N.n if n.type=='OUTPUT_MATERIAL'); l=o.inputs[0].links[0].from_socket; N.set(o,0,world.haze(N,l,s.sun,s.cfg,s.cfg.get('mist',s.cfg['dist'])).outputs[0])
KINDS=('tall','gold','mid','turf')
def grass(t,sun,cfg,area,seed=1,box=(-18,18,-6,20),dens=9.,wind=(-1.,.35),phases=6,share=(.40,.30,.20,.10),tall=1.):
    r=np.random.default_rng(seed+90); m=ground.leafy('blades',Air(sun,cfg)); O=[]; ix={}
    for a,k in enumerate(KINDS):
        for v in range(3):
            for p in range(phases): V,F,C=ground.tuft(k,10*a+v,t,-2*math.pi*p/phases,0,wind); ix[a,v,p]=len(O); O.append(bpy.data.objects.new('g',ground.field.mesh('g',V,F,[m],False,c=C)))
    x0,x1,y0,y1=box; n=int((x1-x0)*(y1-y0)*dens); x,y=r.uniform(x0,x1,n),r.uniform(y0,y1,n); u,w,size=r.random(n),r.random(n),r.uniform(.72,1.22,n); v=r.integers(0,3,n); R=np.c_[r.normal(0,.07,n),r.normal(0,.07,n),r.normal(0,.4,n)]
    ok,h=area(x,y); patch=ground.rough(x,y,3.2,seed+3,3); keep=ok.astype(bool)&(u<np.clip((patch-.30)/.18,.25,1)); ph=np.floor(((x*wind[0]+y*wind[1])/math.hypot(*wind)/7.+.4*ground.noise(x,y,5,seed+8))%1*phases).astype(int)%phases      # never bare, but thinner and thicker
    kd=np.searchsorted(np.cumsum(share),np.clip(w*.7+.3*ground.noise(x,y,4,seed+5),0,.999)); kd=np.minimum(kd,3); kd=np.where((h<.6)&(kd<2),2,kd); kd=np.where(h<.33,3,kd); I=np.array([ix[a,b,c] for a,b,c in zip(kd,v,ph)]); k=keep; ground.scatter('grass',O,np.c_[x,y,0*x-.01][k],I[k],R[k],(size*(.35+.65*h)*tall)[k]); print('tufts',int(k.sum()),flush=True)
def trodden(t,sun,cfg,area,seed=1,box=(-3,4,-2.5,3),dens=46.,wind=(-1.,.35),phases=4):
    """short trodden grass, as green as the meadow: some tufts still stand, some lie, dry straw and small stones between. area(x,y) -> 0..1, how much grows there"""
    r=np.random.default_rng(seed+500); m=ground.leafy('short',Air(sun,cfg)); O=[]; ix={}
    for a,k in enumerate(('turf','flat')):
        for v in range(4):
            for p in range(phases): V,F,C=ground.tuft(k,40+10*a+v,t,-2*math.pi*p/phases,0,wind); ix[a,v,p]=len(O); O.append(bpy.data.objects.new('s',ground.field.mesh('s',V,F,[m],False,c=C)))
    x0,x1,y0,y1=box; n=int((x1-x0)*(y1-y0)*dens); x,y=r.uniform(x0,x1,n),r.uniform(y0,y1,n); k=r.random(n)<area(x,y)*np.clip((ground.rough(x,y,.7,seed+9,3)-.25)/.25,.35,1); kind=(r.random(n)<.46).astype(int); ph=np.floor(((x*wind[0]+y*wind[1])/math.hypot(*wind)/3.)%1*phases).astype(int)%phases; I=np.array([ix[a,b,c] for a,b,c in zip(kind,r.integers(0,4,n),ph)]); R=np.c_[r.normal(0,.10,n),r.normal(0,.10,n),r.uniform(0,6.283,n)]; lying=(kind==0)&(r.random(n)<.42); R[lying,0]=r.uniform(.75,1.15,lying.sum())*np.where(r.random(lying.sum())<.5,-1,1); S=np.where(kind==0,r.uniform(.26,.54,n),r.uniform(.32,.58,n))
    ground.scatter('short',O,np.c_[x,y,0*x+.004][k],I[k],R[k],S[k]); print('short tufts',int(k.sum()),flush=True)
    N=NT(bpy.data.materials.new('pebble')); P=N.add('ShaderNodeTexCoord').outputs[3]; q=N.noise(P,1.6,6,.7); c=N.mix(N.rng(q,.3,.7),(.120,.095,.068),(.30,.235,.165)); c=N.mix(N.rng(N.add('ShaderNodeObjectInfo').outputs['Random'],0,1),c,N.mix(1,c,(1.3,1.0,.80),'MULTIPLY')); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':N.bump(q,.12,1.)})); Air(sun,cfg).veil([N.m]); O=[bpy.data.objects.new('p',ground.field.mesh('p',*ground.stone(70+i),[N.m])) for i in range(6)]
    n=int((x1-x0)*(y1-y0)*60); x,y=r.uniform(x0,x1,n),r.uniform(y0,y1,n); k=r.random(n)<area(x,y); z=np.minimum(.032,.0080*np.exp(r.normal(.25,.65,n))); ground.scatter('pebbles',O,np.c_[x,y,z*.25][k],r.integers(0,6,n)[k],np.c_[r.normal(0,.3,(n,2)),r.uniform(0,6.283,n)][k],z[k])
