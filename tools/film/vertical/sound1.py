"""The sound of 1_elephants: treads first, alone; the wood breaks and the music comes with the first elephant."""
import sys,json; from noise import *
E=json.load(open(sys.argv[1])); t=Track(13.4); STEPS=[.3,1.5,2.5,3.2,3.75,4.2,4.6,4.95,5.3]
t.put(wind(13.4,250,900),0,-34); t.put(snd('dove_1'),.02,-30,-.5) 
for k,s in enumerate(STEPS): t.put(thud(100,36,.9,5),s,-9+k*.7,(-1)**k*.12); t.put(snd('tread_%d'%(k%5+1),.8),s,-13+k*.6)
for a,n,v in ((.34,9,-22),(1.56,7,-24),(2.55,5,-25)):           # wings
    for k in range(n*5): t.put(end(unit(band(rng.normal(0,1,2600),500,3800)*np.hanning(2600))),a+k*.022+rng.uniform(0,.05),v-rng.uniform(0,8)-k*.12,rng.uniform(-.7,.7))
F=sorted(a+d for a,d in E['falls']); last=-9; n=0
for f in F:
    if f<3.4: t.put(low(snd('treefall_%d'%(n%3+1),.8),500),max(0,f-1.2),-20); n+=1; continue
    if f-last<.12: continue
    t.put(snd('treefall_%d'%(n%3+1),1.,start=.35),f-.75,-9,(-1)**n*.4); t.put(thud(120,42,.6,7,.6),f,-9,(-1)**n*.3,duck=3); n+=1; last=f
for k in range(27): s=5.62+k*.3; t.put(thud(105,40,.5,8,.35),s,-8.5+(.0 if s<9.6 else -(s-9.6)*1.3),(-1)**k*.2); t.put(snd('tread_%d'%(k%5+1)),s,-12-(0 if s<9.6 else (s-9.6)*1.3),(-1)**k*.3)
t.put(snd('elephant_trumpet_1'),4.75,-5,.1,duck=5); t.put(snd('elephant_trumpet_3'),7.7,-9,-.35,duck=3); t.put(snd('elephant_trumpet_2',.92),10.2,-12,.4)
t.put(riser(1.3),10.2,-20); t.put(thud(110,33,1.4,3,.3),11.5,-3,duck=2); pass
t.music('tuskers',21.58-.02,4.3,13.4,1.5,rise=.02,fall=.45)       # its strong strokes fall on 4.3, 6.7, 9.1 and 11.5: the wood, the charge, the line breaks, the name
t.write(sys.argv[2])
