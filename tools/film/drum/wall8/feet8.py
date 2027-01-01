"""does a standing foot slide? the lowest skin of each foot through the whole scene, in metres of the film"""
import numpy as np, giant8
from opening_elephant import LAND
import opening_elephant as EL
b=giant8.load(); J=b.J.index; W=b.S['W']; V=b.S['V'].astype(float); sh=giant8.shift(b)
for leg in ('handL','handR','pesL','pesR'):
    v=V[W[:,J(leg)]>.97]; v=v[v[:,2]<v[:,2].min()+.03]; H=np.c_[v,np.ones(len(v))]
    P=np.array([(r['B'][J(leg)]@H.T)[:3].T for r in b.rec])*giant8.BIG; low=P[:,:,2].min(1); c=P.mean(1); dn=low<low.min()+.02; runs=[]; a=None
    for k in range(len(c)+1):
        on=k<len(c) and dn[k]
        if on and a is None: a=k
        if not on and a is not None:
            if k-a>3: q=c[a+1:k-1]; runs.append((a-12,k-13,'drift cm',round(100*float(np.ptp(q[:,0])),1),round(100*float(np.ptp(q[:,1])),1)))
            a=None
    print(leg,'lowest %.3f highest %.3f'%(low.min(),low.max()),runs)
