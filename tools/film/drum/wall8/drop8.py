import numpy as np, json, proj
S=dict(np.load('stones8n_before_fall.npz')); T=S['T']; proj.T=T; i=203
for f in (84,88,90,92,94,96,100): print(f,T[f,i].round(2))
g=9.81/24/24; f0=90; p=T[f0,i,:3].copy(); v=T[f0,i,:3]-T[f0-1,i,:3]; v=v+np.array([.055,-.012,0]); q=T[:,i,3:].copy(); q0=q[f0]; dq=q[f0]-q[f0-2]; lie=None; R0=None
for f in range(f0+1,len(T)):
    if lie is None:
        v[2]-=g; p=p+v; nq=q0+dq/2*(f-f0)*.8; nq/=np.linalg.norm(nq); T[f,i,:3]=p; T[f,i,3:]=nq; lo=proj.verts(i,f)[:,2].min()
        if lo<.12: p[2]+=.12-lo; T[f,i,2]=p[2]; lie=f; L=T[f,i].copy(); u=v.copy()
    else:      # a last short roll on the heap
        k=f-lie; L[:2]+=u[:2]*.75**k; T[f,i]=L
print('203 lands at',lie,T[lie,i,:3].round(2))
def fall(i,f0,push,floor=.06):
    p=T[f0,i,:3].copy(); v=(T[f0,i,:3]-T[f0-3,i,:3])/3; v[2]=min(v[2],0); v+=np.array(push); q0=T[f0,i,3:].copy(); dq=(T[f0,i,3:]-T[f0-4,i,3:])/4; dq*=min(1,.05/max(np.linalg.norm(dq),1e-6)); lie=None
    for f in range(f0+1,len(T)):
        if lie is None:
            v[2]-=g; p=p+v; nq=q0+dq*(f-f0); T[f,i,:3]=p; T[f,i,3:]=nq/np.linalg.norm(nq); lo=proj.verts(i,f)[:,2].min()
            if lo<floor: p[2]+=floor-lo; T[f,i,2]=p[2]; lie=f; L=T[f,i].copy(); u=v.copy()
        else: L[:2]+=u[:2]*.7**(f-lie); T[f,i]=L
    print(i,'falls from',f0,'lies at',lie,'end',T[107,i,:3].round(2))
fall(166,91,(0,-.01,0),.10); fall(96,103,(.01,-.01,0),.3); fall(161,84,(.02,.125,0),.10); fall(356,84,(.02,.09,0)); fall(480,90,(.01,.03,0)); fall(599,84,(.03,.02,0))
S['T']=T; np.savez('stones8n.npz',**S)
