"""The great fort of "The Drum", grown out of its hill: broken cliffs with bays and spurs, scree, gullies, ledges with trees, outer walls that climb along the slope, a road in bends through gates, old groves and a small lake at its foot.
The palace and the main walls are those of tools/film/greatfort.blend (same place, size and outline); rock, slope and all below are made here. No temples.

    import fort
    F=fort.Fort(at,yaw,scale,ground)      at, yaw, scale as in field.fort; ground: height of the plain there (world, metres)
    F.land(x,y)                           what the hill adds to the plain: put it into the bare land of the scene
    F.build(air)                          everything; F.ranges(air) the broken hills behind
In its own measure the fort looks towards -Y, the walls stand near z=50, r and a are distance and angle from its middle."""
import sys,os,math; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import field, ground
from ground import noise,rough,sm,scatter
import bpy, numpy as np
from mathutils import Matrix
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import common
from skin import NT
D=np.pi/180
LINE=np.array([(-180,82),(-170,87),(-160,87),(-150,83),(-140,82),(-130,76),(-120,78),(-110,78.5),(-100,78),(-90,76),(-80,72),(-70,72.5),(-60,75),(-50,75.5),(-40,81),(-30,80),(-20,96),(-10,96.5),(0,96),(10,88),(25,82),(90,76),(155,80),(180,82)],float)
TOWERS=[(-76.1, 6.5, 6.7), (-75.3, -9.8, 7.6), (-74.3, -27.1, 10.4), (-66.2, -43.5, 5.4), (-50.8, -55.7, 9.6), (-34.8, -68.5, 3.6), (-13.8, -76.0, 4.3), (8.3, -69.9, 9.0), (26.3, -60.6, 6.7), (46.9, -57.4, 5.9), (61.1, -44.7, 8.0), (66.9, -28.0, 10.2), (88.3, -15.6, 9.5), (93.3, 3.8, 4.0)]      # x, y, radius of the great round towers: the rock comes out under each
GATE=-108.                                                     # angle of the main gate
WAY=[(-108,79,50.),(-107,88,47.5),(-99,99,44),(-86,108,40.5),(-73,116,37),(-66,124,35),(-70,133,33),(-84,139,30.5),(-99,144,28),(-113,151,25.5),(-119,161,24),(-112,171,22.5),(-101,180,20),(-90,190,17.5),(-81,203,15.5),(-82,220,13.8),(-90,238,13.),(-96,262,13.),(-100,300,13.)]
LAKE=(-136.,-236.,84.,46.,-14.)                              # middle, half length, half width, turn: a small lake below the cliffs, it catches the light
GROVES=[(-150,-232,20,9,(5,2,3,2)),(-112,-214,11,5,(2,4,2)),(-196,-186,17,7,(5,2,2)),(-214,-214,12,4,(5,4)),(-66,-262,15,6,(5,2,3)),(-40,-250,8,4,(4,4,2)),(-14,-243,12,5,(2,3,5)),(24,-226,10,5,(2,1)),(66,-205,16,7,(5,2,3)),(112,-166,13,6,(3,2,1)),(-205,-120,14,6,(2,3)),(-58,-196,8,4,(2,3)),(-150,-184,8,4,(4,4,1)),(-90,-262,7,3,(4,1))]      # x, y, half width, trees, kinds: at the shore, at the bends of the road, in the folds of the foot; nowhere evenly
OUTER=[(-154,92),(-154,114),(-151,138),(-145,160),(-134,178),(-122,192),(-110,203),(-98,210),(-81,212),(-69,203),(-58,189),(-47,177),(-37,164),(-29,146),(-23,128),(-20,110),(-18,101)]
pol=lambda a,r: np.stack([np.asarray(r)*np.cos(np.asarray(a)*D),np.asarray(r)*np.sin(np.asarray(a)*D)],-1)
def ridged(x,y,s,k,n=5):
    a=0;w=0;f=1.
    for i in range(n): v=1-np.abs(2*noise(x,y,s/2**i,k+i)-1); a=a+f*v*v; w+=f; f*=.5
    return a/w
class Fort:
    lake=False      # seen from the plain, low over the ground, a lake is only a grey band: left out
    def __init__(s,at,yaw,scale,ground,seed=4):
        s.at,s.yaw,s.k=np.array(at,float),math.radians(yaw),scale; s.low=(ground-at[2])/scale; c,q=math.cos(s.yaw),math.sin(s.yaw); s.R=np.array([[c,-q],[q,c]]); s.M=Matrix.Translation(at)@Matrix.Rotation(s.yaw,4,'Z')@Matrix.Scale(scale,4); s.seed=seed
        w=np.array(WAY); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pol(w[:,0],w[:,1]),axis=0),axis=1))]; v=np.linspace(0,u[-1],900); xy=pol(w[:,0],w[:,1]); z=s.low+(w[:,2]-13.)*(50.-s.low)/(50.-13.); s.way=np.c_[PchipInterpolator(u,xy[:,0])(v),PchipInterpolator(u,xy[:,1])(v),PchipInterpolator(u,z)(v)]; s.way[:,:2]=gaussian_filter1d(s.way[:,:2],7,axis=0,mode='nearest'); s.wt=cKDTree(s.way[:,:2])
    # ---- the shape of the hill
    def under(s,a):
        """how far out the rock must stand to carry the towers"""
        a=np.asarray(a,float); out=np.zeros(a.shape)
        for x,y,r in TOWERS: R=r*1.17+4.4; d=math.hypot(x,y); w=(a-math.degrees(math.atan2(y,x))+180)%360-180; q=R*R-(d*np.sin(w*D))**2; out=np.where((q>0)&(np.abs(w)<60),np.maximum(out,d*np.cos(w*D)+np.sqrt(np.maximum(q,0))),out)
        return gaussian_filter1d(out,max(1.,len(out)/420),mode='wrap') if out.ndim==1 and len(out)>800 and np.all(np.diff(a)>0) else out
    def ring(s,a):
        """round the hill, for the angle a: radius of the rock's edge under the walls, its height, height of the cliff's foot, its radius, where the slope runs out"""
        c,q=np.cos(a*D),np.sin(a*D); n=lambda f,k,m=3: rough(c*f*10,q*f*10,10,s.seed*7+k,m); r=np.interp((a+180)%360-180,LINE[:,0],LINE[:,1]); da=np.abs((a-GATE+180)%360-180); g=np.exp(-(da/8.)**2)
        drop=np.clip((n(1.6,1)-.44)*24,0,6.5)-1.2; zt=50.4-drop*(1-g)-1.5*g; spur=sm(.50,.72,n(1.1,9))*11*(1-g); rt=r+3.0+spur+2.5*(n(4,14)-.4); rt=np.maximum(rt,s.under(a)+1.2*(n(9,15)-.5)); h=(4+34*sm(.30,.72,n(.95,19)))*(1-.88*g); h=h*(1-.80*sm(.60,.70,n(2.1,27,2))); zf=np.maximum(zt-h,s.low+6+8*n(1.3,33)); rc=rt+2+.16*(zt-zf); rf=185+85*(n(.9,39)-.35)+35*(n(2.4,45)-.5); return rt,zt,zf,rc,rf
    def shore(s,x,y):
        """1 at the edge of the lake, less inside"""
        x,y=np.asarray(x,float),np.asarray(y,float)
        if not s.lake: return np.full(np.broadcast(x,y).shape,9.)
        a=LAKE[4]*D; u,v=x-LAKE[0],y-LAKE[1]; p,q=u*math.cos(a)+v*math.sin(a),-u*math.sin(a)+v*math.cos(a); return np.hypot(p/LAKE[2],q/LAKE[3])+.55*(rough(x,y,34,171,3)-.5)
    def hill(s,x,y,road=True):
        """height of the slope, in the fort's own measure"""
        x,y=np.asarray(x,float),np.asarray(y,float); r=np.hypot(x,y); a=np.degrees(np.arctan2(y,x)); rt,zt,zf,rc,rf=s.ring(a); t=np.clip((r-rc)/(rf-rc),0,1); c,q=x/np.maximum(r,1),y/np.maximum(r,1); w=.10*(noise(x,y,42,71)-.5); gul=ridged((c+w)*34,(q+w)*34,14,51,3)-.42; env=np.sin(np.pi*np.clip(t,0,1)**.62)
        z=s.low+(zf-s.low)*(1-t)**1.55+env*(14*gul+4.5*(rough(x,y,38,61,3)-.5)+1.6*(rough(x,y,9,65,3)-.5)); led=sm(.55,.66,rough(x,y,34,81,3)+.10*(noise(x,y,8,85)-.5))*env*sm(.92,.6,t); st=3.1; b=z/st+.35*noise(x,y,17,87); f=np.floor(b); z=z*(1-led)+led*((f+sm(.62,.98,b-f)-.35*noise(x,y,17,87))*st+.8)      # the same layers of rock come through the grass
        z=np.where(r<rc,np.maximum(zf-.5,s.low),z); sad=17*np.exp(-((x-25-.10*y)/(52+.16*np.maximum(y,0)))**2)*sm(30,110,y)*(1+.5*(ridged(x,y,120,91,3)-.45)); z=np.maximum(z,s.low+sad*sm(60,160,r)); z=np.maximum(z,s.low-1.*sm(.9,1,t))
        k=s.shore(x,y); z=np.where(k<1.7,z*sm(1.0,1.6,k)+(s.low-.1)*(1-sm(1.0,1.6,k)),z)-2.2*sm(1.06,.80,k)
        if road: d,i=s.wt.query(np.c_[x.ravel(),y.ravel()]); d=d.reshape(x.shape); m=sm(8.5,2.7,d); z=z*(1-m)+s.way[i,2].reshape(x.shape)*m
        return z,t,led
    def out(s,P):
        P=np.asarray(P,float); return np.c_[(P[:,:2]*s.k)@s.R.T+s.at[:2],P[:,2]*s.k+s.at[2]]
    def land(s,x,y):
        """what hill and saddle add to the plain, in the world (only roughly: the fine slope lies on it)"""
        x,y=np.asarray(x,float),np.asarray(y,float); X,Y=np.broadcast_arrays(x,y); q=(np.c_[X.ravel(),Y.ravel()]-s.at[:2])@s.R/s.k; r=np.hypot(q[:,0],q[:,1]); z=np.zeros(len(q)); k=(r<330)|((q[:,1]>0)&(np.abs(q[:,0])<420)&(r<1200)); k=np.where(k)[0]
        if not len(k): return z.reshape(X.shape)
        h=s.hill(q[k,0],q[k,1],False)[0]-s.low; w=s.shore(q[k,0],q[k,1]); z[k]=np.where(w<1.12,(h-1.)*s.k,np.maximum(h,0)*s.k-3.2*sm(330,300,r[k])*sm(0,2.5,h)); return z.reshape(X.shape)
    # ---- stuff
    def rock(s,air):
        """layered rock and what grows on it: rock 0..1, grass 0..1, way 0..1 from the points"""
        N=NT(bpy.data.materials.new('hillrock')); P=N.add('ShaderNodeTexCoord').outputs[3]; A=lambda k: N.attr(k).outputs['Fac']; n0=N.noise(P,.035,6,.62); n1=N.noise(P,.22,8,.68,.6); n2=N.noise(P,1.5,7,.7); n3=N.noise(P,7,5,.72); lay=N.noise(N.scale(P,(.035,.035,.95)),1.,6,.66,.4); crack=N.noise(N.scale(P,(.55,.55,.07)),1.,7,.72,.8); up=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeNewGeometry').outputs[1]}).outputs[2]
        c=N.mix(N.rng(lay,.33,.67),(.170,.110,.072),(.375,.275,.190)); c=N.mix(N.rng(n0,.38,.62,0,.55),c,(.300,.180,.112)); c=N.mix(N.rng(crack,.52,.68,0,.80,True),c,(.060,.042,.032)); c=N.mix(N.rng(n2,.52,.74,0,.60),c,(.095,.070,.050)); c=N.mix(N.rng(n3,.56,.74,0,.35),c,(.46,.36,.26)); earth=N.mix(N.rng(n2,.32,.68),(.120,.078,.042),(.255,.175,.100)); turf=N.mix(N.rng(n2,.30,.70),(.038,.062,.016),(.105,.125,.034)); turf=N.mix(N.rng(n1,.42,.66,0,.75),turf,(.205,.165,.070)); g=N.math('ADD',A('grass'),N.math('ADD',N.math('SUBTRACT',n1,.5),N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),.7))); soil=N.mix(N.rng(g,.30,.60,0,1,True),earth,turf)
        k=N.math('ADD',A('rock'),N.math('ADD',N.rng(up,.60,.86,.42,-.38,True),N.math('MULTIPLY',N.math('SUBTRACT',n1,.5),.9))); m=N.rng(k,.42,.62,0,1,True); q=N.mix(m,soil,c); q=N.mix(N.math('MULTIPLY',N.math('MULTIPLY',A('rock'),N.rng(up,.70,.90,0,1,True)),N.rng(n1,.40,.60)),q,turf); q=N.mix(N.math('MULTIPLY',A('way'),N.rng(n2,.2,.7,1,.6)),q,(.40,.30,.19)); h=N.math('ADD',N.math('MULTIPLY',n1,2.2),N.math('ADD',N.math('MULTIPLY',n2,.8),N.math('ADD',N.math('MULTIPLY',n3,.16),N.math('MULTIPLY',m,N.math('ADD',N.math('MULTIPLY',lay,2.2),N.math('MULTIPLY',crack,-1.6)))))); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':q,'Roughness':.94,'Specular IOR Level':.2,'Normal':N.bump(h,.85,1.)})); air.veil([N.m]); return N.m
    def masonry(s,air,name='outerwall'):
        N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]; n=N.noise(P,.35,7,.66); n2=N.noise(P,3.,6,.7); run=N.noise(N.scale(P,(.9,.9,.10)),1.,6,.65); c=N.mix(N.rng(n,.32,.68),(.200,.118,.070),(.360,.235,.145)); c=N.mix(N.rng(n2,.45,.72,0,.55),c,(.16,.095,.062)); c=N.mix(N.rng(run,.50,.68,0,.60),c,(.075,.052,.040)); c=N.mix(1,c,N.attr('c').outputs[0],'MULTIPLY'); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':N.bump(N.math('ADD',n,N.math('MULTIPLY',n2,.4)),.35,.9)})); air.veil([N.m]); return N.m
    def put(s,name,V,F,m,smooth=False,**at): o=common.link(bpy.data.objects.new(name,field.mesh(name,V,F,[m],smooth,**at))); o.matrix_world=s.M; return o
    # ---- rock
    def cliffs(s,m,na=2300,nz=170):
        a=np.linspace(-180,180,na); rt,zt,zf,rc,rf=s.ring(a); v=np.linspace(0,1,nz)[None]; Z=zt[:,None]-(zt-zf+3.5)[:,None]*v; c,q=np.cos(a*D)[:,None],np.sin(a*D)[:,None]; X0,Y0=c*82,q*82
        th=3.4; tilt=1.6*(noise(X0,Y0,60,111)-.5)+.8*(noise(X0,Y0,13,112)-.5); b=Z/th+tilt; f=np.floor(b); u=b-f; step=lambda i: 3.6*(noise(X0+31*i,Y0-17*i,19,120)-.42)+1.7*(noise(X0+11*i,Y0+23*i,5.5,121)-.5)      # each layer stands out or goes back in its own way
        lay=step(f)*(1-sm(.80,.99,u))+step(f+1)*sm(.80,.99,u); joint=ridged(X0+.12*Z,Y0,7.5,131,2); col=-2.1*sm(.72,.93,joint)*(1+.6*noise(X0,Y0+Z*.4,12,133)); big=5.5*(noise(X0,Y0+.25*Z,27,141)-.5)+2.0*(rough(X0,Y0+.6*Z,6,143,3)-.5); fine=.75*(rough(X0*1.,Y0+Z,2.2,151,2)-.5); free=sm(0,.10,v); foot=(rc-rt)[:,None]*v**1.3
        rr=rt[:,None]+foot+free*(lay+col+big)+fine; V=np.stack([c*rr,q*rr,Z],-1); inner=np.stack([c*(rt-13)[:,None],q*(rt-13)[:,None],zt[:,None]+1.2],-1); mid=np.stack([c*(rt-3.5)[:,None],q*(rt-3.5)[:,None],zt[:,None]+.5],-1); V=np.concatenate([inner,mid,V],1); nn=na*(nz+2); s.put('cliffs',V.reshape(-1,3),field.quads(na,nz+2),m,True,rock=np.tile(np.r_[.3,.55,np.full(nz,.95)],na),grass=np.full(nn,.62),way=np.zeros(nn))
    def slope(s,m,na=1700,nr=330):
        a=np.linspace(-180,180,na); rt,zt,zf,rc,rf=s.ring(a); u=np.linspace(0,1,nr)[None]; R=(rc-7)[:,None]+(345-rc+7)[:,None]*u**1.25; X,Y=np.cos(a*D)[:,None]*R,np.sin(a*D)[:,None]*R; Z,t,led=s.hill(X,Y); Z=Z-1.6*sm(300,342,R); d=s.wt.query(np.c_[X.ravel(),Y.ravel()])[0].reshape(X.shape); f=lambda q: q.ravel(); g=.30+.42*t+.30*(rough(X,Y,30,161,3)-.5)*2; s.put('slope',np.stack([X,Y,Z],-1).reshape(-1,3),field.quads(na,nr),m,True,rock=f(np.clip(.62*led+.55*sm(.13,.0,t)*noise(X,Y,11,163),0,1)),grass=f(np.clip(g*(1-.4*led),0,1)),way=f(sm(3.4,2.3,d+.8*(noise(X,Y,2.5,165)-.5))))
    def scree(s,m,air,n=9000):
        """fallen blocks: great ones near the cliff, small ones farther down, thick in the gullies"""
        r=np.random.default_rng(3); a=r.uniform(-200,20,n); rt,zt,zf,rc,rf=s.ring(a); high=np.clip((zt-zf)/26,0,1); t=np.abs(r.normal(0,.20,n))*(.5+high); R=rc+t*(rf-rc)*.8+r.uniform(0,2.5,n); x,y=np.cos(a*D)*R,np.sin(a*D)*R; keep=(r.random(n)<.18+.9*high*noise(x,y,16,171))&(s.wt.query(np.c_[x,y])[0]>4); x,y,t=x[keep],y[keep],t[keep]; n=len(x); sz=np.minimum(.42*np.exp(r.normal(0,.72,n))*(1+.5*(t<.12)),4.2); O=[]
        for i in range(7): V,F=ground.stone(200+i); O.append(bpy.data.objects.new('b',field.mesh('b',V,F,[m],False,rock=np.full(len(V),1.),grass=np.full(len(V),.3),way=np.zeros(len(V)))))
        z=s.hill(x,y)[0]; scatter('scree',O,s.out(np.c_[x,y,z+sz*.05]),r.integers(0,7,n),np.c_[r.normal(0,.5,(n,2)),r.uniform(0,6.28,n)],sz*s.k); return n
    # ---- walls
    def wall(s,P,h,th,m,teeth=True,crown=.85,tint=(1,1,1)):
        """a wall along the points P (n,2) that follows the ground up and down"""
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(3,int(d[-1]/1.1)); u=np.linspace(0,d[-1],n); Q=np.c_[np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])]; T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[T[:,1],-T[:,0]]; b=s.hill(Q[:,0],Q[:,1])[0]; lo=np.minimum(s.hill(*(Q+N*th).T)[0],s.hill(*(Q-N*th).T)[0])-1.; top=gaussian_filter1d(b,3.,mode='nearest')+h; st=.35; top=np.round(top/st)*st; k=lambda o,z: np.c_[Q+N*o,z]; V=np.stack([k(th*.62,lo),k(th*.5,top),k(-th*.5,top),k(-th*.62,lo)],1).reshape(-1,3); s.wv.append((V,field.quads(n,4),np.tile(tint,(len(V),1))))
        if teeth:
            for i in range(0,n): 
                c=k(th*.34,top)[i]; w,e=.40,.22; ax=np.r_[T[i],0]; ny=np.r_[N[i],0]; up=np.array([0,0,1.]); q=np.array([c-ax*w-ny*e,c+ax*w-ny*e,c+ax*w+ny*e,c-ax*w+ny*e]); V=np.r_[q,q+up*crown*.62,[c+up*crown-ny*e*.5,c+up*crown+ny*e*.5]]; F=np.array([(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,8,8),(6,7,9,9),(5,6,9,8),(7,4,8,9)]); s.wv.append((V,F,np.tile(tint,(10,1))))
        return Q,top
    def tower(s,x,y,r,h,m,tint=(1,1,1)):
        g=np.arange(28)*2*np.pi/28; b=s.hill(x+r*np.cos(g),y+r*np.sin(g))[0]; lo,z=b.min()-1.5,b.mean()+h; ring=lambda q,zz: np.c_[x+q*np.cos(g),y+q*np.sin(g),np.full(28,zz)]; prof=[(r*1.14,lo),(r,z-.9),(r*1.05,z-.85),(r*1.05,z-.45),(r,z-.40),(r,z),(r*.82,z),(r*.82,z-.9),(.02,z-.9)]; V=np.concatenate([ring(*p) for p in prof]); F=np.concatenate([[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j) for j in range(28)] for i in range(len(prof)-1)]); s.wv.append((V,F,np.tile(tint,(len(V),1)))); m_=max(8,int(2*np.pi*r/1.15))
        for i in range(m_):
            q=i*2*np.pi/m_; w=.40; c=np.array([x+r*.91*math.cos(q),y+r*.91*math.sin(q),z]); ax=np.array([-math.sin(q),math.cos(q),0]); ny=np.array([math.cos(q),math.sin(q),0]); up=np.array([0,0,1.]); p=np.array([c-ax*w-ny*.2,c+ax*w-ny*.2,c+ax*w+ny*.2,c-ax*w+ny*.2]); s.wv.append((np.r_[p,p+up*.55,[c+up*.92-ny*.1,c+up*.92+ny*.1]],np.array([(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,8,8),(6,7,9,9),(5,6,9,8),(7,4,8,9)]),np.tile(tint,(10,1))))
    def gate(s,p,d,z,w,h,m,dark):
        """a gatehouse over the road: two half towers and a deep pointed arch"""
        d=np.array(d,float)/np.linalg.norm(d); q=np.array([d[1],-d[0]]); P=lambda a,b,c: np.array([*(np.array(p)+q*a+d*b),z+c]); arch=[(-w,0),(-w,h*.42)]+[(-w*math.cos(t)**.85,h*.42+h*.20*math.sin(t)) for t in np.linspace(.1,np.pi/2,8)]; arch=arch+[(-a,b) for a,b in arch[-2::-1]]; out=[(-w*2.1,0),(-w*2.1,h),(w*2.1,h),(w*2.1,0)]
        for sd in (-1,1): 
            n=len(arch); m2=n//2; L=[P(a,sd*2.2,b) for a,b in arch]; V=np.array(L+[P(-w*2.1,sd*2.2,b) for a,b in arch[:m2]]+[P(0,sd*2.2,h)]+[P(w*2.1,sd*2.2,b) for a,b in arch[m2+1:]]+[P(-w*2.1,sd*2.2,h),P(w*2.1,sd*2.2,h)]); F=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; F+=[(n+m2-1,n+m2,2*n,2*n),(n+m2,n+m2+1,2*n+1,2*n+1)]; s.wv.append((V,np.array(F),np.ones((len(V),3))))
        V=np.array([P(a,b,c) for a,c in ((-w*2.1,0),(-w*2.1,h),(w*2.1,h),(w*2.1,0)) for b in (-2.2,2.2)]); s.wv.append((V,np.array([(0,1,3,2),(2,3,5,4),(4,5,7,6)]),np.ones((8,3)))); V=np.array([P(a,b,c) for a,c in arch for b in (-2.2,2.2)]); s.wv.append((V,field.quads(len(arch),2),np.full((len(V),3),.30)))
        V=np.array([P(-w,0,-1),P(w,0,-1),P(w,0,h*.62),P(-w,0,h*.62)]); s.wv.append((V,np.array([(0,1,2,3)]),np.full((4,3),.06)))
        for a in np.linspace(-w*1.9,w*1.9,7):
            for b in (-2.0,2.0): c=P(a,b,h); ax=np.r_[q,0]*w*.22; ny=np.r_[d,0]*.2; up=np.array([0,0,1.]); k=np.array([c-ax-ny,c+ax-ny,c+ax+ny,c-ax+ny]); s.wv.append((np.r_[k,k+up*.6,[c+up*1.-ny*.5,c+up*1.+ny*.5]],np.array([(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7),(4,5,8,8),(6,7,9,9),(5,6,9,8),(7,4,8,9)]),np.ones((10,3))))
        for sd in (-1,1): c=np.array(p)+q*sd*w*2.5+d*.3; s.tower(c[0],c[1],w*.95,h*1.02,m)
    def walls(s,air):
        s.wv=[]; m=s.masonry(air); o=np.array(OUTER,float); u=np.r_[0,np.cumsum(np.hypot(*np.diff(pol(o[:,0],o[:,1]),axis=0).T))]; v=np.linspace(0,u[-1],700); A=PchipInterpolator(u,np.unwrap(o[:,0],period=360))(v); R=PchipInterpolator(u,o[:,1])(v)+5*(noise(v,0*v,23,181)-.5); P=pol(A,R); d=s.wt.query(P)[0]; cut=np.where(d<5.2)[0]; runs=np.split(np.arange(len(P)),np.where((d[1:]<5.2)!=(d[:-1]<5.2))[0]+1)
        for q in runs:
            if d[q[0]]>=5.2 and len(q)>4: s.wall(P[q],6.2,2.1,m)
        crossing=[q[len(q)//2] for q in runs if d[q[0]]<5.2]
        for i in np.linspace(12,len(P)-14,17).astype(int):
            if d[i]>13: s.tower(*P[i],4.0+1.3*noise(i*3.,0.,5,183),8.2,m)
        def at(i): j=int(np.clip(i,3,len(s.way)-4)); return s.way[j,:2],s.way[j+3,:2]-s.way[j-3,:2],s.way[j,2]
        for i in crossing: j=s.wt.query(P[i])[1]; p,dd,z=at(j); s.gate(p,dd,z-.4,2.3,9.5,m,None)
        p,dd,z=at(18); s.gate(p,dd,z-1.,2.9,15.5,m,None); j=int(np.argmin(np.hypot(*(s.way[:,:2]-pol(-68,121)).T))); p,dd,z=at(j); s.gate(p,dd,z-.4,2.2,8.5,m,None)
        # the low wall on the outer side of the road
        T=np.gradient(s.way[:,:2],axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[T[:,1],-T[:,0]]; a=s.hill(*(s.way[:,:2]+N*9).T,False)[0]; b=s.hill(*(s.way[:,:2]-N*9).T,False)[0]; sd=np.sign(gaussian_filter1d(b-a,18)); k=np.arange(35,690)
        for q in np.split(k,np.where(np.diff(sd[k])!=0)[0]+1): (len(q)>12) and s.wall(s.way[q,:2]+N[q]*sd[q][:,None]*3.1,1.15,.55,m,False,tint=(1.15,1.15,1.1))
        cnt=0;V=[];F=[];C=[]
        for v_,f_,c_ in s.wv: V.append(v_); F.append(np.asarray(f_)+cnt); C.append(c_); cnt+=len(v_)
        me=bpy.data.meshes.new('walls'); me.from_pydata(np.concatenate(V).tolist(),[],[list(dict.fromkeys(q)) for q in np.concatenate(F).tolist()]); me.materials.append(m); C=np.concatenate(C); me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f').ravel()); o=common.link(bpy.data.objects.new('walls',me)); o.matrix_world=s.M
    def feet(s,air,me,V):
        """every round tower stands on two broad steps of rough stone, and belts of stone run round it: so one sees where wall ends and rock begins"""
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); mi=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',mi); Q=vi.reshape(-1,4)[mi==1]; Q=Q[(V[Q][:,:,2].min(1)<50.6)&(np.ptp(V[Q][:,:,2],axis=1)>2.5)]; w={}; E=[]
        for q in Q:
            l=[w.setdefault(tuple(np.round(V[i,:2],1)),len(w)) for i in q if V[i,2]<50.9]
            if len(l)==2: E.append(l)
        E=np.array(E); P=np.array(list(w)); n,c=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(P),)*2),False); s.wv=[]; m=s.masonry(air,'towerfoot'); s.round=[]
        for k in range(n):
            p=P[c==k]
            if len(p)<10: continue
            A=np.c_[2*p,np.ones(len(p))]; z,*_=np.linalg.lstsq(A,(p**2).sum(1),rcond=None); r=math.sqrt(max(z[2]+z[0]**2+z[1]**2,0)); e=np.abs(np.hypot(*(p-z[:2]).T)-r).max()
            if e<.5 and 1.5<r<12: s.round.append((z[0],z[1],r))
        r_=np.random.default_rng(8)
        def drum(x,y,r,z0,z1,rough_,top,tint):
            na=max(28,int(2*np.pi*r/1.3)); rows=max(2,int((z1-z0)/.95)); g=np.arange(na+1)*2*np.pi/na; zz=np.linspace(z0,z1,rows+1); cnt=0; V_=[];F_=[];C_=[]
            for j in range(rows):      # course by course, each stone a little in or out
                off=r_.normal(0,rough_,na); sh=r_.uniform(0,1); t=tint*r_.uniform(.80,1.18,na)*(1 if r_.random()>.12 else .72); a0=g[:-1]+sh*g[1]; a1=a0+g[1]*.985
                for a,b,u,v in ((a0,a1,zz[j]+.03,zz[j+1]-.03),): R0=r+off; q=np.stack([np.stack([x+R0*np.cos(a_),y+R0*np.sin(a_),np.full(na,h_)],1) for a_,h_ in ((a,u),(b,u),(b,v),(a,v))],1); V_.append(q.reshape(-1,3)); F_.append(cnt+np.arange(na)[:,None]*4+np.arange(4)); C_.append(np.repeat(np.outer(t,(1,1,1)),4,0)); cnt+=4*na
            ring=lambda q,h: np.stack([x+q*np.cos(g[:-1]),y+q*np.sin(g[:-1]),np.full(na,h)],1); k=len(V_) and cnt; V_+=[ring(r-.12,z0),ring(r-.12,z1),ring(r+.05,z1),ring(top,z1+.35)]; F_+=[np.array([(k+i,k+(i+1)%na,k+na+(i+1)%na,k+na+i) for i in range(na)]),np.array([(k+2*na+i,k+2*na+(i+1)%na,k+3*na+(i+1)%na,k+3*na+i) for i in range(na)])]; C_+=[np.full((2*na,3),.42),np.full((2*na,3),.95)*tint]; s.wv.append((np.concatenate(V_),np.concatenate(F_),np.concatenate(C_)))
        for x,y,r in s.round:
            a=math.degrees(math.atan2(y,x)); zt=float(s.ring(np.array([a]))[1][0]); f=zt+r_.uniform(1.2,2.6); drum(x,y,r*1.10+.45,f-7.,f,.09,r*1.05,.90); drum(x,y,r*1.15+1.1,f-8.,f-r_.uniform(2.0,3.0),.15,r*1.08,.80); 
        cnt=0;V2=[];F2=[];C2=[]
        for v_,f_,c_ in s.wv: V2.append(v_); F2.append(np.asarray(f_)+cnt); C2.append(c_); cnt+=len(v_)
        if V2: C2=np.concatenate(C2); s.put('feet',np.concatenate(V2),np.concatenate(F2),m,False,c=C2)
        print('towers with a foot',len(s.round))
    def palace(s,air):
        """walls and houses of the great fort; their feet go down to the broken edge of the rock"""
        with bpy.data.libraries.load(os.path.join(field._r,'tools','film','greatfort.blend')) as (a,b): b.objects=[x for x in a.objects if x.startswith('fort')]
        o=b.objects[0]; common.link(o); o.matrix_world=s.M@o.matrix_world; me=o.data; V=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); lowk=V[:,2]<50.9; s.feet(air,me,V); V[lowk,2]-=17; me.vertices.foreach_set('co',V.ravel()); q=np.empty(len(V)*3,'f'); me.attributes['at'].data.foreach_get('vector',q); q=q.reshape(-1,3); q[lowk,1]-=17; q[lowk,2]+=17; me.attributes['at'].data.foreach_set('vector',q.ravel()); me.update()      # the courses of stone go on below, they are not drawn out
        for m in me.materials:
            if m.name.split('.')[0]=='lamp_windows': m.use_nodes=True; m.node_tree.nodes.clear(); N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.020,.016,.014),'Roughness':.4}))
            if m.name.split('.')[0]=='mason':      # rain and age on the great walls
                N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; b=next((q for q in N.n if q.type=='BSDF_PRINCIPLED'),None); i=b.inputs['Base Color']; c=i.links[0].from_socket if i.links else tuple(i.default_value)[:3]; P=N.add('ShaderNodeTexCoord').outputs[3]; run=N.noise(N.scale(P,(.42,.42,.13)),1.,7,.70,.5); n=N.noise(P,.16,7,.66); n2=N.noise(P,1.6,6,.7); c=N.mix(1,c,N.mix(N.rng(n,.33,.67),(.78,.92,.90),(1.06,1.10,1.0)),'MULTIPLY'); c=N.mix(1,c,N.mix(N.rng(n2,.35,.65),(.78,.76,.74),(1.10,1.10,1.08)),'MULTIPLY'); z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]; A=N.attr('at').outputs[1]; U=N.add('ShaderNodeSeparateXYZ',{0:A}).outputs; cell=N.add('ShaderNodeTexBrick',{'Vector':N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeCombineXYZ',{0:U[0],1:U[1]}).outputs[0],1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':.5,'Detail':3}).outputs[1],(.22,.10,0))},operation='ADD').outputs[0],'Color1':(.80,.78,.76,1),'Color2':(1.14,1.11,1.07,1),'Mortar':(.52,.47,.43,1),'Scale':1.,'Mortar Size':.030,'Mortar Smooth':.3,'Bias':0.,'Brick Width':1.55,'Row Height':.62},offset=.5,squash=1.).outputs; c=N.mix(.85,c,N.mix(1,c,cell[0],'MULTIPLY')); row=N.noise(N.scale(P,(.02,.02,.62)),1.,3,.6); c=N.mix(N.rng(row,.56,.66,0,.42,True),c,N.mix(1,c,(.60,.58,.58),'MULTIPLY')); fix=N.noise(N.scale(P,(.12,.12,.16)),1.,2,.4); c=N.mix(N.math('MULTIPLY',N.rng(fix,.615,.635,0,1,True),.75),c,N.mix(1,cell[0],(.46,.33,.215),'MULTIPLY')); c=N.mix(N.math('MULTIPLY',N.rng(run,.52,.68,0,1,True),N.rng(z,40,72,.25,.55)),c,(.085,.060,.045)); N.set(b,'Normal',N.bump(N.math('ADD',N.math('MULTIPLY',cell[1],-1.),N.math('MULTIPLY',n2,.6)),.16,1.)); N.set(b,'Base Color',N.mix(N.math('MULTIPLY',N.rng(N.math('ADD',n,N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),.5)),.57,.78,0,1,True),.42),c,(.42,.33,.225)))
        air.veil(list(me.materials))
    def water(s,air):
        """the lake: still, dark at the reeds, bright where the sky lies in it"""
        a=np.linspace(0,2*np.pi,90,endpoint=False); t=LAKE[4]*D; p=np.stack([np.cos(a)*LAKE[2]*1.34,np.sin(a)*LAKE[3]*1.34],1); V=np.c_[LAKE[0]+p[:,0]*math.cos(t)-p[:,1]*math.sin(t),LAKE[1]+p[:,0]*math.sin(t)+p[:,1]*math.cos(t),np.full(90,s.low-.62)]; V=np.r_[V,[[LAKE[0],LAKE[1],s.low-.62]]]; W=NT(bpy.data.materials.new('water')); P=W.add('ShaderNodeTexCoord').outputs[3]; W.out(W.add('ShaderNodeBsdfPrincipled',{'Base Color':(.020,.036,.032),'Roughness':W.rng(W.noise(W.scale(P,(.05,.12,1)),1.,4,.6),.35,.65,.06,.20),'IOR':1.33,'Specular IOR Level':.8,'Normal':W.bump(W.noise(W.scale(P,(.7,1.6,1)),1.,4,.55),.55,.75)})); air.veil([W.m]); s.put('water',V,np.array([(i,(i+1)%90,90) for i in range(90)]),W.m)
    def green(s,air,t=0.,n=4300):
        """scrub and trees: thick below and in the gullies, thin above, some on ledges and at the foot of the cliff"""
        r=np.random.default_rng(31); W=ground.leafy('hillleaves',air,.38,.55); O=[]; ks=['scrub','babul','neem','mango','palmyra','banyan']
        for i,k in enumerate(ks):
            if (k,1) not in ground._KEPT: ground._KEPT[k,1]=ground.tree(k,2)
            V,F,C=ground._KEPT[k,1]; O.append(bpy.data.objects.new('ht',field.mesh('ht',V,F,[W],False,c=C)))
        a=r.uniform(-205,25,n); rt,zt,zf,rc,rf=s.ring(a); u=r.random(n)**.75; R=rc+1+u*(rf*1.12-rc); x,y=np.cos(a*D)*R,np.sin(a*D)*R; c,q=np.cos(a*D),np.sin(a*D); w=.10*(noise(x,y,42,71)-.5); gul=ridged((c+w)*34,(q+w)*34,14,51,3); f=.16+.62*u+1.1*np.clip(.44-gul,0,.3)+.5*(noise(x,y,24,191)-.5)+.25*(u<.05); k=(r.random(n)<f)&(s.wt.query(np.c_[x,y])[0]>5.5); o=np.array(OUTER,float); k&=np.abs(R-np.interp(a,np.r_[o[:,0]],o[:,1],left=0,right=0))>4.; k&=s.shore(x,y)>1.12; x,y,u=x[k],y[k],u[k]; m=len(x); z=s.hill(x,y)[0]; e=r.random(m); i=np.where(e<.74-.28*u,0,np.where(e<.86-.15*u,1,np.where(e<.95-.05*u,2,3))); sc=np.where(i==0,r.uniform(.7,2.0,m),r.uniform(.38,.80,m)*(.72+.4*u)); P=[np.c_[x,y,z-.1]]; I=[i]; S=[sc]
        # ledges of the cliff, and trees between the houses
        j=170; a=r.uniform(-200,20,j); rt,zt,zf,rc,rf=s.ring(a); v=r.random(j); R=rt+(rc-rt)*v+1.2; P.append(np.c_[np.cos(a*D)*R,np.sin(a*D)*R,zt-(zt-zf)*v]); I.append(np.zeros(j,int)); S.append(r.uniform(.5,1.3,j)); old=[]
        for gx,gy,rad,num,kinds in GROVES:
            for _ in range(num):
                for _ in range(40):
                    q,b=r.uniform(0,6.283),rad*math.sqrt(r.random()); k=int(r.choice(kinds)); p=(gx+math.cos(q)*b,gy+math.sin(q)*b*.7); gap={5:10.,2:5.,3:5.5,4:2.6,1:3.6}[k]
                    if all(math.hypot(p[0]-o_[0],p[1]-o_[1])>.72*max(gap,o_[2]) for o_ in old) and s.wt.query(p)[0]>gap*.5+3 and s.shore(*p)>1.06: old.append((*p,gap,k,r.uniform(.75,1.15))); break
        g=np.array(old); P.append(np.c_[g[:,0],g[:,1],np.maximum(s.hill(g[:,0],g[:,1])[0],s.low)-.1]); I.append(g[:,3].astype(int)); S.append(g[:,4])
        j=900; a=r.uniform(0,6.283,j); t_=LAKE[4]*D; f=1+r.normal(.05,.10,j); px,py=np.cos(a)*LAKE[2]*f,np.sin(a)*LAKE[3]*f; x,y=LAKE[0]+px*math.cos(t_)-py*math.sin(t_),LAKE[1]+px*math.sin(t_)+py*math.cos(t_); w=s.shore(x,y); k=(w>.94)&(w<1.16)&(noise(x,y,13,195)>.47); s.rd=np.c_[x,y][k]
        P=np.concatenate(P); m=len(P); scatter('hillgreen',O,s.out(P),np.concatenate(I),np.c_[r.normal(0,.05,(m,2)),r.uniform(0,6.28,m)],np.concatenate(S)*s.k); print('hill: plants',m)
        R_=ground.leafy('lakereeds',air); O2=[bpy.data.objects.new('lr',(lambda q: field.mesh('lr',q[0],q[1],[R_],False,c=q[2]))(ground.tuft('reed',400+i,t,1.7*i,1))) for i in range(4)]; j=len(s.rd); s.lake and scatter('lakereeds',O2,s.out(np.c_[s.rd,np.full(j,s.low-.8)]),r.integers(0,4,j),np.c_[r.normal(0,.05,(j,2)),r.uniform(0,6.28,j)],r.uniform(.8,1.3,j)*s.k)
        G=ground.leafy('hillgrass',air); O=[bpy.data.objects.new('hg',(lambda q: field.mesh('hg',q[0],q[1],[G],False,c=q[2]))(ground.tuft(kk,300+i,t,1.3*i,2 if kk!='gold' else 1))) for i,kk in enumerate(('turf','mid','gold','tall'))]; j=24000; a=r.uniform(-200,20,j); rt,zt,zf,rc,rf=s.ring(a); u=r.random(j)**.8; R=rc+u*(rf*1.15-rc); x,y=np.cos(a*D)*R,np.sin(a*D)*R; k=(r.random(j)<.45+.5*u)&(s.shore(x,y)>1.08)&(s.wt.query(np.c_[x,y])[0]>3.6); x,y=x[k],y[k]; z,tt,led=s.hill(x,y); k=led<.35; x,y,z=x[k],y[k],z[k]; j=len(x); scatter('hillgrass',O,s.out(np.c_[x,y,z-.05]),r.integers(0,4,j),np.c_[r.normal(0,.1,(j,2)),r.uniform(0,6.28,j)],r.uniform(.7,1.2,j)*s.k)
    def build(s,air,t=0.):
        m=s.rock(air); s.palace(air); s.cliffs(m); s.slope(m); b=s.scree(m,air); s.walls(air); s.lake and s.water(air); s.green(air,t); print('fort: blocks',b)
    def ranges(s,air,rows=((1500,95,5),(2300,215,8),(3300,390,11)),half=3100,middle=0.):
        """the hills behind: broken crests with side ridges, rock on the steep places; heights as before"""
        m=s.rock(air); base=s.low*s.k+s.at[2]
        for d,h,k in rows:
            nx,ny=1500,130; x=np.linspace(-half*d/2600-600,half*d/2600+600,nx)+middle; v=np.linspace(0,1,ny); X,U=np.meshgrid(x,v,indexing='ij'); Y=-(d-260-.28*d*(1-U)*0)-U*(420+.10*d); crest=.30+.62*rough(X,0*X+k*77,.36*d,200+k,2)+.30*(ridged(X,0*X+k*31,.15*d,210+k,4)-.45); rib=ridged(X+.35*U*d*.3,U*d*.22,.085*d,220+k,4)-.42; p=np.minimum(U/.62,1)**1.25; Z=base-6+h*crest*p*(1+.10*rib)+h*.42*rib*np.sin(np.pi*np.clip(U/.70,0,1))**.8+h*.05*(rough(X,Y,.012*d,230+k,3)-.5)*p; Z=np.where(U>.66,Z-h*.9*(U-.66)/.34,Z); f=np.ones(X.size); common.link(bpy.data.objects.new('range',field.mesh('range',np.stack([X,Y,Z],-1).reshape(-1,3),field.quads(nx,ny),[m],True,rock=np.clip(.30+.9*rib,0,.9).ravel(),grass=(.62*f),way=0*f)))
def birds(air,t,at,to,n=9,seed=2,span=2.3):
    """a few cranes on their way: a loose bent line, each with its own beat of the wings.  at: where the first is at t=0, to: metres a second"""
    r=np.random.default_rng(seed); N=NT(bpy.data.materials.new('crane')); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.attr('c').outputs[0],'Roughness':.8})); air.veil([N.m]); f=np.array(to,float); f/=np.linalg.norm(f); s=np.cross(f,[0,0,1.]); s/=np.linalg.norm(s); u=np.cross(s,f)
    for i in range(n):
        side=-1 if i%3==0 else 1; k=(i+1)//2 if side>0 else i//2; p=np.array(at,float)+np.array(to,float)*t-f*(3.4*k+r.normal(0,.7))+s*side*(2.3*k+r.normal(0,.5))+u*(r.normal(0,.6)+.5*math.sin(.8*t+i)); b=math.sin(2*math.pi*(1.55+.08*r.normal())*t+i*1.7)*(.62+.38*math.sin(.7*t+i)); V=[];F=[];C=[]
        for g in (-1,1):
            w=[(0,0),(.42*span/2,.34*b+.05),(span/2,.60*b*1.15)]; L=[p+s*g*x+u*z*span/2.2 for x,z in w]; c=(.30,.22,.13); m=len(V)
            for q,(a_,h) in zip(L,zip((0,-.03,-.16),c)): V+=[q+f*(a_+h*.45),q+f*(a_-h*.55)]
            F+=[(m,m+1,m+3,m+2),(m+2,m+3,m+5,m+4)]; C+=[(.62,.60,.56)]*4+[(.06,.05,.05)]*2
        m=len(V); B=[(.95,.012,.02),(.45,.03,.04),(.12,.085,.0),(-.28,.07,.0),(-.95,.012,-.03)]; 
        for x,q,z in B: V+=[p+f*x+u*(z+q),p+f*x+s*q+u*z,p+f*x+u*(z-q),p+f*x-s*q+u*z]; C+=[(.55,.52,.48)]*4
        F+=[(m+4*a_+c_,m+4*a_+(c_+1)%4,m+4*a_+4+(c_+1)%4,m+4*a_+4+c_) for a_ in range(4) for c_ in range(4)]; common.link(bpy.data.objects.new('crane',field.mesh('crane',np.array(V),np.array(F),[N.m],True,c=np.array(C))))
