"""How the gunman (scene 2a, 5.0..6.5 s) and the rider (2b, 6.5..8.0 s) move: state(who,t) for any moment t of the film (seconds)."""
import math, numpy as np
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x)))
def kf(t,k): i=max(0,min(len(k)-2,sum(t>=q[0] for q in k)-1)); return k[i][1]+(k[i+1][1]-k[i][1])*ease((t-k[i][0])/(k[i+1][0]-k[i][0]))
EX='expression/units/caucasian/'
def state(who,t):
    if who=='blower':       # he blows on the match; the stroke at 6.0 s: first the breath stops and the eyes go up, then the head
        b=.5+.5*math.sin(2*math.pi*(t-4.62)/1.5); br=kf(t,[(4.4,.4),(4.9,1),(5.85,1),(6.10,0),(7.2,0)]); up=ease((t-6.05)/.50); g=ease((t-6.03)/.25); j=.010*np.array([math.sin(t*5.3),0,math.sin(t*3.9+1)])
        return dict(nod=-15*up+.5*math.sin(t*2.1),turn=5*up,tilt=-2*up,gaze=g,look=(np.array([.42,-3.,.10-.62*(1-up)])+j).tolist(),shape={EX+'mouth-pursing':.55+.45*br if t<6 else .12+.88*(1-ease((t-5.98)/.24)) ,EX+'mouth-protusion':.25*br,EX+'eye-left-slit':.26-.16*g,EX+'eye-right-slit':.22-.14*g,EX+'eyebrows-left-down':.85-.55*up,EX+'eyebrows-right-down':.85-.55*up,'*cheek/cheek-volume-incr':.12+.22*br},glow=.62+.55*br+.05*math.sin(t*31)*br+.03*math.sin(t*17),push=(t-5.)/1.5)
    if who=='rider':        # he looks at his horse; its ears prick up; his eyes leave it, then the head turns
        g=ease((t-6.98)/.14); h=ease((t-7.05)/.62); j=.008*np.array([math.sin(t*4.7),0,math.sin(t*3.3+1)]); e=lambda t0: ease((t-t0)/.17)*(1+.22*math.exp(-9*max(0,t-t0-.17))*math.sin(26*max(0,t-t0-.17)))
        return dict(nod=9*(1-h)-3*h+.4*math.sin(t*1.9),turn=-36*(1-h)+15*h,tilt=-3*(1-h),gaze=g,horse=[-.60,-.62,1.50],look=(np.array([4.7,-10.6,.24])+j).tolist(),shape={EX+'eye-left-opened-up':.12+.33*g,EX+'eye-right-opened-up':.12+.33*g,EX+'eyebrows-left-down':.10+.30*h,EX+'eyebrows-right-down':.10+.30*h},ears=(e(6.80),e(6.86)),push=(t-6.5)/1.5)
