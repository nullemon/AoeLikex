"""Scene 11 of "The Drum": 0:43 to 0:50. From the flag the camera draws back: the broken wall, the host going in, the great fort in clear morning light, the name.
    python scene11.py make                                   once, a minute: the young rider with his hand round the pole -> rider11.blend in HERO_TMP
    python scene11.py first last width samples folder [step]
Pictures 1020..1211 of the film (12 more before and after 1032..1199). File number = picture + 1000. Also needed: host.npz (host.py). PART=x0,x1,y0,y1 draws a part only; TITLE=0 leaves the name out.
The last chord falls on 44.0 s; from 44.3 s the sun runs along the letters."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import field
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import RectBivariateSpline
from scipy.special import betainc
import common, skin, ground as earth, fort
from skin import NT
from scene3 import wave
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x))); sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
TOPZ=9.; DEEP=3.; POLE=np.array([11.2,-1.0]); GAP=(3.6,5.0); HIGH=8.6; FORT=(-190.,-700.,-20.); AIR=dict(far=4200.,mist=.0019,high=4.5,foot=-4.,low=(.98,.72,.46),mid=(.40,.50,.66),top=(.030,.095,.32),glow=.9,disc=0,cloud=.8,start=8.,mistcol=(.97,.95,.92))
SUN=np.array([.86,.36,.225]); SUN/=np.linalg.norm(SUN)
RIDER11=lambda: os.path.join(common.TMP,'rider11.blend')
def make():
    """the young rider as in scene 2, standing, his right hand closed round the pole (ranks.py of the drummer's scene made the grip)"""
    import importlib.util; s=importlib.util.spec_from_file_location('men2',os.path.join(field.RIDER,'men.py')); m2=importlib.util.module_from_spec(s); s.loader.exec_module(m2)
    [sys.modules.pop(k,None) for k in ('men','hair','fabric','body','skin','mh','common','pose','gun')]; sys.path[:0]=[os.path.join(_h,'figure'),os.path.join(_h,'..','men','scripts')]
    import men, ranks, common as c2; men.MEN['rider']=m2.MEN['rider']; ranks.KIND.append(('rider',(.72,.69,.62),(.52,.235,.030),5)); c2.reset(); col=ranks.man(len(ranks.KIND)-1); bpy.data.libraries.write(RIDER11(),{col},fake_user=True,compress=True); print('written',RIDER11())
def camera(t):
    """one long move back from the flag, soon quick, then slower and slower until it rests"""
    g=float(betainc(1.6,3.2,min(1.,max(0.,(t-42.35)/7.5)))); d=4.6*(50/4.6)**g; flag=np.array([POLE[0]-1.9,POLE[1],TOPZ+HIGH-1.35]); q=max(0.,(d-4.6)/45.4); a=np.array([flag[0]-9.6*q**.85-.2,flag[1]+d,flag[2]+7.0*q**.9-.5*(1-q)]); p=math.radians(1.5*(1-q)-3.4*q**.5*(1)); w=math.radians(1.2*q); return a,np.array([-math.sin(w)*math.cos(p),-math.cos(w)*math.cos(p),math.sin(p)]),26.
# ---- stone
def stone(air,name):
    """weathered basalt and laterite with remains of old lime: c = the colour of each stone, w = what the rain has done (1 below the edge of the wall and at its foot)"""
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeNewGeometry').outputs[0]; c=N.attr('c').outputs[0]; z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]; n=N.noise(P,.9,8,.68,.6); n2=N.noise(P,7,7,.72); n3=N.noise(P,34,5,.7); big=N.noise(P,.16,5,.6); run=N.noise(N.scale(P,(1.1,1.1,.085)),1.,7,.66)
    q=N.mix(1,c,N.mix(N.rng(big,.35,.65),(.78,.80,.84),(1.18,1.06,.92)),'MULTIPLY'); q=N.mix(1,q,N.mix(N.rng(n2,.32,.68),(.62,.60,.58),(1.28,1.24,1.18)),'MULTIPLY')
    lime=N.math('MULTIPLY',N.rng(N.math('ADD',n,N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),.35)),.535,.600,0,1,True),N.rng(big,.42,.56,0,1,True)); q=N.mix(N.math('MULTIPLY',lime,.80),q,(.58,.49,.36))
    high=N.rng(z,TOPZ-5.5,TOPZ+.2,0,1,True); dark=N.math('MULTIPLY',N.rng(run,.45,.60,0,1,True),N.math('ADD',.22,N.math('MULTIPLY',high,.62))); q=N.mix(dark,q,(.040,.033,.026)); moss=N.math('MULTIPLY',N.rng(N.math('ADD',n,N.math('MULTIPLY',n2,.3)),.62,.76,0,1,True),N.math('ADD',.25,N.rng(z,.2,2.6,.6,0,True))); q=N.mix(moss,q,(.070,.078,.026)); q=N.mix(N.rng(n3,.60,.78,0,.6),q,(.045,.034,.025))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':q,'Roughness':.93,'Specular IOR Level':.2,'Normal':N.bump(N.math('ADD',N.math('MULTIPLY',n,1.2),N.math('ADD',N.math('MULTIPLY',n2,.75),N.math('MULTIPLY',n3,.22))),.16,1.)})); air.veil([N.m]); return N.m
def tint(r,n):
    """brown-grey basalt, some red laterite, some pale stones, no two alike"""
    k=r.random(n); c=np.where((k<.62)[:,None],(.285,.205,.135),np.where((k<.82)[:,None],(.315,.200,.122),(.36,.275,.185))); return c*np.clip(r.normal(1.,.14,(n,1)),.62,1.4)*r.normal(1,.035,(n,3))
def blocks(name,C,S,Rz,col,m,rng,cut=.045,rough=.03):
    """many squared stones in one mesh: C middles, S half sizes, Rz (n,3,3) turns or None; every edge is worn off"""
    s=np.array([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],float); n=len(C); V=[]
    for ax in range(3): e=np.ones(3); e[ax]=0; V.append(s[None]*(S[:,None]-np.minimum(cut*rng.uniform(.5,2.2,(n,8,1)),S.min(1)[:,None,None]*.45)*e))      # three points at each corner
    V=np.stack(V,2).reshape(n,24,3); V=V+np.repeat(rng.normal(0,rough,(n,8,3)),3,1)+rng.normal(0,rough*.25,V.shape); V=np.einsum('nij,nkj->nki',Rz,V) if Rz is not None else V; V=V+C[:,None]; ix=lambda x,y,z,a: ((x*2+y)*2+z)*3+a; F=[]
    f4=lambda q: F.append(q)
    for ax in range(3):
        u,v=[k for k in range(3) if k!=ax]
        for e in (0,1):
            q=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)): i=[0,0,0]; i[ax]=e; i[u]=a; i[v]=b; q.append(ix(*i,ax))
            f4(q if (e==1)==(ax!=1) else q[::-1])
    for ax in range(3):      # the worn edges along ax
        u,v=[k for k in range(3) if k!=ax]
        for a in (0,1):
            for b in (0,1):
                i=[0,0,0]; i[u]=a; i[v]=b; j=list(i); j[ax]=1; f4([ix(*i,u),ix(*i,v),ix(*j,v),ix(*j,u)])
    F4=np.array(F); K=np.arange(n)[:,None,None]*24; Q=(F4[None]+K).reshape(-1,4); T=[(ix(x,y,z,0),ix(x,y,z,1),ix(x,y,z,2),ix(x,y,z,2)) for x in (0,1) for y in (0,1) for z in (0,1)]; Q=np.r_[Q,(np.array(T)[None]+K).reshape(-1,4)]
    me=bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1,3).tolist(),[],[list(dict.fromkeys(q)) for q in Q.tolist()]); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); c=np.c_[np.repeat(col,24,0),np.ones(n*24)]; me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',c.astype('f').ravel()); return common.link(bpy.data.objects.new(name,me))
def gone(x,z,r=0.):
    """where the wall has fallen: a ragged funnel, wider above"""
    c=GAP[0]+.5*np.sin(z*1.1); w=GAP[1]*(.62+.50*(z/TOPZ)**1.4)+.55*np.sin(z*2.3+1)+.35*np.sin(z*5.1); return np.abs(x-c)<w+r
def courses(r,z,H):
    """heights of the rows: great stones below, all unequal, now and then a thin levelling row"""
    out=[]
    while z<H-.02:
        h=r.uniform(.20,.32) if r.random()<.16 else r.uniform(.50,.98)*(1.12 if z<3 else .92); h=h if H-z-h>.30 else H-z; out.append((z,h)); z+=h
    return out
def merlons(r,m):
    """eight battlement teeth, each worn in its own way, some broken off"""
    k=[(-.5,0),(-.5,.26),(-.5,.52),(-.485,.62),(-.43,.71),(-.33,.785),(-.215,.84),(-.12,.895),(-.05,.95),(0,1.)]; p0=np.array(k+[(-x,y) for x,y in k[-2::-1]]); out=[]; import bmesh
    for i in range(8):
        p=p0*[.96,1.27]+r.normal(0,.020,p0.shape)*(p0[:,1:]>.05); lost=[9,9,9,.80,9,.98,.62,9][i]; w=p[:,1]>lost; p[w,1]=lost+.13*np.sin(p[w,0]*7+i)+r.normal(0,.035,w.sum()); n=len(p); Z=np.linspace(-.25,.25,4); V=np.concatenate([np.c_[p[:,0]*(1-.03*abs(y)/.25)+r.normal(0,.010,n),np.full(n,y)+r.normal(0,.014,n),p[:,1]] for y in Z]); F=[list(range(n)),list(range(4*n-1,3*n-1,-1))]+[[a*n+q,a*n+(q+1)%n,(a+1)*n+(q+1)%n,(a+1)*n+q] for a in range(3) for q in range(n)]; me=bpy.data.meshes.new('merlon'); me.from_pydata(V.tolist(),[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.9],offset=.045,segments=2,affect='EDGES'); bm.to_mesh(me); bm.free(); c=tint(r,1)[0]*.35+np.array([.30,.215,.145])*.65; me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile(np.r_[c,1],len(me.vertices)).astype('f')); me.materials.append(m); out.append(me)
    return out
def edge(z,side,r=0.):
    """where the wall ends at the gap, at height z; side -1 or 1"""
    c=GAP[0]+.5*np.sin(z*1.1); return c+side*(GAP[1]*(.62+.50*(np.maximum(z,0)/TOPZ)**1.4)+.55*np.sin(z*2.3+1+side)+.45*np.sin(z*4.7+2*side)+r)
def wall(air):
    r=np.random.default_rng(6); a=stone(air,'wall'); C=[];S=[]
    for k,y in enumerate((-DEEP+.35,-.35)):
        for z,h in courses(np.random.default_rng(60+k),-.8,TOPZ):
            x=-75.+r.uniform(0,1); lo,hi=(edge(z+h/2,q,r.uniform(-.55,.75)) for q in (-1,1))
            while x<66:
                w=r.uniform(.45,.9) if h<.35 or r.random()<.25 else r.uniform(.85,1.95)
                if not lo<x+w/2<hi and r.random()>.006:
                    if r.random()<.10 and h>.55: g=h*r.uniform(.4,.6); C+=[(x+w/2,y,z+g/2),(x+w/2,y,z+g+(h-g)/2)]; S+=[(w/2-.012,.35,g/2-.010),(w/2-.012,.35,(h-g)/2-.010)]      # two thin stones in place of one
                    else: C.append((x+w/2,y,z+h/2)); S.append((w/2-.012,.35,h/2-.010))
                x+=w
    C,S=np.array(C),np.array(S); C[:,1]+=r.normal(0,.040,len(C)); blocks('wall',C,S,None,tint(r,len(C)),a,r,.055,.030)
    # the paving on top, broken towards the gap
    C=[];S=[]
    for y in np.arange(-DEEP+.95,-.5,.62):
        x=-75.
        while x<66:
            w=r.uniform(.6,1.4)
            if not gone(x+w/2,TOPZ,r.uniform(.2,1.3)): C.append((x+w/2,y+.02,TOPZ-.10+r.normal(0,.018))); S.append((w/2-.02,.30,.12))
            x+=w
    blocks('paving',np.array(C),np.array(S),None,tint(r,len(C)),a,r,.03,.022)
    # the core: lime, earth and rubble between the two faces; at the gap it lies open and bulges
    for q,x1 in ((-1,-75.),(1,66.)):
        u=np.linspace(-.6,TOPZ-.18,64); v=np.linspace(-DEEP+.45,-.45,22); U,W=np.meshgrid(u,v,indexing='ij'); X=edge(U,q)+q*(.35+.55*np.abs((W+DEEP/2)/1.0)**2)+.20*np.sin(U*5.3+W*3.1)+.13*np.sin(U*11+W*8.7+q)+r.normal(0,.05,U.shape); V=np.stack([X,W,U],-1).reshape(-1,3); m=field.mesh('core',V,field.quads(64,22),[a],c=np.tile((.33,.255,.175),(len(V),1))*r.uniform(.7,1.25,(len(V),1))); common.link(bpy.data.objects.new('core',m)); xe=np.sort([x1,GAP[0]+q*9.2]); bpy.ops.mesh.primitive_cube_add(size=1,location=(xe.mean(),-DEEP/2,TOPZ/2-.12),scale=(xe[1]-xe[0],DEEP-1.0,TOPZ-.16)); o=bpy.context.object; o.data.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile((.10,.075,.055,1),8).astype('f')); o.data.materials.append(a)
        n=620; z=r.uniform(-.2,TOPZ-.25,n); y=r.uniform(-DEEP+.35,-.35,n); s=np.clip(r.lognormal(-1.75,.42,n),.07,.42); x=edge(z,q)+q*(.32+.55*np.abs((y+DEEP/2))**2)+r.normal(0,.12,n); Q=np.array([np.array(Matrix.Rotation(t_,3,'Z')@Matrix.Rotation(b_,3,'X')) for t_,b_ in zip(r.uniform(0,6.28,n),r.normal(0,.5,n))]); blocks('fill',np.c_[x,y,z],np.c_[s*r.uniform(.9,1.6,n),s,s*r.uniform(.5,.9,n)],Q,tint(r,n)*.95,a,r,.03,.03)
    M=merlons(r,a)
    for x in np.arange(-74,65,1.16):
        if gone(x,TOPZ,.75) or abs(x-POLE[0])<1.7: continue
        d=abs(x-GAP[0]); pick=[0,1,2,4,7,0,3,5] if d>16 else [3,5,6,1,6,2]
        if r.random()<(.30 if d<12 else .035): continue
        o=common.link(bpy.data.objects.new('merlon',M[pick[int(r.integers(0,len(pick)))]])); o.location=(x+r.normal(0,.02),-.27,TOPZ-.03); o.rotation_euler=(r.normal(0,.022),r.normal(0,.014),r.normal(0,.03)+(math.pi if r.random()<.5 else 0)); o.scale=(1,1,r.uniform(.94,1.05))
    # round towers
    for cx,R,H in ((-31,6.0,12.6),(38,6.4,12.8)):
        C=[];S=[];Q=[]
        for z,h in courses(r,-.8,H):
            f=r.uniform(0,6.28); an=0.; rr=R+.10*max(0,(H-z))/2
            while an<2*math.pi-.05:
                w=min(r.uniform(.6,1.55)/rr,2*math.pi-an); b=f+an+w/2; C.append((cx+(rr-.05)*math.cos(b)+r.normal(0,.02),-1.2+(rr-.05)*math.sin(b)+r.normal(0,.02),z+h/2)); S.append((.33,w*rr/2-.010,h/2-.010)); Q.append([[math.cos(b),-math.sin(b),0],[math.sin(b),math.cos(b),0],[0,0,1]]); an+=w
        blocks('tower',np.array(C),np.array(S),np.array(Q),tint(r,len(C)),a,r,.055,.030); bpy.ops.mesh.primitive_cylinder_add(radius=R-.12,depth=H,vertices=64,location=(cx,-1.2,H/2-.1)); o=bpy.context.object; o.data.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile((.13,.10,.07,1),128).astype('f')); o.data.materials.append(a)
        for i in range(32):
            if r.random()<.05: continue
            an=i*2*math.pi/32; o=common.link(bpy.data.objects.new('merlon',M[[0,1,2,3,4,5,7][int(r.integers(0,7))]])); o.location=(cx+(R-.1)*math.cos(an),-1.2+(R-.1)*math.sin(an),H-.05); o.rotation_euler=(r.normal(0,.02),0,an+math.pi/2+r.normal(0,.03))
    # what fell: a slope of stones on both sides of the gap
    n=1700; u=r.normal(0,1,(n,2)); x=GAP[0]+u[:,0]*3.4; y=-1.5+u[:,1]*3.3; h=heap(x,y); s=np.clip(r.lognormal(-1.15,.50,n),.07,.72); s=np.where(np.abs(x-GAP[0]+.4)<1.9,np.minimum(s,.20),s); S=np.c_[s*r.uniform(.9,1.6,n),s*r.uniform(.7,1.1,n),s*r.uniform(.55,.85,n)]; ax=r.normal(0,1,(n,4)); ax[:,1:]*=.55; ax[:,0]=np.abs(ax[:,0])+.6; ax/=np.linalg.norm(ax,axis=1)[:,None]; th=r.uniform(0,6.28,n); Q=np.array([np.array((Matrix.Rotation(t_,3,'Z')@Quat(q)).to_3x3()) for q,t_ in zip(ax,th)]); blocks('rubble',np.c_[x,y,h-s*.30],S,Q,tint(r,n),a,r,.05,.035)
    # what grows in the joints: tufts, and small bushes hanging from the cracks
    L=field.leafmat(air); B=[]
    for i in range(3): v,f,c=field.treemesh(70+i); B.append(field.mesh('bush',v*[.8,.8,.55],f,[L],False,c=c*1.25))
    for x,z,s in [(-7.6,6.9,.17),(-14.2,5.2,.13),(-20.5,7.6,.20),(-3.6,8.2,.12),(13.6,6.1,.15),(18.8,7.7,.19),(24.5,4.6,.13),(28.5,8.0,.16),(10.4,4.1,.12)]+[(float(edge(z_,q_))+q_*.4,z_,.13) for z_,q_ in ((7.1,1),(5.2,-1),(3.3,1))]: o=common.link(bpy.data.objects.new('bush',B[int(r.integers(0,3))])); o.location=(x,-.12,z); o.rotation_euler=(r.uniform(-.9,-.5),r.normal(0,.2),r.uniform(0,.8)); o.scale=(s,s,s)
    return a
def Quat(q):
    from mathutils import Quaternion
    return Quaternion(q).to_matrix()
def heap(x,y): return 2.1*np.exp(-((np.asarray(x)-GAP[0])/4.4)**2-((np.asarray(y)+1.5)/3.6)**2)+.10*np.sin(np.asarray(x)*2.1)*np.cos(np.asarray(y)*1.7)*(np.exp(-((np.asarray(x)-GAP[0])/5)**2))
GR=None
def land(x,y): return GR.height(x,y)
HILL=None
def bare(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); return heap(x,y)+.5*wave(x,y,70,2)*sm(15,60,-y)*sm(560,300,-y)-5*sm(60,300,-y)+14*sm(1000,1900,-y)*(1+wave(x,y,300,4))+HILL.land(x,y)
STREAM=[(150,-72),(100,-62),(72,-49),(56,-42.5),(30,-41),(12,-38.5),(2,-37.5),(-8,-40),(-20,-41),(-38,-41.5),(-56,-70),(-90,-68),(-150,-84)]
def road(x,y):
    """trodden by the columns: the road through the gap, and narrow trails beside it"""
    x,y=np.asarray(x,float),np.asarray(y,float); f=np.maximum(0,-y); w=way(y); n=earth.noise(x,y,3.5,77)-.5; a=np.exp(-(np.abs(x-w+1.6*n)/(2.5+.012*f+4.*sm(215,280,f)))**2.6); b=.75*np.exp(-((x-w-9-.18*f-3*np.sin(f/23)+n)/.75)**2)*sm(8,20,f)+.75*np.exp(-((x-w+8+.22*f-2.5*np.sin(f/19+1)+n)/.7)**2)*sm(8,20,f); return np.clip(np.maximum(a,b),0,1)*sm(390,372,f)
def foot(x,y,k=.93):
    """outside the slope of the castle's hill?"""
    x,y=np.asarray(x,float),np.asarray(y,float); q=(np.c_[x.ravel(),y.ravel()]-HILL.at[:2])@HILL.R/HILL.k; r=np.hypot(q[:,0],q[:,1]); o=r>300; j=np.where(~o)[0]
    if len(j): o[j]=r[j]>k*HILL.ring(np.degrees(np.arctan2(q[j,1],q[j,0])))[4]
    return o.reshape(x.shape)
def open_(x,y): return (np.abs(x-1)<(54-y)*.76+4)&((y<-3.6)|((y>.35)&(y<24)))&foot(x,y)&(np.hypot(x-38,y+1.2)>6.8)&(np.hypot(x+31,y+1.2)>6.4)
def plants(air,t,H):
    from scipy.spatial import cKDTree
    q=cKDTree(np.array(H.spots) if H else np.array([[999.,999.]])); GR.feet=q; GR.mesh(air,(2,62),-.92,.92,near=135,nr=900,na=900); eye=(3.,14.); GR.grass(air,t,eye,open_,much=float(os.environ.get('GRASS',1))); GR.reeds(air,t); GR.stones(air,eye,open_); far=lambda x,y,g: q.query((x,y))[0]<.30*g+.8 or abs(x-float(way(y)))<4+.35*g or float(GR.bed(x,y))<1.25
    r=np.random.default_rng(23); grove=[(66,-52,7,3,dict(mango=2,neem=1),.95),(49,-38,5,3,dict(babul=2,date=1),.9),(-26,-38,6,4,dict(date=2,babul=1),1.),(-56,-52,9,4,dict(neem=2,palash=1),1.),(84,-90,14,6,dict(mango=3,neem=2,palash=1),1.),(-92,-112,12,4,dict(neem=2,palash=1),.85),(49,-108,9,4,dict(palash=1,babul=2),1.),(-44,-82,6,3,dict(palmyra=3),.95),(24,-146,8,3,dict(banyan=1,palmyra=1),.85),(104,-140,18,7,dict(mango=2,banyan=1,neem=2),1.05)]
    kinds=[dict(mango=4,neem=2),dict(neem=3,palash=1),dict(palmyra=4,date=1),dict(babul=4,scrub=2),dict(banyan=1,neem=2),dict(palash=2,babul=2),dict(mango=3,palmyra=1)]
    for _ in range(46): y=-r.uniform(140,640)**1.; x=r.uniform(-1,1)*(34+.74*-y); (math.hypot(x-FORT[0],y-FORT[1])>345) and grove.append((x,y,r.uniform(6,20)*(1+-y/500),int(r.integers(3,13)),kinds[int(r.integers(0,7))],r.uniform(.8,1.15)))
    for _ in range(64): y=-r.uniform(620,1650); x=r.uniform(-1,1)*(34+.72*-y); (math.hypot(x-FORT[0],y-FORT[1])>380) and grove.append((x,y,r.uniform(18,60),int(r.integers(5,15)),kinds[int(r.integers(0,4))],r.uniform(.9,1.3)))
    for _ in range(70): y=-22-560*r.random()**1.7; x=r.uniform(-1,1)*(38+.74*-y); (math.hypot(x-FORT[0],y-FORT[1])>320) and grove.append((x,y,r.uniform(2,7),int(r.integers(2,9)),dict(scrub=1),r.uniform(.7,1.4)))
    GR.trees(air,grove,avoid=far)
    # the wall: what has rooted at its foot, on it and in the gap
    P=[]
    for _ in range(330): x=r.uniform(-40,36); (not gone(x,TOPZ,.1)) and P.append((x,-.60 if r.random()<.6 else -DEEP+.45,TOPZ+.0))
    for q_ in (-1,1):
        for _ in range(70): z=r.uniform(.6,TOPZ-.1); P.append((float(edge(z,q_))+q_*r.uniform(-.1,.7),r.uniform(-2.4,-.3),z))
    top=np.array(P); GR.strip(air,t,top,('mid','gold','flower'),size=.72); n=900; x=r.uniform(-34,33,n); y=np.where(r.random(n)<.5,r.uniform(.35,2.2,n),r.uniform(-6.5,-DEEP-.3,n)); k=np.abs(x-GAP[0])>4.4; GR.strip(air,t,np.c_[x,y,GR.height(x,y)-.03][k],('tall','flower','gold','mid'),size=1.,seed=9)
def way(y):
    """the road from the gap over the plain; far out it bends to the foot of the castle's own road, which climbs to the gate"""
    f=np.maximum(0,-np.asarray(y,float)); return GAP[0]-.16*np.maximum(0,f-25)+9*np.sin(f/75.)*sm(20,90,f)-190*sm(205,372,f)**1.25
_Y=np.linspace(60,-372,4000); _S=np.r_[0,np.cumsum(np.hypot(np.diff(way(_Y)),np.diff(_Y)))]
def ahead(y,m): return np.interp(np.interp(-np.asarray(y,float),-_Y,_S)+m,_S,_Y)      # m metres farther along the road
CASTLE=np.array([-222.,-585.])
COLUMNS=[(-64,-92,9,44),(-101,-126,11,58),(-31,-108,8,40),(36,-98,10,44),(72,-116,11,52),(112,-158,11,62),(24,-164,9,60),(60,-190,11,72),(-70,-178,10,66),(-131,-196,11,70),(-12,-214,9,50),(104,-244,12,84),(44,-268,11,70),(150,-226,11,60),(-172,-236,11,60)]      # middle, width, length: they march towards the castle
def host(air,t):
    H=field.Host(air,t); r=np.random.default_rng(17); k=t*24; n=0; busy=[]
    free=lambda x,y,d: all((x-a)**2+(y-b)**2>(d+c)**2 for a,b,c in busy)
    # those who go in: a loose stream over the fallen stones and up the road; each has his own pace, feet do not slide (1.28 m in 24 pictures)
    lanes=[]
    for i in range(760):
        y0=r.uniform(-330,46) if i>=420 else r.uniform(-250,46); off=r.normal(0,1.9 if y0<15 else 4.)*(1+min(1.5,max(0,-y0-20)/60)); lanes.append((y0,off,int(r.integers(0,7)),4*int(r.integers(0,6)),r.uniform(.95,1.06)))
    kept=[]
    for y0,off,q,ph,s in lanes:
        if any(abs(y0-a)<1.25 and abs(off-b)<.75 for a,b in kept): continue
        kept.append((y0,off)); v=1.28*s/24; y=float(ahead(y0,v*(k-1020))); narrow=1-.55*math.exp(-((y+1.5)/9)**2); X=lambda y_: float(way(y_))+off*(1-.55*math.exp(-((y_+1.5)/9)**2)); x=X(y); yaw=math.degrees(math.atan2(X(y-.6)-x,.6)); H.put('walk%d'%q,(int(k)+ph)%24,x,y,float(land(x,y))+.10*math.exp(-((y+1.5)/4)**2)-.015,yaw,s); n+=1
    # waiting and gathered: outside before the wall, inside on both sides of the road
    big=[(-17,-34,-35),(23,-46,25),(-34,-78,-20),(41,-96,15),(-6,-150,-30),(30,-170,10),(-70,-140,-40),(18,17,20)]
    for i,(x,y,w) in enumerate(big): x=x if abs(x-float(way(y)))>7 else x+12; H.put('bull%d'%(i%2),int(k)%240+37*(i%4),x,y,float(land(x,y))-.03,w,(1.,1.08,.95)[i%3]); busy.append((x,y,3.))
    for x0,x1,a,b in ((-40,-20,18,30),(30,46,44,60),(-56,-34,92,108),(48,78,70,86),(20,44,120,134),(-30,-8,-22,-13),(14,34,186,204),(-110,-80,170,190)):
        for x,y in field.crowd(r,x0,x1,a,b,(2.0,3.2),3.5,.5,.12):
            if abs(x-float(way(-y)))>6 and free(x,-y,1.4): q=int(r.integers(0,6)); H.put('horse%d'%q,int(k)%240+11*q+66*int(r.integers(0,2)),x,-y,float(land(x,-y))-.02,r.normal(0,14),r.uniform(.95,1.05)); busy.append((x,-y,1.4)); n+=1
    for x0,x1,a,b in ((-20,-7,8,24),(13,32,10,24),(12,30,54,72),(-34,-12,48,66),(36,62,22,40),(-70,-44,40,62),(-8,-2,-40,-6),(13,40,-30,-7),(-60,-40,-20,-5)):
        for x,y in field.crowd(r,x0,x1,a,b,(.85,1.75),1.55,.38,.15):
            if abs(x-float(way(-y)))>4.2+.02*y and free(x,-y,.7) and not (-4.3<-y<1.2): H.put('foot%d'%r.integers(0,12),0,x,-y,float(land(x,-y))-.02,r.normal(0,20)+(r.uniform(-150,150) if r.random()<.12 else 0),r.uniform(.95,1.05),(.012*math.sin(t*1.3+x*1.7),.010*math.sin(t*1.1+y*2.3))); n+=1
    for cx,cy,wide,long in COLUMNS:      # far companies on the march, in long loose columns; every man takes his own steps
        d=CASTLE-(cx,cy); d/=np.linalg.norm(d); q_=np.array([-d[1],d[0]]); yaw=math.degrees(math.atan2(d[0],-d[1])); go=1.28*(k-1020)/24
        for u,v in field.crowd(r,-wide/2,wide/2,-long/2,long/2,(1.05,1.9),1.75,.30,.12):
            sz=r.uniform(.96,1.05); bend=2.2*math.sin(v/13+cx); p=np.array([cx,cy])+q_*(u+bend)+d*(v+go*sz); w_=int(r.integers(0,7)); ph=4*int(r.integers(0,6)); p0=np.array([cx,cy])+q_*(u+bend)+d*(v+5)
            if abs(p0[0]-float(way(p0[1])))<5.5+.01*-p0[1] or not free(p0[0],p0[1],1.) or float(GR.bed(*p0))<1.1: continue
            H.put('walk%d'%w_,(int(k)+ph)%24,p[0],p[1],float(land(*p))-.015,yaw+r.normal(0,4),sz); H.spots.append(tuple(p0)); n+=1
    for x in list(r.uniform(-24,-3,12))+list(r.uniform(-60,-38,6))+list(r.uniform(16,32,7)):       # on the wall
        if not gone(x,TOPZ,1.2): H.put('foot%d'%r.integers(0,12),0,x,-1.3+r.uniform(-.7,.3),TOPZ,r.uniform(-50,50),r.uniform(.96,1.04))
    print('figures',n,'shapes',len(H.have)); return H
# ---- the flag
def aside(t,U,W):
    """pictures 1157 to 1179: the tail that has folded over stays before the cloth and no longer sinks through it (offsets in flag11.npz, zero at both ends)"""
    z=np.load(os.path.join(_h,'flag11.npz')); g=t*24-z['p'][0]
    if not 0<g<len(z['p'])-1: return 0.
    i=int(g); D=(z['d'][i]*(i+1-g)+z['d'][i+1]*(g-i))/10000.; return np.stack([RectBivariateSpline(np.linspace(0,1,D.shape[0]),np.linspace(0,1,D.shape[1]),D[...,c],kx=1,ky=1,s=0)(U,W) for c in range(3)],-1)
def flag(air,t):
    """a plain flag, deep red with a gold edge, no sign on it; its movement is the real cloth of tools/film/startflags.npz"""
    z=np.load(os.path.join(field._r,'tools','film','startflags.npz'))['chauhan_q']; f=(t*24*.92+300)%959; i=int(f); g=f-i; q=(z[i]*(1-g)+z[i+1]*g).reshape(31,19,3)/8192.; q[...,2]+=960/8192.; q=q*1.55; u,v=np.linspace(0,1,31),np.linspace(0,1,19); U,W=np.linspace(0,1,181),np.linspace(0,1,109); Q=np.stack([RectBivariateSpline(u,v,q[...,c],s=0)(U,W) for c in range(3)],-1)
    P=np.stack([POLE[0]-.045-Q[...,0],POLE[1]-Q[...,1],TOPZ+HIGH-.12+Q[...,2]],-1)
    # fastened: the edge lies on the pole from top to bottom, and the pull runs out into the cloth
    top,low=TOPZ+HIGH-.16,TOPZ+HIGH-.16-float(np.linalg.norm(np.diff(P[0],axis=0),axis=-1).sum())*.985; L=np.stack([np.full(109,POLE[0]-.030),np.full(109,POLE[1]),top+(low-top)*W],-1); P=P+(L-P[0])[None]*((1-sm(0,.34,U))[:,None,None]); P=P+aside(t,U,W); d=np.linalg.norm(np.diff(P,axis=0),axis=-1); a=np.r_[np.zeros((1,109)),np.cumsum(d,0)]; b=np.c_[np.zeros(181),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)]; edge=np.minimum(np.minimum(b,b[:,-1:]-b),a[-1:]-a)
    N=NT(bpy.data.materials.new('flag')); uv=N.attr('uv').outputs[1]; e=N.attr('edge').outputs['Fac']; s=N.add('ShaderNodeSeparateXYZ',{0:uv}).outputs; wv=N.add('ShaderNodeTexWave',{'Vector':uv,'Scale':210.},bands_direction='X').outputs[1]; wv2=N.add('ShaderNodeTexWave',{'Vector':uv,'Scale':210.},bands_direction='Y').outputs[1]; n=N.noise(uv,3.,5,.6); band=N.math('MULTIPLY',N.math('GREATER_THAN',e,.045),N.math('LESS_THAN',e,.135)); thin=N.math('MULTIPLY',N.math('GREATER_THAN',e,.165),N.math('LESS_THAN',e,.180)); c=N.mix(N.rng(n,.3,.7),(.34,.022,.016),(.44,.034,.022)); c=N.mix(N.math('MAXIMUM',band,thin),c,(.60,.33,.075)); c=N.mix(.12,c,N.mix(1,c,wv,'MULTIPLY')); sh=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.62,'Sheen Weight':.35,'Normal':N.bump(N.math('ADD',N.math('MULTIPLY',wv,.5),N.math('ADD',N.math('MULTIPLY',wv2,.5),N.math('MULTIPLY',n,3.))),.0012,.5)}); N.out(N.add('ShaderNodeMixShader',{0:.42,1:sh,2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.5,1.3,1.1),'MULTIPLY')})})); air.veil([N.m])
    me=field.mesh('flag',P.reshape(-1,3),field.quads(181,109),[N.m],edge=edge.ravel()); me.attributes.new('uv','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([a,b,0*a],-1).astype('f').ravel()); o=common.link(bpy.data.objects.new('flag',me)); s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=.004
    # the sleeve: the cloth goes round the pole and is sewn behind it; drawn together at the ties
    ns,nk=140,28; zz=np.linspace(top+.035,low-.035,ns); an=np.arange(nk+1)*2*np.pi/nk; ties=np.linspace(top-.05,low+.05,5); near=np.exp(-((zz[:,None]-ties[None])/.055)**2).max(1); rr=(.060-.016*near)[:,None]+.0045*np.sin(an*5+zz[:,None]*9)*(1-near)[:,None]+.003*np.sin(zz[:,None]*41+an*2); SV=np.stack([POLE[0]+rr*np.cos(an),POLE[1]+rr*np.sin(an),np.broadcast_to(zz[:,None],rr.shape)],-1); sv=field.mesh('sleeve',SV.reshape(-1,3),field.quads(ns,nk+1),[N.m],edge=np.full(ns*(nk+1),.40)); sv.attributes.new('uv','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([np.broadcast_to(an*.06,rr.shape),np.broadcast_to(-zz[:,None],rr.shape),0*rr],-1).astype('f').ravel()); common.link(bpy.data.objects.new('sleeve',sv))
    import gun; w=gun.wood(); br=gun.brass('polebrass',True); ring=lambda z_,r_,k=20: np.c_[POLE[0]+r_*np.cos(np.arange(k)*2*np.pi/k),POLE[1]+r_*np.sin(np.arange(k)*2*np.pi/k),np.full(k,z_)]; gun.loft('pole',[ring(TOPZ-.3,.036),ring(TOPZ+4,.034),ring(TOPZ+HIGH,.026)],w); gun.loft('knob',[ring(TOPZ+HIGH+z_,r_) for z_,r_ in ((-.05,.030),(0,.045),(.03,.075),(.08,.095),(.14,.085),(.19,.045),(.22,.030),(.25,.045),(.30,.036),(.42,.002))],br)
    for p in ties: gun.loft('tie',[ring(p-.032,.044),ring(p-.026,.056),ring(p-.010,.060),ring(p+.010,.060),ring(p+.026,.056),ring(p+.032,.044)],br)
    air.veil([w,br]); 
    # his footing: stones wedged round the pole
    r=np.random.default_rng(3); C=np.array([(POLE[0]+.34*math.cos(q_),POLE[1]+.30*math.sin(q_),TOPZ+.10) for q_ in (.4,1.6,2.9,4.1,5.4)]); 
    return C
def rider(air,t):
    with bpy.data.libraries.load(RIDER11()) as (a,b): b.collections=[x for x in a.collections if x.startswith('man')]
    c=b.collections[0]; g=c['grip'][:]; yaw=math.radians(152); M=Matrix.Translation((POLE[0],POLE[1],TOPZ+.0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(.006*math.sin(t*1.7),4,'X')@Matrix.Translation((-g[0],-g[1],0)); o=common.link(bpy.data.objects.new('rider',None)); o.instance_type='COLLECTION'; o.instance_collection=c; o.matrix_world=M; return c
def title(a,d,ln,t):
    """the letters stand before the camera, metal, lit by the same morning; they come out of the light one after the other"""
    if os.environ.get('TITLE')=='0' or t<44.2: return
    z=np.load(os.path.join(_h,'title_letters.npz')); f=Vector(d).normalized(); rt=f.cross(Vector((0,0,1))).normalized(); up=rt.cross(f); D=3.0; px=36/ln*D        # px: width of the picture at that depth
    B=Matrix((rt,up,-f)).transposed().to_4x4(); wide=dict(name=.72,by=.30); at=dict(name=.200,by=.143)
    lamp=bpy.data.collections.new('letters')
    for k in ('name','by'):
        V=z[k+'_v']/8000.; F=z[k+'_f']; w=np.ptp(V[:,0]); s=wide[k]*px/w; h=V[:,2]*(1.25 if k=='name' else .30); x=V[:,0]/w+.5
        P=np.c_[V[:,0],V[:,1]-.5,h]; m=len(V); Q=np.c_[F,F[:,2]]; Q=[list(dict.fromkeys(q)) for q in Q.tolist()]
        N=NT(bpy.data.materials.new('letter_'+k)); X=N.attr('x').outputs['Fac']; o_=N.add('ShaderNodeTexCoord').outputs[3]; nz=N.noise(o_,2.2,6,.65); nf=N.noise(o_,26,5,.7); g0=(t-(44.3 if k=='name' else 45.5))/(1.5 if k=='name' else 1.0); on=N.math('SUBTRACT',N.math('MULTIPLY',g0*1.35,1.),N.math('ADD',X,N.math('MULTIPLY',nz,.10))); show=N.rng(on,-.06,.16,0,1,True); flash=N.math('MULTIPLY',N.rng(on,-.04,.05,0,1,True),N.rng(on,.05,.42,1,0,True))
        c=N.mix(N.rng(nz,.35,.70,0,.30),(.92,.60,.18),(.74,.42,.10)) if k=='name' else (.95,.66,.31); b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':1. if k=='name' else .55,'Roughness':N.rng(nz,.3,.7,.27,.34) if k=='name' else .45,'Emission Color':(1.,.60,.20),'Emission Strength':N.math('ADD',.05 if k=='name' else .12,N.math('MULTIPLY',flash,1.5))}); N.out(N.add('ShaderNodeMixShader',{0:show,1:N.add('ShaderNodeBsdfTransparent'),2:b}))
        me=bpy.data.meshes.new(k); me.from_pydata(P.tolist(),[],Q); me.materials.append(N.m); me.attributes.new('x','FLOAT','POINT').data.foreach_set('value',x.astype('f')); me.shade_smooth(); nn=z[k+'_n']/30000.; nn=nn*[1,1,1/(1.25 if k=='name' else .30)]; nn[:,2]=np.maximum(nn[:,2],.62*np.hypot(nn[:,0],nn[:,1])/.785); nn/=np.linalg.norm(nn,axis=1)[:,None]; vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); ls=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_start',ls); fl=np.empty(len(me.polygons)*3,'f'); me.polygons.foreach_get('normal',fl); lt=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt); L=np.repeat(fl.reshape(-1,3),lt,0); front=np.repeat(np.arange(len(lt))<len(F),lt); L[front]=nn[vi[front]]; me.normals_split_custom_set(L.tolist()); o=common.link(bpy.data.objects.new(k,me)); o.matrix_world=Matrix.Translation(Vector(a)+f*D+up*(at[k]*px))@B@Matrix.Scale(s,4); lamp.objects.link(o); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
        # a dark edge behind each letter, so that the name reads before a bright sky
        PV=z[k+'_p']/8000.; K=NT(bpy.data.materials.new('edge_'+k)); K.out(K.add('ShaderNodeMixShader',{0:N_show(K,g0),1:K.add('ShaderNodeBsdfTransparent'),2:K.add('ShaderNodeEmission',{0:(.022,.010,.006,1),1:1.})})); pm=field.mesh('edge',np.c_[PV[:,0],PV[:,1]-.5,0*PV[:,0]-.012],z[k+'_t'],[K.m],False,x=PV[:,0]/w+.5); q=common.link(bpy.data.objects.new('edge',pm)); q.matrix_world=o.matrix_world.copy(); q.visible_shadow=q.visible_diffuse=q.visible_glossy=False; lamp.objects.link(q)
    def light(e,c,off,size): l=common.light('AREA',e,c,tuple(Vector(a)+f*D+rt*off[0]+up*off[1]-f*off[2]),tuple(Vector(a)+f*D+up*.5),size); l.light_linking.receiver_collection=lamp; return l
    light(78,(1,.86,.62),(-2.6,1.6,1.4),.6); light(26,(1,.93,.82),(1.2,2.6,2.2),1.8); light(11,(1.,.66,.34),(2.8,-.4,1.0),1.6)
def N_show(K,g0):
    X=K.attr('x').outputs['Fac']; nz=K.noise(K.add('ShaderNodeTexCoord').outputs[3],2.2,6,.65); return K.rng(K.math('SUBTRACT',g0*1.35,K.math('ADD',X,K.math('MULTIPLY',nz,.10))),-.06,.16,0,1,True)
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); a,d,ln=camera(t); air=field.Air(SUN,**AIR); air.t=t; part=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None; has=lambda k: part is None or k in part
    if has('rider'): rider(air,t); air.veil(list(bpy.data.materials))
    air.world(); flag(air,t)
    if has('wall'): wall(air)
    p=np.array([POLE[0],POLE[1],TOPZ+1.15]); l=common.light('AREA',210,(1,.84,.62),tuple(p+[2.2,3.4,1.9]),tuple(p),.7); l.data.spread=math.radians(38); l.visible_glossy=False      # a little more morning on him alone
    global GR,HILL; HILL=HILL or fort.Fort(FORT,200.,1.15,-5.); GR=earth.Ground(bare,seed=3,path=road,stream=STREAM); HILL.build(air,t); HILL.ranges(air); H=host(air,t) if has('host') else None; plants(air,t,H)
    field.wisps(air,[(-20,-260,-4.5,460,9,.30),(150,-400,-5,420,12,.34),(-60,-900,-2,1500,45,.60)],t); earth.rays(air,SUN,[(0,-95,-6,260,46),(10,-190,-8,460,80),(60,-360,-10,560,130)],t,.13); field.wisps(air,[(-40,-690,-5.5,1300,17,.62),(160,-1050,-6,1900,30,.70)],t,7); fort.birds(air,t-43,(66,-262,47),(-9.4,-2.2,.25))
    common.light('SUN',8.6,(1,.70,.40),tuple(SUN*50),(0,0,0),math.radians(.6)); title(a,d,ln,t)
    dist=np.linalg.norm(a-np.array([POLE[0]-1.5,POLE[1],TOPZ+HIGH-1.3])); D=3.0; focus=a+d*max(3.,dist); field.finish(a,a+d*10,ln,11. if t<44.2 else 0,focus,w,spp,out,seed,float(os.environ.get('EXPO',.05)),'AgX - High Contrast',clamp=12.)
if __name__=='__main__': make() if sys.argv[1:]==['make'] else field.film(draw)
