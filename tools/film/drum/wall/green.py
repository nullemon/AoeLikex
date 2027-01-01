"""Grass, bushes and trees for scenes 9 and 10. A few plants are made, thousands stand there as copies (no memory). Everything grows out of numbers, nothing is loaded."""
import base, bpy, math, numpy as np
import common, world
from skin import NT
def leafmat(name,cols,sun,cfg,dist,tip=None,trans=.45):
    """cols: two colours it wanders between, a new one for every copy; tip: colour of the ends (attribute 'h' runs from root 0 to tip 1)"""
    N=NT(bpy.data.materials.new(name)); r=N.add('ShaderNodeObjectInfo').outputs['Random']; q=N.attr('q').outputs[2]; c=N.mix(N.math('MULTIPLY',N.math('ADD',r,q),.5),cols[0],cols[1]); h=N.attr('h').outputs[2]
    if tip: c=N.mix(N.rng(N.math('ADD',h,N.math('MULTIPLY',N.math('SUBTRACT',r,.5),.5)),.25,.85),c,tip)
    c=N.mix(N.rng(h,0,.35,.62,0),c,N.mix(1,c,(.35,.30,.22),'MULTIPLY')); a=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.62,'Specular IOR Level':.3}); s=N.add('ShaderNodeMixShader',{0:trans,1:a,2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.25,1.15,.75),'MULTIPLY')})}); N.out(world.haze(N,s,sun,cfg,dist)); return N.m
def barkmat(sun,cfg,dist): N=NT(bpy.data.materials.new('bark')); P=N.add('ShaderNodeTexCoord').outputs[3]; n=N.noise(N.scale(P,(6,6,1.2)),3,6,.7); N.out(world.haze(N,N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(n,(.075,.050,.032),(.21,.155,.105)),'Roughness':.9,'Normal':N.bump(n,.03,.8)}),sun,cfg,dist)); return N.m
def mesh(name,V,F,mats,mi=None,h=None,q=None):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]); [me.materials.append(m) for m in mats]
    for k,a in (('h',h),('q',q)):
        if a is not None: me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,'f'))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i'))
    me.shade_smooth(); me.update(); return bpy.data.objects.new(name,me)
def tuft(name,mat,seed,n=46,high=.5,wide=.11,bend=.45,blade=.0042,lie=0.):
    """one tuft of grass; lie: trodden down (0..1)"""
    r=np.random.default_rng(seed); V=[];F=[];H=[];Q=[]; sg=4
    for i in range(n):
        a=r.uniform(0,6.283); d=np.array([math.cos(a),math.sin(a),0]); p=d*wide*r.random()**.7+[0,0,-.02]; h=high*r.uniform(.45,1.1); b=bend*r.uniform(.4,1.5)+lie*2.2; s=np.array([-d[1],d[0],0])*blade*r.uniform(.7,1.3); q=r.random(); th=r.uniform(.03,.25)+lie*.9; k=len(V)
        for j in range(sg+1):
            t=j/sg; w=(1-t**1.8)*.96+.04; V+=[p-s*w,p+s*w]; H+=[t,t]; Q+=[q,q]; an=min(1.62,th+b*t); p=p+h/sg*(d*math.sin(an)+np.array([0,0,1])*math.cos(an))
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(sg)]
    return mesh(name,V,F,[mat],None,H,Q)
def limb(V,F,a,b,ra,rb,k=6):
    d=b-a; d=d/max(1e-6,np.linalg.norm(d)); u=np.cross(d,[.3,.9,.2]); u/=np.linalg.norm(u); w=np.cross(d,u); i=len(V)
    for p,r in ((a,ra),(b,rb)): V+=[p+r*(math.cos(j*6.283/k)*u+math.sin(j*6.283/k)*w) for j in range(k)]
    F+=[(i+j,i+(j+1)%k,i+k+(j+1)%k,i+k+j) for j in range(k)]
def leaves(V,F,H,Q,c,rad,n,s,r,flat=1.,droop=.3):
    """n small leaves round the point c"""
    p=c+r.normal(0,1,(n,3))*rad*[1,1,flat]*.55; d=r.normal(0,1,(n,3)); d[:,2]-=droop; d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,r.normal(0,1,(n,3))); u/=np.linalg.norm(u,axis=1)[:,None]; z=s*r.uniform(.6,1.3,n)[:,None]; k=len(V); V+=list(np.stack([p,p+d*z*.5+u*z*.26,p+d*z,p+d*z*.5-u*z*.26],1).reshape(-1,3)); q=r.random(n); hh=np.clip(.45+.5*np.linalg.norm((p-c)/[rad,rad,rad*flat],axis=1),0,1); H+=list(np.repeat(hh,4)); Q+=list(np.repeat(q,4)); F+=[(k+4*i,k+4*i+1,k+4*i+2,k+4*i+3) for i in range(n)]
def bush(name,mats,seed,high=.9,n=6500,s=.045):
    r=np.random.default_rng(seed); V=[];F=[]; tips=[]
    for i in range(13): a=r.uniform(0,6.28); l=high*r.uniform(.5,1.); m=np.array([math.cos(a)*.35*l,math.sin(a)*.35*l,.6*l]); e=np.array([math.cos(a)*.62*l,math.sin(a)*.62*l,l]); limb(V,F,np.array([0,0,-.05]),m,.016,.010,5); limb(V,F,m,e,.010,.004,5); tips+=[m,e,(m+e)/2]
    nf=len(F); H=[0]*len(V); Q=[0]*len(V)
    for t in tips: leaves(V,F,H,Q,t,high*.27,n//len(tips),s,r,.8)
    return mesh(name,V,F,mats,[0]*nf+[1]*(len(F)-nf),H,Q)
def tree(name,mats,seed,kind,high=9.,n=15000):
    """neem (round, dense), babul (flat, thin crown of the dry land), palm (bare stem, fans)"""
    r=np.random.default_rng(seed); V=[];F=[]; tips=[]
    if kind=='palm':
        p=np.zeros(3); lean=r.normal(0,.04,2); k=12
        for i in range(k): q=p+[lean[0]*high/k*i*.3,lean[1]*high/k*i*.3,high/k]; limb(V,F,p,q,.165-.05*i/k,.16-.05*i/k,9); p=q
        nf=len(F); H=[0]*len(V); Q=[0]*len(V)
        for i in range(34):      # stiff fans on short stalks
            a=r.uniform(0,6.28); e=r.uniform(-.7,1.35); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); c=p+d*r.uniform(.7,1.05); s=np.cross(d,[0,0,1.]); s/=np.linalg.norm(s); up=np.cross(s,d); q=r.random(); j0=len(V); V+=[p,c+s*.02,c-s*.02]; H+=[.3]*3; Q+=[q]*3; F.append((j0,j0+1,j0+2))
            for b in np.linspace(-1.35,1.35,19): g=d*math.cos(b)+s*math.sin(b); l=.95*(1-.18*abs(b)); w=np.cross(g,up)*.035; j=len(V); V+=[c,c+g*l*.55+w,c+g*l+[0,0,-.12*l],c+g*l*.55-w]; H+=[.4,.6,1,.6]; Q+=[q]*4; F.append((j,j+1,j+2,j+3))
        return mesh(name,V,F,mats,[0]*nf+[1]*(len(F)-nf),H,Q)
    flat=kind=='babul'
    def grow(p,d,l,rad,k):
        q=p+d*l; m=(p+q)/2+r.normal(0,.05*l,3); limb(V,F,p,m,rad,rad*.86); limb(V,F,m,q,rad*.86,rad*.70)
        if k<=1: tips.append(q)
        if k==0: return
        for _ in range(3 if k<4 else 4):
            e=d+r.normal(0,.62,3)*[1,1,.45]+([0,0,-.12] if flat and k<3 else [0,0,.10]); e/=np.linalg.norm(e); grow(q,e,l*r.uniform(.62,.86),rad*.60,k-1)
    grow(np.array([0,0,-.3]),np.array([r.normal(0,.08),r.normal(0,.08),1.]),high*(.30 if flat else .27),high*.028,4); nf=len(F); H=[0]*len(V); Q=[0]*len(V)
    for t in tips: leaves(V,F,H,Q,t,high*(.085 if flat else .115),max(4,n//len(tips)),.085 if flat else .13,r,.42 if flat else .85)
    return mesh(name,V,F,mats,[0]*nf+[1]*(len(F)-nf),H,Q)
def scatter(kinds,P,size,seed=0,tilt=.10):
    """copies of the plants at the points P, each turned, tilted a little, of the given size"""
    r=np.random.default_rng(seed); P=np.asarray(P,float); size=np.broadcast_to(size,len(P)); w=r.integers(0,len(kinds),len(P)); O=[]
    for i,o in enumerate(kinds):
        k=np.where(w==i)[0]
        if not len(k): continue
        a=r.uniform(0,6.283,len(k)); n=np.c_[r.normal(0,tilt,(len(k),2)),np.ones(len(k))]; n/=np.linalg.norm(n,axis=1)[:,None]; x=np.c_[np.cos(a),np.sin(a),0*a]; x-=n*(x*n).sum(1)[:,None]; x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(n,x); s=size[k][:,None]*.5; V=np.stack([P[k]-x*s-y*s,P[k]+x*s-y*s,P[k]+x*s+y*s,P[k]-x*s+y*s],1).reshape(-1,3); me=bpy.data.meshes.new('place'); me.from_pydata(V.tolist(),[],[(4*j,4*j+1,4*j+2,4*j+3) for j in range(len(k))]); q=common.link(bpy.data.objects.new('place',me)); q.instance_type='FACES'; q.use_instance_faces_scale=True; q.show_instancer_for_render=False; q.show_instancer_for_viewport=False
        c=common.link(bpy.data.objects.new(o.name,o.data)); c.parent=q; O.append(q)
    return O
def patch(P,seed,f):
    """0..1, grass stands in patches"""
    import ruin; P=np.c_[P,np.zeros(len(P))] if P.shape[1]==2 else P*[1,1,0]; return np.clip(.5+.75*ruin.noise3(P,seed,f,2),0,1)
class Plants:
    def __init__(s,sun,cfg,dist):
        G=leafmat('grass',((.20,.215,.055),(.34,.27,.085)),sun,cfg,dist,(.62,.43,.16)); L=leafmat('leaf',((.055,.095,.025),(.12,.15,.040)),sun,cfg,dist,trans=.35); D=leafmat('dryleaf',((.13,.135,.045),(.24,.19,.070)),sun,cfg,dist,trans=.35); B=barkmat(sun,cfg,dist)
        s.tall=[tuft('tall%d'%i,G,i,52,.62,.13,.55) for i in range(4)]; s.short=[tuft('short%d'%i,G,20+i,40,.20,.10,.8,.0034) for i in range(3)]; s.trod=[tuft('trod%d'%i,G,40+i,26,.13,.10,.7,.0032,1.) for i in range(3)]; s.bush=[bush('bush%d'%i,[B,(L,D,L)[i]],60+i,(.9,.75,1.15)[i]) for i in range(3)]; s.neem=[tree('neem%d'%i,[B,L],70+i,'neem',10.,34000) for i in range(2)]; s.babul=[tree('babul%d'%i,[B,D],80+i,'babul',6.5,20000) for i in range(2)]; s.palm=[tree('palm%d'%i,[B,L],90+i,'palm',9.5) for i in range(2)]
def grown(sun,cfg,dist,through=.62):
    """the leafy trees of scenes 3 and 11 (ground.py) in this light, for scene 9: warm green, the sun shines through the rim; a leaf without close neighbours is taken away, so none floats in the sky, and the crown is opened a little. Gives (round crowns, flat crowns)"""
    import ground; from scipy.spatial import cKDTree
    N=NT(bpy.data.materials.new('foliage')); r=N.add('ShaderNodeObjectInfo').outputs['Random']; c=N.add('ShaderNodeHueSaturation',{'Hue':N.rng(r,0,1,.484,.504),'Saturation':N.rng(r,0,1,.95,1.15),'Value':N.rng(N.math('FRACT',N.math('MULTIPLY',r,13.7)),0,1,1.45,1.75),'Color':N.mix(1,N.attr('c').outputs[0],(1.22,1.05,.80),'MULTIPLY')}).outputs[0]
    N.out(world.haze(N,N.add('ShaderNodeMixShader',{0:through,1:N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55,'Specular IOR Level':.3}),2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.9,1.7,.75),'MULTIPLY')})}),sun,cfg,dist))
    def one(kind,seed,size):
        V,F,C=ground.tree(kind,seed); C=C*((.46,.66,.60) if kind=='babul' else 1); n=ground.TREES[kind]['n']; L=V[-4*n:].reshape(n,4,3); m=L.mean(1); d=cKDTree(m).query(m,13)[0][:,12]; l=ground.TREES[kind]['l']; keep=np.ones(len(F),bool); keep[-n:]=(d<min(1.5*np.median(d),1.6*l))&(np.random.default_rng(seed).random(n)<.72); print('tree',kind,seed,'leaves taken away',int((~keep).sum()),'of',n)
        import field; return bpy.data.objects.new('%s%d_'%(kind,seed),field.mesh(kind,np.asarray(V)*size,F[keep],[N.m],False,c=C))
    return [one('neem',1,.85),one('neem',2,.9),one('neem',3,.85)],[one('babul',1,1.),one('babul',2,1.)]
