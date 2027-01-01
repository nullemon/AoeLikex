import os
"""python prove.py new.mp4 : every picture of the new film against the old one"""
import subprocess as sp,sys,numpy as np,hashlib
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../assets/film/intro.mp4'); new=sys.argv[1]; B=1920*1080*3//2
P=[sp.Popen(['ffmpeg','-v','error','-i',f,'-map','0:v','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE) for f in (SRC,new)]; n=0; R=[]
while True:
    a,b=[p.stdout.read(B) for p in P]
    if len(a)<B or len(b)<B: print('pictures',n,'same length',len(a)==len(b)); break
    if a==b: R.append((0,0,99))
    else: d=np.abs(np.frombuffer(a,np.uint8)[:1920*1080].astype(np.int16)-np.frombuffer(b,np.uint8)[:1920*1080]); m=float((d.astype(float)**2).mean()); R.append((d.mean(),int(d.max()),10*np.log10(65025/m)))
    n+=1
R=np.array(R); s=R[:,1]==0; e=np.flatnonzero(np.diff(np.r_[-1,s.astype(int),-1])); print('bit for bit the same:',int(s.sum()),'of',n)
for i,j in zip(e[:-1],e[1:]): print('pictures %d-%d (%.2f-%.2f s)'%(i,j-1,i/24,j/24),'same' if s[i] else 'changed: mean %.2f largest %d, lowest PSNR %.1f dB'%(R[i:j,0].mean(),R[i:j,1].max(),R[i:j,2].min()))
h=lambda f: hashlib.md5(sp.run(['ffmpeg','-v','error','-i',f,'-map','0:a','-c','copy','-f','adts','-'],capture_output=True).stdout).hexdigest(); print('sound the same:',h(SRC)==h(new)); np.save(os.environ['WORK']+'/prove.npy',R)
