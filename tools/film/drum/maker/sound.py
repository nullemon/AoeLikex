# Six seconds before the music of The Drum, made of its own sound: its rumble, its great drum twice (softly, then stronger), and a rush of air for the light.
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,sosfiltfilt
R=48000; m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
e=np.abs(m[:R*4]).max(1); hit=int(np.argmax(e>.25*e.max())); print('first blow',hit/R)
n=6*R; o=np.zeros((n,2)); t=np.arange(n)/R; bed=m[int(.15*R):int(hit-.1*R)]; L=len(bed); half=L//2; w=np.sin(np.linspace(0,np.pi,L))[:,None]**1.0
p=n-L+half # laid over each other so that it runs without a seam into the music
start=n-half; tail=np.zeros((R,2)); tail[:min(R,half)]=(bed[::-1]*w)[half:half+R]
k=0
while start+L>0:
    a,b=max(0,start),min(n,start+L); o[a:b]+=(bed[::-1] if k%2==0 else bed)[a-start:b-start]*w[a-start:b-start]; start-=half; k+=1
o*=np.interp(t,[0,.4,6],[0,.6,1])[:,None]
blow=m[hit-int(.02*R):hit+int(1.85*R)].copy(); blow*=np.minimum(1,np.linspace(8,0,len(blow)))[:,None]
for at,g,cut in ((hit/R,.34,700),(hit/R+2,.62,2200)):
    b=sosfilt(butter(2,cut,fs=R,output='sos'),blow,axis=0)*g; i=int((at-.02)*R); q=min(len(b),n-i); o[i:i+q]+=b[:q]
rng=np.random.default_rng(3); z=rng.normal(size=(n,2))
hi=sosfilt(butter(2,[900,5200],'bandpass',fs=R,output='sos'),z,axis=0); lo=sosfilt(butter(2,[120,700],'bandpass',fs=R,output='sos'),z,axis=0)
o+=hi*(.030*np.interp(t,[.2,.75,1.6,2.4],[0,1,.25,0])[:,None]**1.5)+lo*(.05*np.interp(t,[.2,.8,2.2,3.8,5.2,6],[0,1,.1,.1,1,0])[:,None]**1.5)
full=np.concatenate([o,m]); full[n:n+R]+=tail*np.linspace(1,0,R)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(R),'-i','-','-c:a','pcm_s16le',sys.argv[2]],input=np.clip(full,-1,1).astype(np.float32).tobytes())
j=[20*np.log10(np.sqrt((full[int(i*R/4):int((i+1)*R/4)]**2).mean())+1e-9) for i in range(48)]; print(' '.join('%.0f'%v for v in j))
