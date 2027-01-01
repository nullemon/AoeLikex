import sys,os,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender')); sys.dont_write_bytecode=True
sys.argv=['x','draw',os.environ['WORK']+'/w','horses','0']; os.environ['CAST']=os.environ['WORK']+'/hcast'
import numpy as np, opening_film as F
t=time.time(); K=F.unpack('horses'); R=F.riders(K); print('riders',time.time()-t,flush=True)
D={}
for i,r in enumerate(R):
    if r.pole:
        D['m%d'%i]=np.array([r.places(k)[2]['spear'] for k in range(-60,100)]); D['p%d'%i]=r.pole; print(i,r.pole,D['m%d'%i][60],flush=True)
D['eye']=None
np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'poles.npz'),**{k:v for k,v in D.items() if v is not None}); print('done',time.time()-t)
