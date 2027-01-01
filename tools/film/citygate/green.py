"""Street, grass and trees of the royal city in Blender. The plan comes from paving.py; everything stands still in its place, the same in every picture."""
import os,sys,math,numpy as np
import opening_film as F, opening_cloth as OC, opening_land as LA
from opening_film import Mat,flat_mesh,lin
import paving as PV
V3=lambda x,y,z: np.array((x,y,z),float)


def street(folder,rise):
    """The laid stones: near the gate every 5 cm a point, farther on wider; colour, fine height and smoothness from the plan."""
    import bpy
    for name in ('near','far'):
        z=np.load(folder+'/%s.npz'%name); H=z['H'].astype(float); px=float(z['px'])*int(z['q']); x=float(z['x0'])+(np.arange(H.shape[0])+.5)*px; y=-PV.SIDE+(np.arange(H.shape[1])+.5)*px
        if name=='far': i=np.r_[0:len(x):9,len(x)-1]; i=np.unique(i); j=np.unique(np.r_[0:len(y):3,len(y)-1]); H,x,y=H[np.ix_(i,j)],x[i],y[j]; x[0]=PV.FAR[0]-.03
        X,Y=np.meshgrid(x,y,indexing='ij'); uv=np.stack([(Y+PV.SIDE)/(2*PV.SIDE),1-(X-float(z['x0']))/(float(z['x1'])-float(z['x0'])),0*X],-1).reshape(-1,3); n=Mat('stones_'+name); u=n.attr('at')
        def tex(f,data):
            q=n.N.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(os.path.join(folder,f)); q.interpolation='Cubic'; q.extension='EXTEND'; n.L.new(u,q.inputs[0])
            if data: q.image.colorspace_settings.name='Non-Color'
            return q.outputs[0]
        c,h,s=tex(name+'_c.png',0),tex(name+'_h.png',1),tex(name+'_s.png',1); p=n.node('NewGeometry',out=0); gr=n.noise(p,90.,3,.65); c=n.v('SCALE',c,n.f('MULTIPLY',n.map(gr,.3,.7,.90,1.10),n.map(n.noise(p,11.,4,.6),.3,.7,.93,1.07))); n.set(Base_Color=c,Roughness=n.map(s,0.,.8,.95,.66),Specular_IOR_Level=.22,Normal=n.bump(n.f('ADD',n.f('MULTIPLY',h,.1),n.f('MULTIPLY',gr,.0022)),1.,.9)); flat_mesh('stones_'+name,np.stack([X,Y,H+rise(X)],-1).reshape(-1,3),OC.grid_faces(len(x),len(y)),n.m,dict(at=uv))


def leafy():
    n=Mat('grass7'); c=n.col('c'); tr=n.node('BsdfTranslucent',n.mix(1.,c,'#f0f0a0','MULTIPLY')); n.set(Base_Color=c,Roughness=.55,Specular_IOR_Level=.3); x=n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.45; n.L.new(n.b.outputs[0],x.inputs[1]); n.L.new(tr,x.inputs[2]); n.L.new(x.outputs[0],n.o.inputs[0]); return n.m


def tufts(P,tall,many,g,mat,name,wide=.0035):
    """Bunches of bent blades on the places P, each blade its own."""
    k=np.repeat(np.arange(len(P)),np.maximum(3,(many*g.uniform(.5,1.5,len(P))).astype(int))); n=len(k); a=g.uniform(0,6.283,n); d=np.stack([np.cos(a),np.sin(a),0*a],1); h=(tall[k]*g.gamma(7,1/7.,n)*g.uniform(.5,1.15,n))[:,None]; root=P[k]+d*(tall[k]*.45*g.rand(n)**.7)[:,None]; e=np.stack([-d[:,1],d[:,0],0*a],1)*(wide*g.uniform(.6,1.3,n)*(1+tall[k]*3))[:,None]; b=g.uniform(.15,1.05,n)[:,None]
    V=[]; C=[]; pal=np.array([lin(q)[:3] for q in ('#5d7a2c','#6f8a36','#4d6a28','#86923f','#7b8f3a','#a09a52')]); c=pal[g.choice(6,n,p=(.24,.22,.2,.14,.14,.06))]*g.uniform(.7,1.2,(n,1))
    for i,u in enumerate((0,.38,.72,1.)): m=root+V3(0,0,1)*h*(u-.18*b*u*u)+d*h*b*u**2*.75; w=(1-u)**.6; V+=[m-e*w,m+e*w]; C+=[c*(.50+.60*u)]*2
    V=np.stack(V,1).reshape(-1,3); C=np.stack(C,1).reshape(-1,3); q=np.arange(n)[:,None]*8; Fa=np.concatenate([q+[2*i,2*i+1,2*i+3,2*i+2] for i in range(3)]); return flat_mesh(name,V,Fa,mat,cols=dict(c=C),smooth=False)
def weeds(P,g,mat):
    """Low rosettes of broad leaves, some with a small white or yellow flower."""
    k=np.repeat(np.arange(len(P)),g.randint(6,13,len(P))); n=len(k); a=g.uniform(0,6.283,n); el=g.uniform(.15,1.,n); l=(g.uniform(.035,.085,len(P))[k]*g.uniform(.7,1.2,n))[:,None]; d=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],1); s=np.stack([-np.sin(a),np.cos(a),0*a],1); r=P[k]; V=np.stack([r,r+d*l*.55-s*l*.24+[0,0,.004],r+d*l+[0,0,-.006],r+d*l*.55+s*l*.24+[0,0,.004]],1); pal=np.array([lin(q)[:3] for q in ('#55702f','#48622a','#6b7d38')]); C=np.repeat((pal[g.randint(3,size=n)]*g.uniform(.75,1.2,(n,1)))[:,None],4,1)
    f=np.flatnonzero(g.rand(len(P))<.62); f=np.repeat(f,4); t=P[f]+np.c_[g.normal(size=(len(f),2))*.03,g.uniform(.07,.17,len(f))]; q=g.uniform(.011,.019,len(f))[:,None]; W=np.stack([t-[1,0,0]*q,t-[0,1,0]*q,t+[1,0,0]*q,t+[0,1,0]*q],1); cf=np.repeat(np.array([(.80,.76,.62),(.78,.52,.10)])[g.randint(2,size=len(f))][:,None],4,1); V,C=np.concatenate([V,W]).reshape(-1,3),np.concatenate([C,cf]).reshape(-1,3); return flat_mesh('weeds',V,np.arange(len(V)).reshape(-1,4),mat,cols=dict(c=C),smooth=False)


def grow(folder,rise,near=26000,far=12000,seed=5):
    """Grass where the plan is green: joints near the edge, gutter, foot of walls and houses, patches of lawn."""
    g=np.random.RandomState(seed); m=leafy()
    for name,N in (('near',near),('far',far)):
        z=np.load(folder+'/%s.npz'%name); px=float(z['px'])*int(z['q']); G=z['G'].astype(np.float32)/255; H=z['H']; x0=float(z['x0'])
        if name=='far': n_=int(330/px); G,H=G[:n_],H[:n_]; G=G*np.linspace(1,.15,len(G))[:,None]
        x_=x0+np.arange(len(G))*px; p=(np.where(G>.14,G,0)**1.2*(np.exp(-np.maximum(x_-4,0)/24)+.16)[:,None]).ravel(); c=np.cumsum(p); i=np.searchsorted(c,g.rand(N)*c[-1]); a,b=np.unravel_index(i,G.shape); x=x0+(a+g.rand(N))*px; y=-PV.SIDE+(b+g.rand(N))*px; A=abs(y); P=np.stack([x,y,H[a,b]+rise(x)-.006],1); q=G[a,b]; road=(A<PV.ROAD)|((x<5.6)&(A<4.9)); tall=np.where(road,g.uniform(.03,.075,N),(.045+.11*q*g.rand(N)**1.2+.10*np.exp(-((A-PV.KERB-.18)/.24)**2)*g.rand(N)+.05*np.exp(-((A-6.1)/.5)**2)*g.rand(N))); tufts(P,tall,np.where(road,10,15) if name=='near' else np.full(N,9),g,m,'grass_'+name,.0032 if name=='near' else .008)
        if name=='near': j=g.choice(N,min(N,3600),replace=False); j=j[~road[j]]; weeds(P[j]+np.c_[g.normal(size=(len(j),2))*.05,np.zeros(len(j))],g,m)


def trees(rise,H6,P6,seed=8):
    """Shade trees in the gaps between the houses and at the place behind the gate; more green among the lanes. Trunks stand free, the view down the street stays open."""
    g=np.random.RandomState(seed); G=LA.Grove(31); made=dict(neem=[(8.6,2.9,4.6),(9.8,3.2,5.2),(7.8,2.6,4.0)],mango=[(7.2,3.5,4.4),(8.0,3.9,5.0)],leafy=[(9.0,3.6,5.6),(10.5,3.9,6.6)])
    pal=dict(neem=('#5f7f35','#6f8f3e','#4f6d2c','#86a04a'),mango=('#3f5f2a','#4f7030','#5f7f38','#7a8a3c'),leafy=('#58803a','#6c9444','#4a6e30','#8aa650')); leaf=dict(neem=.085,mango=.13,leafy=.105); many=dict(neem=42000,mango=30000,leafy=38000)
    for k,L in made.items(): [P6.crown(G,'s_'+k,300+17*i+len(k),t,w,d,pal[k],leaf[k],many[k],trunk=.24) for i,(t,w,d) in enumerate(L)]
    spots=[(9.4,9.2,'leafy',1.05),(8.7,-9.6,'mango',1.1)]
    for sy in (1,-1):          # the gaps of the row along the street
        T=sorted((a,c) for a,c,e,f in H6.TAKEN if (e if sy>0 else -f)<9.5 and (f if sy>0 else -e)>6.); last=-9.
        for (a0,a1),(b0,b1) in zip(T,T[1:]):
            x=(a1+b0)/2
            if b0-a1>-.9 and x-last>(27 if x<160 else 34) and x<480: last=x; k=('neem','leafy','neem','mango')[g.randint(4)]; spots.append((x,sy*(g.uniform(8.3,8.8) if x<40 else g.uniform(7.3,7.9)),k,g.uniform(.72,.92)*(.66 if x<40 else 1)))
    for i,(x,y,k,s) in enumerate(spots): G.put('s_'+k,x,y,s,g.uniform(0,6.28),i,float(rise(x)))
    n=0
    for _ in range(2600):
        x=g.uniform(18,620); y=g.uniform(-1,1)*(x*.50+16)
        if abs(y)>13 and not H6.built(x,y,1.1) and n<430: G.put(('s_neem','s_leafy','s_mango','s_neem')[g.randint(4)],x,y,g.uniform(.5,.85),g.uniform(0,6.28),g.randint(3),float(rise(x))); n+=1
    print('street trees',len(spots),'others',n,flush=True); return spots


def beams(n=7,seed=3):
    """A few soft shafts of morning light that fall between the roofs across the far street: thin veils that only add light, seen by the eye alone."""
    import bpy
    g=np.random.RandomState(seed); a,e=math.radians(33.),math.radians(19.); d=V3(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)); up=np.cross(d,(1.,0,0)); up/=np.linalg.norm(up); up*=np.sign(up[2]); V,Fa,U=[],[],[]
    for i in range(n):
        x=44+i*17+g.uniform(-5,5); foot=V3(x,g.uniform(-3.4,-1.2),0.); w=g.uniform(2.6,4.6); L=g.uniform(30,38); k=len(V); nu,nv=14,9
        for p in np.linspace(0,1,nu):
            for q in np.linspace(-1,1,nv): V.append(foot+d*L*p+up*w*q*(1-.25*p)); U.append((p,q,g.rand() if 0 else i*.37))
        Fa+=[(k+r*nv+c,k+r*nv+c+1,k+(r+1)*nv+c+1,k+(r+1)*nv+c) for r in range(nu-1) for c in range(nv-1)]
    m=Mat('dustbeam'); q=m.node('SeparateXYZ',m.attr('u')).node.outputs; side=m.f('SUBTRACT',1.,m.f('MULTIPLY',q[1],q[1])); side=m.f('POWER',m.f('MAXIMUM',side,0.),3.2); al=m.f('MULTIPLY',m.map(q[0],0.,.18,.0,1.,'SMOOTHERSTEP'),m.map(q[0],.55,1.,1.,0.,'SMOOTHERSTEP')); no=m.map(m.noise(m.node('NewGeometry',out=0),.35,3),.3,.7,.55,1.); ad=m.N.new('ShaderNodeAddShader'); m.L.new(m.node('BsdfTransparent'),ad.inputs[0]); m.L.new(m.node('Emission',(1.,.80,.52),m.f('MULTIPLY',m.f('MULTIPLY',side,al),m.f('MULTIPLY',no,.030))),ad.inputs[1]); m.L.new(ad.outputs[0],m.o.inputs[0]); o=flat_mesh('beams',np.array(V),Fa,m.m,dict(u=np.array(U)))
    for v in ('visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(o,v,False)


def heaven(path,strength=1.,tint=(1,1,1),climb=None):
    """The drawn sky (heaven.py) as the world: seen and giving light."""
    import bpy,heaven as HV
    w=bpy.context.scene.world; t=w.node_tree; t.nodes.clear(); m=Mat.__new__(Mat); m.N,m.L=t.nodes,t.links; o=t.nodes.new('ShaderNodeOutputWorld'); d=m.node('SeparateXYZ',m.node('TexCoord',out=0)).node.outputs; az=m.f('ARCTAN2',d[1],d[0]); el=m.f('ARCSINE',d[2]); R=math.radians; u=m.f('DIVIDE',m.f('SUBTRACT',R(HV.WIDE/2),az),R(HV.WIDE)); v=m.f('DIVIDE',m.f('SUBTRACT',el,R(HV.LOW)),R(HV.HIGH-HV.LOW)); uv=m.node('CombineXYZ',u,v,0.)
    def pic(p): q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(p); q.extension='EXTEND'; q.interpolation='Cubic'; m.L.new(uv,q.inputs[0]); return q
    q=pic(path); col=q.outputs[0]; w_=None
    if climb: w_=t.nodes.new('ShaderNodeValue'); w_.outputs[0].default_value=0.; col=m.mix(w_.outputs[0],col,pic(climb).outputs[0],'MIX')          # a second sky, blended in with the pictures of the climb
    b=t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value=strength; m.L.new(m.mix(1.,col,(*tint,1.),'MULTIPLY'),b.inputs[0]); m.L.new(b.outputs[0],o.inputs[0]); return w_ and w_.outputs[0]
