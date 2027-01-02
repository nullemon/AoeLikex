"""c2_arrow: a burning arrow; the eye flies with it over a small wooden settlement in the dawn, then stands below, and it comes.
    python c2_arrow.py first last width samples folder [step]      pictures 0..71; 0..41 in the air, 42.. from the ground; the hit is picture 59, then black      -> fNNN.exr; then air.py c2 (mist, fire, black)"""
from stage import *
HIT=59; CUT=42
def arrow(t):
    """tip of the arrow and the way it points"""
    f=lambda t: np.array([-7+4.2*t,8.+40*t,31.+6.*t-7.6*t*t]); d=f(t+.01)-f(t-.01); return f(t),d/np.linalg.norm(d)
GOAL=np.array([.10,-.0,1.55])+[2.,112.,0]
def arrow2(t):
    """the last stretch, seen from below: it grows out of the sky, straight at the eye"""
    u=(HIT-12)/24-t; d=np.array([.05,1.,-.42]); d/=np.linalg.norm(d); return GOAL-d*max(u,-.0)*36+np.array([0,0,-.9*u*u])+[0,0,0],d
def eye(k):
    t=(k-12)/24
    if k<CUT: p,d=arrow(t); return p+np.array([.62+.10*t,-2.35-.12*t,.62+.06*math.sin(3*t)]),p+np.array([1.15-.1*t,7.5,-1.20-.55*t]),26
    return GOAL+[0.,.55,-.18],GOAL+[-.35,-14.,5.1],30
def land(x,y): x,y=np.asarray(x,float),np.asarray(y,float); d=np.hypot(x-4,y-108); return .9*np.sin(x*.05+1)*np.sin(y*.043)*np.clip((d-26)/40,0,1)+.06*np.sin(x*.9+y*.4)+np.clip(d-130,0,None)**1.15*.030*(1+.45*np.sin(x*.0083+2.1)+.22*np.sin(x*.0191+y*.004)+.13*np.sin(x*.047+1)+.06*np.sin(x*.101+y*.03)+.3*np.sin(y*.017))
def box(a,b,c): P=np.array([(i,j,k) for k in (0,c) for i,j in ((-a,-b),(a,-b),(a,b),(-a,b))],float); return P,np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)])
if __name__=='__main__':
    a0,a1,w,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True); r=np.random.default_rng(12)
    sc=start(w,spp,.03); sky((.62,.50,.47),(.17,.23,.40),.55)
    class NoAir:
        def veil(s,ms): [passes_on(m,.5) for m in ms]
    def own(name,f): N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]; N.out(f(N,P)); passes(N); return N.m
    wood=own('boards',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(N.noise(N.scale(P,(7.,7.,.7)),2.,6,.7),.3,.7),(.060,.036,.020),(.19,.125,.075)),'Roughness':.85,'Normal':N.bump(N.math('ADD',N.noise(N.scale(P,(9.,9.,.6)),2.,5,.7),N.math('MULTIPLY',N.math('LESS_THAN',N.math('FRACT',N.math('MULTIPLY',N.math('ADD',N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[0],N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[1]),4.2)),.09),-.8)),.04,1.)}))
    thatch=own('thatch',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(N.noise(N.scale(P,(16.,1.2,1.2)),2.,7,.72),.3,.7),(.085,.060,.032),(.34,.25,.135)),'Roughness':.95,'Normal':N.bump(N.noise(N.scale(P,(22.,1.4,1.4)),2.,6,.75),.12,1.)}))
    lamp=own('lamp',lambda N,P: N.add('ShaderNodeEmission',{0:(1.,.45,.13),1:5.})); dark=own('dark',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.012,.009,.007),'Roughness':.9}))
    def add(name,V,F,m,M,smooth=False): o=common.link(bpy.data.objects.new(name,field.mesh(name,V,F,[m],smooth))); o.matrix_world=M; return o
    def house(x,y,a,b,h,yaw,lit):
        M=Matrix.Translation((x,y,float(land(x,y))-.1))@Matrix.Rotation(yaw,4,'Z'); V,F=box(a,b,h); add('walls',V,F,wood,M); rise=b*.95
        for s in (-1,1): add('gable',np.array([(s*a,-b,h),(s*a,b,h),(s*a,0,h+rise)]),np.array([(0,1,2)]),wood,M)      # the boards go up under the roof
        n,m=46,18; u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,m),indexing='ij')
        for s in (-1,1):      # two slopes of straw, thick, sagging a little, frayed at the eaves
            ov=.55+.10*np.sin(u*17+s)+r.normal(0,.05,u.shape); yy=v*(b+ov); zz=h+rise-v*(rise+ov*.95)+.16*np.sin(math.pi*v)*-1+.05*np.sin(u*5+x)+r.normal(0,.018,u.shape); X=u*(a+.55)+r.normal(0,.02,u.shape); top=np.stack([X,s*yy,zz+.24*(1-.35*v)],-1); low=np.stack([X,s*yy,zz-.05],-1); q=field.quads(n,m); rim=[]; i=np.arange(n*m).reshape(n,m); e=np.r_[i[:,-1]]; rim=np.stack([e[:-1],e[1:],e[1:]+n*m,e[:-1]+n*m],1); e0=i[0]; e1=i[-1]; rim=np.r_[rim,np.stack([e0[:-1],e0[1:],e0[1:]+n*m,e0[:-1]+n*m],1),np.stack([e1[:-1],e1[1:],e1[1:]+n*m,e1[:-1]+n*m],1)]; add('roof',np.r_[top.reshape(-1,3),low.reshape(-1,3)],np.r_[q,q+n*m,rim],thatch,M,True)
        k=np.linspace(-a-.6,a+.6,24); c=np.arange(8)*math.pi/4; V=np.array([(x_,.17*math.cos(q),h+rise+.22+.10*math.sin(q)+.03*math.sin(3*x_)) for x_ in k for q in c]); i=np.arange(24*8).reshape(24,8); add('ridge',V,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),thatch,M,True)
        for px,py,wd,z0,hh,mm in ((-.2*a,-b-.02,.45,.1,1.75,dark),(.55*a,-b-.02,.26,1.05,.55,lamp if lit else dark),(-.65*a,b+.02,.26,1.05,.55,lamp if lit else dark),(a+.02,.1,.24,1.1,.5,lamp if lit else dark)):
            V,F=box(wd if py and abs(py)>.5 else .02,.02 if abs(py)>.5 else wd,hh); add('opening',V+[px,py,z0],F,mm,M)
        for sx in (-1,1):
            for sy in (-1,1): V,F=box(.09,.09,h+.1); add('post',V+[sx*a,sy*b,0],F,wood,M)
        if lit: l=bpy.data.lights.new('l','POINT'); l.energy=45; l.color=(1.,.48,.16); l.shadow_soft_size=.3; o=common.link(bpy.data.objects.new('l',l)); o.matrix_world=M@Matrix.Translation((.5*a,-b-.9,1.3))
    for q in ((-4.6,106.,3.3,2.3,2.3,.25,1),(7.4,104.5,3.0,2.2,2.2,-.35,1),(-9.5,118.,3.6,2.5,2.4,1.2,0),(4.5,122.,4.3,2.8,2.6,.1,1),(15.5,115.,3.2,2.3,2.3,.9,1),(-17.,106.,2.8,2.1,2.1,-.5,1),(14.,128.,3.,2.2,2.2,-.2,0),(-5.,132.,3.2,2.3,2.3,.4,1),(23.,105.,2.7,2.,2.1,.3,0)): house(*q)
    # a fence of stakes round it, fields, a path, hay, trees
    V,F=[],[]; n_=0
    for an in np.arange(0,2*math.pi,.0215):
        if min(abs((an-g_+math.pi)%(2*math.pi)-math.pi) for g_ in (4.62,1.3))<.07: continue
        x,y=3+31*math.cos(an)*(1+.05*math.sin(3*an)),116+25*math.sin(an); a,b=box(.055,.055,r.uniform(1.25,1.7)); tl=r.normal(0,.07,2); a=a+np.c_[a[:,2]*tl[0],a[:,2]*tl[1],0*a[:,0]]; V.append(a+[x,y,float(land(x,y))-.2]); F.append(b+n_); n_+=8
    add('fence',np.concatenate(V),np.concatenate(F),wood,Matrix.Identity(4))
    for hx,hy,hs in ((0.,113.5,1.),(1.9,114.6,.8),(-13.,112.,1.1),(18.,121.5,1.)): u,v=np.meshgrid(np.linspace(0,2*math.pi,30),np.linspace(0,1,14),indexing='ij'); rad=hs*(1.15*np.sqrt(np.clip(1-v**2.2,0,1)))*(1+.05*np.sin(9*u)); add('hay',np.stack([rad*np.cos(u),rad*np.sin(u),hs*2.2*v],-1).reshape(-1,3),field.quads(30,14),thatch,Matrix.Translation((hx,hy,float(land(hx,hy))-.05)),True)
    def soil(N,P):
        x=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; n=N.noise(P,.5,8,.66); g=N.mix(N.rng(n,.35,.65),(.045,.060,.022),(.105,.105,.045)); bare=N.mix(N.rng(N.noise(P,2.,6,.7),.3,.7),(.12,.085,.05),(.20,.145,.085)); dx=N.math('SUBTRACT',x[0],3); dy=N.math('MULTIPLY',N.math('SUBTRACT',x[1],115),1.2); dist=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',dx,dx),N.math('MULTIPLY',dy,dy))); g=N.mix(N.rng(N.math('ADD',dist,N.math('MULTIPLY',n,14)),24,36,1,0,True),g,bare)
        path=N.math('ABSOLUTE',N.math('SUBTRACT',x[0],N.math('ADD',1.,N.math('MULTIPLY',N.math('SINE',N.math('MULTIPLY',x[1],.055)),7)))); g=N.mix(N.math('MULTIPLY',N.rng(path,.8,2.2,1,0,True),.9),g,bare)
        fl=N.noise(N.scale(P,(.030,.040,0.)),1.,1,.3); row=N.rng(N.math('SINE',N.math('MULTIPLY',N.math('ADD',x[0],N.math('MULTIPLY',x[1],.25)),5.)),-.4,.6,0,1,True); tilled=N.mix(row,(.065,.046,.028),(.10,.13,.035)); inf=N.math('MULTIPLY',N.rng(fl,.53,.55,0,1,True),N.math('MULTIPLY',N.rng(dist,40,44,0,1),N.rng(dist,110,125,1,0))); g=N.mix(inf,g,tilled); return N.add('ShaderNodeBsdfPrincipled',{'Base Color':g,'Roughness':.95,'Specular IOR Level':.15,'Normal':N.bump(N.noise(P,2.2,7,.7),.25,.8)})
    gm=own('soil',soil); sheet('near',np.linspace(-260,260,900),np.linspace(-5,190,400),land,gm); sheet('far',np.linspace(-900,900,200),np.r_[np.linspace(188,500,80),np.linspace(520,1500,40)],land,gm)
    P=[]; n=0
    while len(P)<620:
        x,y=r.uniform(-330,330),r.uniform(20,620); d=math.hypot(x-3,(y-115)*1.2)
        if d<36 and r.random()>.006 or 36<=d<115 and r.random()>.16 or d>=115 and math.sin(x*.03+1)+math.sin(y*.026)+r.normal(0,.5)<.2 or d<36 and min(math.hypot(x-a_,y-b_) for a_,b_ in ((-4.6,106),(7.4,104.5),(-9.5,118),(4.5,122),(15.5,115),(-17,106),(14,128),(-5,132),(23,105),(2,112)))<5.5: continue
        P.append((x,y,float(land(x,y))-.2,r.uniform(.8,1.5)))
    field.trees(NoAir(),P,7,5)
    # the arrow: shaft, three feathers, a head wrapped in burning cloth
    sh=own('shaft',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(N.noise(N.scale(P,(2.,40.,40.)),2.,4),.3,.7),(.20,.12,.06),(.33,.21,.11)),'Roughness':.55})); fe=own('feather',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(N.noise(N.scale(P,(60.,9.,9.)),2.,4),.35,.65),(.10,.085,.07),(.42,.37,.30)),'Roughness':.8})); ch=own('charred',lambda N,P: N.add('ShaderNodeEmission',{0:N.mix(N.rng(N.noise(P,60.,5,.7),.35,.62),(.05,.01,.004),(1.,.36,.06)),1:3.2})); A=[]
    def pipe(c,rad,seg=12): a=np.arange(seg)*2*math.pi/seg; V=np.array([(x_,q*math.cos(z),q*math.sin(z)) for x_,q in zip(c,rad) for z in a]); i=np.arange(len(c)*seg).reshape(-1,seg); return V,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4)
    for c,q,m in ((np.linspace(-.86,-.02,20),[.0052]*20,sh),(np.linspace(-.15,-.02,18),.014+.006*np.sin(np.linspace(0,math.pi,18))+.0025*np.sin(np.linspace(0,30,18)),ch),([-.03,.0,.012,.06,.075],[.006,.009,.012,.004,.0003],own('iron',lambda N,P: N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.12,.11,.10),'Metallic':.9,'Roughness':.4})))): V,F=pipe(c,q); A.append(add('arrow',V,F,m,Matrix.Identity(4),True))
    for j in range(3): an=j*2*math.pi/3+.5; u=np.linspace(0,1,14); hi=.024*np.sin(np.minimum(u*1.25,1)*math.pi*.62)*(1-.25*u); V=np.array([(-.84+.17*q,(.005+e*h_)*math.cos(an),(.005+e*h_)*math.sin(an)) for q,h_ in zip(u[::-1],hi) for e in (0,1)]); i=np.arange(28).reshape(14,2); A.append(add('feather',V,np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],-1),fe,Matrix.Identity(4)))
    fl=bpy.data.lights.new('fire','POINT'); fl.color=(1.,.42,.12); fl.shadow_soft_size=.06; flo=common.link(bpy.data.objects.new('fire',fl)); common.light('SUN',1.7,(1.,.62,.40),(70,150,17),(0,0,0),math.radians(3)); cam=common.camera((0,0,30),(0,40,10),28); cam.data.dof.use_dof=True
    for k in range(a0,a1+1,st):
        p=f'{out}/f{k:03d}.exr'
        if os.path.exists(p) or k>=HIT: continue
        t0=time.time(); t=(k-12)/24; tip,d=arrow(t) if k<CUT else arrow2(t); M=Matrix.Translation(tuple(tip))@Vector(tuple(d)).to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(5*t,4,'X')
        for o in A: o.matrix_world=M
        flo.location=tuple(tip-d*.16+[0,0,.07]); fl.energy=(6.+2*math.sin(k*2.1)+1.2*math.sin(k*4.7)); e,at,ln=eye(k); cam.data.lens=ln; cam.data.dof.aperture_fstop=5.6 if k<CUT else 4.; cam.data.dof.focus_distance=float(max(np.linalg.norm(tip-e),.6)) if k<CUT else 7.; common.look(cam,tuple(e),tuple(at)); sc.cycles.seed=k; write(p); print('PICTURE',k,round(time.time()-t0,1),'s',field.peak(),'GB',flush=True)
