"""looks for things that stand in one picture only: block by block, a picture against the middle of its two neighbours, compared with how the neighbours themselves do. python pops.py folder"""
import sys, numpy as np
from PIL import Image
d=sys.argv[1]; old=set(open('workm/turban_old.txt').read().split()); g=lambda n: np.asarray(Image.open(f'{d}/{n}.png').convert('RGB'),float); B=20; blk=lambda e: e[:1080,:1920].reshape(1080//B,B,1920//B,B).mean((1,3)); P={n:g(n) for n in range(1624,1629)}; E={}
for n in range(1625,1695):
    for k in (n-1,n,n+1): P.setdefault(k,None); P[k]=g(k) if P[k] is None else P[k]
    E[n]=blk(np.abs(P[n]-(P[n-1]+P[n+1])/2).mean(2)); P.pop(n-1)
for n in range(1627,1693):
    if str(n) not in old: continue
    o=[E[k] for k in (n-2,n+2,n-3,n+3) if k in E and str(k) not in old]
    if len(o)<2: continue
    x=E[n]-np.max(o,0); i=np.argsort(-x.ravel())[:3]; print(n,'strongest extra',[(int(j%96*B),int(j//96*B),round(float(x.ravel()[j]),1)) for j in i])
