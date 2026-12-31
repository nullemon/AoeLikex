"""Scene 6a of "The Drum": 0:22 to 0:26, the first row fires.   python scene6a.py first last width samples folder [step]
Pictures 528..623 of the film (12 more before and after). File number = picture + 1000. A picture that exists is not drawn again.
The camera stands among the men, at the height of their shoulders, and looks along the row; our side aims to the right. From 23.0 s one after the other fires within half a second:
the match falls into the pan, flame at the lock, flame at the muzzle, the gun and the man are pushed back, white smoke rolls out and drifts; through it, first as shadows, the second row steps forward.
MEN=gunner,scarred,... which blends of HERO_TMP; LITE=1 without smoke."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, json, math, time, numpy as np
from mathutils import Vector, Matrix
import common, world, skin, meadow
from skin import NT
env=lambda k,d: float(os.environ.get(k,d)); WHO=os.environ.get('MEN','gunner,scarred,elder,youth').split(',')
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x)))
SUN=Vector((.50,.80,.20)).normalized()       # low, behind them on the picture's left
STEP=1.12; ROW=9; ORDER=[2,0,4,1,5,3,7,6,8]; FIRE=[23.0+.058*ORDER.index(i)+.013*((i*7)%3) for i in range(ROW)]
COL=[((.50,.31,.105),(.235,.024,.017)),((.62,.58,.50),(.55,.36,.08)),((.38,.10,.07),(.56,.52,.42)),((.44,.36,.13),(.22,.05,.10)),((.55,.40,.16),(.30,.05,.03)),((.58,.47,.27),(.60,.55,.46))]
def spot(i): r=np.random.default_rng(40+i); return np.array([STEP*i+r.uniform(-.06,.06),r.uniform(-.09,.09),0]),r.uniform(-.045,.045),r.uniform(.965,1.035)
def load(who):
    with bpy.data.libraries.load(common.TMP+who+'.blend') as (a,b): b.collections=['man']; b.scenes=[a.scenes[0]]
    s=b.scenes[0]; G=json.loads(s['G']); e=np.array(s['eye']); c=b.collections[0]; c.name='man_'+who; bpy.data.scenes.remove(s); return c,G,e
def kick(t): return 0. if t<0 else ease(t/.055)*math.exp(-max(0,t-.055)*4.2)
def smoke(t,muz,pans):
    """one box of air; every shot is a jet that runs out, slows down, swells and drifts with the wind (towards the picture's back)"""
    N=NT(bpy.data.materials.new('smoke')); P=N.add('ShaderNodeNewGeometry').outputs[0]; dens=None; wind=np.array([.02,.34,.10])
    air=N.add('ShaderNodeVectorMath',{0:P,1:tuple(-np.array([-.10,.40,.16])*(t-23))},operation='ADD').outputs[0]; n1=N.noise(air,3.4,7,.60,.5); warp=N.add('ShaderNodeTexNoise',{'Vector':air,'Scale':1.9,'Detail':6.,'Roughness':.62}).outputs[1]; W=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:warp,1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],'Scale':1.05},operation='SCALE').outputs[0]
    n=0
    for i,(m,t0) in enumerate(muz):
        d=t-t0-.035
        if d<=0: continue
        for k,(reach,r0,grow,amt) in enumerate(((1.0,.10,.62,1.),(2.0,.09,.80,.85))):
            run=reach*(1-math.exp(-d*5.5)); c=m+np.array([.05*math.sin(i*2.1),-run,.03+.12*d])+wind*d*(1+.2*k); r=r0+grow*(1-math.exp(-d*2.6))+.11*d; rad=np.array([r*.80,r*(1.35 if d<.25 else 1.15),r*.82]); mass=amt*env('SMOKE',24)*(.30/(.30+r))**1.35*math.exp(-d*env('FADE',.95))
            q=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:P,1:N.add('ShaderNodeVectorMath',{0:W,'Scale':min(1.,r*1.1)},operation='SCALE').outputs[0]},operation='ADD').outputs[0],1:tuple(c)},operation='SUBTRACT').outputs[0]; q=N.add('ShaderNodeVectorMath',{0:q,1:tuple(1/rad)},operation='MULTIPLY').outputs[0]; l=N.add('ShaderNodeVectorMath',{0:q},operation='LENGTH').outputs[1]; f=N.math('MULTIPLY',N.rng(l,.55,1.0,1,0,True),mass); dens=f if dens is None else N.math('ADD',dens,f); n+=1
    for i,(m,t0) in enumerate(pans):      # the small puff at the lock
        d=t-t0
        if not 0<d<1.6: continue
        r=.03+.20*(1-math.exp(-d*3)); c=m+np.array([-.03,.02,.05+.42*d])+wind*d; l=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:P,1:N.add('ShaderNodeVectorMath',{0:W,'Scale':min(1.,r*1.3)},operation='SCALE').outputs[0]},operation='ADD').outputs[0],1:tuple(c)},operation='SUBTRACT').outputs[0]},operation='LENGTH').outputs[1]; f=N.math('MULTIPLY',N.rng(l,r*.2,r,1,0,True),16*(.05/(.05+r))*math.exp(-d*1.7)); dens=f if dens is None else N.math('ADD',dens,f); n+=1
    if dens is None: return 0
    dens=N.math('MULTIPLY',dens,N.rng(n1,.40,.60,.02,1.7,True)); v=N.add('ShaderNodeVolumePrincipled',{'Color':(.93,.93,.94,1),'Density':dens,'Anisotropy':.25}); o=N.add('ShaderNodeOutputMaterial'); N.t.links.new(v.outputs[0] if hasattr(v,'outputs') else v,o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=(STEP*4.5,-3.0,1.75),scale=(STEP*15,7.4,3.5)); b=bpy.context.object; b.name='air'; b.data.materials.append(N.m); return n
def flame(p,d,ln,w,e,seed,name):
    """a burst of fire that lasts two pictures: torn, see-through tongues, white near the gun, orange at the ends"""
    r=np.random.default_rng(seed); N=NT(bpy.data.materials.new(name)); m=N.m; P=N.add('ShaderNodeNewGeometry').outputs[0]; rel=N.add('ShaderNodeVectorMath',{0:P,1:tuple(p)},operation='SUBTRACT').outputs[0]; far=N.math('DIVIDE',N.add('ShaderNodeVectorMath',{0:rel},operation='LENGTH').outputs[1],ln); ns=N.noise(N.add('ShaderNodeVectorMath',{0:P,1:(seed*1.7,0,0)},operation='ADD').outputs[0],5.5/ln**.6,5,.65)
    face=N.math('SUBTRACT',1,N.add('ShaderNodeLayerWeight',{'Blend':.5}).outputs[1]); al=N.math('MULTIPLY',N.math('POWER',face,1.7),N.rng(ns,.34,.60,0,1,True)); al=N.math('MULTIPLY',al,N.rng(far,.35,1.05,1,0,True)); col=N.mix(N.rng(far,.05,.75,0,1,True),(1,.80,.46),(1,.30,.045)); st=N.math('MULTIPLY',N.rng(far,0,.8,1,.22,True),e)
    mx=N.add('ShaderNodeMixShader',{0:al,1:N.add('ShaderNodeBsdfTransparent'),2:N.add('ShaderNodeEmission',{0:col,1:st})}); N.out(mx); V=[];F=[]; n_=16
    for j in range(13):
        a=np.array(d)+r.normal(0,.20 if j else .02,3); a/=np.linalg.norm(a); u=np.cross(a,[0,.1,1.]); u/=np.linalg.norm(u); v=np.cross(a,u); L=ln*(1 if j==0 else r.uniform(.30,.85)); k=len(V); bend=r.normal(0,.10,2)
        for s_ in np.linspace(0,1,11): q=(.22+1.0*math.sin(math.pi*min(1,s_*.93+.05))**.8)*(1-s_)**.35 if s_<1 else .01; V+=[tuple(np.array(p)+a*L*s_+L*s_**2*(bend[0]*u+bend[1]*v)+w*q*(1 if j==0 else .62)*(1+.25*math.sin(3*x+j+s_*5))*(math.cos(x)*u+math.sin(x)*v)) for x in np.arange(n_)*2*math.pi/n_]
        F+=[(k+i*n_+q,k+i*n_+(q+1)%n_,k+(i+1)*n_+(q+1)%n_,k+(i+1)*n_+q) for i in range(10) for q in range(n_)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m); me.shade_smooth(); o=common.link(bpy.data.objects.new(name,me)); o.visible_shadow=False
    l=bpy.data.lights.new(name,'POINT'); l.energy=e*w*w*env('FLASH',9000); l.color=(1,.60,.27); l.shadow_soft_size=.08; q=common.link(bpy.data.objects.new(name,l)); q.location=tuple(np.array(p)+np.array(d)*ln*.4)
def camera(t):
    g=(t-22)/4; return np.array([env('CX',-1.75)+.42*g,env('CY',-1.30)+.05*g,env('CZ',1.52)]),np.array([env('AX',2.6)+.42*g,env('AY',-.80),env('AZ',1.74)]),env('LENS',40)
def fixed(): a,b,l=camera(24.); return a,b,l
def draw(t,w,spp,out):
    common.reset(); sc=bpy.context.scene; M=[load(k) for k in WHO]; muz=[];pans=[]
    def man(k,loc,rz,sz,ci,rec=0.,bob=(0,0)):
        c,G,e=M[k%len(M)]; o=bpy.data.objects.new('m',None); o.instance_type='COLLECTION'; o.instance_collection=c; tilt=math.radians(-1.9*rec); o.matrix_world=Matrix.Translation(tuple(np.array(loc)+[bob[0],.030*rec,bob[1]]))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(tilt,4,'X')@Matrix.Diagonal((1,1,sz,1)); o['dyek']=1.; o['dye_c'],o['dye_t']=[list(x) for x in COL[ci%len(COL)]]; common.link(o); return np.array(o.matrix_world),G,e
    for i in range(ROW):
        p,rz,sz=spot(i); u=min(1,max(0,(t-24.0-.05*((i*5)%7))/1.5)); p=p+np.array([-.10*ease(u),1.75*(ease(u)*.5+u*.5),0]); rz+=-.10*ease(u); wk=math.sin(math.pi*u); br=.003*math.sin(2*math.pi*(t/3.4+i*.37)); X,G,e=man(i,p,rz+.006*math.sin(t*1.3+i*2),sz,i,kick(t-FIRE[i]-.035),(br*.5+.016*wk*math.sin(9*u),br*.6-.020*wk*abs(math.sin(9*u)))); at=lambda q: (X@np.r_[q,1.])[:3]; mz=at([G['x'],G['yb']-1.73,G['z']+.0]); pn=at([G['x']-.026,G['yb']-.46,G['z']+.012])
        muz.append((mz,FIRE[i])); pans.append((pn,FIRE[i])); d=t-FIRE[i]; f=-X[:3,1]; f/=np.linalg.norm(f)
        if 0<=d<.085: flame(pn,[-.35,0,.95],.10*(1.2-d*8),.020,9*(1-d*7),i*31+int(t*24),'pan%d'%i)
        if .035<=d<.110: flame(mz,f,.62*(1.25-(d-.035)*8),.062,13*(1-(d-.035)*9),i*17+int(t*24),'muzzle%d'%i)
    for i in range(1,ROW+1):      # the second row comes up between them: three slow steps, seen above the hips only
        r=np.random.default_rng(90+i); t0=24.15+r.uniform(0,.35); T=1.55; g=min(1,max(0,(t-t0)/T)); s=ease(g)*.35+g*.65; ph=g*3*math.pi; y=2.15-2.10*s+r.uniform(-.1,.1); amp=math.sin(math.pi*min(1,g)) if 0<g<1 else 0; man(i+1,(STEP*(i-.5)+r.uniform(-.08,.08),y,0),r.uniform(-.06,.06),r.uniform(.965,1.035),i+3,0,(.018*math.sin(ph)*amp,-.022*abs(math.sin(ph))*amp))
    loc,at,lens=camera(t); common.camera(tuple(loc),tuple(at),lens,fstop=env('F',3.2),focus=(STEP*1.0,-.1,1.55)); LC=dict(haze=(.90,.60,.33),top=(.13,.29,.60),away=(.26,.36,.52),cool=.45,sky=env('SKY',.70),dist=env('DIST',42),tufts=46); LC['from']=3.2
    mats=[m for m in bpy.data.materials if not m.name.startswith(('ember','pan','muzzle')) and m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].links for n in m.node_tree.nodes)]; world.veil(mats,SUN,LC); world.world(SUN,LC); meadow.meadow(SUN,LC,t,*fixed(),lambda x,y: .16 if -1.0<y<3.2 and x>-3 else min(1.,.16+(abs(y+1.0) if y<0 else y-3.2)*.55),front=((-.62,-1.50,1.50,8),),clear=lambda x,y: y>-7+.12*x); world.sun(SUN,env('KEY',8.),(1,.60,.29)); common.light('AREA',env('FILL',120),(.86,.88,1),(-2.5,-3.2,3.4),(2,0,1.3),3.)
    n=0 if os.environ.get('LITE') else smoke(t,muz,pans); sc=common.setup((w,round(w*9/16/2)*2),spp,.015); c=sc.cycles; c.max_bounces=7; c.volume_bounces=int(env('VB',2)); c.transparent_max_bounces=16; c.sample_clamp_indirect=5; c.volume_step_rate=env('VS',1.) if hasattr(c,'volume_step_rate') else 1; c.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.0); c_=sc.cycles_curves; c_.shape='RIBBONS'; c_.subdivisions=2; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); return n
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); 
        if os.path.exists(o) and os.path.getsize(o)>1000: continue
        t0=time.time(); q=o+'.part.png'; n=draw(i/24,w,spp,q); os.replace(q,o); print('PICTURE',i,'puffs',n,'seconds',round(time.time()-t0),flush=True)
