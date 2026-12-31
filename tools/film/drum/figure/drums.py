"""The pair of great kettle drums (nagara): beaten copper bowls, hide laced with cord, wooden rings to stand on; and the sticks."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from skin import NT
import common, gun, fabric
def copper():
    N=NT(bpy.data.materials.new('copper')); P=N.add('ShaderNodeTexCoord').outputs[3]
    v=N.add('ShaderNodeTexVoronoi',{'Vector':P,'Scale':46,'Randomness':.85},feature='SMOOTH_F1'); d=v.outputs[0]; n=N.noise(P,9,6,.62); n2=N.noise(P,120,6,.65); drip=N.noise(N.scale(P,(14,14,1.6)),1,5,.6)
    c=N.mix(N.rng(n,.35,.68),(.40,.135,.055),(.66,.27,.12)); c=N.mix(N.rng(d,.25,.60,0,.45),c,(.16,.055,.028)); old=N.math('MULTIPLY',N.rng(drip,.50,.66,0,1,True),.75); c=N.mix(old,c,(.055,.030,.020)); green=N.math('MULTIPLY',N.rng(n2,.60,.72,0,1,True),N.rng(drip,.52,.62)); c=N.mix(N.math('MULTIPLY',green,.55),c,(.10,.20,.15))
    wear=N.rng(N.add('ShaderNodeNewGeometry').outputs[7],.51,.56,0,.8,True); c=N.mix(wear,c,(.85,.45,.25))
    r=N.math('ADD',.24,N.math('ADD',N.math('MULTIPLY',old,.32),N.math('MULTIPLY',n2,.18))); h=N.math('ADD',N.math('MULTIPLY',d,1.),N.math('MULTIPLY',n2,.10))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':N.math('SUBTRACT',1,N.math('MULTIPLY',green,.8)),'Roughness':r,'Normal':N.bump(h,.0045,.55)})); return N.m
def hide(R):
    """old skin: pale, stained by hands, dark and polished where the sticks fall, fine veins; light goes a little into it. Object space, middle = 0"""
    N=NT(bpy.data.materials.new('hide')); P=N.add('ShaderNodeTexCoord').outputs[3]; sp=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; rr=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',sp[0],sp[0]),N.math('MULTIPLY',sp[1],sp[1])))
    a=N.noise(P,5,7,.62,.6); b=N.noise(P,38,6,.68); fine=N.noise(P,420,4,.7); vein=N.add('ShaderNodeTexVoronoi',{'Vector':N.add('ShaderNodeVectorMath',{0:P,1:N.scale(N.add('ShaderNodeTexNoise',{'Vector':P,'Scale':7,'Detail':4}).outputs[1],(.09,)*3)},operation='ADD').outputs[0],'Scale':9},feature='DISTANCE_TO_EDGE').outputs[0]; ve=N.math('MULTIPLY',N.rng(vein,0,.030,1,0,True),N.rng(a,.45,.62))
    c=N.mix(N.rng(a,.32,.70),(.46,.315,.18),(.255,.150,.078)); c=N.mix(N.rng(b,.45,.70,0,.75),c,(.15,.080,.040)); c=N.mix(N.math('MULTIPLY',ve,.6),c,(.24,.12,.07))
    hit=N.math('MULTIPLY',N.rng(N.math('ADD',rr,N.math('MULTIPLY',N.math('SUBTRACT',b,.5),.10)),.05,.19,1,0,True),.88); c=N.mix(hit,c,(.105,.060,.034)); edge=N.rng(rr,R*.84,R,0,.6,True); c=N.mix(edge,c,(.17,.095,.05))
    scr=N.noise(N.scale(P,(1,.045,1)),260,3); r=N.math('SUBTRACT',N.math('ADD',.50,N.math('MULTIPLY',b,.25)),N.math('MULTIPLY',hit,.14)); h=N.math('ADD',N.math('ADD',N.math('MULTIPLY',fine,.25),N.math('MULTIPLY',b,.9)),N.math('ADD',N.math('MULTIPLY',ve,.5),N.math('MULTIPLY',scr,.2)))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':r,'Normal':N.bump(h,.0009,.7),'Subsurface Weight':.18,'Subsurface Radius':(1,.45,.2),'Subsurface Scale':.004})); return N.m
def drum(name,R,mats,seed=0,dent=0.,k=36,floor=1.2):
    """middle of the skin at 0, looking up. dent(metres): how far the skin is pushed in this moment, waves run out from the blow"""
    cu,hi,co,le=mats; rng=np.random.default_rng(seed); O=[]; e=bpy.data.objects.new(name,None); common.link(e); n=160; ph=np.linspace(0,2*np.pi,n,endpoint=False)
    ring=lambda r,z,w=None: np.c_[np.cos(ph)*(r+(w if w is not None else 0)),np.sin(ph)*(r+(w if w is not None else 0)),np.full(n,z) if np.ndim(z)==0 else z]
    # bowl: from the rim down to a small flat foot
    t=np.linspace(0,1,44); H=R*1.18; prof=[(R*.985*np.cos(x*np.pi/2)**.62+R*.16*x,-.012-H*np.sin(x*np.pi/2)**1.05) for x in t]; wob=fabric.Noise1(rng,6); O.append(gun.loft('bowl',[ring(r,z,.0016*wob(ph+z*6)) for r,z in prof],cu,uvscale=1))
    O.append(gun.tube('rim',np.vstack([ring(R*.992,-.030),ring(R*.992,-.030)[:1]]),.0085,cu,16)); O.append(gun.tube('band',np.vstack([ring(R*.90,-H*.55),ring(R*.90,-H*.55)[:1]])*[1,1,1],.006,gun.brass('band',False),14))
    # skin: over the edge and down to the lacing line, scalloped between the cords
    m=90; rad=np.linspace(0,1,m); wave=lambda r: -dent*np.exp(-(r/.42)**2)+dent*.10*np.cos(r*26)*np.exp(-r*1.5); S=[ring(max(R*x*.985,1e-4),wave(x)*(1-x**6)) for x in rad]; sc=.5+.5*np.cos(ph*k)
    for u in np.linspace(0,1,14)[1:]: a=min(1,u*3)*np.pi/2; dz=-.010*(1-np.cos(a))-max(0,u-.33)*(.075+.030*sc); S.append(np.c_[np.cos(ph)*(R*.985+.014*np.sin(a)+.0015*wob(ph*2)),np.sin(ph)*(R*.985+.014*np.sin(a)+.0015*wob(ph*2)),dz*np.ones(n)])
    o=gun.loft('hide',S,hi,cap=False); mo=o.modifiers.new('t','SOLIDIFY'); mo.thickness=.0022; mo.offset=1; O.append(o)
    # roll of hide with a cord through it, lacing in zigzag down to a ring of rope
    O+=gun.rope('hoop',np.vstack([ring(R+.012,-.018),ring(R+.012,-.018)[:1]]),.0062,co)
    z1,z2=-.072,-H*.62; r2=float(np.interp(-z2,[-b for _,b in prof],[a for a,_ in prof]))+.010; O+=gun.rope('low',np.vstack([ring(r2,z2),ring(r2,z2)[:1]]),.0085,co)
    pt=[]
    for i in range(k):
        for a,(r,z) in ((2*np.pi*i/k,(R+.017,z1)),(2*np.pi*(i+.5)/k,(r2+.008,z2))): pt.append((a,r,z))
    pt.append((2*np.pi,)+pt[0][1:]); L=[]
    for (a0,r0,q0),(a1,r1,q1) in zip(pt[:-1],pt[1:]):
        for x in np.linspace(0,1,9)[:-1]: q=q0+(q1-q0)*x; r=max(r0+(r1-r0)*x,float(np.interp(-q,[-b for _,b in prof],[a for a,_ in prof]))+.007); a=a0+(a1-a0)*x; L.append((np.cos(a)*r,np.sin(a)*r,q))
    O+=gun.rope('lace',np.array(L+L[:1]),.0036,co,strands=2)
    # carrying rings of iron
    ir=gun.iron('ring_iron',.6)
    for a in (.4,2.6,4.5): c=np.array([np.cos(a),np.sin(a),0.]); s=np.array([-np.sin(a),np.cos(a),0.]); w=np.linspace(0,2*np.pi,40); O.append(gun.tube('ring',c*(R*.965+.014)+np.array([0,0,-H*.42])+s*(np.sin(w)*.034)[:,None]+(c*.35+np.array([0,0,1.]))*(np.cos(w)*.034-.03)[:,None],.0048,ir,12))
    # wooden stand
    wd=gun.wood(); O.append(gun.tube('stand',np.vstack([ring(R*.70,-H*.93),ring(R*.70,-H*.93)[:1]]),.035,wd,20))
    for a in np.linspace(0,2*np.pi,5)[:-1]+.5: c=np.array([np.cos(a),np.sin(a),0.]); O.append(gun.tube('leg',[c*R*.70+np.array([0,0,-H*.9]),c*R*.86+np.array([0,0,-floor])],[.024,.030],wd,16))
    for o in O: o.parent=e
    return e
def stick(g,s,ln,mat,le):
    """turned hard wood, bound with leather at the grip, thick rounded head; g grip, s way it points, ln from the grip to the middle of its head"""
    s=np.array(s); g=np.array(g); t=np.array([-.095,-.088,-.06,.03,.07,.16,ln-.075,ln-.045,ln-.02,ln,ln+.018,ln+.027,ln+.0285]); r=np.array([.004,.0115,.0125,.0118,.0112,.0108,.0118,.0145,.0195,.0215,.0175,.0085,.001]); q=np.linspace(t[0],t[-1],160); rr=np.interp(q,t,r); k=np.ones(5)/5; rr[2:-2]=np.convolve(rr,k,'valid')
    O=[gun.tube('stick',g+q[:,None]*s,rr,mat,32)]; u=np.cross(s,[.2,.3,.9]); u/=np.linalg.norm(u); w=np.cross(s,u); a=np.linspace(0,2*np.pi*15,700); O.append(gun.tube('grip',g+np.linspace(-.075,.062,700)[:,None]*s+.0128*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w),.0026,le,8)); return O
