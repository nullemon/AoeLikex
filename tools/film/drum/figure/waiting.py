"""waiting.py tools_blender_folder drum_folder : fourteen men who wait at night, each in his own stance -> backdrop.npz (bodies of tools/blender/opening_people.py; face +x)"""
import sys,os,math; sys.path[:0]=[sys.argv[2],sys.argv[1]]; _h=os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('HERO_TMP',_h)
import numpy as np, host, opening_people as OP, opening_army as OA
from opening_people import *
def ball(n): return getattr(OP,n)
move,rot,about=[getattr(OP,n) if hasattr(OP,n) else getattr(OA,n) for n in ('move','rot','about')]; H0,K0,A0=OP.H0,OP.K0,OP.A0
# hip: sideways shift (+ his left), down; feet: (x,y,turn) left, right; body: lean twist nod look side; arms: hand place in the chest's axes (x, y outwards, z), hint; spear: hand side or None, lean of the shaft; shield: 'thigh','ground',None
P=[
 dict(hip=(.035,.012),feet=((0,.085,10),(.05,-.12,-16)),b=(1,4,6,10,-2),spear=-1,sp=(.17,-.25,1.13),tilt=(.01,.015),free=(.03,.235,.74),shield=None),
 dict(hip=(-.035,.012),feet=((.06,.12,18),(0,-.085,-8)),b=(0,-5,2,-14,2),spear=-1,sp=(.15,-.27,1.22),tilt=(.0,.0),free=(.05,.24,.75),shield='thigh'),
 dict(hip=(.0,.005),feet=((0,.09,8),(0,-.09,-8)),b=(-1,0,0,0,0),spear=-1,sp=(.13,-.26,1.02),tilt=(.02,-.01),free=(.02,.235,.735),shield='thigh'),
 dict(hip=(.045,.016),feet=((0,.08,8),(.10,-.10,-22)),b=(7,6,14,0,-3),spear=-1,sp=(.24,-.12,1.34),tilt=(-.07,.05),free=(.24,.03,1.27),shield=None,two=1),      # leans on it with both hands
 dict(hip=(-.02,.008),feet=((.03,.10,12),(-.02,-.09,-10)),b=(2,8,8,34,0),spear=1,sp=(.16,.26,1.10),tilt=(.01,-.02),free=(.03,.235,.74),shield=None),      # the spear in the left hand, looks aside
 dict(hip=(.03,.012),feet=((0,.09,8),(.07,-.11,-14)),b=(0,0,12,-30,0),spear=-1,sp=(.14,-.25,.98),tilt=(.03,.0),free=(.10,.27,.80),shield='ground'),
 dict(hip=(0,.47),feet=((.16,.13,16),(-.02,-.14,-18)),b=(26,0,-14,6,0),spear=-1,sp=(.30,-.17,1.24),tilt=(-.03,.03),free=(.42,.12,.98),shield=None),      # crouches
 dict(hip=(-.04,.014),feet=((.08,.11,20),(0,-.08,-6)),b=(-3,-4,4,12,2),spear=None,sp=None,tilt=None,free=(.17,.02,1.13),shield=None,cross=1),      # arms folded
 dict(hip=(.02,.008),feet=((0,.085,6),(.02,-.10,-12)),b=(3,0,18,0,0),spear=-1,sp=(.16,-.24,1.18),tilt=(.0,.02),free=(.04,.23,.74),shield=None),
 dict(hip=(.0,.006),feet=((.02,.095,14),(0,-.095,-14)),b=(1,3,3,18,0),spear=1,sp=(.14,.27,1.20),tilt=(.02,.02),free=(.05,-.24,.75),shield='thigh'),
 dict(hip=(-.045,.018),feet=((.11,.09,24),(0,-.075,-6)),b=(5,-6,6,-20,3),spear=-1,sp=(.12,-.24,1.30),tilt=(-.05,.06),free=(.02,.235,.74),shield=None),
 dict(hip=(.03,.55),feet=((.24,.10,8),(-.20,-.12,-10)),b=(12,0,6,-8,0),spear=1,sp=(.30,.17,1.22),tilt=(.0,-.02),free=(.36,-.10,.95),shield='ground',kneel=1),      # rests on one knee
 dict(hip=(.01,.005),feet=((0,.085,10),(.03,-.10,-10)),b=(-2,2,-3,-10,0),spear=None,sp=None,tilt=None,free=(.14,.05,.93),shield=None,clasp=1),      # hands before the belt
 dict(hip=(-.03,.012),feet=((.05,.115,14),(0,-.085,-10)),b=(2,4,10,5,1),spear=-1,sp=(.15,-.25,1.06),tilt=(.02,.03),free=(.05,.245,.76),shield='thigh')]
def pose(m,p):
    z=m.size; hs,hd=p['hip']; root=move((0,hs,-hd*z-.012))@about((0,0,.95*z),rot('y',2),rot('x',hs*70)); B=m.spine(root,*p['b'])
    for k,sd,(x,y,w) in (('L',1,p['feet'][0]),('R',-1,p['feet'][1])):
        an=V3(A0[0],A0[1]*sd,A0[2])*z; q=lambda v: V3(v[0],v[1]*sd,v[2]); pit=0; up=0
        if p.get('kneel') and sd<0: pit,up=52,.05
        F0=move((x*z,y*z,up))@rot('z',w)@rot('y',pit)@move(-V3(0,an[1],0)); aw=(F0@np.append(an,1))[:3]; lw=m.limb(B,B['pelvis'],q(H0),q(K0),q(A0),aw,V3(1,.25*sd,0),('thigh'+k,'shin'+k)); F0[:3,3]+=lw-aw; B['foot'+k]=F0
    C=B['chest']; at=lambda v:(C@np.append(np.array(v)*z,1))[:3]; s=p['spear']; T=OA.Things(); pl={}
    if s:
        m.hand(B,s,at(p['sp']),(-.5,.35,-.8)); m.hand(B,-s,at(p['free']),(-.5,.45,-.8) if p.get('two') or p['hip'][1]>.3 else (-1,.22,-.1))
        g=m.grip(B,s,V3(p['tilt'][0],p['tilt'][1],1)); long=m.g.uniform(2.25,2.65); OA.spear(T,'spear',long,m.g,g[2,3]/g[2,2]); pl['spear']=g
    else:
        if p.get('cross'): m.hand(B,1,at((.185,-.06,1.16)),(-.2,1,-.6)); m.hand(B,-1,at((.150,-.06,1.09)),(-.2,1,-.6))
        else: m.hand(B,1,at((.170,.045,.92)),(-.5,.8,-.3)); m.hand(B,-1,at((.175,.045,.89)),(-.5,.8,-.3))
    f=-s if s else 1
    if p['shield']:
        r=m.g.uniform(.25,.29); OA.shield(T,'shield',r); h=(B['hand'+('L' if f>0 else 'R')]@np.append(V3(.03,.50*f,.87)*z,1))[:3]
        Q=np.eye(4)
        if p['shield']=='thigh': Q=move((h[0]+.02,h[1]+f*.045,h[2]-.10))@rot('x',-84*f)@rot('y',10)
        else: Q=move((.40 if p['hip'][1]>.3 else h[0]+.10,h[1]+.06*f if p['hip'][1]<.3 else .33*f*-1,r*.95))@rot('y',74)@rot('z',25)
        pl['shield']=Q
    if m.g.rand()<.55: OA.sword(T,'sword'); pl['sword']=B['pelvis']@move(V3(.02,.175,1.)*z)@rot('y',-20)
    return B,T,pl
O={}
for i,p in enumerate(P):
    m=OP.Man('spear' if i%3 else 'bearer',300+i,.017); B,T,pl=pose(m,p); st=[dict(name=n,F=F,mat=a,rest=V,col=c) for n,V,F,W,a,c in m.parts]+T.static(); Vs,F,C,G=host.gather(st,[m.mesh(B)+T.at(pl)],.015); V=Vs[0]; print(i,V.shape,len(F),V.min(0).round(2),V.max(0).round(2),flush=True); O['foot%d_v'%i]=V.astype('f4'); O['foot%d_f'%i]=F.astype('i4')
np.savez_compressed(os.path.join(_h,'backdrop.npz'),**O)
