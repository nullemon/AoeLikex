import os
"""python comp2.py <folder of frames> range : gallop (k of the shot = film picture 414+k) with both layers"""
from compflag import *
def both(k):
    a=cv2.imread(S+'/fa/%04d.png'%k,-1); p=S+'/fb/%04d.png'%k; b=cv2.imread(p,-1) if os.path.exists(p) else None
    if b is not None: a=a.copy(); a[:,1500:]=b[:,1500:]
    return comp(cv2.imread(S+'/f/%04d.png'%(415+k)),cv2.imread(S+'/sky/%04d.png'%k),a,k)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for k in eval(sys.argv[2]): cv2.imwrite('%s/%04d.png'%(out,414+k+1),np.clip(both(k)+.5,0,255).astype(np.uint8))
