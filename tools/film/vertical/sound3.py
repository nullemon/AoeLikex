"""The sound of 3_ages: one great stroke for every age, exactly on the picture; the game's own piece of the ages, whose strong strokes lie 3.2 seconds apart."""
import sys; from noise import *
t=Track(14.4); T=3.2
t.music('ages',15.98-.01,0,14.4,2.5,rise=.01,fall=.4)
for k in range(4):
    a=k*T; t.put(thud(120+10*k,40-2*k,1.2,3.4,.6),a+.01,-5+k*1.2,duck=4); t.put(snd('ageup_%d'%(k%2+1)),max(0,a-.9) if k else 0,-14+k); 
    if k: t.put(riser(.8,300,3000),a-.8,-27+k); t.put(snd('collapse_%d'%k,1.5,.8),a+.05,-20); t.put(snd('built_%d'%(k)),a+.35,-13+k,.2)
for k in range(26): t.put(snd(('hammer_%d','chop_%d','hammer_%d')[k%3]%(k%3+1)),1.3+k*.42+rng.uniform(-.06,.06),-23+rng.uniform(-3,2),rng.uniform(-.7,.7))
for n,a,s in (('village_1',.2,-.3),('market_1',4,.3),('village_2',8,-.2)): t.put(snd(n,1,min(5.5,14.2-a)),a,-25,s)
t.put(thud(110,33,1.4,3,.3),12.8,-3,duck=2)
t.write(sys.argv[1])
