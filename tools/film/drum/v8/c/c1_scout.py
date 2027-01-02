"""c1_scout: cold morning, a lone rider on a hill; behind him the mist opens and there is no end to them.
    python c1_scout.py first last width samples folder [step]      pictures 0..107 (12 handle, 84, 12 handle)      -> fNNN.exr without the mist; then air.py c1"""
from stage import *
import people, opening_army as OA, opening_horse as HO, opening_film as OF, opening_land as LA, opening_dress as OD, hair
a0,a1,w,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True)
S=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def land(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); kn=-.035*np.maximum(np.abs(x-2.2)-1.2,0)**1.6*(x<2.2)-.010*np.maximum(x-3.4,0)**1.6-.0085*np.minimum(y,0)**2+.07*np.sin(x*1.3+y)*np.cos(y*.9)+.03*np.sin(x*3.7)
    far=-13+72*S(48,470,y)+5*np.sin(x*.013+1)*S(60,200,y)+1.6*np.sin(x*.045+y*.02)*S(50,120,y)+.5*np.sin(x*.16+y*.11); far=far+30*S(470,900,y); d=S(1.8,42,y); return np.where(y>60,far,kn*(1-d)+far*d)
def eye(t): p=np.array([.15-.02*t,-13.6+.48*t,1.62-.03*t]); return p,(p[0]+.12+.01*t,0.,1.62+.10)
if __name__=='__main__':
    sc=start(w,spp,.03); sky((.50,.55,.63),(.30,.37,.50),.85); M=crowdmat(side=1); r=np.random.default_rng(21)
    gm=earth('hill',(.030,.030,.022),(.075,.070,.045)); far=earth('slope',(.060,.062,.048),(.105,.100,.072),.11,.1); sheet('near',np.linspace(-26,26,420),np.linspace(-15,40,440),land,gm); sheet('mid',np.linspace(-420,420,420),np.r_[np.linspace(38,480,260),np.linspace(490,1000,40)],land,far)
    # the lone rider
    class Stand(HO.Canter):
        def foot(s,leg,t): fore=leg[0]=='F'; sd=1 if leg[1]=='L' else -1; c=HO.HO if fore else HO.HF; q=s.ph; dx=.07*(q[2 if fore else 3]-.5)*sd; return np.array([s.x0+c[0]+dx,s.y0+sd*c[1]*.9,0.]),0.,.55,-1
        def pose(s,t):
            # the head goes down a little, comes up and turns to what he hears; the ears' owner breathes
            B=super().pose(t); a=7*math.sin(1.45*t-.4)+5*math.sin(2.9*t+.8)*math.exp(-((t-2.5)/.8)**2)-4; b=16*float(S(1.0,2.0,t))-20*float(S(2.7,3.7,t)); q1=about_(B['neck1'],HO.N1,a*.5,b*.35); q2=about_(B['neck2'],HO.N2,a*.25,b*.3); q3=about_(B['head'],HO.PO,a*.5,b*.5)
            B['neck1']=q1@B['neck1']; B['neck2']=q1@q2@B['neck2']; B['head']=q1@q2@q3@B['head']; return B
    def about_(Bn,p,y,z):
        """turn about the joint p of this bone, in the world"""
        from opening_elephant import rot,about; return about((Bn@np.append(np.array(p,float),1))[:3],rot('z',z),rot('y',y))
    HO.Canter=Stand; wind=lambda P,t: np.array([.5+.3*math.sin(1.1*t),1.5+.7*math.sin(1.9*t+1),0.])
    R=OA.Rider(1,0,0,1e9,1e-6,0.,TMP,lance=True,n=112,wind=wind,cell=.016,horse=dict(nod=.2,high=6,rock=0.,side=.3,rise=3.6),man=dict(rise=.3,lean=-21,twist=10,fore=-.56,side=-.16),dress=(people.FIRST,.010)); people.cold(R); mats=OD.stuffs(LA.stuffs()); [passes_on(m,1.) for m in mats.values()]; T=LA.Troupe(R,mats,'scout'); M0=Matrix.Translation((2.25,.3,float(land(2.25,.3))-.02))@Matrix.Rotation(math.radians(214),4,'Z')@Matrix.Scale(1.04,4)
    for o in T.ob: o.matrix_world=M0
    # the grass of the hill
    g=r.random((26000,2)); G=np.c_[-9+20*g[:,0],-9.5+g[:,1]*11.5,0*g[:,0]]; G=G[np.sin(G[:,0]*1.7+2*np.sin(G[:,1]*.8))+np.sin(G[:,1]*2.3+G[:,0]*.6)+r.normal(0,.7,len(G))>-.5]; G[:,2]=land(G[:,0],G[:,1])-.02
    class NoAir:
        def veil(s,ms): [passes_on(m,.5) for m in ms]
    def grass(t):
        o=bpy.data.objects.get('grass'); o and bpy.data.objects.remove(o); [bpy.data.materials.remove(m) for m in bpy.data.materials if m.name.startswith('grass')]; field.grass(NoAir(),G,.34,3,t*1.6,((.050,.050,.030),(.16,.14,.085)),1.6,.0026)
    # the army: companies of men with lanes between them, far up the slope; elephants and riders' gaps among them
    C=Cast(['walk%d'%i for i in range(7)]+['pace0','pace1'],M); men=[]; big=[]; V=1.28; grey=[(.16,.19,.25,1),(.11,.13,.17,1),(.22,.22,.24,1),(.13,.17,.24,1)]
    y=40.
    for x,yb in ((-16.5,50.5),(-6.,52.5),(-27.,73.),(-14.,75.),(18.5,73.),(33.,76.),(-2.,76.),(-44.,103.),(-24.,104.),(13.,105.),(44.,104.),(-8.,138.),(26.,139.),(-50.,140.)): big.append((C.add('pace%d'%r.integers(2),(.10,.13,.19,1)),x,yb,r.uniform(0,3.7),r.uniform(1.15,1.28)))      # elephants one can see
    near=lambda y: [b for b in big if abs(b[2]-y)<12]
    while y<560:
        half=.50*(y+14)+8; x=-half+r.uniform(0,4); deep=4 if y<200 else 3
        while x<half:
            n=int(r.integers(14,26)); gap=1.18 if y<250 else 1.5
            if r.random()<.10 and y<420 and not any(abs(x+4-b[1])<14 and abs(y-b[2])<13 for b in big): big.append((C.add('pace%d'%r.integers(2),(.10,.13,.19,1)),x+4,y+2,r.uniform(0,3.7),r.uniform(1.0,1.15))); x+=10; continue
            jx,jy,col=r.normal(0,1.),r.normal(0,1.2),grey[int(r.integers(4))]
            for k in range(deep):
                for i in range(n):
                    if r.random()<.94 and not any(abs(x+i*gap-b[1])<2.2 and -3.4<y+k*1.55-b[2]<3.4 for b in near(y)): q='walk%d'%r.integers(7); men.append((C.add(q,col),q,x+i*gap+r.normal(0,.13)+jx,y+jy+k*1.55+r.normal(0,.16),r.uniform(0,1.28),r.uniform(.96,1.06),r.normal(0,3)))
            x+=n*gap+r.uniform(1.6,3.6)
        y+=deep*1.55+r.uniform(2.4,4.5)*(1 if y<200 else 1.9)
    # banners without any sign
    ban=[]; cl=[]
    for j,c in enumerate(((.10,.125,.17),(.055,.062,.080),(.20,.20,.21))): N=NT(bpy.data.materials.new('cloth%d'%j)); N.out(N.add('ShaderNodeMixShader',{0:.40,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.8}),2:N.add('ShaderNodeBsdfTranslucent',{0:tuple(1.6*q for q in c)})})); passes(N); cl.append(N.m)
    nu,nv=44,14; U,W_=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); loop=[]
    for i in range(36):
        p=2*math.pi*i/36; u=U*(1-.30*(1-np.abs(2*W_-1))); wv=u**.8*(.22*np.sin(7.5*u-p+.9*W_)+.07*np.sin(15*u-2*p+2*W_)); X=np.stack([u*2.7*.95,wv,5.9-1.5*(.5+(W_-.5)*(1-.35*u))-.35*u*u-.10*u*np.sin(5*u-p)],-1).reshape(-1,3); a=np.arange(8)*math.pi/4; P=np.concatenate([np.c_[.03*np.cos(a),.03*np.sin(a),0*a+z] for z in (.9,6.0)]); F=np.array([(k,(k+1)%8,8+(k+1)%8,8+k) for k in range(8)]); me=field.mesh('banner',np.r_[X,P],np.r_[field.quads(nu,nv),F+len(X)]); loop.append(me)
    for j in range(64):
        if j<16: y=(49+j*6.5); x=(r.uniform(-.42,.42))*(y+14)
        else: y=r.uniform(60,470); x=r.uniform(-.48,.48)*(y+14)
        o=bpy.data.objects.new('b',loop[0]); o.data.materials or [m.materials.append(cl[0]) for m in loop]; common.link(o); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=cl[int(r.integers(3))]; q='walk%d'%r.integers(7); ban.append((o,C.add(q,grey[1]),q,x,y,r.uniform(0,1.28),int(r.integers(36)),r.uniform(1.0,1.25)))
    print('men',len(men),'elephants',len(big),flush=True)
    common.light('SUN',2.6,(.86,.92,1.),(-14,42,13),(0,0,0),math.radians(8)); cam=common.camera((0,-13,1.5),(0,0,1.5),42); cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=5.6
    for k in range(a0,a1+1,st):
        p=f'{out}/f{k:03d}.exr'
        if os.path.exists(p): continue
        t0=time.time(); t=(k-12)/24; T.to(k); grass(t)
        for m in T.g: m[1].k.value=0
        for o,q,x,y,ph,sz,yw in men: s_=V*t; Y=y-s_; C.put(o,q,ph+s_*1.,x,Y,float(0),-90+yw,sz)
        XY=np.array([(m[2],m[3]-V*t) for m in men]); Z=land(XY[:,0],XY[:,1]); [setattr(m[0].location,'z',float(z)) for m,z in zip(men,Z)]
        for o,x,y,ph,sz in big: s_=.94*t; C.put(o,o.name[:5],ph+s_,x,y-s_,float(land(x,y-s_))-.04,-90,sz)
        for o,b,q,x,y,ph,i,sz in ban: Y=y-V*t; z=float(land(x,Y)); C.put(b,q,ph+V*t,x,Y,z,-90); o.data=loop[int(i+t*24*.8)%36]; o.matrix_world=Matrix.Translation((x+.35,Y-.1,z))@Matrix.Rotation(.25*math.sin(i),4,'Z')@Matrix.Scale(sz,4)
        e,at=eye(t); common.look(cam,tuple(e),at); cam.data.dof.focus_distance=float(np.linalg.norm(np.array([2.25,.3,1.6])-e)); sc.cycles.seed=k; write(p); print('PICTURE',k,round(time.time()-t0,1),'s',field.peak(),'GB',flush=True)
