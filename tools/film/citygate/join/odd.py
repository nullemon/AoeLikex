"""python odd.py film.mp4 : light that flashes for ONE picture, also in a part of it. Both neighbours are first moved onto the picture (optical flow), then the
brightness of 24 x 14 fields is compared: a flash is brighter (or darker) than both neighbours, while the neighbours agree."""
import sys,subprocess as sp,numpy as np,cv2
from multiprocessing import Pool
W,H=384,216; cv2.setNumThreads(1)
def read(f):
    b=sp.run(['ffmpeg','-v','error','-i',f,'-vf','scale=%d:%d:flags=area'%(W,H),'-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout; return np.frombuffer(b,np.uint8).reshape(-1,H,W)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); EQ=lambda a: cv2.createCLAHE(4,(8,8)).apply(a)
def onto(b,a):
    f=cv2.calcOpticalFlowFarneback(EQ(b),EQ(a),None,.5,5,21,3,7,1.5,0); u,v=X+f[...,0],Y+f[...,1]; ok=(u>0)&(u<W-1)&(v>0)&(v<H-1); return cv2.remap(a,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),ok.astype(np.float32)
def one(t):
    a,b,c=t; (A,o1),(C,o2)=onto(b,a),onto(b,c); o=o1*o2; B=b.astype(np.float32); m=lambda x: cv2.resize(x*o,(24,14),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(o,(24,14),interpolation=cv2.INTER_AREA),.3); a,b_,c=m(A),m(B),m(C); d1,d2=b_-a,b_-c; s=np.where(d1*d2>0,np.minimum(abs(d1),abs(d2)),0)-.5*abs(a-c); i=np.unravel_index(s.argmax(),s.shape); return float(s[i]),int(i[1]*80+40),int(i[0]*77+38)
if __name__=='__main__':
    F=read(sys.argv[1])
    with Pool(4) as p: R=p.map(one,[(F[i-1],F[i],F[i+1]) for i in range(1,len(F)-1)],chunksize=20)
    s=np.array([0]+[r[0] for r in R]+[0]); u=np.array([np.median(s[max(0,i-5):i+6]) for i in range(len(s))]); print('picture (second): strength, usual there, place'); [print('%d (%.2f s): %.1f, %.1f, x %d y %d'%(i,i/24,s[i],u[i],*R[i-1][1:])) for i in np.argsort(-(s-u))[:12]]
