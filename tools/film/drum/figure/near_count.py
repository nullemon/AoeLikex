import sys; sys.argv=['x']
import numpy as np, math, scene1near as S, swing
def proj(p,t):
    a,b,ln,_,_=S.camera(t); f=(b-a)/np.linalg.norm(b-a); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); d=p-a; z=d@f
    return (d@r)/z*ln/18, (d@u)/z*ln/18*16/9, z
def seen(t):
    q=S.tau(t) if hasattr(S,'tau') else t; o={}
    for s in 'RL':
        A=swing.arm(q,s); tip=np.array(A['tip']); d=np.array(A['dir']); o[s]=any((lambda x,y,z: z>0 and abs(x)<.98 and abs(y)<.97)(*proj(tip-d*k,t)) for k in np.linspace(-.02,.50,14))
    return o
if __name__=='__main__':
    L=[(n,seen(n/24)) for n in range(120)]; E=[n for n,o in L if not (o['R'] or o['L'])]; print('empty',len(E),E); print('only one',[n for n,o in L if o['R']!=o['L']])
