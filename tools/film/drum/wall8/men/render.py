"""render.py man view width samples [out]    views: face, full, prof, hands ..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common, world, json, math, numpy as np
from mathutils import Vector
who,view,w,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5] if len(sys.argv)>5 else common.TMP+f'v_{view}.png'
bpy.ops.wm.open_mainfile(filepath=common.TMP+who+'.blend',use_scripts=False); sc=bpy.context.scene; e=np.array(sc['eye']); G=json.loads(sc['G'])
R=(.62,.70,.22); Lf=(.50,.82,.27)      # where the low sun stands: always behind him and to the side
V={'face2':dict(d=(.20,-1.60,-.02),at=(.0,-.05,-.045),lens=72,asp=16/9,f=2.8,fill=1,sun=(.60,.75,.27),key=.8),'face':dict(d=(.66,-1.36,.03),at=(.015,-.06,-.045),lens=70,asp=16/9,f=2.8,fill=1,sun=Lf,key=.8),'three':dict(d=(-.70,-1.50,.03),at=(.02,-.12,-.06),lens=57,asp=16/9,f=2.8,fill=1,sun=R),
 'full':dict(d=(-3.3,-3.3,-.55),at=(.50,-.40,-.72),lens=50,asp=16/9,f=5.6,fill=2.2,kf=1.7,sun=R),'prof':dict(d=(-1.7,-.15,.02),at=(0,-.20,-.10),lens=60,asp=16/9,f=4,fill=1,sun=R),
 'hands':dict(d=(-.75,-.75,-.02),at=(-.02,-.10,-.10),lens=70,asp=4/3,f=5.6,fill=1,sun=R),'waist':dict(d=(-1.2,-1.1,-.40),at=(-.03,.05,-.52),lens=60,asp=4/3,f=8,fill=1,sun=R),'eyes':dict(d=(.38,-.95,.02),at=(0,0,-.03),lens=95,asp=4/3,f=8,fill=1,sun=Lf,key=.8),
 'feet':dict(d=(-1.8,-1.6,-1.0),at=(0,-.05,-1.25),lens=55,asp=4/3,f=8,fill=1.5,sun=R),'back':dict(d=(-1.2,1.5,.1),at=(0,.02,-.2),lens=50,asp=4/3,f=8,fill=1,sun=(.6,-.7,.3)),'old':dict(d=(-3.0,-.75,-.10),at=(0,-.27,-.40),lens=56,asp=8/9,f=8,fill=1.5,sun=R)}[view]
at=e+np.array(V['at']); loc=e+np.array(V['d']); common.camera(tuple(loc),tuple(at),V['lens'],fstop=V['f'],focus=tuple(e+np.array([-.0,-.03,0])))
LC=dict(sky=.95); LC['from']=float(np.linalg.norm(np.array(V['d'])-np.array([0,.3,0])))+.35; sd=Vector(V['sun']).normalized(); world.veil(list(bpy.data.materials),sd,LC); world.world(sd,LC); world.ground(sd,LC); world.trees(sd,LC); world.sun(sd,V.get('power',7.5))
# the bright haze and the sand throw light back on the side we see
k=V['fill']; d=np.array(V['d']); d[2]=0; d/=np.linalg.norm(d); s=np.array([-d[1],d[0],0]); q=V.get('key',1.); sg=1 if view in ('face','face2','eyes','face2') else -1
common.light('AREA',27*k*k*V.get('kf',1),(1,.88,.74),tuple(at+d*1.4*k+s*sg*1.7*k*q+[0,0,.9*k]),tuple(at),1.1*k); common.light('AREA',6*k*k,(.95,.74,.54),tuple(at+d*1.0*k+[0,0,-1.2*k]),tuple(at),1.6*k)
# his comrades in the row: the same man, other colours, lost in haze
if view in ('face','face2','three','full','prof','old') and not os.environ.get('ALONE'):
    man=bpy.data.collections['man']; rng=np.random.default_rng(5); col=[((.62,.58,.50),(.55,.36,.08)),((.16,.22,.15),(.60,.55,.46)),((.38,.10,.07),(.56,.52,.42)),((.55,.40,.16),(.30,.05,.03)),((.60,.56,.48),(.22,.05,.10)),((.20,.24,.33),(.55,.36,.10))]
    for i in range(9):
        n=i//2+1; x=(1 if i%2 or view in ('full','prof','old') else -1)*(1.45*n if view not in ('full','prof','old') else 1.5*(i+1)); o=bpy.data.objects.new('comrade',None); o.instance_type='COLLECTION'; o.instance_collection=man; o.location=(x+rng.uniform(-.1,.1),rng.uniform(-.18,.22),0); o.location=(-1.5-1.55*i,3.4+.45*i+rng.uniform(-.2,.2),0) if view in ('face','face2') else o.location; o.rotation_euler=(0,0,rng.uniform(-.07,.07)); z=rng.uniform(.95,1.05); o.scale=(1,1,z); o['dyek']=1.0; o['dye_c'],o['dye_t']=[list(c) for c in col[i%6]]; sc.collection.objects.link(o)
sc=common.setup((w,round(w/V['asp']/2)*2),spp,.012); sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=16; sc.cycles.sample_clamp_indirect=6; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=V.get('exp',.05)
sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
import resource; print('peak MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
