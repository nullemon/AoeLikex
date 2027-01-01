"""Scene 6b of "The Drum": 0:26 to 0:29, over the shoulders of the second row.   python scene6b.py first last width samples folder [step]
Pictures 624..695 of the film (12 more before and after). File number = picture + 1000.
Through the thin smoke of the first volley one sees shadows coming on, far off. At 26.5 s the second row fires; the smoke hides everything; it opens: the whole line lies on the ground, nobody stands.
From far, no blood, no faces, no horse. Same men, coats, sun and smoke as in scene6a.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Vector, Matrix
import common, world, meadow
import scene6a as A
from scene6a import env, ease, STEP, COL, SUN
os.environ.setdefault('FADE','1.9'); os.environ.setdefault('SMOKE','60'); N2=11; ORDER=[4,1,6,2,8,3,5,0,9,7,10]; FIRE=[0]+[26.5+.050*ORDER.index(i)+.011*((i*5)%3) for i in range(N2)]
FAR=[((.060,.085,.150),(.36,.37,.38)),((.17,.19,.21),(.055,.075,.14)),((.09,.12,.18),(.30,.30,.29)),((.25,.26,.27),(.08,.10,.17)),((.045,.06,.10),(.42,.41,.38))]
SWAP=27.42      # behind the thickest smoke
def bare(c):
    """the same man without gun, stand, horn and match: for the line far off"""
    q=bpy.data.collections.new(c.name+'_bare'); drop=('barrel','stock','butt','plate','serpent','jaw','match','ember','pan','lid','trigger','sight','notch','bead','band','rest','fork','rod','ram','gun','Sphere','coil','ring','pole','tine','spike','shoeing')
    par={o for o in c.objects if o.parent}      # the gun hangs on one empty
    for o in c.objects:
        if o in par or o.type=='EMPTY' or o.name.lower().startswith(tuple(x.lower() for x in drop)): continue
        q.objects.link(o)
    return q
def spear(M,L=2.7):
    me=bpy.data.meshes.new('spear'); V=[];F=[]
    for z,r in ((0,.014),(L,.011),(L+.01,.030),(L+.10,.026),(L+.32,.001)): V+=[(r*math.cos(a),r*math.sin(a)*(1 if z<=L else .3),z) for a in np.arange(8)*.7854]
    F=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(4) for j in range(8)]; me.from_pydata(V,[],F); [me.materials.append(m) for m in M]; me.polygons.foreach_set('material_index',[0]*8+[1]*24); return me
def shield(m):
    me=bpy.data.meshes.new('shield'); V=[];F=[]; R=[(0,.09),(.10,.085),(.20,.055),(.27,.012),(.29,0)]
    for r,z in R: V+=[(max(r,.001)*math.cos(a),max(r,.001)*math.sin(a),z) for a in np.arange(24)*2*math.pi/24]
    F=[(i*24+j,i*24+(j+1)%24,(i+1)*24+(j+1)%24,(i+1)*24+j) for i in range(4) for j in range(24)]; me.from_pydata(V,[],F); me.materials.append(m); me.shade_smooth(); return me
RUN={}
def runner(i,k):
    """one of seven running men with his spear (runners.npz: bodies of tools/blender/opening_army.py), at picture k of his 18"""
    if not RUN: z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'runners.npz')); RUN.update({q:z[q] for q in z.files})
    n='run%d'%i; me=bpy.data.meshes.get(n+'_%d'%k)
    if me: return me
    o=RUN[n+'_o']; V=RUN[n+'_v'][k]*o[3]+o[:3]; F=RUN[n+'_f']; me=bpy.data.meshes.new(n+'_%d'%k); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.update(calc_edges=True); me.shade_smooth()
    C=np.c_[RUN[n+'_c'],np.ones(len(V))]; at=me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',C.astype('f4').ravel()); m=bpy.data.materials.get('runner')
    if not m:
        from skin import NT
        m=bpy.data.materials.new('runner'); N=NT(m); c=N.add('ShaderNodeVertexColor'); c.layer_name='col'; ob=N.add('ShaderNodeObjectInfo'); q=N.add('ShaderNodeMix',{0:.38}); q.data_type='RGBA'; N.t.links.new(c.outputs[0],q.inputs[6]); N.t.links.new(ob.outputs['Color'],q.inputs[7]); b=N.add('ShaderNodeBsdfPrincipled',{'Roughness':.8}); N.t.links.new(q.outputs[2],b.inputs['Base Color']); N.out(b)
    me.materials.append(m); return me
def camera(t):
    g=(t-26)/3; return np.array([env('BX',1.30)+.10*g,env('BY',1.75)-.10*g,env('BZ',1.86)+.10*g]),np.array([env('TX',7.0),env('TY',-10.0),env('TZ',1.15)-.45*g]),env('LENS',38)
def trod(x,y):
    """trodden where the row stands and where the others came: there the grass is short, else they would not be seen"""
    if y>-1.0: return .16
    f=-17.5-.10*x+1.5*math.sin(x*.4); u=min(1.,.16+(-1.0-y)*.45); return u if y>f+3 else max(.24,u*(y-f)/3) if y>f else .24 if y>f-25 else .7
def draw(t,w,spp,out):
    common.reset(); sc=bpy.context.scene; M=[A.load(k) for k in A.WHO]; muz=[];pans=[]
    def inst(c,X,ci,col=COL): o=bpy.data.objects.new('m',None); o.instance_type='COLLECTION'; o.instance_collection=c; o.matrix_world=X; o['dyek']=1.; o['dye_c'],o['dye_t']=[list(x) for x in col[ci%len(col)]]; common.link(o); return np.array(o.matrix_world)
    for i in range(1,N2+1):      # as they stood at the end of 6a
        r=np.random.default_rng(90+i); r.uniform(0,.35); yj=r.uniform(-.1,.1); dx=r.uniform(-.08,.08); rz=r.uniform(-.06,.06); sz=r.uniform(.965,1.035); c,G,e=M[(i+1)%len(M)]; rec=A.kick(t-FIRE[i]-.035); br=.003*math.sin(2*math.pi*(t/3.2+i*.41))
        low=ease((t-27.55-.13*((i*3)%5))/1.1)      # after the shot the guns sink a little: they look
        X=inst(c,Matrix.Translation((STEP*(i-.5)+dx,.05+yj+.030*rec,br*.6))@Matrix.Rotation(rz+.004*math.sin(t*1.2+i),4,'Z')@Matrix.Rotation(math.radians(-1.9*rec+1.6*low),4,'X')@Matrix.Diagonal((1,1,sz,1)),i+3); at=lambda q: (X@np.r_[q,1.])[:3]; mz=at([G['x'],G['yb']-1.73,G['z']]); pn=at([G['x']-.026,G['yb']-.46,G['z']+.012]); muz.append((mz,FIRE[i])); pans.append((pn,FIRE[i])); d=t-FIRE[i]; f=-X[:3,1]; f/=np.linalg.norm(f)
        if 0<=d<.085: A.flame(pn,[-.35,0,.95],.10*(1.2-d*8),.020,9*(1-d*7),i*31+int(t*24),'pan%d'%i)
        if .035<=d<.110: A.flame(mz,f,.62*(1.25-(d-.035)*8),.062,13*(1-(d-.035)*9),i*17+int(t*24),'muzzle%d'%i)
    B=[bare(A.load(k)[0]) for k in ('far1','far2')]; iron=common.plain('iron_far',(.12,.12,.13),.45,1); wood=common.plain('wood_far',(.10,.055,.030)); hide=common.plain('hide_far',(.035,.028,.026),.45); sp=spear((wood,iron)); sh=shield(hide); rng=np.random.default_rng(17)
    def thing(me,X): o=common.link(bpy.data.objects.new(me.name,me)); o.matrix_world=X
    for j in range(int(env('MANY',64))):
        x=rng.uniform(-10,36); y=-17.5-rng.uniform(0,1)**1.3*21-.10*x+1.5*math.sin(x*.4); k=int(rng.integers(0,len(B))); yaw=rng.uniform(-1.1,1.1)+(math.pi if rng.random()<.35 else 0); s=rng.uniform(.95,1.05); side=rng.random(); a2=rng.uniform(0,6.283); q1,q2,q3=rng.uniform(-1,1,3); ph=rng.uniform(0,6.28)
        if t<SWAP:      # shadows that come on
            run=2.6*(t-SWAP); o=common.link(bpy.data.objects.new('runner',runner(j%7,(int(round(t*24))+3*(j*5%6))%18))); o.color=(*FAR[j%len(FAR)][0],1); o.matrix_world=Matrix.Translation((x,y+run,0))@Matrix.Rotation(math.pi/2+.12*q1,4,'Z')@Matrix.Diagonal((s,s,s,1))
        else:      # they lie: on the back, on the front, on the side, each his own way
            roll=math.radians(-90 if side<.42 else 90 if side<.80 else 90); lay=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(roll,4,'X')@Matrix.Rotation(math.radians(rng.uniform(-9,9)),4,'Z')
            inst(B[k],Matrix.Translation((x,y,.10))@lay@Matrix.Translation((0,0,-.85))@Matrix.Diagonal((1,1,s,1)),j,FAR)
            thing(sp,Matrix.Translation((x+q1,y+q2,.03))@Matrix.Rotation(a2,4,'Z')@Matrix.Rotation(math.radians(89.3),4,'X'))
            if j%3==0: thing(sh,Matrix.Translation((x+1.1*q2,y+.9*q3,.03))@Matrix.Rotation(.10*q1,4,'X')@Matrix.Rotation(a2,4,'Z'))
    loc,at,lens=camera(t); g=ease((t-27.3)/1.0); fo=np.array([3.0,-1.7,1.5])*(1-g)+np.array([9.,-20,.3])*g; common.camera(tuple(loc),tuple(at),lens,fstop=env('F',4.),focus=tuple(fo)); LC=dict(haze=(.90,.60,.33),top=(.13,.29,.60),away=(.26,.36,.52),cool=.45,sky=env('SKY',.70),dist=env('DIST',105),tufts=46); LC['from']=3.2
    mats=[m for m in bpy.data.materials if not m.name.startswith(('ember','pan','muzzle')) and m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].links for n in m.node_tree.nodes)]; world.veil(mats,SUN,LC); world.world(SUN,LC); meadow.meadow(SUN,LC,t,*camera(27.5),trod,nearest=62.,bushes=110,front=((2.72,.62,1.62,9),),clear=lambda x,y: abs(x-3-.45*(-y))<9+.25*(-y) and y>-44 and not(y>-9 and x<1.2)); world.sun(SUN,env('KEY',8.),(1,.60,.29)); common.light('AREA',env('FILL',90),(.86,.88,1),(-1.5,4.2,3.6),(2.5,0,1.3),3.)
    old=[(np.array([STEP*i,-1.75,1.5]),23.0+.058*i) for i in range(9)] if t<27.2 else []      # what is left of the first volley
    n=0 if os.environ.get('LITE') else A.smoke(t,old+muz,pans); sc=common.setup((w,round(w*9/16/2)*2),spp,.015); c=sc.cycles; c.max_bounces=7; c.volume_bounces=2; c.transparent_max_bounces=16; c.sample_clamp_indirect=5; c.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.0); c_=sc.cycles_curves; c_.shape='RIBBONS'; c_.subdivisions=2; sc.render.filepath=os.path.abspath(out); common.render(); return n
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),min(int(sys.argv[4]),64),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000))
        if os.path.exists(o) and os.path.getsize(o)>1000: continue
        t0=time.time(); q=o+'.part.png'; n=draw(i/24,w,spp,q); os.replace(q,o); print('PICTURE',i,'puffs',n,'seconds',round(time.time()-t0),flush=True)
