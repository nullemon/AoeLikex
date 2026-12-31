"""The fort's wall of scenes 8, 9 and 10: big warm sandstone blocks in courses, a gap with a torn edge, fallen blocks, the earth in front of it."""
import base, bpy, math, numpy as np
from mathutils import Vector, Matrix
import common, world
from skin import NT
SAND=((.44,.265,.125),(.315,.170,.075),(.50,.335,.185),(.375,.220,.110))
def stone(name='sandstone',sun=None,cfg=None):
    """each block has a tint of its own (attribute 'tint'); chisel marks, pits, worn pale edges, dark streaks from the rain"""
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeAttribute',attribute_name='own').outputs[1]; G=N.add('ShaderNodeNewGeometry').outputs; tint=N.add('ShaderNodeAttribute',attribute_name='tint').outputs[2]
    a=N.noise(P,1.6,7,.62,.5); b=N.noise(P,9,7,.68); f=N.noise(P,70,5,.7); g=N.noise(N.scale(P,(1,1,5)),6,5,.6)
    c=N.ramp(tint,[(0,SAND[1]),(.35,SAND[3]),(.65,SAND[0]),(1,SAND[2])]); c=N.mix(N.rng(a,.35,.7,0,.75),c,N.mix(1,c,(1.28,1.20,1.10),'MULTIPLY')); c=N.mix(N.rng(b,.50,.72,0,.55),c,N.mix(1,c,(.62,.55,.50),'MULTIPLY')); c=N.mix(N.rng(f,.52,.74,0,.5),c,N.mix(1,c,(.60,.54,.50),'MULTIPLY')); c=N.mix(N.rng(g,.45,.7,0,.25),c,(.55,.40,.25))
    w=N.rng(G[7],.52,.60,0,.55); c=N.mix(w,c,N.mix(1,c,(1.40,1.34,1.26),'MULTIPLY'))
    pit=N.rng(N.noise(P,34,3,.5),.60,.72,0,1); h=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',b,1.),N.math('MULTIPLY',f,.35)),N.math('MULTIPLY',pit,.5)); ck=N.add('ShaderNodeTexVoronoi',{'Vector':N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':4,'Detail':5}).outputs[1],(.35,)*3)},operation='ADD').outputs[0],'Scale':1.7},feature='DISTANCE_TO_EDGE').outputs[0]; ck=N.math('MULTIPLY',N.rng(ck,0,.022,1,0,True),N.rng(N.noise(P,.9,3),.48,.60)); c=N.mix(ck,c,N.mix(1,c,(.22,.17,.13),'MULTIPLY')); h=N.math('SUBTRACT',h,N.math('MULTIPLY',ck,1.2)); n=N.bump(a,.05,.7); n=N.bump(h,.024,1.,n); n=N.bump(N.noise(P,260,3,.6),.0016,.7,n)
    s=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':n,'Specular IOR Level':.25}); N.out(world.haze(N,s,sun,cfg,cfg['dist']) if cfg else s); return N.m
def earth(sun=None,cfg=None):
    N=NT(bpy.data.materials.new('earth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.55,6,.6); b=N.noise(P,5,8,.68); f=N.noise(P,60,5,.7); c=N.mix(N.rng(a,.3,.7),(.33,.185,.085),(.45,.275,.135)); c=N.mix(N.rng(b,.42,.70,0,.6),c,(.24,.135,.065)); c=N.mix(N.rng(f,.5,.72,0,.5),c,(.54,.38,.22)); v=N.add('ShaderNodeTexVoronoi',{'Vector':P,'Scale':34}).outputs[0]; grit=N.rng(v,.05,.22,1,0); h=N.math('ADD',N.math('MULTIPLY',b,1.),N.math('ADD',N.math('MULTIPLY',f,.25),N.math('MULTIPLY',grit,.16))); n=N.bump(h,.045,.8); n=N.bump(N.noise(P,320,3,.6),.002,.7,n); s=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Normal':n,'Specular IOR Level':.2}); N.out(world.haze(N,s,sun,cfg,cfg['dist']) if cfg else s); return N.m
def noise3(P,seed,f,o=3):
    r=np.random.default_rng(seed); a=np.zeros(len(P))
    for i in range(o):
        for _ in range(4): k=r.normal(0,1,3); k/=np.linalg.norm(k); a+=np.sin(P@k*f*2**i*r.uniform(.7,1.4)+r.uniform(0,6.28)+1.3*np.sin(P@r.normal(0,1,3)*f*.7*2**i))/(4*1.7**i)
    return a
_c={}
def city(places,sun,cfg,seed=8):
    """the town inside: flat houses with dark windows and doors, small domes on pillars"""
    r=np.random.default_rng(seed); cols=[(.52,.36,.21),(.60,.48,.34),(.46,.25,.15),(.62,.55,.44),(.03,.022,.018)]; V=[];F=[];M=[]
    def box(c,s,m,a):
        k=len(V); ca,sa=math.cos(a),math.sin(a)
        for z in (0,1):
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)): X,Y=x*s[0]/2,y*s[1]/2; V.append((c[0]+X*ca-Y*sa,c[1]+X*sa+Y*ca,c[2]+z*s[2]))
        F.extend([(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7),(k+4,k+5,k+6,k+7)]); M.extend([m]*5)
    def dome(c,R,m):
        k=len(V); n=14; P=[(1.,0),(1.06,.18),(.98,.45),(.74,.78),(.40,1.02),(.12,1.18),(.03,1.45)]
        for q,z in P: V.extend((c[0]+R*q*math.cos(i*6.2832/n),c[1]+R*q*math.sin(i*6.2832/n),c[2]+R*z) for i in range(n))
        for j in range(len(P)-1): F.extend((k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i) for i in range(n)); M.extend([m]*n)
    for x,y,z in places:
        a=r.normal(.35,.12); w,d=r.uniform(4,8,2); h=r.choice([3.2,3.4,6.2,6.6,9.2],p=[.25,.25,.22,.18,.10]); m=int(r.integers(0,4)); box((x,y,z),(w,d,h),m,a); ca,sa=math.cos(a),math.sin(a); at=lambda X,Y:(x+X*ca-Y*sa,y+X*sa+Y*ca)
        for q in (-1,1): box((*at(0,q*(d/2-.12)),z+h),(w,.24,.55),m,a); box((*at(q*(w/2-.12),0),z+h),(.24,d,.55),m,a)
        for f in range(int(h//3)):
            for u in np.arange(-w/2+1,w/2-.6,1.7): box((*at(u,-d/2),z+f*3.1+1.1),(.62,.10,1.05),4,a)
            for u in np.arange(-d/2+1,d/2-.6,1.8): box((*at(-w/2,u),z+f*3.1+1.1),(.10,.62,1.05),4,a)
        if h>6 and r.random()<.5: box((*at(w*.2,d*.1),z+h),(w*.4,d*.4,2.4),int(r.integers(0,4)),a)
        if r.random()<.16:
            for qx in (-1,1):
                for qy in (-1,1): box((*at(qx*1.1,qy*1.1),z+h),(.28,.28,2.2),2,a)
            box((*at(0,0),z+h+2.2),(3.,3.,.3),2,a); dome((*at(0,0),z+h+2.5),1.3,3)
    me=bpy.data.meshes.new('city'); me.from_pydata(V,[],F)
    for i,c in enumerate(cols): N=NT(bpy.data.materials.new('house%d'%i)); P=N.add('ShaderNodeNewGeometry').outputs[0]; q=N.noise(P,.8,6,.65); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(q,.35,.7),tuple(x*.72 for x in c),c),'Roughness':.9}),sun,cfg,cfg['dist'])); me.materials.append(N.m)
    me.polygons.foreach_set('material_index',M); return common.link(bpy.data.objects.new('city',me))
def river(L,w,z,sun,cfg):
    """a river along the points L"""
    from scipy.interpolate import CubicSpline
    L=np.array(L,float); u=np.linspace(0,len(L)-1,160); P=CubicSpline(np.arange(len(L)),L)(u); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.c_[-T[:,1],T[:,0]]; wv=w*(1+.22*np.sin(u*3.1)+.1*np.sin(u*7+1)); V=np.concatenate([np.c_[P+S*wv[:,None],np.full(160,z)],np.c_[P-S*wv[:,None],np.full(160,z)]]); F=[(i,i+1,161+i,160+i) for i in range(159)]; me=bpy.data.meshes.new('river'); me.from_pydata(V.tolist(),[],F); N=NT(bpy.data.materials.new('water')); Q=N.add('ShaderNodeNewGeometry').outputs[0]; N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.045,.060,.050),'Roughness':.07,'IOR':1.33,'Normal':N.bump(N.noise(N.scale(Q,(1,2.5,1)),1.6,4,.6),.05,.35)}),sun,cfg,cfg['dist']*1.6)); me.materials.append(N.m); return common.link(bpy.data.objects.new('river',me))
def cube(n):
    """a cube cut fine, corners -.5 to .5"""
    if n not in _c:
        g=np.linspace(-.5,.5,n+1); V={};F=[]; key=lambda p: tuple(np.round(p,6))
        def vid(p): return V.setdefault(key(p),len(V))
        for ax in range(3):
            for s in (-.5,.5):
                u,w=(ax+1)%3,(ax+2)%3
                for i in range(n):
                    for j in range(n):
                        q=[]
                        for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)): p=[0,0,0]; p[ax]=s; p[u]=g[a]; p[w]=g[b]; q.append(vid(p))
                        F.append(q if s>0 else q[::-1])
        _c[n]=(np.array(list(V.keys())),np.array(F))
    return _c[n]
def block(size,seed,rough=1.,cuts=0,n=10,edge=.02,chips=.03):
    """a hewn block; cuts: broken faces; returns points and faces, middle in 0"""
    r=np.random.default_rng(seed); V,F=cube(n); s=np.asarray(size,float); X=V*s; m=edge*r.uniform(.7,1.6); c=np.clip(X,-s/2+m,s/2-m); d=X-c; l=np.linalg.norm(d,axis=1)[:,None]; X=c+d/np.maximum(l,1e-9)*np.minimum(l,m)      # round edges
    for i in range(cuts):
        k=r.normal(0,1,3); k/=np.linalg.norm(k); h=np.abs(k)@(s/2)*r.uniform(.42,.78); e=X@k-h+.05*s.min()*noise3(X,seed*7+i,5/s.min()); X=X-np.maximum(e,0)[:,None]*k
    q=noise3(X,seed+1,4.); q2=noise3(X,seed+2,16.); nn=X/np.maximum(np.linalg.norm(X/s,axis=1),1e-6)[:,None]/s; nn/=np.linalg.norm(nn,axis=1)[:,None]; X=X+nn*((q*.014+q2*.005)*rough)[:,None]
    corner=np.sort(np.abs(V),1)[:,1]>.44; X-=nn*(corner*np.clip(noise3(X,seed+3,9.)-.25,0,1)*chips*2.)[:,None]; return X,F
class Heap:
    """many blocks in one mesh"""
    def __init__(s): s.V=[];s.F=[];s.O=[];s.C=[];s.n=0
    def add(s,X,F,M=None,tint=.5,seed=0):
        s.O.append(X+np.random.default_rng(seed).uniform(-40,40,3)); s.C.append(np.full(len(X),tint)); s.V.append(X if M is None else X@np.asarray(M)[:3,:3].T+np.asarray(M)[:3,3]); s.F.append(F+s.n); s.n+=len(X)
    def make(s,name,mat):
        me=bpy.data.meshes.new(name); me.from_pydata(np.vstack(s.V).tolist(),[],np.vstack(s.F).tolist()); me.attributes.new('own','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.vstack(s.O).astype('f').ravel()); me.attributes.new('tint','FLOAT','POINT').data.foreach_set('value',np.concatenate(s.C).astype('f')); me.shade_smooth(); me.materials.append(mat); return common.link(bpy.data.objects.new(name,me))
def courses(u0,u1,z1,gap,seed=3,deep=1.1,z0=0.,first=0):
    """blocks of a wall that runs along u and stands on z0: [(u,z,length,height)]; gap(z) -> (from,to) is left open. Heights and lengths as in the wall film"""
    r=np.random.default_rng(seed); z=z0; O=[]
    while z<z1:
        h=r.choice([.34,.44,.50,.56,.62]); u=u0-r.uniform(0,.8)
        while u<u1:
            l=r.uniform(.55,1.45)*(.8+.5*h); a,b=gap(z+h/2); c=u+l/2
            if h>.45 and r.random()<.10: O+=[(u+l/4,z+h/4,l/2,h/2),(u+3*l/4,z+h/4,l/2,h/2),(u+l/3,z+3*h/4,2*l/3,h/2),(u+5*l/6,z+3*h/4,l/3,h/2)] if not (a<c<b) else []
            elif not (a<c<b): O.append((c,z+h/2,l,h))
            u+=l
        z+=h
    return O
def wall(M,u0,u1,z1,gap,mat,seed=3,deep=1.1,slits=(),n=9):
    """M: 4x4 of the wall: x along it, -y its near face, z up"""
    r=np.random.default_rng(seed+100); H=Heap()
    for i,(u,z,l,h) in enumerate(courses(u0,u1,z1,gap,seed,deep)):
        if any(abs(u-a)<l/2 and abs(z-b)<h/2+.45 for a,b in slits): continue
        torn=min(abs(u-e) for e in gap(z))<l*1.1; X,F=block((l-.012,deep*(r.uniform(.8,1.1) if torn else 1),h-.012),1000*seed+i,.62,int(torn),n,.011,.035); T=np.eye(4); a=r.normal(0,.004+.05*torn*0); T[:3,3]=[u,deep/2+r.normal(0,.007),z]; H.add(X,F,np.asarray(M)@T,r.random(),i)
    return H.make('wall',mat)
def fine_wall(a,b,z0,z1,mat,seed,name='farwall',deep=1.6,battle=True,patches=()):
    """a standing wall seen from farther off: long level courses, flat faces, thin joints; the weather is in the stone's colour, not in its shape"""
    r=np.random.default_rng(seed); a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; H=Heap(); rh=np.random.default_rng(17); R=np.array([[d[0],-d[1],0],[d[1],d[0],0],[0,0,1]]); z=z0; i=0
    def put(u,z,l,h,dp,off=0.,cut=.006):
        nonlocal i; i+=1; x,y,w=l/2,dp/2,h/2; c=cut; V=np.array([(sx*(x-c*(k!=0)),sy*(y-c*(k!=1)),sz*(w-c*(k!=2))) for sx in (-1,1) for sy in (-1,1) for sz in (-1,1) for k in range(3)]); ix=lambda p,q,t,k: ((p*2+q)*2+t)*3+k; F=[]
        for k in range(3):
            o=[j for j in range(3) if j!=k]
            for e in (0,1):
                q=[]
                for m,n in ((0,0),(1,0),(1,1),(0,1)): t=[0,0,0]; t[k]=e; t[o[0]]=m; t[o[1]]=n; q.append(ix(*t,k))
                F.append(q if (e==1)==(k!=1) else q[::-1])
        H.add((V+[u,off+r.normal(0,.006),0])@R.T+[a[0],a[1],z],np.array(F),None,float(np.clip(r.normal(.5,.24),0,1)),i+seed*1000)
    while z<z1-.1:
        h=float(rh.choice([.46,.50,.54])); u=0. if L<4 else -r.uniform(0,1.)
        while u<L-.02:
            l=r.uniform(.95,1.9); l=min(l,L-u) if L<4 or u+l>L else l; l=L-u if L<4 and L-u-l<.4 else l; 
            if any((abs(u+l/2-pu)/pw)**2+(abs(z+h/2-pz)/ph)**2<1 for pu,pz,pw,ph in patches):      # broken once and mended with smaller, paler stones
                w=u
                while w<u+l-.05: k=min(r.uniform(.28,.55),u+l-w); [put(w+k/2,z+h*(q+.5)/2,k-.016,h/2-.016,deep,r.normal(0,.02)) for q in (0,1)]; w+=k
            else: put(u+l/2,z+h/2,l-.010,h-.010,deep)
            u+=l
        z+=h
    if battle:
        put(L/2,z+.13,L,.26,deep+.16)
        for u in np.arange(.5,L,1.12): put(u,z+.26+.44,.74,.88,.5,-deep/2+.3,.03)
    o=H.make(name,mat); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); return z
def weather(m):
    """long dark runs of rain from the battlements, pale salt near the ground, soot and moss in places"""
    import wear; N=wear._nt(m); P=N.add('ShaderNodeNewGeometry').outputs[0]; run=N.noise(N.scale(P,(1.1,1.1,.07)),1.,6,.68); thin=N.noise(N.scale(P,(4.2,4.2,.16)),1.,5,.7); big=N.noise(P,.16,5,.65); z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]; hi=N.rng(z,-10.,-1.,.25,1.); a=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(run,.44,.58,0,.95,True),hi),N.rng(thin,.30,.52,.45,1)); b=N.rng(big,.46,.60,0,.70); low=N.math('MULTIPLY',N.rng(z,-10.6,-8.2,.55,0),N.rng(N.noise(P,.7,5,.65),.4,.6))
    wear.over(N,lambda c: N.mix(low,N.mix(b,N.mix(a,c,N.mix(1,c,(.30,.25,.21),'MULTIPLY')),N.mix(1,c,(.58,.48,.37),'MULTIPLY')),(.17,.16,.075)))
def ridges(z,sun,cfg,seed=5):
    """hills one behind the other, each with its own broken line, woods on the near ones"""
    r=np.random.default_rng(seed)
    for k,(d,h,c,st) in enumerate(((330,20,(.075,.085,.032),1.),(560,46,(.080,.080,.040),1.6),(950,95,(.075,.075,.050),2.4),(1600,190,(.07,.07,.06),4.),(2600,330,(.07,.07,.07),6.))):
        n=420; x=np.linspace(-1.5,1.5,n)*d; f=np.zeros(n); 
        for j in range(1,9): f+=np.abs(np.sin(x/d*2.1*1.75**j*.55+r.uniform(0,6.28)))*(-1)**j*.62**j+np.sin(x/d*1.7*1.8**j*.5+r.uniform(0,6.28))*.55**j
        f=(f-f.min())/np.ptp(f); f=np.clip(f+np.convolve(r.normal(0,.10,n+6),np.ones(7)/7,'valid')+r.normal(0,.008,n),0,1.1); top=z+h*(.18+.82*f)*(.75+.25*np.sin(x/d*1.3+k)); rows=[]
        for q in np.linspace(0,1,14): zz=z-2+(top-z+2)*q**.85+h*.07*np.sin(x/d*31+q*9+k)*np.sin(q*np.pi); rows.append(np.c_[x+h*.10*np.sin(x/d*17+q*5),d+h*1.6*q+0*x,zz])
        V=np.concatenate(rows); F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(13) for j in range(n-1)]; me=bpy.data.meshes.new('ridge'); me.from_pydata(V.tolist(),[],F); me.shade_smooth(); N=NT(bpy.data.materials.new('ridge')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.045/st,7,.7); b=N.noise(P,.22/st,5,.7); col=N.mix(N.rng(a,.40,.60),c,tuple(v*.38 for v in (c[0],c[1]*1.15,c[2]))); N.out(world.haze(N,N.add('ShaderNodeBsdfDiffuse',{'Color':N.mix(N.rng(b,.45,.65,0,.7),col,(.030,.042,.016)),'Normal':N.bump(a,6*st,1.)}),sun,cfg,cfg['dist'])); me.materials.append(N.m); common.link(bpy.data.objects.new('ridge',me))
def rubble(places,mat,name='rubble',seed=9,n=14):
    """[(x,y,size,(turn))]: fallen blocks; they rest a little in the ground"""
    r=np.random.default_rng(seed); H=Heap()
    for i,p in enumerate(places):
        x,y,s=p[:3]; z=p[3] if len(p)>3 else None; e=np.array([1.35,1.,.8])*s*r.uniform(.8,1.2,3); X,F=block(e,seed*991+i,1.2,int(r.integers(1,4)),n if s>.25 else 6,.004+.006*s,.10*s**.5); q=Matrix.Rotation(r.uniform(0,6.28),3,'Z')@Matrix.Rotation(r.normal(0,.42),3,'X')@Matrix.Rotation(r.normal(0,.42),3,'Y'); X2=X@np.array(q).T; T=np.eye(4); T[:3,:3]=np.array(q); T[:3,3]=[x,y,(z if z is not None else 0)-X2[:,2].min()-.10*s]; H.add(X,F,T,r.uniform(.2,1),i+77)
    return H.make(name,mat)
def pebbles(n,area,mat,free,seed=4,size=(.008,.05)):
    r=np.random.default_rng(seed); H=Heap(); i=0
    while i<n:
        x,y=r.uniform(area[0],area[1]),r.uniform(area[2],area[3]); i+=1
        s=size[0]+(size[1]-size[0])*r.random()**4
        if s>.02 and free(x,y): continue
        X,F=block(np.array([1.3,1,.7])*s*r.uniform(.7,1.3,3),seed*100+i,.12*s/.05,2,4,.25*s,0); q=np.array(Matrix.Rotation(r.uniform(0,6.28),3,'Z')); T=np.eye(4); T[:3,:3]=q; T[:3,3]=[x,y,s*.18]; H.add(X,F,T,r.uniform(.1,1),i)
    return H.make('pebbles',mat)
def land(sun,cfg,z,far=2500,y0=-60):
    """the field far below in the haze, with low hills at its edge"""
    N=NT(bpy.data.materials.new('field')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.035,6,.6); b=N.noise(P,.4,6,.7); c=N.mix(N.rng(a,.35,.65),(.115,.125,.036),(.065,.090,.024)); c=N.mix(N.rng(b,.5,.7,0,.6),c,(.20,.155,.060)); N.out(world.haze(N,N.add('ShaderNodeBsdfDiffuse',{'Color':c}),sun,cfg,cfg['dist']*2.6))
    x=np.linspace(-1,1,121); Y=np.array([y0,-20,0,20,50,110,240,480,800,1100,1400,far]); V=[]
    r=np.random.default_rng(5); k=[(r.uniform(2,14),r.uniform(0,6.28),r.uniform(.3,1)) for _ in range(9)]; h=sum(a*np.sin(x*f+p) for f,p,a in k)
    for y in Y:
        hi=np.interp(y,[480,800,1100,1400],[0,0,0,0]); V+=[(a*(120+1.5*abs(y)),y,z+max(0,hi*(.45+.22*q))) for a,q in zip(x,h)]
    n=121; F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(Y)-1) for j in range(n-1)]; me=bpy.data.meshes.new('field'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(N.m); return common.link(bpy.data.objects.new('field',me))
