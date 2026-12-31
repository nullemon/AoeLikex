"""How the drummer of scene 1 really strikes (the owner, 1 January 2027: the old stroke was robotic).
Like a whip: breath and trunk lead, then shoulder and elbow, then the wrist, the stick's head last; it hangs behind on the way up, still goes back while the hand comes down, whips over at the end,
springs off the skin by itself with a loose grip, and the other hand and the whole body answer.   python swing.py  -> numbers; clay film: swing_clay.py"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from scipy.interpolate import PchipInterpolator as PI
from mathutils import Vector, Quaternion
import d_pose, greatdrum
d_pose.DR.update(x=0.,y=float(os.environ.get('DRUMY',-.81)),z=.93,r=greatdrum.R0,n=Vector((0,0,1)))      # one great drum straight before him (the owner, 1 January 2027); both sticks fall on it
LEN=d_pose.LEN; NR=np.array(d_pose.DR['n']); RB=.0215; H1,H2=2.,4.
def hitp(S): return np.array(d_pose.skinpt(S,*greatdrum.SPOT[S]))+NR*(RB-.006)
def way(ph,S,side=.17):
    s=1 if S=='L' else -1; a=math.radians(ph); d=np.array([-s*side,-math.cos(a),math.sin(a)]); return d/np.linalg.norm(d)
# time from the stroke, fist from its place at the stroke (x out to his right is -, y back, z up; metres), angle of the stick (-17 on the skin, 90 upright, more: behind)
IN1=[(-2.20,-.02,.03,.105,6),(-1.75,-.01,.02,.070,-8),(-1.38,0,.008,.030,-21),(-1.12,0,.006,.027,-21),(-.98,.002,.002,.019,-18.5),(-.80,-.020,.012,.108,-31),(-.62,-.055,.045,.232,-12),(-.46,-.085,.085,.325,34),(-.34,-.098,.108,.368,70),(-.25,-.095,.104,.352,93),(-.16,-.070,.068,.245,98),(-.085,-.034,.024,.098,68),(-.038,-.012,.006,.030,26),(0,0,0,0,-17)]
OUT1=[(0,0,0,0,-17),(.010,0,0,-.002,-17),(.035,0,.002,.004,-3),(.085,-.002,.006,.022,20),(.16,-.006,.012,.050,30),(.27,-.010,.018,.075,21),(.40,-.012,.020,.080,5),(.50,-.012,.021,.076,8),(.60,-.007,.016,.058,-1),(.72,-.003,.012,.061,-5),(.88,0,.008,.052,-6)]
IN2=[(-1.12,0,.008,.052,-6),(-1.00,.002,.006,.046,-9.5),(-.84,-.030,-.010,.135,-34),(-.66,-.090,-.030,.390,-16),(-.50,-.105,.015,.630,38),(-.38,-.065,.090,.745,92),(-.29,-.035,.120,.765,126),(-.205,-.045,.092,.705,143),(-.130,-.070,.0,.500,128),(-.070,-.050,-.028,.215,76),(-.030,-.020,-.012,.066,28),(0,0,0,0,-17)]
OUT2=[(0,0,0,0,-17),(.012,0,0,-.003,-17),(.040,0,.002,.006,0),(.095,-.003,.008,.032,28),(.18,-.010,.018,.072,41),(.31,-.016,.028,.105,28),(.42,-.016,.028,.108,9),(.50,-.014,.026,.100,13),(.62,-.010,.020,.080,-3),(.80,-.004,.012,.060,-13),(1.15,0,.006,.032,-20),(2.2,0,.006,.029,-21)]
def _sp(K): a=np.array(K,float); return PI(a[:,0],a[:,1:],axis=0)
_S=[(-9,H1,H1,_sp(IN1)),(H1,2.88,H1,_sp(OUT1)),(2.88,H2,H2,_sp(IN2)),(H2,99,H2,_sp(OUT2))]
def right(t):
    for a,b,h,f in _S:
        if t<=b: r=f.x[0],f.x[-1]; q=f(min(r[1],max(r[0],t-h))); return q[:3],float(q[3])
def soft(t,K): a=np.array(K,float); return float(PI(a[:,0],a[:,1])(min(a[-1,0],max(a[0,0],t))))
LATE=float(os.environ.get('LATE',.002))      # his left hand comes a hair later: a man, not a machine
def left(t):
    """the left hand does the same great stroke, in its own way: a little lower, a little wider, the stick a little less far behind"""
    o,ph=right(t-LATE); z=max(0,min(1,o[2]/.6)); return np.array([-o[0]*1.10+.012*z,o[1]*.92-.008*z,o[2]*(1-.055*z)+.0035*math.sin(t*2.3+.6)*(1 if o[2]>.012 else 0)]),ph-7*z*max(0,(ph+17)/150)
SIDE=dict(R=float(os.environ.get('SR',.60)),L=float(os.environ.get('SL',.63))); ROLL=float(os.environ.get('RR',1.2)); ELX=float(os.environ.get('EX',-.12)); ELY=float(os.environ.get('EY',.10)); TOP=float(os.environ.get('TOP',33)); OPEN=float(os.environ.get('OPEN',.06))      # sticks turned inwards on the skin; above they open, clear of the head
def arm(t,S):
    s=1 if S=='L' else -1; f=right if S=='R' else left; o,ph=f(t); q=max(0,min(1,(ph+17)/158)); d=way(ph,S,SIDE[S]-OPEN*q); g=hitp(S)-way(-17,S,SIDE[S])*LEN+o+np.array([-s*float(os.environ.get('INW',.02))*max(0,min(1,o[2]/.76)),0,0])
    lead=f(t+.045)[0]; up=max(0,min(1,lead[2]/.80)); up=up*up*(3-2*up)*.6+up*.4      # shoulder and elbow are a little ahead of the hand
    a=np.array([s*.12,-.25,-1.])*(1-q)+np.array([s*-.25,-1.,.15])*q; e=np.array([s*ELX,ELY,-1.])*(1-up)+np.array([s*1.,-.42,-.12])*up; a=Vector(a); dv=Vector(d); a=a-dv*a.dot(dv); a.rotate(Quaternion(dv,math.radians(-s*(ROLL+(TOP-ROLL)*q))))
    return dict(tip=Vector(g+d*LEN),dir=dv,palm=a,elbow=Vector(np.array([s*.2,-.05,1.42])+10*e),loose=loose(t-(LATE if S=='L' else 0)),**{'raise':up*(1 if S=='R' else .95)})
def loose(t):
    """the last fingers hold only at the blow; before and after they let the stick play"""
    return soft(t,[(-1,.5),(1.2,.45),(1.6,.9),(1.88,1.),(1.985,0),(2.015,0),(2.07,1.),(2.35,.7),(2.8,.45),(3.55,.95),(3.86,1.),(3.985,0),(4.015,0),(4.08,1.),(4.4,.7),(5,.35),(6,.35)])
def stance(t):
    br=math.sin(2*math.pi*(t+.55)/3.3)
    return dict(R=arm(t,'R'),L=arm(t,'L'),
        lean=soft(t,[(-1,8),(.75,8.5),(1.02,9.2),(1.52,1.5),(1.58,1.5),(2.045,13.5),(2.40,9.),(2.95,9.5),(3.48,-5.5),(3.55,-5.5),(4.05,15.),(4.45,8.),(5.2,5.),(6,4.5)])+(.6+.7*math.exp(-((t-2.68)/.35)**2))*br,
        turn=soft(t,[(-1,-1),(.9,-1),(1.53,-2.5),(1.58,-2.5),(2.03,1.2),(2.45,0),(2.95,-1),(3.49,-4),(3.55,-4),(4.035,1.8),(4.5,.3),(6,-1)]),
        tilt=soft(t,[(-1,0),(1.6,-2.),(2.06,1.8),(2.6,0),(3.6,-3.5),(4.07,2.5),(4.7,-.5),(6,-1)]),
        nod=soft(t,[(-1,15),(1.0,15),(1.62,13),(2.02,15),(2.10,19),(2.45,16),(3.0,15),(3.6,11),(4.0,11.5),(4.09,17),(4.32,9),(4.80,-4),(6,-5.5)])-.5*br,
        sway=(0.,soft(t,[(-1,0),(1.0,.002),(1.50,.012),(1.60,.012),(2.03,-.018),(2.5,-.004),(2.95,0),(3.46,.024),(3.56,.024),(4.03,-.034),(4.55,-.006),(5.2,0)]),soft(t,[(-1,0),(1.0,-.003),(1.55,.002),(2.03,-.008),(2.5,-.002),(3.0,-.003),(3.5,.004),(4.03,-.016),(4.6,-.002),(5.2,0)])),      # hips: back while he gathers, forward and down into the blow
        look=soft(t,[(-1,-5),(3,-6),(4.1,-6),(4.8,-8.5),(6,-8.5)]))
def tip(t,S='R'): return np.array(arm(t,S)['tip'])
def press(t,S='R'): return max(0.,(RB-.006)-float((tip(t,S)-np.array(d_pose.skinpt(S)))@NR))      # how deep the stick's head stands in the skin
if __name__=='__main__':
    for t in np.arange(.8,5,1/24): o,ph=right(t); v=np.linalg.norm(tip(t+.004)-tip(t-.004))/.008; print(round(t*24),o.round(3),round(ph),'speed',round(v,1),'tip above skin',round(float((tip(t)-hitp('R'))@NR)*1000))
