"""Scene 10 of "The Drum", second making: rider, pose, shield bearers, broken stones and camera of scene10.py (unchanged, the library below); new are the flag, the far wall, the land, the host and the air, all of scene 11.
    python scene10b.py first last width samples folder [step]        pictures 984..1055 (film 996..1031, then the cut to scene 11), file number = picture + 1000
Once before: scene10.py cast, scene9.py cast A2 A3, host.py (HOW-10.md). PYTHONHASHSEED=0. The great fort stands behind this camera: scene 11 looks the other way."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import scene10 as S, base, bpy, math, inspect, common, numpy as np
import ruin, shoot, actor, flag, green, day, scene9      # those of wall/ before scene45 brings files of the same names
from mathutils import Vector, Matrix
from scipy.interpolate import RectBivariateSpline
sys.path.insert(0,os.path.join(_h,'scene45')); import land45 as L, field, ground as earth; from land45 import Land
import scene11 as E
LOW=-11.; AIR=dict(far=3600.,mist=.0030,high=5.,foot=LOW+.4,low=(.98,.72,.46),mid=(.42,.48,.60),top=(.045,.11,.32),glow=.9,disc=0,cloud=.8,start=14.,mistcol=(.98,.93,.88)); WAY=[(12.6,1.2),(21.,22.),(17.,58.),(30.,110.),(74.,150.)]; sm=E.sm
ENV=lambda k,d: float(os.environ.get(k,d))
# ---- the flag of scene 11
K=.62      # its size here: as long as the old one against the man
def cloth11(t):
    """the cloth of scene 11 at the moment t (the same formula), measured from the top of its pole; before the wind comes it hangs along the pole"""
    z=_Z.setdefault('z',np.load(os.path.join(field._r,'tools','film','startflags.npz'))['chauhan_q']); f=(t*24*.92+300)%959; i=int(f); g=f-i; q=(z[i]*(1-g)+z[i+1]*g).reshape(31,19,3)/8192.; q[...,2]+=960/8192.; q=q*1.55; u,v=np.linspace(0,1,31),np.linspace(0,1,19); U,W=np.linspace(0,1,181),np.linspace(0,1,109); Q=np.stack([RectBivariateSpline(u,v,q[...,c],s=0)(U,W) for c in range(3)],-1)
    P=np.stack([-.045-Q[...,0],-Q[...,1],-.12+Q[...,2]],-1); top=-.16; low=top-float(np.linalg.norm(np.diff(P[0],axis=0),axis=-1).sum())*.985; M=np.stack([np.full(109,-.030),np.zeros(109),top+(low-top)*W],-1); P=P+(M-P[0])[None]*((1-sm(0,.34,U))[:,None,None])
    k=1-sm(41.45,42.75,t)      # 1: no wind yet
    if k>1e-3:
        d=np.diff(P,axis=0); um=(U[1:]+U[:-1])/2; a=np.radians(74)*(1-(1-k)**1.6)*(1-np.exp(-um*7))*(1-.35*(1-k)*um); a=a+.16*k*(1-k)*4*np.sin(um*9-t*9); c,s=np.cos(a)[:,None],np.sin(a)[:,None]; x,zz=-d[...,0],d[...,2]; d=np.stack([-(x*c+zz*s),d[...,1]*(1-.35*k)+.10*k*np.abs(x)*np.sin(um*14+1.)[:,None],zz*c-x*s],-1); P=np.concatenate([P[:1],P[:1]+np.cumsum(d,0)])
    return P
_Z={}
def frame(t,l=None):
    """from the top of scene 11's pole to the top of this one: turned half round, smaller"""
    p,u,l=S.pole(t); M=np.eye(4); M[:3,:3]=np.array(Vector(u).to_track_quat('Z','Y').to_matrix())@np.array(Matrix.Rotation(0,3,'Z')); R=np.array(Vector((0,0,1)).rotation_difference(Vector(u)).to_matrix()); M[:3,:3]=R@np.diag([-K,-K,K]); M[:3,3]=p+u*(l+.02); return M
class Flag:
    def __init__(s,air):
        old=set(bpy.data.objects); E.flag(air,43.); s.kit=[]
        for o in set(bpy.data.objects)-old:
            n=o.name.split('.')[0]
            if n in('pole','knob'): bpy.data.objects.remove(o)
            elif n=='flag': s.o=o; [o.modifiers.remove(m) for m in list(o.modifiers) if False]
            else: s.kit.append(o)
        s.T=np.array(Matrix.Translation((-E.POLE[0],-E.POLE[1],-(E.TOPZ+E.HIGH)))); s.o.matrix_world=Matrix.Identity(4); s.W=s.o.modifiers[0]; s.W.thickness=.003
        for n in s.o.data.materials[0].node_tree.nodes:      # here the sun stands behind it: less of it comes through, or the red turns to orange
            if n.type=='MIX_SHADER' and not n.inputs[0].is_linked and abs(n.inputs[0].default_value-.42)<1e-3: n.inputs[0].default_value=.20
            if n.type=='BSDF_PRINCIPLED' and n.inputs['Sheen Weight'].default_value>.3: n.inputs['Sheen Weight'].default_value=0; n.inputs['Specular IOR Level'].default_value=.05
            if n.type=='MIX':
                for q in n.inputs:
                    if q.type=='RGBA' and not q.is_linked and .30<q.default_value[0]<.50 and q.default_value[1]<.04: q.default_value=tuple(c*k for c,k in zip(q.default_value,(.60,.42,.62,1)))
    def at(s,t): M=frame(t); P=cloth11(t).reshape(-1,3); return P@M[:3,:3].T+M[:3,3]
    def put(s,t,blur):
        d=s.o.data; d.vertices.foreach_set('co',s.at(t).astype('f').ravel())
        if blur: v=(s.at(t+1/96)-s.at(t-1/96))*2; a=d.attributes.get('velocity') or d.attributes.new('velocity','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',v.astype('f').ravel())
        d.update(); import shoot; [shoot.key(o,frame(t-.25/24)@s.T,frame(t)@s.T,frame(t+.25/24)@s.T,blur) for o in s.kit]
TINT=lambda r,n: E.tint(r,n)*np.array((1.34,1.20,1.06))*.94+np.array((.055,.036,.020))      # nearer to the sandstone he stands on
# ---- the far wall: single rough stones in unequal rows, worn pointed teeth, round towers
def farwall(air):
    old=E.TOPZ; E.TOPZ=.4; a=E.stone(air,'farwall'); E.TOPZ=old; r=np.random.default_rng(14); T=E.merlons(r,a); tops=[.55,-.4,-.4,-.4]; bed=LOW-.8
    def tooth(x,y,z,an,lost): 
        if r.random()<lost: return
        o=common.link(bpy.data.objects.new('merlon',T[[0,1,2,4,7,0,3,5,6][int(r.integers(0,9))]])); o.location=(x,y,z-.04); o.rotation_euler=(r.normal(0,.025),r.normal(0,.016),an+r.normal(0,.035)); o.scale=(1,1,r.uniform(.92,1.06))
    def core(pts,z0,z1):
        V=[(*p,z) for z in (z0,z1) for p in pts]; n=len(pts); F=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]+[list(range(n,2*n))]; me=bpy.data.meshes.new('core'); me.from_pydata(V,[],F); me.materials.append(a); me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile((.17,.125,.085,1),2*n).astype('f')); common.link(bpy.data.objects.new('core',me))
    for i in range(4):
        A,B=np.array(WAY[i]),np.array(WAY[i+1]); d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]]); A=A+d*(3.1 if i else 0); ln=np.linalg.norm(B-d*3.1-A); an=math.atan2(d[1],d[0]); big=1+.5*(i>1); C=[];Z=[]      # n looks to the left, to us
        Rz=np.array([[d[0],-d[1],0],[d[1],d[0],0],[0,0,1.]]); H=tops[i]; worn=lambda x: .95*max(0,math.sin(x*.34+i*2.1)-.72)*3.2+.45*max(0,math.sin(x*1.1+i)-.8)
        for z,h in E.courses(np.random.default_rng(80+i),bed,H):
            x=r.uniform(-1,0)
            while x<ln:
                w=(r.uniform(.45,.9) if h<.35 or r.random()<.25 else r.uniform(.85,1.95))*big
                if z+h<H-worn(x+w/2)+.1 and r.random()>.008: p=A+d*(x+w/2)+n*(.50+r.normal(0,.045)); C.append((*p,z+h/2)); Z.append((w/2-.012,.40,h/2-.010))
                x+=w
        C=np.array(C); E.blocks('far',C,np.array(Z),np.tile(Rz,(len(C),1,1)),TINT(r,len(C)),a,r,.040,.030); i and E.blocks('back',C-np.r_[n*1.42,0],np.array(Z),np.tile(Rz,(len(C),1,1)),TINT(r,len(C)),a,r,.040,.030); q=[A+n*.55,A+d*ln+n*.55,A+d*ln-n*1.1,A-n*1.1]; core([tuple(p) for p in q],bed,H-1.5); core([tuple(p) for p in (A+n*.3,A+d*ln+n*.3,A+d*ln-n*1.1,A-n*1.1)],bed,H-.35)
        for x in np.arange(.7,ln-.3,1.16): p=A+d*x+n*.52; worn(x)<.12 and tooth(*p,H,an,.09)
        R0=3.9; HT=1.7+.25*(i%2); C=[];Z=[];Q=[]
        for z,h in E.courses(r,bed,HT):
            f=r.uniform(0,6.28); x=0.; rr=R0+.05*max(0,HT-z)
            while x<2*math.pi-.05:
                w=min(r.uniform(.6,1.5)*big/rr,2*math.pi-x); b=f+x+w/2; x+=w
                if z>HT-1.6 and math.sin(b*2+i)>.90-.1*(z-HT): continue
                C.append((B[0]+(rr-.05)*math.cos(b)+r.normal(0,.02),B[1]+(rr-.05)*math.sin(b)+r.normal(0,.02),z+h/2)); Z.append((.33,w*rr/2-.010,h/2-.010)); Q.append([[math.cos(b),-math.sin(b),0],[math.sin(b),math.cos(b),0],[0,0,1]])
        E.blocks('tower',np.array(C),np.array(Z),np.array(Q),TINT(r,len(C)),a,r,.040,.030); core([(B[0]+(R0-.25)*math.cos(q),B[1]+(R0-.25)*math.sin(q)) for q in np.linspace(0,2*math.pi,40,endpoint=False)],bed,HT-.5)
        for j in range(20): q=j*2*math.pi/20; math.sin(q*2+i)<.82 and tooth(B[0]+(R0-.12)*math.cos(q),B[1]+(R0-.12)*math.sin(q),HT,q+math.pi/2,.08)
    # what grows in the joints and at the foot
    lf=field.leafmat(air); M=[]
    for i in range(3): v,f,c=field.treemesh(70+i); M.append(field.mesh('bush',v*[.8,.8,.55],f,[lf],False,c=c*1.25))
    for i in range(34):
        j=int(r.integers(0,2)); A,B=np.array(WAY[j]),np.array(WAY[j+1]); d=(B-A)/np.linalg.norm(B-A); n=np.array([-d[1],d[0]]); p=A+d*r.uniform(1,np.linalg.norm(B-A)-4)+n*.95; o=common.link(bpy.data.objects.new('bush',M[int(r.integers(0,3))])); o.location=(*p,LOW+10.6*r.random()**1.5); o.rotation_euler=(r.normal(0,.3),r.normal(0,.3),r.uniform(0,6.28)); o.scale=(r.uniform(.10,.24),)*3
# ---- the plain
class Plain(Land):
    """the land of scenes 3, 4 and 11, eleven metres under the wall"""
    def bare(s,x,y): return Land.bare(s,x,y)+LOW
def groves(): return [(-36,48,7,3,dict(neem=2,palash=1),1.),(-62,66,9,5,dict(banyan=1,neem=2),1.05),(8,96,7,4,dict(mango=1,neem=1),1.),(-26,128,10,6,dict(neem=2,palash=1),1.),(-78,118,12,7,dict(neem=2,mango=2),1.1),(-46,158,11,7,dict(palmyra=4,neem=1),1.),(12,150,11,6,dict(banyan=1,mango=1),1.05),(-118,170,16,9,dict(mango=2,neem=2),1.1),(-8,208,15,9,dict(neem=2,palmyra=2),1.1),(-74,236,18,11,dict(neem=2,mango=2),1.1),(52,210,16,8,dict(neem=2,mango=1),1.1),(-170,270,22,12,dict(neem=2,palmyra=2),1.1),(34,300,20,11,dict(neem=2,mango=2),1.1),(-60,350,24,14,dict(neem=2,mango=1),1.1),(-210,430,30,16,dict(neem=2,mango=2),1.1),(90,430,28,14,dict(neem=2,palmyra=1),1.1),(-30,520,34,18,dict(neem=2,mango=2),1.1)]
COAT=[(.62,.56,.46),(.34,.040,.026),(.60,.27,.045),(.55,.50,.42),(.30,.034,.036),(.58,.22,.035),(.64,.60,.52),(.40,.060,.030),(.60,.55,.46),(.33,.045,.030),(.57,.30,.07),(.50,.44,.35)]
class Host(L.Ranks):
    """men in white, red and saffron; those who walk go on, beasts breathe"""
    def __init__(s,air):
        super().__init__(air,0.); z={k:s.z[k] for k in s.z.files}; s.z=z; s.go_=[]
        for n in s.names:
            if n[:4] in('foot','walk'):
                v=z[n+'_v'][0].astype(float)*z[n+'_o'][3]+z[n+'_o'][:3]; c=z[n+'_c'].astype(float).copy(); g=z[n+'_g']; lum=c.mean(1,keepdims=True); k=(g==0)&(v[:,2]>.52)&(v[:,2]<1.44); i=(int(n[4:])*5+(n[0]=='w'))%12; c[k]=np.array(COAT[i])*np.clip(lum[k]/np.median(lum[k]),.55,1.35); z[n+'_c']=c.astype('f4')
    def move(s,t): s.go((t-42.)*24); [setattr(o,'location',(x,y-v*(t-42.),z+(h-z)*min(1,max(0,(t-42.)/2)))) for o,x,y,z,h,v in s.go_]
def host(air,G):
    H=Host(air); r=np.random.default_rng(23); big=[(-21,47,8),(-41,66,-20),(5,70,12),(-13,96,-8),(-52,104,15),(-2,128,0)]; men=[]; horses=[]
    far=lambda x,y,d,q: all((x-a)**2+(y-b)**2>(d+c)**2 for a,b,c in q); busy=[(x,y,3.) for x,y,_ in big]
    for x0,x1,a,b in ((-9,8,112,122),(-66,-44,84,96),(-36,-16,134,146),(-90,-70,140,152)):
        for x,y in field.crowd(r,x0,x1,a,b,(2.,3.2),3.5,.5,.12):
            if far(x,y,1.4,busy): horses.append((x,y)); busy.append((x,y,1.4))
    for x0,x1,a,b in ((-31,-17,27,41),(-14,-4.5,25,38),(-36,-20,49,63),(-16,-4.5,44,60),(2,9,40,60),(-40,-23,72,90),(-19,-4.5,68,88),(2,10,80,104),(-52,-30,100,124),(-26,-5,100,126),(-70,-50,110,136),(-44,-10,150,176),(0,24,140,170),(-100,-60,160,190),(-50,0,196,224)):
        for x,y in field.crowd(r,x0,x1,a,b,(.85,1.55) if a<100 else (1.1,1.7),1.5 if a<100 else 1.9,.34,.12):
            if far(x,y,.6,busy): men.append((x,y))
    walk=[]
    for _ in range(260):
        x,y=-1.2+r.normal(0,1.15),r.uniform(13,150)
        if all((x-a)**2+(y-b)**2>1.2 for a,b in walk): walk.append((x,y))
    G.feet=earth.cKDTree(np.array(men+horses)); H_=lambda x,y: float(G.height(x,y))
    def put():
        for i,(x,y,w) in enumerate(big): H.put('bull%d'%(i%2),31*i,x,y,H_(x,y)-.03,w,(1.,1.07,.95)[i%3])
        for i,(x,y) in enumerate(horses): q=int(r.integers(0,6)); H.put('horse%d'%q,11*q+66*(i%2),x,y,H_(x,y)-.02,math.degrees(math.atan2(-x,y))*.5+r.normal(0,10),r.uniform(.95,1.05))
        for x,y in men: H.put('foot%d'%r.integers(0,12),0,x,y,H_(x,y)-.02,math.degrees(math.atan2(-x,y))*.6+r.normal(0,11),r.uniform(.92,1.06))
        for x,y in walk: q=int(r.integers(0,7)); k=r.uniform(.95,1.05); o=H.put('walk%d'%q,4*int(r.integers(0,6)),x,y,H_(x,y)-.015,r.normal(0,4),k); v=1.28*k; H.go_.append((o,x,y,H_(x,y)-.015,H_(x,y-2*v)-.015,v))
        print('host',len(men),'walk',len(walk),'horses',len(horses))
    return H,put
def world():
    """sky, sun, land, wall and host in place of the old ones"""
    air=field.Air(S.SUN,**AIR); air.t=42.; air.world(); common.light('SUN',ENV('POWER',8.2),(1,.70,.40),tuple(S.SUN*50),(0,0,0),math.radians(.7)); farwall(air)
    G=Plain(11,(-400.,16.),None,wind=(1.,.25,0),fore=0.); G.hill=None; H,put=host(air,G); wx=lambda y: np.interp(y,[1.5,22,58,110,150],[13,21,17,30,74]); G.path=lambda x,y: np.exp(-((np.asarray(x,float)+1.2+.8*np.sin(np.asarray(y)*.05))/1.9)**4)*sm(8,16,y)*sm(190,150,y)*.95
    G.build(air,42.,(-2.,-6.),groves(),lambda x,y: (y>.9)&(x<wx(y)-1.2)&(np.abs(x)<70+.9*y),((6,80,2.5,0),(80,230,.75,1),(230,620,.085,2)),view=(math.pi-1.1,math.pi+1.1),rocks=.7,near=100,ranges=90.,live=False,each=2,avoid=lambda x,y,g: abs(x+1)<4+g*.4 and y<190); put()
    for o in bpy.data.objects:
        if o.name.startswith('range'): o.location.z=LOW
    L.banks(air,[(-30,84,LOW+.2,190,5.5,.30),(-20,150,LOW+.4,300,9,.42),(-60,260,LOW+1,560,14,.52),(0,480,LOW+2.,1100,24,.62),(-40,900,LOW+4.,2400,46,.66)],42.,4)
    import green; g=green.Plants(tuple(S.SUN),S.CFG,S.CFG['dist']); r=np.random.default_rng(5); Q=np.array([(-1.25,.55,-.02),(-1.18,-.30,-.06),(1.27,.75,-.03),(-1.32,.10,-.25),(.62,-.34,-.10),(-.45,-.36,-.10),(1.30,-.33,-.12),(.55,-.40,-.13),(2.28,-.18,-.05),(3.1,-.18,.44),(1.55,-.22,-.08),(-.95,.92,-.03),(.85,.94,-.03),(-1.7,-.62,-.28)]); green.scatter(g.short+g.tall[:1],Q,r.uniform(.45,.95,len(Q)),6,.25); return air,H
S.world10b=world; S.Flag10b=Flag
q=inspect.getsource(S.build)
def cut(q,a,b,new): i=q.index(a); j=q.index(b,i); return q[:i]+new+q[j:]
q=cut(q,"shoot.evening(BEAR","b_=common.light","AIR_,HOST_=world10b(); "); q=cut(q,"ruin.land(SUN,CFG,-11.)","    A=actor.Actor('rider10'","\n"); q=cut(q,"Fl=flag.Flag('flag10.npz')","; P=pole_mesh()","Fl=Flag10b(AIR_)"); q=cut(q,"    # his host on the plain, spears up","    def climb(t,blur):",""); a="        climb(t,blur); A.put(t,blur);"; assert a in q; q=q.replace(a,"        HOST_.move(t); climb(t,blur); A.put(t,blur);")
exec(q,S.__dict__); S.EXPO=ENV('EXPO',.05)
if __name__=='__main__': import shoot; shoot.film(10)
