"""Scene 7 of "The Drum": 0:29 to 0:30.833, full warm morning sun.    python scene7.py first last width samples folder [step]
Pictures 684..751 of the film (12 more before and after 696..739). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
Both arms high; he strikes both drums with all his strength at 30.0 s (picture 720). The elbows are led by a direction that never lies along the arm (straight out from the body), so they cannot flip."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Quaternion
import common, men, d_pose, drummer
d_pose.DR['n']=Vector((0,-.004,1)).normalized()       # here the drums stand level: so the low camera sees the skin jump
import day, grip, strong, ranks
d_pose.take=grip.take
from scene1 import ease, kf, ring
from day import NRM
T0=30.; E0=np.array([0.,-.10,1.60]); RB=.0215       # RB: thickness of the stick's head
SUN=np.array([-.82,-.46,.34]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(1.0,.79,.52),top=(.09,.27,.74),sky=1.5,fill=.48,dist=150,**{'from':8})
DEEP=.020; FAC=.72-.10*math.cos(.078/.33*26)*math.exp(-.35)       # how far the skin is pushed in; what of it is felt where the stick falls
def q_(t,keys):
    for (a,A,_),(b,B,w) in zip(keys[:-1],keys[1:]):
        if t<=b: x=min(1,max(0,(t-a)/(b-a))); return A+(B-A)*(ease(x) if w=='s' else x**1.85 if w=='h' else 1-(1-x)**2.4)
    return keys[-1][1]
# q: 1 = arms high, 0 = on the skin. His right arm goes higher and farther back and leads; the left follows and is lower
def lift(t,S):
    if S=='R': return q_(t,[(28.4,.80,''),(29.58,1.,'s'),(29.63,1.,'s'),(T0,0.,'h'),(T0+.028,0.,''),(T0+.17,.135,'r'),(T0+.62,.10,'s'),(T0+1.5,.20,'s')])
    return q_(t,[(28.4,.62,''),(29.64,.93,'s'),(29.665,.93,'s'),(T0,0.,'h'),(T0+.028,0.,''),(T0+.15,.095,'r'),(T0+.62,.065,'s'),(T0+1.5,.13,'s')])
def hand(q,S):
    """where fist and stick are: the fist runs on a wide bow before him; the stick hangs behind and whips over at the end"""
    s=1 if S=='L' else -1; th=math.radians(-17+q**.80*(158 if S=='R' else 138)); d=np.array([-s*(.17+(.22 if S=='R' else .02)*q),-math.cos(th),math.sin(th)]); d/=np.linalg.norm(d); hit=np.array(d_pose.skinpt(S,-s*.05,.06))+NRM*(RB-DEEP*FAC)
    d0=np.array([-s*.17,-math.cos(math.radians(17)),-math.sin(math.radians(17))]); d0/=np.linalg.norm(d0); A=hit-d0*d_pose.LEN; B=np.array([-.375,-.02,1.895]) if S=='R' else np.array([.43,-.20,1.775]); C=np.array([s*.46,-.60,1.60])
    g=A*(1-q)**2+2*C*q*(1-q)+B*q*q
    return g,d
def side(q,S):
    s=1 if S=='L' else -1; g,d=hand(q,S); a=np.array([s*.12,-.25,-1.])*(1-q)+np.array([s*-.25,-1.,.15])*q; e=np.array([s*.80,.80,-.55])*(1-q)+np.array([s*1.,-.42,-.12])*q; a=Vector(a); d_=Vector(d); a=a-d_*a.dot(d_); a.rotate(Quaternion(d_,math.radians(42 if S=='R' else -48)))      # so the wrist is not bent sharply
    return dict(tip=Vector(g+d*d_pose.LEN),dir=Vector(d),palm=a,elbow=Vector(np.array([s*.2,-.05,1.42])+10*e),**{'raise':q})
def stance(t):
    """he draws himself up and back, then the whole body falls into the blow: shoulders and head go with it"""
    br=(.5+.7*ease((t-30.2)/.4))*math.sin(2*math.pi*(t+.3)/2.2)
    return dict(R=side(lift(t,'R'),'R'),L=side(lift(t,'L'),'L'),lean=kf(t,[(28.4,0),(29.56,-8),(29.64,-8),(30.035,24),(30.36,16),(31.5,9)])+br,nod=kf(t,[(28.4,28),(29.56,33),(29.64,33),(30.04,13),(30.40,-11),(31.5,-8)])-br*.5,look=kf(t,[(28.4,-2),(29.9,-4),(30.6,-6),(31.5,-6)]),turn=kf(t,[(28.4,-10),(29.58,-14),(29.66,-14),(30.04,-3),(30.5,-7),(31.5,-9)]),tilt=kf(t,[(28.4,-3),(29.6,-5),(30.03,1),(30.6,-3),(31.5,-3)]))
def head(t,S): c=side(lift(t,S),S); return np.array(c['tip'])
def dent(t,S):
    h=float((head(t,S)-np.array(d_pose.skinpt(S)))@NRM)
    return max(0,RB-h)/FAC if t<=T0 else (max(ring(t,T0,DEEP),(RB-h)/FAC) if h<RB+.02 else ring(t,T0,DEEP))
def camera(t):
    """low over the rim, near; slowly in; it gives a little with the blow"""
    q=(t-28.5)/2.8; f=ease((t-29.75)/.42); a=np.array([-.30+.05*q,-1.50+.12*q,1.010+.004*q]); b=np.array([.015,-.10,1.296+.010*q-.030*f]); return a,b,27.5
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist7.npz'); C['sweat']=520; C['iris']=(.026,.011,.0045); a,b,ln=camera(t)
    for k,v in (('left',.55),('right',.55)): C['shape']['targets']['expression/units/caucasian/eyebrows-%s-down'%k]=v      # his brows are drawn down with the strain
    st=stance(t); g=math.radians(max(0,st['lean']+st['nod']+kf(t,[(28.4,21),(29.7,21),(30.0,15),(30.4,6),(31.5,6)]))); gz=E0+3.3*np.array([-.10,-math.cos(g),-math.sin(g)])      # the eyes stay in the middle of the lids: ahead, at the blow on the drums, then to us
    I=drummer.build(C,st,gaze=tuple(gz),strands=strands,hit=dict(R=dent(t,'R'),L=dent(t,'L')))
    day.open_bowl(); day.wet(1.,.20); day.eyes(); 
    if strands: day.drops(2600)
    day.morning(t,SUN,CFG,16.5,(1,.74,.45),False); ranks.place(t); [day.leap(t,T0-.005,S,17000,s,1.35) for S,s in (('R',1),('L',2))]
    day.glint(a+np.array([-.42,.05,.34]),170,.055); e=np.array(I['eye']); common.light('AREA',14,(1,.86,.70),tuple(E0+[1.5,-1.7,-.25]),tuple(E0),1.2).visible_glossy=False
    day.finish(a,b,ln,1.5,e+[-.02,-.03,0],w,spp,out,seed,-.22,'AgX - High Contrast'); return I
def speed(t): return float(np.linalg.norm(head(t+.25/24,'R')-head(t-.25/24,'R'))/(.5/24))
if __name__=='__main__': day.film(draw,speed,24,.7,.1,.011)      # the shutter opens just before the moment of the picture: so 720 shows the sticks on the skin
