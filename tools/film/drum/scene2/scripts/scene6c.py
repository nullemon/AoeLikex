"""Scene 6b of "The Drum", anew (scene6c.py; owner, 2 January 2027: "uneven", "running fiercely", "running for their life", some still running after the shots). 0:26 to 0:29, over the shoulders of the second row.   python scene6c.py first last width samples folder [step]
Pictures 624..695 of the film (12 more before and after). File number = picture + 1000.
A swarm of enemies storms at the row (charge.py: recorded runs, everybody his own). At 26.5 s the second row fires; some go down; smoke; and out of the smoke the others still come, close now, the man with the sword in front.
No blood, no horse. Same men, coats, sun and smoke as in scene6a.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Vector, Matrix
import common, world, meadow
import scene6a as A
from scene6a import env, ease, STEP, COL, SUN, NT
import charge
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
    g=(t-26)/3; return np.array([env('BX',1.30)+.10*g,env('BY',1.75)-.10*g,env('BZ',1.86)+.10*g]),np.array([env('TX',7.0),env('TY',-10.0),env('TZ',1.15)-.12*g]),env('LENS',38)
def open_(x,y): return abs(x-3-.45*(-y))<9+.25*(-y) and y>-44 and not(y>-9 and x<1.2)
def _old(x,y):
    if y>-1.0: return .16
    f=-17.5-.10*x+1.5*math.sin(x*.4); u=min(1.,.16+(-1.0-y)*.45); return u if y>f+3 else max(.24,u*(y-f)/3) if y>f else .24 if y>f-25 else .7
def trod(x,y):
    """trodden where the row stands; before it knee-high, so that one sees the men run. Outside that as in scene6b.py: the same bushes and trees as before, which fit 6a"""
    u=_old(x,y); return min(u,.50+.16*math.sin(x*.9+1.3*math.sin(y*.5))) if open_(x,y) and y>-38 else u
def bend(N,P,t):
    """the men who run through the smoke drag it along and leave two curls behind them"""
    V=lambda op,a,b: N.add('ShaderNodeVectorMath',{0:a,1:b},operation=op).outputs[0]; n=0
    for m in charge.cast()[:12]:
        for ago,k in ((0.,1.),(.16,.85),(.34,.6)):
            c=charge.where(m,t-ago); v=(c-charge.where(m,t-ago-.05)); v/=max(np.linalg.norm(v),1e-6)
            if not -10.5<c[1]<-.6: continue
            d=V('SUBTRACT',P,(*c,1.05)); l=N.add('ShaderNodeVectorMath',{0:V('MULTIPLY',d,(1/.85,1/.85,1/1.25))},operation='LENGTH').outputs[1]; g=N.rng(l,0.,1.,k,0,True); side=N.add('ShaderNodeVectorMath',{0:d,1:(v[1],-v[0],0)},operation='DOT_PRODUCT').outputs[1]; cu=N.math('MULTIPLY',side,g)
            curl=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:d,1:(0,0,1)},operation='CROSS_PRODUCT').outputs[0],'Scale':cu},operation='SCALE').outputs[0]; drag=N.add('ShaderNodeVectorMath',{0:tuple(-.75*q for q in (*v,-.25)),'Scale':g},operation='SCALE').outputs[0]
            P=V('ADD',V('ADD',P,V('MULTIPLY',curl,(2.6,2.6,0))),drag); n+=1
    return P
def jet(p,d,ln,w,e,seed,name):
    """the fire before the barrel: a torn tongue without any skin (fire as light in the air, not as a shell), and sparks"""
    r=np.random.default_rng(seed); d=np.asarray(d,float)/np.linalg.norm(d); N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeNewGeometry').outputs[0]; V_=lambda op,a,b=None: N.add('ShaderNodeVectorMath',{0:a,**({1:b} if b is not None else {})},operation=op)
    shift=tuple(r.uniform(-9,9,3)); tor=N.add('ShaderNodeTexNoise',{'Vector':V_('ADD',P,shift).outputs[0],'Scale':4.2/ln,'Detail':5.,'Roughness':.62}).outputs[1]; off=N.add('ShaderNodeVectorMath',{0:V_('SUBTRACT',tor,(.5,.5,.5)).outputs[0],'Scale':ln*.34},operation='SCALE').outputs[0]
    rel0=V_('SUBTRACT',P,tuple(p)).outputs[0]; s0=N.math('DIVIDE',V_('DOT_PRODUCT',rel0,tuple(d)).outputs[1],ln); k=N.rng(s0,.02,.35,0,1,True); off=N.t.nodes.new('ShaderNodeVectorMath') if 0 else off
    sc_=N.add('ShaderNodeVectorMath',{0:off,'Scale':1.},operation='SCALE'); N.t.links.new(k.outputs[0] if hasattr(k,'outputs') else k,sc_.inputs['Scale']); rel=V_('ADD',rel0,sc_.outputs[0]).outputs[0]; s_=N.math('DIVIDE',V_('DOT_PRODUCT',rel,tuple(d)).outputs[1],ln); axis=N.add('ShaderNodeVectorMath',{0:tuple(d),'Scale':1.},operation='SCALE'); N.t.links.new(s_.outputs[0] if hasattr(s_,'outputs') else s_,axis.inputs['Scale']); q=N.add('ShaderNodeVectorMath',{0:axis.outputs[0],'Scale':ln},operation='SCALE').outputs[0]; rho=V_('LENGTH',V_('SUBTRACT',rel,q).outputs[0]).outputs[1]
    R=N.math('MULTIPLY',N.math('ADD',N.rng(s_,0,.42,.30,1.,True),N.rng(s_,.42,1.0,0,-.95,True)),w); body=N.rng(N.math('DIVIDE',rho,R),.15,1.,1,0,True); body=N.math('MULTIPLY',body,N.rng(s_,-.01,.02,0,1,True)); body=N.math('MULTIPLY',body,N.rng(s_,.80,1.02,1,0,True)); body=N.math('POWER',body,1.6)
    hot=N.math('MULTIPLY',body,N.rng(s_,.0,.9,1.,.30,True)); col=N.mix(N.rng(hot,.22,.95,0,1,True),(1,.17,.014),(1,.58,.19)); em=N.add('ShaderNodeEmission',{0:col,1:N.math('MULTIPLY',hot,e*5.5)}); o=N.add('ShaderNodeOutputMaterial'); N.t.links.new(em.outputs[0] if hasattr(em,'outputs') else em,o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1); b=bpy.context.object; b.name=name; b.matrix_world=Matrix.Translation(tuple(np.asarray(p)+d*ln*.5))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((w*4.2,w*4.2,ln*1.12,1)); b.data.materials.append(N.m); b.visible_shadow=False
    V=[];F=[]      # sparks, drawn out along their way
    for j in range(26):
        a=d+r.normal(0,.16,3); a/=np.linalg.norm(a); c=np.asarray(p)+a*ln*r.uniform(.5,1.9)**1.; L=a*r.uniform(.015,.06); u=np.cross(a,[0,.2,1.]); u/=np.linalg.norm(u); z=np.cross(a,u); h=r.uniform(.0012,.0028); i=len(V); V+=[tuple(c-L),tuple(c+u*h),tuple(c+z*h),tuple(c-u*h),tuple(c-z*h),tuple(c+L)]; F+=[(i,i+1,i+2),(i,i+2,i+3),(i,i+3,i+4),(i,i+4,i+1),(i+5,i+2,i+1),(i+5,i+3,i+2),(i+5,i+4,i+3),(i+5,i+1,i+4)]
    K=NT(bpy.data.materials.new(name+'_sparks')); K.out(K.add('ShaderNodeEmission',{0:(1,.42,.10,1),1:26.})); me=bpy.data.meshes.new(name+'s'); me.from_pydata(V,[],F); me.materials.append(K.m); common.link(bpy.data.objects.new(name+'s',me)).visible_shadow=False
    l=bpy.data.lights.new(name,'POINT'); l.energy=e*env('GLOW',16); l.color=(1,.56,.24); l.shadow_soft_size=.16; q=common.link(bpy.data.objects.new(name,l)); q.location=tuple(np.array(p)+d*ln*.55)
def thin(N,P,t):
    """when they burst out, the smoke before the nearest men opens by half and stays thick behind them"""
    k=ease((t-27.95)/.45)
    if k<=0: return 1.
    y=min(charge.where(m,t)[1] for m in charge.cast()[:5]); d=N.add('ShaderNodeVectorMath',{0:P,1:(0,1,0)},operation='DOT_PRODUCT').outputs[1]; return N.rng(d,y-1.1,y-.1,1+.5*k,1-.58*k,True)
BACK=[(np.array([x,-6.2-.5*math.sin(x*2.1),1.25]),27.42+.06*((i*5)%7)) for i,x in enumerate((1.2,3.1,5.2,7.1,9.3,11.6,14.0))]      # smoke that hangs farther out, behind those who break through; it grows while the near smoke hides it
def _smoke():
    """scene6a.smoke, but a young cloud is torn from its first picture on and never one round ball"""
    import inspect; q=inspect.getsource(A.smoke); W="'Scale':min(1.,r*1.1)},operation='SCALE').outputs[0]"
    assert W in q and "},operation='SCALE').outputs[0]; W=N.add" not in q
    q=q.replace("    n=0\n","    w2=N.add('ShaderNodeTexNoise',{'Vector':air,'Scale':7.5,'Detail':6.,'Roughness':.70}).outputs[1]; W2=N.add('ShaderNodeVectorMath',{0:w2,1:(.5,.5,.5)},operation='SUBTRACT').outputs[0]\n    n=0\n",1)
    q=q.replace("{0:P,1:N.add('ShaderNodeVectorMath',{0:W,"+W+"}","{0:N.add('ShaderNodeVectorMath',{0:P,1:N.add('ShaderNodeVectorMath',{0:W2,'Scale':.95*math.exp(-d*3.2)+.10},operation='SCALE').outputs[0]},operation='ADD').outputs[0],1:N.add('ShaderNodeVectorMath',{0:W,"+W+"}",1)
    q=q.replace("r*(1.35 if d<.25 else 1.15)","r*(1.15+1.1*math.exp(-d*6))",1).replace("N.rng(l,.55,1.0,1,0,True),mass)","N.rng(l,.55-.40*math.exp(-d*5),1.0,1,0,True),mass*min(1.,.35+d*3.))",1); k_="P=N.add('ShaderNodeNewGeometry').outputs[0]; dens=None"; assert k_ in q; q=q.replace(k_,k_+'; P=BEND(N,P,t)',1); k_="    dens=N.math('MULTIPLY',dens,N.rng(n1,.40,.60,.02,1.7,True));"; assert k_ in q; q=q.replace(k_,k_+" dens=N.math('MULTIPLY',dens,THIN(N,P0,t));",1).replace("; P=BEND(N,P,t)","; P0=P; P=BEND(N,P,t)",1); k_="location=(STEP*4.5,-3.0,1.75),scale=(STEP*15,7.4,3.5)"; assert k_ in q; q=q.replace(k_,"location=(STEP*4.5,-5.2,1.75),scale=(STEP*15,11.8,3.5)",1)
    G=dict(A.__dict__); G['BEND']=bend; G['THIN']=thin; exec(q,G); return G['smoke']
smoke=_smoke()
def bare_trunk(sc):
    """one far tree has lost its crown and stands there like a telephone pole: out with it. PATCH=1: draws only its strip (to mend pictures drawn before)"""
    from bpy_extras.object_utils import world_to_camera_view as see; from mathutils import Vector
    bpy.context.view_layer.update(); hit=[o for o in bpy.data.objects if o.name.startswith('tree') and abs(o.matrix_world.translation.x-39.8)<3 and abs(o.matrix_world.translation.y+117)<3]
    print('BARE TRUNK',[o.name for o in hit],flush=True); assert len(hit)==1,'bare trunk: %d trees at that place'%len(hit)
    o=hit[0]; o.hide_render=True
    if env('PATCH',0):
        q=[see(sc,sc.camera,Vector(c)) for c in ([o.matrix_world@Vector(c) for c in o.bound_box] if env('PATCH',0)==1 else charge.MARK['sword' if env('PATCH',0)==2 else 'head'].tolist())]; r=sc.render; mx,my=16/1920,16/1080
        r.use_border=True; r.use_crop_to_border=False; r.border_min_x=max(0,min(v.x for v in q)-mx); r.border_max_x=min(1,max(v.x for v in q)+mx); r.border_min_y=max(0,min(v.y for v in q)-my); r.border_max_y=min(1,max(v.y for v in q)+my)
        print('STRIP',[round(v) for v in (r.border_min_x*1920,(1-r.border_max_y)*1080,r.border_max_x*1920,(1-r.border_min_y)*1080)],flush=True)


def draw(t,w,spp,out):
    common.reset(); sc=bpy.context.scene; M=[A.load(k) for k in A.WHO]; muz=[];pans=[]
    def inst(c,X,ci,col=COL): o=bpy.data.objects.new('m',None); o.instance_type='COLLECTION'; o.instance_collection=c; o.matrix_world=X; o['dyek']=1.; o['dye_c'],o['dye_t']=[list(x) for x in col[ci%len(col)]]; common.link(o); return np.array(o.matrix_world)
    for i in range(1,N2+1):      # as they stood at the end of 6a
        r=np.random.default_rng(90+i); r.uniform(0,.35); yj=r.uniform(-.1,.1); dx=r.uniform(-.08,.08); rz=r.uniform(-.06,.06); sz=r.uniform(.965,1.035); c,G,e=M[(i+1)%len(M)]; rec=A.kick(t-FIRE[i]-.035); br=.003*math.sin(2*math.pi*(t/3.2+i*.41))
        low=ease((t-27.55-.13*((i*3)%5))/1.1)      # after the shot the guns sink a little: they look
        X=inst(c,Matrix.Translation((STEP*(i-.5)+dx,.05+yj+.030*rec,br*.6))@Matrix.Rotation(rz+.004*math.sin(t*1.2+i),4,'Z')@Matrix.Rotation(math.radians(-1.9*rec+1.6*low),4,'X')@Matrix.Diagonal((1,1,sz,1)),i+3); at=lambda q: (X@np.r_[q,1.])[:3]; mz=at([G['x'],G['yb']-1.73,G['z']]); pn=at([G['x']-.026,G['yb']-.46,G['z']+.012]); muz.append((mz,FIRE[i])); pans.append((pn,FIRE[i])); d=t-FIRE[i]; f=-X[:3,1]; f/=np.linalg.norm(f)
        if 0<=d<.085: A.flame(pn,[-.35,0,.95],.10*(1.2-d*8),.020,9*(1-d*7),i*31+int(t*24),'pan%d'%i)
        if .0<=d<.110: jet(mz,f,.95*(1.1-d*4),.105,13*(1-d*6),i*17+int(t*24),'muzzle%d'%i)
    charge.put(t,camera(t)[0])
    loc,at,lens=camera(t); g=ease((t-27.5)/.9); first=charge.where(charge.cast()[0],t); fo=np.array([3.0,-1.7,1.5])*(1-g)+np.array([*first,1.35])*g; common.camera(tuple(loc),tuple(at),lens,fstop=env('F',4.),focus=tuple(fo)); LC=dict(haze=(.90,.60,.33),top=(.13,.29,.60),away=(.26,.36,.52),cool=.45,sky=env('SKY',.70),dist=env('DIST',105),tufts=46); LC['from']=3.2
    mats=[m for m in bpy.data.materials if not m.name.startswith(('ember','pan','muzzle','Dots')) and m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].links for n in m.node_tree.nodes)]; world.veil(mats,SUN,LC); world.world(SUN,LC); meadow.meadow(SUN,LC,t,*camera(27.5),trod,nearest=62.,bushes=110,front=((2.72,.62,1.62,9),),clear=open_); world.sun(SUN,env('KEY',8.),(1,.60,.29)); common.light('AREA',env('FILL',90),(.86,.88,1),(-1.5,4.2,3.6),(2.5,0,1.3),3.)
    old=[(np.array([STEP*i,-1.75,1.5]),23.0+.058*i) for i in range(9)] if t<27.2 else []      # what is left of the first volley
    n=0 if os.environ.get('LITE') else smoke(t,old+muz+BACK,pans); sc=common.setup((w,round(w*9/16/2)*2),spp,.015); c=sc.cycles; sc.render.use_motion_blur=True; c.volume_biased=env('VOLSTEP',.5)>0; c.volume_step_rate=max(.05,env('VOLSTEP',.5));      # the quicker way through the smoke (VOLSTEP=0: the slow one)
    sc.render.motion_blur_shutter=.11; c.max_bounces=7; c.volume_bounces=2; c.transparent_max_bounces=16; c.sample_clamp_indirect=5; c.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=env('EXPO',.0); c_=sc.cycles_curves; c_.shape='RIBBONS'; c_.subdivisions=2; sc.render.filepath=os.path.abspath(out); bare_trunk(sc); common.render(); return n
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),min(int(sys.argv[4]),64),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000))
        if os.path.exists(o) and os.path.getsize(o)>1000: continue
        t0=time.time(); q=o+'.part.png'; n=draw(i/24,w,spp,q); os.replace(q,o); print('PICTURE',i,'puffs',n,'seconds',round(time.time()-t0),flush=True)
