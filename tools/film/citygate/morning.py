"""The life of the morning in the great street: near the eye the finished figures of the village shot (woman with a water pot, keeper with his bullock, calculated cloth), guards who stand aside, people at the stalls, cows that rest; farther off simpler people.
Everybody walks on a lane of his own (see LANES), so nobody meets a stall, goods on the ground or another person."""
import sys,math,numpy as np
_a=list(sys.argv); sys.argv=['opening_village','draw','.','0']; import opening_village as VI; sys.argv=_a
import opening_army as OA,opening_women as OW,opening_land as LA
from opening_people import Man,lin3,J
from opening_film import *
from opening_elephant import Skin
V3=lambda x,y,z: np.array((x,y,z),float); R=math.radians; FPS=24

_kept=VI.KEPT
def long_(key,box={}):
    """The cloths are worked out for four seconds; three strides later everything comes again, so they go on without a jump."""
    if key not in box: P=_kept(key); n=81 if key in ('wrap','loin') else 79; box[key]=np.array([P[k] if k<n else (lambda j: P[j]*min(1,j/8)+P[min(j+n,len(P)-1)]*(1-min(1,j/8)) if j<8 else P[j])(k%n) for k in range(260)])
    return box[key]
VI.KEPT=long_
OX=(29.5,.35); VI.ox_at=lambda v: lambda t: (OX[0]-v*t,OX[1],180.)


class Later:
    """Somebody who began his way some pictures earlier."""
    def __init__(s,who,n): s.w,s.n=who,n
    def to(s,k): s.w.to(k+s.n)


def dye(L,cols):
    """Other colours for the same cloth."""
    import bpy
    for m,c in zip(L,cols):
        q=m.m.o.data.materials[0].copy(); m.m.o.data.materials[0]=q; n=Mat.__new__(Mat); n.m,n.N,n.L=q,q.node_tree.nodes,q.node_tree.links
        for b in [x for x in n.N if x.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]:
            i=b.inputs[0]
            if i.links: src=i.links[0].from_socket; h=n.N.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value,h.inputs['Saturation'].default_value,h.inputs['Value'].default_value=c; n.L.new(src,h.inputs['Color']); n.L.new(h.outputs[0],i)


def big_head(m,k):
    """A child: a larger head on a small body."""
    h=J.index('head'); c=V3(-.01,0,1.50); P=[]
    for n,V,F,W,q,col in m.parts: w=np.asarray(W)[:,h:h+1]; P.append((n,(V+(V-c)*w*(k-1)).astype(np.float32),F,W,q,col))
    m.parts=P; m.skins=[Skin(V*m.size,W) for _,V,F,W,_,_ in P]


class Resting(VI.Beast):
    """A cow that lies: belly and legs on the ground."""
    def at(s,k): P=VI.Beast.at(s,k).copy(); P[:,2]-=np.percentile(P[:,2],6)+.015; return P


class Stander:
    """Quietly on both feet: weight, head and hands move a little. hands as in opening_women.stand."""
    def __init__(s,m,seed,hands=None,look=0.,th=None,hold=None): s.m,s.q,s.h,s.l,s.th,s.hold=m,seed,hands,look,th,hold
    def static(s): return [dict(name=n,F=F,mat=q,rest=V,col=c) for n,V,F,W,q,c in s.m.parts]+(s.th.static() if s.th else [])
    def at(s,k): B=OW.stand(s.m,k/FPS+s.q,look=s.l,hands=s.h,seed=s.q); return s.m.mesh(B)+(s.th.at({'spear':s.m.grip(B,-1,(.03,-.02,1))}) if s.th else [])


def put(T,x,y,z,deg,k=1.):
    from mathutils import Matrix
    c,s=math.cos(R(deg))*k,math.sin(R(deg))*k
    for o in T.ob: o.matrix_world=Matrix(((c,-s,0,x),(s,c,0,y),(0,0,k,z),(0,0,0,1)))


def people(CITY,rise,lean=False):
    """Everybody who is in the street; gives things with .to(picture)."""
    g=np.random.RandomState(16); M=VI.stuffs(); E=[]; r=lambda x: float(rise(x))
    # two women with pots: one goes down the street, one comes towards the gate
    a=VI.Woman_(M); a.f.place=lambda t: (13.2,2.68,0.); b=VI.Woman_(M); b.f.place=lambda t: (39.,-2.70,180.); dye(b.L,((.60,.9,1.05),(.44,.75,1.1))); E+=[Later(a,0),Later(b,31)]
    ox=VI.Ox(lambda t: VI.ox_at(ox.v)(t),M); k,cl=VI.the_keeper(M,ox.v); E+=[ox,k,*cl,VI.Lead(ox.ring,lambda j: k.fist(j,-1),M['rope'],1.05)]
    # guards who have stepped aside behind the gate
    for i,sy in enumerate((1,-1)):
        m=Man('spear',61+i,.0125); keep=[j for j,e in enumerate(m.parts) if e[0]!='legs']; m.parts=[m.parts[j] for j in keep]; m.skins=[m.skins[j] for j in keep]; th=OA.Things(); OA.spear(th,'spear',2.35,np.random.RandomState(i),.95); T=LA.Troupe(Stander(m,i*1.7,{-1:((.20,-.27,1.06),(-.5,.5,-.5)),1:((.06,.25,.86),(-1,.25,-.1))},0,th),M,'guard%d'%i); put(T,7.2,sy*4.95,.0,-90 if sy>0 else 90); E.append(T)
    # people at the stalls: they look at the goods or talk
    for i,(x,y,d,w) in enumerate(((15.2,3.68,78,1),(21.0,-3.68,-95,0),(24.6,3.70,100,0),(25.3,3.66,86,2),(33.6,-3.68,-82,1),(36.4,3.68,95,0),(42.2,-3.66,-90,1),(47.5,3.68,84,0),(28.8,5.75,-88,0),(21.8,-5.8,92,0),(34.9,5.8,-95,1))):
        m=OW.Woman(70+i,.014,OW.DRESS[i%4],veil=True) if w==1 else CITY.long_cloth()('mahout',90+i,.014); z=1.
        if w!=1: keep=[j for j,e in enumerate(m.parts) if e[0]!='legs']; m.parts=[m.parts[j] for j in keep]; m.skins=[m.skins[j] for j in keep]
        if w==2: big_head(m,1.28); z=.64
        h={1:((.24,.12,1.10),(-.5,.7,-.4)),-1:((.22,-.15,1.02),(-.5,.7,-.4))} if i%3==0 else {1:((.05,.24,.86),(-1,.25,-.1)),-1:((.30,-.12,1.18),(-.4,.8,-.4))} if i%3==1 else None; T=LA.Troupe(Stander(m,i*2.3,h,(0,16,-18)[i%3]),M,'shop%d'%i); put(T,x,y,.0,d,z); E.append(T)
    # cows that rest on the grass beside the road
    B_=VI.beasts_(); coat=VI.coat_()
    for i,(x,y,d) in enumerate(((10.4,5.7,215.),(10.9,-5.9,140.))):
        L=B_.moves_beasts.COW_LIE; E.append(Resting('ox',1.30,(lambda i: lambda t: L[(0,1)[i%2]])(i),(lambda q: lambda t: q)((x,y,d)),coat))
    # walkers: each lane has its own direction; y keeps clear of stalls, goods and the bullock
    LANES=[(2.68,0,[22.5+9.2*q for q in range(32)]),(-2.70,180,[47.+10.1*q for q in range(28)]),(.75,0,[44.+13.*q for q in range(20)]),(-.75,180,[57.+12.*q for q in range(20)])]
    N=6 if lean else 14; W=[LA.Troupe(CITY.Walker(i,1.0+.05*(i%3)),M,'walk%d'%i) for i in range(N)]; E+=W; used=set(); n=0
    for y,d,X in LANES:
        for q,x in enumerate(X):
            if x>95 and g.rand()<.35 or x>290: continue
            i=(n*5+int(y>0)*3)%N; n+=1; x+=g.uniform(-2.2,2.2); yy=y+g.uniform(-.14,.14)
            if i not in used: used.add(i); put(W[i],x,yy,r(x),d+g.uniform(-1,1)); continue
            from mathutils import Matrix
            for o in W[i].ob: c,s=math.cos(R(d)),math.sin(R(d)); CITY.again(o,((c,-s,0,x),(s,c,0,yy),(0,0,1,r(x)),(0,0,0,1)))
    print('people in the street',n+18,flush=True); return E
