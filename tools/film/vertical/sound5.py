"""The sound of 5_story, second cut (5_climb, then the gate): the night, a rope that creaks under each pull, stones that trickle, breath held; one low drum under each line; bolt and hinge; the storm. No voices."""
import sys; from noise import *
L=15.8; OPEN=10.0; t=Track(L); x=snd('crickets_2'); x=np.concatenate([x]*7,1)[:,:int(9.9*FS)]; t.put(end(x*np.linspace(1,.3,x.shape[1]),.5),0,-23,.3)
f=snd('fire_1'); f=np.concatenate([f]*8,1)[:,:int(L*FS)]; t.put(end(f,.4),0,-25,.4); t.put(wind(7.4,180,700),0,-27)
for a,v in ((.1,-5),(3.6,-6),(7.35,-5)): t.put(thud(100,35,1.4,3,.15),a,v); t.put(thud(100,35,1.1,4,.1),a+1.75,v-7)
for k in range(13): a=.35+k*.53; t.put(high(snd('creak_%d'%(k%4+1),.8+.05*(k%3),.5),150),a,-19+rng.uniform(-3,2),(-1)**k*.3)
for k in range(16): t.put(snd('ballearth_%d'%(k%3+1),2.2+rng.uniform(0,.8),.25),rng.uniform(.5,7),-27-rng.uniform(0,6),rng.uniform(-.6,.1))
for k in range(8): t.put(snd('march_%d'%(k%4+1),1.1),8.4+k*.2,-22,-.4+k*.05)
t.music('story_sad',2.0,0,9.5,-3,rise=.01,fall=.9)
t.put(snd('gate_open_1'),OPEN-.42,-7,.25); t.put(snd('gate_open_3',.85),OPEN-.2,-6,.25); t.put(thud(130,36,1.1,4,.8),OPEN,-1,.2,duck=4); t.put(snd('collapse_2',.8,1.),OPEN,-13,.25)
for k in range(12): t.put(snd('march_%d'%(k%4+1),1.2),OPEN+.25+k*.42,-12+min(3,k*.6),(-1)**k*.45)
for k in range(16): t.put(snd(('shield_%d','sword_%d')[k%2]%(k%3+1),rng.uniform(.85,1.05),.6),OPEN+.9+k*.27,-24,rng.uniform(-.6,.6))
t.put(riser(.9),13.1,-21); t.put(thud(110,33,1.4,3,.3),14.,-3,duck=2)
t.music('maratha',41.98-.01,9.5,L,2.5,rise=.02,fall=.45); t.write(sys.argv[1])
