import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np, scene1near as S, swing, near_count as C
from scipy.interpolate import PchipInterpolator as PI, CubicSpline
def rep(name,tau):
    S.tau=tau; t=np.arange(20,120)/24; out={}
    for s in 'RL': P=np.array([swing.tip(tau(x),s) for x in t]); out[s]=np.linalg.norm(np.diff(P,axis=0),axis=1)*1000
    f=lambda a,b: ' '.join('%d:%.0f/%.0f'%(20+i,out['R'][i],out['L'][i]) for i in range(a-20,b-20)); print(name,'\n ',f(22,40),'\n ',f(68,88)); E=[n for n in range(120) if not any(C.seen(n/24).values())]; print('  empty',len(E),E)
rep('now',S.tau)
