import numpy as np, sys, math, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender')); sys.dont_write_bytecode=True
if not hasattr(sys,'_kept'): a=sys.argv; sys.argv=['x']; import opening_film as F; sys.argv=a
from opening_film import look,by_hand,V3
Z=np.load(os.path.dirname(os.path.abspath(__file__))+'/poles.npz'); K0=60; V=8.0
def eye(t): x=V*t; return look(V3(3.9+x-.322*t,-8.6+.10*t,.92)+by_hand(t*1.6,13,.05),V3(.10+x-.069*t,0,1.50)+by_hand(t*1.6,14,.09))
def pole(i,t):
    """4x4 of the pole in the hand at any moment"""
    f=t*24+K0; A=Z['m%d'%i]; k=int(np.clip(np.floor(f),0,len(A)-2)); g=f-k; M=A[k]*(1-g)+A[k+1]*g; u,_,v=np.linalg.svd(M[:3,:3]); M=M.copy(); M[:3,:3]=u@v; return M
def proj(P,t,W=1920,H=1080,lens=58.):
    M=eye(t); q=(np.asarray(P)-M[:3,3])@M[:3,:3]; k=lens/36*W; return np.stack([W/2+q[:,0]/-q[:,2]*k,H/2-q[:,1]/-q[:,2]*k],1),-q[:,2]
