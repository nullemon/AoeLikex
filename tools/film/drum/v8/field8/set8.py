"""The one field of two thousand years (trailer 8, part B): camera, land, river, hill, six lights. The camera never moves; right in the picture is -X, into the picture is -Y.
Land and light of a century (1 to 6) are drawn once, as a still with depth: see draw8.py."""
import sys,os,math; H_=os.path.dirname(os.path.abspath(__file__)); D_=os.path.join(H_,'..','..'); sys.path[:0]=[H_,os.environ['SCENE2'],D_,os.path.join(D_,'..','men','scripts')]
import mh, field, common, bpy, numpy as np, ground as earth, fort
from ground import noise,rough,sm
from skin import NT
from mathutils import Matrix, Vector
from scipy.spatial import cKDTree
D=np.pi/180; EYE=np.array([0.,0.,12.15]); PITCH=-4.2; LENS=30.; TOP=10.
# sun: degrees to the right of the middle of the picture, height; its light, its strength; the sky
LIGHT={1:dict(az=-21,el=3.2,col=(1.,.56,.34),e=5.5,ang=.9,air=dict(low=(.86,.52,.38),mid=(.50,.42,.50),top=(.13,.19,.38),far=1500.,mist=.0048,high=3.0,glow=1.05,disc=26.,cloud=.45,patch=.8)),
 2:dict(az=-62,el=21,col=(1.,.86,.66),e=6.2,ang=.6,air=dict(low=(.72,.66,.58),mid=(.36,.50,.68),top=(.07,.17,.42),far=2200.,mist=.0026,high=5.,glow=.55,disc=0.,cloud=.55,patch=.6)),
 3:dict(az=-34,el=58,col=(1.,.95,.86),e=7.2,ang=.5,air=dict(low=(.62,.70,.78),mid=(.22,.43,.76),top=(.035,.13,.42),far=2600.,mist=.0012,high=8.,glow=.25,disc=0.,cloud=.95,patch=.4,mistcol=(1.,.96,.90))),
 4:dict(az=124,el=22,col=(1.,.74,.44),e=7.6,ang=.6,air=dict(low=(.80,.66,.46),mid=(.38,.46,.60),top=(.08,.16,.36),far=2400.,mist=.0016,high=7.,glow=.6,disc=0.,cloud=.8,patch=.5)),
 5:dict(az=43,el=11,col=(1.,.60,.30),e=6.2,ang=.8,air=dict(low=(.95,.60,.30),mid=(.58,.44,.38),top=(.17,.19,.30),far=1500.,mist=.0034,high=7.,glow=.85,disc=0.,cloud=.6,patch=.6)),
 6:dict(az=-.5,el=2.6,col=(1.,.40,.15),e=5.6,ang=.9,air=dict(low=(1.05,.42,.15),mid=(.50,.25,.23),top=(.085,.085,.19),far=1700.,mist=.0034,high=6.,glow=1.0,disc=24.,cloud=.85,patch=.7))}
def sun(c): q=LIGHT[c]; a,e=q['az']*D,q['el']*D; return np.array([-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])
def air(c,t=0.): A=field.Air(sun(c),foot=-.5,**{'start':26.,**LIGHT[c]['air']}); A.t=t+40*c; return A
RIVER=np.array([(420,-330),(290,-250),(190,-196),(118,-172),(62,-172),(18,-190),(-30,-222),(-100,-256),(-200,-290),(-330,-330),(-520,-420)],float); WIDE=21.
_u=np.linspace(0,1,len(RIVER)); from scipy.interpolate import PchipInterpolator as _I; _v=np.linspace(0,1,1600); RL=np.c_[_I(_u,RIVER[:,0])(_v),_I(_u,RIVER[:,1])(_v)]; RT=cKDTree(RL)
FORT=(-158.,-485.,-4.)
_F=[]
def hill():
    if not _F: _F.append(fort.Fort(FORT,203.,1.06,0.))
    return _F[0]
def river(x,y): X,Y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); return RT.query(np.c_[X.ravel(),Y.ravel()])[0].reshape(X.shape)/(WIDE*(.8+.45*noise(X,Y,40,5)))
def rise(x,f):
    """the knoll on which he stands: broad at the left, falling away to the right and to the front"""
    e=3.9+.55*np.clip(x,-3,5)*(x>0)+.5*(noise(x,f,2.3,9)-.5); e=np.where(x<0,3.9+1.25*x,e); q=np.clip((f-e)/17.,0,1); return TOP*(1-q**.78)*(1-q*q*(3-2*q)*.35)
def bare(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); f=-y; z=np.where(f<26,rise(x,np.maximum(f,-50)),0.); z=z+.9*(rough(x,y,70,3,3)-.5)*sm(24,60,f); b=river(x,y); z=z*sm(1.0,2.2,b)-3.0*sm(1.30,.62,b); return z+hill().land(x,y)*sm(1.1,2.0,b)+6*sm(900,2000,f)*(1+rough(x,y,300,4,2))
WALL=[(-20.,-141.),(-34.,-134.),(-58.,-122.),(-76.,-113.),(-96.,-103.),(-118.,-92.)]      # the line of the great wall, its towers; the breach lies between the second and the third
def road(x,y): return .85*sm(4.5,1.5,np.abs(np.asarray(x,float)*.35+np.asarray(y,float)*.14+17.+2.2*np.sin(np.asarray(y)*.06)))*sm(-20,-34,np.asarray(y,float))
LUSH={1:.80,2:.68,3:.36,4:.52,5:.46,6:.36}
def lawn(c): return earth.Ground(bare,seed=3,path=road if c>1 else None,lush=LUSH[c],relief=.8)
def cone(x,y,w=35.): return (np.abs(np.degrees(np.arctan2(-np.asarray(x),-np.asarray(y))))<w)&(np.asarray(y)<-2)
def wallside(x,y): return (np.asarray(x)<-17)&(np.abs((np.asarray(y)+141)-(-(np.asarray(x)+20))*.478)<6.)
def water(A):
    """still water with long small waves; it carries the light of the sky"""
    N=NT(bpy.data.materials.new('river')); P=N.add('ShaderNodeNewGeometry').outputs[0]; n=N.noise(N.scale(P,(.9,.35,1)),.5,5,.6); n2=N.noise(N.scale(P,(1.,.45,1)),.06,4,.6); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.020,.030,.028),'Roughness':N.rng(n2,.35,.65,.05,.20),'IOR':1.33,'Specular IOR Level':.75,'Normal':N.bump(n,.35,.35)})); A.veil([N.m]); w=np.linspace(-1.35,1.35,9); T=np.gradient(RL,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; n_=np.c_[-T[:,1],T[:,0]]; P_=RL[:,None]+n_[:,None]*(w*WIDE*1.15)[None,:,None]; common.link(bpy.data.objects.new('river',field.mesh('river',np.concatenate([P_,np.full(P_.shape[:2]+(1,),-1.25)],-1).reshape(-1,3),field.quads(len(RL),9),[N.m])))
def bareground(G,A=None,mat=None,coarse=1):
    """the land as a net that is fine where one looks from: for the still, and (coarse) as the floor that takes the shadows of the people"""
    if A: G.mesh(A,(0.,1.),-42*D,42*D,rmax=3800,near=70,nr=900//coarse,na=900//coarse); return
def plants(c,A,G,quick=False):
    dry=c>=3; area=lambda x,y: cone(x,y)&(river(x,y)>1.25)&~((c>=4)&wallside(x,y))&(np.hypot(np.asarray(x)-FORT[0],np.asarray(y)-FORT[1])>300)
    if not quick: G.grass(A,0.,(0.,0.),area,rings=((0,8,34,0),),tallness=.50)
    G.grass(A,0.,(0.,0.),area,rings=((8,26,6,0),(26,95,2.1,0),(95,230,.55,1),(230,620,.07,2)) if not quick else ((3,10,8,0),(26,95,.5,1)),tallness=1. if c<3 else .8)
    G.stones(A,(0.,0.),lambda x,y: cone(x,y)&(river(x,y)>1.1),far=150,much=.5)
    g=[(135,-118,16,4,{'neem':2,'mango':2,'banyan':1},1.0),(120,-262,40,9,{'neem':2,'mango':3,'palmyra':2},1.),(70,-242,18,4,{'palmyra':3,'date':1},1.),(20,-272,22,5,{'neem':1,'mango':2,'scrub':2},1.),(230,-300,60,14,{'banyan':1,'neem':3,'mango':3},1.1),(40,-380,80,16,{'neem':3,'mango':3,'palmyra':2},1.1),(150,-480,110,26,{'neem':3,'mango':3,'banyan':1,'palmyra':1},1.15),(300,-620,160,34,{'neem':3,'mango':3},1.2),(-60,-800,200,30,{'neem':3,'mango':3},1.2),(-300,-330,60,10,{'neem':3,'mango':2},1.1),(-20,-243,10,3,{'date':2,'scrub':3},.9)]
    if c==1: g+=[(64,-118,10,3,{'neem':2,'mango':1},1.05),(-70,-170,16,5,{'mango':2,'neem':1,'palmyra':2},1.),(-116,-214,26,8,{'mango':2,'neem':2},1.),(-45,-262,14,4,{'neem':1,'palmyra':2},1.)]
    if c==2: g+=[(64,-118,10,2,{'neem':2,'mango':1},1.05),(-78,-176,14,4,{'mango':2,'neem':1,'palmyra':2},1.),(-116,-214,26,6,{'mango':2,'neem':2},1.)]
    if c==3: g+=[(66,-120,8,2,{'neem':2},1.),(-116,-214,26,5,{'mango':2,'neem':2,'palmyra':2},1.)]
    if c>=4: g=[(x,y,r,max(1,int(n*.7)),m,s) for x,y,r,n,m,s in g]
    bare_hill=[(FORT[0]+x,FORT[1]+y,r,n,{'neem':2,'scrub':4,'mango':1},s) for x,y,r,n,s in ((60,90,30,10,.9),(-20,120,34,12,.9),(-90,70,30,10,.9),(20,30,40,14,.8),(-40,10,40,14,.8))] if c<4 else []
    G.trees(A,g,avoid=lambda x,y,q: river(x,y)<1.5)
    if bare_hill:
        H=hill(); keep=G.height; G.height=lambda x,y: bare(x,y)+1.; G.trees(A,bare_hill,seed=9); G.height=keep
def cliffs(c,A):
    """before the fort: the bare hill of rock; afterwards the fortress on it"""
    F=hill()
    if c>=4: F.build(A)
    else:
        m=F.rock(A); F.cliffs(m); F.slope(m); F.scree(m,A)
        a,r=np.meshgrid(np.linspace(-np.pi,np.pi,260),np.linspace(0,1,70),indexing='ij'); rt=F.ring(np.degrees(a[:,0]))[0][:,None]-2; zt=F.ring(np.degrees(a[:,0]))[1][:,None]; R=rt*r; X,Y=R*np.cos(a),R*np.sin(a); Z=zt*(r**3)+(1-r**3)*(50+26*(1-r**2)*(.55+.9*rough(X,Y,46,77,4)))+5*(rough(X,Y,15,78,4)-.5)*(1-r**4); F.put('crown',np.stack([X,Y,Z],-1).reshape(-1,3),field.quads(260,70),m,True,rock=np.clip(.35+.5*(rough(X,Y,20,79,3)-.4),0,1).ravel(),grass=np.full(X.size,.62),way=np.zeros(X.size))
    F.ranges(A)
def lights(c,k=1.):
    q=LIGHT[c]; common.light('SUN',q['e']*k,q['col'],tuple(sun(c)*50),(0,0,0),q['ang']*D)
def look(w,spp,noise_=.02):
    p=PITCH*D; o=common.camera(tuple(EYE),tuple(EYE+[0,-math.cos(p),math.sin(p)]),LENS); o.data.clip_end=9000; o.data.clip_start=.2; s=common.setup((w,round(w*9/16/2)*2),spp,noise_); c=s.cycles; c.max_bounces=5; c.transparent_max_bounces=16; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False; s.cycles_curves.shape='RIBBONS'; return s
def project(P,w=1920):
    """from the field to the picture: column, row, depth"""
    P=np.asarray(P,float)-EYE; p=PITCH*D; f=-P[...,1]*math.cos(p)+P[...,2]*math.sin(p); u=P[...,2]*math.cos(p)+P[...,1]*math.sin(p); k=LENS/36*w; return w/2-P[...,0]/f*k,w*9/32-u/f*k,f

FLY=80.      # the rise after the sixth century: the camera leaves the field at picture 72 and climbs
def fly(k,cam=None):
    """sets the camera of picture k of the rise (before 72 it stands still); also project() follows"""
    global EYE,PITCH
    t=max(0.,(k-72)/24.); q=t/2.; e=q**2.3; EYE=np.array([-6.*e,10.*e,12.15+FLY*e]); PITCH=-4.2-46.*q**1.9
    o=cam or bpy.context.scene.camera
    if o is not None:
        p=PITCH*D; o.location=tuple(EYE); d=Vector((0,-math.cos(p),math.sin(p))); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
