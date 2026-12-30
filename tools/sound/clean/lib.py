import numpy as np, subprocess, glob, os
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, bilinear, lfilter
SR=44100; G=os.environ.get('GAME_SOUND',os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../assets/sound/'))
def rd(p,sr=SR): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(sr),'-'],capture_output=True,check=True).stdout,'<f4').astype(float)
def ear():
    f1,f2,f3,f4=(2*np.pi*f for f in (20.598997,107.65265,737.86223,12194.217))
    return bilinear([f4**2*10**(1.9997/20),0,0,0,0],np.polymul(np.polymul([1,2*f4,f4**2],[1,2*f1,f1**2]),np.polymul([1,f3],[1,f2])),SR)
EAR=ear()
def meas(x):
    y=lfilter(*EAR,x); n=SR//20; e=np.convolve(y*y,np.ones(n)/n)[::220].max()
    return round(float(10*np.log10(e+1e-12)),1),round(float(20*np.log10(np.abs(x).max()+1e-9)),1)
OCT=[(40,80),(80,160),(160,315),(315,630),(630,1250),(1250,2500),(2500,5000),(5000,10000),(10000,18000)]
def bands(x):
    X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR); b=np.array([X[(f>=a)&(f<c)].sum() for a,c in OCT]); return np.round(10*np.log10(b/b.sum()+1e-9)).astype(int)
def env(x,k=16):
    n=len(x)//k; e=10*np.log10((x[:n*k].reshape(k,n)**2).mean(1)+1e-10); return np.round(e-e.max()).astype(int)
def spec(x,w=300,h=150,top=None):  # log-frequency picture 50..16000
    N=1024; hop=max(1,len(x)//w); z=np.concatenate([np.zeros(N//2),x,np.zeros(N)]); idx=np.arange(w)*hop
    S=np.abs(np.fft.rfft(z[idx[:,None]+np.arange(N)]*np.hanning(N),axis=1)); f=np.geomspace(50,16000,h)/SR*N; i=f.astype(int); u=f-i; S=S[:,i]*(1-u)+S[:,i+1]*u
    d=20*np.log10(S.T[::-1]+1e-7); d-=d.max() if top is None else top; return (np.clip(1+d/75,0,1)*255).astype(np.uint8)
