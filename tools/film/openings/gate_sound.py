"""python3 gate_sound.py out.wav: the sounds of the opening "The city gate" (9 s), under the horns: the bar jumps, two heavy doors go, pigeons rise, a city wakes.
Doors and wings are calculated; birds, cock and village come from the game's own sounds."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../../sound/clean'); sys.argv,out=[sys.argv[0]],sys.argv[1]
from clean_sounds import *
R[0]=np.random.default_rng(6); L=9.; y=np.zeros((int(L*SR),2)); G2=HERE+'/../../../assets/sound/'
def lay(x,t,g=0.,pan=0.):
    i=int(t*SR); x=x[:len(y)-i]*db(g); y[i:i+len(x),0]+=x*np.sqrt((1-pan)/2); y[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)
def own(f,a=0,b=None): return fade(rd(G2+f+'.mp3')[int(a*SR):int(b*SR) if b else None],.05,.3)
# the bar and the doors: they start at 1.1 s and stand open at 3.4 s
lay(slam(1),1.05,-7); lay(bank(wood(58,1.2,.2,.6)),1.08,-12)
for pan,s in ((-.45,.62),(.45,.55)):
    c=creak(2.4,[9,16,26,34,30,22,12],[.2,.7,1,.8,.9,.6,0],s,.22,.7); lay(bank(lp(c,1500)),1.25+.05*(pan>0),-17,pan)
n=int(2.6*SR); e=np.sin(np.linspace(0,np.pi,n))**.8; lay(bank(lp(noise(n),150,2)*e),1.15,-15); lay(bank(lp(bp(noise(n),200,900,1),800)*e*(1+.5*np.interp(np.arange(n),np.arange(0,n+3000,3000),U(-1,1,len(np.arange(0,n+3000,3000)))))),1.15,-31)
lay(slam(2),3.42,-15,-.4); lay(slam(3),3.50,-16,.4)
# pigeons: every bird beats about nine times a second, first loud, then away
for k in range(14):
    t=U(3.9,4.7); r=U(8,11); m=int(U(5,11)); pan=U(-.6,.6)
    for q in range(m):
        w=int(.045*SR); x=bp(noise(w),500,3200,1)*np.hanning(w); lay(bank(x),t+q/r,-25-q*1.3+U(-2,2),pan)
# the city
z=lambda f,t,g,pan=0.,a=0,b=None: lay(own(f,a,b),t,g,pan)
v=own('village_1'); v=v[:int(6*SR)] if len(v)>6*SR else v; v=v*np.minimum(1,np.arange(len(v))/SR/2.5); lay(fade(v,.5,1.),3.0,2); lay(own('fire_1',2,5.2)*np.linspace(1,.2,len(own('fire_1',2,5.2))),0,-3)
z('cock_1',4.6,-6,-.5); z('bulbul_1',3.6,-3,.5); z('koel_1',6.0,-3,-.3); z('dove_1',5.2,-4,.2); z('parakeet_1',7.0,-9,.6)
y*=.7/np.abs(y).max(); y=y*np.minimum(1,(L-np.arange(len(y))/SR)/1.2)[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',out],input=y.astype('<f4').tobytes(),check=True)
