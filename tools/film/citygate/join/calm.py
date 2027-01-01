"""python calm.py old.mp4 new.mp4 : flicker at the edges. Each picture against the mean of its two neighbours moved onto it; the restless part, old film and new film, for the band round the sky's edges and for the open sky."""
import sys,numpy as np,cv2,os; import odd as O
from multiprocessing import Pool
S='/tmp/claude-0/s/687238595250/scratchpad/'; O.W,O.H=640,360; O.X,O.Y=np.meshgrid(np.arange(640,dtype=np.float32),np.arange(360,dtype=np.float32))
def one(t):
    k,a,b,c=t; A=1-cv2.imread(S+'go/maskf/%04d.png'%k,-1)[...,3]/65535.; A=cv2.resize(A.astype(np.float32),(640,360),interpolation=cv2.INTER_AREA); sky=(A>.5).astype(np.uint8); K=np.ones((5,5),np.uint8); band=(cv2.dilate(sky,K)-cv2.erode(sky,K))>0; (x,o1),(z,o2)=O.onto(b,a),O.onto(b,c); r=np.abs(b.astype(np.float32)-(x+z)/2)*(o1*o2); open_=cv2.erode(sky,K)>0; f=lambda m: float(np.percentile(r[m],99)) if m.sum()>50 else 0.; return f(band),f(open_)
if __name__=='__main__':
    R=[]
    for f in sys.argv[1:3]:
        F=O.read(f); 
        with Pool(4) as p: R.append(np.array(p.map(one,[(k,F[k-1],F[k],F[k+1]) for k in range(45,203)],chunksize=10)))
    o,n=R; print('restless at the edges (99 of 100 points below): old',o[:,0].mean().round(2),'new',n[:,0].mean().round(2),'| open sky: old',o[:,1].mean().round(2),'new',n[:,1].mean().round(2)); d=n[:,0]-o[:,0]; print('worst pictures',[(int(45+i),o[i,0].round(1),n[i,0].round(1)) for i in np.argsort(-d)[:8]])
