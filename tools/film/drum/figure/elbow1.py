"""The right elbow before the FIRST stroke of scene 1 (0.95 to 2.45 s), as elbow.py does for the second: carried with the arm, the needed twist given evenly.   python elbow1.py -> elbow_r1.npz"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, numpy as np, math
from mathutils import Vector
import common, mh, men, body, d_pose, scene1
A0,A1=.95,2.45
common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); b,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v); T=np.arange(A0,A1+1e-6,1/96)
def run(poles=None):
    S,E,H=[],[],[]
    for i,t in enumerate(T):
        c=scene1.stance0(t)
        if poles is not None: c['R']={**c['R'],'elbow':Vector(poles[i])}
        P,_=d_pose.take(arm,c); S.append(P.head('upperarm01.R')); E.append(P.head('lowerarm01.R')); H.append(P.head('wrist.R'))
    return [np.array(x) for x in (S,E,H)]
S,E,H=run(); u=H-S; u/=np.linalg.norm(u,axis=1)[:,None]; e=E-S; e-=(e*u).sum(1)[:,None]*u; e/=np.linalg.norm(e,axis=1)[:,None]
st=lambda E: np.linalg.norm(np.diff(E-S,axis=0),axis=1); d0=st(E)
Q=[e[0]]
for i in range(1,len(T)): r=Vector(u[i-1]).rotation_difference(Vector(u[i])); q=np.array(r@Vector(Q[-1])); q-=(q@u[i])*u[i]; Q.append(q/np.linalg.norm(q))
Q=np.array(Q); an=lambda i,a,b: math.atan2(np.cross(a,b)@u[i],a@b); ih=int(np.argmin(abs(T-2.0))); n=len(T)-1; want=an(ih,Q[ih],e[ih]); end=an(n,Q[n],e[n])
ez=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip(x,0,1))
end=want+(end-want+math.pi)%(2*math.pi)-math.pi
tw=np.where(T<=2.0,want*ez((T-1.0)/1.0),want+(end-want)*ez((T-2.02)/.38)); R=np.cross(u,Q); G=Q*np.cos(tw)[:,None]+R*np.sin(tw)[:,None]; pole=S+G
np.savez(os.path.join(_h,'elbow_r1.npz'),t=T,p=pole); S2,E2,H2=run(pole); d1=np.linalg.norm(np.diff(E2-S2,axis=0),axis=1)
print('twist stroke',round(math.degrees(want)),'end',round(math.degrees(end)),'before',round(d0.max()*1000),'mm at',round(T[d0.argmax()],2),'after',round(d1.max()*1000),'mm at',round(T[d1.argmax()],2),'wrist same',round(np.abs(H2-H).max()*1000,1),'ends',round(np.linalg.norm(E2[0]-E[0])*1000,1),round(np.linalg.norm(E2[-1]-E[-1])*1000,1))
for i in range(0,len(T),4): print(round(T[i]*24,1),'was',(E-S)[i].round(2),'now',(E2-S2)[i].round(2),'steps',round(d0[max(0,i-4):i+1].max()*1000),round(d1[max(0,i-4):i+1].max()*1000))
