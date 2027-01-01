"""Toradar: the long Indian matchlock.  Built along -Y from the butt (y=0); x right of the barrel is negative (his right)."""
import bpy, math
import numpy as np
from mathutils import Vector
from skin import NT
import common
def loft(name,sec,mat,closed=True,cap=True,smooth=True,uvscale=1):
    """sec: list of (n,3) rings"""
    S=np.array(sec); m,n=S.shape[:2]; V=S.reshape(-1,3); F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n if closed else n-1)]
    if cap: F+= [tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); me.update(); 
    if smooth: me.shade_smooth()
    me.materials.append(mat); o=common.link(bpy.data.objects.new(name,me))
    uv=me.uv_layers.new(name='UVMap'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S.mean(1),axis=0),axis=1))]; per=np.linalg.norm(np.diff(np.vstack([S[0],S[0][:1]]),axis=0),axis=1).sum()
    U=[]
    for j in range(m-1):
        for i in range(n if closed else n-1): U+=[(i/n*per,d[j]),((i+1)/n*per,d[j]),((i+1)/n*per,d[j+1]),(i/n*per,d[j+1])]
    if cap: U+=[(0,0)]*(2*n)
    uv.data.foreach_set('uv',np.array(U,'f').ravel()); return o
def circ(r,n=48,sq=0,rz=None):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return np.stack([np.cos(a)*r,np.sin(a)*(rz or r)],1)
def poly(k,r,n=48,a0=0):
    """regular k-corner, sampled at n points"""
    a=np.linspace(0,2*np.pi,n,endpoint=False)+a0; q=np.pi/k; rr=r*np.cos(q)/np.cos((a-a0+q*0)%(2*q)-q); return np.stack([np.cos(a)*rr,np.sin(a)*rr],1)
def tube(name,pts,r,mat,n=20,close=False):
    p=np.array(pts,float); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; up=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); u=np.cross(up,T[0]); u/=np.linalg.norm(u); S=[]
    r=np.broadcast_to(r,len(p))
    for i in range(len(p)):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); a=np.linspace(0,2*np.pi,n,endpoint=False); S.append(p[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    return loft(name,S,mat,cap=not close)
def rope(name,pts,r,mat,pitch=None,strands=3):
    p=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(20,int(d[-1]/(r*.55))); t=np.linspace(0,d[-1],n); p=np.stack([np.interp(t,d,p[:,k]) for k in range(3)],1)
    k=np.ones(5)/5
    for c in range(3): p[2:-2,c]=np.convolve(p[:,c],k,'valid')
    T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; u=np.cross(T[0],[.3,.5,.8]); u/=np.linalg.norm(u); U=[];Wv=[]
    for i in range(n): u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); U.append(u); Wv.append(np.cross(T[i],u))
    U=np.array(U);Wv=np.array(Wv); o=[]; pitch=pitch or r*7
    for s in range(strands):
        a=2*np.pi*(t/pitch+s/strands); o.append(tube(name+str(s),p+r*.52*(np.cos(a)[:,None]*U+np.sin(a)[:,None]*Wv),r*.56,mat,10))
    return o
# ---------- materials
def wood():
    N=NT(bpy.data.materials.new('wood')); P=N.add('ShaderNodeTexCoord').outputs[3]
    w=N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':N.scale(P,(1,.12,1)),'Scale':9,'Detail':3}).outputs[1],(.05,.02,.05))},operation='ADD').outputs[0]
    g=N.noise(N.scale(w,(1,.035,1)),260,8,.65); g2=N.noise(N.scale(w,(1,.05,1)),60,5,.6); por=N.noise(N.scale(P,(1,.02,1)),900,2,.5)
    c=N.ramp(N.math('ADD',N.math('MULTIPLY',g,.55),N.math('MULTIPLY',g2,.45)),[(.30,(.030,.012,.006)),(.45,(.085,.034,.015)),(.56,(.17,.075,.032)),(.72,(.28,.135,.06))])
    c=N.mix(N.rng(por,.60,.70,0,.7),c,(.012,.006,.004))
    geo=N.add('ShaderNodeNewGeometry'); wear=N.math('MULTIPLY',N.rng(geo.outputs[7],.505,.56,0,1,True),N.rng(N.noise(P,40,5),.38,.62)); c=N.mix(N.math('MULTIPLY',wear,.7),c,(.36,.20,.10))
    grime=N.rng(N.noise(P,18,5,.65),.45,.72,0,.65); c=N.mix(grime,c,N.mix(1,c,(.35,.30,.28),'MULTIPLY'))
    sc=N.add('ShaderNodeTexWave',{'Vector':N.scale(w,(1,.6,1)),'Scale':19,'Distortion':9,'Detail':3}).outputs[1]; scr=N.math('MULTIPLY',N.rng(sc,.0,.02,1,0),N.rng(N.noise(P,30,2),.55,.65)); c=N.mix(N.math('MULTIPLY',scr,.5),c,(.30,.19,.11))
    h=N.math('SUBTRACT',N.math('MULTIPLY',g,.6),N.math('ADD',N.rng(por,.6,.7,0,.5),N.math('MULTIPLY',scr,.6)))
    r=N.math('ADD',.46,N.math('MULTIPLY',grime,.30)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':r,'Normal':N.bump(h,.0007,.7),'Coat Weight':.04,'Coat Roughness':.35,'Specular IOR Level':.35})); return N.m
def iron(name='iron',rust=.5,col=(.20,.19,.185)):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]
    n=N.noise(P,60,7,.7); n2=N.noise(P,420,5,.7); L=N.noise(N.scale(P,(1,.05,1)),700,3)
    ru=N.math('MULTIPLY',N.rng(N.math('ADD',N.math('MULTIPLY',n,.65),N.math('MULTIPLY',n2,.35)),.49,.60,0,1,True),rust)
    c=N.mix(N.rng(n2,.35,.7),tuple(x*.55 for x in col),col); c=N.mix(ru,c,N.mix(n2,(.045,.020,.011),(.17,.075,.035)))
    geo=N.add('ShaderNodeNewGeometry'); wear=N.rng(geo.outputs[7],.51,.57,0,.8,True); c=N.mix(wear,c,(.42,.41,.40))
    r=N.math('ADD',N.math('ADD',.38,N.math('MULTIPLY',L,.20)),N.math('MULTIPLY',ru,.40)); h=N.math('SUBTRACT',N.math('MULTIPLY',L,.25),N.math('MULTIPLY',N.math('MULTIPLY',n2,ru),1.2))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':N.math('SUBTRACT',1,N.math('MULTIPLY',ru,.85)),'Roughness':r,'Normal':N.bump(h,.0004,.6)})); return N.m
def brass(name='brass',pattern=True,scale=1):
    """engraved: rows of leaves between beaded lines, black in the cuts"""
    N=NT(bpy.data.materials.new(name)); uv=N.add('ShaderNodeUVMap').outputs[0]; P=N.add('ShaderNodeTexCoord').outputs[3]
    n=N.noise(P,90,6,.7); n2=N.noise(P,700,4,.6); c=N.mix(N.rng(n,.35,.65),(.30,.175,.05),(.62,.40,.14)); h=N.math('MULTIPLY',n2,.12); dirt=N.rng(n,.52,.68,0,.7)
    if pattern:
        s=N.add('ShaderNodeSeparateXYZ',{0:uv}).outputs; k=N.math('MULTIPLY',s[0],2*math.pi/.0085*scale); y=N.math('MULTIPLY',s[1],2*math.pi/.0085*scale)
        # leaf lattice from two sine waves (soft almond shapes)
        a=N.math('MULTIPLY',N.math('SINE',N.math('ADD',N.math('MULTIPLY',k,.5),N.math('MULTIPLY',N.math('SINE',y),.9))),N.math('SINE',N.math('MULTIPLY',y,.5))); a=N.math('ABSOLUTE',a)
        cutl=N.rng(a,.16,.30,1,0,True); vein=N.rng(N.math('ABSOLUTE',N.math('SUBTRACT',a,.72)),.0,.07,.7,0,True); g=N.math('MAXIMUM',cutl,vein)
        h=N.math('SUBTRACT',h,g); dirt=N.math('MAXIMUM',dirt,N.math('MULTIPLY',g,.85))
    c=N.mix(dirt,c,(.030,.020,.012)); r=N.math('ADD',.26,N.math('MULTIPLY',dirt,.45)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':N.math('SUBTRACT',1,N.math('MULTIPLY',dirt,.6)),'Roughness':r,'Normal':N.bump(h,.0005,.9)})); return N.m
def leather(name='leather',col=(.10,.042,.020)):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]
    v=N.add('ShaderNodeTexVoronoi',{'Vector':P,'Scale':620},feature='DISTANCE_TO_EDGE').outputs[0]; ce=N.rng(v,0,.25,0,1,True); n=N.noise(P,45,6,.65); cr=N.add('ShaderNodeTexVoronoi',{'Vector':N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':60}).outputs[1],(.02,)*3)},operation='ADD').outputs[0],'Scale':90},feature='DISTANCE_TO_EDGE').outputs[0]
    cra=N.math('MULTIPLY',N.rng(cr,0,.05,1,0,True),N.rng(n,.42,.62)); geo=N.add('ShaderNodeNewGeometry'); wear=N.math('MULTIPLY',N.rng(geo.outputs[7],.505,.55,0,1,True),N.rng(n,.35,.6))
    c=N.mix(N.rng(n,.35,.68),tuple(x*.45 for x in col),tuple(x*1.7 for x in col)); c=N.mix(N.math('MULTIPLY',cra,.7),c,tuple(x*.25 for x in col)); c=N.mix(N.math('MULTIPLY',wear,.8),c,(.30,.17,.09))
    h=N.math('SUBTRACT',N.math('MULTIPLY',ce,.35),cra); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.math('ADD',.36,N.math('MULTIPLY',n,.35)),'Normal':N.bump(h,.0005,.8)})); return N.m
def cord(name='cord',col=(.42,.31,.18)):
    N=NT(bpy.data.materials.new(name)); uv=N.add('ShaderNodeUVMap').outputs[0]; f=N.add('ShaderNodeTexWave',{'Vector':uv,'Scale':330,'Distortion':2,'Detail':2},bands_direction='DIAGONAL').outputs[1]; n=N.noise(N.add('ShaderNodeTexCoord').outputs[3],80,5)
    c=N.mix(N.rng(n,.35,.65),tuple(x*.55 for x in col),col); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9,'Normal':N.bump(f,.0006,.8),'Sheen Weight':.3})); return N.m
def ember():
    """a glowing cord end: hottest near the tip, towards the cord it dies away into black char and grey ash; ash flakes lie on the glow"""
    N=NT(bpy.data.materials.new('ember')); P=N.add('ShaderNodeTexCoord').outputs[3]; uv=N.attr('along').outputs['Fac']; n=N.noise(P,420,5,.62); a=N.noise(P,1300,4,.65); f=N.add('ShaderNodeLayerWeight',{'Blend':.5}).outputs[1]
    h=N.math('ADD',uv,N.math('MULTIPLY',N.math('SUBTRACT',n,.5),.55)); hot=N.rng(h,.30,.62,0,1,True); c=N.ramp(N.math('MULTIPLY',hot,N.rng(n,.30,.70,.45,1)),[(.05,(.35,.012,.002)),(.45,(1,.13,.015)),(.95,(1,.46,.10))])
    e=N.math('MULTIPLY',N.math('MULTIPLY',hot,N.rng(n,.30,.68,3.5,15)),N.rng(f,.25,.95,1,.25)); e=N.math('MULTIPLY',e,N.rng(a,.50,.66,1,.22)); ash=N.mix(N.rng(h,.05,.40),(.16,.13,.10),N.mix(N.rng(a,.42,.62),(.045,.038,.033),(.40,.37,.34)))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':ash,'Roughness':.95,'Emission Color':c,'Emission Strength':e,'Normal':N.bump(N.math('ADD',n,a),.0009,.9)})); return N.m
def bevel(o,w,seg=2):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(35); m.harden_normals=False; return o
def box(name,c,size,mat,b=.001,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=name; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot: o.rotation_euler=rot
    o.data.materials.append(mat); return bevel(o,b,3)
LEN=1.72; LOCK=.40
def build():
    """returns the parent empty; put it at the butt with -Y to the target"""
    W,I,B=wood(),iron(),brass(); D=iron('dark',.35,(.13,.125,.12)); S=brass('brass_plain',False); O=[]
    y=lambda s:-s
    # barrel: eight-sided at the breech, round to the front, a swelling at the muzzle
    prof=[(LOCK+.015,.0165,8),(LOCK+.02,.0172,8),(LOCK+.22,.0155,8),(LOCK+.235,.0165,8),(LOCK+.25,.0165,8),(LOCK+.262,.0142,0),(1.1,.0128,0),(1.62,.0116,0),(1.655,.0122,0),(1.675,.0160,0),(1.70,.0182,0),(1.715,.0175,0),(1.72,.0150,0),(1.72,.0072,0),(1.60,.0070,0)]
    sec=[]
    for s,r,k in prof:
        q=poly(8,r/math.cos(math.pi/8)*.98,64,math.pi/8) if k else circ(r,64); sec.append(np.c_[q[:,0],np.full(64,y(s)),q[:,1]])
    o=loft('barrel',sec,D,cap=False); bevel(o,.0006); O.append(o)
    # stock: slim and straight, five-sided at the butt, rounder under the barrel
    n=64
    def sect(s):
        t=np.linspace(0,2*np.pi,n,endpoint=False); 
        w=np.interp(s,[0,.02,.12,.30,.38,.46,.60,1.0,1.58,1.60],[.0165,.0180,.0170,.0155,.0185,.0200,.0180,.0160,.0140,.0125]); top=np.interp(s,[0,.20,.34,.40,.415,.42,1.6],[.004,.006,.010,.0165,.0165,.002,.0015]); bot=np.interp(s,[0,.01,.12,.28,.35,.44,.62,1.0,1.58,1.6],[-.052,-.055,-.049,-.037,-.036,-.036,-.030,-.026,-.0215,-.018])
        ex=np.interp(s,[0,.35,.5,1.5],[3.2,3.0,2.5,2.2]); c=np.cos(t);q=np.sin(t); x=w*np.sign(c)*np.abs(c)**(2/ex); zz=np.sign(q)*np.abs(q)**(2/ex); z=(top+bot)/2+(top-bot)/2*zz
        k=np.interp(s,[0,.25,.4],[1,1,0]); x=x*(1-k*.35*np.clip((zz+.2),0,1)); return np.c_[x,np.full(n,y(s)),z]
    ss=np.unique(np.r_[np.linspace(0,.03,8),np.linspace(.03,.5,60),np.linspace(.5,1.59,66),1.6]); o=loft('stock',[sect(s) for s in ss],W); O.append(o)
    # butt plate of brass and iron side plates with the match lock
    p=[sect(0)*(1.03,1,1.03)+(0,d,.0007) for d in (.0045,.004,0,-.012)]; p[0]=p[0]*(.93,1,.96)+(0,.0012,-.0008); o=loft('butt',p,B); O.append(o)
    for sx in (-1,1):
        o=box('plate',(sx*.0192,y(.415),-.012),(.0024,.155,.022),I,.0008); O.append(o)
        for s in (.35,.48): 
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.0038,segments=20,ring_count=10,location=(sx*.0204,y(s),-.012)); q=bpy.context.object; q.scale=(.5,1,1); q.data.materials.append(S); q.data.shade_smooth(); O.append(q)
    # slot and serpentine: rises in front of the breech, holds the burning cord, bent back towards the pan on the right
    a=np.linspace(0,1,30); sp=np.c_[-.004-0.012*a**1.5,y(LOCK-.045)-.03*np.sin(a*2.4)*1.2-.012*a,.012+.047*np.sin(a*1.75)]
    O.append(tube('serpent',sp,np.interp(a,[0,.6,.9,1],[.0042,.0034,.0028,.0034]),I,14)); tip=sp[-1]
    O+= [box('jaw',tuple(tip+[dx,-.004,.002]),(.0016,.014,.012),I,.0004) for dx in (-.0048,.0048)]
    match=[tip+[0,-.012,-.008],tip+[0,-.004,.0],tip+[0,.010,.004],tip+[-.004,.030,-.006],np.array([-.021,-.330,.006]),np.array([-.0225,-.318,-.022]),np.array([-.012,-.312,-.0405]),np.array([.012,-.306,-.0405]),np.array([.0225,-.300,-.020]),np.array([.018,-.296,.008]),np.array([.0,-.290,.0165]),np.array([-.019,-.284,.004]),np.array([-.026,-.280,-.030]),np.array([-.030,-.276,-.085]),np.array([-.027,-.270,-.150])]
    O+=rope('match',spline(match,80),.0032,cord()); O.append(tube('ember',[tip+[0,-.0215,-.0135],tip+[0,-.017,-.0115],tip+[0,-.0115,-.008]],[.0022,.0034,.0036],ember(),14))
    # pan and its cover on the right
    O.append(box('pan',(-.024,y(LOCK+.045),.004),(.018,.030,.007),I,.0015)); O.append(box('lid',(-.026,y(LOCK+.066),.0095),(.016,.022,.0022),I,.0007,(0,0,.5)))
    # long trigger bar below
    tb=np.array([[0,y(.375),-.034],[0,y(.372),-.044],[0,y(.36),-.052],[0,y(.33),-.056],[0,y(.29),-.055],[0,y(.262),-.058]]); O.append(tube('trigger',spline(tb,30),np.interp(np.linspace(0,1,30),[0,1],[.0032,.0024]),I,12))
    # back sight (the tall rounded block of the toradar) and front bead
    q=[]
    for k,(h,w,l) in enumerate([(0,.012,.030),(.008,.0115,.028),(.017,.009,.020),(.022,.006,.011),(.0235,.003,.005)]): e=circ(1,40); q.append(np.c_[e[:,0]*w,y(LOCK+.045)+e[:,1]*l*.55,np.full(40,.0145+h)])
    O.append(loft('sight',q,D)); O.append(box('notch',(0,y(LOCK+.028),.0350),(.0018,.010,.004),iron('black',0,(.01,.01,.01)),.0002)); O.append(box('bead',(0,y(1.69),.0195),(.0016,.012,.006),S,.0006))
    # bands round barrel and stock
    for s,wd in ((.505,.022),(.74,.018),(.98,.018),(1.26,.018),(1.55,.024)):
        rb=float(np.interp(s,[p[0] for p in prof[:9]],[p[1] for p in prof[:9]])); b=sect(s); g=.0012
        # outline: barrel above, wood below -> hull of both
        import cloth
        pts=np.vstack([circ(rb+g,64),b[:,[0,2]]*(1+g/.018)]); hb=cloth.ring(cloth.hull(pts),72); L=[]
        for d,e in ((-.5,-.0004),(-.49,.0006),(-.40,.0009),(-.38,.0),(.38,.0),(.40,.0009),(.49,.0006),(.5,-.0004)): c=hb.mean(0); L.append(np.c_[(hb-c)*(1+e/.018)+c,np.full(72,y(s+d*wd))][:,[0,2,1]])
        O.append(loft('band',L,B,cap=False))
    O.append(tube('ramrod',[(0,y(.62),-.0335),(0,y(1.0),-.0295),(0,y(1.56),-.0232),(0,y(1.665),-.0205)],[.0036,.0036,.0036,.0044],W,14))
    E=bpy.data.objects.new('gun',None); common.link(E)
    for o in O: o.parent=E
    return E
def spline(p,n):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def rest(x,y,z,ground=0):
    """the fork: wooden pole with an iron fork, spike in the earth; leans a little"""
    W,I,S=wood(),iron('forkiron',.6),brass('ringbrass',True); O=[]; top=np.array([x,y,z-.030]); foot=np.array([x+.03,y-.10,ground]); ax=(top-foot)/np.linalg.norm(top-foot); h=np.linalg.norm(top-foot)
    k=np.linspace(0,1,40); wob=np.sin(k*7)*.002; ps=foot+ax*(k[:,None]*(h-.055)+.0)+np.c_[wob,np.zeros(40),np.zeros(40)]; O.append(tube('pole',ps,np.interp(k,[0,1],[.0125,.0150]),W,24))
    O.append(tube('socket',[top-ax*.115,top-ax*.110,top-ax*.055,top-ax*.045,top-ax*.018],[.0155,.0172,.0165,.013,.0075],I,24)); O.append(tube('ring',[top-ax*.122,top-ax*.119,top-ax*.110,top-ax*.107],[.0165,.0185,.0185,.0165],S,24))
    a=np.linspace(-1,1,41); F=np.c_[a*0,a*0,a*0]; f=np.stack([np.sign(a)*np.abs(np.sin(a*1.35))**.8*.031,0*a,-.018+.062*np.abs(a)**2.2],1); f[:,0]+=np.sign(a)*np.where(np.abs(a)>.85,(np.abs(a)-.85)*.05,0); O.append(tube('fork',top+f+[0,0,.004],np.interp(np.abs(a),[0,.8,1],[.0062,.0046,.0030]),I,14)); return O
