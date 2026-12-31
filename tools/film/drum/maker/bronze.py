"""The maker's sign before The Drum, style BRONZE AND FIRE: a torch runs over old engraved bronze, the camera draws back in one move, and it is a shield boss with our name in gold;
at the blow of 4.0 s it shivers, the camera tilts down over its rim, and there is the drum of scene 1.      6 seconds, 24 pictures a second. Needs bpy numpy scipy pillow shapely.
    python bronze.py relief <work>                                          once: the relief (heights, depths) and the letters, about a minute
    python bronze.py draw <work> <first> <last> <width> <samples> [step]    the shield on clear film; GREY=1: only movement
    python bronze.py drum <work> <width> <samples>                          our own single great drum -> <work>/drum.png, the end picture until scene 1 has its new one
    python bronze.py join <work> <end picture> <width>                      shield + night + end picture -> <work>/film/0000.png ... 0143.png
THE END IS EASY TO CHANGE: give `join` any other picture (picture 0 of scene 1); nothing else is drawn again, it takes two minutes."""
import sys,os,math,time
import numpy as np
_h=os.path.dirname(os.path.abspath(__file__)); TAU=2*math.pi; SPAN=2.1; FPS=24
ease=lambda t,p,q:(lambda u:u*u*u*(u*(6*u-15)+10))(min(1,max(0,(t-p)/(q-p))))
dome=lambda r:.085*np.clip(1-(r/.62)**2,0,1)-.02*np.clip((r-.6)/.4,0,1)**2
# ---------------------------------------------------------------- the relief
def relief(work):
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter,zoom,map_coordinates
    from PIL import Image
    N=6144; g=((np.arange(N,dtype=np.float32)+.5)/N-.5)*SPAN; X,Y=np.meshgrid(g,g); R=np.hypot(X,Y); A=np.arctan2(Y,X); H=np.zeros((N,N),np.float32); rng=np.random.default_rng(5)
    # one repeat of the lotus scroll, drawn flat: every petal, leaf and stem is a stroke with a width that swells and thins
    K=10; L=TAU*.765/K; S=3600; tw,th=int(L*S),int(.2*S); T=np.zeros((th,tw*3),np.float32)
    def stroke(P,W,a,lay=0.,vein=0.,ribs=0):
        P=np.asarray(P,float); W=np.asarray(W,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; q=np.linspace(0,s[-1],max(40,int(s[-1]*1500))); C=np.c_[np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]; w=np.interp(q,s,W); m=w.max()
        for k in (-1,0,1):
            D=C+[k*L,0]; x0,x1=int((D[:,0].min()-m+L)*S),int((D[:,0].max()+m+L)*S)+2; y0,y1=int((D[:,1].min()-m+.1)*S),int((D[:,1].max()+m+.1)*S)+2; x0,y0=max(0,x0),max(0,y0); x1,y1=min(tw*3,x1),min(th,y1)
            if x1<=x0 or y1<=y0: continue
            xx,yy=np.meshgrid(np.arange(x0,x1)/S-L,np.arange(y0,y1)/S-.1); d,i=cKDTree(D).query(np.c_[xx.ravel(),yy.ravel()],workers=-1); e=(d/np.maximum(w[i],1e-5)).reshape(xx.shape); u=(i/len(D)).reshape(xx.shape); h=a*np.sqrt(np.clip(1-e**2,0,1))**.8+lay
            if vein: h=h-vein*np.exp(-(e/.16)**2)*(u<.9)
            if ribs: h=h-.0012*(.5+.5*np.cos(e*ribs*math.pi))*(e>.15)
            t=T[y0:y1,x0:x1]; t[e<1]=np.where(h>t-.004,h,t)[e<1]
    bez=lambda a,b,c,d,n=40:(lambda t:(1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d))(np.linspace(0,1,n)[:,None])
    xs=np.linspace(0,L,160); amp=.052; stroke(np.c_[xs,-amp*np.cos(TAU*xs/L)],np.full(160,.0105),.013,vein=.0035)
    for sgn,cx in ((1,0.),(-1,L/2)):      # in every hollow of the vine: a volute, a lotus in it, leaves at the back
        f=lambda P:np.asarray(P,float)*[1,sgn]+[cx,0]
        a=np.linspace(0,1,90); th_=-2.0+a*5.0; rr=.060*(1-a)**.75+.016; stroke(f(np.c_[-.0+rr*np.cos(th_)*1.05,.022+rr*np.sin(th_)]),.0062*(1-.35*a),.009,vein=.0022)
        for dx,ln,wd,tilt in ((-.070,.064,.019,2.3),(.074,.064,.019,.80),(-.100,.052,.015,2.95),(.103,.052,.015,.20),(-.050,.044,.013,-2.4),(.054,.044,.013,-.70)):      # leaves that curl
            c,s_=math.cos(tilt),math.sin(tilt); p0=np.array([dx,-.012]); p3=p0+ln*np.array([c,s_]); n=np.array([-s_,c])*(.35*ln)*(1 if dx<0 else -1); P=bez(p0,p0+ln*.35*np.array([c,s_])+n,p0+ln*.8*np.array([c,s_])+n,p3); u=np.linspace(0,1,40); stroke(f(P),wd*np.sin(np.pi*np.clip(u*.93+.05,0,1))**.75+.0007,.0085,vein=.0028,ribs=5)
        for lay,rows in ((.001,((-1.28,.058),(1.28,.058),(-.92,.067),(.92,.067))),(.004,((-.60,.072),(.60,.072),(-.30,.077),(.30,.077))),(.0075,((0,.078),))):      # the lotus, seen from the side
            for q,ln in rows:
                d=np.array([math.sin(q),math.cos(q)]); n=np.array([d[1],-d[0]])*(.16*ln)*np.sign(q); p0=np.array([0,-.002]); P=bez(p0,p0+d*ln*.3+n,p0+d*ln*.75+n*1.1,p0+d*ln); u=np.linspace(0,1,40); stroke(f(P),.0125*np.sin(np.pi*np.clip(u**.8*.94+.045,0,1))**.7+.0005,.0095,lay,vein=.0018,ribs=4)
        stroke(f([[-.017,-.004],[0,-.012],[.017,-.004]]),[.004,.0085,.004],.011,.004)
        for q in np.linspace(-.8,.8,5): p=[.030*math.sin(q)*2.7,.022+.066*math.cos(q*.9)+.006]; stroke(f([p,[p[0]+1e-4,p[1]]]),[.0032,.0032],.005)
    print('scroll',time.strftime('%X'),flush=True)
    band=(R>.655)&(R<.876); u=((A[band]/TAU*K)%1)*tw+tw; v=(R[band]-.765+.1)*S; H[band]=map_coordinates(T,[np.clip(v,0,th-1),u],order=1)
    # dents of the hammer on the ground, worn soft
    n=1536; c=((np.arange(n)+.5)/n-.5)*SPAN; cx,cy=np.meshgrid(c,c); p=rng.uniform(-1.05,1.05,(5200,2)); d=cKDTree(p).query(np.c_[cx.ravel(),cy.ravel()],workers=-1)[0].reshape(n,n); dent=gaussian_filter(np.minimum(d/.021,1.25)**2*.0021,1.1); big=gaussian_filter(rng.normal(size=(n,n)),26); dent+=big/big.std()*.0016; dent=zoom(dent.astype(np.float32),4,order=1); ground=(R<.985)
    H+=np.where(ground,dent*np.where(H>.002,.35,1.),0)
    def rope(rc,w,cnt,a,lean):
        q=(R-rc)/w; m=np.abs(q)<1; f=A[m]*cnt+q[m]*lean; s=np.abs(np.sin(f/2)); body=np.sqrt(1-q[m]**2); H[m]=a*body*(.42+.58*np.sqrt(np.clip(1-(1-s)**2,0,1)))+.0007*np.sin(f*5+q[m]*2)*body*s
    def beads(rc,r,cnt,a):
        m=np.abs(R-rc)<r; t=((A[m]*cnt/TAU+.5)%1-.5)*TAU*rc/cnt; H[m]=np.maximum(H[m]*0,a*np.sqrt(np.clip(1-(t**2+(R[m]-rc)**2)/r**2,0,1)))
    def ridge(rc,w,a): m=np.abs(R-rc)<w; H[m]=np.maximum(H[m],a*np.cos((R[m]-rc)/w*math.pi/2)**.7)
    rope(.632,.0175,150,.017,2.4); ridge(.608,.005,.007); ridge(.657,.005,.007); ridge(.874,.005,.008); beads(.893,.0115,150,.0115); ridge(.912,.005,.008); rope(.945,.027,132,.027,2.6)
    # the lip, beaten over, with nicks
    m=R>.974; H[m]=.016*np.sqrt(np.clip(1-((R[m]-.990)/.018)**2,0,1))
    # one lotus above the name and two buds beside GAMES, in the same hand
    def motif(cx,cy,k,turn=0):
        x,y=X-cx,Y-cy; m=(np.abs(x)<.125*k)&(np.abs(y)<.105*k); c,s=math.cos(turn),math.sin(turn); xx,yy=(x[m]*c+y[m]*s)/k,(-x[m]*s+y[m]*c)/k; T2=Tm; v=map_coordinates(T2,[np.clip((yy+.1)*S,0,th-1),np.clip((xx+L)*S,0,tw*3-1)],order=1); H[m]=np.maximum(H[m],v*k)
    full=T; T=np.zeros_like(full)
    for lay,rows in ((.001,((-1.35,.060),(1.35,.060),(-1.0,.068),(1.0,.068))),(.004,((-.66,.074),(.66,.074),(-.33,.079),(.33,.079))),(.0075,((0,.081),))):
        for q,ln in rows:
            d=np.array([math.sin(q),math.cos(q)]); nn=np.array([d[1],-d[0]])*(.18*ln)*np.sign(q); p0=np.array([0,-.030]); P=bez(p0,p0+d*ln*.3+nn,p0+d*ln*.75+nn*1.1,p0+d*ln); u=np.linspace(0,1,40); stroke(P,.0155*np.sin(np.pi*np.clip(u**.8*.94+.045,0,1))**.7+.0005,.0105,lay,vein=.002,ribs=4)
    stroke([[-.022,-.034],[0,-.044],[.022,-.034]],[.004,.0095,.004],.012,.004)
    for sg in (-1,1): a=np.linspace(0,1,80); th_=-1.6+a*4.6; rr=.030*(1-a)**.8+.006; stroke(np.c_[sg*(.062-rr*np.cos(th_)*1.0*-1-.0),-.055+rr*np.sin(th_)],.0058*(1-.4*a),.009,vein=.002)
    Tm=T; motif(0,.330,1.85); print('ornament',time.strftime('%X'),flush=True)
    low=gaussian_filter(H,9)*.5+gaussian_filter(H,30)*.5; dep=H-low; np.save(work+'/h.npy',H)
    Image.fromarray((np.clip(H/.045,0,1)*65535).astype(np.uint16)[::-1]).save(work+'/h.png',compress_level=1); M=np.clip(.5+dep/.018,0,1); Image.fromarray((M*255).astype(np.uint8)[::-1]).save(work+'/m.png',compress_level=1)
    # the letters: our own shapes, each stroke rising to a ridge
    sys.path[:0]=[os.path.join(_h,'..'),os.path.join(_h,'..','..','..','blender')]; import title_letters as TL; O={}
    des=TL.G.design
    def bold(): g_,c_,s_,k_=des(); return g_,c_,{n:(q.buffer(21,join_style=2,mitre_limit=3),l,a) for n,(q,l,a) in s_.items()},k_
    TL.G.design=bold
    for k,t,gap in (('kw','KANG WAY',.75),('g','GAMES',5.2)): V,F,Sd,E,_,_,Nn=TL.line(t,gap,5.,12.); O.update({k+'_v':V,k+'_f':F,k+'_s':Sd,k+'_e':E,k+'_n':Nn}); print(t,'wide',np.ptp(V[:,0]).round(2),len(V))
    np.savez(work+'/letters.npz',**O); print('done',time.strftime('%X'))
# ---------------------------------------------------------------- the camera: one move
LENS=50.; DIST=5.3; TILT=math.radians(24.6)
def camera(t):
    """place, where it looks, focus, f-stop, and how far it is tilted down"""
    a=math.radians(212-46*(t/2.6)); r=.79; p=np.array([r*math.cos(a),0,r*math.sin(a)]); q=np.array([math.cos(a),0,math.sin(a)]); s=np.array([math.sin(a),0,-math.cos(a)])
    A=p-s*.33+q*.10+np.array([0,-.40,0]); Al=p+s*.05
    B=np.array([.10-.035*t,-DIST-.05*(t-3),.0]); Bl=np.array([0.,0,0]); e=ease(t,.75,3.35)
    P=A*(1-e)+B*e+np.array([-.35,0,.16])*math.sin(math.pi*e); Q=Al*(1-e**.8)+Bl*e**.8; tilt=TILT*ease(t,4.12,5.72); return P,Q,np.linalg.norm(P-Q)*(1+.7*ease(t,4.3,5.2)),(3.6*(1-e)+1.0*e)*1.,tilt
def frame_of(t):
    P,Q,_,_,tl=camera(t); d=Q-P; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,d); d2=d*math.cos(tl)-u*math.sin(tl); return P,r,np.cross(r,d2),d2
def shake(t): return sum(a*math.exp(-5.5*(t-h))*math.sin(46*(t-h)) for h,a in ((2.,.25),(4.,1.)) if t>=h)
def fire(t): return 1+.09*math.sin(7.1*t)+.055*math.sin(12.7*t+1)+.03*math.sin(23.1*t+2)
# ---------------------------------------------------------------- the picture
def build(work,grey=False):
    import bpy
    from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
    H=np.load(work+'/h.npy',mmap_mode='r'); N=H.shape[0]; from scipy.ndimage import map_coordinates
    def mesh(name,V,F,mat,smooth=True,nrm=None):
        me=bpy.data.meshes.new(name); F=np.asarray(F,np.int32); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.materials.append(mat); o=bpy.data.objects.new(name,me); col.objects.link(o)
        if nrm is not None: me.normals_split_custom_set_from_vertices(nrm.tolist())
        return o
    def material(name):
        m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; return m,n,n.nodes['Principled BSDF']
    hold=bpy.data.objects.new('hold',None); col.objects.link(hold)
    m,n,b=material('bronze'); nd=n.nodes; lk=n.links.new
    tc=nd.new('ShaderNodeTexCoord'); mp=nd.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.5,.5,0); mp.inputs['Scale'].default_value=(1/SPAN,1/SPAN,1); lk(tc.outputs['Object'],mp.inputs[0])
    def img(f):
        i=nd.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(work+'/'+f); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Linear'; i.extension='EXTEND'; lk(mp.outputs[0],i.inputs[0]); return i
    def noise(s,d=3,r=.6): x=nd.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=s; x.inputs['Detail'].default_value=d; x.inputs['Roughness'].default_value=r; lk(tc.outputs['Object'],x.inputs['Vector']); return x.outputs[0]
    def ramp(src,*st):
        x=nd.new('ShaderNodeValToRGB'); e=x.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for q,(p,c) in zip(e,st): q.position=p; q.color=(*c,1) if len(c)==3 else c
        lk(src,x.inputs[0]); return x.outputs[0]
    def math_(op,a,b_): x=nd.new('ShaderNodeMath'); x.operation=op; [lk(v,x.inputs[i]) if hasattr(v,'links') else setattr(x.inputs[i],'default_value',v) for i,v in enumerate((a,b_))]; return x.outputs[0]
    dep=img('m.png').outputs[0]; worn=math_('ADD',dep,math_('MULTIPLY',math_('SUBTRACT',noise(9),.5),.42)); worn=math_('ADD',worn,math_('MULTIPLY',math_('SUBTRACT',noise(70,2),.5),.16))
    rad=nd.new('ShaderNodeVectorMath'); rad.operation='LENGTH'; lk(tc.outputs['Object'],rad.inputs[0]); field=ramp(rad.outputs['Value'],(.0,(.30,)*3),(.52,(.36,)*3),(.60,(1,)*3)); worn=math_('SUBTRACT',worn,math_('MULTIPLY',math_('SUBTRACT',1.,field),.17))
    lk(ramp(worn,(.30,(.012,.022,.018)),(.42,(.050,.040,.022)),(.54,(.25,.125,.050)),(.72,(.60,.34,.145)),(.92,(.92,.64,.33))),b.inputs['Base Color'])
    lk(ramp(worn,(.32,(.25,)*3),(.50,(1,)*3)),b.inputs['Metallic']); lk(math_('ADD',ramp(worn,(.32,(.78,)*3),(.55,(.43,)*3),(.9,(.21,)*3)),math_('MULTIPLY',math_('SUBTRACT',noise(34),.5),.22)),b.inputs['Roughness'])
    bp=nd.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0011; bp.inputs['Strength'].default_value=.55; lk(noise(260,2,.65),bp.inputs['Height']); lk(bp.outputs[0],b.inputs['Normal'])
    nr,na=(240,900) if grey else (1000,3000); r=np.r_[np.linspace(.0008,.6,int(nr*.4),endpoint=False),np.linspace(.6,1.0035,nr-int(nr*.4))]; a=np.arange(na)/na*TAU; RR,AA=np.meshgrid(r,a,indexing='ij'); x,y=RR*np.cos(AA),RR*np.sin(AA); z=map_coordinates(H,[(y/SPAN+.5)*N-.5,(x/SPAN+.5)*N-.5],order=1)+dome(RR); V=np.stack([x,y,z],-1).reshape(-1,3)
    back=np.stack([1.0*np.cos(a),1.0*np.sin(a),np.full(na,-.06)],1); V=np.r_[V,back]; i,j=np.meshgrid(np.arange(nr),np.arange(na),indexing='ij'); k=(j+1)%na; F=np.stack([i*na+j,(i+1)*na+j,(i+1)*na+k,i*na+k],-1).reshape(-1,4); disc=mesh('shield',V,F,m); disc.parent=hold
    g,n,b=material('gold'); nd=n.nodes; lk=n.links.new; b.inputs['Base Color'].default_value=(1.,.64,.19,1); b.inputs['Metallic'].default_value=1; tc=nd.new('ShaderNodeTexCoord'); lk(math_('ADD',.15,math_('MULTIPLY',noise(26,2),.12)),b.inputs['Roughness']); bp=nd.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0009; bp.inputs['Strength'].default_value=.35; lk(noise(120,3),bp.inputs['Height']); lk(bp.outputs[0],b.inputs['Normal'])
    Z=np.load(work+'/letters.npz'); letters=[]
    for key,wide,yy,up in (('kw',1.12,-.105,.032),('g',.56,-.315,.021)):
        V=Z[key+'_v'].astype(float); s=wide/np.ptp(V[:,0]); f=lambda P,h:(lambda X_,Y_:np.stack([X_,Y_,dome(np.hypot(X_,Y_))+h],1))(P[:,0]*s,P[:,1]*s+yy)
        o=mesh(key,f(V,V[:,2]*s*1.15+up),Z[key+'_f'],g,nrm=None); o.parent=hold; letters.append(o); Sd=Z[key+'_s'].astype(float); E=Z[key+'_e']; q=len(Sd); W=np.r_[f(Sd,up),f(Sd,-.004)]; o=mesh(key+'side',W,np.c_[E[:,0],E[:,1],E[:,1]+q,E[:,0]+q],g,False); o.parent=hold; letters.append(o)
    hold.rotation_euler=(math.pi/2,0,0)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.16,.30,1); w.node_tree.nodes['Background'].inputs[1].default_value=.035
    def light(name,kind,c,size,shape=None):
        d=bpy.data.lights.new(name,kind); d.color=c
        if kind=='AREA': d.shape='RECTANGLE'; d.size,d.size_y=size
        else: d.shadow_soft_size=size
        o=bpy.data.objects.new(name,d); col.objects.link(o); o.visible_camera=False; return o
    L=dict(torch=light('torch','POINT',(1,.60,.29),.10),key=light('key','AREA',(1,.66,.36),(1.6,3.0)),rim=light('rim','AREA',(1,.46,.17),(.5,3.4)),top=light('top','AREA',(1,.62,.32),(4.5,1.1)),sky=light('sky','AREA',(.30,.48,1),(1.2,4)),sweep=light('sweep','AREA',(1,.80,.50),(.26,4.)))
    em=bpy.data.materials.new('ember'); em.use_nodes=True; q=em.node_tree; q.nodes.clear(); e=q.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.33,.07,1); e.inputs[1].default_value=7; q.links.new(e.outputs[0],q.nodes.new('ShaderNodeOutputMaterial').inputs[0]); du,_,b=material('dust'); b.inputs['Base Color'].default_value=(.80,.60,.38,1); b.inputs['Roughness'].default_value=1
    L['glow']=light('glow','AREA',(1,.76,.38),(3.0,1.1)); gc=bpy.data.collections.new('gold only'); [gc.objects.link(o) for o in letters]; L['glow'].light_linking.receiver_collection=gc      # mirrored in the gold alone
    c=bpy.data.cameras.new('c'); c.lens=LENS; c.sensor_width=36; c.dof.use_dof=not grey; c.clip_start=.01; cam=bpy.data.objects.new('c',c); col.objects.link(cam); sc.camera=cam; cam.rotation_mode='QUATERNION'
    return dict(sc=sc,L=L,cam=cam,hold=hold,em=em,du=du,mesh=mesh)
def bits(I,t):
    """embers of the torch, and the dust that the blow shakes out of the relief"""
    import bpy
    for o in [o for o in bpy.context.scene.objects if o.name[:4] in('embe','dust')]: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    T=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1.],[0,0,-1.]]); Fc=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]])
    def put(name,P,s,m):
        if len(P): I['mesh'](name,(P[:,None]+s[:,None,None]*T[None]).reshape(-1,3),(np.arange(len(P))[:,None,None]*6+Fc[None]).reshape(-1,3),m,False).visible_shadow=False
    r=np.random.default_rng(11); n=70; life=r.uniform(1.6,3.2,n); ph=r.uniform(0,1,n); u=(t/life+ph)%1; x=r.uniform(-2.1,2.1,n)+.10*np.sin(t*2.1+ph*20); y=r.uniform(-3.4,.9,n); z=-1.6+u*3.4; k=np.sin(np.pi*u); P=np.c_[x+.25*u,y,z]; s=r.uniform(.0020,.0052,n)*k*(1-ease(t,4.9,5.5)); ok=(s>.0006)&(np.linalg.norm(P-camera(t)[0],axis=1)>1.3)&((np.hypot(P[:,0],P[:,2])>1.12)|(t<1.6)&(y<-.35)); put('ember',P[ok],s[ok],I['em'])
    for h,n,sd,g in ((2.,500,3,.5),(4.,3600,4,1.)):
        d=t-h
        if not 0<d<2.1: continue
        r=np.random.default_rng(sd); a=r.uniform(0,TAU,n); q=np.where(r.random(n)<.78,r.uniform(.60,1,n),np.sqrt(r.uniform(.02,1,n))); late=q*.10; e=np.clip(d-late,0,None); go=1-np.exp(-5.5*e*r.uniform(.6,1.4,n)); P=np.c_[np.cos(a)*q*(1+.10*go)+.015*np.sin(5*e+a*7)*e,-dome(q)-.02-go*r.exponential(.16,n)*g,np.sin(a)*q*(1+.10*go)-.16*e**1.5*r.uniform(.4,1.5,n)]; ok=(e>0)&(r.random(n)>(d-.7)/1.3); put('dust%d'%sd,P[ok],(r.lognormal(math.log(.00115),.55,n)*np.clip(1-.35*d,0,1))[ok],I['du'])
def pose(I,t,blur=True):
    from mathutils import Matrix,Vector
    sc,L,cam=I['sc'],I['L'],I['cam']
    def look(o,p,q): p,q=Vector(p),Vector(q); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(q-p).to_track_quat('-Z','Y')
    f=fire(t); j=shake(t); e=ease(t,.75,3.35); P=camera(t)[0]
    a=math.radians(232-120*(t/2.6)); near=np.array([.80*math.cos(a)-.16,-.34,.80*math.sin(a)+.05]); far=np.array([-1.75+.5*math.sin(t*.8),-1.55,.95]); L['torch'].location=near*(1-e)+far*e; L['torch'].data.energy=(8.5*(1-e)+125*e)*f*(1+.5*max(0,j))*min(1,.10+t/.7)
    look(L['key'],(-3.0,-1.7,1.5),(0,0,0)); L['key'].data.energy=(26+20*e)*f*min(1,.15+t/.9); look(L['rim'],(2.1,-.55,-.5),(.3,0,-.1)); L['rim'].data.energy=(7+9*e)*fire(t+.7); look(L['top'],(-.6,-1.7,3.0),(0,0,0)); L['top'].data.energy=(8+20*e)*fire(t+1.9); look(L['sky'],(3.2,-2.2,-1.2),(0,0,0)); L['sky'].data.energy=10+16*e
    s=ease(t,2.75,4.0)*.55+ease(t,3.98,4.75)*.6; look(L['sweep'],(-3.4+6.4*s,-3.6,.4),(-.6+1.6*s,0,0)); L['sweep'].data.energy=60*ease(t,2.4,3.0)*(1+1.6*math.exp(-3.5*(t-4))*(t>=4))
    look(L['glow'],(-.75+.25*(t-3),-7.2,.42),(-.1,0,-.05)); L['glow'].data.energy=95*ease(t,1.6,3.2)*f
    I['hold'].rotation_euler=(math.pi/2+.011*j,.004*j,.007*j); I['hold'].location=(0,.012*j,0)
    ks=(-1,0,1) if blur else (0,); q0=None
    for d in (cam,cam.data): d.animation_data_clear()
    for k in ks:
        p,r,u,d=frame_of(t+k*.25/FPS); q=Matrix((r,u,-d)).transposed().to_quaternion()
        if q0 and q.dot(q0)<0: q.negate()
        q0=q; cam.location=p; cam.rotation_quaternion=q
        if blur: cam.keyframe_insert('location',frame=1+k*.5); cam.keyframe_insert('rotation_quaternion',frame=1+k*.5)
    sc.render.use_motion_blur=blur; sc.render.motion_blur_shutter=1.; sc.frame_set(1); _,_,fo,fs,_=camera(t); cam.data.dof.focus_distance=fo; cam.data.dof.aperture_fstop=fs; bits(I,t)
def draw(work,a,b,w,spp,step=1):
    grey=bool(os.environ.get('GREY')); I=build(work,grey); sc=I['sc']; out=work+('/grey' if grey else '/raw'); os.makedirs(out,exist_ok=True); r=sc.render; r.resolution_x,r.resolution_y=w,round(w*9/16/2)*2; r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; r.image_settings.compression=10
    r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=not grey; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'; c.use_light_tree=False; c.max_bounces=4; c.glossy_bounces=3; c.diffuse_bounces=2; c.sample_clamp_indirect=3; c.sample_clamp_direct=14; c.caustics_reflective=False; r.use_persistent_data=True; r.threads_mode='AUTO'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=float(os.environ.get('EXPO',.75))
    for i in range(a,b+1,step):
        o='%s/%04d.png'%(out,i)
        if os.path.exists(o) and not os.environ.get('AGAIN'): continue
        t0=time.time(); pose(I,i/FPS,not grey); c.seed=i; r.filepath=o+'.part.png'; import bpy; bpy.ops.render.render(write_still=True); os.replace(o+'.part.png',o); print('PICTURE',i,round(time.time()-t0,1),flush=True)
def drum(work,w,spp):
    """one great war drum, straight before us: skin drawn over a hoop, twisted rope round the rim, laced with cord"""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; rng=np.random.default_rng(2)
    def obj(n,V,F,m):
        me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(m); o=bpy.data.objects.new(n,me); col.objects.link(o); return o
    def grid(P,closed_u=False,closed_v=True): a,b=P.shape[:2]; i,j=np.meshgrid(np.arange(a if closed_u else a-1),np.arange(b if closed_v else b-1),indexing='ij'); q=lambda x,y:(x%a)*b+(y%b); return P.reshape(-1,3),np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],-1).reshape(-1,4)
    def mat(n,stops,rough,scale,bump,bs,stretch=(1,1,1),sub=0.):
        m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; k=m.node_tree.links.new; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; k(tc.outputs['Object'],mp.inputs[0]); z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale; z.inputs['Detail'].default_value=9; z.inputs['Roughness'].default_value=.62; k(mp.outputs[0],z.inputs['Vector']); c=N.new('ShaderNodeValToRGB'); e=c.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p_,v) in zip(e,stops): q.position=p_; q.color=(*v,1)
        k(z.outputs[0],c.inputs[0]); k(c.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sub; b.inputs['Subsurface Radius'].default_value=(.03,.012,.005); y=N.new('ShaderNodeTexNoise'); y.inputs['Scale'].default_value=bs; y.inputs['Detail'].default_value=7; k(mp.outputs[0],y.inputs['Vector']); u=N.new('ShaderNodeBump'); u.inputs['Distance'].default_value=bump; k(y.outputs[0],u.inputs['Height']); k(u.outputs[0],b.inputs['Normal']); return m,c,b
    skin,c,b=mat('skin',((.30,(.30,.150,.065)),(.48,(.55,.33,.17)),(.66,(.72,.50,.30))),.46,2.6,.006,38,sub=.15); N=skin.node_tree.nodes; k=skin.node_tree.links.new      # darker where the sticks have struck for years
    tc=N.new('ShaderNodeTexCoord'); L_=N.new('ShaderNodeVectorMath'); L_.operation='LENGTH'; k(tc.outputs['Object'],L_.inputs[0]); z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=5; z.inputs['Detail'].default_value=8; ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; k(z.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.34; k(L_.outputs['Value'],ad.inputs[2]); w2=N.new('ShaderNodeValToRGB'); e=w2.color_ramp.elements; e[0].position=.22; e[0].color=(.42,.30,.24,1); e[1].position=.78; e[1].color=(1,1,1,1); k(ad.outputs[0],w2.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; k(c.outputs[0],mx.inputs[6]); k(w2.outputs[0],mx.inputs[7]); k(mx.outputs[2],b.inputs['Base Color'])
    rope_,_,_=mat('rope',((.3,(.20,.115,.05)),(.7,(.58,.42,.23))),.85,30,.004,120); wood,_,_=mat('wood',((.30,(.050,.016,.008)),(.6,(.17,.060,.026)),(.75,(.26,.11,.05))),.38,3.2,.004,16,(1,1,.10))
    a=np.linspace(0,TAU,720,endpoint=False); prof=[(r_,-.010*(1-r_**2)) for r_ in np.linspace(.001,.97,60)]+[(1.0+.035*math.sin(q),-.035+.035*math.cos(q)) for q in np.linspace(0,1.9,12)]+[(1.030,-.10),(1.022,-.17),(1.018,-.20)]
    P=np.array([[(r_*math.cos(x),r_*math.sin(x),z_+(0 if r_<.97 else .0035*math.sin(x*61)*(z_<-.08))) for x in a] for r_,z_ in prof]); obj('skin',*grid(P),skin)
    zz=np.linspace(-.08,-1.9,60); P=np.array([[((.985+.11*math.sin(math.pi*min(1,(-z_)/1.9)))*math.cos(x),(.985+.11*math.sin(math.pi*min(1,(-z_)/1.9)))*math.sin(x),z_) for x in a] for z_ in zz]); obj('body',*grid(P),wood)
    def cord(path,rad,m,turns=0,strands=1,sides=9,closed=False):      # a rope: strands that wind round each other
        path=np.asarray(path,float); d=np.roll(path,-1,0)-np.roll(path,1,0) if closed else np.gradient(path,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; up=np.array([0,0,1.]) if closed else path*[1,1,0]; n=np.cross(d,up); n/=np.linalg.norm(n,axis=1)[:,None]; bb=np.cross(d,n); f=np.linspace(0,TAU*turns,len(path),endpoint=not closed)
        for s in range(strands):
            g=f+TAU*s/strands; o=(rad*.52 if strands>1 else 0); c_=path+o*(np.cos(g)[:,None]*n+np.sin(g)[:,None]*bb); q=np.linspace(0,TAU,sides,endpoint=False); rr=rad*(.56 if strands>1 else 1); obj('cord',*grid(c_[:,None]+rr*(np.cos(q)[None,:,None]*n[:,None]+np.sin(q)[None,:,None]*bb[:,None]),closed),m)
    A=np.linspace(0,TAU,2600,endpoint=False); ring=lambda R_,z_:np.c_[R_*np.cos(A),R_*np.sin(A),np.full(len(A),z_)]
    cord(ring(1.058,-.112),.036,rope_,96,3,closed=True); cord(ring(1.045,-.186),.024,rope_,140,3,closed=True)
    n=40
    for i in range(n*2):
        u=np.linspace(0,1,50); th=TAU*(i+(u if i%2 else -u)*1.+(i%2==0))/(n*2); z_=-.19-1.55*u; R_=1.03+.085*np.sin(math.pi*np.clip(-z_/1.9,0,1)); cord(np.c_[R_*np.cos(th),R_*np.sin(th),z_],.013,rope_,20,2,7)
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.10,.16,.30,1); W.node_tree.nodes['Background'].inputs[1].default_value=.03
    def lamp(co,at,c_,e_,sx,sy): d=bpy.data.lights.new('l','AREA'); d.shape='RECTANGLE'; d.size,d.size_y=sx,sy; d.color=c_; d.energy=e_; o=bpy.data.objects.new('l',d); o.location=co; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(at)-Vector(co)).to_track_quat('-Z','Y'); o.visible_camera=False; col.objects.link(o)
    lamp((-3.0,-1.3,1.25),(-.1,0,0),(1,.58,.27),190,.7,1.1); lamp((2.6,1.9,.75),(.3,.2,0),(1,.42,.14),85,.6,1.0); lamp((.5,3.2,1.6),(0,0,0),(.40,.55,1),7,3,.8); lamp((-2.2,-3.2,-.4),(0,-.6,-.6),(1,.50,.20),75,.8,1.2)
    c=bpy.data.cameras.new('c'); c.lens=LENS; c.sensor_width=36; el=math.radians(14.5); D=4.55; o=bpy.data.objects.new('c',c); o.location=(0,-D*math.cos(el),D*math.sin(el)); o.rotation_euler=(math.pi/2-el,0,0); c.shift_y=.105; c.dof.use_dof=True; c.dof.focus_distance=D-.85; c.dof.aperture_fstop=2.2; col.objects.link(o); sc.camera=o
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=w,round(w*9/16/2)*2; q=sc.cycles; q.samples=spp; q.use_denoising=True; q.denoiser='OPENIMAGEDENOISE'; q.max_bounces=5; q.sample_clamp_indirect=3; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.filepath=os.path.abspath(work+'/drum.png'); bpy.ops.render.render(write_still=True)
def join(work,plate,w,only=None):
    """shield over night; the first picture of scene 1 turns into view exactly as the camera turns (a pure turn), dark at first, and stands still as the last picture"""
    from PIL import Image
    from scipy.ndimage import map_coordinates,gaussian_filter
    h=round(w*9/16/2)*2; out=work+'/film'; os.makedirs(out,exist_ok=True); real=np.asarray(Image.open(plate).convert('RGB').resize((w,h),Image.LANCZOS),np.float32)/255; fpx=w*LENS/36; yy,xx=np.mgrid[:h,:w].astype(np.float32); X=(xx-w/2+.5)/fpx; Y=-(yy-h/2+.5)/fpx; low=gaussian_filter(real,(h*.012,h*.012,0))
    night=np.array([.018,.024,.040])*(1-.45*(yy/h))[...,None]+np.array([.085,.036,.012])*np.exp(-(((xx/w-.18)/.42)**2+((yy/h-.35)/.6)**2))[...,None]*.42
    for i in only or range(144):
        t=i/FPS; tl=TILT-camera(t)[4]; k=ease(t,4.15,5.95); c,s=math.cos(tl),math.sin(tl)      # a ray of this picture, seen from the last camera
        den=c-Y*s; yq=(Y*c+s)/den; u=X/den*fpx+w/2-.5; v=h/2-.5-yq*fpx; f=fire(t)*(1-k)+k; img=night*f*(1-ease(t,4.6,5.7))
        if t>4.05:
            soft=1-ease(t,4.7,5.8); P=np.stack([map_coordinates(real[...,j]*(1-soft)+low[...,j]*soft,[np.clip(v,0,h-1),np.clip(u,0,w-1)],order=1) for j in range(3)],-1); off=max(0.,-float(v[0,w//2])/h); q=np.clip((v/h+.002)/max(.004,min(.62,off*2.6)),0,1); inside=q*q*(3-2*q) if off>.002 else np.ones_like(v)      # above its upper edge is night, until it has come to rest
            up=v/h; wake=np.clip((ease(t,4.35,5.85)*1.75-(1-np.clip(up,0,1))*.75),0,1); wake=wake*wake*(3-2*wake); wake=wake if i<143 else np.ones_like(wake); img=img*(1-np.clip(inside*wake,0,1)[...,None])+P*(inside*wake)[...,None]
        if i==143: img=real.copy()
        g='%s/raw/%04d.png'%(work,i); 
        if os.path.exists(g):
            a=np.asarray(read16(g,w,h),np.float32)/65535; al=a[...,3:]; col=a[...,:3]; L_=col*al; bl=lambda s_:gaussian_filter(np.maximum(L_-.62,0),(s_,s_,0)); img=img*(1-al)+L_; img=1-(1-np.clip(img,0,1))*(1-np.clip((bl(h*.008)*.55+bl(h*.035)*.8)*np.array([1,.62,.30]),0,1)*(1-ease(t,5.3,5.8)))
        img=img*ease(t,-.25,.7); Image.fromarray((np.clip(img+(np.random.default_rng(i).random((h,w,1))-.5)/255,0,1)*255+.5).astype(np.uint8)).save('%s/%04d.png'%(out,i),compress_level=1)
def read16(f,w,h):
    import subprocess; return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=%d:%d'%(w,h),'-f','rawvideo','-pix_fmt','rgba64le','-'],capture_output=True).stdout,np.uint16).reshape(h,w,4)
if __name__=='__main__':
    k,work=sys.argv[1:3]; os.makedirs(work,exist_ok=True)
    if k=='relief': relief(work)
    if k=='draw': draw(work,*map(int,sys.argv[3:]))
    if k=='drum': drum(work,*map(int,sys.argv[3:]))
    if k=='join': join(work,sys.argv[3],int(sys.argv[4]),[int(q) for q in sys.argv[5:]])
