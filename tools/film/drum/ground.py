"""Living ground for "The Drum": earth and turf, a dry stream, trodden paths, stones, grass that moves in the wind, flowers, reeds, thorn scrub and six kinds of trees of India.
Everything that grows is a few shapes shown many times (instances), so it costs little memory. Nothing here depends on the camera of the moment: what stands, stands.

    import ground, field
    G=ground.Ground(land, seed=1, path=lambda x,y: ..0..1.., stream=[(x,y),..], tread=[(x,y),..])      land(x,y): height of the bare land, in metres
    G.height(x,y)                                     height with relief and stream bed: put men and beasts on THIS
    G.mesh(air, centre, a0, a1, rmax)                 the earth, fine near `centre` and coarser outwards; angles in radians, 0 = towards -Y, positive = +X
    G.grass(air, t, eye, area, wind=(-1,.35))         area(x,y): True where things may grow; eye: a FIXED point, the nearer to it the finer the grass
    G.reeds(air,t); G.stones(air,eye,area); G.trees(air,groves)      groves: (x,y,radius,number,{'neem':3,'palash':1},size)
Units are metres. The wind blows in waves over the land; t = seconds of the film."""
import sys,os,math; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import field
import bpy, numpy as np
from mathutils import Matrix
from scipy.spatial import cKDTree
import common
from skin import NT
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
_T={}
def noise(x,y,s,k=0):
    """soft noise, 0 to 1, spots about s metres wide; the same at the same place for ever"""
    if k not in _T: _T[k]=np.random.default_rng(1000+k).random((256,256))
    T=_T[k]; x,y=np.asarray(x,float)/s+37.3*k,np.asarray(y,float)/s-11.7*k; i,j=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-i,y-j; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda a,b: T[(i+a)&255,(j+b)&255]; return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v
def rough(x,y,s,k=0,n=4): 
    a=0;w=0
    for i in range(n): a=a+noise(x,y,s/2**i,k+i)*.55**i; w+=.55**i
    return a/w
# ---- shapes shown many times
def scatter(name,objs,P,idx,rot,scl):
    """objs: the shapes; P (n,3) places; idx which shape; rot (n,3) angles; scl sizes"""
    if len(P)==0: return
    c=bpy.data.collections.new(name)
    for i,o in enumerate(objs): o.name='%s_%03d'%(name,i); c.objects.link(o)
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',np.asarray(P,'f').ravel()); me.attributes.new('idx','INT','POINT').data.foreach_set('value',np.asarray(idx,'i4')); me.attributes.new('rot','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(rot,'f').ravel()); me.attributes.new('scl','FLOAT','POINT').data.foreach_set('value',np.asarray(scl,'f')); o=common.link(bpy.data.objects.new(name,me)); g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); n=g.nodes.new; L=g.links.new; a,z=n('NodeGroupInput'),n('NodeGroupOutput'); q=n('GeometryNodeInstanceOnPoints'); ci=n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=c; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; L(a.outputs[0],q.inputs['Points']); L(ci.outputs[0],q.inputs['Instance']); q.inputs['Pick Instance'].default_value=True
    def at(nm,ty): k=n('GeometryNodeInputNamedAttribute'); k.data_type=ty; k.inputs['Name'].default_value=nm; return next(s for s in k.outputs if s.enabled and s.name=='Attribute')
    L(at('idx','INT'),q.inputs['Instance Index']); L(at('rot','FLOAT_VECTOR'),q.inputs['Rotation']); L(at('scl','FLOAT'),q.inputs['Scale']); L(q.outputs[0],z.inputs[0]); m=o.modifiers.new('g','NODES'); m.node_group=g; return o
def leafy(name,air,through=.45,rough_=.62):
    """leaves and blades: colour from the points, light shines through, each piece a little different"""
    N=NT(bpy.data.materials.new(name)); r=N.add('ShaderNodeObjectInfo').outputs['Random']; c=N.add('ShaderNodeHueSaturation',{'Hue':N.rng(r,0,1,.485,.512),'Saturation':N.rng(r,0,1,.85,1.12),'Value':N.rng(N.math('FRACT',N.math('MULTIPLY',r,13.7)),0,1,.78,1.22),'Color':N.attr('c').outputs[0]}).outputs[0]; N.out(N.add('ShaderNodeMixShader',{0:through,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':rough_,'Specular IOR Level':.3}),2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.25,1.3,.75),'MULTIPLY')})})); air.veil([N.m]); return N.m
GREEN,DEEP,GOLD,STRAW=(.105,.185,.030),(.040,.085,.016),(.40,.30,.095),(.33,.26,.125)
KIND=dict(turf=dict(n=230,r=.42,h=(.10,.24),w=.0065,lie=.55,dry=.12,seed=0),mid=dict(n=190,r=.36,h=(.30,.62),w=.0075,lie=.45,dry=.18,seed=.05),tall=dict(n=150,r=.30,h=(.75,1.25),w=.0080,lie=.30,dry=.30,seed=.22),gold=dict(n=140,r=.32,h=(.60,1.05),w=.0070,lie=.35,dry=.72,seed=.32),flower=dict(n=120,r=.40,h=(.22,.50),w=.0065,lie=.5,dry=.10,seed=0,bloom=26),flat=dict(n=120,r=.45,h=(.08,.30),w=.0075,lie=2.6,dry=.8,seed=0),reed=dict(n=70,r=.45,h=(1.5,2.6),w=.020,lie=.16,dry=.35,seed=.30))
def tuft(kind,seed,t,phase,lod=0,wind=(-1.,.35)):
    """one tuft of grass at the moment t. lod 1, 2: broader tufts of fewer, wider blades for farther away"""
    K=KIND[kind]; r=np.random.default_rng(seed*31+7); f=(1,2.1,4.6)[lod]; n=int(K['n']*(1,1.15,1.5)[lod]); R=K['r']*f; q=np.sqrt(r.random(n))*R; a=r.uniform(0,6.283,n); B=np.stack([q*np.cos(a),q*np.sin(a),np.full(n,-.03)],1); h=r.uniform(*K['h'],n)*(1-.35*(q/R)**2); w=K['w']*(1,2.3,5.)[lod]*r.uniform(.7,1.3,n); az=a+r.normal(0,.9,n); lie=K['lie']*r.uniform(.25,1.3,n); D=np.stack([np.cos(az),np.sin(az)],1); S=np.stack([-np.sin(az+r.normal(0,.6,n)),np.cos(az),0*az],1); u=np.array([0,.36,.70,1.]); W=np.array(wind)/np.hypot(*wind)
    g=(.16+.17*math.sin(1.9*t+phase)+.06*math.sin(4.3*t+2*phase))+.05*np.sin(5.7*t+3*a+phase); g=g*np.clip(h,.15,1.3)**.5; P=np.zeros((n,4,3))
    for i,x in enumerate(u): out=D*(lie*x**1.7)[:,None]+W*(g*x**1.8)[:,None]; k=np.maximum(np.hypot(out[:,0],out[:,1]),1e-6); m=np.minimum(k,1.25+0*k); up=np.sqrt(np.maximum(1-(m/ (1.25*1.02))**2*.92,.05)); P[:,i,:2]=B[:,:2]+out*(m/k*h*.85)[:,None]; P[:,i,2]=B[:,2]+h*x*up
    wd=np.array([1.,.85,.55,.06]); V=np.concatenate([(P-S[:,None]*(w[:,None]*wd)[...,None])[:,:,None],(P+S[:,None]*(w[:,None]*wd)[...,None])[:,:,None]],2).reshape(-1,3); i0=np.arange(n)[:,None]*8; F=np.concatenate([i0+np.array([[2*k,2*k+1,2*k+3,2*k+2]]) for k in range(3)]); dry=np.clip(K['dry']+r.normal(0,.28,n),0,1)[:,None]; root=np.array(DEEP)*(1-dry)+np.array(STRAW)*.45*dry; tip=np.array(GREEN)*r.uniform(.7,1.35,(n,1))*(1-dry)+np.array(GOLD)*r.uniform(.8,1.25,(n,1))*dry; tip2=tip*.55+np.array(GOLD)*.45*(.4+dry); C=np.stack([root,root*.4+tip*.6,tip,np.clip(tip2,0,1)],1).repeat(2,1).reshape(-1,3); VV=[V];FF=[F];CC=[C]; cnt=len(V)
    def cards(at,dr,ln,wi,col):      # crossed little leaves: seed heads, plumes, petals
        nonlocal cnt
        e=np.cross(dr,[.31,.77,.2]); e/=np.linalg.norm(e,axis=1)[:,None]; e2=np.cross(dr,e)
        for s in (e,e2): VV.append(np.stack([at,at+dr*ln*.35+s*wi,at+dr*ln,at+dr*ln*.35-s*wi],1).reshape(-1,3)); m=len(at); FF.append(cnt+np.arange(m)[:,None]*4+np.array([[0,1,2,3]])); CC.append(np.repeat(col,4,0)); cnt+=4*m
    if K['seed']: 
        j=np.where((r.random(n)<K['seed'])&(h>np.median(h)*.9))[0]; d=P[j,3]-P[j,2]; d/=np.linalg.norm(d,axis=1)[:,None]; L=(.10 if kind!='reed' else .34)*r.uniform(.8,1.5,(len(j),1)); cards(P[j,3]-d*L*.3,d,L,L*.075*(1,1.5,2.2)[lod]*(.85 if kind=='reed' else 1),np.array((.60,.44,.20) if kind!='reed' else (.40,.31,.19))*r.uniform(.8,1.2,(len(j),1)))
    if K.get('bloom'):
        j=r.choice(n,int(K['bloom']*(1,1.2,1.4)[lod]),replace=False); c=np.array([(.78,.52,.03),(.80,.76,.66),(.36,.11,.42),(.75,.18,.03)])[r.integers(0,2)+(r.random(len(j))<.12)*2]; top=P[j,3]+[0,0,.02]
        for k in range(3): z=r.normal(0,1,(len(j),3)); z[:,2]=np.abs(z[:,2])*.5; z/=np.linalg.norm(z,axis=1)[:,None]; s_=.030*(1,1.7,3.)[lod]; cards(top,z,s_*np.ones((len(j),1)),s_*.5,c)
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(CC)
def stone(seed):
    import bmesh
    r=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.); V=np.array([v.co for v in bm.verts]); 
    for _ in range(9): d=r.normal(0,1,3); d/=np.linalg.norm(d); c=r.uniform(.45,.85); s=V@d; V=V-np.outer(np.maximum(s-c,0),d)*.92
    V=V*[1,r.uniform(.6,.95),r.uniform(.45,.75)]+.03*np.sin(V*7+r.uniform(0,6,3))[:,[1,2,0]]; F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V,np.array(F)
# ---- trees
TREES=dict(     # height, half width and height of the crown, where it begins, tips, leaves, their size, colours, kind of crown
 banyan=dict(h=15,r=11.0,c=10.5,z=4.,tips=330,n=66000,l=.30,col=((.030,.062,.014),(.075,.125,.028)),trunk=.72,lumps=11,roots=11,flat=.8),
 neem=dict(h=12.5,r=5.0,c=9.4,z=3.0,tips=210,n=52000,l=.21,col=((.050,.095,.018),(.120,.185,.035)),trunk=.30,lumps=9,flat=1.),
 mango=dict(h=11,r=5.6,c=9.0,z=2.0,tips=220,n=52000,l=.25,col=((.022,.050,.012),(.060,.105,.024)),trunk=.34,lumps=7,flat=.95,young=(.24,.105,.035)),
 babul=dict(h=6.6,r=4.0,c=2.6,z=2.9,tips=120,n=24000,l=.125,col=((.070,.100,.035),(.150,.175,.065)),trunk=.15,lumps=6,flat=.55,crook=.45),
 palash=dict(h=8.2,r=3.4,c=5.8,z=2.3,tips=95,n=13000,l=.25,col=((.055,.085,.022),(.120,.150,.040)),trunk=.20,lumps=6,flat=.95,crook=.40,bloom=9500),
 scrub=dict(h=1.7,r=1.3,c=1.5,z=.15,tips=60,n=7500,l=.075,col=((.055,.075,.024),(.150,.150,.060)),trunk=.045,lumps=5,flat=.8,crook=.5))
def tree(kind,seed):
    """trunk and limbs grow towards the places where the leaves are; the leaves hang about the tips"""
    if kind in ('palmyra','date'): return palm(kind,seed)
    K=TREES[kind]; r=np.random.default_rng(seed*17+len(kind)*5); s=r.uniform(.88,1.12); H,R,C,z0=K['h']*s,K['r']*s*r.uniform(.9,1.1),K['c']*s,K['z']*s; cen=np.array([r.normal(0,.10)*R,r.normal(0,.10)*R,H-C/2]); m=K['lumps']; a=np.arange(m)*2.4+r.uniform(0,6); q=np.sqrt((np.arange(m)+.4)/m)*.62; LC=cen+np.c_[q*np.cos(a)*R,q*np.sin(a)*R,(np.linspace(-.30,.30,m)[r.permutation(m)]*(1-.5*q)+.10*(1-q))*C*K['flat']]; LR=r.uniform(.44,.62,m)*min(R,C*1.0)
    k=r.integers(0,m,K['tips']); d=r.normal(0,1,(len(k),3)); d[:,2]=np.abs(d[:,2])*.9-.25; d/=np.linalg.norm(d,axis=1)[:,None]; T=LC[k]+d*LR[k][:,None]*[1,1,.85]*r.uniform(.62,1.,(len(k),1)); T[:,2]=np.maximum(T[:,2],z0*.8)
    cr=K.get('crook',.16); tz=np.linspace(0,1,9); lean=r.normal(0,.10,2)*H; X=[np.array([lean[0]*u**1.6+cr*math.sin(u*5+seed)*u,lean[1]*u**1.6+cr*math.cos(u*4+seed)*u,-.3+u*(z0+.35*C)]) for u in tz]; par=[-1]+list(range(8)); order=np.argsort(np.linalg.norm(T-X[-1],axis=1)); tips=[]
    for i in order:
        A=np.array(X); v=T[i]-A; ds=np.linalg.norm(v,axis=1)+.55*np.maximum(0,-v[:,2])+.9*(A[:,2]<z0*.75)*R; j=int(np.argmin(ds)); L=np.linalg.norm(T[i]-A[j]); n=max(1,int(L/(.10*R+.12))); last=j; b=r.normal(0,.10+.25*cr,3)*L*.5
        for w in range(1,n+1): u=w/n; X.append(A[j]*(1-u)+T[i]*u+b*math.sin(math.pi*u)+np.array([0,0,.10*L*math.sin(math.pi*u)])); par.append(last); last=len(X)-1
        tips.append(last)
    X=np.array(X); par=np.array(par); load=np.zeros(len(X)); load[tips]=1
    for i in range(len(X)-1,0,-1): load[par[i]]+=load[i]
    rad=K['trunk']*s*np.maximum((load/load[0])**.52,.022); rad[:9]*=np.linspace(1.12,.74,9); rad[0]*=1.35; V=[];F=[];Co=[]; cnt=0; bark=np.array((.080,.060,.043) if kind!='babul' else (.045,.034,.027))
    segs=[(X[par[i]],X[i],rad[par[i]] if par[i]<9 else min(rad[par[i]],rad[i]*1.35),rad[i]) for i in range(1,len(X)) if rad[i]>(.012 if kind!='scrub' else .0015)]
    if K.get('roots'):      # aerial roots: a few, thick and thin, near the trunk and grown together with it; some only hang down
        big=[i for i in range(9,len(X)) if rad[i]>.10 and np.hypot(X[i,0],X[i,1])<R*.62]; q0=r.uniform(0,6.283)
        for w_ in range(K['roots']):
            if not big: break
            p=X[big[int(r.integers(0,len(big)))]]; ang=math.atan2(p[1],p[0]); d=min(np.hypot(p[0],p[1]),R*(.16+.42*r.random()**1.6)); ang=q0+(ang-q0)*.45 if w_%3 else ang; top=p.copy(); thick=r.choice([.05,.09,.20,.34],p=[.35,.3,.22,.13]); hang=r.random()<.35 and thick<.15; end=p[2]*r.uniform(.35,.65) if hang else -.3; low=np.array([math.cos(ang)*d,math.sin(ang)*d,end]); wob=r.normal(0,.16,3); last=top
            for u in (.3,.6,.85,1.): c_=top*(1-u)+low*u; c_=c_+np.array([wob[0]*math.sin(u*4),wob[1]*math.sin(u*5),0])+(low-top)*[1,1,0]*(.25*math.sin(math.pi*u)); segs.append((last,c_,thick*(.75+.25*u) if not hang else thick*(1-.6*u),thick*(.8+.45*u**3) if not hang else thick*(1-.75*u))); last=c_
    for a_,b_,ra,rb in segs:
        d=b_-a_; L=np.linalg.norm(d); 
        if L<1e-4: continue
        d/=L; e=np.cross(d,[.3,.9,.2]); e/=np.linalg.norm(e); f=np.cross(d,e); ns=9 if ra>.1 else 5; an=np.arange(ns)*2*np.pi/ns; c=np.outer(np.cos(an),e)+np.outer(np.sin(an),f); V.append(np.r_[a_+c*ra,b_+c*rb]); F.append(np.array([(cnt+i,cnt+(i+1)%ns,cnt+ns+(i+1)%ns,cnt+ns+i) for i in range(ns)])); Co.append(np.tile(bark,(2*ns,1))*r.uniform(.8,1.2)); cnt+=2*ns
    TT=X[tips]; n=K['n']; pick=r.integers(0,len(TT),n); sp=(.30 if kind!='scrub' else .55)*np.median(LR)*.62; o=r.normal(0,1,(n,3))*[1,1,.62]*sp*.62; Q=TT[pick]+o; Q[:,2]=np.maximum(Q[:,2],.12)
    def leaves(Q,l,col,droop):
        nonlocal cnt
        n=len(Q); d=r.normal(0,1,(n,3)); d[:,2]-=droop; d/=np.linalg.norm(d,axis=1)[:,None]; e=np.cross(d,r.normal(0,1,(n,3))); e/=np.linalg.norm(e,axis=1)[:,None]; l=l*r.uniform(.7,1.35,(n,1)); V.append(np.stack([Q,Q+d*l*.5+e*l*.27,Q+d*l,Q+d*l*.5-e*l*.27],1).reshape(-1,3)); F.append(cnt+np.arange(n)[:,None]*4+np.arange(4)); Co.append(np.repeat(col,4,0)); cnt+=4*n
    up=np.clip((Q[:,2]-(H-C))/C,0,1); cc=np.linalg.norm((Q-cen)/[R,R,C/2],axis=1); K['col']=K['col'] if 'lit' in K else tuple(tuple(1.45*q for q in c) for c in K['col']); K['lit']=1; f=np.clip(.25+.45*up+.35*np.clip(cc-.5,0,.6)+r.normal(0,.14,n),0,1)[:,None]; col=np.array(K['col'][0])*(1-f)+np.array(K['col'][1])*f
    if K.get('young'): y=(r.random(len(TT))<.16)[pick]&(cc>.75); col[y]=col[y]*.35+np.array(K['young'])*.65
    leaves(Q,K['l'],col,.55)
    if K.get('bloom'): b=K['bloom']; hot=r.random(len(TT))<.75; w=np.where(hot)[0]; p=w[r.integers(0,len(w),b)]; leaves(TT[p]+r.normal(0,1,(b,3))*[.55,.55,.40],.13,np.array((.72,.135,.012))*r.uniform(.65,1.25,(b,1)),-.4)
    return np.concatenate(V),np.concatenate(F),np.concatenate(Co)
def palm(kind,seed):
    r=np.random.default_rng(seed*13+3); fan=kind=='palmyra'; H=r.uniform(11,16) if fan else r.uniform(6.5,10); V=[];F=[];C=[]; cnt=0; n=26; z=np.linspace(-.2,H,n); bx=r.normal(0,.035)*H; ax=np.c_[bx*(z/H)**2,.35*np.sin(z/H*2+seed),z]; an=np.arange(9)*2*np.pi/9; ra=np.interp(z/H,[0,.06,.5,1],[.30,.20,.165,.15])*(1+.05*(np.arange(n)%2)); V.append((ax[:,None]+np.stack([np.cos(an),np.sin(an),0*an],1)[None]*ra[:,None,None]).reshape(-1,3)); F.append(field.quads(n,9).astype(int)); F.append(np.array([(i*9+8,(i+1)*9+8,(i+1)*9,i*9) for i in range(n-1)])); C.append(np.tile((.105,.085,.066),(9*n,1))); cnt=9*n; top=ax[-1]; m=30 if fan else 42
    for i in range(m):
        a=i*2.4+r.normal(0,.2); el=math.radians(np.interp(i/m,[0,1],[78,-42] if fan else [80,-28])+r.normal(0,6)); d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); s=np.cross(d,[0,0,1.]); s/=np.linalg.norm(s); up=np.cross(s,d); old=max(0,(i/m-.72)/.28); base=np.array((.045,.080,.022))*(1-old)+np.array((.20,.145,.070))*old
        if fan:
            c0=top+d*1.25; V.append(np.array([top-s*.02,top+s*.02,c0+s*.02,c0-s*.02])); F.append(np.array([[cnt,cnt+1,cnt+2,cnt+3]])); C.append(np.tile(base,(4,1))); cnt+=4
            for b in np.linspace(-2.1,2.1,30): e=d*math.cos(b)+s*math.sin(b); L=1.15*r.uniform(.9,1.08); t2=c0+e*L+np.array([0,0,-.20*L-.10*abs(b)]); md=c0+e*L*.55; w=np.cross(e,up)*.045; V.append(np.array([c0,md+w,t2,md-w])); F.append(np.array([[cnt,cnt+1,cnt+2,cnt+3]])); C.append(np.tile(base*r.uniform(.8,1.3),(4,1))); cnt+=4
        else:
            L=r.uniform(2.6,3.5); k=34; u=np.linspace(.08,1,k); ribs=top+d*(u*L)[:,None]+np.array([0,0,-1.])*(u**2.2*L*.42)[:,None]
            for sg in (1,-1): e=(s*sg*.80+d*.55); ln=.52*np.sin(np.pi*np.clip(u*.92+.08,0,1))**.6; tp=ribs+e*ln[:,None]+np.array([0,0,-.22])*ln[:,None]; md=(ribs+tp)/2; w=d*.022; V.append(np.stack([ribs,md+w,tp,md-w],1).reshape(-1,3)); F.append(cnt+np.arange(k)[:,None]*4+np.arange(4)); C.append(np.repeat(base*r.uniform(.8,1.3,(k,1)),4,0)); cnt+=4*k
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
_KEPT={}
class Ground:
    def __init__(s,land,seed=1,path=None,stream=None,tread=None,relief=1.,wide=2.6,deep=.75,lush=.62):
        """path: how much a place is trodden by columns, 0..1; stream: points of a dry stream; tread: feet of all who stand (men, horses); lush: how much of the land carries grass"""
        s.land,s.seed,s.path,s.rel,s.wide,s.deep,s.lush=land,seed,path or (lambda x,y: 0*np.asarray(x,float)),relief,wide,deep,lush; s.st=None; s.feet=cKDTree(np.asarray(tread,float)) if tread is not None and len(tread) else None
        if stream is not None: q=np.asarray(stream,float); u=np.linspace(0,1,len(q)); from scipy.interpolate import PchipInterpolator as I; v=np.linspace(0,1,1400); s.line=np.c_[I(u,q[:,0])(v),I(u,q[:,1])(v)]; s.line+=np.c_[noise(v*90,0*v,7,3)-.5,noise(v*90,0*v+9,7,4)-.5]*2.2; s.st=cKDTree(s.line)
    def bed(s,x,y):
        """distance to the middle of the stream, and to its foot, in half widths"""
        x=np.asarray(x,float)
        if s.st is None: return np.full(np.broadcast(x,y).shape,99.)
        X,Y=np.broadcast_arrays(x,np.asarray(y,float)); d=s.st.query(np.c_[X.ravel(),Y.ravel()])[0].reshape(X.shape); return d/(s.wide*(.75+.6*noise(X,Y,9,s.seed+5)))
    def height(s,x,y):
        x,y=np.asarray(x,float),np.asarray(y,float); z=s.land(x,y); b=s.bed(x,y); p=s.path(x,y); far=sm(620,300,np.hypot(x,y)); return z+s.rel*far*(.55*(rough(x,y,26,s.seed,2)-.5)+.16*(rough(x,y,5,s.seed+1,3)-.5)*(1-.7*p))-.10*p*s.rel-s.deep*sm(1.55,.55,b)+.10*np.exp(-((b-1.7)/.35)**2)
    def worn(s,x,y,far=1.15):
        """0..1: trodden by those who stand here"""
        x=np.asarray(x,float)
        if s.feet is None: return 0*x
        X,Y=np.broadcast_arrays(x,np.asarray(y,float)); return sm(far,.25,s.feet.query(np.c_[X.ravel(),Y.ravel()],distance_upper_bound=far+.1)[0].reshape(X.shape))
    def cover(s,x,y):
        """how well grass grows: great patches, small patches, single gaps"""
        a=.55*rough(x,y,38,s.seed+20,2)+.30*rough(x,y,9,s.seed+22,2)+.15*noise(x,y,1.7,s.seed+24); return sm(1.02-s.lush-.16,1.02-s.lush+.10,a+.02)*(1-.92*s.path(x,y))*sm(.75,1.35,s.bed(x,y))
    def mesh(s,air,centre,a0,a1,rmax=3600,near=70,nr=560,na=640,extra=()):
        r=np.r_[np.linspace(.3,near,int(nr*.5)),np.geomspace(near*1.006,rmax,int(nr*.5))]; a=np.linspace(a0,a1,na); R,A=np.meshgrid(r,a,indexing='ij'); X,Y=centre[0]+R*np.sin(A),centre[1]-R*np.cos(A); Z=s.height(X,Y); p=s.path(X,Y); w=s.worn(X,Y); g=s.cover(X,Y)*(1-.55*w); b=s.bed(X,Y); f=lambda q: np.asarray(q,'f').ravel()
        N=NT(bpy.data.materials.new('ground')); P=N.add('ShaderNodeNewGeometry').outputs[0]; A_=lambda k: N.attr(k).outputs['Fac']; n0=N.noise(P,.045,5,.55); n1=N.noise(P,.55,7,.66,.5); n2=N.noise(P,5.,7,.7); n3=N.noise(P,42,5,.72); d=N.add('ShaderNodeCameraData').outputs[2]
        earth=N.mix(N.rng(n1,.30,.70),(.115,.066,.032),(.225,.142,.074)); earth=N.mix(N.rng(n2,.42,.70,0,.8),earth,(.075,.044,.024)); earth=N.mix(N.rng(n3,.56,.74,0,.75),earth,(.33,.235,.145)); turf=N.mix(N.rng(n2,.32,.68),(.030,.050,.012),(.090,.115,.026)); turf=N.mix(N.rng(n1,.45,.72,0,.65),turf,(.190,.150,.052)); turf=N.mix(N.rng(n0,.40,.62,0,.45),turf,(.060,.095,.020))
        k=N.math('ADD',A_('grass'),N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',n2,.5),.9),N.math('MULTIPLY',N.math('SUBTRACT',n1,.5),.7))); c=N.mix(N.rng(k,.28,.62,0,1,True),earth,turf); dust=N.mix(N.rng(n1,.3,.7),(.30,.205,.120),(.40,.290,.175)); dust=N.mix(N.rng(n3,.55,.75,0,.5),dust,(.17,.11,.065)); c=N.mix(N.math('MULTIPLY',A_('path'),N.rng(n1,.25,.65,1,.55)),c,dust); c=N.mix(N.math('MULTIPLY',A_('worn'),N.rng(n2,.3,.7,.85,.35)),c,N.mix(N.rng(n3,.4,.7),(.120,.078,.042),(.24,.175,.085))); sand=N.mix(N.rng(n2,.35,.65),(.36,.275,.185),(.24,.170,.105)); c=N.mix(A_('sand'),c,sand); damp=N.math('MULTIPLY',A_('wet'),N.rng(n1,.42,.56,0,1,True)); c=N.mix(damp,c,(.050,.036,.024)); fur=N.math('ADD',N.math('MULTIPLY',n1,1.3),N.math('ADD',N.math('MULTIPLY',n2,.50),N.math('MULTIPLY',n3,.085)))
        N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.math('SUBTRACT',.95,N.math('MULTIPLY',damp,.62)),'Specular IOR Level':N.math('ADD',.15,N.math('MULTIPLY',damp,.35)),'Normal':N.bump(fur,.16,1.)})); air.veil([N.m]); return common.link(bpy.data.objects.new('ground',field.mesh('ground',np.stack([X,Y,Z],-1).reshape(-1,3),field.quads(*R.shape)[:,::-1],[N.m],path=f(p),worn=f(w),grass=f(g),sand=f(sm(1.15,.75,b+.35*(noise(X,Y,1.3,8)-.5))),wet=f(sm(.62,.30,b)))))
    def wave(s,x,y,wind): return (np.asarray(x)*wind[0]+np.asarray(y)*wind[1])/np.hypot(*wind)/17.+.35*noise(x,y,11,s.seed+30)      # where in the wave of the wind a place stands
    def grass(s,air,t,eye,area,wind=(-1.,.35),rings=((0,85,2.6,0),(85,210,.75,1),(210,620,.085,2)),phases=5,much=1.,strands=1.,tallness=1.):
        """rings: from, to (metres from eye), tufts for a square metre, coarseness"""
        r=np.random.default_rng(s.seed+400); m=leafy('blades',air); kinds=['turf','mid','tall','gold','flower','flat']; O=[];ix={}; total=0
        for d0,d1,dens,lod in rings:
            for k in kinds:
                for v in range(2):
                    for p in range(phases): V,F,C=tuft(k,10*kinds.index(k)+v,t,-2*math.pi*p/phases,lod,wind); ix[k,lod,v,p]=len(O); O.append(bpy.data.objects.new('g',field.mesh('g',V,F,[m],False,c=C)))
        PP=[];I=[];R=[];S=[]
        for d0,d1,dens,lod in rings:
            n=int(math.pi*(d1*d1-d0*d0)*dens*much*strands); q=np.sqrt(r.uniform(d0*d0,d1*d1,n)); a=r.uniform(0,6.283,n); x,y=eye[0]+q*np.cos(a),eye[1]+q*np.sin(a); k=area(x,y); x,y=x[k],y[k]; w=s.worn(x,y); p=s.path(x,y); c=s.cover(x,y); b=s.bed(x,y); u=r.random(len(x)); high=rough(x,y,14,s.seed+40,3)+.10*sm(4.5,1.6,b); dry=rough(x,y,21,s.seed+44,2); fl=noise(x,y,7,s.seed+48); keep=(u<c*(1-.45*w)+.05*(1-p))&(b>1.02); x,y,w,p,b,high,dry,fl=(z[keep] for z in (x,y,w,p,b,high,dry,fl)); n=len(x); u=r.random(n); e=high+r.normal(0,.055,n); kd=np.where(e<.43,0,np.where(e<.555,1,np.where(dry+r.normal(0,.07,n)>.60,3,2))); kd=np.where((fl>.70)&(kd<2)&(u<.55),4,kd); kd=np.where((w>.35)&(u<.80),5,kd); kd=np.where((w>.12)&(kd>=2)&(kd<4),np.where(u<.5,0,1),kd); kd=np.where((p>.25)&(kd!=5),0,kd); ph=np.floor((s.wave(x,y,wind)*1.)%1*phases).astype(int)%phases; v=r.integers(0,2,n); L=np.array([ix[k_,lod,0,0] for k_ in kinds]); I.append(L[kd]+v*phases+ph); PP.append(np.c_[x,y,s.height(x,y)-.015]); R.append(np.c_[r.normal(0,.07,n),r.normal(0,.07,n),r.normal(0,.35,n)]); S.append(r.uniform(.72,1.28,n)*(1-.35*w)*tallness); total+=n
        scatter('grass',O,np.concatenate(PP),np.concatenate(I),np.concatenate(R),np.concatenate(S)); print('tufts',total,'shapes',len(O)); return total
    def strip(s,air,t,P,kinds=('tall','flower','mid'),wind=(-1.,.35),size=1.,phases=3,seed=5):
        """tufts at given places (n,3): foot and top of a wall, the edge of a rock"""
        r=np.random.default_rng(seed); m=leafy('blades_near',air); O=[bpy.data.objects.new('s',(lambda q: field.mesh('s',q[0],q[1],[m],False,c=q[2]))(tuft(k,70+i,t,-2*math.pi*p/phases,0,wind))) for i,k in enumerate(kinds) for p in range(phases)]; n=len(P); scatter('strip',O,P,r.integers(0,len(kinds),n)*phases+np.floor(s.wave(P[:,0],P[:,1],wind)%1*phases).astype(int)%phases,np.c_[r.normal(0,.12,(n,2)),r.normal(0,.4,n)],size*r.uniform(.55,1.25,n))
    def reeds(s,air,t,wind=(-1.,.35),phases=4,much=1.):
        if s.st is None: return
        r=np.random.default_rng(s.seed+500); n=int(2600*much); k=r.integers(0,len(s.line),n); p=s.line[k]+r.normal(0,1,(n,2))*s.wide*1.0; b=s.bed(p[:,0],p[:,1]); ok=(b>.62)&(b<1.7)&(noise(p[:,0],p[:,1],10,s.seed+50)>.50)&(s.path(p[:,0],p[:,1])<.15)&(s.worn(p[:,0],p[:,1],1.6)<.1); p=p[ok]; n=len(p); m=leafy('reeds',air); O=[bpy.data.objects.new('r',(lambda q: field.mesh('r',q[0],q[1],[m],False,c=q[2]))(tuft('reed',90+v,t,-2*math.pi*f/phases,0,wind))) for v in range(3) for f in range(phases)]; scatter('reeds',O,np.c_[p,s.height(p[:,0],p[:,1])-.03],r.integers(0,3,n)*phases+np.floor(s.wave(p[:,0],p[:,1],wind)%1*phases).astype(int)%phases,np.c_[r.normal(0,.05,(n,2)),r.normal(0,.4,n)],r.uniform(.65,1.15,n)); print('reeds',n)
    def stones(s,air,eye,area,far=170,much=1.):
        r=np.random.default_rng(s.seed+600); N=NT(bpy.data.materials.new('stones')); P=N.add('ShaderNodeTexCoord').outputs[3]; q=N.noise(P,1.6,7,.7); q2=N.noise(P,9,6,.7); z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]; rn=N.add('ShaderNodeObjectInfo').outputs['Random']; c=N.mix(N.rng(q,.3,.7),(.110,.085,.062),(.29,.225,.160)); c=N.mix(N.rng(rn,0,1),c,N.mix(1,c,(1.35,1.0,.78),'MULTIPLY')); c=N.mix(N.rng(q2,.55,.72,0,.6),c,(.055,.050,.032)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.92,'Normal':N.bump(N.math('ADD',q,N.math('MULTIPLY',q2,.4)),.12,1.)})); air.veil([N.m]); O=[bpy.data.objects.new('st',field.mesh('st',*stone(40+i),[N.m])) for i in range(6)]
        n=int(26000*much); a=r.uniform(0,6.283,n); d=far*np.sqrt(r.random(n)); x,y=eye[0]+d*np.cos(a),eye[1]+d*np.sin(a); f=noise(x,y,12,s.seed+60); k=area(x,y)&(r.random(n)<.05+.75*sm(.55,.85,f)*(1-.8*s.path(x,y)))&(s.worn(x,y,.6)<.2); x,y=x[k],y[k]; sz=.022*np.exp(r.normal(.35,.75,len(x)))
        if s.st is not None: m=int(5200*much); p=s.line[r.integers(0,len(s.line),m)]+r.normal(0,.52,(m,2))*s.wide; x,y=np.r_[x,p[:,0]],np.r_[y,p[:,1]]; sz=np.r_[sz,.045*np.exp(r.normal(.2,.75,m))]
        sz=np.minimum(sz,.62); n=len(x); scatter('stones',O,np.c_[x,y,s.height(x,y)-sz*.12],r.integers(0,6,n),np.c_[r.normal(0,.35,(n,2)),r.uniform(0,6.283,n)],sz); print('stones',n)
    def trees(s,air,groves,seed=5,each=2,avoid=None):
        """groves: (x, y, radius, number, {kind: share}, size)"""
        r=np.random.default_rng(seed); W=leafy('foliage',air,.38,.55); names=sorted({k for g in groves for k in g[4]}); O=[];ix={}
        for k in names:
            for v in range(each):
                if (k,v) not in _KEPT: _KEPT[k,v]=tree(k,v+1)
                V,F,C=_KEPT[k,v]; ix[k,v]=len(O); O.append(bpy.data.objects.new('t',field.mesh('t',V,F,[W],False,c=C)))
        P=[];I=[];R=[];S=[]
        for x,y,rad,n,mix,size in groves:
            ks=list(mix); w=np.array([mix[k] for k in ks],float); w/=w.sum(); at=[]
            for i in range(n):
                for _ in range(30):
                    a,q=r.uniform(0,6.283),rad*math.sqrt(r.random()); p=(x+q*math.cos(a),y+q*math.sin(a)); k=ks[int(r.choice(len(ks),p=w))]; gap=dict(banyan=9.,neem=5.,mango=5.5,babul=3.5,palash=3.4,scrub=1.1,palmyra=2.2,date=2.4)[k]*size*.8
                    if all(math.hypot(p[0]-b[0],p[1]-b[1])>max(gap,b[2])*.8 for b in at) and not (avoid and avoid(p[0],p[1],gap)): break
                else: continue
                at.append((*p,gap)); P.append((*p,float(s.height(*p))-.05)); I.append(ix[k,int(r.integers(0,each))]); R.append((r.normal(0,.035),r.normal(0,.035),r.uniform(0,6.283))); S.append(size*r.choice([.55,.75,.9,1.,1.15,1.3])*r.uniform(.9,1.1))
        scatter('trees',O,np.array(P),I,np.array(R),S); print('trees',len(P),'shapes',len(O)); return np.array(P)
def rays(air,sun,places,t,strength=.10,seed=3):
    """shafts of low sun in the haze: upright sheets before the land, streaks along the way of the light, seen by the camera only.  places: (x,y,z of the foot,width,height)"""
    slope=sun[2]/max(1e-3,math.hypot(sun[0],sun[1]))*(1 if sun[0]>0 else -1)
    for i,(x,y,z,w,h) in enumerate(places):
        N=NT(bpy.data.materials.new('rays%d'%i)); s=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeTexCoord').outputs[2]}).outputs; along=N.math('SUBTRACT',N.math('MULTIPLY',s[1],h),N.math('MULTIPLY',N.math('SUBTRACT',s[0],.5),-w*slope)); q=N.add('ShaderNodeCombineXYZ',{0:N.math('MULTIPLY',along,1/h*3.2),1:N.math('MULTIPLY',s[0],.35),2:seed+i*2.7+.03*t}).outputs[0]; a=N.math('POWER',N.rng(N.noise(q,2.2,3,.5),.42,.74,0,1,True),1.4); e=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(s[1],0,.16,0,1,True),N.rng(s[1],.45,1,1,0,True)),N.math('MULTIPLY',N.rng(s[0],0,.1,0,1,True),N.rng(s[0],.55,1,1,0,True))); N.out(N.add('ShaderNodeAddShader',{0:N.add('ShaderNodeBsdfTransparent'),1:N.add('ShaderNodeEmission',{0:(1.,.70,.36),1:N.math('MULTIPLY',N.math('MULTIPLY',a,e),strength)})}))
        me=field.mesh('rays',[(w/2,0,0),(-w/2,0,0),(-w/2,0,h),(w/2,0,h)],[(0,1,2,3)],[N.m],False); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); o=common.link(bpy.data.objects.new('rays',me)); o.location=(x,y,z); o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
