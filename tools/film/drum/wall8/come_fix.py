"""stones that would strike the two soldiers behind him fly a little further out instead; writes stones8n.npz"""
import numpy as np, subprocess, re, sys, shutil, ast
DX,DY='-3.2','-0.3'; shutil.copyfile('stones8n_before_come.npz','stones8n.npz'); add={}
for r in range(7):
    o=subprocess.run([sys.executable,'come8.py','stones8n.npz',DX,DY],capture_output=True,text=True).stdout; hit={}
    for l in o.splitlines():
        if re.match('a[24] ends',l): hit.update({i:min(v[0],hit.get(i,(999,))[0]) and (min(v[0],hit.get(i,(999,))[0]),) for i,v in ast.literal_eval(l[l.index('{'):]).items()})
    print(r,{i:v[0] for i,v in hit.items()}); 
    if not hit: break
    S=dict(np.load('stones8n_before_come.npz')); T=S['T']
    for i,v in hit.items(): a=add.setdefault(i,[0,v[0]-12]); a[0]+=.45; a[1]=min(a[1],v[0]-12)
    for i,(d,f1) in add.items(): f0=max(int(S['rel'][i]),50); f1=max(f1-1,f0+5); u=np.clip((np.arange(len(T))-f0)/(f1-f0),0,1); T[:,i,1]+=d*u*(2-u)
    np.savez('stones8n.npz',**S)
print(add)
