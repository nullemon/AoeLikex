"""The waiting army behind the drummer (scene 1): dark men with spears in low mist, torches with a warm halo, a hint of the horizon.
    import backdrop; backdrop.army(t,camera(t))      instead of drummer.fires and scene1.torches
Nothing here lights the drummer or casts a shadow: all of it is seen by the camera only, so it costs next to nothing. Men: backdrop.npz, fourteen who wait, made by waiting.py."""
import os, math, numpy as np, bpy
from mathutils import Matrix
import common
_h=os.path.dirname(os.path.abspath(__file__)); _Z={}
COOL=np.array([.0095,.0135,.0245]); WARM=np.array([1.,.26,.050])
def lone(o): o.visible_diffuse=o.visible_glossy=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False; return common.link(o)
def paint():
    """emission from the corner colours, see-through by their alpha"""
    m=bpy.data.materials.get('bd_mist')
    if m: return m
    m=bpy.data.materials.new('bd_mist'); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; c=n.new('ShaderNodeVertexColor'); c.layer_name='col'; e=n.new('ShaderNodeEmission'); tr=n.new('ShaderNodeBsdfTransparent'); x=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); L.new(c.outputs[0],e.inputs[0]); L.new(c.outputs[1],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def grid(name,P,C):
    a,b=P.shape[:2]; i=np.arange(a*b).reshape(a,b); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new(name); me.vertices.add(a*b); me.vertices.foreach_set('co',P.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4)); me.update(calc_edges=True); q=me.color_attributes.new('col','FLOAT_COLOR','POINT'); q.data.foreach_set('color',C.astype('f4').ravel()); me.materials.append(paint()); return lone(bpy.data.objects.new(name,me))
def soft(u,v,s,o=4):
    """soft cloudy noise 0..1, four sizes of cloud"""
    f=0; w=0
    for k in range(o):
        g=np.random.default_rng(s*31+k).random((256,256)); a,b=u*2**k+17.3*k,v*2**k+9.1*k; i,j=np.floor(a).astype(int),np.floor(b).astype(int); p,q=a-i,b-j; p,q=p*p*(3-2*p),q*q*(3-2*q); G=lambda x,y: g[x%256,y%256]; f=f+.56**k*((G(i,j)*(1-p)+G(i+1,j)*p)*(1-q)+(G(i,j+1)*(1-p)+G(i+1,j+1)*p)*q); w+=.56**k
    return np.clip((f/w-.5)*1.7+.5,0,1)
foot=lambda q: (lambda a:a*a*(3-2*a))(np.clip(q,0,1))      # no sheet ends in a line: it melts away before its border
def fires(t):
    """x, depth, height, size, light now"""
    r=np.random.default_rng(7); L=[]
    for x,y,z,s in ((-9.6,14.5,2.25,1.25),(-4.6,23,2.2,1.0),(-14.5,27,2.4,1.15),(-23,38,2.4,1.2),(-10.5,41,2.2,.9),(-1.2,47,2.1,.95),(9.8,19.5,2.3,1.25),(16.5,24,2.2,.95),(13.0,36,2.5,1.1),(23,33,2.3,1.2),(30,52,2.4,1.1),(20,58,2.2,.95),(-31,60,2.5,1.1),(-17,66,2.2,.9),(11.5,62,2.3,1.0),(38,64,2.4,1.1),(6.6,30,2.15,.8)):
        w,p=r.uniform(5,9),r.uniform(0,6.283); u=r.random()<.35; f=1+(.14 if u else .06)*math.sin(t*w+p)+(.06 if u else .03)*math.sin(t*w*2.3+2*p)+.02*math.sin(t*21+p); L.append((x+.03*math.sin(t*3+p),y,z,s,f))
    return L
def glow(name,at,R,c,e,rot,k=2.):
    """a round light that melts into the night; added to what lies behind it"""
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; q=n.new('ShaderNodeTexCoord'); l=n.new('ShaderNodeVectorMath'); l.operation='LENGTH'; d=n.new('ShaderNodeMapRange'); d.interpolation_type='SMOOTHERSTEP'; d.inputs[1].default_value=0; d.inputs[2].default_value=1; d.inputs[3].default_value=1; d.inputs[4].default_value=0; p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=k; s=n.new('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=e
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*c,1); tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); o=n.new('ShaderNodeOutputMaterial'); L.new(q.outputs['Object'],l.inputs[0]); L.new(l.outputs['Value'],d.inputs[0]); L.new(d.outputs[0],p.inputs[0]); L.new(p.outputs[0],s.inputs[0]); L.new(s.outputs[0],em.inputs[1]); L.new(tr.outputs[0],ad.inputs[0]); L.new(em.outputs[0],ad.inputs[1]); L.new(ad.outputs[0],o.inputs[0])
    a=np.linspace(0,2*math.pi,41)[:-1]; me=bpy.data.meshes.new(name); me.from_pydata([(math.cos(b),0,math.sin(b)) for b in a],[],[list(range(40))]); me.materials.append(m); o=lone(bpy.data.objects.new(name,me)); o.matrix_world=Matrix.Translation(at)@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((R[0],1,R[1],1)); return o
def shade():
    """a dark man: nearly black, the farther the more he takes the colour of the mist; a thin warm edge towards the nearest torch"""
    m=bpy.data.materials.new('bd_man'); m.use_nodes=True; T=m.node_tree; n=T.nodes; n.clear(); L=T.links; A=lambda k: (lambda a:(setattr(a,'attribute_type','OBJECT'),setattr(a,'attribute_name',k),a)[2])(n.new('ShaderNodeAttribute')); g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L.new(g.outputs['Normal'],d.inputs[0]); L.new(A('to').outputs['Vector'],d.inputs[1]); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=.15; r.inputs[2].default_value=1.; L.new(d.outputs['Value'],r.inputs[0]); x=n.new('ShaderNodeVectorMath'); x.operation='SCALE'; L.new(A('warm').outputs['Vector'],x.inputs[0]); L.new(r.outputs[0],x.inputs['Scale']); s=n.new('ShaderNodeVectorMath'); s.operation='ADD'; L.new(x.outputs[0],s.inputs[0]); L.new(A('base').outputs['Vector'],s.inputs[1]); e=n.new('ShaderNodeEmission'); L.new(s.outputs[0],e.inputs[0]); o=n.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0],o.inputs[0]); return m
ROWS=((14.5,10),(18.5,14),(23.5,17),(30,19),(39,20),(52,20))
def places():
    r=np.random.default_rng(29); P=[]; KIND=[0,1,2,3,4,5,8,9,8,13,0,2,3,9,1,5]
    for y0,n in ROWS:
        k=0; m_=max(4,n//4); mid=[(-1+2*(j+r.uniform(.2,.8))/m_)*y0*.68 for j in range(m_)]
        for _ in range(900):
            if k>=n: break
            x=mid[int(r.integers(len(mid)))]+r.normal(0,1.25+.018*y0); y=y0+r.normal(0,.55+.02*y0); ax=-.40+.165*(y+2.5); free=(.20 if y0<28 else .085)*(y+2.5)      # ax: the line from the camera over his head; near men and spears stay clear of his raised arms
            if abs(x-ax)<free or any((x-a)**2+(y-b)**2<.72**2 for a,b,*_ in P): continue
            P.append((x,y,int(KIND[int(r.integers(len(KIND)))]),-math.pi/2+r.normal(0,.30)+.35*(x-ax)/(y+4)*-1,r.uniform(.96,1.05))); k+=1
    for x,y,k,a in ((-8.7,14.0,6,.9),(-9.9,13.6,11,-.2),(10.7,18.8,6,2.6),(8.9,18.9,11,.3),(-5.4,22.4,6,.4),(12.2,35.0,6,3.)): P.append((x,y,k,a if abs(a)>.1 else a,1.))      # a few sit low by the torches
    return P
def solid(name,V,F,m,base,warm,to):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in V],[],F); me.materials.append(m); me.shade_smooth(); o=lone(bpy.data.objects.new(name,me)); o['to']=to; o['warm']=[float(a) for a in WARM*warm]; o['base']=[float(a) for a in COOL*base]; return o
def turn(prof,n=36):
    a=np.linspace(0,2*np.pi,n,endpoint=False); V=[(r*math.cos(b),r*math.sin(b),z) for r,z in prof for b in a]; return np.array(V),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
def things(m):
    """unlit things between him and the army: a second great drum, spears put together, a water pot"""
    L=[-.80,-.55,.25]
    at=np.array([3.55,4.9,0]); c,q=math.cos(.20),math.sin(.20); R=np.array([[1,0,0],[0,c,-q],[0,q,c]])      # leans towards us: one sees its skin
    R=R@np.eye(3)
    V,F=turn([(.02,.10),(.20,.12),(.36,.30),(.47,.55),(.515,.80),(.525,.93),(.535,.97),(.525,1.005),(.515,1.012)]); solid('bd_drum',V@R.T+at,F,m,.20,.017,L); V,F=turn([(.515,1.012),(.48,1.016),(.01,1.018)]); solid('bd_skin',V@R.T+at,F,m,.75,.050,[-.45,-.75,.5])
    for a in np.arange(12)*2*np.pi/12: V,F=turn([(.010,0),(.010,.62)],6); d=np.array([math.cos(a),math.sin(a)]); V=np.c_[V[:,0]+d[0]*(.36+.27*V[:,2]),V[:,1]+d[1]*(.36+.27*V[:,2]),V[:,2]+.34]; solid('bd_cord',V@R.T+at,F,m,.36,.026,L)
    for a in range(4):      # a low wooden frame: four stout legs and a ring of beams in which the kettle rests
        b=a*math.pi/2+.55; V,F=turn([(.050,-.02),(.046,.50),(.02,.52)],10); V[:,0]+=.56*math.cos(b)*(1.12-.24*V[:,2]); V[:,1]+=.56*math.sin(b)*(1.12-.24*V[:,2]); solid('bd_leg',V+at,F,m,.10,.016,L)
        e=b+math.pi/2; A_,B_=np.array([.60*math.cos(b),.60*math.sin(b),.40]),np.array([.60*math.cos(e),.60*math.sin(e),.40]); d=(B_-A_)/np.linalg.norm(B_-A_); w=np.array([-d[1],d[0],0]); solid('bd_beam',[p+at+w*x+np.array([0,0,z]) for p in (A_,B_) for x,z in ((-.03,-.045),(.03,-.045),(.03,.045),(-.03,.045))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,.11,.018,L)
    for x,y,a,b in ((at[0],at[1]-.05,1.25,.95),(2.72,4.46,.46,.36),(-2.75,6.55,.95,.75)):      # the dark where they touch the ground
        A,Q=np.meshgrid(np.linspace(0,2*np.pi,49),np.linspace(0,1,14)); grid('bd_touch',np.stack([x+a*Q*np.cos(A),y+b*Q*np.sin(A),np.full_like(A,.03)],-1),np.dstack([np.zeros(A.shape+(3,))+COOL*.10,.92*foot((1-Q)/.75)]))
    V,F=turn([(.02,0),(.13,.02),(.20,.12),(.215,.20),(.17,.31),(.085,.37),(.075,.41),(.105,.44),(.095,.445)],28); solid('bd_pot',V+[2.72,4.5,0],F,m,.22,.022,L)
    r=np.random.default_rng(3)
    for k in range(7):
        b=k*2*np.pi/7+r.uniform(-.2,.2); l=r.uniform(2.25,2.6); V,F=turn([(.015,0),(.013,l),(.017,l+.03),(.022,l+.09),(.012,l+.20),(.001,l+.31)],8); g=np.array([math.cos(b)*.42,math.sin(b)*.42]); d=np.array([-g[0]*.95/1.75,-g[1]*.95/1.75,1.]); d/=np.linalg.norm(d); u=np.cross([0,1.,0],d); u/=np.linalg.norm(u); w=np.cross(d,u); solid('bd_sheaf',V[:,:1]*u+V[:,1:2]*w+V[:,2:]*d+[-2.75+g[0],6.6+g[1],0],F,m,.12,.016,L)
TORN=False      # version B near: no sheet of mist meets the ground in one level line; torn banks of uneven height and depth
CALM=0.; WIDE=1.05      # version B: a calm sheet of mist without streaks (they looked like waves of a sea), wider to both sides
def army(t,cam):
    loc=np.array(cam[0],float); T=fires(t); tx=np.array([(q[0],q[1]) for q in T]); te=np.array([q[3]*q[4] for q in T])
    if not _Z: z=np.load(os.path.join(_h,'backdrop.npz')); _Z.update({k:z[k] for k in z.files})
    def warm(x,y,s): return sum(e*np.exp(-((x-a)**2+(1.7*(y-b))**2)/(2*(s*(1+.012*b))**2)) for (a,b),e in zip(tx,te))
    # men
    m=shade(); ME={}
    for i,(x,y,k,rz,s) in enumerate(places()):
        if k not in ME:
            V,F=_Z['foot%d_v'%k],_Z['foot%d_f'%k]; me=bpy.data.meshes.new('bd%d'%k); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); ME[k]=me
        o=lone(bpy.data.objects.new('bd_man',ME[k])); o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(rz+.012*math.sin(t*.9+i),4,'Z')@Matrix.Rotation(.006*math.sin(t*.7+i*1.7),4,'Y')@Matrix.Diagonal((s,s,s,1))
        d=tx-[x,y]; q=te/(1.5+(d**2).sum(1)); j=int(np.argmax(np.array([g[3] for g in fires(0.) ])/(1.5+((np.array([(g[0],g[1]) for g in fires(0.)])-[x,y])**2).sum(1)))); v=np.array([d[j][0],d[j][1],.7]); v/=np.linalg.norm(v); f=min(1.,y/95); o['to']=[float(a) for a in v]; o['warm']=[float(a) for a in WARM*min(.075,.42*q[j])]; o['base']=[float(a) for a in COOL*(.08+.62*f)]
    # torches: a pole, a flame, a near and a wide halo
    pole=bpy.data.materials.new('bd_pole'); pole.use_nodes=True; b=pole.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.008,.006,1)
    for i,(x,y,z,s,f) in enumerate(T):
        rot=math.atan2(-(x-loc[0]),y-loc[1]); far=min(1.,y/90)
        me=bpy.data.meshes.new('bd_pole'); me.from_pydata([(-.018,0,0),(.018,0,0),(.022,0,z-.05),(-.022,0,z-.05)],[],[(0,1,2,3)]); me.materials.append(pole); o=lone(bpy.data.objects.new('bd_pole',me)); o.location=(x,y,0); o.rotation_euler=(0,.03*math.sin(i*2.1),rot)
        glow('bd_core%d'%i,(x,y-.02,z+.10*s),(.085*s,.20*s*(.92+.10*f)),(1,.42,.12),7.5*f*(1-.45*far),rot,1.2); glow('bd_halo%d'%i,(x,y+.05,z+.10*s),(.62*s,.66*s),(1,.27,.055),.50*f*(1-.3*far),rot,2.2); glow('bd_wide%d'%i,(x,y+.4,z-.25),(2.9*s,2.1*s),(1,.24,.050),.075*f,rot,1.8)
    # far camp: a few small groups of fires at the foot of the hills
    r=np.random.default_rng(5); V=[];F=[]
    for g in range(11):
        gx=r.uniform(-1,1); gy=r.uniform(95,230)
        for _ in range(int(r.integers(2,6))): y=gy+r.normal(0,9); x=gx*y*.78+r.normal(0,3.2); R=r.uniform(.10,.24)*(.6+y/220); z=1.1+r.uniform(-.5,1.0)+max(0,y-140)*.012; k=len(V); V+=[(x+R*math.cos(a),y,z+R*1.3*math.sin(a)) for a in np.linspace(0,2*np.pi,17)[:-1]]; F.append(list(range(k,k+16)))
    fm=bpy.data.materials.new('bd_far'); fm.use_nodes=True; b=fm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(1,.27,.05,1); b.inputs['Emission Strength'].default_value=1.5*(1+.05*math.sin(t*7)); me=bpy.data.meshes.new('bd_far'); me.from_pydata(V,[],F); me.materials.append(fm); lone(bpy.data.objects.new('bd_far',me))
    # mist: upright sheets between the rows, low, thicker towards the ground, warm about the torches; the last one lifts the horizon out of the night
    for i,(y,h,a) in enumerate(((11.5,.42,.30),(16.2,.55,.36),(22,.75,.40),(29.5,.95,.42),(38.5,1.25,.46),(50,1.7,.50),(74,2.9,.62))):
        X,Z=np.meshgrid(np.linspace(-WIDE*y-6,WIDE*y+6,260),np.linspace(0,1,30)**1.6*h*5); q=soft(X*.55/(1+.02*y)+.16*t,Z*1.4,30+i); al=a*np.exp(-(Z/(h*(.62+.85*q)))**1.35)*(.50+.60*q); Yd=np.full_like(X,y); hh=h; lie=.25+.75*foot(Z/(.35*h))
        if TORN: n1,n2,n3=soft(X*.11+.030*t,X*0+3.1*i,90+i),soft(X*.16-.022*t,X*0+1.7*i,95+i),soft(X*.085+.018*t,X*0+2.3*i,99+i); Yd=y+(n1-.5)*min(9.,.42*y); hh=h*(.40+2.3*n2); q=soft(X*.55/(1+.02*y)+.16*t,Z*1.4,30+i); al=min(.95,1.5*a)*np.exp(-(Z/(hh*(.62+.85*q)))**1.35)*(.50+.60*q)*foot((n3-.12)/.55); lie=foot(Z/(.9*hh))
        C=COOL*(1.55+.60*i/6)+WARM*(.150*warm(X,y,2.7)*np.exp(-np.maximum(0,Z-2.4)/1.2))[...,None]; edge=np.clip(1-Z/(h*5),0,1); grid('bd_mist%d'%i,np.stack([X,Yd,Z],-1),np.dstack([C,np.clip(al*edge*lie,0,1)]))
    # the ground: mist lies on it right up to the drum, in clouds that drift; the torches and his lamp put a little warm light into it
    v=np.linspace(0,1,230)**1.9; Y,U=np.meshgrid(-3.5+v*93,np.linspace(-1,1,330),indexing='ij'); X=U*(WIDE*np.maximum(Y,0)+8+6*(WIDE>1.1)); near=lambda X,Y: np.exp(-((X+1.0)**2+(Y-.3)**2)/(2*1.9**2))
    for k,(z,a) in enumerate(((.02,1.),(.12,.42),(.26,.36),(.42,.28))):
        q=soft(X*(.78+.10*k)+(.07+.04*k)*t+3*k,Y*(.34+.05*k)-.02*t,51+k,4); c2=soft(X*.10+.02*t,Y*.13,71); q=q*(1-CALM)+CALM*(.42+.16*(soft(X*.16+.03*t+k,Y*.16,61+k)-.5)); c2=c2*(1-CALM)+.5*CALM; L=(.62+2.5*q**1.4*(.45+.8*c2))*(1-.50*near(X,Y)); hot=warm(X,Y,2.9)
        if TORN: wx,wy=X+5*(soft(X*.10,Y*.12+.015*t,111)-.5)*2,Y+7*(soft(X*.13+.02*t,Y*.10,112)-.5)*2; hot=(.55*warm(wx,wy,2.9)+.55*warm(wx,wy+2.,5.5))*(.25+1.3*soft(X*.17+.03*t,Y*.22,113+k))      # the torches' shine on the ground reaches out in tongues, not in a band
        C=COOL*L[...,None]+WARM*((.085*hot+.050*(1-.75*CALM)*near(X,Y))*(.30+1.25*q))[...,None]; al=np.ones_like(X) if k==0 else a*foot((q-.30)/.50)*foot((Y+3.2)/2.5)*foot((86-Y)/25); grid('bd_ground%d'%k,np.stack([X,Y,np.full_like(X,z)],-1),np.dstack([C,al]))
    for k,(y,h,a) in enumerate(((2.2,.22,.40),(3.2,.30,.50),(4.0,.36,.58),(5.6,.44,.56),(6.45,.44,.50),(8.4,.52,.50),(10.4,.50,.45))):      # small banks of mist near by
        X,Z=np.meshgrid(np.linspace(-1.05*y-6,1.05*y+6,240),np.linspace(0,1,26)**1.5*h*4.5); q=soft(X*.80+.09*t+5*k,Z*1.5+.03*t,81+k,5); al=a*np.clip((q-.22)/.55,0,1)*np.exp(-(Z/(h*(.45+1.1*q)))**1.3)*np.clip(1-Z/(h*4.5),0,1)*foot(Z/(.75*h))*foot((1.05*y+6-np.abs(X))/2.5); C=COOL*((1.70+1.3*q)*(1-.45*near(X,y)))[...,None]+WARM*(.055*warm(X,y,2.7)+.040*near(X,y))[...,None]; grid('bd_bank%d'%k,np.stack([X,np.full_like(X,y),Z],-1),np.dstack([C,al]))
    things(m)
