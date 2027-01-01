import numpy as np
from teeth import S,W,saw
D={k:S[k] for k in S.files}; A=D['fr_V'].astype(float).copy(); mv=[]
for i in range(len(A)):
    v=A[i]; v0=v.copy()
    for _ in range(14):
        z=saw(v); k=np.clip((W@z-.006)/.008,0,1); k=np.maximum(k,W@k)[:,None]; a=v+k*.55*(W@v-v); v=a-k*.50*(W@a-a) if _%2 else a
    A[i]=v; mv.append((np.linalg.norm(v-v0,axis=1).max(),(k>0).mean(),np.percentile(saw(v0),98),np.percentile(saw(v),98),v0.std(0).prod()**(1/3)/v.std(0).prod()**(1/3)))
mv=np.array(mv); print('stone 31',mv[31].round(3)); print('most moved',mv[:,0].max().round(3),'middle',np.median(mv[:,0]).round(3),'teeth before/after',mv[:,2].max().round(3),mv[:,3].max().round(3)); D['fr_V']=A.astype('f'); np.savez_compressed('stones8o.npz',**D)
