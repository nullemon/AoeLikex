"""charge.py : the charging enemies of scene 6b (owner, 2 January 2027: uneven, fierce, running for their life, some still running after the shots).
Eight dressed men of scene 9r on recorded runs (run9/*.npz from bake2.py), each put in many places with his own start in the step, own speed, own size, own cloth colours, own line.
where(t) gives for every man: who, picture in his run, place, turn, size, lean, fall.   Nobody slides: way and steps come from the same recording."""
import os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); DIR=os.environ.get('RUN9',os.path.join(HERE,'..','..','run9')); WHO=['E1','E2','E3','E4','E5','A1','A2','A3']
ease=lambda u: (lambda x: x*x*(3-2*x))(min(1.,max(0.,u))); _Z={}
def load(n):
    """his pictures and a long loop: the two moments that are most alike, far apart, mixed over six pictures"""
    if n in _Z: return _Z[n]
    z=dict(np.load(os.path.join(DIR,n+'.npz'),allow_pickle=True)); V=z['V']; S=V[:,::97].astype('f')/8000; N=len(V); best=(9e9,); lo=7 if n=='E1' else 27 if n[0]=='E' else 42      # before that the spears are still up
    for i in range(lo,N-36):
        for j in range(i+(44 if n=='E1' else 34),N-1):
            d=((S[i]-S[j])**2).sum()+4*(((S[i]-S[i-1])-(S[j]-S[j-1]))**2).sum(); d*=1-.004*(j-i); best=min(best,(d,i,j))
    z['i'],z['j']=best[1:]; z['err']=math.sqrt(best[0]/S.shape[1]); z['step']=np.diff(z['path'],axis=0); _Z[n]=z; return z
def frame(z,k):
    """picture number that never ends -> (a,b,share of b)"""
    i,j=z['i'],z['j']; L=j-i; k=i+(k-i)%L if k>=i else k; w=max(0.,(k-(j-6))/6.); return k,w,L
def pose(z,k):
    V=z['V']; k,w,L=frame(z,k); at=lambda q: (lambda a,f: V[a].astype('f')*(1-f)+V[min(a+1,len(V)-1)].astype('f')*f)(int(q),q-int(q)); X=at(k)
    if w>0: u=w*w*(3-2*w); X=X*(1-u)+at(k-L)*u
    return X/8000
def way(z,k0,k1):
    """how far he has come from picture k0 to k1 of his run"""
    if not 'cum' in z:
        i,j=z['i'],z['j']; P=np.zeros((1400,2)); p=np.zeros(2); St=z['step']
        for q in range(1,len(P)):
            k,w,L=frame(z,q-.5); a=St[min(int(k),len(St)-1)]; 
            if w>0: a=a*(1-w)+St[min(int(k-L),len(St)-1)]*w
            p=p+a; P[q]=p
        z['cum']=P
    f=lambda k: np.array([np.interp(k,np.arange(1400),z['cum'][:,q]) for q in (0,1)]); return f(k1)-f(k0)

# ---- who is where ---------------------------------------------------------------------------------------------------------------
# foremost: man, place at 29.0 s (x,y), rate (1 = as recorded, about 4 m/s), coat and turban
BLUE,SLATE,GREY,GREEN,CHAR,TEAL,RUST,SAND,WHITE,MUST=(.035,.060,.170),(.10,.13,.18),(.20,.21,.22),(.045,.085,.050),(.035,.035,.042),(.03,.11,.12),(.20,.045,.025),(.33,.25,.15),(.55,.53,.48),(.40,.22,.04)
FRONT=[('E1',4.35,-3.1,1.30,BLUE,RUST),('E4',6.1,-5.0,1.36,SLATE,WHITE),('E2',3.0,-5.9,1.38,GREEN,BLUE),('E5',7.9,-6.3,1.34,CHAR,MUST),('E3',5.1,-7.5,1.30,TEAL,GREY),('E1',9.6,-8.1,1.33,RUST,CHAR),('E4',2.6,-9.2,1.40,GREY,RUST),('A2',7.0,-9.2,1.34,BLUE,SAND),('E2',11.6,-7.2,1.36,SLATE,BLUE),('A1',4.2,-10.9,1.36,SAND,BLUE),('E5',9.2,-11.2,1.33,GREY,WHITE),('A3',14.6,-9.4,1.35,CHAR,SLATE)]
MARK={}
DOWN=[]      # nobody is seen dying (the lead, 2 January 2027)
COATS=[BLUE,SLATE,GREY,GREEN,CHAR,TEAL,RUST,SAND,WHITE,BLUE,SLATE]; TURBANS=[WHITE,BLUE,RUST,GREY,MUST,CHAR,SAND,TEAL]
MEN=[]
def cast(many=66):
    if MEN: return MEN
    r=np.random.default_rng(41); P=[]
    def add(n,xy,rate,coat,tur,fall,lean,trip=None):
        z=load(n); k0=float(r.uniform(z['i']-6,z['i']+30)) if not P else float(z['i']-6+(len(P)*13.7+r.uniform(0,5))%36); P.append(dict(n=n,end=np.array(xy,float),rate=rate,k0=k0,turn=r.uniform(-.10,.10),size=r.uniform(.94,1.07),coat=coat,tur=tur,fall=fall,lean=lean,trip=trip,mirror=bool(r.random()<.35 and xy[1]<-22),aim=math.radians(r.uniform(2,24)),shade=float(r.uniform(.5,1.3)),beat=(r.uniform(.4,1.3),r.uniform(0,6.28))))
    for j,(n,x,y,rate,c,u) in enumerate(FRONT): add(n,(x,y),rate,c,u,None,math.radians(r.uniform(8,14)),trip={2:26.72,7:26.95,10:27.10}.get(j))
    for n,x,y,rate,c,u,f in DOWN: add(n,(x,y),rate,c,u,f,math.radians(r.uniform(8,13)))
    k=0
    while len(P)<many and k<6000:      # the others: a torn swarm, no rows; ends = where they would be at 29.0 s
        k+=1; d=r.uniform(0,1)**.8; y=-6.-31*d; x=r.uniform(-1+.0*y,9-1.15*y); 
        if min(np.hypot(*((q['end']-[x,y])*[1,.55])) for q in P)<1.05: continue
        if y>-12.5 and x<15: continue      # the foremost have room
        fall=None
        j=len(P); add(WHO[(j*5+int(r.integers(0,3)))%8],(x,y),float(r.uniform(1.18,1.46)),COATS[int(r.integers(len(COATS)))],TURBANS[int(r.integers(len(TURBANS)))],fall,math.radians(r.uniform(6,15)),trip=float(r.uniform(26.3,28.2)) if fall is None and r.random()<.12 else None)
    T=np.arange(26.,29.01,.125); G=np.array([[where(m,t) for t in T] for m in P]); fixed=len(FRONT)+len(DOWN); keep=list(range(fixed))
    for i in range(fixed,len(P)):
        if min(np.hypot(*(G[i]-G[j]).T).min() for j in keep)>.72: keep.append(i)
    MEN.extend(P[i] for i in keep); MEN[0]['first']=True; return MEN
FPS=24; FALLS=.80
def clock(m,t):
    """picture of his run at film second t; who falls runs out within FALLS seconds; the pace is never quite even"""
    a,b=m['beat']; f=lambda q: m['k0']+12+FPS*m['rate']*((q-26.)+.030*math.sin(a*3*(q-26)+b)); tf=m['fall']
    if tf is None or t<=tf: return f(t)
    u=min(1.,(t-tf)/FALLS); return f(tf)+FPS*m['rate']*FALLS*(u-u**3/3*1.0-.0)*.72
def level(z,X,m):
    """the spear is laid forward: turned about the hand that holds it, until its point looks at the gunmen"""
    if 'pole' not in z:
        names=[str(q) for q in z['mats']]; ids=[i for i,q in enumerate(names) if q in('wood','blade','socketiron')]; z['pole']=None
        if 'socketiron' in names:
            v=np.unique(z['F'][np.isin(z['MI'],ids)]); w=np.unique(z['F'][z['MI']==names.index('wood')]); X0=z['V'][z['i']].astype('f')/8000; A_=X0[w].mean(0); D_=np.linalg.svd(X0[w]-A_,full_matrices=False)[2][0]; r_=np.unique(z['F'][np.isin(z['MI'],[i for i,q in enumerate(names) if q.startswith(('brass','strapl','leather'))])]); q_=X0[r_]-A_; near=np.linalg.norm(q_-np.outer(q_@D_,D_),axis=1)<.035; v=np.union1d(v,r_[near & (np.abs(q_@D_)>.35)]); z['pole']=(v,w)      # its rings go with it
    if z['pole'] is None: return
    v,w=z['pole']; W_=X[w]; c=W_.mean(0); d=np.linalg.svd(W_-c,full_matrices=False)[2][0]; d=d if d[2]>0 or d[1]>.8 else -d; a=(W_-c)@d; g=c+d*(a.min()+.39*(a.max()-a.min()))      # the hand
    el=math.atan2(d[2],math.hypot(d[0],d[1])); want=min(el,m['aim']+.10*math.sin(el*9)); h=np.array([math.copysign(.05,g[0])+.10*math.sin(m['aim']*40),1.,0]); h/=np.linalg.norm(h); n=h*math.cos(want)+np.array([0,0,math.sin(want)]); k=np.cross(d,n); q=float(d@n); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+K+K@K/(1+q); X[v]=(X[v]-g)@R.T+g
def where(m,t):
    """his place on the field"""
    z=load(m['n']); D=way(z,clock({**m,'fall':None},29.),clock(m,t))*([-1,1] if m['mirror'] else [1,1]); c,w=math.cos(m['turn']),math.sin(m['turn']); return m['end']+np.array([c*D[0]-w*D[1],w*D[0]+c*D[1]])*m['size']
def raised(z,X,m,k):
    """the leader holds his sword high: upper arm up from the shoulder, forearm up from the elbow, the blade goes with the hand"""
    if 'J' not in z: z['J']=np.load(os.path.join(DIR,m['n']+'_joints.npz'))['J']
    q,w,L=frame(z,k); f=lambda q: z['J'][int(q)]*(1-q%1)+z['J'][min(int(q)+1,len(z['J'])-1)]*(q%1); J=f(q)
    if w>0: u=w*w*(3-2*w); J=J*(1-u)+f(q-L)*u
    S,E,H,G,B=J; unit=lambda v: v/np.linalg.norm(v)
    def turn(a,b): a,b=unit(a),unit(b); v=np.cross(a,b); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+a@b)
    sm=lambda x: (lambda c: c*c*(3-2*c))(np.clip(x,0,1)); ua,fa=unit(E-S),unit(H-E); la,lf=np.linalg.norm(E-S),np.linalg.norm(H-E)
    a=(X-S)@ua; b=(X-E)@fa; da=np.linalg.norm(X-S-np.outer(np.clip(a,0,la),ua),axis=1); db=np.linalg.norm(X-E-np.outer(np.clip(b,0,lf+.13),fa),axis=1); g=(X-G)@B; dg=np.linalg.norm(X-G-np.outer(g,B),axis=1); sword=np.zeros(len(X),bool); sword[np.unique(z['F'][np.isin(z['MI'],[i for i,q in enumerate(z['mats']) if str(q).startswith(('sword','hilt'))])])]=True; sword|=(dg<.075)&(g>-.16)&(g<.25)
    w2=np.where(db<.10,sm((b+.035)/.07),0.)*(db<=da+.03); w2[sword]=1.; w1=np.where((da<.105)|(db<.10),sm((a+.02)/.11),0.); w1=np.maximum(w1,w2)
    R1=turn(E-S,np.array([.17,.02,.17])+.25*(E-S)); R2=turn(H-E,np.array([.06,.10,.23])+.20*(H-E)); E2=S+R1@(E-S); Y=S+(X-S)@R1.T; Z=E2+(X-E)@R2.T; M_=X*(1-w1[:,None])+Y*w1[:,None]; X[:]=M_*(1-w2[:,None])+Z*w2[:,None]
def face(z,X):
    """the leader's face from near: two brows instead of one bar, set higher and drawn down towards the nose, open eyes, no skin shining through the beard; all in the frame of his own head, so it goes with every step. Returns the middle of the eyes"""
    if 'face' not in z:
        names=[str(q) for q in z['mats']]; of=lambda k: np.unique(z['F'][np.isin(z['MI'],[i for i,q in enumerate(names) if q.startswith(k)])]); z['face']=dict(eye=of('eyeball'),tur=of('turban'),hair=of('hair'),skin=of('skin')); z['face']['new']=True
    g=z['face']; E=X[g['eye']]; c0=E.mean(0); d=np.linalg.svd(E-c0,full_matrices=False)[2][0]; w=(E-c0)@d; l,r_=E[w<0].mean(0),E[w>=0].mean(0); e0=(l+r_)/2; r=r_-l; r/=np.linalg.norm(r); r=r*(1. if r[0]>0 else -1.)
    v=X[g['tur']].mean(0)-e0; v-=r*(v@r); v/=np.linalg.norm(v); q=np.cross(v,r); th=math.radians(51); u=v*math.cos(th)+q*math.sin(th); f=q*math.cos(th)-v*math.sin(th)
    if g.pop('new',False):      # which hairs are brows: fixed once, they stay the same in all pictures
        S=X[g['hair']].reshape(-1,8,3)-e0; m=S.mean(1); a,b,c=m@r,m@u,m@f; k=(b>.004)&(b<.045)&(np.abs(a)<.062)&(c>-.005); rr=np.random.default_rng(5).random(len(k)); g['brow']=k; e_=np.abs(b-np.median(b[k]))/max(1e-4,np.ptp(np.percentile(b[k],[10,90]))/2); g['out']=k&((np.abs(a)<.013)|(rr<.40+.35*np.clip(e_-.3,0,1)+.35*np.clip((.019-np.abs(a))/.006,0,1)+.35*np.clip((np.abs(a)-.040)/.012,0,1))); g['a']=a[:,None]; print('BROW hairs',int(k.sum()),'taken out',int(g['out'].sum()),'height',np.percentile(b[k],[0,50,100]).round(3) if k.any() else None,flush=True)
    H=X[g['hair']].reshape(-1,8,3); k=g['brow']; a=np.abs(g['a'][k]); mid=H[k].mean(1,keepdims=True); up=.0020+.0060*np.clip((a-.013)/.035,0,1)
    L=H[k]-e0; H[k]=mid+(H[k]-mid)*.9+up[...,None]*u-.0010*f
    H[g['out']]=H[g['out']].mean(1,keepdims=True); X[g['hair']]=H.reshape(-1,3)
    for side in (l,r_):      # the lids make room, the eye comes out between them
        P=X[g['skin']]-side; b,a,c=P@u,P@r,P@f; n=np.exp(-(a/.014)**2)*(c>-.012)*(c<.022); X[g['skin']]+=((.0060*n*np.exp(-((b-.008)/.006)**2))[:,None]-(.0030*n*np.exp(-((b+.010)/.006)**2))[:,None])*u
        k=np.linalg.norm(X[g['eye']]-side,axis=1)<.02; o=g['eye'][k]; Q=(X[o]-side)*1.05; w=math.radians(float(os.environ.get('GAZE','9'))); y,h=Q@f,Q@u; X[o]=side+Q+np.outer(y*math.cos(w)+h*math.sin(w)-y,f)+np.outer(h*math.cos(w)-y*math.sin(w)-h,u)+.0030*f
    return e0
def at(m,t):
    """the moving points of one man at film second t, in the world"""
    z=load(m['n']); k=clock(m,t); X=pose(z,k).copy(); D=way(z,clock({**m,'fall':None},29.),k); s=m['size']; e=0.
    level(z,X,m)
    if m.get('first'):
        e_=face(z,X) if os.environ.get('OLDFACE')!='1' else None; raised(z,X,m,k); sw=z.setdefault('swpts',np.unique(z['F'][np.isin(z['MI'],[i for i,q in enumerate(z['mats']) if str(q).startswith(('sword','hilt'))])])); MARK['n']=(len(X),sw,z.setdefault('turpts',np.unique(z['F'][np.isin(z['MI'],[i for i,q in enumerate(z['mats']) if str(q).startswith(('turban','hair','eyeball'))])])))
        MARK['hide']=t<27.25      # so long he runs far off behind the white turban, and his blade would stand on it like a thread
    X[:,1]+=math.tan(m['lean'])*X[:,2]*(1-.25*X[:,2]/2)                     # the body lies forward, the soles stay where they are
    if m['trip'] is not None:      # he stumbles, goes deep and comes up again
        q=math.exp(-((t-m['trip'])/.20)**2); c,w=math.cos(.42*q),math.sin(.42*q); y,h=X[:,1].copy(),X[:,2].copy(); up=np.clip((h-.45)/.5,0,1); X[:,1]=y+up*((h-.45)*w*.9); X[:,2]=h-up*((h-.45)*(1-c))-.20*q*np.clip(h/.9,0,1)
    if m['fall'] is not None and t>m['fall']:
        u=(t-m['fall'])/.72; e=min(1.,u)**1.9; u2=min(1.,u); th=math.radians(87)*e; f=1-.62*ease(u2); y=(X[:,1]-.30)*f; h=X[:,2]*(1-.0*u2); c,w=math.cos(th),math.sin(th); X[:,1]=.30+y*c+h*w; X[:,2]=np.maximum((-y*w+h*c)*(1-.35*e)+.10*e,.015+.05*np.clip(h*.3,0,.5)*e); X[:,2]*=1-.80*ease((t-m['fall']-.38)/.45)*np.clip((1.02-h)/.35,0,1); g=m['beat'][1]%1-.5; X[:,0]+=g*1.1*e*np.clip(h/1.7,0,1.3)
    if m['mirror']: X[:,0]*=-1; D=D*[-1,1]
    c,w=math.cos(m['turn']),math.sin(m['turn']); R=np.array([[c,-w],[w,c]]); X*=s; X[:,:2]=X[:,:2]@R.T; p=m['end']+(R@D)*s
    if m.get('first'):
        n_,sw,tu=MARK['n']; MARK['sword']=X[sw]+[*p,0]; MARK['head']=X[tu]+[*p,0]
        if MARK['hide']: X[sw]=X[sw[np.argmin(X[sw][:,2])]]
    return X,p
def faces(z,mirror): F=z['F']; return F[:,::-1] if mirror else F

# ---- into Blender ---------------------------------------------------------------------------------------------------------------
def coarse(z):
    """the same man with a quarter of the points, for far away"""
    if 'low' in z: return z['low']
    X=z['V'][z['i']].astype('f')/8000; hair=np.isin(z['MI'],[i for i,q in enumerate(z['mats']) if str(q).startswith('hair')]); cs=np.full(len(X),.030); cs[z['F'][np.isin(z['MI'],[i for i,q in enumerate(z['mats']) if str(q).startswith(('hide','brass','hair','sword','hilt'))])].ravel()]=.009; key=np.c_[np.floor(X/cs[:,None])].astype(np.int64); owner=np.zeros(len(X),int); owner[z['F'].ravel()]=np.repeat(z['MI'],4); _,ix,inv=np.unique(np.c_[key,owner],axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); F=inv[z['F']]; ok=np.array([len(set(q))>=3 for q in F.tolist()]); _,u=np.unique(np.sort(F[ok],1),axis=0,return_index=True); k=np.flatnonzero(ok)[u]; z['low']=(inv,np.bincount(inv),F[k],k); return z['low']
def materials():
    """cloth, leather, brass, iron: one set for all; skin and eyes: everybody his own"""
    import bpy, mh; T=os.environ.get('MEN9',os.path.join(HERE,'..','..','work9r')); S={}
    def get(n,want):
        with bpy.data.libraries.load(os.path.join(T,'act_r_%s.blend'%n)) as (a,b): names=[q for q in a.materials if want(q)]; b.materials=list(names)
        return dict(zip(names,b.materials))
    need={n:{str(q) for q in load(n)['mats']} for n in WHO}; common_=set().union(*need.values()); own=('skin','eyeball','brasschips')
    for n in ('E2','E1','A1'): S.update({k:v for k,v in get(n,lambda q: q in common_ and q not in S and not q.startswith(own)).items()})
    for n in WHO: S.update({(n,k):v for k,v in get(n,lambda q: q in need[n] and q.startswith(own)).items()})
    for im in bpy.data.images:
        q=os.path.join(mh.SKIN,os.path.basename(im.filepath.replace('\\','/')))
        if im.filepath and os.path.exists(q): im.filepath=q; im.reload()
    import common      # shield, spear and sword were made outside those files: their stuff anew
    for k in sorted(q for q in common_ if q not in S and not q.startswith(own)):
        c,ro,me=next((v for w,v in (('brass',((.62,.40,.13),.34,1.)),('hilt',((.60,.42,.18),.35,1.)),('blade',((.50,.50,.52),.26,1.)),('swordsteel',((.86,.86,.88),.36,.75)),('socketiron',((.16,.16,.17),.42,1.)),('wood',((.17,.085,.038),.55,0.)),('hide',((.05,.03,.02),.46,0.))) if k.startswith(w)),((.10,.05,.028),.6,0.)); S[k]=common.plain('foe_'+k,c,ro,me); print('made',k)
    S['brow_brown']=common.plain('foe_brow',(.050,.028,.017),.85); next(q for q in S['brow_brown'].node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.04
    S['chin_dark']=common.plain('foe_chin',(.020,.012,.008),.85); next(q for q in S['chin_dark'].node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.04      # no shine: flat hairs flashed white in the low sun
    for m in S.values():      # relief made for a shield that lies still in its own place would boil here: the big one goes, and the leather of the shields is laid anew
        for o in [q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL']:
            for l in list(o.inputs['Displacement'].links): m.node_tree.links.remove(l)
    N=S['hide'].node_tree; b=next(q for q in N.nodes if q.type=='BSDF_PRINCIPLED')
    for k in ('Base Color','Roughness','Normal'):
        for l in list(b.inputs[k].links): N.links.remove(l)
    b.inputs['Base Color'].default_value=(.014,.009,.006,1)
    g_=N.nodes.new('ShaderNodeAttribute'); g_.attribute_name='rest'; w_=N.nodes.new('ShaderNodeTexNoise'); w_.inputs['Scale'].default_value=46.; w_.inputs['Detail'].default_value=5.; N.links.new(g_.outputs['Vector'],w_.inputs['Vector']); f_=N.nodes.new('ShaderNodeMapRange'); f_.inputs[1].default_value=.35; f_.inputs[2].default_value=.68; f_.inputs[3].default_value=.38; f_.inputs[4].default_value=.74; N.links.new(w_.outputs[0],f_.inputs[0]); N.links.new(f_.outputs[0],b.inputs['Roughness']); u_=N.nodes.new('ShaderNodeBump'); u_.inputs['Distance'].default_value=.0022; u_.inputs['Strength'].default_value=.7; N.links.new(w_.outputs[0],u_.inputs['Height']); N.links.new(u_.outputs[0],b.inputs['Normal'])      # grained, worn leather
    def dye(m,prop,share):      # cloth in the colour of the man who wears it
        N=m.node_tree; b=next(q for q in N.nodes if q.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']; a=N.nodes.new('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name=prop; h=N.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[0].default_value=share
        if i.links: N.links.new(i.links[0].from_socket,h.inputs[6])
        else: h.inputs[6].default_value=i.default_value
        N.links.new(a.outputs['Color'],h.inputs[7]); N.links.new(h.outputs[2],i)
    for k,m in S.items():
        for w,prop,share in (('coat_cloth','own_coat',.80),('turban_cloth','own_turban',.85),('trouser_cloth','own_legs',.75),('sash_cloth','own_sash',.75),('hide','own_hide',.55)):
            if isinstance(k,str) and k==w: dye(m,prop,share)
    return S
LEGS=[(.42,.39,.33),(.20,.19,.17),(.10,.11,.14),(.30,.22,.13),(.50,.47,.40),(.07,.06,.055),(.24,.09,.05)]; SASH=[(.30,.06,.02),(.40,.20,.03),(.05,.07,.16),(.40,.37,.30),(.06,.11,.06)]; HIDE=[(.020,.010,.006),(.011,.012,.014),(.050,.014,.007),(.007,.006,.006),(.030,.019,.011)]
def put(t,cam,near=17.,blur=.055):
    """all men into the scene at film second t; the near ones with the blur of their own movement"""
    import bpy; sc=bpy.context.scene; S=materials(); fr=sc.frame_current; cam=np.asarray(cam,float); n_=[0,0]
    for j,m in enumerate(cast()):
        z=load(m['n']); X,p=at(m,t); far=float(np.hypot(*(p-cam[:2])))>near; F=z['F']; idx=slice(None); mi=z['MI']
        if m.get('first') and 'face' in z: b_=np.zeros(len(X),bool); b_[z['face']['hair'].reshape(-1,8)[z['face']['brow']].ravel()]=True; mi=np.where(b_[F[:,0]],len(z['mats']),mi)      # the brows have a brown of their own
        uv=z['UV']; shrink=lambda Y: Y
        if far: inv,cnt,F,k=coarse(z); mi=mi[k]; uv=uv[k]; shrink=lambda Y: np.stack([np.bincount(inv,Y[:,q],len(cnt)) for q in range(Y.shape[1])],1)/cnt[:,None]
        X=shrink(X); tri=(F[:,2]==F[:,3]); order=np.arange(4)[None]<np.where(tri,3,4)[:,None]
        if m['mirror']: F=np.where(tri[:,None],F[:,[2,1,0,0]],F[:,::-1]); uv=np.where(tri[:,None,None],uv[:,[2,1,0,0]],uv[:,::-1])
        num=order.sum(1); me=bpy.data.meshes.new('foe%d'%j); me.vertices.add(len(X)); me.vertices.foreach_set('co',X.astype('f').ravel()); me.loops.add(int(num.sum())); me.loops.foreach_set('vertex_index',F[order].astype('i4')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(num)[:-1]].astype('i4'))
        used=[('chin_dark' if m.get('first') and str(q).startswith('hair') else 'hair_mid' if str(q)=='hair_grey' else str(q)) for q in z['mats']]+(['brow_brown'] if m.get('first') else []); [me.materials.append(S.get((m['n'],q)) or S.get(q)) for q in used]; me.polygons.foreach_set('material_index',mi.astype('i4')); me.update(calc_edges=True); me.shade_smooth(); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv[order].astype('f').ravel())
        if 'rest_all' not in z: q=z['rest'].copy(); e=np.abs(q).sum(1)==0; q[e]=z['V'][z['i']][e].astype('f')/8000; z['rest_all']=q
        for k in ('rest','polar','eyeco'): a=me.attributes.new(k,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',shrink(z['rest_all' if k=='rest' else k]).astype('f').ravel())
        for k in ('mask','lines'): a=me.attributes.new(k,'FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[shrink(z[k]),np.ones(len(X))].astype('f').ravel())
        o=bpy.data.objects.new('foe%d'%j,me); sc.collection.objects.link(o); o.location=(*p,0); o['own_coat']=list(m['coat']); o['own_turban']=list(m['tur']); o['own_legs']=list(LEGS[(j*3+1)%7]); o['own_sash']=list(SASH[(j*2+1)%5]); o['own_hide']=list(HIDE[(j*3)%5]); n_[far]+=1
        if blur and not far:
            o.shape_key_add(name='b')
            for d in (-1,1):
                Y,q=at(m,t+d*blur/24); Y=shrink(Y); Y[:,:2]+=q-p; k=o.shape_key_add(name='k%d'%d); k.data.foreach_set('co',Y.astype('f').ravel()); k.value=0.; k.keyframe_insert('value',frame=fr); k.value=1.; k.keyframe_insert('value',frame=fr+d*blur)
    print('men near',n_[0],'far',n_[1],flush=True)
