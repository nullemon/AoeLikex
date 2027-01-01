"""The sound of a tall film: single sounds of the game and low blows made here, laid to the second, over a piece of the game's own music. Nobody here can hear: everything is measured.
track = Track(seconds); track.put(sound, second, dB, side) ; track.music(name, from, at, until, dB) ; track.write(file)      loud: -14 LUFS, true peak under -1.3 dB"""
import os,re,subprocess,tempfile,numpy as np
from scipy.signal import butter,sosfilt,resample_poly
FS=48000; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); rng=np.random.default_rng(5); _c={}
def load(f):
    if f not in _c: _c[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(FS),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).T.astype(float)
    return _c[f]
def T(d): return np.arange(int(d*FS))/FS
def band(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=FS,output='sos'),x)
def low(x,f,o=2): return sosfilt(butter(o,f,'low',fs=FS,output='sos'),x)
def high(x,f,o=2): return sosfilt(butter(o,f,'high',fs=FS,output='sos'),x)
def end(x,d=.03): k=min(int(d*FS),x.shape[-1]); x=x.copy(); x[...,-k:]*=np.linspace(1,0,k); return x
def unit(x): return x/(np.abs(x).max()+1e-9)
def snd(n,rate=1.,dur=None,start=0.):      # a sound of the game (the new set first), its first blow at the very beginning
    x=load(next(p for d in ('new/','') for e in ('mp3','ogg','wav','webm','m4a','opus') if os.path.exists(p:=f'{ROOT}/assets/sound/{d}{n}.{e}'))); m=np.abs(x).max(0); a=np.argmax(m>.05*m.max()); x=x[:,max(0,a-90)+int(start*FS):]
    if rate!=1: i=np.arange(0,x.shape[1]-1,rate); x=np.stack([np.interp(i,np.arange(x.shape[1]),c) for c in x])
    if dur: x=end(x[:,:int(dur*FS)],min(.4,dur/3))
    return unit(x)
def thud(f0=95,f1=38,d=.7,fall=6.,click=.25): t=T(d); x=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*24))/FS)*np.exp(-t*fall)*(1-np.exp(-t*900)); x+=.5*np.sin(2*np.pi*np.cumsum(2.6*f1+(1.9*f0)*np.exp(-t*30))/FS)*np.exp(-t*fall*2.4); x+=click*band(rng.normal(0,1,len(t)),180,1400)*np.exp(-t*38); return end(unit(np.tanh(1.6*x)),.1)
def wind(d,lo=200,hi=1500): t=T(d); x=np.stack([band(rng.normal(0,1,len(t)),lo,hi) for _ in 'lr']); s=.6+.4*np.sin(t*.9)*np.sin(t*.37+1); return unit(x*s)
def riser(d,lo=200,hi=4000): t=T(d); return end(unit(band(rng.normal(0,1,len(t)),lo,hi)*(t/d)**3),.012)
class Track:
    def __init__(s,sec): s.n=int(round(sec*FS)); s.fx=np.zeros((2,s.n)); s.mu=np.zeros((2,s.n)); s.hits=[]
    def put(s,x,at,db=0.,side=0.,duck=0.,to='fx'):
        x=np.stack([x,x]) if x.ndim==1 else x; i=int(round(at*FS)); g=10**(db/20); a=(side+1)*np.pi/4; p=np.array([[np.cos(a)],[np.sin(a)]])*np.sqrt(2); d=getattr(s,to)
        if i<0: x=x[:,-i:]; i=0
        m=min(x.shape[1],s.n-i)
        if m>0: d[:,i:i+m]+=x[:,:m]*g*p
        if duck: s.hits.append((at,duck))
    def music(s,name,start,at,until,db=0.,rise=.01,fall=.4):
        x=load(f'{ROOT}/assets/music/{name}.mp3')[:,int(start*FS):int((start+until-at)*FS)].copy(); a,b=int(max(1,rise*FS)),int(fall*FS); x[:,:a]*=np.linspace(0,1,a); x[:,-b:]*=np.linspace(1,0,b); r=np.sqrt((x**2).mean()); s.put(x/r*.12,at,db,to='mu')
    def write(s,f,lufs=-14.,rise=.01):
        g=np.ones(s.n)
        for t,d in s.hits:                  # the music steps back under a great blow and comes again
            k=T(1.4); e=1-(1-10**(-d/20))*np.exp(-k*3.2)*np.minimum(1,k/.012); i=int(max(0,t-.012)*FS); m=min(len(e),s.n-i); g[i:i+m]=np.minimum(g[i:i+m],e[:m])
        x=s.fx+s.mu*g; e=int(.012*FS); x[:,:e]*=np.linspace(0,1,e); x[:,-e:]*=np.linspace(1,0,e); x=high(x,28)
        for _ in range(4):
            y=limit(x); L=loud(y); x*=10**((lufs-L)/20)
            if abs(lufs-L)<.1: break
        y=limit(x); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(FS),'-ac','2','-i','-','-c:a','pcm_s24le',f],input=y.T.astype('<f4').tobytes(),check=True); print(f,'LUFS %.1f'%loud(y),'peak %.1f'%(20*np.log10(np.abs(resample_poly(y,4,1,axis=1)).max()))); return y
def limit(x,top=10**(-1.8/20)):           # looks 4 ms ahead, lets go within 90 ms
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    p=np.abs(resample_poly(x,2,1,axis=1)).max(0); p=p[:2*x.shape[1]].reshape(-1,2).max(1); w=int(.004*FS); need=np.minimum(1,top/np.maximum(maximum_filter1d(p,2*w+1),1e-9)); r=np.empty_like(need); a=1-np.exp(-1/(.09*FS)); c=1.
    B=48; nb=need[:len(need)//B*B].reshape(-1,B).min(1); q=np.empty_like(nb); ab=1-(1-a)**B
    for i,v in enumerate(nb): c=v if v<c else c+(1-c)*ab; c=min(c,v); q[i]=c
    r=np.minimum(np.interp(np.arange(len(need)),np.arange(len(q))*B+B/2,q),need); return x*uniform_filter1d(r,w)
def loud(y):
    e=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(FS),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=y.T.astype('<f4').tobytes(),capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
