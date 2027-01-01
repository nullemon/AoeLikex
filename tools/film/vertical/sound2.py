"""The sound of 2_wall, second cut: the match (hiss and sparks) while the lion looks at us; the shot; a breath in which only the slow stones are heard; the column and the music."""
import sys; from noise import *
FIRE=1.2; CUT=1.3333; slow=lambda s:CUT+2*s if s<1 else CUT+1+s; HIT=slow(.12); L=12.0333; t=Track(L)
t.put(thud(105,36,1.1,3.4,.3),.02,-9); t.put(wind(1.3,300,1100),0,-30)
n=int(.95*FS); f=band(rng.normal(0,1,(2,n)),2200,9500)*np.repeat(rng.uniform(.2,1,(1,90)),n//90+1,1)[:,:n]*np.linspace(.35,1,n); t.put(end(unit(f),.01),.26,-13,-.1); t.put(riser(.55,300,5000),.64,-15)
t.put(snd('cannon_1'),FIRE,2,0,duck=12); t.put(snd('cannon_3',.8),FIRE+.004,-1); t.put(thud(150,30,1.9,2.,1.),FIRE,2)
t.put(snd('ballstone_1',.7),HIT,-3); t.put(thud(160,40,.9,5,1.),HIT,-4)
for k,(s,v) in enumerate(((.17,-5),(.33,-4),(.55,-4),(.8,-6))): t.put(snd('collapse_%d'%(k+1),.72),slow(s),v,(.3,-.3,.2,0)[k]); t.put(thud(100,33,1.1,4,.4),slow(s)+.3,v-3)
for k in range(70): t.put(snd('ballearth_%d'%(k%3+1),1.3+rng.uniform(0,1.2),.35),HIT+.3+rng.exponential(.9),-22-rng.uniform(0,9),rng.uniform(-.8,.8))
RUN=slow(1.05); 
for k in range(18): t.put(snd('march_%d'%(k%4+1),1.15+.05*(k%3)),RUN+k*.46,-12+min(5,k*.8),(-1)**k*.45)
for k in range(20): t.put(snd(('shield_%d','sword_%d')[k%2]%(k%3+1),rng.uniform(.8,1.05),.6),RUN+.5+k*.38,-24,rng.uniform(-.6,.6))
for k in range(10): t.put(snd('tread_%d'%(k%5+1)),slow(2.3)+k*.62,-15,-.3); 
# no trumpet: it is calculated and whistles like a siren (the owner)
t.put(riser(.9),9.5,-21); t.put(thud(110,33,1.4,3,.3),10.3,-3,duck=2)
t.music('battle',27.28,3.76,L,2.5,rise=.25,fall=.4)      # strong strokes at 4.66, 6.54, 8.42 and 10.3: they run, they pour in, the name
t.write(sys.argv[1])
