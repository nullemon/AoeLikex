"""The great things of the field: the wall with its towers, the stone throwers, the ram, the guns. All forms are ours."""
from set8 import *
import field
def flat(me): me.shade_flat(); return me      # stones have edges
def tint(r,n): base=np.array([(.50,.35,.21),(.44,.30,.18),(.56,.42,.27),(.40,.27,.17),(.52,.38,.25)]); return base[r.integers(0,len(base),n)]*r.uniform(.80,1.18,(n,1))
def stonemat(A):
    N=NT(bpy.data.materials.new('greatwall')); P=N.add('ShaderNodeTexCoord').outputs[3]; c=N.attr('c').outputs[0]; n=N.noise(P,.8,7,.68); n2=N.noise(P,6.,6,.7); run=N.noise(N.scale(P,(.9,.9,.12)),.7,6,.66); c=N.mix(1,c,N.mix(N.rng(n,.3,.7),(.72,.70,.68),(1.14,1.12,1.06)),'MULTIPLY'); c=N.mix(N.rng(run,.50,.70,0,.60),c,(.085,.062,.045)); c=N.mix(N.rng(n2,.52,.74,0,.5),c,(.13,.09,.06)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9,'Specular IOR Level':.25,'Normal':N.bump(N.math('ADD',n,N.math('MULTIPLY',n2,.35)),.22,1.)})); A.veil([N.m]); return N.m
HI=12.; TH=3.4; COURSE=.75
def box(c,ax,ay,az,bev=.05):
    """a stone with blunt edges: middle, three half axes -> points, faces"""
    q=np.array([(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)],float); V=c+q[:,:1]*ax+q[:,1:2]*ay+q[:,2:]*az; return V,np.array([(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def joinup(L):
    n=0;V=[];F=[];C=[]
    for v,f,c in L: V.append(v); F.append(f+n); C.append(np.broadcast_to(c,(len(v),3))); n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def stones(a,b,h0,h1,r,front=True,skip=None):
    """the face of a wall from a to b in courses, each stone by itself; front: towards the camera. Returns [(points, faces, colour)], and for each stone middle and half axes"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); n=n*(1 if n[1]>0 else -1); out=[]; mid=[]; z=h0; row=0
    while z<h1-.05:
        u=-r.uniform(0,1.); ch=COURSE*r.uniform(.9,1.1); ch=min(ch,h1-z)
        while u<L:
            w=r.uniform(.9,1.9); u0,u1=max(u,0),min(u+w,L); u+=w
            if u1-u0<.12: continue
            if skip and skip((u0+u1)/2,z+ch/2): continue
            o=TH/2-.28+r.normal(0,.035); c=np.array([*(a+d*(u0+u1)/2+n*o),z+ch/2]); ax=np.r_[d*((u1-u0)/2-.018),0]; ay=np.r_[n*.42,0]; az=np.array([0,0,ch/2-.018]); out.append((*box(c,ax,ay,az),tint(r,1)[0])); mid.append((c,ax,ay,az))
        z+=ch; row+=1
    return out,mid,d,n,L
def crown(a,d,n,L,h,r,skip=None):
    out=[]; x=.2
    while x<L-.9:
        if not (skip and skip(x+.5,h)): c=np.array([*(a+d*(x+.5)+n*(TH/2-.35)),h+.75]); t=tint(r,1)[0]; V,F=box(c,np.r_[d*.42,0],np.r_[n*.3,0],np.array([0,0,.75])); out.append((V,F,t)); V2=np.r_[V[4:],[c+np.r_[d*-.28,1.3]],[c+np.r_[d*.28,1.3]]]; out.append((V2,np.array([(0,1,5,4),(2,4,5,3),(0,4,2,2),(1,3,5,5)]),t))
        x+=2.0
    return out
def tower(x,y,rad,h,r):
    out=[]; z=-1.
    while z<h:
        ch=.62*r.uniform(.90,1.10); R=rad*(1.13-.13*min(1,max(0,z)/h)**.7)+(.28 if h-2.4<z<h-1.2 else 0); m=int(2*np.pi*R/1.15); o=r.uniform(0,1)
        for i in range(m):
            g=(i+o)*2*np.pi/m; e=np.array([math.cos(g),math.sin(g)]); q=np.array([-e[1],e[0]]); out.append((*box(np.array([x+e[0]*(R-.35),y+e[1]*(R-.35),z+ch/2]),np.r_[q*(np.pi*R/m-.004),0],np.r_[e*(.36+r.normal(0,.004)),0],np.array([0,0,ch/2-.010])),tint(r,1)[0]))
        g=np.linspace(0,2*np.pi,49)[:-1]; k=R-.010; V=np.r_[np.c_[x+k*np.cos(g),y+k*np.sin(g),np.full(48,z)],np.c_[x+k*np.cos(g),y+k*np.sin(g),np.full(48,z+ch)]]; out.append((V,np.array([(i,(i+1)%48,48+(i+1)%48,48+i) for i in range(48)]),np.array([.30,.21,.13])))      # the mortar behind the stones
        z+=ch
    m=int(2*np.pi*rad/2.0)
    for i in range(m): g=i*2*np.pi/m; e=np.array([math.cos(g),math.sin(g)]); q=np.array([-e[1],e[0]]); out.append((*box(np.array([x+e[0]*(rad-.1),y+e[1]*(rad-.1),h+.8]),np.r_[q*.5,0],np.r_[e*.3,0],np.array([0,0,.9])),tint(r,1)[0]))
    a=np.linspace(0,2*np.pi,25)[:-1]; out.append((np.c_[x+(rad-.5)*np.cos(a),y+(rad-.5)*np.sin(a),np.full(24,h)],np.array([(0,i,i+1,i+2) for i in range(1,22,2)]+[(0,22,23,23)]),np.array([.3,.2,.12]))); return out
def breach(u,z): return None
GAP=(5.1,21.6)      # of the second piece of the wall: from, to (metres along it)
def wall(A,gap=False,mat=None):
    r=np.random.default_rng(12); m=mat or stonemat(A); P=np.array(WALL); S=[]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; cut=(lambda u,z: GAP[0]<u<GAP[1]) if gap and i==1 else None
        o,mid,d,n,L=stones(a,b,-1.,HI,r,skip=cut); S+=o; S+=crown(a,d,n,L,HI,r,cut)
        for u0,u1 in ((0,L),) if not cut else ((0,GAP[0]-.6),(GAP[1]+.8,L)): c=np.array([*(a+d*(u0+u1)/2-n*.25),HI/2-.5]); S.append((*box(c,np.r_[d*(u1-u0)/2,0],np.r_[n*(TH/2-.45),0],np.array([0,0,HI/2-.5])),np.array([.20,.14,.09])))      # the filling
        o2=[]
    for i,(x,y) in enumerate(P): S+=tower(x,y,(5.0,4.2,4.4,4.8,4.4,4.6)[i],(17,15,15,16.5,15,16)[i],r)
    q=np.linspace(0,1,40)[:,None]; back=np.array(WALL[0])*(1-q)+np.array([-62.,-322.])*q; o,_,d,n,L=stones(back[0],back[-1],-1.,HI,r); S+=o; S+=crown(back[0],d,n,L,HI,r)
    V,F,C=joinup(S); return common.link(bpy.data.objects.new('greatwall',flat(field.mesh('greatwall',V,F,[m],False,c=C))))
# ---- engines
def plainmat(A,name,c,rough_=.75,metal=0.,bump=.1,scale=9.):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]; n=N.noise(P,scale,6,.68); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(n,.3,.7),tuple(.62*q for q in c),tuple(1.25*q for q in c)),'Roughness':rough_,'Metallic':metal,'Normal':N.bump(n,bump,.6)})); A.veil([N.m]); return N.m
class Bits:
    def __init__(s): s.L={}
    def add(s,mat,V,F): s.L.setdefault(mat,[]).append((np.asarray(V,float),[tuple(q) for q in np.asarray(F).tolist()]))
    def beam(s,mat,a,b,w,h=None):
        a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); u/=np.linalg.norm(u); v=np.cross(d,u); s.add(mat,*box((a+b)/2,v*w/2,u*(h or w)/2,d*L/2))
    def rod(s,mat,c,r,seg=10):
        import opening_army as OA; s.add(mat,*OA.tube(np.asarray(c,float),r,seg))
    def wheel(s,c,r,w,wood,iron,spokes=10,solid=False):
        q=np.linspace(0,2*np.pi,33); c=np.asarray(c,float); ring=lambda R: np.c_[c[0]+R*np.cos(q),np.full(33,c[1]),c[2]+R*np.sin(q)]
        s.rod(wood,ring(r*.92),w*.5,8); s.rod(iron,ring(r*.985),w*.32,6); s.rod(wood,[c-[0,w*1.1,0],c-[0,w*.9,0],c+[0,w*.9,0],c+[0,w*1.1,0]],[r*.12,r*.19,r*.19,r*.12],12)
        for i in range(spokes): a=i*2*np.pi/spokes; s.beam(wood,c,c+[r*.9*math.cos(a),0,r*.9*math.sin(a)],w*.55)
    def build(s,name,mats):
        V=[];F=[];M=[];n=0
        for j,k in enumerate(s.L):
            for v,f in s.L[k]: V.append(v); F+=[tuple(dict.fromkeys(i+n for i in q)) for q in f]; M+=[j]*len(f); n+=len(v)
        ok=[i for i,q in enumerate(F) if len(q)>2]; me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],[F[i] for i in ok]); [me.materials.append(mats[k]) for k in s.L]; me.polygons.foreach_set('material_index',[M[i] for i in ok]); me.update(); return common.link(bpy.data.objects.new(name,me))
def mats(A): return dict(wood=plainmat(A,'teak',(.20,.115,.055)),dark=plainmat(A,'oldwood',(.11,.062,.032)),iron=plainmat(A,'ironwork',(.10,.10,.105),.45,.7),bronze=plainmat(A,'gunbronze',(.50,.27,.085),.30,.95,.05),rope=plainmat(A,'rope',(.42,.31,.17),.95),stone=plainmat(A,'shot',(.36,.31,.25),.95,0,.3),red=plainmat(A,'paint',(.36,.055,.030),.6))
def M4(x,y,z,turn): return Matrix.Translation((x,y,z))@Matrix.Rotation((turn-90)*D,4,'Z')
PIVOT=7.2; LONG=7.6; SHORT=2.6
class Thrower:
    """a stone thrower as high as a house: two trestles, a beam, a box full of stones, a sling. It looses at picture `when`"""
    def __init__(s,M,x,y,z,turn,when,far=100.):
        b=Bits(); s.when=when; s.T=(far-3.3)/36.; s.vz=(7.5-(PIVOT+LONG*.93+1.6)+4.9*s.T**2)/s.T
        for sd in (1,-1):
            y_=sd*1.35
            for a in (-3.3,3.3): b.beam('wood',(a,y_*1.35,.35),(0,y_*.82,PIVOT+.25),.36)
            b.beam('wood',(-4.3,y_*1.35,.35),(4.3,y_*1.35,.35),.42); b.beam('wood',(0,y_*1.35,.35),(0,y_*.82,PIVOT),.30); b.beam('dark',(-1.75,y_*1.1,PIVOT*.52),(1.75,y_*1.1,PIVOT*.52),.24); b.beam('dark',(-2.5,y_*1.22,PIVOT*.30),(2.5,y_*1.22,PIVOT*.30),.22); b.beam('dark',(0,y_*1.35,.4),(0,sd*3.4,.3),.26); b.beam('dark',(0,sd*3.3,.3),(0,y_*1.0,PIVOT*.55),.20)
            for a in (-3.6,3.6): b.wheel((a,sd*2.15,.72),.72,.2,'dark','iron',8)
            for q in (.30,.52): b.rod('rope',[(1.75*(2.5/1.75 if q==.3 else 1)*t,y_*1.14,PIVOT*q+.02) for t in (-1.,-.94)],.20,8)
        for a in (-3.9,0,3.9): b.beam('wood',(a,-2.3,.42),(a,2.3,.42),.34)
        b.rod('iron',[(0,-1.6,PIVOT),(0,1.6,PIVOT)],.17,12); s.root=b.build('thrower',M); s.root.matrix_world=M4(x,y,z,turn)
        b=Bits(); t=np.linspace(-SHORT,LONG,14); b.rod('wood',np.c_[-t,0*t,.06*np.sin(t*.4)],np.interp(t,[-SHORT,0,LONG],[.30,.30,.10]),10)
        for q in np.linspace(-SHORT+.3,LONG-.6,11): b.rod('rope',[(-q-.09,0,0),(-q+.09,0,0)],float(np.interp(q,[-SHORT,0,LONG],[.33,.33,.14])),10)
        s.arm=b.build('beam',M); s.arm.parent=s.root
        b=Bits(); b.beam('dark',(-1.15,0,-1.6),(1.15,0,-1.6),2.1,1.7); [b.beam('iron',(x_,-1.08,-2.5),(x_,-1.08,-.7),.16,.06) for x_ in (-.9,0,.9)]; [b.beam('iron',(x_,1.08,-2.5),(x_,1.08,-.7),.16,.06) for x_ in (-.9,0,.9)]; [b.beam('wood',(0,sd*.55,0),(0,sd*.55,-.8),.2) for sd in (1,-1)]; r=np.random.default_rng(5); [b.add('stone',(lambda q:q[0]*.42*r.uniform(.8,1.3)+[r.uniform(-.8,.8),r.uniform(-.7,.7),-.65])(earth.stone(300+i)),earth.stone(300+i)[1]) for i in range(16)]; s.box=b.build('weight',M); s.box.parent=s.root
        b=Bits(); V,F=earth.stone(77); b.add('stone',V*.62,F); s.ball=b.build('ball',M); s.M=M; s.sling=None
    def angle(s,k):
        """degrees of the long arm above the level, behind (-38) to before (+)"""
        t=(k-s.when)/24.
        if t<-.62: return -41.
        q=min(1,max(0,(t+.62)/.78)); a=-41+190*q**1.9 if q<1 else 149-0*t
        if t>.16: u=t-.16; a=149-52*(1-math.exp(-2.1*u)*math.cos(5.2*u))+52*(0)-0
        return a
    def to(s,k):
        a=s.angle(k); s.arm.matrix_local=Matrix.Translation((0,0,PIVOT))@Matrix.Rotation(-a*D if False else a*D,4,'Y')@Matrix.Identity(4)
        # the long arm lies along -X at rest; turning about Y by a>0 lifts it
        T=s.arm.matrix_local; tip=T@Vector((-LONG,0,0)); e=T@Vector((SHORT,0,0)); sw=Matrix.Rotation((8*math.sin((k-s.when)*.28)*math.exp(-max(0,k-s.when)/40.) if k>s.when-14 else 0)*D,4,'Y'); s.box.matrix_local=Matrix.Translation(e)@sw
        W=s.root.matrix_world; t=(k-s.when)/24.; v=Vector((36.,0,s.vz)) ; rel=Vector((3.3,0,PIVOT+LONG*.93+1.6))
        if t<-.62: p=Vector((tip.x+5.2,0,.95))
        elif t<0: q=(t+.62)/.62; d=(tip-Vector((0,0,PIVOT))).normalized(); ang=(1-q**1.5)*Vector((.9,0,-.45)).normalized()+q**1.5*d; p=tip+ang.normalized()*(5.2 if q<.3 else 5.2-1.6*(q-.3)/.7); 
        else: p=rel+v*t+Vector((0,0,-4.9*t*t))
        if -.62<=t<0 and t>-.10: w=(t+.10)/.10; p=p*(1-w)+rel*w
        s.ball.matrix_world=Matrix.Translation(W@p)@Matrix.Rotation(k*.25,4,'X'); s.ball.hide_render=(W@p).z<-1 or t>s.T
        if s.sling: bpy.data.objects.remove(s.sling)
        b=Bits(); end=p if t<0 else tip+Vector((math.sin(t*7)*1.8,0,-2.4-.8*math.cos(t*7))); [b.rod('rope',[tuple(tip+Vector((0,sd*.05,0))),tuple((tip+end)/2+Vector((0,sd*.18,-.12))),tuple(end+Vector((0,sd*.25,0)))],.045,5) for sd in (1,-1)]; s.sling=b.build('sling',s.M); s.sling.parent=s.root; s.sling.pass_index=1; s.sling.visible_camera=s.root.visible_camera
        return np.array(W@p)
class Gun:
    """a great bronze gun on a carriage with two high wheels; it leaps back when it fires"""
    def __init__(s,M,x,y,z,turn,when,el=5.,k=1.25):
        import opening_army as OA; s.when=when; s.turn=turn; s.p=(x,y,z); s.k=k; b=Bits()
        for sd in (1,-1): b.wheel((0,sd*.78,.74),.74,.16,'red','iron',12); b.beam('wood',(.85,sd*.36,.98),(-.7,sd*.34,.80),.17,.46); b.beam('wood',(-.7,sd*.34,.78),(-2.7,sd*.20,.22),.17,.34); [b.beam('iron',(x_,sd*.46,.70),(x_,sd*.46,1.2),.07,.03) for x_ in (-.4,.1,.6)]
        b.rod('iron',[(0,-.9,.74),(0,.9,.74)],.075,10); b.beam('wood',(-1.3,-.3,.62),(-1.3,.3,.62),.2); b.beam('wood',(-2.55,-.24,.25),(-2.55,.24,.25),.22)
        e=el*D; X=np.array([-1.22,-1.10,-1.05,-.95,-.9,-.3,-.25,-.18,.55,.60,.68,1.55,1.60,1.72,1.80,1.80,1.2]); R=np.array([.02,.11,.08,.22,.255,.235,.265,.225,.195,.225,.185,.150,.185,.215,.20,.095,.085]); b.rod('bronze',np.c_[X*math.cos(e),0*X,1.16+X*math.sin(e)],R,22); b.rod('bronze',[(0,-.48,1.14),(0,.48,1.14)],.085,10); [b.rod('bronze',[(x_-.16,0,1.16+.27),(x_-.05,0,1.16+.37),(x_+.05,0,1.16+.37),(x_+.16,0,1.16+.26)],.032,6) for x_ in (.05,)]
        s.o=b.build('gun',M); s.mouth=np.array([1.85*math.cos(e),0,1.16+1.85*math.sin(e)])*k
    def to(s,k):
        t=k-s.when; d=0. if t<0 else 1.5*(1-math.exp(-t/2.6))-.35*(1-math.exp(-max(0,t-14)/14.)); h=.10*math.exp(-t/3.)*math.sin(min(t*.9,3.14)) if t>=0 else 0; s.o.matrix_world=M4(s.p[0],s.p[1],s.p[2],s.turn)@Matrix.Translation((-d,0,h))@Matrix.Rotation(-h*.8,4,'Y')@Matrix.Scale(s.k,4); return np.array(M4(*s.p,s.turn)@Vector(s.mouth))
def ram(M,x,y,z,turn):
    """a shed on wheels with a roof of planks"""
    b=Bits()
    for sd in (1,-1):
        for a in (-2.6,0,2.6): b.beam('wood',(a,sd*1.3,.5),(a,sd*1.3,2.6),.22); b.wheel((a*.8,sd*1.6,.55),.55,.18,'dark','iron',8)
        b.beam('wood',(-3,sd*1.3,.55),(3,sd*1.3,.55),.28); b.beam('wood',(-3,sd*1.3,2.6),(3,sd*1.3,2.6),.22)
        for i in range(13): a=-3.1+i*.52; b.beam('dark',(a,sd*1.75,2.15),(a,0,3.9),.50,.09)
    b.beam('wood',(-3.3,0,3.92),(3.3,0,3.92),.2); b.rod('wood',[(-3,0,1.6),(3.6,0,1.6)],.24,12); b.rod('iron',[(3.5,0,1.6),(3.9,0,1.6),(4.15,0,1.6),(4.35,0,1.6)],[.27,.30,.20,.02],12); o=b.build('ram',M); o.matrix_world=M4(x,y,z,turn); return o
class Fall:
    """the stones of the breach, led by fall8.py"""
    def __init__(s,A):
        z=np.load(os.path.join(field.TMP,'fall8.npz')); s.M=z['M']; m=stonemat(A); F=box(np.zeros(3),*np.eye(3))[1]; s.o=[common.link(bpy.data.objects.new('stone',flat(field.mesh('stone',v,F,[m],False,c=np.tile(c,(8,1)))))) for v,c in zip(z['V'],z['C'])]
    def to(s,k):
        k=min(max(k,0),len(s.M)-1)
        for o,m in zip(s.o,s.M[k]): o.matrix_world=Matrix(m.tolist())
