"""Morning for the drummer: sky, sun, the army's spears far behind him, wet skin, dust on the drums. Used by scene7.py and scene10a.py."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, time, numpy as np
from mathutils import Vector
import common, skin, hair, world, d_pose
from skin import NT
import swing      # it sets where the one great drum stands and how it leans; it has to come before the next line
NRM=np.array(d_pose.DR['n'])
import fabric, zlib; fabric.hash=lambda s: zlib.crc32(str(s).encode())      # Python's own hash is another one at every start: the folds of the cloth jumped where a run was broken off and begun again

def beard(C):
    """by day one sees it: the grey runs softly into the dark of the beard, and the moustache lies close to the cheek"""
    C['hair']['beard']={**C['hair']['beard'],'soft':True}; C['hair']['moustache']={**C['hair']['moustache'],'close':1.,'len':.035,'up':.10,'twist':.22}
def flanks(k=.90):
    """with the arms high the skin of his sides hung on the upper arms and stood out like wings: below the armpit it follows the chest"""
    import body
    if hasattr(body,'_arm0'): return
    body._arm0=body.armature
    def armature(v,name='rig'):
        o,W=body._arm0(v,name); x,z=np.abs(v[:,0]),v[:,2]; sm=lambda a,b,q: (lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); sh,el=(np.array(o.data.bones[b+'.L'].head_local) for b in ('upperarm01','lowerarm01')); u=(el-sh)[[0,2]]; u/=np.linalg.norm(u); less=k*sm(.046,.082,-(x-sh[0])*(-u[1])+(z-sh[2])*(-u[0]))*sm(1.02,1.12,z)*(1-sm(.055,.130,(x-sh[0])*u[0]+(z-sh[2])*u[1])); W={a:list(w) for a,w in W.items()}; free={}
        for a in list(W):
            if a.startswith(('upperarm','lowerarm','shoulder','clavicle')):
                q=[]
                for i,w in W[a]:
                    c=less[i] if i<len(less) else 0
                    if c>0 and w>0: free[i]=free.get(i,0)+w*c; w=w*(1-c)
                    q.append((i,w))
                W[a]=q
        for a in ('spine01','spine02'):
            d={int(i):w for i,w in W[a]}
            for i,w in free.items(): u=float(sm(1.20,1.30,z[i])); d[int(i)]=d.get(int(i),0)+w*(u if a=='spine01' else 1-u)
            W[a]=list(d.items())
        return o,W
    body.armature=armature
def spears(t,sun,cfg,seed=5,n=1950,wind=1.,sink=-1.0):
    """the army stands far behind him: only shoulders, turbans and a wood of spears in the haze, beyond the edge of the rise he stands on. No flags."""
    r=np.random.default_rng(seed); V=[];F=[];M=[]; cnt=0
    def ring(c,rad,k=8,sq=1.): a=np.arange(k)*2*np.pi/k; return np.c_[c[0]+rad*np.cos(a),c[1]+rad*sq*np.sin(a),np.full(k,c[2])]
    def loft(S,m):
        nonlocal cnt
        k=len(S[0]); [V.append(s) for s in S]; F.extend((cnt+i*k+j,cnt+i*k+(j+1)%k,cnt+(i+1)*k+(j+1)%k,cnt+(i+1)*k+j) for i in range(len(S)-1) for j in range(k)); M.extend([m]*((len(S)-1)*k)); cnt+=k*len(S)
    for i in range(n):
        y=21+75*r.random()**1.15; x=r.uniform(-1.0,1.45)*y; x+=1.1*math.sin(x*.55+y*.2); h=r.uniform(.93,1.06); o=np.array([x,y,sink+r.uniform(-.06,.12)]); m=int(r.integers(0,4)); w=r.uniform(.9,1.1)
        loft([ring(o+[0,0,z*h],q*w,8,.62) for z,q in ((.0,.20),(.55,.25),(.95,.20),(1.25,.24),(1.42,.215),(1.49,.07),(1.56,.065))],m); loft([ring(o+[0,0,z*h],q,8) for z,q in ((1.53,.05),(1.58,.085),(1.66,.10),(1.70,.10))],4); loft([ring(o+[0,0,z*h],q,8) for z,q in ((1.665,.11),(1.70,.145),(1.77,.15),(1.83,.10),(1.85,.01))],5+int(r.integers(0,3)))
        if r.random()<.82:
            L=r.uniform(3.0,4.6); a=r.normal(0,.055)+.006*wind*math.sin(t*1.7+x*.3+r.uniform(0,1)); b=r.normal(0,.05); u=np.array([a,b,1.]); p=o+[.30*w,-.10,0]; loft([ring(p+u*z,q,5) for z,q in ((0,.027),(L,.022))],8); loft([ring(p+u*(L+z),q,6,.35) for z,q in ((0,.022),(.03,.050),(.12,.070),(.30,.034),(.52,.002))],9)
    me=bpy.data.meshes.new('army'); me.from_pydata(np.vstack(V).tolist(),[],F); C=[(.030,.050,.11),(.070,.080,.095),(.045,.058,.085),(.15,.135,.11),(.15,.085,.05),(.24,.22,.18),(.045,.065,.13),(.10,.10,.10),(.030,.018,.011),(.055,.056,.062)]
    for i,c in enumerate(C): N=NT(bpy.data.materials.new('army%d'%i)); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.42 if i==9 else .85}),sun,cfg,cfg['dist']*(2.6 if i>7 else 1))); me.materials.append(N.m)
    me.polygons.foreach_set('material_index',M); me.shade_smooth(); return common.link(bpy.data.objects.new('army',me))
def land(sun,cfg):
    N=NT(bpy.data.materials.new('land')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.6,6,.6); b=N.noise(P,11,6,.7); c=N.mix(N.rng(a,.3,.7),(.115,.088,.046),(.20,.145,.080)); c=N.mix(N.rng(b,.45,.7,0,.6),c,(.075,.066,.030)); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Normal':N.bump(b,.03,.8),'Specular IOR Level':.2}),sun,cfg,cfg.get('mist',cfg['dist']))); x=np.linspace(-160,160,161); Y=np.array([-60,-20,-6,0,4,7,9,10.5,12,14,17,30,90,400,2500.]); Z=np.array([0,0,0,0,.03,.20,.45,.60,.50,.10,-1.,-1.,-1.,-1.,-1.]); flat=cfg.get('flat'); Z=Z*0 if flat else Z; r=np.random.default_rng(2); w=0*x if flat else .5*np.sin(x*.21+1)      # flat: no rise behind him; its crest stood as a hard line before the mist
    +.3*np.sin(x*.53)+.2*np.sin(x*1.1+2); V=[(a*max(1,abs(y)/60),y,z+(.10*w[i] if 4<y<16 else 0)) for y,z in zip(Y,Z) for i,a in enumerate(x)]; F=[(i*161+j,i*161+j+1,(i+1)*161+j+1,(i+1)*161+j) for i in range(len(Y)-1) for j in range(160)]; me=bpy.data.meshes.new('land'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(N.m); common.link(bpy.data.objects.new('land',me))
def morning(t,sun,cfg,energy,col,army=True):
    w=world.world(sun,cfg); N=NT.__new__(NT); N.t=w.node_tree; N.n=w.node_tree.nodes; b=next(n for n in N.n if n.type=='BACKGROUND'); N.set(b,1,N.rng(N.add('ShaderNodeLightPath').outputs[0],0,1,cfg['sky']*cfg.get('fill',1.),cfg['sky']))      # what the sky gives as light is less than what one sees of it: the sun shapes him
    land(sun,cfg); common.light('SUN',energy,col,tuple(np.array(sun)*50),(0,0,0),math.radians(cfg.get('disc',1.2)))
    if army: spears(t,sun,cfg)
def open_bowl():
    """the bowl had a lid just under the skin: when the blow pushes the skin in, the copper showed through"""
    import bmesh
    for o in bpy.data.objects:
        if o.name.split('.')[0]=='bowl': bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)>4 and f.calc_center_median().z>-.05],context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
def eyes(shine=.22):
    """the whole bright sky mirrored in the eye lies on it like milk: the wet front mirrors little, one small light gives the glint"""
    for m in bpy.data.materials:
        if m.name.startswith('cornea'):
            for n in m.node_tree.nodes:
                if n.type=='MATH' and n.operation=='MULTIPLY' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='FRESNEL': n.inputs[1].default_value=shine
def glint(p,e,r=.06,c=(1,.86,.64)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=tuple(p)); o=bpy.context.object; m=bpy.data.materials.new('glint'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); q=n.nodes.new('ShaderNodeEmission'); q.inputs[0].default_value=(*c,1); q.inputs[1].default_value=e; n.links.new(q.outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
def wet(k=1.,rough=.20):
    """sweat: a thin wet layer in patches over the skin of body and face"""
    m=bpy.data.materials['skin']; N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; b=next(n for n in N.n if n.type=='BSDF_PRINCIPLED'); P=N.attr('rest').outputs[1]; w=N.rng(N.noise(P,26,5,.62),.40,.62,.15,1,True); f=N.rng(N.noise(P,160,4,.6),.35,.62,.35,1,True); N.set(b,'Coat Weight',N.math('MULTIPLY',N.math('MULTIPLY',w,f),.62*k,clamp=True)); N.set(b,'Coat Roughness',rough)
def drops(n,seed=8):
    """drops of sweat on chest, shoulders and arms"""
    o=bpy.data.objects['skin']; D=hair.dense(o); P,Nn,R,T=D; z=R[:,2]; w=((z>1.0)&(z<1.46)&(R[:,1]<.03)).astype(float); w*=.35+.65*np.exp(-((z-1.32)/.10)**2); rng=np.random.default_rng(seed); p,nn,_=hair.sample(D,w,n,rng); V=[];F=[]; nu,nv=5,10
    for a,b in zip(p,nn):
        r=rng.uniform(.0004,.0010)*(1.6 if rng.random()<.10 else 1); d=np.array([0,0,-1.]); t=d-b*(d@b); t/=np.linalg.norm(t)+1e-9; s=np.cross(b,t); k=len(V); ln=rng.uniform(1.,1.7)
        for i in range(nu+1):
            q=i/nu*np.pi*.5
            for j in range(nv): f=j/nv*2*np.pi; V.append(tuple(a+r*(np.sin(q)*(np.cos(f)*t*ln+np.sin(f)*s)+(np.cos(q)*.62-.05)*b)))
        F+=[(k+(i+1)*nv+j,k+(i+1)*nv+(j+1)%nv,k+i*nv+(j+1)%nv,k+i*nv+j) for i in range(nu) for j in range(nv)]
    me=bpy.data.meshes.new('bodydrops'); me.from_pydata(V,[],F); me.shade_smooth(); m=NT(bpy.data.materials.new('bodydrops')); m.out(m.add('ShaderNodeBsdfPrincipled',{'Base Color':(1,1,1),'Roughness':.03,'IOR':1.33,'Transmission Weight':1})); me.materials.append(m.m); q=common.link(bpy.data.objects.new('bodydrops',me)); q.visible_shadow=False
def specks(P,s,name='dust',col=(.75,.62,.45)):
    o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); V=(P[:,None]+s[:,None,None]*o[None]).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); m=NT(bpy.data.materials.new(name)); m.out(m.add('ShaderNodeMixShader',{0:.45,1:m.add('ShaderNodeBsdfDiffuse',{0:col}),2:m.add('ShaderNodeBsdfTranslucent',{0:col})})); me.materials.append(m.m); q=common.link(bpy.data.objects.new(name,me)); q.visible_shadow=False
def onskin(S,x,y,z): c=np.array(d_pose.skinpt(S)); a=np.array(d_pose.skinpt(S,1,0))-c; b=np.array(d_pose.skinpt(S,0,1))-c; return c+np.outer(x,a)+np.outer(y,b)+np.outer(z,NRM)
def leap(t,t0,S,n,seed,power=1.,at=(.05,.06)):
    """what lay on the skin of the drum is thrown up by the blow: thrown, slowed by the air, then it hangs and sinks"""
    d=t-t0
    if d<=0 or d>3: return
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); q=np.minimum(.31,np.abs(r.normal(0,.16,n))+.02*r.random(n)); near=np.exp(-(q/.17)**2); v=power*(.35+2.1*near)*r.uniform(.15,1.,n)**1.5; dr=r.uniform(3.5,7,n); up=v/dr*(1-np.exp(-dr*d)); fall=r.uniform(.03,.16,n)*d*d; out=(.10+.45*r.random(n))*v/dr*(1-np.exp(-dr*d)); z=up-fall
    x=np.cos(a)*(q+out)+at[0]*near+.05*d*d+.010*np.sin(d*3+a*3)*d; y=np.sin(a)*(q+out)+at[1]*near+.012*np.cos(d*2.6+a*5)*d; k=(z>.001)&(r.random(n)>(d-1.2)/1.8); s=r.lognormal(math.log(.00044),.5,n); specks(onskin(S,x[k],y[k],z[k]),s[k])
def finish(a,b,ln,fs,focus,w,spp,out,seed,expo,look='AgX - Medium High Contrast'):
    common.camera(tuple(a),tuple(b),ln,fstop=fs,focus=tuple(focus)); sc=common.setup((w,round(w*9/16/2)*2),spp,.015)
    if os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))
    sc.cycles.seed=seed; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look=look; sc.view_settings.exposure=expo; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); common.render()
def no_arm_shadow(his,cut=.165):
    """the shadow of arms and sticks ran over his chest and beard as a dark smear while he strikes. A second sun lights him alone: in its light only head, trunk and cloth throw shadows on him, arms and sticks do not. On drums and ground all shadows stay"""
    sun=next(o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN'); two=sun.copy(); two.data=sun.data.copy(); common.link(two)
    tool=lambda o: o.name.split('.')[0].rstrip('0123456789') in ('stick','grip','bowl','rim','band','hide','hoop','low','lace','ring','stand','leg','drumL','drumR','l'); man=[o for o in his if o.type in ('MESH','CURVES') and not tool(o)]
    b=next(o for o in man if o.type=='MESH' and 'rest' in o.data.attributes); n=len(b.data.vertices); R=np.zeros(n*3); b.data.attributes['rest'].data.foreach_get('vector',R); R=R.reshape(-1,3)
    import bmesh; bm=bmesh.new(); bm.from_mesh(b.data); bm.normal_update(); bm.verts.ensure_lookup_table()
    for i,v in enumerate(bm.verts): v.co-=v.normal*(.005+.022*float(np.clip((abs(R[i,0])-cut+.07)/.07,0,1))*(R[i,2]>.6))      # its edge at the shoulders lies deep inside, or it draws a dark slit in the armpit
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where((np.abs(R[:,0])>cut)&(R[:,2]>.6))[0]],context='VERTS'); me=bpy.data.meshes.new('trunk'); bm.to_mesh(me); bm.free(); tr=common.link(bpy.data.objects.new('trunk',me)); tr.matrix_world=b.matrix_world; tr.visible_camera=tr.visible_diffuse=tr.visible_glossy=tr.visible_transmission=False
    def group(name,L,state):
        c=bpy.data.collections.new(name); [c.objects.link(o) for o in L]
        for k in c.collection_objects: k.light_linking.link_state=state
        return c
    two.light_linking.receiver_collection=group('him',man,'INCLUDE'); sun.light_linking.receiver_collection=group('not him',man,'EXCLUDE'); two.light_linking.blocker_collection=group('arms',[b]+[o for o in his if o.type=='MESH' and o.name.split('.')[0] in ('stick','grip','bangle')],'EXCLUDE'); sun.light_linking.blocker_collection=group('trunk only',[tr],'EXCLUDE')
def film(draw,speed,most=12,shut=.5,mid=.5,apart=.02):
    """command line of scene1.py. Where the stick is fast, several moments become one picture (real blur), so many that no ghosts are seen: one for each 2 cm (scene 7: 1.1 cm)"""
    from PIL import Image
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True); most=int(os.environ.get('BLUR',most)); str_=float(os.environ.get('STRANDS',1))
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time(); t=i/24
        if os.path.exists(o): continue
        v=speed(t); n=1 if most<2 or v<1.1 else int(min(most,max(5,math.ceil(v*shut/24/apart))))
        if n==1: draw(t,w,spp,o+'.part.png',i+500,str_); os.replace(o+'.part.png',o)
        else:
            import moments; md=os.path.join(d,'moments','%04d'%(i+1000)); os.makedirs(md,exist_ok=True)      # each moment is kept; moments.py joins them by following the movement, without steps (it needs ffmpeg)
            for k in range(n):
                p=os.path.join(md,'%03d.png'%k)
                if not os.path.exists(p): draw(t+(k/(n-1)-mid)*shut/24,w,max(24,spp*2//n),p+'.part.png',i*20+k,str_); os.replace(p+'.part.png',p)
            moments.join(md,o)
        print('PICTURE',i,'speed',round(v,1),'moments',n,'seconds',round(time.time()-t0),flush=True)
