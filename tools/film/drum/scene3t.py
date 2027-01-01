"""Scene 3 of "The Drum": 0:10 to 0:14. Over the young rider's shoulder the camera rises: the host in the mist, the sun on the edge of the land, far off the fort and the other army.
    python scene3.py first last width samples folder [step]
Pictures 228..347 of the film (12 more before and after 240..335). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
First, once: rider.blend and horse.blend (scene2: stage1.py rider, stage2.py rider, horse_full.py .0019), host.npz (host.py), all in HERO_TMP."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import field
import bpy, math, json, numpy as np
from mathutils import Vector, Matrix
import common, stand
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
FOOT=-7.; AZ=17.; LAMP=np.array([math.sin(math.radians(AZ)),-math.cos(math.radians(AZ)),math.tan(math.radians(5.))])
HILLS=((1900,60,5),(2600,120,8),(3100,210,11))
FORT=(-62.,-800.,-14.)
sm=lambda a,b,x: (lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def wave(x,y,s,k): return (np.sin(x/s*2.1+k)*np.cos(y/s*1.7+2*k)+.6*np.sin(x/s*4.3+y/s*3.1+3*k)+.4*np.cos(y/s*6.7-x/s*5.3+k))/2.
_H=[]
def hill():
    if not _H: import fort; _H.append(fort.Fort(FORT,200.,1.15,FOOT))
    return _H[0]
def land(x,y):
    """height: the rise he stands on, its crest a few steps before him, the plain below, the hill of the fort"""
    x,y=np.asarray(x,float),np.asarray(y,float); f=-y; crest=.32*sm(.8,3.4,f)+.09*wave(x,y,5,1)*sm(.6,3,f); z=crest+(FOOT-crest)*sm(3.4,21,f+.06*np.abs(x)-.8*np.sin(x*.23+.6)); z=z+.35*wave(x,y,60,2)*sm(25,60,f); return z+hill().land(x,y)+8*sm(700,1600,f)*(1+wave(x,y,300,4))+4.2*np.exp(-((f-430)/26)**2)*sm(250,170,np.abs(x+45))*(1+.25*wave(x,y,90,1))      # a low swell far off: there the other army stands
def ridge(d,h,s,x): return h*(.42+.5*wave(x,0*x,620,s)*.9+.10*wave(x,0*x,120,s))
def sun(t):
    """it comes up behind the hills: its upper edge breaks them at 10.6 s, at the end of the scene half of it stands above"""
    az=math.radians(AZ); edge=max(math.degrees(math.atan2(float(ridge(d,h,s,np.array(d*math.tan(az))))-2,d/math.cos(az))) for d,h,s in HILLS); el=math.radians(edge+.42*(-1+1.15*ease((t-10.1)/4.6))); return np.array([math.sin(az),-math.cos(az),math.tan(el)])
def camera(t):
    """one move: up, and a step back"""
    g=(t-10)/4; s=.5-.5*math.cos(math.pi*min(1.04,max(-.04,.04+.92*g))) ; a=np.array([.35+.21*s,1.24+.95*s,1.40+.98*s]); p=math.radians(3.6-8.8*s); w=math.radians(-.5+1.0*s); return a,a+np.array([math.sin(w)*math.cos(p),-math.cos(w)*math.cos(p),math.sin(p)])*10,32.
def move(objs,fun):
    """bends finished shapes: every point p of every mesh and strand goes to fun(p)"""
    for o in objs:
        if o.type=='MESH': c=o.data.vertices; n=len(c); q=np.empty(n*3,'f'); c.foreach_get('co',q)
        elif o.type=='CURVES': c=o.data.attributes['position'].data; n=len(c); q=np.empty(n*3,'f'); c.foreach_get('vector',q)
        else: continue
        M=np.array(o.matrix_world); P=q.reshape(-1,3)@M[:3,:3].T+M[:3,3]; P=fun(P); I=np.linalg.inv(M); P=(P@I[:3,:3].T+I[:3,3]).astype('f').ravel(); c.foreach_set('co' if o.type=='MESH' else 'vector',P)
        o.data.update_tag()
def turn(P,at,axis,deg):
    """turns each point by its own angle about an axis through at"""
    k=np.asarray(axis,float); k/=np.linalg.norm(k); a=np.radians(deg)[:,None]; v=P-at; return at+v*np.cos(a)+np.cross(k,v)*np.sin(a)+k*(v@k)[:,None]*(1-np.cos(a))
def relax(objs,B):
    """his right hand lies on the cheek of the horse like a hand and not like a glove: fingers a little shorter, spread, each bent in its own way, the thumb out where one sees it"""
    J=lambda n,e=0: np.array(B[n+'.R'][e]); w=J('wrist'); kn={k:J('finger%d-1'%k) for k in (2,3,4,5)}; up=(kn[3]+kn[4])/2-w; up/=np.linalg.norm(up); side=kn[2]-kn[5]; side-=up*(side@up); side/=np.linalg.norm(side); back=np.cross(up,side); out=np.array(objs and [0.,1.,0.]); back*=1 if back@out>0 else -1      # back: out of the back of the hand, towards the camera
    seg=[(k,i,J('finger%d-%d'%(k,i)),J('finger%d-%d'%(k,i),1)) for k in (1,2,3,4,5) for i in (1,2,3)]+[(0,0,w,kn[k]) for k in kn]
    def near(P,a,b): d=b-a; u=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-u[:,None]*d,axis=1)
    spread={2:7.,3:1.5,4:-4.5,5:-13.}; bend={2:(-5,12,9),3:(-4,15,11),4:(-5,19,12),5:(-7,23,14)}; short={2:.93,3:.90,4:.91,5:.95}
    def g(P):
        Q=P.copy(); m=np.where(np.linalg.norm(P-(w+up*.09),axis=1)<.17)[0]
        if not len(m): return Q
        p=P[m]; D=np.stack([near(p,a,b) for _,_,a,b in seg]); D[-4:]+=.004; b_=D.argmin(0); f=np.array([q[0] for q in seg])[b_]; ok=D.min(0)<.030
        for k in (2,3,4,5):
            j=np.where((f==k)&ok)[0]
            if not len(j): continue
            q=p[j]; A=[J('finger%d-%d'%(k,i)) for i in (1,2,3)]; d=J('finger%d-3'%k,1)-A[0]; d/=np.linalg.norm(d)
            for i in (2,1,0):      # from the tip inwards, each joint carries what lies beyond it
                a=A[i]; s_=sm(-.009,.009,(q-a)@d); q=turn(q,a,side,-bend[k][i]*s_*(1 if np.cross(side,d)@back>0 else -1))
            s_=sm(-.010,.012,(q-A[0])@d); q=turn(q,A[0],back,spread[k]*s_*(1 if np.cross(back,d)@side>0 else -1)); q=q-np.outer(np.maximum((q-A[0])@d,0)*(1-short[k]),d); p[j]=q
        j=np.where((f==1)&ok)[0]
        if len(j): q=p[j]; a=J('finger1-2'); d=J('finger1-3',1)-J('finger1-1'); d/=np.linalg.norm(d); s_=sm(-.012,.014,(q-a)@d); q=turn(q,a,back,33*s_*(1 if np.cross(back,d)@side>0 else -1)); q=q+back*(.012*s_)[:,None]; p[j]=q
        Q[m]=p; return Q
    move([o for o in objs if o.type in('MESH','CURVES') and not o.name.startswith(('fin_coat','cuff','cs_'))],g)
def rider(t):
    """he and his horse, as in scene 2; he breathes, his head goes slowly from the horse to the land before him; the ears play, mane and cloth move in the air"""
    bpy.ops.wm.open_mainfile(filepath=common.TMP+'rider.blend',use_scripts=False); sc=bpy.context.scene
    for o in list(sc.objects):
        if o.type in ('LIGHT','CAMERA') or o.hide_render: bpy.data.objects.remove(o)
    man=[o for o in sc.objects]; e=np.array(sc['eye']); br=math.sin(2*math.pi*(t+.4)/3.3); yaw=8-20*ease((t-9.6)/2.6)+.7*math.sin(t*1.3); nod=2.5*ease((t-10.2)/2.4)-1.0*br*.3; Z=np.array([e[0],-.055,1.50])
    def f(P):
        up=sm(1.44,1.60,P[:,2])*(np.abs(P[:,0]-e[0])<.24)*(P[:,1]<.25); up=up*sm(.24,.16,np.abs(P[:,0]-e[0])); P=turn(P,Z,(0,0,1),yaw*up); P=turn(P,Z,(1,0,0),nod*up); b=sm(.95,1.25,P[:,2])*sm(.45,.25,np.abs(P[:,0])); P[:,2]+=.0035*br*b; P[:,1]+=(P[:,1]+.02)*.012*br*b*(1-up); return P
    def tail(P):
        """the loose end of the turban: it comes out from under the rolls (it began inside the neck and stood out in spikes) and stirs in the air"""
        Q=P.reshape(80,46,3); z=Q[...,2].mean(1); y=Q[...,1].mean(1); want=np.interp(z,[1.50,1.62,1.665,1.70,1.715,1.745],[-1,.040,.053,.049,.040,.026]); Q[...,1]+=np.maximum(0,want-y)[:,None]; u=np.clip((1.66-Q[...,2])/.25,0,1); x=(Q[...,0]+.02)/.05; Q[...,0]+=u**1.3*(.012*math.sin(1.7*t+.5)+.006*np.sin(3.9*t+4*u))-.006*u; Q[...,1]+=u**.8*(.013+.006*np.sin(2.9*t+3*u+1.4*x))+.022*sm(.25,.95,u)*(1-ease((t-9.84)/.62)); return Q.reshape(-1,3)
    relax(man,json.loads(sc['bones'])); move([o for o in man if o.name=='necktail'],tail); move(man,f)
    with bpy.data.libraries.load(common.TMP+'horse.blend') as (a,b): b.collections=['horse']
    hc=b.collections[0]; sc.collection.children.link(hc); W=Matrix.Translation(stand.HORSE['at'])@Matrix.Rotation(math.radians(stand.HORSE['yaw']),4,'Z'); bpy.context.view_layer.update(); H=stand.horse; fl=lambda t0: ease((t-t0)/.12)*(1-ease((t-t0-.22)/.35))
    for o in hc.objects:
        X=Matrix.Identity(4)
        if o.name.startswith('ear'): sg=(1 if o.name.split('.')[0] in ('ear1','earfur0') else -1); r=.55*(fl(10.9) if sg<0 else fl(11.15)+fl(12.9)); b0=Vector(H.hp(.012,.052,sg*.030)); u=Vector(H.F*.55-H.U*.83).normalized(); X=Matrix.Translation(b0)@Matrix.Rotation(math.radians(-14*r),4,'X')@Matrix.Rotation(math.radians(sg*62*r),4,u)@Matrix.Rotation(math.radians(sg*(13. if sg>0 else 10.)),4,'Y')@Matrix.Rotation(math.radians(24. if sg>0 else -9.),4,u)@Matrix.Rotation(math.radians(-6. if sg>0 else 4.),4,'X')@Matrix.Scale(.735,4)@Matrix.Translation(-b0)      # shorter than they were made, apart, each turned a little by itself
        o.matrix_world=W@X@o.matrix_world
    bpy.context.view_layer.update(); mane=[o for o in hc.objects if o.name.split('.')[0] in ('mane','forelock')]; k=22
    def blow(P):
        n=len(P)//k; Q=P.reshape(n,k,3); u=np.linspace(0,1,k)[None,:]; b=Q[:,:1]; a=.012*np.sin(2.6*t+b[...,1]*7+b[...,2]*4)+.006*np.sin(6.1*t+b[...,1]*19); q=u**1.6*(a+.010); Q=Q+np.stack([-.9*q,.5*q,.25*q],-1); return Q.reshape(-1,3)
    move(mane,blow); return man+list(hc.objects),e
def ground(air):
    r=np.r_[np.linspace(.0,12,60),np.geomspace(12.3,3200,330)]; a=np.linspace(-1.05,1.05,420); R,A=np.meshgrid(r,a,indexing='ij'); X,Y=.5+R*np.sin(A),2.6-R*np.cos(A); V=np.stack([X,Y,land(X,Y)],-1).reshape(-1,3); N=field.NT(bpy.data.materials.new('plain')); P=N.add('ShaderNodeNewGeometry').outputs[0]; n=N.noise(P,.05,6,.6); n2=N.noise(P,.9,6,.65); n3=N.noise(P,14,5,.7); c=N.mix(N.rng(n,.35,.65),(.150,.115,.060),(.105,.105,.045)); c=N.mix(N.rng(n2,.42,.68,0,.75),c,(.215,.165,.088)); c=N.mix(N.rng(n3,.5,.75,0,.5),c,(.060,.052,.026)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Specular IOR Level':.15,'Normal':N.bump(N.math('ADD',n3,N.math('MULTIPLY',n2,2.)),.02,.5)})); air.veil([N.m]); common.link(bpy.data.objects.new('plain',field.mesh('plain',V,field.quads(*R.shape)[:,::-1],[N.m])))
    # far hills: three long edges, one behind the other
    for d,h,s in HILLS: x=np.linspace(-2600,2600,900); z=ridge(d,h,s,x); V=np.r_[np.c_[x,0*x-d,z-8],np.c_[x,0*x-d,0*x-60]]; common.link(bpy.data.objects.new('hills',field.mesh('hills',V,field.quads(2,900),[N.m])))
def host(air,t):
    H=field.Host(air,t); r=np.random.default_rng(31); k=t*24-216; n=0; free=lambda x,y,q: all(math.hypot(x-a,y-b)>c for a,b,c in q)
    big=[(13,-49,-38),(-12,-57,-30),(27,-84,-24),(4,-98,-42),(-38,-104,-6),(46,-132,4),(-9,-150,-12),(-66,-160,8)]; hole=[(x,y,3.2) for x,y,_ in big]
    for i,(x,y,w) in enumerate(big): H.put('bull%d'%(i%2),int(k)+37*(i%4),x,y,float(land(x,y))-.03,w,(1.,1.08,.95)[i%3])
    # horsemen: a loose troop at the left, one on the right, some single ones between the companies
    for x0,x1,y0,y1 in ((20,40,-62,-50),(-45,-27,-88,-74),(52,84,-108,-88),(-24,-6,-128,-118),(14,44,-182,-164)):
        for x,y in field.crowd(r,x0,x1,-y1,-y0,(2.0,3.1),3.5,.45,.10):
            if free(x,-y,hole): q=int(r.integers(0,6)); H.put('horse%d'%q,int(k)+11*q+66*int(r.integers(0,2)),x,-y,float(land(x,-y))-.02,r.normal(0,9),r.uniform(.95,1.05)); hole.append((x,-y,1.6)); n+=1
    # foot: companies of different size and depth, lanes between them, men who stand apart
    C=[(-15,-2.5,23,37),(1.0,13,25,37),(-33,-18,30,46),(17,29,34,43),(-24,-4,56,72),(0,20,60,76),(36,58,52,66),(-62,-42,58,76),(-34,-8,80,96),(10,36,92,112),(-2,22,116,134),(44,72,70,84),(-78,-48,90,112),(-44,-16,110,130),(-90,-56,126,150),(50,90,118,140),(-30,8,140,160),(12,60,146,162),(-60,-24,166,190),(-16,30,188,214),(48,110,176,200),(-130,-80,170,200),(-80,-10,215,240),(10,90,226,250),(-150,-90,226,256),(100,170,214,250)]
    for x0,x1,a,b in C:
        for x,y in field.crowd(r,x0,x1,a,b,(.72,1.45) if a<66 else (.95,1.35) if a<120 else (1.15,1.7),1.38 if a<66 else 1.45 if a<120 else 1.9,.42 if a<66 else .16,.09 if a<66 else .07):
            if free(x,-y,hole): q=int(r.integers(0,12)); H.put('foot%d'%q,0,x,-y,float(land(x,-y))-.02,r.normal(0,15 if a<66 else 7)+(r.uniform(-70,70) if r.random()<(.14 if a<66 else .05) else 0),r.uniform(.95,1.05),(.012*math.sin(t*1.3+x*1.7),.010*math.sin(t*1.1+y*2.3))); n+=1
    # the other army before its fort, faces towards us
    for x0,x1,a,b in ((-206,-160,421,431),(-150,-92,415,427),(-84,-36,413,425),(-28,28,415,426),(38,84,419,430),(94,128,424,432),(-180,-110,433,439),(-70,70,432,438)):
        for x,y in field.crowd(r,x0,x1,a,b,(1.1,1.7),2.4): H.put('foot%d'%r.integers(0,12),0,x,-y,float(land(x,-y)),180+r.normal(0,10),r.uniform(1.7,1.85)); n+=1
    for i,(x,y) in enumerate(((-155,-417),(-88,-412),(-32,-410),(33,-413),(89,-419),(-118,-411))): H.put('bull%d'%(i%2),int(k)+37*(i%2),x,y,float(land(x,y)),180+(-1)**i*48,1.75)
    print('figures',n,'shapes',len(H.have))
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); R,e=rider(t); a,b,ln=camera(t); air=field.Air(sun(t),foot=FOOT,mist=float(os.environ.get('MIST',.0068)),high=3.2,far=1100,start=5.); air.t=t; air.veil(list(bpy.data.materials)); air.world(); ground(air)
    hill().build(air,t)
    if not os.environ.get('NOHOST'): host(air,t)
    r=np.random.default_rng(9); T=[(x,y,float(land(x,y)),s) for x,y,s in ((-39,-58,1.5),(-52,-92,1.7),(66,-96,1.6),(78,-72,1.4),(-88,-128,1.9),(98,-150,1.8),(34,-205,1.8),(-104,-190,1.7),(-20,-262,1.9),(120,-240,2.),(-150,-250,2.),(70,-300,2.),(-70,-330,2.),(160,-330,2.1),(-180,-380,2.2),(-230,-470,2.4),(190,-450,2.3),(110,-540,2.4),(-170,-620,2.4),(60,-640,2.5),(250,-640,2.6))]; field.trees(air,T)
    def tufts(n,far,ln,sd,rad):
        g=r.random((int(n*strands),2)); f=.5+far*g[:,0]**.85; x=.4+(g[:,1]-.5)*2*(1.5+f*.95); keep=np.sin(x*1.9+f*.7)+np.sin(x*.8-f*1.6)+r.normal(0,.9,len(x))>-.9; P=np.c_[x,-f,0*x][keep]; P[:,2]=land(P[:,0],P[:,1])-.01; field.grass(air,P,ln,sd,t,((.10,.105,.035),(.30,.25,.10)),1.,rad)
    tufts(170000,9.5,.12,4,.0012); tufts(26000,16,.27,5,.0011)
    field.wisps(air,[(-2,-46,FOOT+.1,150,4.6,.30),(20,-86,FOOT+.1,230,6,.40),(-30,-140,FOOT,300,11,.50),(10,-210,FOOT,420,15,.60),(-20,-330,FOOT-.5,620,13,.50),(-60,-478,FOOT-.5,1000,26,1.)],t,1,True)
    common.light('SUN',2.2+3.2*ease((t-10.4)/2.6),(1,.60,.30),tuple(LAMP*50),(0,0,0),math.radians(1.2)); L=common.light('AREA',26,(.62,.74,1),(1.5,3.2,3.6),(0,0,1.5),2.4); L.visible_glossy=False
    q=np.array([e[0],.02,1.62]); f_=(1-ease((t-10.6)/2.2)); foc=q*f_+np.array([0,-26,-5.])*(1-f_); 
    field.finish(a,b,ln,5.6,foc if f_>.02 else np.array([0,-26,-5.]),w,spp,out,seed,float(os.environ.get('EXPO',0.)),clamp=12.)
if __name__=='__main__': field.film(draw)
