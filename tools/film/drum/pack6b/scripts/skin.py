"""Skin, eyes: materials and eye geometry."""
import bpy, os, math
import numpy as np
import mh
class NT:
    """small helper: writes node trees in few words"""
    def __init__(s,mat): s.m=mat; mat.use_nodes=True; s.t=mat.node_tree; s.t.nodes.clear(); s.n=s.t.nodes
    def add(s,ty,inp=None,**kw):
        n=s.n.new(ty)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (inp or {}).items(): s.set(n,k,v)
        return n
    def set(s,n,k,v):
        i=n.inputs[k]
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif isinstance(v,bpy.types.Node): s.t.links.new(next(o for o in v.outputs if o.enabled),i)
        else:
            if hasattr(i,'default_value') and hasattr(i.default_value,'__len__') and not hasattr(v,'__len__'): v=[v]*len(i.default_value)
            if hasattr(v,'__len__') and not isinstance(v,str) and len(i.default_value)==4 and len(v)==3: v=(*v,1)
            i.default_value=v
    def math(s,op,a,b=0,c=0,clamp=False): return s.add('ShaderNodeMath',{0:a,1:b,2:c},operation=op,use_clamp=clamp).outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.add('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.set(n,0,f); s.set(n,6,a); s.set(n,7,b); return n.outputs[2]
    def noise(s,vec,scale,detail=4,rough=.55,dist=0): return s.add('ShaderNodeTexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs[0]
    def ramp(s,f,pts,interp='LINEAR'):
        n=s.add('ShaderNodeValToRGB',{0:f}); r=n.color_ramp; r.interpolation=interp
        while len(r.elements)<len(pts): r.elements.new(1)
        for e,(p,c) in zip(r.elements,pts):
            e.position=p; e.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return n.outputs[0]
    def rng(s,v,a,b,c=0,d=1,smooth=False): return s.add('ShaderNodeMapRange',{0:v,1:a,2:b,3:c,4:d},interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR').outputs[0]
    def attr(s,name): return s.add('ShaderNodeAttribute',attribute_name=name)
    def scale(s,vec,sc): return s.add('ShaderNodeVectorMath',{0:vec,1:sc},operation='MULTIPLY').outputs[0]
    def bump(s,h,dist,strength=1,normal=None):
        n=s.add('ShaderNodeBump',{'Height':h,'Distance':dist,'Strength':strength})
        if normal is not None: s.set(n,'Normal',normal)
        return n.outputs[0]
    def out(s,sh,disp=None):
        o=s.add('ShaderNodeOutputMaterial'); s.set(o,0,sh)
        if disp is not None: s.set(o,2,disp)
def img(name,cs='sRGB'):
    i=bpy.data.images.load(os.path.join(mh.SKIN,name),check_existing=True); i.colorspace_settings.name=cs; return i
def skin(tone=(0.50,0.36,0.27),dark=0.5,oil=0.5,lines=.8,dust=.6,name='skin',bcol=(.50,.52,.56),spots=.45,pdist=.00042,tex=('skin_old_asian_male.jpg','skin_middleage_african_male.jpg')):
    """tone multiplies; dark 0..1 mixes the lighter and darker CC0 skin photo"""
    N=NT(bpy.data.materials.new(name))
    uv=N.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0]
    P=N.attr('rest').outputs[1]
    a=N.add('ShaderNodeTexImage',{0:uv},image=img(tex[0]),interpolation='Cubic').outputs[0]
    b=N.add('ShaderNodeTexImage',{0:uv},image=img(tex[1]),interpolation='Cubic').outputs[0]
    a=N.mix(1,a,tone,'MULTIPLY'); col=N.mix(dark,a,N.mix(1,b,(1.25,1.12,1.0),'MULTIPLY'))
    col=N.add('ShaderNodeHueSaturation',{'Saturation':.86,'Value':1.0,'Color':col}).outputs[0]
    M=N.attr('mask').outputs[0]                       # r: sun-reddened, g: dark (under eyes, folds), b: beard shadow
    sep=N.add('ShaderNodeSeparateColor',{0:M}).outputs
    # uneven colour: blotches, freckles, sun
    n1=N.noise(P,38,5,.6); n2=N.noise(P,170,4,.6); n3=N.noise(P,14,3,.5)
    col=N.mix(N.rng(n1,.42,.66,0,.55),col,N.mix(1,col,(1.15,.93,.82),'MULTIPLY'))
    col=N.mix(N.rng(n2,.48,.72,0,.55),col,N.mix(1,col,(.70,.62,.58),'MULTIPLY'))
    col=N.mix(N.rng(n3,.40,.68,0,.50),col,N.mix(1,col,(.80,.80,.84),'MULTIPLY'))
    col=N.mix(N.math('MULTIPLY',sep[0],.42),col,N.mix(1,col,(1.12,.82,.72),'MULTIPLY'))
    col=N.mix(N.math('MULTIPLY',sep[1],.75),col,N.mix(1,col,(.55,.47,.47),'MULTIPLY'))
    col=N.mix(N.math('MULTIPLY',sep[2],.45),col,N.mix(1,col,bcol,'MULTIPLY'))
    scalp=N.attr('scalp').outputs['Fac']; col=N.mix(scalp,col,(.085,.074,.064))      # only where a head has this mask (else 0)
    fr=N.add('ShaderNodeTexVoronoi',{'Vector':P,'Scale':210,'Randomness':1}); 
    spot=N.math('MULTIPLY',N.math('LESS_THAN',fr.outputs[0],.17),N.math('GREATER_THAN',N.add('ShaderNodeSeparateColor',{0:fr.outputs[1]}).outputs[0],.90))
    col=N.mix(N.math('MULTIPLY',spot,spots),col,N.mix(1,col,(.42,.34,.32),'MULTIPLY'))
    # pores and fine creases, all in the unposed body's space so they move with him
    warp=N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':300}).outputs[1],(.0012,)*3)},operation='ADD').outputs[0]
    v1=N.add('ShaderNodeTexVoronoi',{'Vector':warp,'Scale':720}).outputs[0]
    pore=N.rng(v1,.0,.42,0,1,True)
    v2=N.add('ShaderNodeTexVoronoi',{'Vector':N.scale(warp,(1,1,1.7)),'Scale':900},feature='DISTANCE_TO_EDGE').outputs[0]
    cells=N.rng(v2,0,.22,0,1,True)
    fine=N.noise(P,1900,3,.6); mid=N.noise(N.scale(P,(1,1,2.2)),150,5,.6)
    porem=N.math('ADD',.35,N.math('MULTIPLY',sep[0],.8))
    h=N.math('ADD',N.math('MULTIPLY',pore,porem),N.math('MULTIPLY',cells,.38)); h=N.math('ADD',h,N.math('MULTIPLY',fine,.30))
    nb=N.bump(mid,.0016,.7); nb=N.bump(h,pdist,1.0,nb)
    # lines that weather has cut: at the corners of the eyes, on the brow, under the lids
    pl=N.add('ShaderNodeSeparateXYZ',{0:N.attr('polar').outputs[1]}).outputs; li=N.add('ShaderNodeSeparateColor',{0:N.attr('lines').outputs[0]}).outputs; w1=N.noise(P,60,3,.5); w2=N.noise(P,25,3,.5)
    def cutl(x,lo): return N.rng(N.math('ABSOLUTE',N.math('SINE',x)),0,lo,1,0,True)
    crow=N.math('MULTIPLY',cutl(N.math('ADD',N.math('MULTIPLY',pl[0],10.5),N.math('MULTIPLY',w1,2.4)),.30),li[0]); brow=N.math('MULTIPLY',cutl(N.math('ADD',N.math('MULTIPLY',pl[2],420),N.math('MULTIPLY',w2,6)),.38),li[1]); lid=N.math('MULTIPLY',cutl(N.math('ADD',N.math('MULTIPLY',pl[1],9),N.math('MULTIPLY',w1,2.5)),.30),li[2])
    ln=N.math('MULTIPLY',N.math('ADD',N.math('ADD',crow,N.math('MULTIPLY',brow,.7)),N.math('MULTIPLY',lid,.6)),N.rng(N.noise(P,90,3),.3,.6,.35,1)); nb=N.bump(N.math('MULTIPLY',ln,-1),.0008,lines,nb); col=N.mix(N.math('MULTIPLY',ln,  .28*lines),col,N.mix(1,col,(.55,.44,.40),'MULTIPLY'))
    # dust that sits on sweat
    du=N.math('MULTIPLY',N.rng(N.noise(P,22,6,.7),.50,.74,0,.42),dust); col=N.mix(du,col,(.40,.29,.19))
    r=N.math('SUBTRACT',.50,N.math('MULTIPLY',sep[0],.12*oil*2)); r=N.math('ADD',r,N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),.30))
    r=N.math('ADD',N.math('ADD',r,N.math('MULTIPLY',N.math('SUBTRACT',1,pore),.14)),N.math('MULTIPLY',du,.5))
    sweat=N.math('MULTIPLY',N.rng(N.noise(P,75,4,.6),.45,.62,0,1,True),N.math('ADD',.25,sep[0]))
    bs=N.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':r,'Normal':nb,'IOR':1.42,'Specular IOR Level':.5,
        'Subsurface Weight':N.rng(scalp,0,1,.8,.05),'Subsurface Scale':.0026,'Subsurface Radius':(.85,.42,.24),'Coat Weight':N.math('MULTIPLY',sweat,.36*oil),'Coat Roughness':.30,'Coat IOR':1.35},subsurface_method='RANDOM_WALK_SKIN')
    N.set(bs,'Coat Normal',N.bump(N.noise(P,520,3,.6),.0004,.6,nb))
    N.out(bs); return N.m
def eye_material(iris=(.050,.021,.009),shine=1.,spec=.5,white=1.,wave=.0002):
    N=NT(bpy.data.materials.new('eyeball')); P=N.attr('eyeco').outputs[1]   # x,y across the pupil, unit = eye radius
    s=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs
    rad=N.add('ShaderNodeVectorMath',{0:N.scale(P,(1,1,0))},operation='LENGTH').outputs[1]
    ang=N.math('ARCTAN2',s[0],s[1])
    fib=N.noise(N.add('ShaderNodeCombineXYZ',{0:N.math('COSINE',ang),1:N.math('SINE',ang),2:N.math('MULTIPLY',rad,.35)}).outputs[0],9,6,.75)
    t=N.rng(rad,.16,.48)
    ir=N.mix(N.rng(fib,.35,.68),tuple(c*.45 for c in iris),tuple(min(1,c*2.6) for c in iris))
    ir=N.mix(N.rng(t,.0,.35,1,0),ir,tuple(min(1,c*2.1) for c in (iris[0]*1.1,iris[1]*.8,iris[2]*.5)))
    ir=N.mix(N.rng(rad,.40,.49,0,1,True),ir,(.010,.008,.007))
    ir=N.mix(N.rng(rad,.150,.172,1,0,True),ir,(.0015,.0015,.0015))
    vein=N.add('ShaderNodeTexVoronoi',{'Vector':N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':5,'Detail':4}).outputs[1],.5)},operation='ADD').outputs[0],'Scale':4.5},feature='DISTANCE_TO_EDGE').outputs[0]
    v=N.math('MULTIPLY',N.rng(vein,.0,.035,1,0,True),N.rng(rad,.62,1.0,0,.55))
    scl=N.mix(N.rng(rad,.55,1.0),(.62,.55,.48),(.58,.38,.31)); scl=N.mix(v,scl,(.42,.07,.05)); scl=N.mix(N.rng(N.noise(P,3,3),.4,.7,0,.35),scl,(.55,.42,.27))
    scl=N.mix(1,scl,(white,)*3,'MULTIPLY'); c=N.mix(N.rng(rad,.465,.53,0,1,True),ir,scl)
    b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.28,'Specular IOR Level':spec,'Subsurface Weight':N.rng(rad,.5,.55,0,.6),'Subsurface Scale':.0015,'Subsurface Radius':(1,.4,.25)}); N.out(b)
    C=NT(bpy.data.materials.new('cornea')); P=C.attr('eyeco').outputs[1]
    g=C.add('ShaderNodeBsdfGlass',{'Roughness':.0,'IOR':1.336}); tr=C.add('ShaderNodeBsdfTransparent'); gl=C.add('ShaderNodeBsdfGlossy',{'Roughness':.03,'Normal':C.bump(C.noise(P,22,3),wave,.35)})
    fr=C.add('ShaderNodeFresnel',{'IOR':1.38}); lp=C.add('ShaderNodeLightPath')
    m=C.add('ShaderNodeMixShader',{0:C.math('MULTIPLY',fr,shine),1:tr,2:gl})
    C.out(m); return N.m,C.m
def make_eye(name,c,R,fwd,mats):
    """two shells: the white with a flat iris a little sunk, and a clear wet front with the cornea's bulge"""
    objs=[]
    nu,nv=48,96
    for part in (0,1):
        V=[];U=[]
        for i in range(nu+1):
            th=math.pi*(i/nu)**1.35 if i else 0
            for j in range(nv):
                ph=2*math.pi*j/nv; r=math.sin(th); z=math.cos(th)
                if part==0:
                    if r<.49 and z>0: z=.872-.055*(1-(r/.49)**2)
                    sc=.992
                else:
                    if z>0 and r<.55: z=z+.155*max(0,1-(r/.55)**2)**1.25
                    sc=1.006
                V.append((r*math.cos(ph)*sc,r*math.sin(ph)*sc,z*sc)); U.append((r*math.cos(ph) if z>0 else math.cos(ph)*(2-r),r*math.sin(ph) if z>0 else math.sin(ph)*(2-r),z))
        V=np.array(V);U=np.array(U)
        F=[((i+1)*nv+j,(i+1)*nv+(j+1)%nv,i*nv+(j+1)%nv,i*nv+j) for i in range(nu) for j in range(nv)]
        f=np.array(fwd,float); f/=np.linalg.norm(f); x=np.cross((0,0,1),f); x/=np.linalg.norm(x); y=np.cross(f,x)
        W=np.array(c)+R*(V@np.stack([x,y,f]))
        me=bpy.data.meshes.new(name+str(part)); me.from_pydata(W.tolist(),[],F); me.update()
        me.attributes.new('eyeco','FLOAT_VECTOR','POINT').data.foreach_set('vector',U.ravel()); me.shade_smooth()
        o=bpy.data.objects.new(me.name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(mats[part]); objs.append(o)
        if part: o.visible_shadow=False
    return objs

def sweat(D,L,M,n,seed=3):
    """small drops on brow, temple, nose and cheekbone"""
    import hair, common
    P,N,R,T=D; rng=np.random.default_rng(seed); e=np.array(L['leye']); no=np.array(L['nose']); ax=np.abs(R[:,0]); z=R[:,2]-e[2]; y=R[:,1]
    w=((z>.018)&(z<.045)&(y<e[1]+.07))*1.+1.2*np.exp(-(((ax-.066)/.012)**2+((z-.005)/.03)**2+((y-e[1]-.045)/.03)**2))+.5*np.exp(-(((ax-.04)/.015)**2+((z+.028)/.010)**2))*(y<e[1]+.03)+.5*np.exp(-((ax/.009)**2+((R[:,2]-no[2]-.012)/.014)**2))*(y<e[1])
    p,nn,_=hair.sample(D,w,n,rng); m=NT(bpy.data.materials.new('drops')); m.out(m.add('ShaderNodeBsdfPrincipled',{'Base Color':(1,1,1),'Roughness':.03,'IOR':1.33,'Transmission Weight':1})); V=[];F=[]; nu,nv=5,10
    for a,b in zip(p,nn):
        r=rng.uniform(.00025,.00075)*(1.35 if rng.random()<.12 else 1); t=np.cross(b,[.3,.2,.9]); t/=np.linalg.norm(t); s=np.cross(b,t); k=len(V)
        for i in range(nu+1):
            q=i/nu*np.pi*.5
            for j in range(nv): f=j/nv*2*np.pi; V.append(tuple(a+r*(np.sin(q)*(np.cos(f)*t+np.sin(f)*s)+(np.cos(q)*.62-.05)*b)))
        F+=[(k+(i+1)*nv+j,k+(i+1)*nv+(j+1)%nv,k+i*nv+(j+1)%nv,k+i*nv+j) for i in range(nu) for j in range(nv)]
    me=bpy.data.meshes.new('drops'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(m.m); o=common.link(bpy.data.objects.new('drops',me)); o.visible_shadow=False; return o
