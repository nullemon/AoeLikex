"""The people of the field of two thousand years (trailer 8, part B): six centuries, ours warm, the others cold.
    python cast8.py            makes all that is missing, four at a time -> HERO_TMP/c8_<name>.npz       python cast8.py <name>   one of them
Bodies are those of tools/blender/opening_*.py; stances, arms, bows, guns, chariots and the colours are made here. Every figure: points for each moment (u2), faces, colour, stuff (as in host.py); _p = pictures from one moment to the next, _n = loop length in pictures."""
import sys,os,math,time,subprocess; H_=os.path.dirname(os.path.abspath(__file__)); D_=os.path.join(H_,'..','..'); sys.path[:0]=[D_,os.path.join(D_,'..','..','blender')]
import numpy as np, host
import opening_army as OA, opening_people as OP, opening_horse as HO, opening_elephant as OE
from opening_elephant import V3,move,rot,about
TMP=host.TMP; lin=OP.lin3; FPS=24.
WARM=dict(tunic=('#b23a1c','#d08a22','#e0c48a','#9c2a18','#c9651f','#e6d2a4','#7e2a16'),legs=('#d9c69a','#c2a566','#e4d6b4'),turban=('#d8401c','#f09a1c','#e8d9ac','#b8281c','#e2761c'),sash=('#8a1f14','#d89a22','#6a1a14'))
COLD=dict(tunic=('#3d5068','#5c6b7a','#8c98a2','#2c3c52','#46585e','#727f8c','#2e4650'),legs=('#8e979c','#5f6a74','#a4abad'),turban=('#2b4566','#9aa5ac','#3c4d5c','#22344a','#6c8090'),sash=('#26384e','#5c6c78','#1c2632'))
def side(w): OP.CLOTH.clear(); OP.CLOTH.update(WARM if w else COLD)
def recolour(m,rule):
    P=[]
    for n,V,F,W,mat,c in m.parts:
        r=rule(n) if callable(rule) else rule.get(n)
        if r: col,mm=r; c=np.array(c,float); k=c.mean(1,keepdims=True)/max(c.mean(),1e-6); c=(lin(col) if isinstance(col,str) else np.asarray(col))*np.clip(k,.4,1.8); mat=mm or mat
        P.append((n,V,F,W,mat,c))
    m.parts=P
def drop(m,names):
    k=[i for i,p in enumerate(m.parts) if p[0] not in names]; m.parts=[m.parts[i] for i in k]; m.skins=[m.skins[i] for i in k]
def bare(m):
    """chest and legs bare, a cloth about the hips: the old centuries"""
    sk=[p for p in m.parts if p[0]=='body'][0][5].mean(0); recolour(m,{'legs':(tuple(sk*.95),'skin')})
def stand(m,feet,yaw=0.,down=.03,lean=0.,twist=0.,nod=0.,look=0.,at=(0,0),tilt=0.):
    """on his two feet; feet {1:(x,y,turn),-1:...}; then hands with reach()"""
    z=m.size; root=move((at[0],at[1],-down*z))@about((0,0,.95*z),rot('z',yaw),rot('y',tilt)); B=m.spine(root,lean,twist,nod,look)
    for k,sd in (('L',1),('R',-1)):
        x,y,a=feet[sd][:3]; lift,pitch=(feet[sd]+(0,0))[3:5] if len(feet[sd])>3 else (0,0); an=V3(OP.A0[0],OP.A0[1]*sd,OP.A0[2])*z; f=move((x,y,lift))@rot('z',a)@rot('y',pitch); F0=f@move(-V3(0,an[1],0)); w=(F0@np.append(an,1))[:3]; q=lambda v: V3(v[0],v[1]*sd,v[2]); d=f[:3,0]
        lw=m.limb(B,B['pelvis'],q(OP.H0),q(OP.K0),q(OP.A0),w,d+V3(0,0,.1),('thigh'+k,'shin'+k)); F0[:3,3]+=lw-w; B['foot'+k]=F0
    return B
def reach(m,B,sd,p,hint=(-.5,.3,-.8),turn=(0,0,0)):
    """wrist to the world point p; hint in the chest's own measure"""
    m.hand(B,sd,np.asarray(p,float),hint,turn)
def hold(m,B,sd): k='L' if sd>0 else 'R'; h=OP.W0+V3(.020,.020,-.055); return (B['hand'+k]@np.append(V3(h[0],h[1]*sd,h[2])*m.size,1))[:3]
def pole(a,b,r,n=6,seg=7): a,b=np.asarray(a,float),np.asarray(b,float); t=np.linspace(0,1,n)[:,None]; return OA.tube(a*(1-t)+b*t,r,seg)
class Kit:
    """parts that are made anew for every moment: each gives (points, faces) and keeps its faces"""
    def __init__(s): s.p=[]
    def add(s,V,F,mat,col): s.p.append((np.asarray(V),np.asarray(F),mat,lin(col) if isinstance(col,str) else np.asarray(col)))
def finish(name,m,poses,every,n,cell=.018,more=None):
    """poses: list of (bones, Kit); more: parts of a second body"""
    st=None; at=[]
    for B,K in poses:
        if st is None: st=[dict(F=F,mat=mt,rest=V,col=c) for _,V,F,W,mt,c in m.parts]+[dict(F=F,mat=mt,rest=V,col=np.tile(c,(len(V),1))) for V,F,mt,c in K.p]
        at.append([np.asarray(v) for v in m.mesh(B)]+[q[0] for q in K.p])
    save(name,host.gather(st,at,cell),every,n)
def save(name,G,every,n): host.T0=T0; host.OUT.clear(); host.keep('x',*G); np.savez_compressed(path(name)+'.tmp.npz',p=every,n=n,**host.OUT); os.replace(path(name)+'.tmp.npz',path(name))
path=lambda n: os.path.join(TMP,'c8_%s.npz'%n)
# ---- arms
def bow(K,g,up,fwd,string,L=1.62,wood='#5a3416'):
    """a long bow of bamboo held at g: up its length, fwd towards the target; string: the point where the fingers draw it, or None"""
    up,fwd=np.asarray(up,float),np.asarray(fwd,float); pull=0 if string is None else max(0,-(np.asarray(string)-g)@fwd-.16); u=np.linspace(-1,1,17); b=.16+.18*pull; h=L/2*(1-.10*pull); c=g+np.outer(u*h,up)+np.outer(.05-(b+.05)*u*u*abs(u)**.3,fwd); K.add(*OA.tube(c,.021-.011*np.abs(u),7),'wood',wood); s=g-fwd*.16 if string is None else np.asarray(string); q=np.r_[np.linspace(c[0],s,5),np.linspace(s,c[-1],5)[1:]]; K.add(*OA.tube(q,.0045,4),'wood','#d8ccb0')
def arrow(K,a,d,L=.95): d=np.asarray(d,float)/np.linalg.norm(d); K.add(*pole(a,a+d*L,.008,4,5),'wood','#8a6a3a'); K.add(*pole(a,a+d*.16,np.array([.022,.024,.018,.008]),4,4),'cloth','#e8e0cc'); K.add(*pole(a+d*L,a+d*(L+.09),np.array([.016,.014,.008,.001]),4,5),'iron','#8b8a86')
def longshield(K,c,n,up,w=.58,h=1.50,col='#7a2a16',rim='#d09a34'):
    """a shield as long as a man, rounded at the top, bent about his side"""
    n,up=np.asarray(n,float),np.asarray(up,float); n=n/np.linalg.norm(n); up=up-n*(up@n); up/=np.linalg.norm(up); r=np.cross(up,n); u,v=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,13),indexing='ij'); half=w/2*np.where(v>.78,np.sqrt(np.maximum(1-((v-.78)/.22)**2*.92,0)),1.)*(.90+.10*np.minimum(v*4,1)); P=c+(u*half)[...,None]*r+((v-.5)*h)[...,None]*up+(.10*(1-u*u)+.05*np.sin(np.pi*v))[...,None]*n; I=np.arange(u.size).reshape(u.shape); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); V=np.r_[P.reshape(-1,3),(P-.03*n).reshape(-1,3)]; K.add(V,np.r_[q,q[:,::-1]+u.size],'leather',col)
    e=np.r_[P[0,:],P[1:-1,-1],P[-1,::-1],P[-2:0:-1,0],P[:1,0]]; K.add(*OA.tube(e,.018,5),'wood',rim); K.add(*pole(c+n*.10,c+n*.20,np.array([.13,.12,.07,.005]),4,12),'brass','#b98a3a')
    for t in (-.30,.30): K.add(*OA.tube(np.stack([c+r*(x*w*.47)+up*(t*h)+n*(.115*(1-x*x)+.035) for x in np.linspace(-1,1,7)]),.016,5),'wood',rim)
def roundshield(K,M,r=.30,col='#2a1a12'):
    q=np.linspace(0,1,8); P,F=OA.tube([(0,0,.095*(1-t*t)) for t in q],np.maximum(q*r,.001),22); K.add(OA.put(M,P),F,'leather',col); P,F=OA.turned([(0,.07),(.02,.06),(.04,.02),(.05,.001)],10); K.add(OA.put(M,P+[0,0,.09]),F,'brass','#b98a3a')
def spear(K,g,up,L=2.5,low=1.05,blade='#a8a8a4'):
    up=np.asarray(up,float)/np.linalg.norm(up); a,b=g-up*low,g+up*(L-low); K.add(*pole(a,b,.0155,8),'wood','#6b4b2c'); s=np.cross(up,(0,1,0.01)); s/=np.linalg.norm(s); t=np.array([0,.06,.16,.34]); w=np.array([.012,.042,.034,.001]); P,F=OA.tube(b+np.outer(t,up),w,8); K.add(P,F,'iron',blade)
def gun(K,butt,d,roll=0,L=1.62):
    """a matchlock: butt at the shoulder, d the way it points"""
    d=np.asarray(d,float)/np.linalg.norm(d); dn=np.array([0,0,-1.])-d*(-d[2]); dn/=np.linalg.norm(dn); p=lambda a,b=0.: butt+d*a+dn*b; K.add(*OA.tube(np.array([p(0,.05),p(.10,.045),p(.28,.03),p(.42,.012),p(.9,.016),p(1.30,.014)]),np.array([.055,.050,.030,.030,.024,.018]),8),'wood','#5a2f16'); K.add(*OA.tube(np.array([p(.36,-.022),p(.8,-.020),p(L-.04,-.018),p(L,-.018)]),np.array([.021,.018,.016,.021]),9),'iron','#5a5a5e')
    for a in (.55,.85,1.15): K.add(*OA.tube(np.array([p(a,-.004),p(a+.03,-.004)]),.034,9),'brass','#c29a48')
def sabre(K,g,d,up):
    d=np.asarray(d,float)/np.linalg.norm(d); t=np.linspace(0,1,10); c=g+np.outer(.86*t,d)+np.outer(.16*t*t,up); K.add(*OA.tube(c,.021*(1-.75*t),6),'iron','#c9ccd0'); K.add(*OA.tube(np.array([g-d*.10,g+d*.01]),.018,6),'brass','#b98a3a')
# ---- men on foot
def man(kind,seed,warm,cell=.022,coat=None,old=False,quilt=None,helm=None,skinw=True):
    side(warm)
    for k in range(40):
        m=OP.Man(kind,seed+100*k,cell,coat=coat,warm=False)
        if helm is None or m.helm==helm: break
    drop(m,('edge_',))
    if old: bare(m)
    if quilt: recolour(m,{'coat':(quilt,'quilt'),'coat_':(quilt,'cloth')})
    return m
WALK=dict(      # name: kind, seed, warm, arms
 sh1a=('mahout',11,1,'long','#8c2c14'),sh1b=('mahout',12,1,'long','#b8741c'),sh1c=('mahout',17,1,'long','#6e2412'),pk1a=('spear',21,0,'pike','#33465c'),pk1b=('spear',22,0,'pike','#59656e'),pk1c=('spear',25,0,'pike','#22303f'),
 sp2a=('mahout',31,1,'spear','#7a2414'),sp2b=('archer',32,1,'spear','#a86418'),sp2c=('archer',33,1,'spear','#4a1a10'),en2a=('archer',41,0,'spear','#2c3e52'),en2b=('spear',42,0,'long','#3a4e64'),en2c=('archer',43,0,'spear','#5a6872'),
 sp4a=('spear',51,1,'spear','#5a2014'),sp4b=('spear',52,1,'spear','#8a4a16'),sp4c=('spear',56,1,'slope','#3a1a12'),
 mu5a=('archer',61,1,'gun',None),mu5b=('archer',62,1,'gun',None),mu6a=('archer',66,1,'gun',None),mu6b=('archer',67,1,'gun',None),mu6c=('archer',68,1,'gun',None))
COAT=dict(mu5a='#e2c795',mu5b='#c4641e',mu6a='#efe4c8',mu6b='#e6a02c',mu6c='#f0e6d0')
def walk(name):
    kind,seed,warm,arms,col=WALK[name]; m=man(kind,seed,warm,coat=COAT.get(name),old=name[2]=='1' and warm or kind=='mahout',helm=True if arms=='pike' else None); T=1.; v=1.28; poses=[]
    for k in range(24):
        t=k/FPS; bob=.015*math.sin(4*math.pi*t); c={}
        if arms=='long': c={1:((.24,.20,1.02+bob),(-.5,.5,-.6)),-1:((.20,-.24,1.16+bob),(-.35,.10,-1.))}
        elif arms=='pike': c={1:((.30,.10,1.10+bob),(-.5,.4,-.7)),-1:((.20,-.24,1.00+bob),(-.6,.1,-.8))}
        elif arms=='gun': c={-1:((.20,-.17,1.02+bob),(-.6,.1,-.8))}
        else: c={1:((.13,.27,1.0-bob),(-.55,.10,-1.)),-1:((.20,-.20,1.14+bob),(-.4,.1,-1.))}
        B=m.march(t,0,0,v,T,carry=c)
        for b in B.values(): b[0,3]-=v*t
        K=Kit(); sw=.02*math.sin(2*math.pi*t); R_=hold(m,B,-1); L_=hold(m,B,1)
        if arms=='long': longshield(K,L_+V3(.06,.10,-.16),(.80,.60,0),(-.03+sw,0,1),col=col); spear(K,R_,(.10+sw,-.02,1),2.7,1.15)
        elif arms=='pike': d=V3(.42+sw,0,1); d/=np.linalg.norm(d); spear(K,R_,d,5.4,1.25); roundshield(K,move(L_+V3(.03,.10,.03))@rot('z',35)@rot('y',90),.33,col)
        elif arms=='gun': d=V3(-.50,.03,.86); gun(K,R_+V3(.02,-.0,-.03),d)
        else: spear(K,R_,(.06+sw,-.02,1) if arms=='spear' else (-.45,0,1),2.6,1.1); roundshield(K,move(L_+V3(.03,.06,.0))@rot('z',50)@rot('y',88),.31,col)
        poses.append((B,K))
    finish(name,m,poses,1,24)
ARCH=dict(ar1a=('mahout',71,1),ar1b=('mahout',72,1),ar1c=('mahout',75,1),ar4a=('archer',73,1),ar4b=('spear',74,1))
ease=lambda x: (lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def archer(name):
    """draws (0 to 1 s), holds, looses at picture 32, lets the arm sink, takes a new arrow: 60 pictures"""
    kind,seed,warm=ARCH[name]; m=man(kind,seed,warm,old=kind=='mahout'); z=m.size; poses=[]; el=math.radians(34)
    for k in range(0,60,3):
        d=ease((k-6)/18)-ease((k-32)/2.5); up=ease((k-0)/12)-.75*ease((k-36)/12)*(1-ease((k-50)/10)); up=max(up,.25); e=el*up-.25*(1-up); f=V3(math.cos(e),0,math.sin(e)); B=stand(m,{1:(.22,.02,-20),-1:(-.20,-.06,-75)},yaw=-62,down=.045,lean=0,twist=-8,nod=-6*up,look=58,tilt=0); S=V3(0.02,.02,1.42)*z; lp=S+f*(.66 if up>.5 else .58)+V3(0,.02,-.02); reach(m,B,1,lp,(0,.2,-1)); g=hold(m,B,1); nock=g-f*(.18+.50*d); rp=nock-f*.03+V3(0,-.02,-.03) if k<32 else g-f*(.68-.30*ease((k-34)/14))+V3(0,-.06,-.03-.34*ease((k-34)/12)*(1-ease((k-52)/8))); reach(m,B,-1,rp,(-.9,-.4,.15)); K=Kit(); ud=V3(-math.sin(e),.10,math.cos(e)); ud/=np.linalg.norm(ud); bow(K,g,ud,f,nock if 2<k<32 else None); arrow(K,nock if k<32 or k>50 else V3(0,0,-.5)*1.,f); q=OA.put(B['chest'],V3(-.16,-.10,1.30)*z); dq=B['chest'][:3,:3]@V3(-.15,-.35,1); K.add(*pole(q-dq*.35,q+dq*.18,.055,4,9),'leather','#5a2c16'); K.add(*pole(q+dq*.18,q+dq*.36,np.array([.05,.055,.055,.02]),4,7),'cloth','#e6dcc4'); poses.append((B,K))
    finish(name,m,poses,3,60)
SHOT=dict(ma5a=('archer',81,1,'#ead9b0'),ma5b=('archer',82,1,'#cf6a20'),ma5c=('archer',83,1,'#b23020'),ma5d=('archer',84,1,'#e8b040'),ma6a=('archer',86,1,'#f0e6d0'))
def shooter(name):
    """aims from picture 0, fires at picture 12, the gun lifts, comes down to his hip, he blows at the match and aims again at 72: 72 pictures"""
    kind,seed,warm,coat=SHOT[name]; m=man(kind,seed,warm,coat=coat); z=m.size; poses=[]
    for k in range(0,72,3):
        kick=ease((k-11)/1.5)*(1-ease((k-14)/9)); low=ease((k-22)/12)*(1-ease((k-56)/12)); el=math.radians(3+6*kick-28*low+70*low*0); yaw=-38+10*low; d=V3(math.cos(el),0.,math.sin(el)+.55*low); d/=np.linalg.norm(d); B=stand(m,{1:(.26,.06,-12),-1:(-.24,-.10,-62)},yaw=yaw,down=.05,lean=6-5*kick,twist=0,nod=6+10*low,look=32-10*low); butt=OA.put(B['chest'],V3(.085,-.155,1.395)*z)+V3(0,0,-.30*low)+V3(.10,0,0)*low; reach(m,B,-1,butt+d*.36+V3(-.055,-.03,-.06),(-.35,-.9,-.25)); reach(m,B,1,butt+d*.70+V3(-.06,.03,-.085),(-.2,.5,-.9)); K=Kit(); gun(K,butt,d); q=OA.put(B['pelvis'],V3(.02,-.17,1.0)*z); K.add(*pole(q+V3(.05,0,.05),q+V3(-.12,-.02,-.10),np.array([.02,.045,.045,.01]),4,8),'leather','#3a1f12'); poses.append((B,K))
    finish(name,m,poses,3,72)
CREW=dict(pu4a=('mahout',91,1,'pull'),pu4b=('archer',92,1,'pull'),wo4a=('mahout',93,1,'stand'),wo4b=('archer',94,1,'point'),gu6a=('archer',95,1,'match'),gu6b=('mahout',96,1,'ears'),gu6c=('archer',97,1,'stand'),gu6d=('archer',98,1,'point'),wl4a=('spear',101,0,'guard'),wl4b=('archer',102,0,'guard'),wl4c=('archer',103,0,'guard'))
def crew(name):
    """men at engines and on the wall; 48 pictures, they breathe and shift, the pullers heave"""
    kind,seed,warm,how=CREW[name]; coat={'gu6a':'#efe2c2','gu6c':'#d8722a','gu6d':'#f0e6d0'}.get(name); m=man(kind,seed,warm,coat=coat,old=kind=='mahout'); z=m.size; poses=[]
    for k in range(0,48,4):
        a=2*math.pi*k/48; s=math.sin(a); K=Kit()
        if how=='pull':
            h=.5-.5*math.cos(a); B=stand(m,{1:(.20+.05,.10,8),-1:(-.34,-.12,-20)},yaw=-10,down=.14+.05*h,lean=-6+22*(1-h),nod=5,tilt=-16*h); c=OA.put(B['chest'],V3(.42-.12*h,0,1.12)*z); reach(m,B,1,c+V3(.10,.06,.02)); reach(m,B,-1,c+V3(-.05,-.06,-.02)); g=(hold(m,B,1)+hold(m,B,-1))/2; K.add(*pole(g-V3(.55,0,.35),g+V3(1.6,0,.55),.018,5,6),'wood','#b49a68')
        elif how=='match': B=stand(m,{1:(.22,.06,0),-1:(-.18,-.10,-40)},yaw=-20,down=.05,lean=10+2*s,nod=4,look=12); reach(m,B,-1,V3(.44,-.16,1.12+.02*s)*z,(-.3,-.8,-.5)); reach(m,B,1,V3(-.10,.30,.98)*z,(-1,.4,0)); g=hold(m,B,-1); K.add(*pole(g-V3(.55,0,-.05),g+V3(.62,.02,-.16),.016,5,6),'wood','#5a3a20'); K.add(*pole(g+V3(.62,.02,-.16),g+V3(.70,.02,-.15),np.array([.03,.035,.025,.005]),4,7),'hair','#ff8a2a')
        elif how=='ears': B=stand(m,{1:(.02,.14,14),-1:(-.05,-.14,-14)},down=.10+.01*s,lean=12,nod=12); reach(m,B,1,OA.put(B['head'],V3(.01,.13,1.57)*z),(.1,1,-.2)); reach(m,B,-1,OA.put(B['head'],V3(.01,-.13,1.57)*z),(.1,1,-.2))
        elif how=='point': B=stand(m,{1:(.12,.12,14),-1:(-.10,-.12,-24)},down=.03,lean=-2+s,look=6); reach(m,B,-1,V3(.55,-.30,1.48+.03*s)*z,(-.2,-.6,-.7)); reach(m,B,1,V3(.06,.26,1.0)*z,(-1,.5,0))
        elif how=='guard': B=stand(m,{1:(.06,.13,14),-1:(-.05,-.13,-14)},down=.02,lean=4,look=8*s); reach(m,B,-1,V3(.30,-.28,1.14)*z,(-.4,.1,-1)); reach(m,B,1,V3(.22,.20,1.05)*z); spear(K,hold(m,B,-1),(.04+.02*s,0,1),2.5,1.1)
        else: B=stand(m,{1:(.05,.13,16),-1:(-.06,-.13,-14)},down=.02,lean=2+s,look=6*s); reach(m,B,-1,V3(.10,-.30,.95)*z,(-.9,.3,-.3)); reach(m,B,1,V3(.10,.28,.97)*z,(-.9,.4,-.3))
        if not K.p: K.add(*pole((0,0,.9),(0,0,.92),.01,3,4),'cloth','#a07a40')
        poses.append((B,K))
    finish(name,m,poses,4,48)
RUN=dict(ru5a=('archer',111,0),ru5b=('spear',112,0),ru5c=('archer',113,0),ru4a=('spear',115,1),ru4b=('spear',116,1),ru4c=('archer',117,1))
def runner(name):
    """they run, shield before them, sword or spear up: a loop of 16 pictures, 2.4 m"""
    kind,seed,warm=RUN[name]; m=man(kind,seed,warm); T=16/24; v=3.6; poses=[]
    for k in range(16):
        t=k/FPS; q=math.sin(2*math.pi*t/T); B=m.march(t,0,0,v,T,carry={1:((.30,.16,1.20+.02*q),(-.5,.6,-.6)),-1:((.10+.06*q,-.30,1.42+.03*q),(-.6,-.6,.1))})
        for b in B.values(): b[0,3]-=v*t
        bb=about((0,0,.95),rot('y',9)); up=('chest','waist','neck','head','upL','lowL','handL','upR','lowR','handR')
        for u in up: B[u]=bb@B[u]
        K=Kit(); R_,L_=hold(m,B,-1),hold(m,B,1); roundshield(K,move(L_+V3(.05,.04,0))@rot('z',15)@rot('y',86),.31,'#26384a' if not warm else '#7a2a16'); spear(K,R_,(.93,.04,.20+.05*q),2.4,1.1) if seed%2 else sabre(K,R_,(.35,0,.95),V3(-1,0,.3)); poses.append((B,K))
    finish(name,m,poses,1,16)
def faller(name):
    """one who was hit: he runs, his legs give way, he goes down on his side and lies still: 30 pictures, once"""
    m=man('archer',{'fa5a':121,'fa5b':122}[name],0); z=m.size; poses=[]; sg=1 if name=='fa5a' else -1
    for k in range(0,32,2):
        u=ease(k/20); w=ease((k-6)/16); B=stand(m,{1:(.20-.10*w,.10,10,.02,0),-1:(-.30-.25*w,-.12,-20,.03,40*w)},down=.05+.50*u*(1-.3*w)+.0*w,lean=8+34*u,twist=18*u*sg,nod=20*w,tilt=10*u); reach(m,B,1,OA.put(B['chest'],V3(.35+.1*w,.25,1.15)*z)); reach(m,B,-1,OA.put(B['chest'],V3(.30,-.30,1.25-.2*w)*z)); G=move((.55*u,0,0))@about((0,0,.05),rot('x',-sg*82*w**1.5),rot('y',22*w)); lift=0
        for b in B: B[b]=G@B[b]
        lo=min(v[:,2].min() for v in m.mesh(B)); 
        for b in B: B[b]=move((0,0,-lo if (w>.05 or lo<0) else 0))@B[b]
        K=Kit(); roundshield(K,move((.8+.5*u,.35*sg,max(.06,1.1*(1-u*1.2))))@rot('y',90*(1-u)),.31,'#26384a'); poses.append((B,K))
    finish(name,m,poses,2,32)
# ---- riders, chariots, elephants
RIDE=dict(ri3a=(1,1,'lance'),ri3b=(3,1,'lance'),ri3c=(4,1,'lance'),ri3d=(6,1,'lance'),re3a=(9,0,'lance'),re3b=(11,0,'lance'),re3c=(13,0,'lance'),ri6a=(2,1,'lance'),ri6b=(7,1,'lance'))
def rider(name):
    """at the gallop, half a second the stride, 4 m; the lance low. 12 pictures"""
    seed,warm,arm=RIDE[name]; side(warm); wind=lambda P,t: np.array([-1.,.5,0]); q=None
    for k in range(30):
        g=np.random.RandomState(1000+40+seed+14*k); 
        if name[2]=='6' or OP.Man('rider',40+seed+14*k,.05).helm: seed+=14*k; break
    r=OA.Rider(seed,0,0,.5,4.0,0.,TMP,lance=True,n=40,wind=wind,cell=.022,horse=dict(high=4.),man=dict(lean=8.,fore=1.6,side=-.05)); iron=('#8a8a88','iron'); m=r.man
    if name[2]=='3': recolour(m,{'coat_':('#77736a' if warm else '#55606c','mail'),'edge_':('#b5651d' if warm else '#2a3c54',None),'coat':('#8a5a22' if warm else '#33475e','iron'),'helmet':('#c0a060' if warm else '#8792a0','iron'),'legs':('#8a2a16' if warm else '#2c3b50',None)})
    else: recolour(m,{'coat_':('#f0e4c6' if seed%2 else '#e89a28',None),'turban':('#d8501c',None),'tail':('#d8501c',None)})
    for p in r.p:
        if p['name'] in ('saddlecloth','collar','tassel','brow'): c=p['col']; p['col']=lin({'saddlecloth':'#a8281a' if warm else '#2c405c'}.get(p['name'],'#c8902c' if warm else '#8a98a6'))*np.clip(c.mean(1,keepdims=True)/max(c.mean(),1e-6),.5,1.8)
    st=r.static(); at=[]
    for k in range(24,36): at.append([np.asarray(v)-[4.0*k/12,0,0] for v in r.at(k)])
    save(name,host.gather(st,at,.022),1,12)
def chariot(name):
    """four horses abreast, a light car with two wheels of twelve spokes; driver, bowman, a man with the great shield"""
    warm=1; side(1); wind=lambda P,t: np.array([-1.,.5,0]); ST,AT=[],[[] for _ in range(12)]
    for j,(y,seed) in enumerate(((1.45,21),(.50,22),(-.50,3),(-1.45,26))):
        r=OA.Rider(seed,0,0,.5,4.0,.11*j*.5,TMP,lance=False,n=40,wind=wind,cell=.05); st=r.static(); nh=len(r.p); ST+=[p for p in st[:nh] if p['name'] not in ('saddle','saddlecloth')]; use=[i for i,p in enumerate(st[:nh]) if p['name'] not in ('saddle','saddlecloth')]
        for p in ST: 
            if p['name'] in ('collar','tassel','brow') and not p.get('done'): p['col']=np.tile(lin('#d8a030'),(len(p['col']),1)); p['done']=1
        for i in range(12): v=r.at(24+i); AT[i]+=[np.asarray(v[q])-[4.0*(24+i)/12+.12*(j%2),0,0]+[0,y,0] for q in use]
    men=[(man('mahout',131,1,old=True),(-2.35,.22),'drive'),(man('mahout',132,1,old=True),(-2.75,-.25),'bow'),(man('archer',133,1),(-3.05,.28),'shield')]
    for m,_,_ in men: ST+=[dict(F=F,mat=mt,rest=V,col=c) for _,V,F,W,mt,c in m.parts]
    X=-2.75; ZF=.78; R=.694; first=True
    for i in range(12):
        t=i/24; bump=.022*math.sin(4*math.pi*t*2)+.01*math.sin(4*math.pi*t); K=Kit()
        for m,(x,y),how in men:
            z=m.size; B=stand(m,{1:(.10,.14,10),-1:(-.12,-.14,-30)},down=.10+.015*math.sin(4*math.pi*t+x),lean=10 if how=='drive' else 3,yaw=0 if how!='bow' else -60,look=0 if how!='bow' else 56)
            if how=='drive': reach(m,B,1,V3(.48,.14,1.05)*z); reach(m,B,-1,V3(.48,-.14,1.05)*z)
            elif how=='bow': f=V3(math.cos(.2),0,math.sin(.2)); reach(m,B,1,V3(.02,.02,1.40)*z+f*.64,(0,.2,-1)); g=hold(m,B,1); reach(m,B,-1,g-f*.66,(-.9,-.4,.15))
            else: reach(m,B,1,V3(.30,.30,1.05)*z); reach(m,B,-1,V3(.22,-.26,1.15)*z)
            G=move((x,y,ZF+.03+bump)); B={b:G@v for b,v in B.items()}; AT[i]+=[np.asarray(v) for v in m.mesh(B)]
            if how=='bow': g=hold(m,B,1); ny=g-f*.62; bow(K,g,V3(-math.sin(.2),.1,math.cos(.2)),f,ny); arrow(K,ny,f)
            elif how=='shield': longshield(K,hold(m,B,1)+V3(.05,.14,.05),(.5,.86,0),(0,0,1),col='#9a2a16'); spear(K,hold(m,B,-1),(.15,-.05,1),2.8,.9)
            else: 
                for sd in (1,-1):
                    for y2 in (.5,1.45): a=hold(m,B,sd); b=V3(.95,sd*y2+.06,1.45); u=np.linspace(0,1,10)[:,None]; c=a*(1-u)+b*u; c[:,2]-=.25*4*(u*(1-u))[:,0]*.5; K.add(*OA.tube(c,.011,5),'leather','#3a1c10')
        rl='#8a2c14'; gd='#d8a030'; bz=ZF+bump
        for y in np.linspace(-.55,.55,7): K.add(*pole((X-.62,y,bz),(X+.72,y,bz),.045,4,6),'wood','#6a3a1c')
        for z0,rr in ((.14,.022),(.42,.020),(.72,.032)): a=np.linspace(-math.pi/2,math.pi/2,15); c=np.r_[[(X-.60,-.58,bz+z0)],np.c_[X+.25+.50*np.cos(a),.58*np.sin(a),np.full(15,bz+z0+(.10*np.cos(a) if z0>.5 else 0))],[(X-.60,.58,bz+z0)]]; K.add(*OA.tube(c,rr,7),'wood' if z0<.7 else 'brass',rl if z0<.7 else gd)
        a=np.linspace(-math.pi/2,math.pi/2,21); w1=np.c_[X+.25+.49*np.cos(a),.57*np.sin(a),np.full(21,bz)]; w2=w1+[0,0,.70]; n=21; K.add(np.r_[w1,w2],np.array([(j,j+1,n+j+1,n+j) for j in range(n-1)]),'leather','#a83018')
        for a_ in np.linspace(-1.4,1.4,9): c=V3(X+.25+.505*math.cos(a_),.585*math.sin(a_),bz+.38); K.add(*pole(c,c+V3(.02*math.cos(a_),.02*math.sin(a_),0),np.array([.05,.04,.03,.001]),4,8),'brass',gd)
        K.add(*OA.tube(np.array([(X+.5,0,bz-.02),(X+1.5,0,bz+.02),(-.6,0,1.02),(.55,0,1.30)]),.045,8),'wood','#6a3a1c'); K.add(*pole((.50,-1.75,1.36),(.50,1.75,1.36),.040,9,8),'wood',gd); K.add(*pole((X,-.82,R),(X,.82,R),.045,4,8),'wood','#4a2a16')
        for sd in (1,-1):
            y=sd*.74; q=np.linspace(0,2*np.pi,37); K.add(*OA.tube(np.c_[X+R*.95*np.cos(q),np.full(37,y),R+R*.95*np.sin(q)],.038,8),'wood',rl); K.add(*OA.tube(np.c_[X+R*.985*np.cos(q),np.full(37,y),R+R*.985*np.sin(q)],.022,6),'iron','#4a4848'); K.add(*pole((X,y-.10,R),(X,y+.10,R),np.array([.06,.10,.10,.06]),4,12),'brass',gd)
            for s in range(12): a_=-i/12*11*(2*np.pi/12)-s*2*np.pi/12; K.add(*pole((X,y,R),(X+R*.94*math.cos(a_),y,R+R*.94*math.sin(a_)),.020,3,6),'wood','#c8862a')
        K.add(*pole((X-.45,-.50,bz),(X-.45,-.50,bz+2.9),.022,4,6),'wood','#5a2c16')      # a mast with a knot of streamers
        for s in range(3): u=np.linspace(0,1,9); ph=2*math.pi*(t*2)+s*1.1; c=np.c_[X-.45-1.0*u,-.50+.10*u*np.sin(5*u-ph),bz+2.85-.16*s-.22*u*u+.07*u*np.sin(6*u-ph+1)]; V=np.r_[c,c-[0,0,.14]]; K.add(V,np.array([(j,j+1,9+j+1,9+j) for j in range(8)]),'cloth',('#e0401c','#f0a020','#f0e0b0')[s])
        if first: ST+=[dict(F=F,mat=mt,rest=V,col=np.tile(c,(len(V),1))) for V,F,mt,c in K.p]; first=False
        AT[i]+=[q[0] for q in K.p]
    for A in AT: A[:]=[np.asarray(v) for v in A]
    save(name,host.gather(ST,AT,.026),1,12)
BULL=dict(bu2a=(5,1),bu2b=(8,1),bu2c=(6,0))
def bull(name):
    """a war elephant that goes forward quickly: 30 pictures, 2.7 m; tusks with brass, a high cloth, men in the seat"""
    _a=sys.argv; sys.argv=['x','lib',TMP,'-','-']; sys.path.insert(0,os.path.join(D_,'scene45')); import crowd as CR; sys.argv=_a; seed,warm=BULL[name]; side(warm); w=CR.Fast(1.25,2.70,seed=seed,heavy=.4); w.jit[:]=w.jit[:1]; b=OE.Bull(w,.03,TMP,OE.Dress(),lambda P,t: np.zeros(3)+[-.5,.3,0],seed=seed); b.run(0.,64,warm=3.75); hw=OA.Howdah([r['B'] for r in b.rec],b.J,seed=seed); V=b.S['V']; hx=np.clip(b.S['head']+b.S['trunk'],0,1)[:,None]; base=lin(('#5d534b','#4c443f','#524c49')[('bu2a','bu2b','bu2c').index(name)]); c=base*(.75+.5*OE.speck(V,3.))[:,None]*(1-.45*b.S['fold'])[:,None]; d=np.clip((.8-V[:,2])/.8,0,1)[:,None]*.4; c=c*(1-d)+lin('#97795a')*d
        # a plate of red and gold on the forehead
    nu,nv=b.dress.nu,b.dress.nv; I=np.arange(nu*nv).reshape(nu,nv); q=lambda A: np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],-1).reshape(-1,4); u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); ed=np.minimum(np.minimum(u,1-u)*1.6,np.minimum(v,1-v)*3.75); g=lin('#a82014' if warm else '#26405e'); gold=lin('#dca238' if warm else '#98a4ae'); rc=np.where(((ed>.04)&(ed<.13)|(ed>.19)&(ed<.23))[...,None],gold,g).reshape(-1,3)
    E=np.arange(OE.EU*OE.EV).reshape(OE.EU,OE.EV); ts=[OE.tusk(sd) for sd in (1,-1)]; H=b.J.index('head'); pipe=OA.tube; tk=[pipe(a,r,10) for a,r in ts]; bd=[pipe(a[int(len(a)*.45):int(len(a)*.45)+3],np.asarray(r)[int(len(a)*.45):int(len(a)*.45)+3]*1.25,10) if len(a)>6 else pipe(a[-3:],.03,10) for a,r in ts]
    tl=lambda r: pipe(OE.spline(r['tail'],3),np.linspace(.05,.018,len(OE.spline(r['tail'],3))),8); t0=tl(b.rec[0]); hs=hw.static()
    st=[dict(F=b.S['faces'],mat='hide',rest=V,col=c)]+[dict(F=q(E),mat='hide',rest=np.zeros((E.size,3)),col=np.tile(base*.95,(E.size,1))) for _ in (0,1)]+[dict(F=F_,mat='ivory',rest=V_,col=np.tile(lin('#e0d2ac'),(len(V_),1))) for V_,F_ in tk]+[dict(F=F_,mat='brass',rest=V_,col=np.tile(lin('#d0a040'),(len(V_),1))) for V_,F_ in bd]+[dict(F=t0[1],mat='hide',rest=t0[0],col=np.tile(base*.8,(len(t0[0]),1))),dict(F=q(I),mat='cloth',rest=np.zeros((nu*nv,3)),col=rc)]+hs; ats=[]
    for k in range(30,60,2):
        r=b.rec[k]; M=r['B'][H]; o=np.array([2.70*k/30,0,0]); ats.append([np.asarray(z)-o for z in [b.body(r)]+[np.asarray(e).reshape(-1,3) for e in r['ears']]+[a@M[:3,:3].T+M[:3,3] for a,_ in tk+bd]+[tl(r)[0],np.asarray(r['dress']).reshape(-1,3)]+list(hw.at(k))])
    save(name,host.gather(st,ats,.030),2,30)
MAKE={**{k:walk for k in WALK},**{k:archer for k in ARCH},**{k:shooter for k in SHOT},**{k:crew for k in CREW},**{k:runner for k in RUN},**{k:faller for k in ('fa5a','fa5b')},**{k:rider for k in RIDE},'ch1':chariot,**{k:bull for k in BULL}}
T0=time.time()
if __name__=='__main__':
    if len(sys.argv)>1:
        for n in sys.argv[1:]: MAKE[n](n)
    else:
        todo=[n for n in MAKE if not os.path.exists(path(n))]; run=[]; env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
        while todo or run:
            while todo and len(run)<4: n=todo.pop(); run.append((n,subprocess.Popen([sys.executable,os.path.abspath(__file__),n],env=env,stderr=open(path(n)+'.err','w'))))
            for n,r in run:
                if r.poll(): print('FAILED',n,flush=True)
            run=[r for r in run if r[1].poll() is None]; time.sleep(.3)
        print('all',round(time.time()-T0),'s')
