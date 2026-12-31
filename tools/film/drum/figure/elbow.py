"""The right elbow in scene 1 from 2.55 to 4.6 s: instead of a fixed aim (where it flips over when the wrist rises past it) it is carried along with the arm without twist.
python elbow.py  -> writes elbow_r.npz beside this file and prints the greatest step per 1/96 s before and after"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, numpy as np, math
from mathutils import Vector
A0,A1=2.55,4.60
def main():
    import common, mh, men, body, d_pose, scene1
    common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); b,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v)
    T=np.arange(A0,A1+1e-6,1/96); 
    def run(poles=None):
        S,E,H=[],[],[]
        for i,t in enumerate(T):
            c=scene1.stance0(t); 
            if poles is not None: c['R']={**c['R'],'elbow':Vector(poles[i])}
            P,_=d_pose.take(arm,c); S.append(P.head('upperarm01.R')); E.append(P.head('lowerarm01.R')); H.append(P.head('wrist.R'))
        return [np.array(x) for x in (S,E,H)]
    S,E,H=run(); u=H-S; u/=np.linalg.norm(u,axis=1)[:,None]; e=E-S; e-=(e*u).sum(1)[:,None]*u; e/=np.linalg.norm(e,axis=1)[:,None]; st=lambda E: np.linalg.norm(np.diff(E-S,axis=0),axis=1); d0=st(E); print('before: greatest step',round(d0.max()*1000),'mm at',round(T[d0.argmax()],3))
    Q=[e[0]]      # carried along without twist
    for i in range(1,len(T)): r=Vector(u[i-1]).rotation_difference(Vector(u[i])); q=np.array(r@Vector(Q[-1])); q-=(q@u[i])*u[i]; Q.append(q/np.linalg.norm(q))
    Q=np.array(Q); an=lambda i,a,b: math.atan2(np.cross(a,b)@u[i],a@b); iu=int(np.argmin(abs(T-3.62))); ih=int(np.argmin(abs(T-4.0))); n=len(T)-1; want=an(ih,Q[ih],e[ih]); end=an(n,Q[n],e[n]); print('twist to give: at the stroke',round(math.degrees(want)),'at the end',round(math.degrees(end)))
    ez=lambda x: (lambda q:q*q*q*(q*(q*6-15)+10))(np.clip(x,0,1)); side=np.array([-1.,-.12,.10]); sd=side-(side@u[iu])*u[iu]; sd/=np.linalg.norm(sd); up=an(iu,Q[iu],sd); print('twist at the top',round(math.degrees(up))); up*=float(os.environ.get('SIDE',1))
    tw=up*ez((T-2.62)/.85)+(want-up)*ez((T-3.60)/.42); tw=np.where(T>4.02,want+(end-want)*ez((T-4.02)/.55),tw)      # out to the side while it rises, back for the blow
    G=np.array([np.array(Vector(q).copy()) for q in Q]); R=np.cross(u,G); G=G*np.cos(tw)[:,None]+R*np.sin(tw)[:,None]; pole=S+G*1.0
    np.savez(os.path.join(_h,'elbow_r.npz'),t=T,p=pole); S2,E2,H2=run(pole); d1=np.linalg.norm(np.diff(E2-S2,axis=0),axis=1); print('after: greatest step',round(d1.max()*1000),'mm at',round(T[d1.argmax()],3),'wrist same within',round(np.abs(H2-H).max()*1000,1),'mm; first and last elbow moved',round(np.linalg.norm(E2[0]-E[0])*1000,1),round(np.linalg.norm(E2[-1]-E[-1])*1000,1),'mm')
    for t in (2.6,2.8,3.0,3.1,3.2,3.4,3.62,3.8,3.9,3.97,4.,4.1,4.5): i=int(np.argmin(abs(T-t))); print(t,'elbow from shoulder: was',(E-S)[i].round(2),'now',(E2-S2)[i].round(2),'elbow height against shoulder')
if __name__=='__main__': main()
