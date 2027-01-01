"""Scene 9 of "The Drum": 0:35.833 to 0:40. Through the gap in the wall: the young rider first, spearmen beside him; shield against shield; the others give way, throw down their arms and run.
    python scene9.py first last width samples folder [step]          pictures 848..971 of the film (12 more before and after 860..959), file number = picture + 1000
    python scene9.py cast [name ...] | clay file.jpg [first last step]          once before: the clothes of all men; a quick look at the movement
Nobody is struck: the shields press, no point and no edge comes near anybody. Environment: BLUR=0, PART=x0,x1,y0,y1, STRANDS=0. See wall/HOW.md"""
import sys, os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(_h,'wall'))
import base, bpy, math, time, numpy as np
from mathutils import Vector
import move, people, common, soldier
from move import Keys, ease
from soldier import Soldier
T0,T1=848/24,971/24
U=np.array([.6,-.8]); V=np.array([.8,.6]); ON=36.87; OFF=ON-180      # ours go along U, the line of shields lies along V; degrees of 'looks along U' and 'looks against U'
def way(b,*k): return [(t,*(U*a+V*(b+(c[0] if c else 0)))) for t,a,*c in k]      # (time, metres along U, metres aside)
TC=37.0      # the shields of the young rider and his man meet (picture 888)
def pt(a,b,z=1.6): p=U*a+V*b; return np.array([p[0],p[1],z])
RUN_SH=(.17,-.36,1.13); HIT_SH=(.10,-.43,1.20)
def ours(name,b,tc,end,**k):
    """runs through the gap, meets his man at tc, presses, goes on when the other gives way"""
    A=k.pop('a',-.50); g=k.pop('give',38.0); ram=k.pop('ram',False); more=k.pop('more',0); s=dict(shield=[(34,*RUN_SH),(tc-.35,*RUN_SH),(tc-.03,*HIT_SH),(g,.10,-.40,1.20),(g+.7,.16,-.33,1.12),(42,.16,-.30,1.08)],turn=[(34,.30,-1,.08),(tc-.3,.25,-1,.05),(tc,0,-1,.03),(g,0,-1,.03),(g+.8,.35,-1,.10),(42,.45,-1,.10)],hand=[(34,-.36,-.10,1.16),(tc,-.38,-.06,1.25),(g,-.38,-.04,1.25),(g+.7,-.36,-.08,1.16),(42,-.36,-.10,1.14)],way=[(34,-.05,-.26,1),(tc,-.02,-.34,1),(g,-.02,-.30,1),(42,-.03,-.12,1)],crouch=[(34,.03),(tc-.2,.03),(tc+.08,.10),(g,.12),(g+.6,.03),(42,.025)],stance=[(34,0),(tc-.25,.05),(tc+.02,.40),(g,.42),(g+.5,.12),(42,.16)],lean=[(34,12),(tc-.1,9),(tc+.12,17),(g,19),(g+.6,5),(42,2)]); s.update(k)
    if ram:      # full run into the blow, then his whole weight behind the shield
        s.update(lean=[(34,13),(tc-.25,18+more*.4),(tc-.02,20+more*.5),(tc+.12,28+more*.45),(tc+.4,29+more),(g-.1,28+more),(g+.5,8),(42,3)],crouch=[(34,.03),(tc-.15,.06),(tc+.10,.17),(tc+.45,.22),(g,.20),(g+.6,.03),(42,.025)],stance=[(34,0),(tc-.2,.05),(tc+.04,.50),(g,.58),(g+.5,.14),(42,.16)],shield=[(34,*RUN_SH),(tc-.35,*RUN_SH),(tc-.03,*HIT_SH),(tc+.12,.12,-.47,1.24),(tc+.4,.15,-.54,1.24),(g,.15,-.53,1.23),(g+.7,.16,-.33,1.12),(42,.16,-.30,1.08)]); e_=end-A-.62
        return Soldier(name,way(b,(34.0,-9.6),(34.25,-9.5),(34.7,-8.0),(tc-.5,A-2.0),(tc-.18,A-.72),(tc,A-.02),(tc+.16,A+.27),(tc+.55,A+.42),(g,A+.62),(g+.45,A+.62+.42*e_),(g+1.0,end-.12*e_),(g+1.5,end),(42.6,end)),[(34,ON),(43,ON)],**s)
    return Soldier(name,way(b,(34.0,-9.1),(34.25,-9.0),(34.7,-7.75),(tc-.5,A-1.62),(tc-.2,A-.60),(tc,A-.02),(tc+.12,A+.06),(tc+.55,A+.30),(g,A+.34),(g+.45,A+.34+.42*(end-A-.34)),(g+1.0,end-.12*(end-A-.34)),(g+1.5,end),(42.6,end)),[(34,ON),(43,ON)],**s)
def theirs(name,b,tc,drop,out,**k):
    """waits behind his shield, is pressed back, lets go, turns and runs"""
    A=k.pop('a',.50); tn=k.pop('about',1); push=k.pop('push',.32); run=k.pop('run',0.); hit=k.pop('hit',0); e=drop+.02; s=dict(shield=[(34,.10,-.40,1.20),(tc-.05,*HIT_SH),(drop-.12,.10,-.38,1.16),(drop+.25,.26,-.36,1.02),(43,.26,-.36,1.02)],turn=[(34,.05,-1,.06),(drop-.1,0,-1,.03),(drop+.2,.5,-1,-.1),(43,.5,-1,-.1)],hand=[(34,-.36,-.10,1.22),(drop,-.38,-.05,1.24),(drop+.2,-.46,-.12,1.16),(43,-.46,-.12,1.16)],way=[(34,-.04,-.22,1),(tc,-.02,-.30,1),(drop-.1,-.02,-.22,1),(drop+.1,-.16,-.12,1),(43,-.16,-.12,1)],crouch=[(34,.07),(tc-.2,.09),(tc+.1,.12),(drop,.10),(drop+.35,.03),(43,.02)],stance=[(34,.36),(drop-.1,.34),(drop+.3,.0),(43,0)],lean=[(34,8),(tc-.05,11),(tc+.12,2),(tc+.5,9),(drop,3),(drop+.35,2),(drop+.8,12),(43,12)]); s.update(k)
    if hit:      # thrown back by the blow, throws himself against it, bends; hit=2: is pressed down on his knee under his shield
        push=.82; k0,k1=tc+.66,tc+.92; h=hit-1.
        s.update(lean=[(34,9),(tc-.03,14),(tc+.09,-9),(tc+.28,14),(tc+.50,20),(k0,19),(k1,12-2*h),(drop,6),(drop+.35,2),(drop+.8,12),(43,12)],twist=[(34,0),(tc,0),(tc+.10,15),(tc+.40,2),(drop,0),(43,0)],crouch=[(34,.07),(tc,.10),(tc+.12,.13),(tc+.45,.20),(k0,.21),(k1,.16+.25*h),(drop-.08,.15+.25*h),(drop+.40,.03),(43,.02)],stance=[(34,.36),(tc,.36),(tc+.30,.54),(k1,.56),(drop-.05,.50),(drop+.35,.0),(43,0)],kneel=[(34,0),(k0,0),(k1,h),(drop-.08,h),(drop+.16,0),(43,0)],shield=[(34,.10,-.40,1.20),(tc-.02,*HIT_SH),(tc+.10,.12,-.35,1.22),(tc+.45,.13,-.50,1.22),(k1,.07,-.38,1.22+.13*h),(drop-.12,.07,-.36,1.20+.13*h),(drop+.25,.26,-.36,1.02),(43,.26,-.36,1.02)],turn=[(34,.05,-1,.06),(tc,0,-1,.03),(k0,0,-1,.03),(k1,0,-1,.03+.28*h),(drop-.1,0,-1,.03+.26*h),(drop+.2,.5,-1,-.1),(43,.5,-1,-.1)],hand=[(34,-.36,-.10,1.22),(tc,-.38,-.10,1.28),(k0,-.38,-.14,1.32),(k1,-.37,-.08,1.28+.24*h),(drop-.05,-.36,-.05,1.24+.26*h),(drop+.25,-.46,-.12,1.16),(43,-.46,-.12,1.16)],way=[(34,-.04,-.22,1),(tc,-.02,-.40,1),(k0,.02,-.46,1),(drop-.1,-.02,-.25,1),(drop+.1,-.16,-.12,1),(43,-.16,-.12,1)])
        return Soldier(name,way(b,(34.0,A),(tc-.01,A),(tc+.16,A+.39),(tc+.55,A+.62),(drop,A+push),(drop+.25,A+push+.18,.02*run),(drop+.6,A+push+.90,.10*run),(drop+1.0,A+push+2.3,.35*run),(drop+1.6,A+push+4.7,run),(drop+3.2,A+push+11.5,2.6*run)),[(34,OFF),(drop+.02,OFF),(drop+.22,OFF+tn*48),(drop+.55,OFF+tn*158),(drop+.8,OFF+tn*180),(43.5,OFF+tn*180)],drop=drop,**s)
    return Soldier(name,way(b,(34.0,A),(tc-.01,A),(tc+.16,A+.38),(tc+.50,A+.49),(drop,A+push),(drop+.25,A+push+.18,.02*run),(drop+.6,A+push+.90,.10*run),(drop+1.0,A+push+2.3,.35*run),(drop+1.6,A+push+4.7,run),(drop+3.2,A+push+11.5,2.6*run)),[(34,OFF),(drop+.02,OFF),(drop+.22,OFF+tn*48),(drop+.55,OFF+tn*158),(drop+.8,OFF+tn*180),(43.5,OFF+tn*180)],drop=drop,**s)
    return Soldier(name,way(b,(34.0,A),(tc-.02,A),(tc+.12,A+.07),(tc+.55,A+push),(drop,A+push+.04),(drop+.25,A+push+.22,.02*run),(drop+.6,A+push+.95,.10*run),(drop+1.0,A+push+2.35,.35*run),(drop+1.6,A+push+4.75,run),(drop+3.2,A+push+11.5,2.6*run)),[(34,OFF),(drop+.02,OFF),(drop+.22,OFF+tn*48),(drop+.55,OFF+tn*158),(drop+.8,OFF+tn*180),(43.5,OFF+tn*180)],drop=drop,**s)
_L={}
def men_():
    if _L: return _L
    fw=lambda a,b,z=1.45: (lambda t: pt(a,b,z)); foe=lambda t: np.array([*_L['E1'].walk.path(t),1.56-.8*_L['E1'].walk.cr(t)])*(t>36.2)+pt(.5,.05,1.5)*(t<=36.2) if 'E1' in _L else pt(.95,.0,1.45); look1=lambda t: foe(t)*(1-ease((t-38.4)/.5))+pt(7.5,-.2,1.9)*ease((t-38.4)/.5)*(1-ease((t-39.15)/.45))+np.array([1.7,-6.,2.1])*ease((t-39.15)/.45)
    away=lambda a,b,d,q=9.: (lambda t: pt(a,b,1.55)*(1-ease((t-d-.12)/.40))+pt(q+6,b,1.4)*ease((t-d-.12)/.40))
    fight=lambda t: ease((t-35.6)/.4)*(1-ease((t-38.5)/.6)); grim=lambda t: dict(frown=.7+1.25*fight(t),slit=.26+.26*fight(t),nose=.95*fight(t),press=.25+.85*fight(t),down=.25+.95*fight(t),blink=.9*math.exp(-((t-36.30)/.045)**2)+.9*math.exp(-((t-38.55)/.045)**2)); fear=lambda d,c: (lambda t: dict(slit=.35*(1-ease((t-d+.3)/.3)),press=.75*(1-ease((t-d+.25)/.3)),down=1.25,frown=1.0*(1-ease((t-d+.3)/.3)),worry=.9*ease((t-d+.3)/.3),wide=.28*ease((t-d+.35)/.25),open=.30*ease((t-d+.1)/.3),blink=.9*math.exp(-((t-c)/.045)**2)))
    L=_L; L['rider9']=ours('rider9',0.,TC,1.55,ram=True,more=8,give=38.40,sword=True,look=look1,face_=grim,hand=[(34,-.40,-.16,1.16),(36.6,-.42,-.08,1.22),(37.0,-.44,.02,1.34),(38.35,-.44,.02,1.34),(38.8,-.40,-.10,1.12),(39.3,-.36,-.16,.94),(42,-.35,-.16,.92)],way=[(34,-.25,-.10,1),(36.6,-.30,.18,1),(37.0,-.30,.42,1),(38.35,-.30,.42,1),(38.8,-.35,-.20,1),(39.3,-.35,-.75,-.05),(42,-.35,-.75,-.20)],shift=.1)
    L['A1']=ours('A1',-1.22,37.75,.05,a=-1.35,give=38.42,look=lambda t: pt(2.2,-.6,1.5),face_=grim,shift=.45,stance=[(34,0),(37.5,.05),(37.8,.30),(38.3,.30),(38.8,.1),(42,.15)],lean=[(34,14),(37.2,18),(37.7,20),(38.0,22),(38.4,19),(38.9,6),(42,2)])
    L['A2']=ours('A2',1.27,37.25,.55,ram=True,give=38.42,look=lambda t: pt(1.4,1.25,1.55)*(1-ease((t-38.7)/.5))+pt(9,1.2,1.6)*ease((t-38.7)/.5),face_=grim,shift=.3)
    L['A3']=ours('A3',2.45,37.45,.12,give=38.24,look=lambda t: pt(1.4,2.45,1.55)*(1-ease((t-38.7)/.5))+pt(9,2.2,1.6)*ease((t-38.7)/.5),face_=grim,shift=.7)
    L['E1']=theirs('E1',.05,TC,38.35,0,hit=2,look=away(-1.,.0,38.35),face_=fear(38.35,36.5),fall=U,throw=-V*.72,about=1,run=.0)
    L['E2']=theirs('E2',1.20,37.25,38.27,0,hit=1,look=away(-1.,1.2,38.27),face_=fear(38.27,37.6),fall=U,throw=-V*.72,about=-1,run=-.25)
    L['E3']=theirs('E3',2.50,37.45,38.02,0,look=away(-1.,2.4,38.02),face_=fear(38.02,37.1),fall=U,throw=-V*.72,about=1,run=-.2)
    L['E4']=theirs('E4',1.95,36.3,37.62,0,a=2.05,push=.10,look=away(-1.,1.2,37.62),face_=fear(37.62,37.2),fall=U,throw=-V*.72,about=1,run=-.2)
    L['E5']=theirs('E5',-1.05,36.3,37.72,0,a=2.20,push=.12,look=away(-1.,-.4,37.72),face_=fear(37.72,37.),fall=U-V*.45,throw=-V*.25+U*.45,about=-1,run=-.4)
    return L
def camera(t):
    """goes with them: from the gap to the shields, then stands nearly still"""
    q=ease((t-35.45)/1.75); r=ease((t-37.2)/3.2); a=np.array([-1.80,-3.55,1.08])*(1-q)+np.array([-.98,-2.62,1.00])*q+np.array([.12,-.30,.03])*r; b=np.array([-1.75,1.6,1.36])*(1-q)+np.array([.24,.0,1.09])*q+np.array([.45,.0,.0])*r; h=t-TC; f=b-a; a=a+f/np.linalg.norm(f)*(0 if h<0 else .30*ease(h/.13)-.13*ease((h-.13)/.6)); up=ease((t-38.45)/1.2); a=a+np.array([-.10,-.42,.16])*up; b=b+np.array([.10,0,.30])*up; return a,b,30.      # a short push at the blow
def clay_film(out,first=848,last=971,step=5):
    import clay, kit; common.reset(); L=men_(); c=dict(rider9=(.62,.58,.5),A1=(.45,.08,.05),A2=(.5,.3,.09),A3=(.6,.5,.36)); poses={}; th=[]
    for n,s in L.items():
        def f(t,s=s): P=s.motion(t); return P.G,P.t
        poses[n]=(s.rig,c.get(n,(.10,.16,.32)),f); bpy.ops.mesh.primitive_cylinder_add(radius=.285,depth=.05,vertices=32); a=bpy.context.object; a.data.materials.append(common.plain('s',(.08,.04,.03))); bpy.ops.mesh.primitive_cylinder_add(radius=.013,depth=1,vertices=10); b=bpy.context.object; b.data.materials.append(common.plain('w',(.3,.16,.07) if not s.sword else (.6,.6,.6))); th.append((s,a,b))
    lo,hi=lambda s:-.06 if s.sword else -1.08,lambda s:.80 if s.sword else 1.67
    def things(t):
        O=[]
        for s,a,b in th:
            M=s.shield_at(t); O.append((a,M)); W=s.spear(t); K=np.eye(4); K[2,2]=hi(s)-lo(s); K[2,3]=(hi(s)+lo(s))/2; O.append((b,W@K))
        return O
    for x,y in ((-1,-1),(1,1)): pass
    clay.film(poses,[i/24 for i in range(first,last+1,step)],camera,out,(480,270),5,things); [print(n,'hands miss mm',np.round(np.max(s.miss,0)*1000,1)) for n,s in L.items()]
BEAR=(139.,17.); SUN=np.array([math.cos(math.radians(BEAR[0]))*math.cos(math.radians(BEAR[1])),math.sin(math.radians(BEAR[0]))*math.cos(math.radians(BEAR[1])),math.sin(math.radians(BEAR[1]))]); CFG=dict(sky=.55,dist=62,warm=(1.35,.78,.40),cool=(.36,.43,.55),**{'from':7.5}); EXPO=-.18; FSTOP=3.2
WALL=5.3      # how far behind the shields the near face of the wall stands
def focus(t): f=np.array([*men_()['rider9'].walk.path(t),1.5]); return f
def gap(z): return -2.45-.13*z-.16*math.sin(z*1.9),2.85+.17*z+.16*math.sin(z*2.3+1)
COL=[]
COMING=[(3,(-1.75,1.95)),(5,(-1.55,.62)),(0,(-2.75,3.0))]      # which of BEHIND, and where he comes to stand (along U, along V)
BEHIND=[('A2',-5.4,-.55,.42,(.33,.05,.03)),('A3',-6.3,.1,.20,None),('A1',-4.9,1.5,.55,(.42,.24,.07)),('A2',-7.2,2.1,.75,(.55,.48,.38)),('A3',-8.0,-.2,.35,(.36,.06,.04)),('A1',-8.8,1.4,.1,None),('E3',3.4,4.6,.30,(.05,.09,.20)),('E2',2.3,6.0,.15,(.10,.12,.15)),('E4',4.6,3.4,.45,None)]      # more of ours, who come after them out of the light: the same men, elsewhere, later
def wallmat():
    M=np.eye(4); M[:2,0]=V; M[:2,1]=-U; M[:2,3]=-U*WALL; return M      # x along the wall, its near face looks to where ours go
def calm(P):
    """0 where the men run and stand, 1 a little beside it"""
    a,b=P@U,P@V; o=np.maximum(np.maximum(np.abs(b-.6)-2.7,0),np.maximum(a-9,0)); return np.clip(o/1.6,0,1)
def relief(P):
    import ruin; Q=np.c_[P,np.zeros(len(P))]; far=np.clip((np.hypot(P[:,0],P[:,1])-14)/30,0,1); return -.004+calm(P)*(.10*ruin.noise3(Q,5,.8,3)+.05)+.010*ruin.noise3(Q,8,2.6,2)*(1-calm(P))+far*.7*ruin.noise3(Q,9,.13,2)
def plants(cfg):
    """tall dry grass in patches, short and trodden grass where the men go, bushes, trees in groups inside the fort and beyond the gap; all of them copies"""
    import green; G=green.Plants(tuple(SUN),cfg,cfg['dist']); r=np.random.default_rng(14); cam=np.array([-1.2,-3.6]); on=lambda P: np.c_[P,relief(P)]
    def pts(n,rad,mid=(1.,1.5)): a=r.uniform(0,6.283,n); d=rad*np.sqrt(r.random(n)); return np.c_[mid[0]+d*np.cos(a),mid[1]+d*np.sin(a)]
    wall=lambda P: np.abs(P@U+WALL+.55)<.75      # not through the standing wall
    lie=np.array([s.shield_at(40.)[:2,3] for s in men_().values() if s.drop]); off_=lambda P: np.linalg.norm(P[:,None]-lie[None],axis=2).min(1)>.36      # no grass grows through a fallen shield
    P=pts(26000,17); a,b=P@U,P@V; gp=(b>-2.6)&(b<3.0); k=(calm(P)>.35)&~(wall(P)&~gp)&(np.linalg.norm(P-cam,axis=1)>1.5)&(green.patch(P,3,.55)+r.uniform(-.15,.15,len(P))>.50); green.scatter(G.tall,on(P[k]),r.uniform(.55,1.25,k.sum()),1)
    P=pts(30000,46); k=(np.hypot(P[:,0]-1,P[:,1]-1.5)>16)&(green.patch(P,4,.35)>.40); green.scatter(G.tall,on(P[k]),r.uniform(1.2,2.1,k.sum()),2)
    P=pts(30000,10,(0.,.5)); q=green.patch(P,6,.7)+.35*calm(P); k=(q+r.uniform(-.25,.25,len(P))>.40)&~wall(P)&off_(P)&(np.linalg.norm(P-cam,axis=1)>1.2); green.scatter(G.trod+G.trod+G.short[:1],on(P[k]),r.uniform(.65,1.45,k.sum())*(.75+.5*q[k]),3,.2); P=pts(15000,13); k=(calm(P)>.08)&(green.patch(P,7,.8)>.42)&~wall(P)&off_(P); green.scatter(G.short,on(P[k]),r.uniform(.6,1.3,k.sum()),4)
    P=np.array([U*q+V*w for q,w in ((-4.0,4.6),(-3.6,6.3),(-4.3,9.),(-3.3,11.5),(-4.2,-4.2),(-1.5,7.6),(1.5,9.5),(-8.5,-4.),(-10,4.6),(-13,-5),(4.5,12),(-2.5,14.5),(7.,9.),(-12.5,6.5))]); green.scatter(G.bush,on(P),r.uniform(.9,1.7,len(P)),5)
    nr=np.array([(-2.05,-2.35),(-1.75,-2.62),(-2.3,-2.05),(-2.55,-2.5),(-1.5,-2.85),(.05,-2.55),(.35,-2.4),(-.2,-2.75),(.6,-2.2),(-2.75,-1.7)]); nr=np.vstack([nr+r.normal(0,.09,nr.shape) for _ in range(4)]); green.scatter(G.tall,on(nr),r.uniform(.55,1.0,len(nr)),11,.16)      # close to the lens, below the picture's middle
    T=lambda L: on(np.array([U*q+V*w for q,w in L],float)); crown,low=green.grown(tuple(SUN),cfg,cfg['dist']*2); green.scatter(crown,T([(1.,19.),(3.5,24.),(-27,-7),(-34,5),(11.,27.)]),[.85,1.05,1.,1.15,1.1],6,.03); green.scatter(low,T([(-2.8,16.),(6.,18.),(-22,2.5),(-30,-14),(9,34),(-26,9)]),[.8,.9,.95,1.1,1.2,1.],7,.04); green.scatter(G.palm,T([(5.,30.),(6.6,31.5),(3.6,33.),(-40,-2),(-41.5,.5)]),[1.,1.12,.9,1.05,1.2],8,.03)
def worn(O):
    import wear; q=set()
    for o in O:
        for m in o.data.materials:
            if m and m.name not in q: q.add(m.name); wear.shield(m) if m.name.startswith('hide') else None
    return O
def band(name,P,w,m):
    """a flat strap of leather, broad across the arm"""
    P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Y=np.array([0,1.,0]); N=np.cross(T,Y); N/=np.linalg.norm(N,axis=1)[:,None]; import gun; a=np.linspace(0,2*np.pi,16,endpoint=False); c,q=np.cos(a),np.sin(a); S=[p+Y*(w/2*np.sign(c)*np.abs(c)**.35)[:,None]+n*(.0032*np.sign(q)*np.abs(q)**.7)[:,None] for p,n in zip(P,N)]; return gun.loft(name,S,m)
class Grit:
    """earth and old dust that the blow throws off the shields: small grains that fly and fall"""
    def __init__(s,hits,sun,cfg,spark=False):
        from skin import NT; import world; r=np.random.default_rng(6); s.p=[];s.v=[];s.t=[];s.s=[]
        for t0,p,n in hits: k=n; d=r.normal(0,1,(k,3)); d-=np.outer(d@np.r_[U,0],np.r_[U,0])*.75; d/=np.linalg.norm(d,axis=1)[:,None]; s.p.append(p+d*r.uniform(.0,.06,(k,1)) if spark else p+d*r.uniform(.14,.30,(k,1))); s.v.append(d*r.uniform(.4,3.6,(k,1))+[0,0,1.1]); s.t.append(np.full(k,t0)+r.uniform(0,.03,k)); s.s.append(np.full(k,.0011) if spark else np.minimum(.0036,r.lognormal(math.log(.0013),.55,k)))
        s.p,s.v=np.vstack(s.p),np.vstack(s.v); s.t,s.s=np.concatenate(s.t),np.concatenate(s.s); s.o4=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); n=len(s.p); F=(np.arange(n)[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])).reshape(-1,3); me=bpy.data.meshes.new('grit'); me.from_pydata(np.zeros((n*4,3)).tolist(),[],F.tolist()); N=NT(bpy.data.materials.new('grit')); N.out(N.add('ShaderNodeMixShader',{0:.35,1:N.add('ShaderNodeBsdfDiffuse',{0:(.55,.36,.19)}),2:N.add('ShaderNodeBsdfTranslucent',{0:(.75,.50,.27)})})); 
        if spark: N=NT(bpy.data.materials.new('spark')); N.out(N.add('ShaderNodeEmission',{0:(1.,.55,.18),1:42.})); s.v=s.v*1.9
        s.life=.24 if spark else 9.; me.materials.append(N.m); s.ob=common.link(bpy.data.objects.new('grit',me)); s.vel=me.attributes.new('velocity','FLOAT_VECTOR','POINT')
    def at(s,t): x=np.maximum(t-s.t,0); k=np.clip(.010/s.s,2,9); e=(1-np.exp(-k*x))/k; q=s.p+s.v*e[:,None]; q[:,2]-=np.where(x<.4,4.9*x*x*.8,.63+3.0*(x-.4)); return q,(t>s.t)&(q[:,2]>.01)&(t-s.t<s.life*(.5+(s.v[:,0]*97)%1.))
    def put(s,t,blur): q,on=s.at(t); q2,_=s.at(t+1/96); q1,_=s.at(t-1/96); z=np.where(on,s.s,0.)[:,None,None]; s.ob.data.vertices.foreach_set('co',(q[:,None]+z*s.o4).astype('f').ravel()); s.vel.data.foreach_set('vector',(np.repeat((q2-q1)*2,4,0)*(1 if blur else 0)).astype('f').ravel()); s.ob.data.update()
def straps(s,O):
    """the second strap goes round HIS forearm, where it lies when the shields press"""
    import gun; t=37.4; P,_,M,_=s.arms(t); q=[(np.array(P.head(b+'.L'))-M[:3,3])@M[:3,:3] for b in ('lowerarm01','wrist')]; k=np.clip((q[1][1]-.085-q[0][1])/max(1e-3,q[1][1]-q[0][1]),.25,.95); c=q[0]*(1-k)+q[1]*k; x,y,z=c; print(s.name,'forearm in the shield',np.round(c,3)); out=[]
    for o in O:
        if o.name.split('.')[0]=='grip': m=o.data.materials[0]; bpy.data.objects.remove(o); out.append(gun.tube('grip',gun.spline([(-.078,.186,.018),(-.072,.187,-.035),(-.052,.188,-.068),(-.02,.188,-.070),(.02,.188,-.070),(.052,.188,-.068),(.072,.187,-.035),(.078,.186,.018)],44),.0142,m,14)); continue      # as thick as his fist is closed
        if o.name.split('.')[0]!='armstrap': out.append(o); continue
        m=o.data.materials[0]; bpy.data.objects.remove(o); out.append(band('armstrap',gun.spline([(x*.75-.05,y,.045),(x-.052,y,z*.55),(x-.050,y,z-.012),(x-.028,y,z-.046),(x+.028,y,z-.046),(x+.050,y,z-.012),(x+.052,y,z*.55),(x*.75+.05,y,.045)],44),.046,m))
    return out
def props(s,wood):
    """his own shield and weapon"""
    import kit; O=worn(straps(s,kit.shield(dict(hide=(.050,.022,.013) if s.name[0]!='E' else (.030,.031,.034),midboss=s.name in('rider9','E1'),rimbrass=s.name=='rider9')))); W=soldier.talwar() if s.sword else kit.spear(dict(seed=len(s.name)+ord(s.name[-1]),tassel=(.26,.022,.014) if s.name[0]!='E' else (.05,.07,.13),spear=2.45+.08*(ord(s.name[-1])%4))); return O,W
def build(strands=1.):
    import ruin, shoot, actor, day, world, kit
    cfg=CFG; st=ruin.stone('sandstone',SUN,cfg); shoot.evening(BEAR,34.,1.,5.,fill=.80); M=wallmat(); ruin.wall(M,-8.6,30.,8.6,gap,st)
    # behind the gap the dust hangs in the sun: from there the light comes towards us
    back=-U*(WALL+7.); a=common.light('AREA',900,(1,.80,.55),(*back,5.5),(0,0,.6),7.); a.visible_camera=False
    b_=common.light('AREA',95,(1,.76,.52),(-4.2,-5.6,2.6),(.2,0,1.3),3.2); b_.visible_camera=b_.visible_glossy=False      # the bright earth throws light into the faces
    bpy.ops.mesh.primitive_plane_add(size=1); bpy.data.objects.remove(bpy.context.object); r=np.random.default_rng(1); x=np.linspace(-1,1,280); x=np.sign(x)*np.abs(x)**1.5*62; X_,Y_=np.meshgrid(x,x); G=np.c_[X_.ravel(),Y_.ravel(),np.zeros(X_.size)]; G[:,2]=relief(G[:,:2]); n=280; me=bpy.data.meshes.new('earth'); me.from_pydata(G.tolist(),[],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]); me.shade_smooth(); me.materials.append(ruin.earth(SUN,cfg)); common.link(bpy.data.objects.new('earth',me))
    R=[]; W=lambda a,b: U*a+V*b
    for i in range(120):      # the fallen blocks lie to both sides of the way, as at the end of the wall film
        s=1 if r.random()<.5 else -1; a=-WALL+r.uniform(-1.6,2.6); b=(3.3+abs(r.normal(0,1.5))) if s>0 else -(2.55+abs(r.normal(0,1.5))); z=.42+.75*r.random()**1.6; p=W(a,b); d=p-np.array([-1.95,-3.95])
        if np.hypot(*d)<2.3 or (s<0 and a>-3.0): continue
        R.append((*p,z,max(0,(1.1-abs(a+WALL)*.4)*r.uniform(0,.8)-(.3 if i%2 else .9))))
    ruin.rubble(R,st); ruin.rubble([(*W(-WALL+r.uniform(-1,3.2),(1 if r.random()<.55 else -1)*r.uniform(2.3,4.4)),r.uniform(.10,.28)) for _ in range(170)],st,'chunks',31)
    lanes=[0,-1.22,1.22,2.45]; free=lambda x,y: min(abs(np.array([x,y])@V-l) for l in lanes)<.33 and abs(np.array([x,y])@U)<9; ruin.pebbles(1500,(-6,7,-3.4,7),st,free)
    plants(cfg)
    COL.clear(); ups=[]; L=men_()
    there=lambda n: os.path.exists(common.TMP+f'act_{n}.npz')
    if not all(there(n) for n in L): print('NOT ALL MEN ARE THERE, first: python scene9.py cast   missing:',[n for n in L if not there(n)],flush=True)
    for n,s in L.items():
        if not there(n): continue
        A=actor.Actor(n,s.mimic,s.look,far=0 if n in ('rider9','A1','E1','E5') else 1); A.shift=np.r_[(s.motion(A.t0).local()[0]-A.z['root'][0])[:2],0]; A.shift*=np.abs(A.shift)>.003; O,Wp=props(s,None); near=[(o,np.array(o.matrix_basis)) for o in O]; ww=[(o,np.array(o.matrix_basis)) for o in Wp]
        def up(t,blur,A=A,s=s,near=near,ww=ww):
            A.put(t,blur); h=.25/24; S=[s.shield_at(t+k) for k in (-h,0,h)]; Q=[s.spear(t+k) for k in (-h,0,h)]
            for o,m in near: shoot.key(o,*[x@m for x in S],blur)
            for o,m in ww: shoot.key(o,*[x@m for x in Q],blur)
        ups.append(up)
    for i,(n,a,b,lag,dye) in enumerate(BEHIND):
        if there(n): ups.append(second(n,a,b,lag,dye,L[n]))
    # the depth of the picture: the same far men once more, elsewhere (copies, no memory)
    for k,(da,db) in ((3,(-7.,1.2)),(5,(-6.5,-1.5)),(6,(2.2,1.9)),(7,(1.2,3.6)),(8,(2.6,2.8))):
        if k<len(COL): o=common.link(bpy.data.objects.new('more',None)); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; o.location=(*(U*da+V*db),0)
    for k,o_ in COMING:      # those who come through the gap behind him when the shields meet; placed by where they END: behind our line, never through it
        if k>=len(COL): continue
        o=common.link(bpy.data.objects.new('more',None)); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; o.location=(*(U*(o_[0]-BEHIND[k][1])+V*(o_[1]-BEHIND[k][2])),0)
    hit=lambda n,t0: L[n].shield_at(t0)[:3,3]+L[n].shield_at(t0)[:3,2]*.09
    rim=lambda n,t0,q: (lambda M: M[:3,3]+M[:3,:3]@np.array([.27*math.cos(q),.27*math.sin(q),.02]))(L[n].shield_at(t0))
    sp=Grit([(TC,rim('rider9',TC,.6),26),(TC+.02,rim('rider9',TC,-.5),20),(37.25,rim('A2',37.25,.4),16),(TC+.42,rim('rider9',TC+.42,.9),12)],SUN,cfg,spark=True); ups.append(sp.put)
    gr=Grit([(TC,hit('rider9',TC),2500),(37.25,hit('A2',37.25),1200),(37.45,hit('A3',37.45),700)],SUN,cfg); ups.append(gr.put)
    def up(t,blur): [u(t,blur) for u in ups]
    return up
def second(n,a,b,lag,dye,s):
    """the same man once more, 'lag' seconds later, farther back and to the side; dye: another coat"""
    import actor, shoot; c=bpy.data.collections.new('far%d'%len(COL)); bpy.context.scene.collection.children.link(c); COL.append(c); A=actor.Actor(n,s.mimic,(lambda t: s.look(t)+A.shift),far=1 if len(COL) in (1,4,6) else 2,col=c); pa=lambda t: s.walk.path(t); mine=float(-U@pa(36.9)*-1); off=U*(a-(pa(39.6)@U))+V*(b-(pa(39.6)@V)); off=np.array([*off,0]); A.shift=off; O,Wp=props(s,None); [(c.objects.link(o),bpy.context.scene.collection.objects.unlink(o)) for o in O+Wp]; E=np.eye(4); E[:3,3]=off; near=[(o,np.array(o.matrix_basis)) for o in O]; ww=[(o,np.array(o.matrix_basis)) for o in Wp]
    if dye:
        for o,_ in A.cl:
            for m in (o.data.materials if o else []):
                if m and m.name.startswith('coat_cloth'):
                    N=m.node_tree
                    for q in N.nodes:
                        if q.type=='BSDF_PRINCIPLED': l=q.inputs['Base Color'].links[0].from_socket; h=N.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[0].default_value=.85; N.links.new(l,h.inputs[6]); h.inputs[7].default_value=(*dye,1); N.links.new(h.outputs[2],q.inputs['Base Color'])
    def up(t,blur):
        t=t-lag; A.put(t,blur); h=.25/24
        for o,m in near: shoot.key(o,*[E@s.shield_at(t+k)@m for k in (-h,0,h)],blur)
        for o,m in ww: shoot.key(o,*[E@s.spear(t+k)@m for k in (-h,0,h)],blur)
    return up
if __name__=='__main__':
    k=sys.argv[1]
    if k=='clay': clay_film(sys.argv[2],*(int(x) for x in sys.argv[3:]))
    elif k=='cast':
        import cast
        for n in sys.argv[2:] or list(men_()):
            if not os.path.exists(common.TMP+f'act_{n}.npz'): cast.cast(n,people.MEN[n],men_()[n].motion,T0-1/24,T1+1/24,near=n in ('rider9','A1','E1','E5'))
    else: import shoot; shoot.film(9)
