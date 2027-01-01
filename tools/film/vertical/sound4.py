"""The sound of 4_monsoon: a dry evening, one drop, many, the rain; each lamp a soft note of the harp from the scale of the piece `evening`; that piece itself from afar. No thunder."""
import sys,math; from noise import *
t=Track(16.4)
def loop(n,a,b,db0,db1,side=0,lo=None):
    x=snd(n); k=int((b-a)*FS); x=np.concatenate([x]*(k//x.shape[1]+1),1)[:,:k]; q=np.linspace(0,1,k); g=10**((db0+(db1-db0)*q)/20); g=g*np.minimum(1,np.arange(k)/FS/1.2)*np.minimum(1,np.arange(k)[::-1]/FS/.5); t.put(x*g,a,0,side)
loop('crickets_1',0,7,-30,-46,.3); loop('village_1',0,4.5,-27,-38,-.3); t.put(snd('koel_1'),.05,-26,.5)
def drop(at,db,side,k=1.): T_=T(.09); f=rng.uniform(900,1900)*k; t.put(end(np.sin(2*np.pi*(f*T_+f*2.2*T_*T_))*np.exp(-T_*60)),at,db,side); t.put(end(unit(band(rng.normal(0,1,1500),500,5200)*np.exp(-np.arange(1500)/FS*130))),at,db+1,side)
drop(.5,-3,0,.6); t.put(thud(240,90,.25,16,.3),.5,-12)
import json; D=json.load(open(sys.argv[2]))['marks']['drops'][1:]      # each drop where it is seen to fall (film.cjs --events)
for a in sorted(D): drop(a,-13-rng.uniform(0,7),rng.uniform(-.8,.8))
[loop(n,a,6.2,x,y,s) for n,a,x,y,s in (('rain_patter_1',3,-30,-12,-.35),('rain_drops_1',3.2,-28,-13,.35),('rain_hush_1',3.6,-34,-14,0))]; [loop(n,5.7,16.4,y,y,s) for n,y,s in (('rain_patter_1',-12,-.35),('rain_drops_1',-14,.35),('rain_hush_1',-14,0))]; 
def pluck(f,at,db,side): T_=T(2.2); t.put(end(sum(np.sin(2*np.pi*f*h*T_)*np.exp(-T_*(1.7+h*.9))/h**1.4 for h in range(1,7))*(1-np.exp(-T_*900)),.4)*.4,at,db,side,to='mu')
W=sorted(5.6+((k*7)%17)*.44 for k in range(17)); 
NOTE=[293.66*2**(q/12) for q in (0,3,5,7,10,12,15,17,19)]        # D F G A C, the notes of the piece
for k,a in enumerate(W): pluck(NOTE[[0,3,2,4,5,3,6,5,4,6,7,5,8,6,5,7,5][k]],a+.05,-9,(-1)**k*.4)
t.music('evening',18.0,1.5,16.4,0,rise=2.5,fall=.6)
t.put(thud(100,34,1.2,3.4,.1),14.4,-11); t.write(sys.argv[1],-14.5)
