import sys,subprocess,numpy as np
import os
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); sys.path.insert(0,R+'/tools/music')
import compose as C
from compose import Song
SR=C.SR; s=Song('plain',.5,10,30,.40); T=.5
# charge: 0 .. 4.167 s (pictures 860-959), the cut to the quiet drum on 4.167
cut=100/24/T
v=lambda b:(max(0,(b-1.)/(cut-1.)))**1.6
b=1.0
while b<cut-.02:
    step=.5 if b<4 else .25 if b<7 else .125
    s.put(s.war(1.15 if int(b*8)%4 else .9),b,.10+.62*v(b),.16*(-1)**int(b*8),.9); b+=step
m=s.finish()
m=m[:,:int((cut*T+1.2)*SR)]; t=np.arange(m.shape[1])/SR; m=m/np.abs(m).max()
m*=np.interp(t,[0,cut*T-.005,cut*T+.06,cut*T+.9],[1,1,.35,0])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ar','48000',sys.argv[1]],input=m.T.astype('<f4').tobytes(),check=True)
