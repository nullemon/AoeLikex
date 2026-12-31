"""How the drummer of scene 1 really strikes (the owner, 1 January 2027: the old stroke was robotic).
Like a whip: breath and trunk lead, then shoulder and elbow, then the wrist, the stick's head last; it hangs behind on the way up, still goes back while the hand comes down, whips over at the end,
springs off the skin by itself with a loose grip, and the other hand and the whole body answer.   python swing.py  -> numbers; clay film: swing_clay.py"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from scipy.interpolate import PchipInterpolator as PI
from mathutils import Vector, Quaternion
import d_pose, greatdrum
TILT=float(os.environ.get('TILT',9))      # the drum leans towards him, as great drums stand (the owner's pictures)
d_pose.DR.update(x=0.,y=float(os.environ.get('DRUMY',-.81)),z=float(os.environ.get('DRUMZ',.86)),r=greatdrum.R0,n=Vector((0,math.sin(math.radians(TILT)),math.cos(math.radians(TILT)))))      # one great drum straight before him (the owner, 1 January 2027); both sticks fall on it
LEN=d_pose.LEN; NR=np.array(d_pose.DR['n']); RB=.0275; H1,H2=2.,4.
def hitp(S): return np.array(d_pose.skinpt(S,*greatdrum.SPOT[S]))+NR*(RB-.006)
def way(ph,S,side=.17):
    ph=ph+TILT*max(0,1-(ph+17)/110); s=1 if S=='L' else -1; a=math.radians(ph); d=np.array([-s*side,-math.cos(a),math.sin(a)]); return d/np.linalg.norm(d)
# time from the stroke, fist from its place at the stroke (outwards, back, up; metres), angle of the stick (-17 on the skin, 90 upright, more: tipped back behind the head)
_UP=[(-1.06,.020,.020,.100,2),(-.89,.060,.060,.340,30),(-.735,.085,.170,.690,78),(-.59,.075,.285,.885,110),(-.44,.060,.340,.915,126),(-.30,.055,.360,.928,133),(-.185,.055,.345,.915,136),(-.130,.050,.235,.820,130),(-.080,.035,.085,.500,103),(-.038,.014,.005,.180,52),(0,0,0,0,-17)]
IN1=[(-2.20,.012,.018,.105,3),(-1.75,.004,.012,.080,-4),(-1.40,0,.008,.058,-9),(-1.12,.002,.008,.050,-10)]+_UP
OUT1=[(0,0,0,0,-17),(.010,0,0,-.002,-17),(.035,0,.002,.004,-3),(.085,.002,.006,.030,22),(.16,.006,.012,.068,33),(.27,.010,.018,.092,22),(.40,.012,.020,.090,5),(.50,.012,.021,.084,7),(.60,.007,.016,.066,-1),(.72,.003,.012,.062,-5),(.88,0,.008,.052,-6)]
IN2=[(-1.12,0,.008,.052,-6)]+_UP
OUT2=[(0,0,0,0,-17),(.012,0,0,-.003,-17),(.040,0,.002,.006,0),(.095,.003,.008,.036,26),(.18,.010,.018,.082,38),(.31,.016,.028,.112,27),(.42,.016,.028,.110,9),(.50,.014,.026,.100,12),(.62,.010,.020,.080,-3),(.80,.004,.012,.060,-11),(1.15,0,.006,.045,-13),(2.2,0,.006,.045,-13)]
def _sp(K): a=np.array(K,float); return PI(a[:,0],a[:,1:],axis=0)
_S=[(-9,H1,H1,_sp(IN1)),(H1,2.88,H1,_sp(OUT1)),(2.88,H2,H2,_sp(IN2)),(H2,99,H2,_sp(OUT2))]
def right(t):
    for a,b,h,f in _S:
        if t<=b: r=f.x[0],f.x[-1]; q=f(min(r[1],max(r[0],t-h))); return q[:3],float(q[3])
AHEAD,BEHIND=.030,.032      # the second, great blow: his right lands three quarters of a picture before the beat, his left as much after it
HIT={'R':(H1,H2-AHEAD),'L':(H1,H2+BEHIND)}
def second(t): return soft(t,[(-1,0),(2.62,0),(3.45,1),(4.35,1),(5.0,0),(6,0)])
def higher(o,ph,t,k):
    """the second time he reaches higher and farther back"""
    w=second(t)*max(0,min(1,(o[2]-.30)/.55)); return o*np.array([1,1+.10*w,1+k*w]),ph+7*w
def soft(t,K): a=np.array(K,float); return float(PI(a[:,0],a[:,1])(min(a[-1,0],max(a[0,0],t))))
LATE=0.      # at the blow his left hand comes a hair later; on the way up it is a good picture behind: a man, not a machine
def left(t):
    """the left hand does the same great stroke in its own way"""
    lag=.050*max(0,min(1,soft(t,[(-1,1),(1.70,1),(1.93,0),(2.02,0),(2.3,1),(3.70,1),(3.93,0),(4.02,0),(4.3,1),(6,1)]))); o,ph=right(t-LATE-lag); z=max(0,min(1,o[2]/.6)); return np.array([o[0]*1.08+.012*z,o[1]*.94,o[2]*(1-.030*z)]),ph-6*z*max(0,(ph+17)/150)
_f=lambda k,d: float(os.environ.get(k,d))
SIDE=dict(R=_f('SR',0.02),L=_f('SL',0.04)); ROLL=_f('RR',50.5); TOP=_f('TOP',17); OPEN=_f('OPEN',0.4); ELX=_f('EX',0.88); ELY=_f('EY',-0.14); UX=_f('UX',1.6); UY=_f('UY',0.6); INW=_f('INW',-0.08)
def live(t,s): return np.array([.004*math.sin(t*2.1+s),.005*math.sin(t*1.7+2*s),.007*math.sin(t*2.9+1.3*s)+.004*math.sin(t*4.3+s)])      # he waits, but he lives
def arm(t,S):
    s=1 if S=='L' else -1; t0=t; t=t+(AHEAD if S=='R' else -BEHIND)*second(t); f=right if S=='R' else left; o,ph=f(t); o,ph=higher(o,ph,t0,.055 if S=='R' else .035); q=max(0,min(1,(ph+17)/150)); w=max(0,min(1,(o[2]-.02)/.05)); o=o+live(t,s)*w; ph=ph+(2.2*math.sin(t*2.3+s))*w; d=way(ph,S,SIDE[S]-OPEN*q); g=hitp(S)-way(-17,S,SIDE[S])*LEN+o*np.array([s,1,1])+np.array([-s*INW*max(0,min(1,o[2]/.95)),0,0])
    lead=f(t+.045)[0]; up=max(0,min(1,lead[2]/.96)); up=up*up*(3-2*up)*.6+up*.4      # shoulder and elbow are a little ahead of the hand
    a=np.array([-s*1.,0.,-.10]);      # like a hammer: the thumb on top, the palms look at each other (the owner's picture)
    e=np.array([s*ELX,ELY,-1.])*(1-up)+np.array([s*UX,UY,-.12])*up; a=Vector(a); dv=Vector(d); a=a-dv*a.dot(dv); a.rotate(Quaternion(dv,math.radians(-s*(ROLL+(TOP-ROLL)*q))))
    return dict(tip=Vector(g+d*LEN),dir=dv,palm=a,elbow=Vector(np.array([s*.2,-.05,1.42])+10*e),loose=loose(t-(LATE if S=='L' else 0)),**{'raise':up*(1 if S=='R' else .95)})
def loose(t):
    """the last fingers hold only at the blow; before and after they let the stick play"""
    return .06*soft(t,[(-1,.5),(1.2,.45),(1.6,.9),(1.88,1.),(1.985,0),(2.015,0),(2.07,1.),(2.35,.7),(2.8,.45),(3.55,.95),(3.86,1.),(3.985,0),(4.015,0),(4.08,1.),(4.4,.7),(5,.35),(6,.35)])
def body(t,idle,top,hit,after,rest):
    """one line of the body through both blows: idle, gathered at the top, at the blow, just after, at rest"""
    return soft(t,[(-1,idle),(.85,idle),(1.10,idle),(1.62,top),(1.80,top),(2.03,hit),(2.28,after),(2.75,idle),(3.02,idle),(3.60,top*1.06),(3.80,top*1.06),(4.035,hit*1.06),(4.30,after),(4.95,rest),(6,rest)])
def great(t,top,hit,after):
    """what the second blow has more than the first: gathered, at the blow (the weight drops into the knees), just after"""
    return soft(t,[(-1,0),(2.95,0),(3.58,top),(3.80,top),(4.045,hit),(4.30,after),(4.95,0),(6,0)])
def flesh(t):
    """belly and chest follow the second blow a picture later and swing out; metres up"""
    q=t-H2-.030; return 0. if q<=0 else -math.exp(-q/.17)*math.sin(2*math.pi*q/.27)*min(1,q/.02)
def stance(t):
    br=math.sin(2*math.pi*(t+.55)/3.3)
    return dict(R=arm(t,'R'),L=arm(t,'L'),
        lean=body(t,10,-11,24,17,5)+great(t,-2.0,3.5,1.5)+(.6+.7*math.exp(-((t-2.68)/.35)**2))*br,
        turn=body(t,-1,-3.5,1.6,.3,-1)+great(t,-5.5,6.0,3.2)+.8*math.sin(t*1.5),
        tilt=body(t,0,-1.8,1.4,0,-.6)+great(t,-2.4,2.2,.8)+.7*math.sin(t*1.25+1),
        nod=soft(t,[(-1,14),(1.10,14),(1.62,17),(1.80,17),(2.02,6),(2.10,13),(2.45,12),(3.0,13),(3.60,17),(3.80,17),(4.0,4),(4.09,12),(4.32,7),(4.85,-4),(6,-5.5)])-.5*br,
        sway=(.006*math.sin(t*1.25),body(t,0,.040,-.050,-.028,0)+.003*math.sin(t*1.7),body(t,0,.024,-.060,-.030,0)+great(t,.008,-.038,-.016)),      # hips: back and up on the toes while he gathers; forward and down, the knees give, into the blow
        look=soft(t,[(-1,-5),(3,-6),(4.1,-6),(4.8,-8.5),(6,-8.5)]))
def tip(t,S='R'): return np.array(arm(t,S)['tip'])
def press(t,S='R'): return max(0.,(RB-.006)-float((tip(t,S)-np.array(d_pose.skinpt(S)))@NR))      # how deep the stick's head stands in the skin
if __name__=='__main__':
    for t in np.arange(.8,5,1/24): o,ph=right(t); v=np.linalg.norm(tip(t+.004)-tip(t-.004))/.008; print(round(t*24),o.round(3),round(ph),'speed',round(v,1),'tip above skin',round(float((tip(t)-hitp('R'))@NR)*1000))
