"""The sound of 5_story: night and embers, one low drum under each line; bolt and hinge a breath before the gate moves; then the storm. No voices."""
import sys; from noise import *
OPEN=9.2; t=Track(15); x=snd('crickets_2'); x=np.concatenate([x]*6,1)[:,:int(9.4*FS)]; x=x*np.linspace(1,.25,x.shape[1]); t.put(end(x,.5),0,-25,.3)
f=snd('fire_1'); f=np.concatenate([f]*8,1)[:,:15*FS]; t.put(end(f,.4),0,-22,-.4)
for a,v in ((.32,-6),(3.32,-6),(6.22,-5)): t.put(thud(100,35,1.4,3,.15),a,v); t.put(thud(100,35,1.1,4,.1),a+1.5,v-7)
t.music('story_sad',2.0,0,8.7,-3,rise=.01,fall=.9)
for k in range(8): t.put(snd('march_%d'%(k%4+1),1.1),7.55+k*.21,-24,-.4+k*.05)
t.put(snd('gate_open_1'),OPEN-.42,-7,.25); t.put(snd('gate_open_3',.85),OPEN-.2,-6,.25); t.put(thud(130,36,1.1,4,.8),OPEN,-1,.2,duck=4); t.put(snd('collapse_2',.8,1.),OPEN,-13,.25)
for k in range(12): t.put(snd('march_%d'%(k%4+1),1.2),OPEN+.25+k*.42,-12+min(3,k*.6),(-1)**k*.45)
for k in range(16): t.put(snd(('shield_%d','sword_%d')[k%2]%(k%3+1),rng.uniform(.85,1.05),.6),OPEN+.9+k*.27,-24,rng.uniform(-.6,.6))
t.put(riser(.9),12.3,-21); t.put(thud(110,33,1.4,3,.3),13.2,-3,duck=2)
t.music('maratha',41.98-.01,8.7,15,2.5,rise=.02,fall=.45)
t.write(sys.argv[1])
