"""Evening field: low sun, haze, dry earth. The haze colour is one formula for sky and far things, so they melt together."""
import bpy, math
import numpy as np
from mathutils import Vector
from skin import NT
import common
def sky_nodes(N,d,sun,cfg):
    """colour of the hazy air in direction d"""
    s=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs; el=N.math('MAXIMUM',s[2],0); dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(sun)},operation='DOT_PRODUCT').outputs[1],0)
    hz=cfg.get('haze',(.80,.63,.43)); top=cfg.get('top',(.34,.44,.56)); c=N.mix(N.rng(el,.0,.55,0,1,True),hz,top); away=N.rng(dt,.0,.85,1,0,True); c=N.mix(N.math('MULTIPLY',away,.40),c,(.46,.44,.43))
    g1=N.math('POWER',dt,6); g2=N.math('POWER',dt,60); g3=N.math('POWER',dt,900)
    c=N.mix(1,c,N.mix(1,(1.0,.66,.34),N.math('MULTIPLY',g1,.75),'MULTIPLY'),'ADD'); c=N.mix(1,c,N.mix(1,(1.0,.80,.52),N.math('MULTIPLY',g2,1.3),'MULTIPLY'),'ADD'); return N.mix(1,c,N.mix(1,(1,.9,.7),N.math('MULTIPLY',g3,5),'MULTIPLY'),'ADD')
def world(sun_dir,cfg):
    w=bpy.data.worlds.new('evening'); bpy.context.scene.world=w; N=NT(w); d=N.add('ShaderNodeTexCoord').outputs[0]; cl=N.noise(N.scale(d,(1,1,5)),3.2,6,.6); c=sky_nodes(N,d,sun_dir,cfg); c=N.mix(N.rng(cl,.48,.72,0,.22),c,(1.0,.88,.74))
    b=N.add('ShaderNodeBackground',{0:c,1:cfg.get('sky',.85)}); o=N.add('ShaderNodeOutputWorld'); N.set(o,0,b); return w
def haze(N,shader,sun_dir,cfg,D):
    """shader seen through D metres of haze (camera rays only)"""
    cam=N.add('ShaderNodeCameraData').outputs[2]; f=N.math('SUBTRACT',1,N.math('EXPONENT',N.math('DIVIDE',N.math('MAXIMUM',N.math('SUBTRACT',cam,cfg.get('from',2.4)),0),-D))); inc=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeNewGeometry').outputs[4],1:(-1,-1,-1)},operation='MULTIPLY').outputs[0]
    dd=N.add('ShaderNodeVectorMath',{0:inc,1:(1,1,0)},operation='MULTIPLY').outputs[0]; dd=N.add('ShaderNodeVectorMath',{0:dd},operation='NORMALIZE').outputs[0]
    e=N.add('ShaderNodeEmission',{0:sky_nodes(N,dd,sun_dir,cfg),1:cfg.get('sky',.85)}); f=N.math('MULTIPLY',f,N.add('ShaderNodeLightPath').outputs[0]); return N.add('ShaderNodeMixShader',{0:f,1:shader,2:e})
def ground(sun_dir,cfg):
    N=NT(bpy.data.materials.new('earth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; n=N.noise(P,.8,6,.6); n2=N.noise(P,9,7,.65); n3=N.noise(P,90,5,.7); cr=N.add('ShaderNodeTexVoronoi',{'Vector':N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':6,'Detail':4}).outputs[1],(.12,)*3)},operation='ADD').outputs[0],'Scale':7},feature='DISTANCE_TO_EDGE').outputs[0]
    crk=N.math('MULTIPLY',N.rng(cr,0,.035,1,0,True),N.rng(n,.45,.62)); c=N.mix(N.rng(n,.3,.7),(.27,.165,.090),(.42,.29,.175)); c=N.mix(N.rng(n2,.4,.7,0,.6),c,(.20,.12,.065)); c=N.mix(N.rng(n3,.52,.75,0,.6),c,(.50,.38,.25)); c=N.mix(N.math('MULTIPLY',crk,.7),c,(.07,.04,.025))
    h=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',n2,.7),N.math('MULTIPLY',n3,.22)),N.math('MULTIPLY',crk,.5)); b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Normal':N.bump(h,.030,.9),'Specular IOR Level':.2}); N.out(haze(N,b,sun_dir,cfg,cfg.get('dist',17)))
    bpy.ops.mesh.primitive_plane_add(size=1600); g=bpy.context.object; g.name='ground'; g.data.materials.append(N.m)
    # stones and dry grass near him
    rng=np.random.default_rng(3); R=NT(bpy.data.materials.new('stone')); q=R.noise(R.add('ShaderNodeTexCoord').outputs[3],40,6,.65); R.out(haze(R,R.add('ShaderNodeBsdfPrincipled',{'Base Color':R.mix(q,(.16,.10,.06),(.44,.33,.22)),'Roughness':.95,'Normal':R.bump(q,.01,.8)}),sun_dir,cfg,cfg.get('dist',17)))
    V=[];F=[]
    for i in range(1500):
        rr=.35+7*rng.random()**1.3; a=rng.random()*6.28; r=.0025+.018*rng.random()**5; c0=np.array([rr*np.cos(a),rr*np.sin(a),r*.25]); k=len(V); 
        u=np.array([(0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,-1),(.7,.7,.4),(-.7,.7,.3),(-.7,-.7,.45),(.7,-.7,.35)],float); u*=rng.uniform(.6,1.2,(10,3)); from scipy.spatial import ConvexHull; h=ConvexHull(u); 
        ce=u.mean(0)
        for s in h.simplices: 
            if np.dot(np.cross(u[s[1]]-u[s[0]],u[s[2]]-u[s[0]]),u[s[0]]-ce)<0: s=s[::-1]
            F.append(tuple(k+int(x) for x in s))
        V+=[tuple(c0+r*x) for x in u]
    me=bpy.data.meshes.new('stones'); me.from_pydata(V,[],F); me.materials.append(R.m); common.link(bpy.data.objects.new('stones',me))
    import hair
    T=[];rad=[]
    for i in range(cfg.get('tufts',46)):
        rr=.8+9*rng.random()**.9; a=rng.random()*6.28; c0=np.array([rr*np.cos(a),rr*np.sin(a),0]); n=rng.integers(25,80); sc=rng.uniform(.5,1.3); az=rng.random(n)*6.28; le=rng.uniform(.06,.24,n)*sc; op=rng.uniform(.1,.75,n); t=np.linspace(0,1,7)[None,:,None]; d=np.stack([np.cos(az),np.sin(az),0*az],1)[:,None]; base=c0+np.c_[rng.normal(0,.02,(n,2)),np.zeros(n)]
        T.append(base[:,None]+d*(op*le)[:,None,None]*t**1.8+np.array([0,0,1.])*(le[:,None,None]*(t-.25*op[:,None,None]*t**2))); rad.append(rng.uniform(.0005,.0013,n))
    M=NT(bpy.data.materials.new('drygrass')); i=M.add('ShaderNodeHairInfo'); col=M.mix(i.outputs['Random'],(.30,.21,.09),(.56,.44,.22)); M.out(haze(M,M.add('ShaderNodeMixShader',{0:.4,1:M.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.6}),2:M.add('ShaderNodeBsdfTranslucent',{0:col})}),sun_dir,cfg,cfg.get('dist',17))); hair.curves('grass',np.concatenate(T),np.concatenate(rad),M.m,.2); return g
def sun(d,e=4.2,col=(1,.74,.46),angle=1.2): 
    o=common.light('SUN',e,col,tuple(Vector(d)*50),(0,0,0),math.radians(angle)); return o

def veil(mats,sun_dir,cfg):
    """puts the same haze before every material of the men, so that those farther away grow pale"""
    for m in mats:
        N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; o=next(n for n in N.n if n.type=='OUTPUT_MATERIAL'); l=o.inputs[0].links[0].from_socket; N.set(o,0,haze(N,l,sun_dir,cfg,cfg.get('dist',17)).outputs[0])

def trees(sun_dir,cfg,n=26):
    """bare thorn trees and a low rise far off, only shadows in the haze"""
    rng=np.random.default_rng(9); N=NT(bpy.data.materials.new('far')); N.out(haze(N,N.add('ShaderNodeBsdfDiffuse',{0:(.045,.034,.022)}),sun_dir,cfg,cfg.get('dist',17)*3.4)); V=[];F=[]
    def seg(a,b,r0,r1):
        d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[.3,.9,.2]); u/=np.linalg.norm(u); w=np.cross(d,u); k=len(V)
        for p,r in ((a,r0),(b,r1)):
            for i in range(5): V.append(tuple(p+r*(math.cos(i*1.2566)*u+math.sin(i*1.2566)*w)))
        F.extend((k+i,k+(i+1)%5,k+5+(i+1)%5,k+5+i) for i in range(5))
    def leaf(p,s): 
        k=len(V); a=rng.normal(0,1,(3,3)); V.extend(tuple(p+s*x) for x in a); F.append((k,k+1,k+2))
    def grow(p,d,l,r,k,sz=1.4):
        q=p+d*l; seg(p,q,r,r*.7)
        if k<=2:
            for _ in range(46): leaf(p+(q-p)*rng.random()+rng.normal(0,.34,3)*sz,.055*sz)
        if k==0: return
        for _ in range(3): e=d+rng.normal(0,.55,3)+[0,0,.08]; e/=np.linalg.norm(e); grow(q,e,l*rng.uniform(.6,.85),r*.62,k-1)
    for i in range(n): a=i/n*6.283+rng.uniform(-.1,.1); R=rng.uniform(48,110); sc_=rng.uniform(.9,1.7); grow(np.array([R*math.cos(a),R*math.sin(a),-.1]),np.array([rng.normal(0,.12),rng.normal(0,.12),1.]),1.35*sc_,.17*sc_,4)
    a=np.linspace(0,6.283,240,endpoint=False); k=len(V); h=7+4*np.sin(a*3+1)+2.5*np.sin(a*7+2)+1.2*np.sin(a*17); 
    for x,y in zip(a,h): V+= [(260*math.cos(x),260*math.sin(x),-1),(260*math.cos(x),260*math.sin(x),max(1.5,y))]
    F+=[(k+2*i,k+2*((i+1)%240),k+2*((i+1)%240)+1,k+2*i+1) for i in range(240)]
    me=bpy.data.meshes.new('far'); me.from_pydata(V,[],F); me.materials.append(N.m); common.link(bpy.data.objects.new('far',me))
