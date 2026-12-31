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
    pit=N.rng(N.noise(P,34,3,.5),.60,.72,0,1); h=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',b,1.),N.math('MULTIPLY',f,.35)),N.math('MULTIPLY',pit,.5)); n=N.bump(a,.05,.5); n=N.bump(h,.016,.9,n); n=N.bump(N.noise(P,260,3,.6),.0016,.7,n)
    s=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':n,'Specular IOR Level':.25}); N.out(world.haze(N,s,sun,cfg,cfg['dist']) if cfg else s); return N.m
def earth(sun=None,cfg=None):
    N=NT(bpy.data.materials.new('earth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.55,6,.6); b=N.noise(P,5,8,.68); f=N.noise(P,60,5,.7); c=N.mix(N.rng(a,.3,.7),(.33,.185,.085),(.45,.275,.135)); c=N.mix(N.rng(b,.42,.70,0,.6),c,(.24,.135,.065)); c=N.mix(N.rng(f,.5,.72,0,.5),c,(.54,.38,.22)); v=N.add('ShaderNodeTexVoronoi',{'Vector':P,'Scale':34}).outputs[0]; grit=N.rng(v,.05,.22,1,0); h=N.math('ADD',N.math('MULTIPLY',b,1.),N.math('ADD',N.math('MULTIPLY',f,.25),N.math('MULTIPLY',grit,.16))); n=N.bump(h,.045,.8); n=N.bump(N.noise(P,320,3,.6),.002,.7,n); s=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Normal':n,'Specular IOR Level':.2}); N.out(world.haze(N,s,sun,cfg,cfg['dist']) if cfg else s); return N.m
def noise3(P,seed,f,o=3):
    r=np.random.default_rng(seed); a=np.zeros(len(P))
    for i in range(o):
        for _ in range(4): k=r.normal(0,1,3); k/=np.linalg.norm(k); a+=np.sin(P@k*f*2**i*r.uniform(.7,1.4)+r.uniform(0,6.28)+1.3*np.sin(P@r.normal(0,1,3)*f*.7*2**i))/(4*1.7**i)
    return a
_c={}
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
def wall(M,u0,u1,z1,gap,mat,seed=3,deep=1.1,slits=(),n=12):
    """M: 4x4 of the wall: x along it, -y its near face, z up"""
    r=np.random.default_rng(seed+100); H=Heap()
    for i,(u,z,l,h) in enumerate(courses(u0,u1,z1,gap,seed,deep)):
        if any(abs(u-a)<l/2 and abs(z-b)<h/2+.45 for a,b in slits): continue
        torn=min(abs(u-e) for e in gap(z))<l*1.1; X,F=block((l-.012,deep*(r.uniform(.8,1.1) if torn else 1),h-.012),1000*seed+i,.62,int(torn)*2,n,.011,.035); T=np.eye(4); a=r.normal(0,.004+.05*torn*0); T[:3,3]=[u,deep/2+r.normal(0,.007),z]; H.add(X,F,np.asarray(M)@T,r.random(),i)
    return H.make('wall',mat)
def rubble(places,mat,name='rubble',seed=9,n=14):
    """[(x,y,size,(turn))]: fallen blocks; they rest a little in the ground"""
    r=np.random.default_rng(seed); H=Heap()
    for i,p in enumerate(places):
        x,y,s=p[:3]; z=p[3] if len(p)>3 else None; e=np.array([1.35,1.,.8])*s*r.uniform(.8,1.2,3); X,F=block(e,seed*991+i,1.2,int(r.integers(1,4)),n if s>.25 else 5,.012+.02*s,.06*s**.5); q=Matrix.Rotation(r.uniform(0,6.28),3,'Z')@Matrix.Rotation(r.normal(0,.42),3,'X')@Matrix.Rotation(r.normal(0,.42),3,'Y'); X2=X@np.array(q).T; T=np.eye(4); T[:3,:3]=np.array(q); T[:3,3]=[x,y,(z if z is not None else 0)-X2[:,2].min()-.10*s]; H.add(X,F,T,r.uniform(.2,1),i+77)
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
    N=NT(bpy.data.materials.new('field')); P=N.add('ShaderNodeNewGeometry').outputs[0]; a=N.noise(P,.035,6,.6); b=N.noise(P,.4,6,.7); c=N.mix(N.rng(a,.35,.65),(.21,.150,.080),(.135,.125,.055)); c=N.mix(N.rng(b,.5,.7,0,.6),c,(.075,.080,.035)); N.out(world.haze(N,N.add('ShaderNodeBsdfDiffuse',{'Color':c}),sun,cfg,cfg['dist']*2.6))
    x=np.linspace(-1,1,121); Y=np.array([y0,-20,0,20,50,110,240,480,800,1100,1400,far]); V=[]
    r=np.random.default_rng(5); k=[(r.uniform(2,14),r.uniform(0,6.28),r.uniform(.3,1)) for _ in range(9)]; h=sum(a*np.sin(x*f+p) for f,p,a in k)
    for y in Y:
        hi=np.interp(y,[480,800,1100,1400],[0,14,46,60]); V+=[(a*(120+1.5*abs(y)),y,z+max(0,hi*(.45+.22*q))) for a,q in zip(x,h)]
    n=121; F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(Y)-1) for j in range(n-1)]; me=bpy.data.meshes.new('field'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(N.m); return common.link(bpy.data.objects.new('field',me))
