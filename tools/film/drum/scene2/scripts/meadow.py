"""A rich Indian plain instead of bare earth: tall grass in tufts that waves in the wind, trodden low where men stand, plume grass, shrubs, and several kinds of trees
(neem or mango, wide banyan, flat thorn tree, palmyra and date palm), all seen through the same haze as the men (world.haze).
meadow(sun,cfg,t,cam,at,lens,low) : cam, at, lens = a fixed camera of the scene (only what it sees is planted); low(x,y) -> how high the grass may stand there, 0..1; clear(x,y): no shrub and no plume grass there"""
import sys,os,math; _h=os.path.dirname(os.path.abspath(__file__))
import bpy, numpy as np
import common, hair, world
from skin import NT
def mesh(name,V,F,m,c):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],[tuple(f) for f in F]); me.materials.append(m); a=me.attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel()); return me
class Plant:
    def __init__(s,seed): s.r=np.random.default_rng(seed); s.V=[];s.F=[];s.C=[];s.n=0
    def seg(s,a,b,r0,r1,c=(.060,.044,.030)):
        d=b-a; d=d/np.linalg.norm(d); u=np.cross(d,[.3,.9,.2]); u/=np.linalg.norm(u); w=np.cross(d,u); an=np.arange(7)*2*np.pi/7
        for p,r in ((a,r0),(b,r1)): s.V.append(p+r*(np.outer(np.cos(an),u)+np.outer(np.sin(an),w)))
        s.C.append(np.tile(c,(14,1))*s.r.uniform(.8,1.2)); s.F+=[(s.n+i,s.n+(i+1)%7,s.n+7+(i+1)%7,s.n+7+i) for i in range(7)]; s.n+=14
    def leaves(s,p,rad,n,flat=.62,col=(.040,.058,.018),size=(.09,.19)):
        r=s.r; d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; q=p+d*rad*[1,1,flat]*r.uniform(.4,1.,(n,1)); a=r.normal(0,1,(n,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,r.normal(0,1,(n,3))); b/=np.linalg.norm(b,axis=1)[:,None]; l=r.uniform(*size,(n,1)); s.quads(q-a*l,q+b*l*.42,q+a*l,q-b*l*.42,np.array(col)*r.uniform(.6,1.5,(n,1))*(.62+.55*(d[:,2:]*.5+.5)))
    def quads(s,a,b,c,d,col): n=len(a); s.V.append(np.stack([a,b,c,d],1).reshape(-1,3)); s.C.append(np.repeat(col,4,0)); s.F+=[(s.n+4*i,s.n+4*i+1,s.n+4*i+2,s.n+4*i+3) for i in range(n)]; s.n+=4*n
    def grow(s,p,d,l,q,k,wild,lift,leaf):
        r=s.r; e=p+d*l; m=(p+e)/2+r.normal(0,.06,3)*l; s.seg(p,m,q,q*.86); s.seg(m,e,q*.86,q*.68)
        if k<=1: s.leaves(e,*leaf)
        if k==0: return
        for _ in range(int(r.integers(3,5))): f=d*.75+r.normal(0,wild,3)*[1,1,.75]+[0,0,lift]; f/=np.linalg.norm(f); s.grow(e,f,l*r.uniform(.62,.90),q*.60,k-1,wild,lift,leaf)
    def done(s,name,m): return mesh(name,np.vstack(s.V),s.F,m,np.vstack(s.C))
def neem(seed): p=Plant(seed); p.grow(np.array([0,0,-.3]),np.array([p.r.normal(0,.1),p.r.normal(0,.1),1.]),p.r.uniform(1.8,2.6),.25,3,.55,.13,(1.05,300)); return p
def banyan(seed):
    p=Plant(seed); r=p.r
    for i in range(5): a=i*1.256+r.uniform(-.3,.3); p.grow(np.array([.30*math.cos(a),.30*math.sin(a),-.3]),np.array([.55*math.cos(a),.55*math.sin(a),1.])/1.14,r.uniform(2.0,2.6),.26,2,.60,-.02,(1.55,420,.55,(.030,.050,.016)))
    for i in range(9): a=r.uniform(0,6.28); d=r.uniform(1.6,3.4); x=np.array([d*math.cos(a),d*math.sin(a),0]); p.seg(x+[0,0,-.2],x*.95+[0,0,3.0],.05,.035)      # roots that hang down
    return p
def thorn(seed): p=Plant(seed); p.grow(np.array([0,0,-.3]),np.array([p.r.normal(0,.16),p.r.normal(0,.16),1.]),p.r.uniform(1.4,1.9),.15,3,.75,-.02,(.95,170,.24,(.075,.080,.030),(.05,.11))); return p
def palm(seed,date=False):
    p=Plant(seed); r=p.r; H=r.uniform(4.,5.5) if date else r.uniform(7,10); q=np.array([0,0,-.3]); b=r.uniform(-.7,.7,2); K=9
    for i in range(K): u=(i+1)/K; e=np.array([b[0]*u*u,b[1]*u*u,H*u]); p.seg(q,e,.15-.06*u if not date else .17-.05*u,.145-.06*u if not date else .165-.05*u,(.085,.070,.052)); q=e
    for i in range(38 if date else 40):
        a=r.uniform(0,6.283); up=r.uniform(-.45,1.15) if date else r.uniform(-.75,1.45); L=r.uniform(1.9,2.7) if date else r.uniform(1.35,1.8); h=np.array([math.cos(a),math.sin(a),0]); s_=np.linspace(0,1,22); C=q+np.outer(s_*L*math.cos(up),h)+np.outer(s_*L*math.sin(up)-(.75 if date else .30)*L*s_**2.2,[0,0,1.]); sd=np.cross(h,[0,0,1.]); col=np.array((.050,.070,.024))*r.uniform(.6,1.3)
        if date:
            for sg in (-1,1): w=(.34*np.sin(np.pi*(.12+.86*s_)))[:,None]; tip=C+sg*sd*w+h*w*.7+[0,0,-.02]; n=len(C); p.quads(C,C+h*.018,tip+h*.006,tip,np.tile(col,(n,1)))
        else:      # palmyra: a fan at the end of a stalk
            p.seg(q,C[12],.022,.014,(.10,.11,.05)); o=C[12]; an=np.linspace(-1.9,1.9,20); dr=(C[13]-C[11])/np.linalg.norm(C[13]-C[11]); f=np.outer(np.cos(an),dr)+np.outer(np.sin(an),sd); E=o+f*r.uniform(.75,.95)*L*.66+[0,0,-.05]; g=np.cross(f,np.cross(dr,sd)); n=20; p.quads(np.tile(o,(n,1)),o+f*L*.28+g*.045,E,o+f*L*.28-g*.045,np.tile(col,(n,1))*r.uniform(.8,1.2,(n,1)))
    return p
def bush(seed):
    p=Plant(seed); r=p.r
    for i in range(7): a=r.uniform(0,6.28); d=r.uniform(0,.55); p.leaves(np.array([d*math.cos(a),d*math.sin(a),r.uniform(.25,.60)]),r.uniform(.30,.48),230,.85,(.050,.066,.022) if seed%2 else (.085,.080,.034),(.030,.070))
    return p
KIND=[lambda i:neem(20+i),lambda i:banyan(40+i),lambda i:thorn(60+i),lambda i:palm(80+i),lambda i:palm(90+i,True)]
def leafmat(sun,cfg,D): N=NT(bpy.data.materials.new('leaf')); c=N.attr('c').outputs[0]; N.out(world.haze(N,N.add('ShaderNodeMixShader',{0:.38,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.65}),2:N.add('ShaderNodeBsdfTranslucent',{0:c})}),sun,cfg,D)); return N.m
def under(sun,cfg):
    """the earth between the blades: dark litter and low green, only a little bare soil"""
    N=NT(bpy.data.materials.new('sward')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.35,5,.6); b=N.noise(P,4,6,.65); c=N.noise(P,60,5,.7); col=N.mix(N.rng(a,.35,.65),(.055,.078,.024),(.130,.120,.046)); col=N.mix(N.rng(b,.45,.70,0,.65),col,(.115,.078,.042)); col=N.mix(N.rng(c,.5,.75,0,.6),col,(.24,.19,.085)); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.95,'Normal':N.bump(N.math('ADD',N.math('MULTIPLY',b,.5),c),.05,.9),'Specular IOR Level':.1}),sun,cfg,cfg.get('dist',17))); bpy.ops.mesh.primitive_plane_add(size=1600); g=bpy.context.object; g.name='ground'; g.data.materials.append(N.m)
def wave(t,x,y): return .13+.10*np.sin(1.7*t+x*.55+y*.35)+.06*np.sin(3.9*t+x*1.7-y*.9)+.03*np.sin(7.3*t+x*4.1+y*3.3)
def meadow(sun,cfg,t,cam,at,lens,low,seed=5,tufts=11000,far=75.,height=.62,plumes=420,bushes=60,trees=44,nearest=38.,clear=lambda x,y:False,front=(),wind=(.9,-.35),veil=1.,treehaze=2.4):
    r=np.random.default_rng(seed); cam,at=np.array(cam,float),np.array(at,float); d=at-cam; mid=math.atan2(d[1],d[0]); half=math.atan(18/lens)+.16; under(sun,cfg); W=np.array([wind[0],wind[1],0])
    def spots(n,a,b,p=1.): q=r.uniform(0,1,n); R=a*(b/a)**(q**p); A=mid+r.uniform(-half,half,n); return cam[0]+R*np.cos(A),cam[1]+R*np.sin(A),R
    # tufts: many near, coarser far, so that the ground is covered everywhere for the same number of blades
    x,y,R=spots(tufts,1.1,far,.92); hi=np.array([low(a,b) for a,b in zip(x,y)]); pat=.5+.5*np.sin(x*.31+1.3*np.sin(y*.23))*np.sin(y*.37+x*.11); H=height*(.45+.75*pat)*r.uniform(.65,1.25,tufts)*hi; k=20; rep=lambda q: np.repeat(q,k)
    X,Y,RR,HH=rep(x),rep(y),rep(R),rep(H); n=len(X); wide=np.maximum(1,RR/5.); X=X+r.normal(0,.055,n)*wide**.8; Y=Y+r.normal(0,.055,n)*wide**.8; az=r.uniform(0,6.283,n); le=HH*r.uniform(.45,1.15,n)+.02; op=r.uniform(.08,.60,n); u=np.linspace(0,1,6)[None,:,None]; D=np.stack([np.cos(az),np.sin(az),0*az],1)[:,None]; g=wave(t,X,Y)*r.uniform(.7,1.3,n)*(.35+.65*np.clip(HH/height,0,1)); base=np.stack([X,Y,np.zeros(n)],1)[:,None]
    Q=base+D*(op*le)[:,None,None]*u**1.8+W*(g*le)[:,None,None]*u**2+np.array([0,0,1.])*(le[:,None,None]*(u-.24*op[:,None,None]*u**2))
    def mat(name,a,b,c):
        M=NT(bpy.data.materials.new(name)); i=M.add('ShaderNodeHairInfo'); P=M.add('ShaderNodeNewGeometry').outputs[0]; z=M.noise(P,.45,4,.6); col=M.mix(i.outputs['Random'],a,b); col=M.mix(M.rng(z,.42,.66,0,.75),col,c); col=M.mix(M.rng(i.outputs['Intercept'],0,.55,.62,0),col,(.030,.032,.012)); M.out(world.haze(M,M.add('ShaderNodeMixShader',{0:.45,1:M.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.55}),2:M.add('ShaderNodeBsdfTranslucent',{0:col})}),sun,cfg,cfg.get('dist',17)*veil)); return M.m
    hair.curves('grass',Q,.0016*r.uniform(.6,1.35,n)*wide**.85,mat('grass',(.080,.140,.034),(.185,.225,.062),(.40,.33,.135)),.12)
    # plume grass: tall stalks with pale feathers
    if plumes:
        c=max(6,plumes//14); gx,gy,gr=spots(c,5.,far*.8); j=r.integers(0,c,plumes); px=gx[j]+r.normal(0,.30,plumes); py=gy[j]+r.normal(0,.30,plumes); hh=np.array([low(a,b) for a,b in zip(px,py)]); keep=(hh>.75)&~np.array([clear(a,b) for a,b in zip(px,py)]); px,py=px[keep],py[keep]; L=r.uniform(.95,1.55,len(px))
        for fx,fy,fh,fn in front: px=np.r_[px,fx+r.normal(0,.075,fn)]; py=np.r_[py,fy+r.normal(0,.075,fn)]; L=np.r_[L,fh*r.uniform(.82,1.04,fn)]      # a few before the lens, out of focus
        m=len(px); pr=np.hypot(px-cam[0],py-cam[1]); az=r.uniform(0,6.283,m); g=wave(t,px,py)*1.25; stem=lambda v: np.stack([px+np.cos(az)*.16*L*v**2+W[0]*g*L*v**2,py+np.sin(az)*.16*L*v**2+W[1]*g*L*v**2,L*v],1); S=np.stack([stem(v) for v in np.linspace(0,1,7)],1); fine=np.where(pr<2.6,.38,1.); hair.curves('stalks',S,fine*.0022*np.maximum(1,pr/7),mat('stalk',(.30,.26,.10),(.42,.34,.16),(.40,.32,.15)),.5)
        f=90; v=r.uniform(.66,1.02,(m,f)); ro=np.stack([np.stack([np.interp(v[i],np.linspace(0,1,7),S[i,:,q]) for q in range(3)],1) for i in range(m)]).reshape(-1,3); a2=r.uniform(0,6.283,m*f); ln=np.repeat(L*np.where(pr<2.6,.55,1.),f)*r.uniform(.05,.14,m*f); w=np.linspace(0,1,4)[None,:,None]; F=ro[:,None]+np.stack([np.cos(a2)*.35+W[0]*.8,np.sin(a2)*.35+W[1]*.8,np.full(m*f,.75)],1)[:,None]*ln[:,None,None]*w-np.array([0,0,1.])*ln[:,None,None]*.45*w**2; hair.curves('plumes',F,.00075*np.repeat(np.maximum(1,pr/6)*np.where(pr<2.6,.42,1.),f),mat('plume',(.62,.54,.42),(.78,.70,.58),(.66,.55,.42)),.4)
    def put(me,x,y,s,z=0.): o=common.link(bpy.data.objects.new(me.name,me)); o.location=(x,y,z); o.rotation_euler=(0,0,r.uniform(0,6.28)); o.scale=(s*r.uniform(.88,1.15),s*r.uniform(.88,1.15),s*r.uniform(.9,1.1))
    m1=leafmat(sun,cfg,cfg.get('dist',17)*veil); B=[bush(i).done('bush',m1) for i in range(4)]; bx,by,br=spots(bushes,8.,90.,.8); [put(B[i%4],a,b,r.uniform(.8,2.1)) for i,(a,b) in enumerate(zip(bx,by)) if low(a,b)>.75 and not clear(a,b)]
    m2=leafmat(sun,cfg,cfg.get('dist',17)*treehaze); T=[[k_(i).done('tree',m2) for i in range(2)] for k_ in KIND]; tx,ty,tr=spots(trees,nearest,240.,.75); pick=r.choice(5,trees,p=(.34,.18,.18,.16,.14)); [put(T[q][i%2],a,b,r.uniform(.85,1.45)) for i,(a,b,q) in enumerate(zip(tx,ty,pick))]
    # far groves and low hills close the plain
    G=Plant(7); 
    for i in range(150): A=mid+r.uniform(-half*1.2,half*1.2); RR_=r.uniform(260,330); G.leaves(np.array([cam[0]+RR_*math.cos(A),cam[1]+RR_*math.sin(A),r.uniform(1.5,4.)]),r.uniform(5,9),60,.55,(.035,.045,.018),(1.0,2.2))
    common.link(bpy.data.objects.new('groves',G.done('groves',m2))); a=np.linspace(mid-1.4,mid+1.4,200); V=[];F=[]
    for i,x_ in enumerate(a): h=16+7*math.sin(x_*5+1)+4*math.sin(x_*13+2)+1.6*math.sin(x_*31); V+=[(620*math.cos(x_),620*math.sin(x_),-2),(620*math.cos(x_),620*math.sin(x_),h)]
    F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(199)]; common.link(bpy.data.objects.new('hills',mesh('hills',V,F,m2,np.tile((.06,.055,.04),(len(V),1)))))
