"""Masks of her face: third channel is the natural darker red of the lips instead of the men's beard shadow."""
import numpy as np
def mask(v,L,a,C):
    b=v[:13380]; ez=L['leye'][2]; x=b[:,0]/.0255; zc=ez-.0765+.0; z=(b[:,2]-zc)/(.0112*np.sqrt(np.clip(1-.75*x*x,.05,1)))
    a[:,2]=np.clip(1.25-(np.abs(x)**2.5+np.abs(z)**2.5),0,1)*(b[:,1]<L['leye'][1]+.02); a[:,1]*=C.get('under',1)
    for s,k in ((1,'leye'),(-1,'reye')):      # the edge of the upper lid is darker by nature
        d=b-L[k]; q=np.linalg.norm(d,axis=1)/L[k+'R']; w=np.exp(-((q-1.05)/.075)**2)*(d[:,2]>.0)*(d[:,1]<-.2*L[k+'R']); a[:,1]=np.maximum(a[:,1],1.3*w)
    sc=np.clip((b[:,2]-L['leye'][2]-.058)/.006,0,1); a[:,0]*=1-sc; a[:,1]=np.maximum(a[:,1],1.25*sc)      # the scalp in the parting: plain and shaded, never red
