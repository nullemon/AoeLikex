# running men on grass and earth, 0..4.167 s: soft thuds and grass brushes, nearer with every shot, ours left, theirs right
import numpy as np,sys,subprocess
SR=48000; r=np.random.default_rng(9); D=4.167; n=int((D+.3)*SR); X=np.zeros((2,n))
def lp(x,f):
    F=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F/(1+(q/f)**4),len(x))
def hp(x,f):
    F=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F*(q/f)**4/(1+(q/f)**4),len(x))
shots=[(0,27/24,.35,-.3),(27/24,52/24,.45,.3),(52/24,76/24,.65,-.3),(76/24,100/24,.9,.3)]
for a,b,g,pan in shots:
    for man in range(14):
        near=1 if man<6 else .35; rate=r.uniform(2.9,3.4); t=a+r.uniform(0,1/rate); p=np.clip(pan+r.uniform(-.6,.6),-1,1)
        while t<b-.03:
            L=int(.16*SR); k=np.arange(L)/SR
            th=lp(r.normal(0,1,L),170)*np.exp(-k*38)*9*(1-np.exp(-k*700)); gr=hp(lp(r.normal(0,1,L),3800),900)*np.exp(-k*30)*(1-np.exp(-k*160))*.35
            y=(th+gr)*g*near*r.uniform(.6,1)*(.75+.25*(t-a)/(b-a)); i=int(t*SR); q=min(L,n-i); th_=(p+1)*np.pi/4
            X[0,i:i+q]+=y[:q]*np.cos(th_); X[1,i:i+q]+=y[:q]*np.sin(th_); t+=1/rate*r.uniform(.93,1.07)
X/=np.abs(X).max(); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',sys.argv[1]],input=X.T.astype('<f4').tobytes(),check=True)
