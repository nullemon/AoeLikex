"""The sound of 2_wall: one drum on the lion's face, a breath with nothing but the match, the shot, the wall; then the army and the music."""
import sys; from noise import *
A=1.8; SHOT,HIT=A+1.9,A+2.17; t=Track(12.7)
t.put(thud(110,36,1.3,3.2,.3),.02,-6); t.music('tension',.355,.0,2.9,-1,rise=.005,fall=1.2); t.put(thud(90,36,.8,5,.1),.95,-15); t.put(thud(90,36,.8,5,.1),A,-9)
t.put(wind(3.7,300,1100),0,-27); f=end(unit(band(rng.normal(0,1,(2,int(1.75*FS))),2500,9000)*np.repeat(rng.uniform(.25,1,(1,140)),int(1.75*FS)//140+1,1)[:,:int(1.75*FS)]),.02); t.put(f,SHOT-1.75,-21,-.25)      # the match
t.put(snd('cannon_1'),SHOT,1,-.3,duck=12); t.put(snd('cannon_3',.8),SHOT+.004,-3,-.1); t.put(thud(150,30,1.6,2.4,.9),SHOT,1)
t.put(snd('ballstone_1'),HIT,-2,.3); t.put(thud(170,45,.7,6,1.),HIT,-3,.2)
for k,(d,v) in enumerate(((.12,-3),(.30,-5),(.62,-4),(1.0,-7))): t.put(snd('collapse_%d'%(k+1),1-.04*k),HIT+d,v,(.3,-.1,.4,0)[k]); t.put(thud(120,38,.8,5,.5),HIT+d+.28,v-4,.2)
for k in range(46): t.put(snd('ballearth_%d'%(k%3+1),1.5+rng.uniform(0,1.2),.3),HIT+.6+rng.exponential(.75),-24-rng.uniform(0,9),rng.uniform(-.2,.7))
for k in range(13): t.put(snd('march_%d'%(k%4+1),1.15),5.6+k*.5,-15+min(6,k*.8),(-1)**k*.45)
for k in range(5): t.put(snd('gallop_%d'%(k+1)),7.0+k*.9,-15,.3-(k%2)*.7)
for k in range(9): t.put(snd('tread_%d'%(k%5+1)),6.8+k*.6,-15,.2)
t.put(snd('elephant_trumpet_2'),8.3,-12,.3)
for k in range(12): t.put(snd(('armour','sword_1','shield_2')[1+k%2],.9,.5),6+k*.37,-27,rng.uniform(-.6,.6))
t.put(riser(1.0),9.9,-21); t.put(thud(110,33,1.4,3,.3),10.9,-3,duck=2)
t.music('battle',28.17-.01,5.26,12.7,2.5,rise=.02,fall=.4)
t.write(sys.argv[1])
