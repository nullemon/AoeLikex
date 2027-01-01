"""The place of scene 9 in the dress of scene 8 (wall8/grass8.py, green8.py and stone8.py, the last taken over word for word as stone8.py here; branch claude/legends-handover-laptop, f06b60ac): the same earth, the same lighter, greener grass, algae from the foot of the wall upwards, the same vines over the stones; and real trees beyond the gap.
put_on(S): S is scene9; its own file stays as it is. Everything from own random numbers, nothing is loaded."""
import base, bpy, math, numpy as np
from mathutils import Vector
import common, world, ruin, green, wear
from skin import NT
GREEN,OLIVE,STRAW,PALE=(.075,.130,.030),(.145,.170,.046),(.40,.285,.115),(.55,.43,.22)      # grass8
def lin(h): v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in v)
def grassmat(sun,cfg,dist):
    """grass8.tint: green, olive, straw, pale; fewer dry blades than at noon in scene 8's corners, and light falls through"""
    N=NT(bpy.data.materials.new('grass8')); r=N.add('ShaderNodeObjectInfo').outputs['Random']; q=N.attr('q').outputs[2]; h=N.attr('h').outputs[2]; P=N.add('ShaderNodeNewGeometry').outputs[0]; dry=N.math('ADD',N.math('ADD',N.math('MULTIPLY',r,.30),N.math('MULTIPLY',q,.34)),N.math('SUBTRACT',N.math('MULTIPLY',N.noise(P,.35,3,.6),.55),.16)); dry=N.math('ADD',dry,N.math('MULTIPLY',h,.14)); br=lambda c: tuple(1.9*x for x in c); c=N.ramp(dry,[(0,br(GREEN)),(.50,br(OLIVE)),(.86,STRAW),(1,PALE)]); c=N.mix(N.rng(h,0,.35,.60,0),c,N.mix(1,c,(.55,.52,.34),'MULTIPLY')); a=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.62,'Specular IOR Level':.25}); N.out(world.haze(N,N.add('ShaderNodeMixShader',{0:.42,1:a,2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.15,1.25,.70),'MULTIPLY')})}),sun,cfg,dist)); return N.m
def earth(sun,cfg):
    """grass8.earth: its colours, its cracks"""
    N=NT(bpy.data.materials.new('wallearth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a,b,f=N.noise(P,.9,6,.65),N.noise(P,3.6,6,.68),N.noise(P,34,5,.7); H=lambda h: lin(h); c=N.mix(N.rng(a,.36,.64),H('#a37c4e'),H('#7c5a38')); c=N.mix(N.rng(b,.46,.70,0,.75),c,H('#5f452c')); c=N.mix(N.rng(N.noise(P,2.1,5,.6),.56,.74,0,.55),c,H('#c2a070')); c=N.mix(N.rng(f,.50,.72,0,.45),c,H('#cfae80')); g=N.attr('grow').outputs[2]; c=N.mix(N.math('MULTIPLY',g,.60),c,H('#57502b'))
    wob=N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':3,'Detail':3}).outputs[1],(.16,)*3)},operation='ADD').outputs[0]; cr=N.math('MULTIPLY',N.rng(N.add('ShaderNodeTexVoronoi',{'Vector':wob,'Scale':5.2},feature='DISTANCE_TO_EDGE').outputs[0],0,.020,1,0,True),N.rng(N.noise(P,.75,4,.6),.50,.62)); c=N.mix(N.math('MULTIPLY',cr,.7),c,H('#33230f')); h=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',f,.5),b),N.math('MULTIPLY',cr,.8)); n=N.bump(h,.022,.9); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Specular IOR Level':.2,'Normal':n}),sun,cfg,cfg['dist'])); return N.m
def algae(m):
    """green8.algae: high in some places, low in others, with a black rim where it dries; moss in the joints"""
    N=wear._nt(m); P=N.add('ShaderNodeNewGeometry').outputs[0]; z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]; tall=N.noise(N.scale(P,(1.,1.05,.22)),1.,4,.6); fine=N.noise(P,7.,6,.72); run=N.noise(N.scale(P,(4.5,5.,.30)),1.2,4,.6); M,A,S=(lambda a,b:N.math('MULTIPLY',a,b)),(lambda a,b:N.math('ADD',a,b)),(lambda a,b:N.math('SUBTRACT',a,b))
    br=N.attr('br').outputs[2]; v=A(S(M(N.rng(tall,.30,.70),2.35),M(z,.52)),A(M(S(fine,.5),1.1),M(S(run,.5),.9))); a=M(N.rng(v,.22,.78),S(1.,br)); col=N.mix(N.rng(N.noise(P,3.3,5,.65),.36,.64),lin('#2b3419'),lin('#566233')); col=N.mix(N.rng(N.noise(P,16.,4,.7),.52,.72,0,.7),col,lin('#1b1d12')); rim=M(M(N.rng(v,.02,.30),N.rng(v,.34,.70,1,0)),S(1.,br)); wear.over(N,lambda c: N.mix(M(rim,.45),N.mix(M(a,.80),c,col),lin('#2b271c'))); return m
class Words:
    """the words in which scene 8 writes its materials (Mat in tools/blender/opening_film.py), for a material that is already there"""
    def __init__(s,m): s.N,s.L=m.node_tree.nodes,m.node_tree.links
    def put(s,v,k):
        if hasattr(v,'is_output'): s.L.new(v,k)
        elif isinstance(v,str): k.default_value=(*lin(v),1) if len(k.default_value)==4 else lin(v)
        elif np.ndim(v) and len(v)==3 and len(k.default_value)==4: k.default_value=(*v,1)
        else: k.default_value=v
    def node(s,kind,*a,out=0,**k):
        n=s.N.new('ShaderNode'+kind)
        for q in [q for q in k if hasattr(n,q)]: setattr(n,q,k.pop(q))
        for i,v in enumerate(a): s.put(v,n.inputs[i])
        for q,v in k.items(): s.put(v,n.inputs[q.replace('_',' ')])
        return n.outputs[out]
    def f(s,op,a,b=0.,c=0.): return s.node('Math',a,b,c,operation=op)
    def v(s,op,a,b=(0,0,0)): n=s.N.new('ShaderNodeVectorMath'); n.operation=op; s.put(a,n.inputs[0]); s.put(b,n.inputs['Scale' if op=='SCALE' else 1]); return n.outputs[0]
    def map(s,x,a,b,c=0.,d=1.): return s.node('MapRange',x,a,b,c,d)
    def noise(s,p,scale,detail=3,rough=.55,out=0): return s.node('TexNoise',out=out,Vector=p,Scale=scale,Detail=detail,Roughness=rough)
    def mix(s,t,a,b): n=s.N.new('ShaderNodeMix'); n.data_type='RGBA'; s.put(t,n.inputs[0]); s.put(a,n.inputs[6]); s.put(b,n.inputs[7]); return n.outputs[2]
def old(m):
    """the old hand-cut face of scene 8's stones (chisel, layers, cracks, holes, flakes, lichen) over our sandstone. Its x is the depth of the stone, ours is y"""
    import stone8; w=Words(m); P=next(n for n in w.N if n.type=='BSDF_PRINCIPLED'); own=w.node('SeparateXYZ',w.node('Attribute',attribute_name='own',out=1)).node.outputs; rest=w.node('CombineXYZ',own[1],own[0],own[2]); t=w.node('Attribute',attribute_name='tint',out=2); c=w.node('CombineXYZ',t,w.f('MULTIPLY',t,7.3),w.f('MULTIPLY',t,3.1)); g=w.node('NewGeometry').node.outputs; ed=w.map(g[7],.515,.60); b0=P.inputs['Base Color'].links[0].from_socket; n0=P.inputs['Normal'].links[0].from_socket; br=w.node('Attribute',attribute_name='br',out=2); col,h=stone8.wear(w,b0,rest,g[0],br,ed,c)
    fresh=w.mix(w.map(w.noise(rest,30.,5,.7),.3,.7),'#a98d68','#d9c4a0'); fresh=w.mix(w.map(w.noise(rest,3.,4,.6),.5,.75,0,.5),fresh,'#9a7753'); col=w.mix(br,col,fresh); up=w.node('SeparateXYZ',g[1]).node.outputs[2]; n7=w.map(w.noise(g[0],7.,4,.6),.35,.6); col=w.mix(w.f('MULTIPLY',w.map(up,.45,.95,0,.55),n7),col,'#c0a57f'); col=w.mix(w.f('MULTIPLY',w.map(g[7],.44,.485,.5,0.),n7),col,'#c8ad84'); h=w.f('ADD',h,w.f('MULTIPLY',w.f('MULTIPLY',w.noise(rest,55.,5,.72),br),.020)); w.L.new(col,P.inputs['Base Color']); w.L.new(w.node('Bump',Height=h,Distance=1.,Strength=1.,Normal=n0),P.inputs['Normal']); return m
def leafcol(name,sun,cfg,trans=.35,light=1.):
    """colour written on every leaf (attribute c), in this scene's air"""
    N=NT(bpy.data.materials.new(name)); c=N.mix(1,N.attr('c').outputs[0],(light,)*3,'MULTIPLY'); N.out(world.haze(N,N.add('ShaderNodeMixShader',{0:trans,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55,'Specular IOR Level':.3}),2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.5,1.6,.7),'MULTIPLY')})}),sun,cfg,cfg['dist'])); return N.m
VINES=((-5.6,4.4,1),(-4.1,2.6,2),(-3.25,1.7,3),(3.55,2.9,4),(4.9,5.6,5),(6.6,2.6,6),(8.1,4.9,7),(10.2,3.6,8),(12.8,5.8,9),(15.5,4.2,10),(19.,5.4,11))      # where along the wall, how high
HEART=np.array([(0,0),(.16,.34),(.46,.46),(.78,.24),(1.06,0),(.78,-.24),(.46,-.46),(.16,-.34),(.50,0)]); HF=[(8,i,(i+1)%8) for i in range(8)]
def climb(r,y0,top):
    """the stems of one vine, as in green8"""
    todo=[(y0,0.,r.normal(0,.15),top*1.25,.019)]; out=[]
    while todo and len(out)<130:
        y,z,a,left,th=todo.pop(0); P=[(y,z,th)]; n=max(3,int(left/.05)); lean=r.normal(0,.25)
        for i in range(n):
            a+=r.normal(0,.20)-.10*(a-lean); y+=.05*math.sin(a); z+=.05*math.cos(a)
            if z<.02 or z>top: break
            P.append((y,z,max(.006,th*(1-.7*i/n))))
            if r.random()<.105 and left>.35: todo.append((y,z,a+r.choice([-1,1])*r.uniform(.5,1.25),left*(1-i/n)*r.uniform(.35,.75),max(.007,th*(1-.8*i/n)*.7)))
        out.append(np.array(P))
    return out
def vines(S,walls,mat):
    """they lie on the real stones of this wall: every point is sought by a ray from the front; over the gap nothing grows"""
    U=np.r_[S.U,0]; V=np.r_[S.V,0]; Z=np.array([0,0,1.]); bpy.context.view_layer.update(); vt=[];fc=[];co=[]; n=0; miss=0
    def face(y,z):
        best=None
        for w in walls:
            ok,p,_,_=w.ray_cast(Vector(tuple(-U*(S.WALL-1.2)+V*y+Z*z)),Vector(tuple(-U)),distance=1.75)
            if ok and (best is None or np.array(p)@U>best@U): best=np.array(p)
        return best
    for y0,top,seed in VINES:
        r=np.random.default_rng(900+seed); g0=np.array((.055,.105,.026))*r.uniform(1.,1.35)
        for P in climb(r,y0,top):
            last=None
            for i,(y,z,th) in enumerate(P):
                p=face(y,z)
                if p is None: last=None; miss+=1; continue
                p=p+U*.006
                if last is not None and np.linalg.norm(p-last)<.16:
                    d=p-last; d/=np.linalg.norm(d)+1e-9; s=np.cross(d,U); w=th*.5; vt+=[last-s*w,last+U*w*1.3,last+s*w,p-s*w,p+U*w*1.3,p+s*w]; fc+=[(n,n+1,n+4,n+3),(n+1,n+2,n+5,n+4)]; co+=[np.array((.190,.135,.075))]*6; n+=6
                last=p
                for _ in range(r.poisson(3.0*(1-.35*i/max(1,len(P))))):
                    size=r.uniform(.036,.108)*(1-.45*i/max(8,len(P))); c=p+U*r.uniform(.006,.035)+V*r.normal(0,.03)+Z*r.normal(0,.03); a=r.normal(0,.55); dn=U*(.28+.25*r.random())+V*math.sin(a)-Z*math.cos(a); dn/=np.linalg.norm(dn); nm=U+V*r.normal(0,.35)+Z*r.uniform(.1,.7); sd=np.cross(nm,dn); sd/=np.linalg.norm(sd); nm=np.cross(dn,sd); q=c+size*(HEART[:,:1]*dn+HEART[:,1:]*sd*.95+(np.abs(HEART[:,1:])*.32-.10*HEART[:,:1]**2)*nm); u=r.random(); col=np.array((.30,.20,.055)) if u<.05 else np.array((.24,.22,.045)) if u<.14 else g0*r.uniform(.6,1.5)+np.array((.035,.03,0))*r.random()**2; vt+=list(q); fc+=[tuple(n+k for k in f) for f in HF]; co+=[col]*8+[col*1.25]; n+=9
    me=bpy.data.meshes.new('vine'); me.from_pydata(np.array(vt).tolist(),[],fc); at=me.attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.array(co),np.ones(len(co))].astype('f').ravel()); me.materials.append(mat); common.link(bpy.data.objects.new('vine',me)); print('vines: points',len(vt),'beside the wall',miss)
def tube(V,F,C,P,R,k,col):
    """one limb: a smooth line of points P, thickness R"""
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; e=np.cross(T,[.31,.9,.2]); e/=np.linalg.norm(e,axis=1)[:,None]; f=np.cross(T,e); a=np.arange(k)*2*np.pi/k; n=sum(map(len,V)); V.append((P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*e[:,None]+np.sin(a)[None,:,None]*f[:,None])).reshape(-1,3)); m=len(P); F+=[(n+i*k+j,n+i*k+(j+1)%k,n+(i+1)*k+(j+1)%k,n+(i+1)*k+j) for i in range(m-1) for j in range(k)]; C.append(np.tile(col,(m*k,1)))
def tree(seed,kind):
    """a grown tree: a trunk straight or a little leaning, thick at the foot, that forks once or twice into strong limbs; from them boughs, and the leaves about the tips. kind: height, trunk's thickness, where it forks, number of limbs, how far they spread, leaves"""
    r=np.random.default_rng(seed); H,th,fork,limbs,wide,nl,ls,cols=kind; bark=np.array((.105,.080,.058))*r.uniform(.85,1.2); V=[];F=[];C=[]; tips=[]; lean=r.normal(0,.055,2); top=np.array([lean[0]*fork,lean[1]*fork,fork]); u=np.linspace(0,1,8)[:,None]; base_=np.array([0,0,-.25]); P=base_*(1-u)+top*u+np.c_[.05*np.sin(u*2.2+seed)*u,.04*np.sin(u*2.7)*u,0*u]; R=th*(1-.28*u[:,0])*(1+.55*np.exp(-u[:,0]*9)); tube(V,F,C,P,R,12,bark); top=P[-1]
    def bough(p,d,l,rad,lev):
        d=d/np.linalg.norm(d); e=p+d*l+np.array([0,0,.10*l]); v=np.linspace(0,1,6)[:,None]; s=r.normal(0,.055*l,3); Q=p*(1-v)+e*v+s*np.sin(np.pi*v); tube(V,F,C,Q,rad*(1-.42*v[:,0]),9 if rad>.07 else 6 if rad>.025 else 4,bark*r.uniform(.9,1.1)); out=Q[-1]-Q[-2]; out/=np.linalg.norm(out)
        if lev<=1: tips.extend([Q[3],Q[-1]])
        if lev==0: return
        for j in range(3 if lev>1 else 4):
            a=r.uniform(0,6.283); side=np.cross(out,[math.cos(a),math.sin(a),.3]); side/=np.linalg.norm(side); q=Q[-1] if j<2 else Q[int(r.integers(3,5))]; bough(q,out*r.uniform(.7,1.)+side*r.uniform(.45,.9)*(1. if lev<3 else .8)+np.array([0,0,.12]),l*r.uniform(.58,.80),rad*.58*r.uniform(.72,1.0),lev-1)
    a0=r.uniform(0,6.283)
    for i in range(limbs): a=a0+i*6.283/limbs+r.normal(0,.25); e=r.uniform(.75,1.15)/wide; bough(top-np.array([0,0,.10*i]),np.array([math.cos(a),math.sin(a),e]),(H-fork)*r.uniform(.36,.46),th*r.uniform(.56,.70),3)
    T=np.array(tips); hi,lo=T[:,2].max(),T[:,2].min(); k=r.integers(0,len(T),nl); Q=T[k]+r.normal(0,1,(nl,3))*[1,1,.65]*.42; d=r.normal(0,1,(nl,3)); d[:,2]-=.5; d/=np.linalg.norm(d,axis=1)[:,None]; e=np.cross(d,r.normal(0,1,(nl,3))); e/=np.linalg.norm(e,axis=1)[:,None]; l=ls*r.uniform(.7,1.35,(nl,1)); n=sum(map(len,V)); nb=len(F); V.append(np.stack([Q,Q+d*l*.5+e*l*.27,Q+d*l,Q+d*l*.5-e*l*.27],1).reshape(-1,3)); F+=(n+np.arange(nl)[:,None]*4+np.arange(4)).tolist(); f=np.clip(.25+.55*(Q[:,2]-lo)/(hi-lo)+r.normal(0,.16,nl),0,1)[:,None]; C.append(np.repeat(np.array(cols[0])*(1-f)+np.array(cols[1])*f,4,0)); me=bpy.data.meshes.new('tree8'); me.from_pydata(np.vstack(V).tolist(),[],F); me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.vstack(C),np.ones(sum(map(len,C)))].astype('f').ravel()); me.polygons.foreach_set('use_smooth',[i<nb for i in range(len(F))]); return bpy.data.objects.new('tree8_%d'%seed,me),nb
KINDS=[(10.5,.30,2.6,3,1.00,46000,.20,((.065,.110,.022),(.165,.225,.050))),      # neem
       (8.8,.36,1.7,4,1.15,44000,.23,((.045,.085,.018),(.115,.165,.040))),      # mango: low fork, dark and broad
       (7.2,.20,2.1,3,1.45,26000,.15,((.095,.125,.040),(.200,.225,.085))),      # babul: wide and light
       (12.,.34,3.6,2,.85,42000,.21,((.070,.105,.025),(.180,.215,.055)))]      # a tall one with two stems above the fork
def grow(S,x,y):
    """0..1 how much grows there: little where the men run"""
    P=np.c_[x,y]; return np.clip(S.calm(P)*.75+.55*green.patch(P,3,.8)-.18,0,1)
def plants(S,cfg):
    """grass in many clumps, lighter and greener; thick at the foot of the wall; bushes; four different trees"""
    sun=tuple(S.SUN); mat=grassmat(sun,cfg,cfg['dist']); G=green.Plants(sun,cfg,cfg['dist']); r=np.random.default_rng(114); cam=np.array([-1.2,-3.6]); U,V=S.U,S.V; on=lambda P: np.c_[P,S.relief(P)]
    for L in (G.tall,G.short,G.trod):
        for o in L: o.data.materials.clear(); o.data.materials.append(mat)
    def pts(n,rad,mid=(1.,1.5)): a=r.uniform(0,6.283,n); d=rad*np.sqrt(r.random(n)); return np.c_[mid[0]+d*np.cos(a),mid[1]+d*np.sin(a)]
    wall=lambda P: (np.abs(P@U+S.WALL+.55)<.62)&~((P@V>-2.6)&(P@V<3.0)); lie=np.array([s.shield_at(40.)[:2,3] for s in S.men_().values() if s.drop]); lie=lie if len(lie) else np.array([[999.,999.]]); off_=lambda P: np.linalg.norm(P[:,None]-lie[None],axis=2).min(1)>.36; way=np.array(CLEAR) if CLEAR else None; far=lambda P,d: (np.linalg.norm(P-cam,axis=1)>d)&(True if way is None else (np.linalg.norm(P[:,None]-way[None,:,:2],axis=2)>way[None,:,2]).all(1))
    P=pts(30000,17); k=(S.calm(P)>.30)&~wall(P)&far(P,1.5)&(green.patch(P,3,.55)+r.uniform(-.2,.2,len(P))>.50); green.scatter(G.tall,on(P[k]),r.uniform(.45,1.0,k.sum()),1)
    P=pts(36000,48); k=(np.hypot(P[:,0]-1,P[:,1]-1.5)>16)&(green.patch(P,4,.35)>.30); green.scatter(G.tall,on(P[k]),r.uniform(1.0,1.8,k.sum()),2)
    P=pts(34000,10.5,(0.,.5)); q=green.patch(P,6,.7)+.35*S.calm(P); k=(q+r.uniform(-.22,.22,len(P))>.50)&~wall(P)&off_(P)&far(P,1.2); green.scatter(G.trod+G.short,on(P[k]),r.uniform(.65,1.35,k.sum())*(.75+.5*q[k]),3,.2)
    P=pts(26000,15); k=far(P,.5)&(S.calm(P)>.04)&(green.patch(P,7,.8)>.44)&~wall(P)&off_(P); green.scatter(G.short,on(P[k]),r.uniform(.6,1.3,k.sum()),4)
    b=r.uniform(-8.5,24,5200); a=-S.WALL+.05+np.abs(r.normal(0,.30,len(b))); k=((b<-2.7)|(b>3.1))&(r.random(len(b))<.35+.65*green.patch(np.c_[b,0*b],9,.9)); P=a[k,None]*U+b[k,None]*V; green.scatter(G.tall+G.short,on(P),r.uniform(.45,1.05,k.sum()),15)      # the foot of the wall, as in scene 8
    P=np.array([U*q+V*w for q,w in ((-3.6,7.0),(-4.3,9.),(-3.3,11.5),(-4.2,-4.2),(-1.5,7.6),(1.5,9.5),(-8.5,-4.),(-10,4.6),(-13,-5),(4.5,12),(-2.5,14.5),(7.,9.),(-12.5,6.5))]); green.scatter(G.bush,on(P),r.uniform(.9,1.7,len(P)),5)
    nr=np.array([(-2.05,-2.35),(-1.75,-2.62),(-2.3,-2.05),(-2.55,-2.5),(-1.5,-2.85),(.05,-2.55),(.35,-2.4),(-.2,-2.75),(.6,-2.2),(-2.75,-1.7)]); nr=np.vstack([nr+r.normal(0,.09,nr.shape) for _ in range(4)]); green.scatter(G.tall,on(nr),r.uniform(.50,.90,len(nr)),11,.16)
    lm=leafcol('tree8',sun,{**cfg,'dist':cfg['dist']*2},.55,1.75); O=[tree(s,KINDS[k])[0] for s,k in ((1,0),(2,1),(3,2),(4,3),(5,1),(6,0))]
    for o in O: o.data.materials.append(lm)
    places=[(0,1.,19.,.95),(1,3.5,23.5,1.),(3,7.5,20.5,1.05),(2,-2.8,16.,.95),(4,11.,27.,1.1),(5,6.,31.,1.15),(3,-1.,30.,1.1),(2,14.,21.,1.1),(1,17.5,30.,1.2),(0,10.5,36.,1.2),(5,-40,-11,1.3),(4,-47,7,1.4),(2,-38,2.,1.25),(0,-50,-22,1.5),(2,-43,14,1.3)]+EXTRA; feet=[]      # those before the gap stand so far off that their long shadows end before the men
    for i,a_,b_,z,*sink in places:      # a fifth number: how deep the tree stands in the ground
        p=U*a_+V*b_; green.scatter([O[i]],on(p[None])+[0,0,sink[0] if sink else 0.],np.array([z]),int(100+abs(a_)*7+b_),.02)
        for _ in range(5): w=r.uniform(0,6.283); feet.append(p+np.array([math.cos(w),math.sin(w)])*r.uniform(.6,2.9))
    green.scatter(G.bush,on(np.array(feet)),r.uniform(.8,1.9,len(feet)),16)
    hb=np.array([U*q+V*w for q,w in zip(r.uniform(-4,24,70),r.uniform(24,40,70))]); green.scatter(G.bush,on(hb),r.uniform(1.4,2.8,70),17)      # a low dark hem under the far trees: no bare line of sky at their feet
CLEAN={}; EXTRA=[]; CLEAR=[]      # more trees (kind 0..5, along U, along V, size); places (x, y, radius) where no grass stands: the way of a low camera
def put_on(S):
    """scene9.build() asks for these names; here it gets ours"""
    cfg=S.CFG; sun=S.SUN; st0,wl0,rb0=ruin.stone,ruin.wall,ruin.rubble
    def stone(name='sandstone',*a,**k): m=old(st0(name,*a,**k)); CLEAN['m']=m.copy(); return algae(m)
    import broken8
    def lime():
        N=NT(bpy.data.materials.new('lime')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a,b,f=N.noise(P,2.,5,.65),N.noise(P,11.,6,.7),N.noise(P,60.,4,.7); c=N.mix(N.rng(a,.35,.65),lin('#8f7656'),lin('#b9a07a')); c=N.mix(N.rng(b,.50,.72,0,.7),c,lin('#5e4a34')); h=N.math('ADD',N.math('MULTIPLY',b,1.),N.math('MULTIPLY',f,.35)); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.96,'Normal':N.bump(h,.05,.9)}),tuple(sun),cfg,cfg['dist'])); return N.m
    def wall(M,u0,u1,z1,gap,mat,*a,**k): w=broken8.torn_wall(M,u0,u1,z1,gap,mat,CLEAN['m'],lime(),*a,**k); vines(S,w,leafcol('vine8',tuple(sun),cfg,.45,1.7)); return w[0]
    def earth_(s_=None,c_=None):
        return earth(tuple(sun),cfg)
    def rubble(places,mat,*a,**k): return broken8.heap(places,CLEAN.get('m',mat),*a,**k)      # what has just fallen shows its clean inside
    ruin.rubble=rubble; ruin.stone,ruin.wall,ruin.earth=stone,wall,earth_; S.plants=lambda c: (plants(S,c),grown(S))
def grown(S):
    """how much grows, written on the earth"""
    o=bpy.data.objects.get('earth')
    if not o: return
    n=len(o.data.vertices); X=np.zeros(n*3,'f'); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); o.data.attributes.new('grow','FLOAT','POINT').data.foreach_set('value',grow(S,X[:,0].astype(float),X[:,1].astype(float)).astype('f'))
