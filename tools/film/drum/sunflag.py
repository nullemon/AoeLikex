"""The flag of the game's intro (tools/blender/opening_film.py: Flag, sun_flag, flag_mat) for scenes 10b and 11 of "The Drum": worn orange-red linen, sewn-on sun with the lotus, golden border, seams, patches, holes, notched end, sleeve, cords.
    python sunflag.py bake      calculates the cloth anew, one run for both scenes -> sunflag.npz (only numpy, scipy; not needed for drawing)
    python sunflag.py paint     paints the cloth -> sunflag.png, sunflag_a.png (not needed for drawing)
    python sunflag.py check     counts for every picture: cloth through itself, through the pole, cord through the cloth
The cloth is kept in the frame of the pole (top = 0, pole along z, the loose end goes to +x, the eye stands at -y), 2.7 x 1.7 m; K10, K11 make it as large as the scenes need."""
import sys,os,math,numpy as np; _h=os.path.dirname(os.path.abspath(__file__)); _b=os.path.join(os.path.dirname(os.path.dirname(_h)),'blender')
K11=1.33; K10=.62*K11; NU,NV=91,57; FIRST,LAST=990,1201; DOWN=.244; LONG,HIGH=2.7,1.7
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def film():
    if _b not in sys.path: sys.path.append(_b)
    a=sys.argv; sys.argv=a[:1]
    try: import opening_film as F
    finally: sys.argv=a
    return F
def poles():
    """foot-to-top of the pole in scene 10 for every moment: (top, way up)"""
    import scene10 as S; f=lambda t: (lambda p,u,l: (p+u*(l-DOWN),u))(*S.pole(t)); return f
def turn(u):
    """the turning that brings z onto u"""
    v=np.cross([0,0,1.],u); c=u[2]; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
class Wind:
    """the intro's wind, but it comes up only while he sets the pole"""
    def __init__(s,OC,mean,gust,seed): s.w=OC.Wind(mean,gust,seed); s.mean=s.w.mean; s.up=lambda t: .30+.70*float(sm(41.55,42.45,t)); s.swell=lambda t: s.up(t)*(1+.45*(s.w.swell(t)-1))
    def __call__(s,P,t): w=s.w; return s.mean*s.swell(t)+s.up(t)*(np.sin((P-s.mean*t)@w.K.T+w.p+w.w*t)@w.A)
def bake(out='sunflag.npz',mean=(6.9,.9,0),gust=.34,seed=4,sub=36,first=FIRST,last=LAST):
    import time; from scipy.spatial import cKDTree; F=film(); OC=F.OC; W=Wind(OC,mean,gust,seed); pl=poles(); t1=1031/24; T1=pl(t1)[0]
    def top(t):
        a,u=pl(min(t,t1+.001)); q=float(sm(t1,t1+.35,t)); u=u*(1-q)+np.array([0,0,1.])*q; u=u/np.linalg.norm(u); return (a-T1)/K10,u
    class Fl(F.Flag):
        def pole(s,t): return np.zeros(3)
        def tie(s,t): a,u=top(t); z=s.rest[s.pins][:,2]; z=-.12+(z-z[0])*(1-s.slack); return a+z[:,None]*u+turn(u)@np.array([.030,0,0])
    f=Fl(foot=(0,0,0),top=0.,long=LONG,high=HIGH,end=.46,cut=.27,kg=.19,wind=W,seed=seed,nu=NU,nv=NV,ties=15,slack=.012,live=1.); c=f.c; d=HIGH/56
    R=.040; I=np.arange(NU*NV); mat=np.stack([I//NV,I%NV],1); pair=[np.zeros((0,2),int),0]
    def own(P,old):      # no thread comes nearer than this to another part of the cloth
        if pair[1]%3==0: q=cKDTree(P).query_pairs(R+.03,output_type='ndarray'); far=(np.abs(mat[q[:,0]]-mat[q[:,1]]).max(1)>2); pair[0]=q[far]
        pair[1]+=1; q=pair[0]
        if len(q):
            e=P[q[:,0]]-P[q[:,1]]; l=np.linalg.norm(e,axis=1)+1e-9; h=l<R
            if h.any(): q=q[h]; m=e[h]*((R-l[h])/l[h]*.5)[:,None]; P=P.copy(); n=np.maximum(np.bincount(q.ravel(),minlength=len(P)),1)**.5; np.add.at(P,q[:,0],m/n[q[:,0],None]); np.add.at(P,q[:,1],-m/n[q[:,1],None])
        return P
    def stick(P,old):    # nor to the pole
        a,u=top(c.t); r=P-a; z=r@u; e=r-z[:,None]*u; l=np.linalg.norm(e,axis=1)+1e-9; h=(l<.046)&(z<.05)&(mat[:,0]>2); P=P.copy(); P[h]+=(e*((.046-l)/l)[:,None])[h]; return P
    c.hits+=[own,stick]
    # the cords hang from the top before the cloth, heavier than in the intro: they do not lie over the sun
    N=26; cords=[]
    for i in (0,1): q=OC.Cloth(np.stack([0*np.arange(N)+.03,-.045-.03*i+0*np.arange(N),-.037*np.arange(N)],1),.0035); q.cord(range(N),.004); q.pin([0]); q.drag=4.5; cords.append(q)
    k0=first-72; t=k0/24; T=f.tie(t); P=f.rest*[.55,1,1]; P[:,1]+=.10*np.sin(P[:,0]*9+2*P[:,2])*np.clip(P[:,0]*3,0,1); a,u=top(t); c.P=P+a+[.030,0,-.12]; c.P[f.pins]=T; c.goal=c.P.copy(); c.t=t; O=[];C=[]; t0=time.time()
    for q,i in zip(cords,(0,1)): q.P+=a; q.goal=q.P.copy(); q.t=t
    for k in range(k0+1,last+1):
        t=k/24; G=c.goal.copy(); G[f.pins]=f.tie(t); c.step(1/24,sub,f.air,G); a,u=top(t); tr2d=cKDTree(c.P[:,[0,2]])
        for i,q in enumerate(cords):
            r_=W(q.P,t)-q.V; q.V+=1/24*.05*r_*np.linalg.norm(r_,axis=1,keepdims=True); g=q.goal.copy(); g[0]=a+turn(u)@np.array([.0,-.05-.012*i,-.03-.05*i])
            def off(P,old):
                P=P.copy(); d_,j=tr2d.query(P[:,[0,2]]); y=c.P[j,1]-.030; h=(d_<.06)&(P[:,1]>y); h[0]=False; P[h,1]=y[h]      # always on the eye's side of the cloth
                r=P-a; z=r@u; e=r-z[:,None]*u; l=np.linalg.norm(e,axis=1)+1e-9; h=(l<.05)&(z<.02); h[0]=False; P[h]+=(e*((.05-l)/l)[:,None])[h]; h=(np.abs(r[:,0])<.09)&(P[:,1]>a[1]-.05); h[0]=False; P[h,1]=a[1]-.05
                if i: d_,j=tr2.query(P); e=P-cords[0].P[j]; h=d_<.022; h[0]=False; P[h]+=e[h]/np.maximum(d_[h],1e-6)[:,None]*(.022-d_[h])[:,None]
                e=P-old; l=np.linalg.norm(e,axis=1)+1e-9; top_=4./24/16; return old+e*np.minimum(1,top_/l)[:,None]
            if i: tr2=cKDTree(cords[0].P)
            q.hits=[off]; q.step(1/24,16,None,g,2)
        if k>=first: M=turn(u); O.append((c.P-a)@M); C.append([(q.P-a)@M for q in cords])
        if k%24==0: print(k,'%.0f s'%(time.time()-t0),flush=True)
    O=np.array(O); C=np.array(C); qz=lambda X: np.diff(np.round(X*5000).astype(np.int32),axis=0,prepend=np.zeros((1,)+X.shape[1:],np.int32)).astype(np.int16); np.savez_compressed(os.path.join(_h,out),first=first,cloth=qz(O),cords=qz(C),uv=f.uv.astype('f'),rest=f.rest.astype('f'))
_Z={}
def load(name='sunflag.npz'):
    if name not in _Z: z=np.load(os.path.join(_h,name)); _Z[name]=dict(first=int(z['first']),cloth=np.cumsum(z['cloth'].astype(np.int32),0)/5000.,cords=np.cumsum(z['cords'].astype(np.int32),0)/5000.,uv=z['uv'],rest=z['rest'])
    return _Z[name]
def at(t,what='cloth'):
    """cloth or cords at any moment, smooth between the pictures"""
    z=load(); A=z[what]; f=np.clip(t*24-z['first'],0,len(A)-1.001); i=int(f); g=f-i; p=lambda j: A[min(max(j,0),len(A)-1)]; a,b,c,d=p(i-1),p(i),p(i+1),p(i+2); return b+.5*g*(c-a+g*(2*a-5*b+4*c-d+g*(3*(b-c)+d-a)))
def crossings(P):
    from scipy.spatial import cKDTree
    I=np.arange(NU*NV).reshape(NU,NV); a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel(); T=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; E=np.r_[np.c_[I[:-1].ravel(),I[1:].ravel()],np.c_[I[:,:-1].ravel(),I[:,1:].ravel()]]; return pierce(P,T,P[E[:,0]],P[E[:,1]],lambda k,j: (np.abs(E[k,0]//NV-T[j,0]//NV)>2)|(np.abs(E[k,0]%NV-T[j,0]%NV)>2))
def pierce(P,T,A,B,ok=None):
    from scipy.spatial import cKDTree
    L=cKDTree(P[T].mean(1)).query_ball_point((A+B)/2,.06); k=np.repeat(np.arange(len(A)),[len(l) for l in L]); j=np.array([x for l in L for x in l],int)
    if not len(k): return 0
    if ok is not None: m=ok(k,j); k,j=k[m],j[m]
    o=A[k]; D=B[k]-o; a,b,c=(P[T[j,i]] for i in range(3)); e1,e2=b-a,c-a; h=np.cross(D,e2); de=(e1*h).sum(1); de=np.where(abs(de)<1e-14,1e-14,de); s=o-a; u=(s*h).sum(1)/de; q=np.cross(s,e1); v=(D*q).sum(1)/de; t=(e2*q).sum(1)/de; return int(((u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=1)).sum())
def check():
    I=np.arange(NU*NV).reshape(NU,NV); a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[1:,1:].ravel(),I[:-1,1:].ravel(); T=np.r_[np.c_[a,b,c],np.c_[a,c,d]]; z=load(); R=[]
    for k in range(994,1201):
        P=at(k/24); C=at(k/24,'cords'); R.append((k,crossings(P),sum(pierce(P,T,q[1:-1],q[2:]) for q in C),np.hypot(P[3*NV:,0],P[3*NV:,1]).min(),P[-1].mean() if 0 else P[:,0].max(),P[I[33,28]][2]))
    v=[np.linalg.norm(at(k/24,'cords')-at((k-1)/24,'cords'),axis=-1).max() for k in range(995,1201)]; print('fastest cord %.2f m a picture at'%max(v),995+int(np.argmax(v))); R=np.array(R); bad=R[(R[:,1]>0)|(R[:,2]>0)]; print('pictures',len(R),'cloth through itself in',int((R[:,1]>0).sum()),'cord through cloth in',int((R[:,2]>0).sum()),'nearest to the pole %.3f'%R[:,3].min()); print(bad[:40,:3].astype(int).tolist()); return R
def paint():
    from PIL import Image
    F=film(); p=os.path.join(_h,'sunflag.png'); F.sun_flag(p,(LONG,HIGH)); 
    for q in (p,p[:-4]+'_a.png'): im=Image.open(q); Image.merge(im.mode,[c.resize((1890,1190),Image.LANCZOS) for c in im.split()]).save(q,optimize=True)      # each channel alone: the fourth is no mask
class Show:
    """the flag in Blender. place(t): 4x4 from the pole's frame into the scene. foot: how far the pole goes down (in the flag's measure); pole: thickness below and above"""
    def __init__(s,air,place,foot,pole,tone=(.47,.34,.34),through=.5,gain=1.,veil=True):
        import bpy; F=film(); OC=F.OC; s.F=F; s.k=3; s.place=place; old=set(bpy.data.materials); a,b=(NU-1)*3+1,(NV-1)*3+1; z=load(); uv=OC.finer(np.c_[z['uv'],0*z['uv'][:,:1]].astype(float),NU,NV,3).reshape(-1,3); met=OC.finer(z['rest'].astype(float),NU,NV,3).reshape(-1,3)[:,[0,2,1]]
        M=F.flag_mat(os.path.join(_h,'sunflag.png')); g=dict(at=np.c_[uv[:,0],1-uv[:,1],0*uv[:,0]],metre=met); s.cloth=F.flat_mesh('sunflag',np.zeros((a*b,3)),OC.grid_faces(a,b),M,g)
        # under this low sun the colours are taken down, so that the sun on it stays gold and the linen warm red
        T=M.node_tree; im=next(n for n in T.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('sunflag.png')); to=[l.to_socket for l in im.outputs[0].links]; mx=T.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tone,1); T.links.new(im.outputs[0],mx.inputs[6]); [T.links.new(mx.outputs[2],q) for q in to]
        for n in T.nodes:
            if n.type=='MIX_SHADER' and not n.inputs[0].is_linked: n.inputs[0].default_value=through
            if n.type=='MAP_RANGE' and abs(n.inputs[3].default_value-1.35)<1e-3: n.inputs[3].default_value*=gain; n.inputs[4].default_value*=gain      # how much light comes through the cloth
        # the sleeve goes round the pole, drawn together at the ties
        n,k=150,24; zz=np.linspace(-.095,-.12-HIGH*.988-.025,n); w=np.arange(k+1)*2*np.pi/k; ties=np.linspace(-.13,-.11-HIGH*.988,6); near=np.exp(-((zz[:,None]-ties)/.045)**2).max(1); r=(.0385-.005*near)[:,None]+.0022*np.sin(w*5+zz[:,None]*11)*(1-near)[:,None]+.0015*np.sin(zz[:,None]*47+w*2); V=np.stack([r*np.cos(w),r*np.sin(w),np.broadcast_to(zz[:,None],r.shape)],-1).reshape(-1,3); v_=np.broadcast_to(((-.12-zz)/HIGH)[:,None],r.shape).ravel(); u_=np.broadcast_to(.006+.018*np.abs(np.sin(w)),r.shape).ravel(); sl=F.flat_mesh('sleeve',V,OC.grid_faces(n,k+1),M,dict(at=np.c_[u_,1-np.clip(v_,0,1),0*u_],metre=np.c_[np.broadcast_to(w*.034,r.shape).ravel(),V[:,2],0*u_]))
        # pole and knob as in the intro
        N=F.Mat('lacquer'); q=N.attr('rest'); g_=N.noise(N.v('MULTIPLY',q,(30.,30.,1.2)),1.,5,.6); wear=N.map(N.noise(q,7.,6,.7),.50,.62); N.set(Base_Color=N.mix(wear,N.mix(g_,'#3b1410','#54201a'),'#7c5a38'),Roughness=N.map(wear,0,1,.38,.8),Normal=N.bump(N.f('ADD',N.f('MULTIPLY',g_,.002),N.f('MULTIPLY',wear,-.0015)),1.,.8)); zz=np.linspace(-foot,.02,60); P,f,_=F.pipe(np.c_[.004*np.sin(zz*2.3)*(zz<-2),.003*np.sin(zz*3.1+1)*(zz<-2),zz],np.linspace(*pole,60),20); st=F.flat_mesh('pole',P,f,N.m,dict(rest=P))
        B=F.Mat('brass'); q=B.attr('rest'); g_=B.noise(q,34.,5,.65); B.set(Base_Color=B.mix(B.map(g_,.42,.66),'#c79a45','#6b4a1e'),Metallic=.95,Roughness=B.map(g_,.35,.7,.24,.55),Normal=B.bump(g_,.002,.5)); h=np.array((0,.02,.035,.05,.075,.10,.125,.14,.155,.19,.25,.32,.40,.45)); r=np.array((.030,.034,.027,.030,.052,.058,.048,.026,.020,.040,.052,.036,.014,.002)); P,f,_=F.pipe(np.c_[0*h,0*h,h-.0],r,28); kn=F.flat_mesh('knob',P,f,B.m,dict(rest=P))
        s.stiff=[sl,st,kn]; C=at(41.5,'cords'); mt=F.plain('cord','#5d4520',.8,.002,120); s.cords=[F.flat_mesh('cord',*F.Banner.cordmesh(None,c),mt) for c in C]
        for m in set(bpy.data.materials)-old: 
            if veil: air.veil([m])
    def shape(s,t):
        M=np.asarray(s.place(t)); w=lambda P: np.asarray(P).reshape(-1,3)@M[:3,:3].T+M[:3,3]; C=at(t,'cords'); P=at(t).copy(); P[:NV,:2]*=.5; return [w(s.F.OC.finer(P,NU,NV,3))]+[w(s.F.Banner.cordmesh(None,c)[0]) for c in C]
    def put(s,t,blur=False):
        from mathutils import Matrix
        A=s.shape(t); D=[(a-b)*2 for a,b in zip(s.shape(t+1/96),s.shape(t-1/96))] if blur else None
        for i,o in enumerate([s.cloth]+s.cords):
            d=o.data; d.vertices.foreach_set('co',A[i].astype('f').ravel())
            if blur: v=d.attributes.get('velocity') or d.attributes.new('velocity','FLOAT_VECTOR','POINT'); v.data.foreach_set('vector',D[i].astype('f').ravel())
            d.update()
        if blur: import shoot; [shoot.key(o,s.place(t-.25/24),s.place(t),s.place(t+.25/24),True) for o in s.stiff]
        else:
            for o in s.stiff: o.matrix_world=Matrix(np.asarray(s.place(t)).tolist())
if __name__=='__main__': dict(bake=bake,paint=paint,check=check)[sys.argv[1]]()
