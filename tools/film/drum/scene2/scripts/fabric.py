"""Cotton and what is wound or sewn from it: materials, turban, sash, borders, stitches, straps."""
import bpy, math
import numpy as np
from skin import NT
import common, gun
def cotton(name,base,uv='UVMap',pattern=None,weave=.00062,dust=.5,sheen=.25,rough=.85,trans=.12,ground=(.42,.30,.19),hem=None,dye=None,crease=.45):
    """base colour; pattern(N,uv)->(mask,colour) list laid over it; thread of 'weave' metres; dust from below; light shines a little through"""
    N=NT(bpy.data.materials.new(name)); u=N.add('ShaderNodeUVMap',uv_map=uv).outputs[0]; O=N.add('ShaderNodeTexCoord').outputs[3]; s=N.add('ShaderNodeSeparateXYZ',{0:u}).outputs
    k=2*math.pi/weave; wx=N.math('SINE',N.math('MULTIPLY',s[0],k)); wy=N.math('SINE',N.math('MULTIPLY',s[1],k)); weav=N.math('MULTIPLY',wx,wy)
    slub=N.noise(N.scale(u,(1,.03,1)),1500,3,.6); slub2=N.noise(N.scale(u,(.03,1,1)),1500,3,.6); th=N.math('ADD',slub,slub2)
    fade=N.noise(O,7,5,.6); fine=N.noise(O,55,5,.65)
    c=N.mix(N.rng(th,.8,1.2),tuple(x*.80 for x in base),tuple(min(1,x*1.12) for x in base))
    for m,col in (pattern(N,s) if pattern else []):
        worn=N.math('MULTIPLY',m,N.rng(N.math('ADD',N.math('MULTIPLY',th,.5),N.math('MULTIPLY',fine,.6)),.62,.95,1,.55)); c=N.mix(worn,c,col)
    c=N.mix(N.rng(fade,.35,.7,0,.35),c,N.mix(1,c,(1.22,1.12,1.02),'MULTIPLY')); c=N.mix(N.rng(fine,.5,.8,0,.45),c,N.mix(1,c,(.60,.52,.44),'MULTIPLY'))
    if dye:      # other men standing in the row are the same mesh in another colour (a property on their empty)
        k=N.add('ShaderNodeAttribute',attribute_name='dyek',attribute_type='INSTANCER').outputs[2]; dc=N.add('ShaderNodeAttribute',attribute_name=dye,attribute_type='INSTANCER').outputs[0]; bw=N.add('ShaderNodeRGBToBW',{0:c}).outputs[0]; c=N.mix(k,c,N.mix(1,dc,N.math('MULTIPLY',bw,1/max(.02,sum(base)/3)),'MULTIPLY'))
    z=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeNewGeometry').outputs[0]}).outputs[2]; du=N.math('MULTIPLY',N.math('ADD',N.rng(z,.15,1.15,.95,.12),N.math('SUBTRACT',N.noise(O,11,6,.65),.5)),dust,clamp=True); c=N.mix(du,c,ground)
    geo=N.add('ShaderNodeNewGeometry').outputs[7]; c=N.mix(N.rng(geo,.40,.49,.55,0),c,N.mix(1,c,(.45,.38,.33),'MULTIPLY')); c=N.mix(N.rng(geo,.52,.60,0,.30),c,N.mix(1,c,(1.35,1.32,1.25),'MULTIPLY'))
    h=N.math('ADD',N.math('MULTIPLY',weav,.5),N.math('MULTIPLY',th,.9)); cr=N.noise(O,75,5,.62); cr2=N.noise(O,26,4,.6); ri=lambda x: N.math('SUBTRACT',1,N.math('ABSOLUTE',N.math('MULTIPLY',N.math('SUBTRACT',x,.5),4.5)),clamp=True); c1=ri(N.noise(N.scale(u,(.30,1,1)),48,4,.5,.6)); c2=ri(N.noise(N.scale(u,(1,.42,1)),30,3,.5,.8)); nb=N.bump(cr2,.0045,.35); nb=N.bump(N.math('ADD',c1,N.math('MULTIPLY',c2,.7)),.0030,crease,nb); nb=N.bump(cr,.0014,.55,nb); nb=N.bump(h,.00009,.7,nb)
    b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':rough,'Normal':nb,'Specular IOR Level':.25,'Sheen Weight':sheen,'Sheen Roughness':.45,'Sheen Tint':(1,.95,.88,1)})
    if trans: t=N.add('ShaderNodeBsdfTranslucent',{'Color':c,'Normal':nb}); b=N.add('ShaderNodeMixShader',{0:trans,1:b,2:t})
    N.out(b); return N.m
def frac(N,x,p): return N.math('FRACT',N.math('DIVIDE',x,p))
def line(N,x,c,w,soft=.12): 
    d=N.math('ABSOLUTE',N.math('SUBTRACT',x,c)); return N.rng(d,w*.5*(1-soft),w*.5*(1+soft),1,0)
def stripes(col=(.30,.045,.030),col2=(.10,.075,.09),period=.026):
    def f(N,s):
        x=frac(N,s[0],period); a=N.math('MAXIMUM',line(N,x,.44,.055),line(N,x,.56,.055)); 
        # small printed dots between the stripes (round: nothing that could be read as a letter or a sign)
        cx=N.math('FLOOR',N.math('DIVIDE',s[0],period)); y=frac(N,N.math('ADD',s[1],N.math('MULTIPLY',N.math('MODULO',cx,2),.017)),.034); px=N.math('MULTIPLY',N.math('SUBTRACT',frac(N,N.math('ADD',s[0],period*.5),period),.5),period); py=N.math('MULTIPLY',N.math('SUBTRACT',y,.5),.034)
        ab=N.math('ABSOLUTE',px); dot=lambda x0,y0,rx,ry: N.rng(N.math('ADD',N.math('POWER',N.math('DIVIDE',N.math('SUBTRACT',ab,x0),rx),2),N.math('POWER',N.math('DIVIDE',N.math('SUBTRACT',py,y0),ry),2)),.7,1.2,1,0)
        fl=dot(0,0,.0021,.0021); st=N.math('MAXIMUM',dot(0,.0085,.0008,.0008),dot(0,-.0085,.0008,.0008)); return [(a,col),(fl,col),(st,col2)]
    return f
def border(col=(.55,.36,.12),lo=.0,hi=1,edge=.012,wide=.018,one=False):
    """woven border lines along both edges; needs the strip's width in uv.y from 0 to 'hi' metres"""
    def f(N,s):
        a=N.math('MAXIMUM',line(N,s[1],edge,wide*.42),line(N,s[1],hi-edge,wide*.42)); b=N.math('MAXIMUM',N.math('MAXIMUM',line(N,s[1],edge+wide*.42,wide*.10),line(N,s[1],hi-edge-wide*.42,wide*.10)),N.math('MAXIMUM',line(N,s[1],edge-wide*.34,wide*.10),line(N,s[1],hi-edge+wide*.34,wide*.10))); return [(a,col),(b,col)] if not one else [(line(N,s[1],edge,wide*.42),col),(N.math('MAXIMUM',line(N,s[1],edge+wide*.42,wide*.10),line(N,s[1],edge-wide*.34,wide*.10)),col)]
    return f
def cell(N,s,px,py):
    """brick lattice: position inside the little field, every second row shifted"""
    row=N.math('FLOOR',N.math('DIVIDE',s[1],py)); x=N.math('MULTIPLY',N.math('SUBTRACT',N.math('FRACT',N.math('ADD',N.math('DIVIDE',s[0],px),N.math('MULTIPLY',N.math('FLOORED_MODULO',row,2),.5))),.5),px); y=N.math('MULTIPLY',N.math('SUBTRACT',frac(N,s[1],py),.5),py); return x,y
def dots(col=(.36,.035,.025),period=.030,r=.0052):
    """red dots on white, or white on red: each a small ring of points round a full one"""
    def f(N,s):
        x,y=cell(N,s,period,period*.87); d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x,x),N.math('MULTIPLY',y,y))); full=N.rng(d,r*.80,r*1.02,1,0); 
        x2,y2=cell(N,(N.math('ADD',s[0],period*.5),s[1]),period,period*.87); d2=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x2,x2),N.math('MULTIPLY',y2,y2))); return [(full,col),(N.rng(d2,r*.24,r*.36,1,0),col)]
    return f
def flowers(col=(.62,.50,.30),leaf=(.10,.16,.07),period=.046,petals=6):
    """a printed flower with a stalk and two leaves"""
    def f(N,s):
        x,y=cell(N,s,period,period*.92); y0=N.math('SUBTRACT',y,.005); an=N.math('ARCTAN2',x,y0); d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x,x),N.math('MULTIPLY',y0,y0))); rad=N.math('ADD',.0052,N.math('MULTIPLY',N.math('COSINE',N.math('MULTIPLY',an,petals)),.0024)); q=N.math('SUBTRACT',d,rad); fl=N.math('MULTIPLY',N.rng(q,-.0006,.0004,1,0),N.rng(d,.0013,.0019,0,1)); ax=N.math('ABSOLUTE',x)
        st=N.math('MULTIPLY',N.rng(ax,.0005,.0009,1,0),N.math('MULTIPLY',N.rng(y,-.0155,-.0150,0,1),N.rng(y,-.0045,-.0040,1,0))); lf=N.rng(N.math('ADD',N.math('POWER',N.math('DIVIDE',N.math('SUBTRACT',ax,.0040),.0034),2),N.math('POWER',N.math('DIVIDE',N.math('ADD',N.math('ADD',y,.0125),N.math('MULTIPLY',ax,-.6)),.0014),2)),.7,1.2,1,0); return [(fl,col),(st,leaf),(lf,leaf)]
    return f
def chevron(col=(.30,.045,.03),col2=(.50,.32,.10),period=.030):
    """zigzag (lahariya), as tied and dyed cloth"""
    def f(N,s):
        z=N.math('ADD',s[1],N.math('MULTIPLY',N.math('PINGPONG',s[0],.030),1.1)); x=frac(N,z,period); return [(line(N,x,.3,.24),col),(line(N,x,.72,.10),col2)]
    return f
PATTERNS=dict(stripes=stripes,dots=dots,flowers=flowers,chevron=chevron,plain=lambda: None)
class Noise1:
    """smooth random curve, periodic over 0..2pi"""
    def __init__(s,rng,n=7,lo=1): s.k=np.arange(lo,lo+n); s.a=rng.normal(0,1,n)/np.sqrt(s.k); s.p=rng.uniform(0,6.28,n); s.a/=np.abs(s.a).sum()/1.6
    def __call__(s,x): return (s.a[:,None]*np.sin(s.k[:,None]*np.ravel(x)[None]+s.p[:,None])).sum(0).reshape(np.shape(x))
def folds(rng,nphi,nu,n=5,depth=1.0,wander=.55):
    """height of the cloth over (around, across): long pleats that wander, split and die away; sharp valleys, soft backs"""
    ph=np.linspace(0,2*np.pi,nphi,endpoint=False)[:,None]; u=np.linspace(0,1,nu)[None,:]; h=np.zeros((nphi,nu))
    for i in range(3):
        f=n*(1,1.9,3.3)[i]; g=Noise1(rng,6+4*i); a=Noise1(rng,7,2); w=np.abs(np.sin(np.pi*(f*(u+wander*(.20,.12,.07)[i]*g(ph))+rng.random()))); h+=(1-(1-w)**2.2)*(1,.5,.26)[i]*np.clip(.65+.55*a(ph),.12,1.4)
    return depth*(h/1.76-.5)
def band_mesh(name,P,width,mat,closed=True):
    """P: (nphi,nu,3)"""
    n,m=P.shape[:2]; V=P.reshape(-1,3); F=[];U=[]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,m//2],axis=0),axis=1))]; per=d[-1]+np.linalg.norm(P[0,m//2]-P[-1,m//2]); d=np.r_[d,per]; off=np.random.default_rng(abs(__import__('zlib').crc32(name.encode()))%999).random()*3
    for i in range(n if closed else n-1):
        for j in range(m-1): F.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1)); U+=[(d[i]+off,j/(m-1)*width),(d[i+1]+off,j/(m-1)*width),(d[i+1]+off,(j+1)/(m-1)*width),(d[i]+off,(j+1)/(m-1)*width)]
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); me.update(); me.shade_smooth(); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(U,'f').ravel()); me.materials.append(mat); return common.link(bpy.data.objects.new(name,me))
def turban(rest,L,M,cfg,mat):
    """long strip wound about the head: many separate rolls of cloth that cross, one over the other.  rest: unposed skin; M: head matrix"""
    rng=np.random.default_rng(cfg.get('seed',4)); H=np.array(M); ey=np.array(L['leye']); front=ey[2]+cfg.get('low',.045); back=ey[2]-cfg.get('back',.012); k=(np.abs(rest[:,0])<.1)&(rest[:,2]>ey[2]-.03); S=rest[k]; top=S[:,2].max(); up=S[S[:,2]>front]; y0,y1=up[:,1].min(),up[:,1].max(); c=np.array([0,(y0+y1)/2]); B=(y1-y0)/2; O=[]
    A=np.abs(up[(np.abs(up[:,1]-c[1]-.02)<.04)][:,0]).max(); hh=top-front; nphi,nu=620,40; ph=np.linspace(0,2*np.pi,nphi,endpoint=False); th=cfg.get('thick',1.0)
    def surf(phi,z,out):
        """phi 0 = brow, z 0 = rim, 1 = top of the skull"""
        zz=np.clip(z,-.3,1.4); prof=np.interp(zz,[-.3,-.1,.05,.30,.60,.85,1.05,1.25,1.4],[-.004,-.001,.004,.013,.017,.013,.003,-.016,-.038])*th; sh=np.sqrt(np.clip(1-np.clip(zz-.30,0,1.2)**2*.62,.05,1)); r=prof+out; bk=(1-np.cos(phi))/2; rim=front+(back-front)*bk**.8*np.clip(1.1-zz,0,1)
        return np.stack([c[0]+(A*sh+r)*np.sin(phi),c[1]-(B*sh+r)*np.cos(phi),rim+zz*hh*cfg.get('high',1.07)],-1)
    f=folds(rng,nphi,60,3.0,.008,1.6); cr=np.zeros((nphi,60,3)); t=np.linspace(0,1,60); q=surf(ph,np.full(nphi,.62),0.)-[c[0],c[1],0]
    for j,x in enumerate(t): r=max(.02,np.cos(x*np.pi/2)**.8); cr[:,j]=np.c_[q[:,0]*r+c[0],q[:,1]*r+c[1],front+(.60+.70*np.sin(x*np.pi/2)+f[:,j]*9*(1-x)**.3)*hh*cfg.get('high',1.07)]
    O.append(('crown',cr,.3))
    W=cfg.get('winds')
    if not W:
        W=[]; n=cfg.get('n',13)
        for i in range(n): x=i/(n-1); W.append((1.02-.98*x+rng.uniform(-.03,.03),(-1)**i*rng.uniform(.30,.62)*(1-.80*x**2.5),rng.uniform(-.08,.16)*(1-x),rng.uniform(.27,.36)*(1-.10*x),.0015+.0085*x*(1-.35*x)+(.0025 if i%2 else 0)))
    for i,(z0,ts,tb,w,out) in enumerate(W):
        n1,n2,n3=Noise1(rng,5),Noise1(rng,5),Noise1(rng,9,3); cz=z0-ts*np.sin(ph)*.5*(1 if True else 0)-tb*(1-np.cos(ph))*.5+.025*n1(ph); ww=w*(1+.22*n2(ph)); f=folds(rng,nphi,nu,rng.uniform(2.2,3.6),cfg.get('fold',.0090),.45); P=np.zeros((nphi,nu,3)); fat=.0135*(1+.18*n3(ph))*th
        for j,x in enumerate(np.linspace(0,1,nu)):
            a=np.pi*x; P[:,j]=surf(ph,cz-(np.cos(a)*.5)*ww,out*th+fat*np.sin(a)**.5-.005+f[:,j]*np.sin(a)**.5)
        O.append((f'wind{i}',P,.13))
    # the end of the cloth, tucked in above his right temple: soft, pleated, lying on the rolls and bending over at the top
    a=-1.05; n=60; P=np.zeros((44,n,3)); g=Noise1(rng,4); g2=Noise1(rng,7)
    for i,x in enumerate(np.linspace(0,1,44)):
        for j,yv in enumerate(np.linspace(-1,1,n)):
            up_=x-.30*max(0,x-.62)**2/.14; ple=np.cos(yv*8.2+1.5*g(np.array([x*.8]))[0])*(.0018+.0030*x); p=surf(np.array(a+.05*x+yv*(.075+.085*x)*(1+.12*g2(np.array([x*.7]))[0])),np.array(.56+.27*up_),0.)
            P[i,j]=p+np.array([np.sin(a),-np.cos(a),0])*((.0125+.0050*np.sin(x*np.pi)-.004*yv*yv*x)*th+ple)
    if cfg.get('fan',True): O.append(('fan',P,.10))
    res=[]
    for nme,P,w in O: Q=P@H[:3,:3].T+H[:3,3]; res.append(band_mesh(nme,Q,w,mat,closed=nme!='fan'))
    return res
def neck_tail(at,L,back,side,bvh,mat,ln=.34,w=.105,seed=6):
    """the free end that hangs from the turban over the neck and lies on the back of the coat"""
    from mathutils import Vector
    rng=np.random.default_rng(seed); ey=np.array(L['leye']); m,k=80,46; p0=at([.012,ey[1]+.150,ey[2]+.030]); g=Noise1(rng,5); P=np.zeros((m,k,3)); x=np.linspace(-1,1,k); cur=p0+0; prev=0
    for i in range(m):
        t=i/(m-1); z=p0[2]-t*ln; sp=np.interp(t,[0,.15,1],[.40,.60,.95]); wav=.0065*np.cos(x*8.2+1.2*g(np.array([t*2.]))[0])*np.interp(t,[0,.2,1],[1.1,1,1.3])+.003*np.cos(x*19+5*t); base=p0+np.array([0,0,z-p0[2]])
        for j in range(k):
            q=base+side*(x[j]*w*.5*sp+.012*np.sin(t*3.1)); h=bvh.ray_cast(Vector(q+back*.30),Vector(-back),.60); d=np.dot(np.array(h[0])-q,back) if h[0] is not None else -.02; P[i,j]=q+back*(max(d,-.0+.0*t)+.012+wav[j])
    for j in range(k): 
        d=(P[:,j]-p0)@back; d2=np.maximum.accumulate(np.r_[d[:1],d[1:]]) if False else d; kk=np.ones(11)/11; s=np.convolve(np.r_[[d2[0]]*5,d2,[d2[-1]]*5],kk,'valid'); s=np.maximum(s,d2-.002); P[:,j]+=back*(s-d)[:,None]
    o=band_mesh('necktail',P,.13,mat,False); return o
def section(D,z,tilt=(0,0),r=.32,cx=(0,0)):
    """outline (hull) of the clothed body where it is cut at height z"""
    from cloth import hull
    p=D[(np.abs(D[:,2]-z-(D[:,0]-cx[0])*tilt[0]-(D[:,1]-cx[1])*tilt[1])<.012)&(np.hypot(D[:,0]-cx[0],D[:,1]-cx[1])<r)][:,:2]; return hull(p)
def sash(D,zw,cx,cfg,mat):
    """wide cloth wound three times about the waist, folds along it"""
    from cloth import ring
    rng=np.random.default_rng(cfg.get('seed',8)); O=[]; nphi,nu=520,60
    for k,(dz,w,out,tx) in enumerate(cfg.get('winds',[(.012,.085,.004,.03),(-.012,.075,.0085,-.05),(.004,.060,.013,.055)])):
        hh=[ring(section(D,zw+dz+e*w,(0,0),.30,cx),nphi) for e in (-.5,-.25,0,.25,.5)]; a=[]
        for h in hh: 
            c=h.mean(0); an=np.arctan2(h[:,0]-c[0],-(h[:,1]-c[1])); o=np.argsort(an); a.append((c,np.interp(np.linspace(-np.pi,np.pi,nphi,endpoint=False),an[o],np.hypot(h[:,0]-c[0],h[:,1]-c[1])[o],period=2*np.pi)))
        ph=np.linspace(-np.pi,np.pi,nphi,endpoint=False); f=folds(rng,nphi,nu,3.0,.0075,.9); mid=.030*Noise1(rng,4)(ph)*.4+tx*np.sin(ph+rng.random()*.3)*.35; P=np.zeros((nphi,nu,3)); wid=w*(1+.22*Noise1(rng,5)(ph))
        for j,x in enumerate(np.linspace(0,1,nu)):
            e=x*4; i=int(min(3,e)); t=e-i; R=a[i][1]*(1-t)+a[i+1][1]*t; R=np.minimum(R,a[2][1]*1.10+.004); c=a[i][0]*(1-t)+a[i+1][0]*t; q=R+out+f[:,j]*np.sin(np.pi*x)**.4+.007*np.sin(np.pi*x)**.5-.006*((x<.03)|(x>.97)); P[:,j]=np.c_[c[0]+q*np.sin(ph),c[1]-q*np.cos(ph),zw+dz+mid+(x-.5)*wid]
        O.append(band_mesh(f'sash{k}',P,.14,mat))
    return O
class OnCloth:
    """remembers where a point of the uncut, unposed garment lies on the finished cloth: for seams, borders, stitches"""
    def __init__(s,o,key='rest'):
        me=o.data; me.calc_loop_triangles(); n=len(me.vertices); s.P=np.zeros(n*3); me.vertices.foreach_get('co',s.P); s.P=s.P.reshape(-1,3); s.R=np.zeros(n*3); me.attributes[key].data.foreach_get('vector',s.R); s.R=s.R.reshape(-1,3); s.N=np.zeros(n*3); me.vertices.foreach_get('normal',s.N); s.N=s.N.reshape(-1,3)
        T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); s.T=T.reshape(-1,3)
        from mathutils.bvhtree import BVHTree
        s.b=BVHTree.FromPolygons(s.R.tolist(),s.T.tolist())
    def at(s,p):
        from mathutils.geometry import barycentric_transform as bt; from mathutils import Vector as V
        h,n,i,d=s.b.find_nearest(p); t=s.T[i]; r=[V(x) for x in s.R[t]]; q=bt(h,*r,*[V(x) for x in s.P[t]]); m=bt(h,*r,*[V(x) for x in s.N[t]]); return np.array(q),np.array(m.normalized())
def ribbon(name,Q,Nn,w,th,mat,off=.0004,closed=False,puff=0,wave=0,nu=9):
    """flat strip lying on the cloth"""
    Q=np.array(Q);Nn=np.array(Nn); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.cross(Nn,T); B/=np.linalg.norm(B,axis=1)[:,None]; S=[]
    a=np.linspace(-1,1,nu); prof=[(x*.5,off+th*(1-abs(x)**6)+puff*(1-x*x)) for x in a]+[(x*.5,-.0006) for x in a[::-1]]
    P=np.stack([Q+B*(x*w)+Nn*z for x,z in prof],1); o=band_mesh(name,P,w*2,mat,closed); return o
def stitches(name,Q,Nn,mat,step=.0042,ln=.0024,r=.00028,off=.0005):
    Q=np.array(Q);Nn=np.array(Nn); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; V=[];F=[]
    for s in np.arange(0,d[-1]-ln,step):
        a,b=(np.array([np.interp(x,d,Q[:,k]) for k in range(3)]) for x in (s,s+ln)); n=np.array([np.interp(s,d,Nn[:,k]) for k in range(3)]); t=(b-a)/np.linalg.norm(b-a); w=np.cross(n,t); i=len(V)
        for p,h in ((a,-.0003),((a+b)/2,off),(b,-.0003)): V+=[p+n*h+w*r,p+n*(h+r*1.6),p+n*h-w*r]
        F+=[(i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4),(i+3,i+4,i+7,i+6),(i+4,i+5,i+8,i+7)]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update(); me.shade_smooth(); me.materials.append(mat); return common.link(bpy.data.objects.new(name,me))
