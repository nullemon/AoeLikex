"""Scene 7 of "The Drum": 0:29 to 0:30.833, full warm morning sun.    python scene7.py first last width samples folder [step]
Pictures 684..751 of the film (12 more before and after 696..739). File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only.
Both arms high; he strikes the one great drum with both sticks, with all his strength at 30.0 s (picture 720). The elbows are led by a direction that never lies along the arm (straight out from the body), so they cannot flip."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Quaternion
import common, men, d_pose, drummer
import day, grip, strong, ranks, swing, greatdrum      # swing.py puts the one great drum straight before him
d_pose.take=grip.take
from scene1 import ease, kf, ring
from day import NRM
T0=30.; E0=np.array([0.,-.10,1.60])
SUN=np.array([-.82,-.46,.34]); SUN/=np.linalg.norm(SUN); CFG=dict(haze=(1.0,.79,.52),top=(.09,.27,.74),sky=1.5,fill=.48,dist=150,flat=True,mist=45,**{'from':8})
AT=greatdrum.SPOT      # where the two sticks fall on the one skin
# He strikes exactly as in scene 1: this is the second, great blow of swing.py (there at 4 s, here at T0). One stroke, one man, in both scenes
def own(t): return t-T0+swing.H2
def side(t,S): return swing.arm(own(t),S)
def stance(t):
    return swing.stance(own(t))
def head(t,S): return np.array(side(t,S)['tip'])
def dent(t,S):
    """how deep the blow of this stick pushes the skin in: as far as the stick presses it, then it swings by itself"""
    p=swing.press(own(t),S); r=ring(t,T0,.014); return max(p,r) if p>0 else r
def camera(t):
    """near, just high enough to see over the far rim, for the drum leans towards him; slowly in; it gives a little with the blow"""
    q=(t-28.5)/2.8; f=ease((t-29.75)/.42); a=np.array([-.24+.05*q,-2.06+.12*q,1.290+.004*q]); w=swing.soft(t-T0,[(-1.5,.05),(-1.15,.15),(-.72,1),(-.20,1),(0,.0),(1.5,0)]); b=np.array([.03,-.10,1.240+.010*q-.030*f+.205*w]); return a,b,23.5      # w: the camera follows the rising sticks a little
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz'); C['sweat']=520; C['iris']=(.026,.011,.0045); a,b,ln=camera(t)
    for k,v in (('left',.55),('right',.55)): C['shape']['targets']['expression/units/caucasian/eyebrows-%s-down'%k]=v      # his brows are drawn down with the strain
    st=stance(t); g=math.radians(max(0,st['lean']+st['nod']+kf(t,[(28.4,16),(29.0,16),(29.5,21),(29.8,21),(30.06,17),(30.48,6),(31.5,6)]))); gz=E0+3.3*np.array([-.10,-math.cos(g),-math.sin(g)])      # the eyes stay in the middle of the lids: ahead, at the blow on the drum, then to us
    had=set(bpy.data.objects); I=drummer.build(C,st,gaze=tuple(gz),strands=strands,hit={S:dent(t,S) for S in 'RL'})
    his=[o for o in bpy.data.objects if o not in had]; day.open_bowl(); day.wet(1.,.20); day.eyes(); 
    if strands: day.drops(2600)
    day.morning(t,SUN,CFG,16.5,(1,.74,.45),False); ranks.place(t); day.no_arm_shadow(his); [day.leap(t,T0-.005,S,17000,s,1.35,AT[S]) for S,s in (('R',1),('L',2))]
    day.glint(a+np.array([-.42,.05,.34]),170,.055); e=np.array(I['eye']); common.light('AREA',14,(1,.86,.70),tuple(E0+[1.5,-1.7,-.25]),tuple(E0),1.2).visible_glossy=False
    day.finish(a,b,ln,1.5,e+[-.02,-.03,0],w,spp,out,seed,-.22,'AgX - High Contrast'); return I
def speed(t): return float(np.linalg.norm(head(t+.25/24,'R')-head(t-.25/24,'R'))/(.5/24))
if __name__=='__main__': day.film(draw,speed,12,.5,.1,.02)      # the shutter opens just before the moment of the picture: so 720 shows the sticks on the skin
