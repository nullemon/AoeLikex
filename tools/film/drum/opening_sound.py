"""sound of sign and film in one piece: the sign's last (doubled) picture dropped, a soft trembling of the skin in the quiet, about -16 LUFS, peaks under -1.5.  sound2.py out.wav"""
import numpy as np,subprocess,glob,sys,re
from scipy.signal import butter,sosfilt
from scipy.ndimage import minimum_filter1d,gaussian_filter1d
B=glob.glob('C:/Users/Admin/AppData/Local/Microsoft/WinGet/Packages/Gyan*/*/bin/ffmpeg.exe')[0]; R=48000; D='src_sign/docs/trailers/drum/'
rd=lambda f: np.frombuffer(subprocess.run([B,'-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
s,f=rd(D+'maker-sand-near.mp4'),rd(D+'sound.mp3'); n0=int(143/24*R); n1=int(R/24); x=int(.030*R); T=int(382/24*R); o=np.zeros((T,2)); s=np.pad(s,((0,R),(0,0)))
q=np.ones(n0+x); q[n0:]=np.cos(np.linspace(0,np.pi/2,x)); o[:n0+x]+=s[:n0+x]*q[:,None]; g=f[n1-0:n1+T-n0].copy(); g[:x]*=np.sin(np.linspace(0,np.pi/2,x))[:,None]; o[n0:n0+len(g)]+=g
t=np.arange(T)/R; rng=np.random.default_rng(1); ns=sosfilt(butter(4,[70,260],'band',fs=R,output='sos'),rng.normal(size=(T,2)),axis=0); ns/=ns.std(); tone=sum(a*np.sin(2*np.pi*h*t+.6*np.sin(2*np.pi*.23*t+p)) for h,a,p in ((78,1.,0),(117,.55,1),(156.5,.35,2),(235,.14,3))); tr=1+.28*np.sin(2*np.pi*5.3*t+.8*np.sin(2*np.pi*.4*t))
e=np.interp(t,[0,.6,2,3,5,7.2,7.85,8.3,10,16],[0,.35,.7,1,1,.9,.45,.25,.2,.2]); hum=(tone*.62+0)[:,None]*np.array([1,.94])+ns*.35; hum=hum/hum.std()*10**(-34.5/20)*(tr*e)[:,None]; o+=hum
lufs=lambda a: float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run([B,'-hide_banner','-f','f32le','-ar',str(R),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=a.astype('f4').tobytes(),capture_output=True).stderr.decode())[-1])
def lim(a,c):      # soft look-ahead limiter: only the tops of the blows
    p=np.abs(a).max(1); k=np.minimum(1,c/np.maximum(p,1e-9)); k=minimum_filter1d(k,int(.012*R)); k=gaussian_filter1d(k,.0035*R); return a*k[:,None],k.min()
G=10**(5/20)
for _ in range(6): y,k=lim(o*G,10**(-2.1/20)); l=lufs(y); G*=10**((-16-l)/20)
y,k=lim(o*G,10**(-2.1/20)); m=y[-int(.01*R):]; m*=np.linspace(1,0,len(m))[:,None]; print('LUFS',lufs(y),'gain dB',round(20*np.log10(G),1),'most limited dB',round(20*np.log10(k),1)); print(['%.1f:%.0f'%(i*.5,20*np.log10(y[i*R//2:(i+1)*R//2].std())) for i in range(31)])
subprocess.run([B,'-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','pcm_s24le',sys.argv[1]],input=y.astype('f4').tobytes())
