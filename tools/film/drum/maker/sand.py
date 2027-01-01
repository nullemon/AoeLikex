"""The maker's sign, style "dancing sand": sand on the skin of a war drum. 6 seconds, 144 pictures, 24 a second; every place of every grain is a formula of time, so any picture can be drawn alone.
  python sand.py draw <first> <last> <folder> [width 1280] [samples 24] [step]    the pictures in Cycles; a picture that exists is kept
  python sand.py join <folder> <picture of scene 1, or -> <out folder>             what stands behind the drum: that picture, into which the film melts, or the night
  python sand.py sound <the wav of sound.py> <out.wav>                              adds the soft tap and the patter of the grains
  python sand.py fit <picture of scene 1> <its lens> x,y x,y ...                    the last camera, fitted to the edge of the skin in that picture: put what it prints into END
0.2 s a soft tap: the grains hop to the nearest still line of the skin (rings). 2.0 s a blow: they leap and land as a sixteenfold sound figure (Bessel functions, a round skin) with the name in it. 4.0 s the great blow: all fly up, the camera sinks to the side.
Lengths: the radius of the drum is 1.
THE END IS EASY TO CHANGE: END is the last camera (el: angle above the skin, d: distance, yaw/pit/rol: turned aside, up, tilted). Only pictures 95 to 143 depend on it. With a picture of scene 1 for `join` the film melts into it; END must then be fitted to the rim of the drum in that picture. With - in its place it ends on our one drum before the night."""
import sys,os,math,time,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); FPS=24; NAME=(('KANG',.205,.150),('WAY',.205,-.115),('GAMES',.115,-.315)); BLOW=(.2,2.,4.); G=5.; RG=.0027; N=140000
END=dict(el=0.165651,d=3.667561,yaw=-0.050202,pit=0.269679,rol=-0.021404,lens=27.5); TOP=dict(el=math.pi/2-.02,d=4.62,yaw=0.,pit=0.,rol=0.,lens=42.)
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip(x,0,1))
NEAR=os.environ.get('SAND_END')=='near'      # the end for version B of scene 1, low over the skin: sand_near.py
if NEAR: sys.path.insert(0,H); import sand_near as near
# ---- the camera: one move, it creeps nearer and then sinks
def cam(t):
    a=ease((t-3.95)/1.85)
    if NEAR: E=near.camera(near.T0+t-143/FPS); b=ease((t-3.95)/1.40); w=dict(az=b,yaw=b); T={**TOP,'az':0.}; return place({k:T[k]*(1-w.get(k,a))+E[k]*w.get(k,a)-(k=='d')*.30*min(1,t/4.4)*(1-a) for k in T})      # it turns first and sinks longer
    return place({k:TOP[k]*(1-a)+END[k]*a-(k=='d')*.30*min(1,t/4.4)*(1-a) for k in TOP})
def place(p):
    """place, right, up, forward and lens of a camera"""
    el,d=p['el'],p['d']
    C=np.array([0,-math.cos(el)*d,math.sin(el)*d]); f=-C/d; r=np.array([1.,0,0]); u=np.cross(r,f); y,q,o=p['yaw'],p['pit'],p['rol']
    f1=f*math.cos(y)+r*math.sin(y); r1=np.cross(f1,u); f2=f1*math.cos(q)+u*math.sin(q); u2=np.cross(r1,f2); r3=r1*math.cos(o)+u2*math.sin(o); z=p.get('az',0.); Z=np.array([[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]); return Z@C,Z@r3,Z@np.cross(r3,f2),Z@f2,p['lens']/36
# ---- the skin
def skin(r,a,t):
    """height of the trembling skin"""
    z=0*r
    for h,A,n,k in ((BLOW[0],.007,0,11.8),(BLOW[1],.018,12,21.),(BLOW[2],.045,0,5.5)):
        d=t-h
        if d>=0: z=z+A*math.exp(-5.5*d)*math.cos(2*math.pi*8.3*d+.5)*(np.cos(k*r)*(np.cos(n*a) if n else 1))*(1-np.clip(r,0,1)**6)
    return z
def letters(px):
    """the name as a picture of depths: how far inside a letter each point lies (0 outside)"""
    sys.path.insert(0,os.path.join(H,'..','..','..','blender')); import glyphs_title as gt; from shapely import affinity,contains_xy; from shapely.ops import unary_union; from scipy import ndimage as nd
    _,ch,sh,kern=gt.design(); x=np.linspace(-1,1,px); X,Y=np.meshgrid(x,x); M=np.zeros((px,px),bool)
    for text,cap,y0 in NAME:
        at=0; last=None; Q=[]
        for c in text:
            if c==' ': at+=230; last=None; continue
            n=ch[c]; q,dx,adv=sh[n]; at+=kern.get((last,n),0); Q.append(affinity.translate(q,at+dx,0)); at+=adv+34; last=n
        q=unary_union(Q); b=q.bounds; k=cap/700; q=affinity.scale(affinity.translate(q,-(b[0]+b[2])/2,0),k,k,origin=(0,0)); q=affinity.translate(q,0,y0).buffer(.0035); print(text,'width',round((b[2]-b[0])*k,3)); M|=contains_xy(q,X,Y)
    return nd.distance_transform_edt(M)*(2/px)
def figure(px):
    """the sound figure round the name: thin lines where the skin stands still"""
    from scipy.special import jv,jn_zeros
    x=np.linspace(-1,1,px); X,Y=np.meshgrid(x,x); r=np.hypot(X,Y); a=np.arctan2(Y,X); z=lambda n,m: jn_zeros(n,m)[-1]
    J=lambda n,m: jv(n,z(n,m)*r)/np.abs(jv(n,z(n,m)*np.linspace(.6,1,300))).max()
    u=J(16,4)*np.cos(16*a)+.9*J(0,12)+.4*J(32,1)*np.cos(32*a); gy,gx=np.gradient(u,2/px); d=np.abs(u)/(np.hypot(gx,gy)+1.5)
    W=np.exp(-(d/.0088)**2)*((r>.625)&(r<.965)); L=lambda R,w: np.exp(-((r-R)/w)**2)      # rings that close the figure
    dots=lambda R,n,s,o=0.: np.exp(-(((r-R)**2+(R*((a-o+math.pi/n)%(2*math.pi/n)-math.pi/n))**2)/s**2)**1.6)
    W=np.maximum(W,np.maximum(L(.598,.0072),L(.968,.006))); [np.maximum(W,1.5*q,out=W) for q in (dots(.700,16,.013,math.pi/16),dots(.926,16,.011,math.pi/16),dots(.566,64,.0062))]; return W
def places():
    """the three resting places of every grain, matched so that nobody flies through the whole drum"""
    from scipy import ndimage as nd
    g=np.random.default_rng(7); f=lambda n:g.normal(size=n)
    r=np.sqrt(g.random(N*3))*.975; a=g.random(N*3)*2*math.pi; P=np.c_[r*np.cos(a),r*np.sin(a)]; w=nd.zoom(g.random((40,40)),12,order=3); q=w[((P[:,1]+1)*239).astype(int),((P[:,0]+1)*239).astype(int)]; P0=P[g.random(len(P))<np.clip(.12+.75*q,0,1)][:N]; assert len(P0)==N
    r=np.hypot(*P0.T); a=np.arctan2(P0[:,1],P0[:,0]); R=np.array([.115,.265,.415,.565,.715,.865,.955]); near=R[np.abs(r[:,None]-R).argmin(1)]; R1=near+f(N)*.011*(1+.35*np.sin(a*5+near*9))+(g.random(N)<.07)*f(N)*.05; P1=np.c_[R1*np.cos(a),R1*np.sin(a)]
    px=1600; D=letters(px); F=figure(px); inside=D>0; yy,xx=np.nonzero(inside|(F>.05)); wt=np.where(inside,np.minimum(D,.016)**.45*(.016**-.45)*2.3,F)[yy,xx]; nstray=int(N*.012); k=g.choice(len(xx),N-nstray,p=wt/wt.sum())
    T=np.c_[xx[k],yy[k]]*2/(px-1)-1+(g.random((N-nstray,2))-.5)*2/px; s=np.sqrt(g.random(nstray))*.96; b=g.random(nstray)*2*math.pi; T=np.r_[T,np.c_[s*np.cos(b),s*np.sin(b)]]
    key=lambda P,j: np.lexsort((np.hypot(*P.T)+j*f(N),np.floor((np.arctan2(P[:,1],P[:,0])+math.pi)/(2*math.pi)*72))); P2=np.empty_like(P1); P2[key(P1,.05)]=T[key(T,.02)]
    out=[]
    for k,P in enumerate((P0,P1,P2)):      # heaps: as high as the sand that lies there needs
        b=500; h,_,_=np.histogram2d(P[:,0],P[:,1],bins=b,range=[[-1,1]]*2); h=nd.gaussian_filter(h,1.1)*(4/3*math.pi*RG**3/.55)/(2/b)**2; i=np.clip(((P+1)*b/2).astype(int),0,b-1); z=RG*.9+np.minimum(h[i[:,0],i[:,1]],.024)*1.15*g.random(N)**.7; out.append(np.c_[P,z])
    return out,g
class Sand:
    def __init__(s):
        (s.A,s.B,s.C),g=places(); n=N; s.u=g.random(n); r1=np.hypot(*s.A[:,:2].T)
        s.T1=.35+.75*g.random(n); s.n1=g.integers(2,5,n); s.h1=.010+.045*g.random(n)**2.2; s.d1=.035*r1+.03*g.random(n)          # the tap runs outwards
        s.h2=.05+.42*g.random(n)**2.1; s.T2=2*np.sqrt(2*s.h2/G)*.80+.10; s.d2=.02*g.random(n); s.j2=g.normal(size=(n,2))*.05*(s.h2/.2)[:,None]
        a=np.arctan2(s.C[:,1],s.C[:,0]); r=np.hypot(*s.C[:,:2].T); up=np.exp(g.normal(.35,.75,n))*1.25; o=(.25+.8*r)*(.5+g.random(n))*.95; s.w3=.55+.95*g.random(n)**2; s.v3=np.c_[np.cos(a)*o+g.normal(size=n)*s.w3,np.sin(a)*o+g.normal(size=n)*s.w3,np.clip(up,.3,9.5)]; s.k3=.9+1.4*g.random(n); s.d3=.05*r*g.random(n)
        s.life=.32+2.0*g.random(n)**2.6; s.size=RG*np.exp(g.normal(0,.20,n)); s.tone=g.random(n); s.ph=g.random(n)*6.28
        if NEAR:      # some 25000 of them fall back and come to lie exactly where the sand lies in scene 1, each in one free arc; the others fly off
            L,ls=near.grains(); h=np.random.default_rng(21); k=h.choice(n,len(L),replace=False); k=k[np.argsort(np.arctan2(s.C[k,1],s.C[k,0]))]; o=np.argsort(np.arctan2(L[:,1],L[:,0])+h.normal(0,.5,len(L))); s.k=k; s.L=L[o]; s.ls=ls[o]; s.TL=.78+.80*h.random(len(L))**.8; s.life=np.minimum(s.life,1.30+.35*s.tone);      # the last one lies still at 5.8 s
            s.tw=h.uniform(9,17,len(L))
    def at(s,t):
        """places at the time t, and how much each grain glows"""
        P=s.A.copy(); hot=np.zeros(N); d=t-BLOW[0]-s.d1
        if t>BLOW[0]:
            x=np.clip(d/s.T1,0,1); m=(1-(1-x)**1.7)[:,None]; P=s.A*(1-m)+s.B*m; h=x*s.n1; P[:,2]+=s.h1*4*(h%1)*(1-h%1)*(1-x)**1.1*(x<1)
        if t>BLOW[1]:
            x=np.clip((t-BLOW[1]-s.d2)/s.T2,0,1); m=x[:,None]; P=P*(1-m)+s.C*m; w=4*x*(1-x); P[:,2]+=s.h2*w; P[:,:2]+=s.j2*w[:,None]; hot=.30*w*(s.h2/.45)
            y=np.clip((t-BLOW[1]-s.d2-s.T2)/(.35*s.T2+.05),0,1); P[:,2]+=s.h2*.07*4*y*(1-y)      # a last small hop
        rest=P[:,2]<.09
        if t>BLOW[2]:
            d=np.maximum(0,t-BLOW[2]-s.d3); e=(1-np.exp(-s.k3*d))/s.k3; P=s.C+s.v3*e[:,None]*np.array([1,1,1.12]); P[:,2]-=.5*1.9*d*d*(.6+.5*s.u); w=(.05+.03*s.u)*np.minimum(1,d)[:]; P[:,0]+=w*np.sin(d*4+s.ph); P[:,1]+=w*np.cos(d*3.3+s.ph*2); hot=np.clip(d*14,0,1)*np.exp(-1.3*d)*(.12+.9*s.tone**3); rest=d<=0
            if NEAR:
                k=s.k; e=np.maximum(0,t-BLOW[2]-s.d3[k]); x=np.clip(e/s.TL,0,1); A=s.C[k]; P[k,:2]=A[:,:2]*(1-x[:,None])+s.L*x[:,None]; z1=s.ls*.6+.0008; P[k,2]=A[:,2]*(1-x)+z1*x+.5*G*s.TL**2*x*(1-x); y=np.clip((e-s.TL)/.13,0,1); P[k,2]+=.018*s.TL**2*4*y*(1-y); hot[k]=hot[k]*(1-x)+(x<1)*(x>0)*1.5*np.clip(np.sin(e*s.tw+s.ph[k]),0,1)**8      # they turn and glitter
                rest[k]|=x>=1
        r=np.hypot(P[:,0],P[:,1]); on=rest&(r<1); P[on,2]+=skin(r[on],np.arctan2(P[on,1],P[on,0]),t); return P,hot
    def big(s,t):
        k=s.size.copy()
        if t>BLOW[2]: d=t-BLOW[2]; k*=np.clip((s.life-d)/.30,0,1); P,_=s.at(t); k*=np.clip(1+P[:,2]/.02,0,1)*np.where(np.hypot(P[:,0],P[:,1])>1.03,1,1); k*=np.exp(-.25*d)
        if NEAR and t>BLOW[2]: u=float(ease((d-.15)/1.1)); k*=1-.50*u; j=s.k; e=ease((d-.15)/(s.TL-.15)); e=e**1.6; k[j]=s.size[j]*(1-e)+s.ls*.95*e
        return k
# ---- Blender
def draw(a,b,out,W=1280,spp=24,step=1):
    import bpy; from mathutils import Matrix
    os.makedirs(out,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; new=lambda n,d:(lambda o:(sc.collection.objects.link(o),o)[1])(bpy.data.objects.new(n,d))
    class NT:
        def __init__(s,n): s.m=bpy.data.materials.new(n); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.b.inputs['Specular IOR Level'].default_value=.3
        def add(s,k,ins={},**kw):
            n=s.t.nodes.new(k); [setattr(n,x,y) for x,y in kw.items()]
            for i,v in ins.items(): s.t.links.new(v,n.inputs[i]) if hasattr(v,'links') else setattr(n.inputs[i],'default_value',v)
            return n
        def math(s,op,x,y): return s.add('ShaderNodeMath',{0:x,1:y},operation=op).outputs[0]
        def ramp(s,f,P):
            n=s.add('ShaderNodeValToRGB',{0:f}); e=n.color_ramp.elements
            for i,(p,c) in enumerate(P): q=e[i] if i<2 else e.new(p); q.position=p; q.color=(*c,1)
            return n.outputs[0]
        def noise(s,sc_,det=6,rough=.6,stretch=(1,1,1)): c=s.add('ShaderNodeTexCoord').outputs[3]; return s.add('ShaderNodeTexNoise',{'Vector':s.add('ShaderNodeMapping',{0:c,3:stretch}).outputs[0],'Scale':sc_,'Detail':det,'Roughness':rough}).outputs[0]
        def to(s,**k):
            for n,v in k.items(): n=n.replace('_',' '); s.t.links.new(v,s.b.inputs[n]) if hasattr(v,'links') else setattr(s.b.inputs[n],'default_value',v)
    # hide: cloudy, with stretched fibres, small pores and a few veins; darker where the sticks fall
    h=NT('hide'); big=h.noise(2.3,9,.60,(1,1.35,1)); fine=h.noise(15,9,.74,(1,1.5,1)); pore=h.noise(170,3,.6); mixf=h.math('ADD',h.math('MULTIPLY',big,.62),h.math('MULTIPLY',fine,.38)); c=h.ramp(mixf,[(.36,(.060,.021,.010)),(.66,(.30,.130,.058)),(.46,(.125,.049,.022)),(.56,(.205,.085,.037))])
    ge=h.add('ShaderNodeTexGradient',{'Vector':h.add('ShaderNodeTexCoord').outputs[3]},gradient_type='SPHERICAL').outputs[1]; worn=h.ramp(h.math('ADD',ge,h.math('MULTIPLY',big,.35)),[(.72,(1,1,1)),(1.,(.62,.55,.52))]); c=h.add('ShaderNodeMixRGB',{0:1.,1:c,2:worn},blend_type='MULTIPLY').outputs[0]
    ve=h.add('ShaderNodeTexVoronoi',{'Vector':h.add('ShaderNodeMixRGB',{0:.16,1:h.add('ShaderNodeTexCoord').outputs[3],2:h.add('ShaderNodeTexNoise',{'Scale':4.}).outputs[1]}).outputs[0],'Scale':2.3},feature='DISTANCE_TO_EDGE').outputs[0]; veins=h.ramp(ve,[(0,(.45,.38,.36)),(.012,(1,1,1))]); marks=lambda x,k: h.add('ShaderNodeMixRGB',{0:k,1:h.add('ShaderNodeMixRGB',{0:1.,1:x,2:worn},blend_type='MULTIPLY').outputs[0],2:veins},blend_type='MULTIPLY').outputs[0]; c=h.add('ShaderNodeMixRGB',{0:.45,1:c,2:veins},blend_type='MULTIPLY').outputs[0]
    pale=h.add('ShaderNodeValue'); lit=h.add('ShaderNodeMixRGB',{0:pale.outputs[0],1:c,2:marks(h.ramp(mixf,[(.34,(.27,.145,.072)),(.66,(.72,.48,.27))]),.12 if NEAR else .6)}).outputs[0]
    bu=h.add('ShaderNodeBump',{'Height':h.math('ADD',h.math('MULTIPLY',fine,1.),h.math('MULTIPLY',pore,.22)),'Strength':.5,'Distance':.010}).outputs[0]; h.to(Base_Color=lit,Roughness=.56,Normal=bu)
    ro=NT('rope'); rc=ro.noise(26,5,.7); ro.to(Base_Color=ro.ramp(rc,[(.3,(.20,.115,.05)),(.7,(.50,.34,.17))]),Roughness=.85,Normal=ro.add('ShaderNodeBump',{'Height':ro.noise(120,3),'Strength':.5,'Distance':.006}).outputs[0])
    wo=NT('wood'); wo.to(Base_Color=wo.ramp(wo.noise(6,7,.65,(6,6,.5)),[(.3,(.020,.008,.005)),(.7,(.11,.036,.016))]),Roughness=.5)
    sa=NT('sand'); at=lambda n: sa.add('ShaderNodeAttribute',attribute_name=n); co=at('tint').outputs[0]; ho=at('hot').outputs[2]; sa.to(Base_Color=co,Roughness=.42,Metallic=.35,Emission_Color=(1.,.42,.10,1),Emission_Strength=ho)
    if NEAR:      # at the end the grains let the light behind them through, as in scene 1
        glit=sa.add('ShaderNodeValue'); pc_=sa.add('ShaderNodeMixRGB',{0:glit.outputs[0],1:co,2:(.95,.82,.64,1)}).outputs[0]; sa.to(Base_Color=pc_); sh_=sa.add('ShaderNodeMixShader',{0:.7,1:sa.add('ShaderNodeBsdfDiffuse',{0:pc_}).outputs[0],2:sa.add('ShaderNodeBsdfTranslucent',{0:pc_}).outputs[0]}); em=sa.add('ShaderNodeEmission',{0:(1,.60,.30,1),1:sa.math('ADD',ho,.07)}); ad=sa.add('ShaderNodeAddShader',{0:sh_.outputs[0],1:em.outputs[0]}); mx=sa.add('ShaderNodeMixShader',{0:glit.outputs[0],1:sa.b.outputs[0],2:ad.outputs[0]}); sa.t.links.new(mx.outputs[0],[q for q in sa.t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
    gr=NT('earth'); gone=gr.add('ShaderNodeValue'); gr.b.inputs['Specular IOR Level'].default_value=0; gr.to(Base_Color=gr.add('ShaderNodeMixRGB',{0:gone.outputs[0],2:(0,0,0,1),1:gr.ramp(gr.noise(2.4,9,.7),[(.35,(.006,.004,.003)),(.7,(.030,.016,.010))])}).outputs[0],Roughness=.95,Normal=gr.add('ShaderNodeBump',{'Height':gr.noise(9,8,.75),'Strength':1.,'Distance':.08}).outputs[0])
    def mesh(n,V,F,m):
        me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(),[],F); me.materials.append(m.m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return new(n,me)
    grid=lambda i,j,wrap: [(x*j+y,x*j+(y+1)%j,(x+1)*j+(y+1)%j,(x+1)*j+y) for x in range(i-1) for y in range(j)]
    # skin with a rounded edge that goes down under the rope
    nr,na=150,360; rr=np.r_[np.linspace(.0005,.965,nr),(.965+.035*np.sin(np.linspace(.08,1,9)*math.pi/2)),1.012,1.02,1.02]; zz=np.r_[np.zeros(nr),-.045*(1-np.cos(np.linspace(.08,1,9)*math.pi/2)),-.06,-.10,-.2]; A=np.linspace(0,2*math.pi,na,endpoint=False); RR,AA=np.meshgrid(rr,A,indexing='ij'); base=np.c_[(RR*np.cos(AA)).ravel(),(RR*np.sin(AA)).ravel(),np.repeat(zz,na)]
    sk=mesh('skin',base,grid(len(rr),na,1),h); br=np.minimum(RR.ravel(),1); ba=AA.ravel()
    nb,ma=1500,28; B=np.linspace(0,2*math.pi,nb,endpoint=False); M_=np.linspace(0,2*math.pi,ma,endpoint=False); BB,MM=np.meshgrid(B,M_,indexing='ij'); q=.030*(.80+.34*np.abs(np.cos(1.5*(MM+BB*50))))      # three strands, twisted
    for R0,z0,k in ((1.040,-.074,1.),): mesh('rope',np.c_[((R0+q*k*np.cos(MM))*np.cos(BB)).ravel(),((R0+q*k*np.cos(MM))*np.sin(BB)).ravel(),(z0+q*k*np.sin(MM)).ravel()],[(x*ma+y,((x+1)%nb)*ma+y,((x+1)%nb)*ma+(y+1)%ma,x*ma+(y+1)%ma) for x in range(nb) for y in range(ma)],ro)
    pz=np.linspace(-.1,-1.5,30); pr=1.0+.09*np.sin(np.linspace(0,1,30)*math.pi)-.25*np.linspace(0,1,30)**2; A2=np.linspace(0,2*math.pi,160,endpoint=False); mesh('body',np.array([[r*math.cos(x),r*math.sin(x),z] for r,z in zip(pr,pz) for x in A2]),grid(30,160,1),wo)
    ge_=mesh('earth',[(-14,-14,-1.5),(14,-14,-1.5),(14,14,-1.5),(-14,14,-1.5)],[(0,1,2,3)],gr)
    # torch from the left, low, so that every grain throws a shadow; a breath of the same fire from the right; cold sky
    def lamp(n,p,e,col,size): l=bpy.data.lights.new(n,'POINT'); l.energy=e; l.color=col; l.shadow_soft_size=size; o=new(n,l); o.location=p; return l
    torch=lamp('torch',(-3.2,-.9,1.42),2100,(1,.60,.31),.10); second=lamp('second',(2.2,2.4,2.6),230,(1,.42,.17),.5); front=lamp('front',(-1.9,-3.2,1.3),0,(1,.72,.48),.4)
    lows=[]
    for e_,col,p_,at_,si in (near.LAMPS if NEAR else ()):      # the three lamps of scene 1; twice the size of the drum needs four times the light
        from mathutils import Vector; l=bpy.data.lights.new('near','AREA'); l.color=col; l.size=si/near.R0; o=new('near',l); p_=np.array(p_)/near.R0; o.location=p_; o.rotation_euler=(Vector(np.array(at_)/near.R0)-Vector(p_)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; lows.append((l,e_/near.R0**2))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.16,.30,1); w.node_tree.nodes['Background'].inputs[1].default_value=.02
    # camera with its movement written picture by picture
    c=bpy.data.cameras.new('c'); co_=new('c',c); c.clip_start=.02; sc.camera=co_; co_.rotation_mode='QUATERNION'; last=None
    for i in range(-1,146):
        C,r,u,f,F=cam(i/FPS); c.lens=F*36; c.keyframe_insert('lens',frame=i); co_.location=C; q_=Matrix(np.c_[r,u,-f].tolist()).to_quaternion()
        if last and q_.dot(last)<0: q_.negate()
        last=q_.copy(); co_.rotation_quaternion=q_; [co_.keyframe_insert(k,frame=i) for k in ('location','rotation_quaternion')]
    for o in (co_,c):
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
    c.dof.use_dof=True
    # the grains: a cloud of small balls that know their speed (for real motion blur)
    S=Sand(); pc=bpy.data.pointclouds.new('sand'); pc.resize(N); so=new('sand',pc); pc.materials.append(sa.m); [pc.attributes.new(n,k,'POINT') for n,k in (('velocity','FLOAT_VECTOR'),('tint','FLOAT_COLOR'),('hot','FLOAT')) if n not in pc.attributes]
    if 'radius' not in pc.attributes: pc.attributes.new('radius','FLOAT','POINT')
    T=S.tone[:,None]; tint=np.array([.62,.27,.025])*(1-T)+np.array([1.,.60,.09])*T; dk=S.u<.05; tint[dk]*=.35; pc.attributes['tint'].data.foreach_set('color',np.c_[tint,np.ones(N)].astype(np.float32).ravel())
    sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=spp; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.denoising_prefilter='FAST'; cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=1; cy.sample_clamp_indirect=2; cy.sample_clamp_direct=8; cy.caustics_reflective=cy.caustics_refractive=False; cy.seed=5
    sc.render.resolution_x=W; sc.render.resolution_y=round(W*9/16); sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.motion_blur_position='CENTER'; sc.render.use_persistent_data=False; sc.render.fps=FPS
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.threads_mode='AUTO'
    for i in range(a,b+1,step):
        o=os.path.join(out,'%04d.png'%i)
        if os.path.exists(o): continue
        t0=time.time(); t=i/FPS; P,hot=S.at(t); e=.25/FPS; V=(S.at(t+e)[0]-S.at(t-e)[0])/(2*e); pc.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()); pc.attributes['radius'].data.foreach_set('value',S.big(t).astype(np.float32)); pc.attributes['velocity'].data.foreach_set('vector',V.astype(np.float32).ravel()); pc.attributes['hot'].data.foreach_set('value',(hot*1.5).astype(np.float32)); pc.update_tag()
        X=base.copy(); X[:,2]+=skin(br,ba,t)*(RR.ravel()<.99); sk.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); sk.data.update()
        q=float(ease((t-4.05)/1.5)); fl=.030*math.sin(t*7.1)+.022*math.sin(t*12.3+1)+.012*math.sin(t*23.7+2)
        torch.energy=2100*(1+fl)*(1-.55*q); front.energy=80*q; second.energy=230*(1-.8*q); pale.outputs[0].default_value=q; gone.outputs[0].default_value=float(ease((t-4.05)/.6)); ge_.hide_render=t>4.75
        C,_,_,f,_=cam(t); c.dof.focus_distance=float(np.dot(-C,f))*(1-q)+float(np.dot(np.array([-.1,-.45,0])-C,f))*q
        c.dof.aperture_fstop=.55*(1-q)+.42*q
        if NEAR: q=float(ease((t-4.10)/1.35)); torch.energy=2100*(1+fl)*(1-q); second.energy=230*(1-q); front.energy=0; glit.outputs[0].default_value=q; sc.view_settings.exposure=near.EXPO*q; so.visible_shadow=t<4.8; c.dof.focus_distance=float(np.dot(-C,f))*(1-q)+float(np.dot(near.FOCUS-C,f))*q; c.dof.aperture_fstop=math.exp(math.log(.55)*(1-q)+math.log(near.STOP)*q); [setattr(l,'energy',e_*q*(1+.04*(fl/.03 if j==0 else 0))) for j,(l,e_) in enumerate(lows)]
        sc.frame_set(i); sc.render.filepath=o+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(o+'.part.png',o); print('PICTURE',i,round(time.time()-t0,1),flush=True)
def behind(S,own):
    """the picture with the drum taken away: in every column the ground, mist or cloth just above the drum goes on downwards, softer the farther down"""
    from scipy.ndimage import gaussian_filter1d; h,w=own.shape; B=S.copy(); top=np.where(own.any(0),own.argmax(0),h)
    for x in range(w):
        if top[x]<h: y=max(0,top[x]-3); n=h-top[x]; B[top[x]:,x]=S[np.maximum(y-np.arange(n),max(0,y-int(.05*h))),x]
    for s,y0 in ((w/500,.01),(w/120,.05)): q=gaussian_filter1d(B,s,axis=1); k=np.clip((np.arange(h)[:,None]-top[None]-y0*h)/(.03*h),0,1)[...,None]; B=B*(1-k)+q*k
    return B
def calm(I,m,t):
    """the dark ground beside the drum without the squarish blotches of its pattern: only slow light and dark is left. m: where the drum is; flying grains (bright) are left alone"""
    k=1-float(ease((t-4.05)/.35))
    if k<=0: return I
    from scipy.ndimage import gaussian_filter; w=I.shape[1]; free=((I.max(-1)<.30)&(m<.004)).astype(float); out=I.copy(); n=lambda s: np.maximum(gaussian_filter(free,s),1e-4); a,b=n(w/420),n(w/13); e=gaussian_filter(1-(m<.004).astype(float),w/300)
    for c in range(3): q=I[...,c]*free; out[...,c]+=k*free*np.clip(1-2*e,0,1)*(gaussian_filter(q,w/13)/b-gaussian_filter(q,w/420)/a)
    return out
def grain(J,i):
    """a trace of film grain, so that dark places do not break up into squares when the film is packed; it fades before the last picture, which stays exactly the picture of scene 1"""
    from scipy.ndimage import gaussian_filter; n=gaussian_filter(np.random.default_rng(1000+i).normal(size=J.shape[:2]),.6); return J+(n/n.std()*.0060*(1-float(ease((i-134)/9))))[...,None]
def rise(bg,t):
    """not a dissolve but light that rises: the torches and the edges they touch are seen first, then skin and wood, the blue night last; it comes from the right, where the torch of scene 1 stands"""
    h,w=bg.shape[:2]; a=ease((t-4.98-.16*(1-np.linspace(0,1,w)))/.62)[None,:,None]; L=bg.max(-1,keepdims=True); warm=np.clip((bg[...,:1]-bg[...,2:])*3,0,1); lamp=np.clip((L-.86)/.1,0,1); p=1+(1-a)*(7.5-4.6*warm-4.5*lamp).clip(1.6); k=np.clip(L,1e-4,1)**(p-1); fire=1-(1-a)*np.clip((bg[...,:1]-bg[...,2:])*14+.2,0,1)*np.array([0,.30,.58]); return bg*k*fire*np.clip(a*6,0,1)
def join(src,still,out):
    from PIL import Image,ImageDraw,ImageFilter; from scipy.ndimage import map_coordinates; from scipy.spatial import ConvexHull
    os.makedirs(out,exist_ok=True); S0=None if still=='-' else Image.open(still).convert('RGB'); CE,rE,uE,fE,FE=cam(143/FPS); D=(near.camera(near.T0)['d'] if NEAR else END['d'])+1.7      # the still stands as a wide picture behind the drum, square to the last camera
    A=np.linspace(0,2*math.pi,240,endpoint=False); ring=lambda R,z: np.c_[R*np.cos(A),R*np.sin(A),0*A+z]
    def shape(c,w,h,X,low=False):      # where the drum stands in the picture
        C,r,u,f,F=c; q=X-C; z=q@f; q=q[z>.05]; z=z[z>.05]; p=np.c_[w/2+w*F*(q@r)/z,h/2-w*F*(q@u)/z]; p=p[ConvexHull(p).vertices]; p=np.r_[p,p+[0,2*h]] if low else p; p=p[ConvexHull(p).vertices]*4; m=Image.new('L',(w*4,h*4),0); ImageDraw.Draw(m).polygon([tuple(x) for x in p],fill=255); return m.resize((w,h),Image.LANCZOS)
    S=None
    for i in range(144):
        p=os.path.join(src,'%04d.png'%i)
        if not os.path.exists(p): continue
        I=np.asarray(Image.open(p).convert('RGB'),float)/255; h,w=I.shape[:2]; c=cam(i/FPS); C,r,u,f,F=c; a=float(ease((i/FPS-5.02)/.60)); I=calm(I,np.asarray(shape(c,w,h,np.r_[ring(1.0,0),ring(1.075,-.074),ring(1.0,-.1),ring(1.1,-.8)]),float)/255,i/FPS); J=I
        if S0 is None:
            y=-(np.arange(h)+.5-h/2)/(w*F); up=f[2]+y*u[2]; g=np.interp(up/np.hypot(1,y),[-.02,.03,.12,.35],[0,.35,1,.75])*float(ease((i/FPS-4.5)/.9)); bg=np.repeat((g[:,None]*np.array([.060,.074,.108]))[:,None],w,1); m=np.asarray(shape(c,w,h,np.r_[ring(1.0,0),ring(1.066,-.074),ring(1.0,-.1),ring(1.09,-.8)]).filter(ImageFilter.GaussianBlur(w/500)),float)[...,None]/255; J=1-(1-I)*(1-bg*(1-m)); Image.fromarray((np.clip(J+(np.random.default_rng(i).random(J.shape)-.5)/255,0,1)*255+.5).astype(np.uint8)).save(os.path.join(out,'%04d.png'%i)); continue
        if S is None: S=np.asarray(S0.resize((w,h),Image.LANCZOS),float)/255; own=np.asarray(shape(cam(143/FPS),w,h,ring(1.085,.035 if NEAR else -.012),True).filter(ImageFilter.GaussianBlur(w/640)),float)/255; B=behind(S,own>.02); B=B*own[...,None]+S*(1-own[...,None])      # without its own near drum: what stands above its edge goes on behind it
        if a>0:
            x,y=np.meshgrid((np.arange(w)+.5-w/2)/(w*F),-(np.arange(h)+.5-h/2)/(w*F)); d=f+x[...,None]*r+y[...,None]*u; k=(D-(C-CE)@fE)/np.maximum(d@fE,1e-3); X=C+d*k[...,None]-CE; px=(X@rE)/D*w*FE+w/2-.5; py=-(X@uE)/D*w*FE+h/2-.5
            bg=np.stack([map_coordinates(B[...,c_],[py,px],order=1,mode='nearest') for c_ in range(3)],-1)*((d@fE>.05)[...,None]*(1. if NEAR else a)); bg=rise(bg,i/FPS) if NEAR else bg; m=np.asarray(shape(c,w,h,np.r_[ring(1.0,0),ring(1.066,-.074),ring(1.0,-.1),ring(1.09,-.8)]).filter(ImageFilter.GaussianBlur(w/900)),float)[...,None]/255; J=1-(1-I)*(1-bg*(1-m))
        e=float(ease((i/FPS-5.42)/(143/FPS-5.42))); J=grain(J*(1-e)+S*e,i); Image.fromarray((np.clip(J,0,1)*255+.5).astype(np.uint8)).save(os.path.join(out,'%04d.png'%i))
def fit(picture,lens,*points):
    """END out of a picture of scene 1: the lens of its camera and some 15 points x,y all round the edge of the skin, in the picture's own pixels. Writes fit.jpg to look at."""
    from scipy.optimize import least_squares; from PIL import Image,ImageDraw; I=Image.open(picture).convert('RGB'); w,h=I.size; P=np.array([[float(x) for x in q.split(',')] for q in points]); A=np.linspace(0,2*math.pi,720,endpoint=False); K=np.c_[np.cos(A),np.sin(A),0*A]; n=('el','d','yaw','pit','rol')
    def rim(v): C,r,u,f,F=place({**dict(zip(n,v)),'lens':float(lens)}); q=K-C; z=q@f; return np.c_[w/2+w*F*(q@r)/z,h/2-w*F*(q@u)/z]
    s=min((least_squares(lambda v:np.sqrt(((P[:,None]-rim(v)[None])**2).sum(2)).min(1),[e,d,0,.1,k],bounds=([.02,1.2,-.8,-.8,-.6],[1.5,12,.8,.8,.6])) for e in (.2,.5,.8) for d in (2.5,3.5,5) for k in (-.15,.15)),key=lambda s:s.cost); print('END=dict('+','.join('%s=%.6f'%q for q in zip(n,s.x))+',lens=%s)'%lens,'mean error %.1f pixels of %d'%(np.sqrt((s.fun**2).mean()),w)); ImageDraw.Draw(I).line([tuple(q) for q in rim(s.x)],fill=(0,255,0),width=2); I.save('fit.jpg')
def sound(src,out):
    """on the six seconds of sound.py: the soft tap at 0.2 s (its own blow at 2.0 s, softer and darker) and the patter of the sand, one tiny click for each grain that lands"""
    import wave; from scipy.signal import butter,sosfilt
    w=wave.open(src); R=w.getframerate(); m=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).astype(float)[:6*R]/32768; n=len(m); s=Sand(); g=np.random.default_rng(2); o=np.zeros((n,2))
    b=m[int(1.98*R):int(3.6*R)]*np.linspace(1,0,int(3.6*R)-int(1.98*R))[:,None]; b=sosfilt(butter(2,900,fs=R,output='sos'),b,axis=0)*.55; i=int((BLOW[0]-.02)*R); o[i:i+len(b)]+=b
    for T,k,v in ((BLOW[0]+s.d1+s.T1,.5,s.A),(BLOW[0]+s.d1+s.T1*.5,.5,s.A),(BLOW[1]+s.d2+s.T2,1.,s.C),(BLOW[2]+.35+1.1*s.u**.7,.55,s.C)):
        q=(T*R).astype(int); a=k*np.exp(g.normal(0,.8,N)); p=.5+.35*np.clip(v[:,0],-1,1); ok=q<n
        z=np.stack([np.bincount(q[ok],(a*x*np.sign(g.random(N)-.5))[ok],n) for x in (1-p,p)],1); z=sosfilt(butter(2,[2300,9000],'bandpass',fs=R,output='sos'),z,axis=0); o+=z*.030
    o*=np.interp(np.arange(n)/R,[0,5.4,5.95],[1,1,0])[:,None]; print('patter loudest',np.abs(o).max().round(3)); m=np.clip(m+o,-1,1); w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((m*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    v=sys.argv[2:]
    if sys.argv[1]=='draw': draw(int(v[0]),int(v[1]),v[2],*(int(x) for x in v[3:]))
    else: dict(join=join,sound=sound,fit=fit)[sys.argv[1]](*v)
