"""The helmet's measure, in the unposed head's space: a level ring round the skull, lower behind."""
import numpy as np
def measure(v,L):
    b=v[:13380]; ey=np.array(L['leye']); z0=ey[2]+.047; r=b[(np.abs(b[:,2]-z0)<.012)&(np.abs(b[:,0])<.12)]; y0,y1=r[:,1].min(),r[:,1].max()
    return dict(a=np.abs(r[:,0]).max()+.0125,b=(y1-y0)/2+.0125,yc=(y0+y1)/2+.008,zf=ey[2]+.084,zb=ey[2]-.010,top=b[:,2].max()+.040)
def rim(H,phi,out=0.,up=0.):
    """phi 0 = brow, + = her left"""
    phi=np.asarray(phi,float); t=((1-np.cos(phi))/2)**1.1; return np.stack([(H['a']+out)*np.sin(phi),H['yc']-(H['b']+out)*np.cos(phi),H['zf']+(H['zb']-H['zf'])*t+up],-1)
