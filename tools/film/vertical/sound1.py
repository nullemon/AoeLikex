"""The sound of 1_elephants, second cut (1_burst, 1_shields, 1_charge): steps in the ground from the first picture, leaves and birds, the trees; shields that close up; the charge with the music; the line breaks.   sound1.py burst.json charge.json out.wav"""
import sys,json; from noise import *
M=[json.load(open(f)) for f in sys.argv[1:3]]; B,C=1.6,4.1; L=12.8; t=Track(L); t.put(wind(L,250,900),0,-34)
def step(a,v,k): t.put(thud(108,36,.7,6,.35),a,v,(-1)**k*.15); t.put(snd('tread_%d'%(k%5+1),.85),a,v-4,(-1)**k*.2)
for k,a in enumerate([.12,.5,.86,1.2,1.5]): step(a,-7+k*.6,k)
for k,a in enumerate([.1,.62,1.1,1.52,1.9,2.25]): step(B+a,-12+k*1.3,k)
for k in range(28): a=.05+k*.29; step(C+a,-8.5-max(0,a-5)*1.6,k)
for k in range(75): t.put(end(unit(band(rng.normal(0,1,2600),500,3800)*np.hanning(2600))),.12+k*.019+rng.uniform(0,.04),-17-rng.uniform(0,8)-k*.07,rng.uniform(-.8,.8))      # wings
n=0
for base,m in ((0,M[0]),(C,M[1])):
    last=-9
    for h in sorted(m['marks']['hear']):
        h+=base
        if h-last<.16 or h<.1: continue
        t.put(snd('treefall_%d'%(n%3+1),1.,start=.35),max(0,h-.7),-8 if h<1.6 else -12,(-1)**n*.4); t.put(thud(120,42,.6,7,.6),h,-8,(-1)**n*.3); n+=1; last=h
# no trumpet: the game's elephant_trumpet is calculated and whistles like a siren (the owner, 1 January 2027); steps, trees, drums and the music carry it
for k in range(26): t.put(snd(('shield_%d','spear_%d')[k%2]%(k%3+1),rng.uniform(.8,1),.5),B+.75+k*.035+rng.uniform(0,.03),-15+rng.uniform(-5,2),rng.uniform(-.8,.8))      # the shields close up
BR=C+M[1]['marks']['brk']; print('breaks at',round(BR,2)); t.put(snd('charge_1'),BR-.1,-10); t.put(thud(130,38,1.,4,.8),BR+.04,-3,duck=3)
for k in range(30): t.put(snd(('shield_%d','sword_%d','spear_%d')[k%3]%(k%3+1),rng.uniform(.75,1),.5),BR+.1+k*.07,-17-k*.35,rng.uniform(-.8,.8))
for k in range(10): t.put(snd('march_%d'%(k%4+1),1.25),BR+.3+k*.4,-13-k*.7,(-1)**k*.5)
t.put(riser(1.1),10.,-20); t.put(thud(110,33,1.4,3,.3),11.1,-3,duck=2)
t.music('tuskers',21.57,3.9,L,1.5,rise=.02,fall=.45); t.write(sys.argv[3])
