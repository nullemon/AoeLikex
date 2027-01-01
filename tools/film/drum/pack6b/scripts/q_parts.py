"""Small helpers taken over from the gunman's stage 2 (straps, knots, hanging ends), and new ones for armour."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
import cloth, fabric, gun, common
from skin import NT
co=lambda o: cloth.coords(o)
def attr(o,n,k=3): a=np.zeros(len(o.data.vertices)*k,'f'); o.data.attributes[n].data.foreach_get('vector' if k==3 else 'value',a); return a.reshape(-1,3) if k==3 else a
def loop_order(o,sel):
    adj={}
    from collections import Counter
    c=Counter(e for p in o.data.polygons for e in p.edge_keys)
    for (a,d),n in c.items():
        if n==1 and a in sel and d in sel: adj.setdefault(a,[]).append(d); adj.setdefault(d,[]).append(a)
    s=next(iter(adj)); o_=[s]; pv=None
    while True:
        x=[y for y in adj[o_[-1]] if y!=pv]; pv=o_[-1]
        if not x or x[0]==s: break
        o_.append(x[0])
    return o_
def strap(name,PT,p,nrm,w,th,mat,n=260,closed=True,off=.003,thread=None):
    """leather pulled tight round the body in the plane (p,nrm)"""
    nrm=np.array(nrm,float)/np.linalg.norm(nrm); a=np.cross(nrm,[0,0,1.]); a/=np.linalg.norm(a); c=np.cross(nrm,a); q=PT[np.abs((PT-p)@nrm)<.010]; h=cloth.ring(cloth.hull(np.c_[(q-p)@a,(q-p)@c]),n); m=h.mean(0); d=np.roll(h,-1,0)-np.roll(h,1,0); nn=np.c_[d[:,1],-d[:,0]]; nn/=np.linalg.norm(nn,axis=1)[:,None]; nn*=np.sign((nn*(h-m)).sum(1))[:,None]
    k=np.ones(9)/9
    for _ in range(2):
        for A in (h,nn):
            for i in (0,1): A[:,i]=np.convolve(np.r_[A[-4:,i],A[:,i],A[:4,i]],k,'valid')
    Q=p+h[:,:1]*a+h[:,1:]*c; N=nn[:,:1]*a+nn[:,1:]*c; fabric.ribbon(name,Q,N,w,th,mat,off=off,closed=closed,nu=13); fabric.stitches(name+'_a',Q+nrm*(w*.5-.004),N,thread,step=.0055,ln=.0035,off=off+th+.0002,r=.0004); fabric.stitches(name+'_b',Q-nrm*(w*.5-.004),N,thread,step=.0055,ln=.0035,off=off+th+.0002,r=.0004); return Q,N
def frame(q,n): t=np.array([0,0,1.]); n=n/np.linalg.norm(n); s=np.cross(t,n); s/=np.linalg.norm(s); return s,np.cross(n,s),n
def place(objs,p,s,u,n):
    from mathutils import Matrix
    W=Matrix(np.vstack([np.c_[s,u,n,p],[0,0,0,1]]).tolist())
    for o in objs: o.matrix_world=W@o.matrix_world
def tail(q0,s,u,nn,w,ln,seed,mat,hi):
    rng=np.random.default_rng(seed); m=70; k=41; P_=np.zeros((m,k,3)); a=fabric.Noise1(rng,5); x=np.linspace(-1,1,k); t=np.linspace(0,1,m)
    for i in range(m): sp=np.interp(t[i],[0,.12,1],[.28,.55,.92]); z=np.cos(x*7.5*(1)+a(np.array([t[i]*2]))[0]*1.4+seed)*np.interp(t[i],[0,.1,1],[.006,.009,.013])+.004*np.cos(x*17+seed+t[i]*3); P_[i]=q0+s*(x[:,None]*w*.5*sp+.010*np.sin(t[i]*3+seed)*t[i])-u*(t[i]*ln*(1+.03*x[:,None]))+nn*(z[:,None]+.012+.020*np.sin(min(1,t[i]*3)*np.pi)*.5)
    o=fabric.band_mesh('tail%d'%seed,P_,hi,mat,False); return o
def unit(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
def surf(name,P,UV,matidx,mats,closed=True,cap=None):
    """P: (rings, around, 3).  matidx: one number for each strip between rings"""
    m,n=P.shape[:2]; F=[];U=[];K=[]
    for i in range(m-1):
        for j in range(n if closed else n-1):
            q=(j+1)%n; F.append((i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j)); u1=UV[i,j+1] if UV.shape[1]>n else UV[i,q]; u2=UV[i+1,j+1] if UV.shape[1]>n else UV[i+1,q]; U+=[UV[i,j],u1,u2,UV[i+1,j]]; K.append(matidx[i])
    me=bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F); me.update(); me.shade_smooth(); [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index',np.array(K,'i')); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(U,'f').ravel()); return common.link(bpy.data.objects.new(name,me))
def dome(p,n,r,mat,flat=.55):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=16,ring_count=8); o=bpy.context.object; o.scale=(1,1,flat); o.data.materials.append(mat); o.data.shade_smooth(); s,u,k=frame(np.array(p,float),np.array(n,float)+1e-6); bpy.context.view_layer.update(); place([o],np.array(p),s,u,k); return o
def mail(name='mail',p=.0074,brass_from=None,brass_to=99,col=(.40,.39,.38),rust=.35):
    """woven rings, drawn in the material: two lattices of rings that lean over one another; black between them"""
    N=NT(bpy.data.materials.new(name)); u=N.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0]; O=N.add('ShaderNodeTexCoord').outputs[3]; u=N.add('ShaderNodeVectorMath',{0:u,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':O,'Scale':55,'Detail':2}).outputs[1],(p*.22,p*.22,0))},operation='ADD').outputs[0]; s=N.add('ShaderNodeSeparateXYZ',{0:u}).outputs
    py=p*1.10; R=.400*p; w=.092*p; H=[];Mk=[];Id=[]
    for k,(ox,oy,sg) in enumerate(((0,0,1),(.5,.5,-1))):
        a=N.math('ADD',N.math('DIVIDE',s[0],p),ox); b=N.math('ADD',N.math('DIVIDE',s[1],py),oy); x=N.math('MULTIPLY',N.math('SUBTRACT',N.math('FRACT',a),.5),p); y=N.math('MULTIPLY',N.math('SUBTRACT',N.math('FRACT',b),.5),py)
        r=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',x,x),N.math('MULTIPLY',y,y))); q=N.math('DIVIDE',N.math('SUBTRACT',r,R),w); pr=N.math('SQRT',N.math('MAXIMUM',N.math('SUBTRACT',1,N.math('MULTIPLY',q,q)),0)); mk=N.math('GREATER_THAN',pr,.02); h=N.math('MULTIPLY',N.math('ADD',N.math('ADD',N.math('MULTIPLY',pr,.8),1.0),N.math('MULTIPLY',x,sg*.62/R)),mk); H.append(h); Mk.append(mk)
        Id.append(N.add('ShaderNodeTexWhiteNoise',{'Vector':N.add('ShaderNodeCombineXYZ',{0:N.math('FLOOR',a),1:N.math('FLOOR',b),2:k}).outputs[0]}).outputs[0])
    hh=N.math('MAXIMUM',H[0],H[1]); ring=N.math('MAXIMUM',Mk[0],Mk[1]); idv=N.mix(N.math('GREATER_THAN',H[0],H[1]),Id[1],Id[0]); n=N.noise(O,34,6,.65); n2=N.noise(O,260,4,.6)
    c=N.mix(idv,tuple(x*.62 for x in col),tuple(min(1,x*1.25) for x in col))
    if brass_from is not None: c=N.mix(N.math('MULTIPLY',N.math('GREATER_THAN',s[1],brass_from),N.math('LESS_THAN',s[1],brass_to)),c,N.mix(idv,(.36,.22,.07),(.66,.43,.16)))
    ru=N.math('MULTIPLY',N.rng(N.math('ADD',N.math('MULTIPLY',n,.7),N.math('MULTIPLY',n2,.3)),.50,.66,0,1,True),rust); c=N.mix(ru,c,(.10,.055,.030)); c=N.mix(N.rng(hh,.9,1.6,.55,0),c,(.05,.046,.042)); c=N.mix(ring,(.028,.024,.021),c)
    b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':N.math('MULTIPLY',ring,N.math('SUBTRACT',1,N.math('MULTIPLY',ru,.7))),'Roughness':N.math('ADD',.33,N.math('MULTIPLY',ru,.35)),'Normal':N.bump(hh,p*.13,.85),'Specular IOR Level':N.math('MULTIPLY',ring,.5)}); N.out(b); return N.m
def steel(name='steel',col=(.50,.49,.475),rough=.24,water=.35,dents=0,age=.55):
    """polished, watered steel with fine scratches, thumb marks and a little age"""
    N=NT(bpy.data.materials.new(name)); O=N.add('ShaderNodeTexCoord').outputs[3]; wv=N.add('ShaderNodeVectorMath',{0:O,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':O,'Scale':28,'Detail':5}).outputs[1],(.05,.05,.05))},operation='ADD').outputs[0]
    g=N.noise(N.scale(wv,(1,1,.25)),240,5,.65); n=N.noise(O,16,6,.65); n2=N.noise(O,150,4,.7); sc=N.noise(N.scale(O,(1,.04,.3)),1100,2)
    c=N.mix(N.math('MULTIPLY',N.rng(g,.40,.60,0,1,True),water),col,tuple(x*.52 for x in col)); sp=N.math('MULTIPLY',N.rng(N.math('ADD',N.math('MULTIPLY',n,.6),N.math('MULTIPLY',n2,.4)),.54,.66,0,1,True),age); c=N.mix(sp,c,(.13,.085,.055))
    geo=N.add('ShaderNodeNewGeometry').outputs[7]; c=N.mix(N.rng(geo,.40,.49,.55,0),c,(.05,.04,.03))
    nb=N.bump(N.math('ADD',N.math('MULTIPLY',sc,.5),N.math('MULTIPLY',n2,.5)),.00025,.5)
    if dents:
        vo=N.add('ShaderNodeTexVoronoi',{'Vector':O,'Scale':38}).outputs[0]; dt=N.math('MULTIPLY',N.rng(vo,.0,.30,1,0,True),N.rng(N.noise(O,21,2),.50,.62)); w1=N.add('ShaderNodeTexWave',{'Vector':N.scale(O,(1,.35,.62)),'Scale':21,'Distortion':1.1,'Detail':1}).outputs[1]; scr=N.math('MULTIPLY',N.rng(w1,.0,.012,1,0),N.rng(N.noise(O,24,2),.50,.60)); nb=N.bump(N.math('ADD',dt,N.math('MULTIPLY',scr,.16)),-.0011,.7,nb); c=N.mix(N.math('MULTIPLY',scr,.22),c,(.70,.68,.65))
    r=N.math('ADD',N.math('ADD',rough,N.math('MULTIPLY',N.math('SUBTRACT',n,.45),.28)),N.math('MULTIPLY',sp,.30)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':N.math('SUBTRACT',1,N.math('MULTIPLY',sp,.5)),'Roughness':r,'Normal':nb})); return N.m
def quilt(m,period=.019,depth=.0032,dark=.55):
    """padded channels with a sewn line between them, laid over a cotton material"""
    N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; b=next(n for n in N.n if n.type=='BSDF_PRINCIPLED'); s=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}).outputs; O=N.add('ShaderNodeTexCoord').outputs[3]
    x=N.math('ABSOLUTE',N.math('SINE',N.math('MULTIPLY',s[0],math.pi/period))); h=N.math('POWER',x,.55); puck=N.noise(N.scale(N.add('ShaderNodeUVMap',uv_map='UVMap').outputs[0],(.5,1,1)),190,3,.5); h=N.math('ADD',h,N.math('MULTIPLY',N.math('MULTIPLY',puck,N.math('SUBTRACT',1,x)),.9)); old=b.inputs['Normal'].links[0].from_socket; nb=N.bump(h,depth,.8); 
    first=next(n for n in N.n if n.type=='BUMP' and not n.inputs['Normal'].links and n is not nb.node); N.t.links.new(nb,first.inputs['Normal'])
    c=b.inputs['Base Color'].links[0].from_socket; N.set(b,'Base Color',N.mix(N.rng(x,.0,.30,dark,0),c,N.mix(1,c,(.30,.24,.22),'MULTIPLY'))); return m
