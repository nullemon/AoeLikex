"""Measures arms instead of trusting the eye: turn of the forearm, bend of the wrist, thickness of forearm and sleeve, fingers on the wood.
    python wall/armcheck.py [shots] [step]      (key frames from scene9r_men.npz, or LIVE=1; sleeves only if HERO_TMP holds the dressed men)"""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.dirname(HERE),HERE]
import numpy as np, math, move
from move import qmat,qmul
TURN,BEND,THICK,FAR=70.,30.,.85,.008
inv=lambda q: q*np.array([1,-1,-1,-1.])
def roll(q,u):
    """degrees of the turn q about the line u (the rest is bending)"""
    a=2*math.degrees(math.atan2(float(q[1:]@u),float(q[0]))); return (a+180)%360-180
def frame_(r,S):
    I=r.i; H=r.H; e,w=H[I['lowerarm01.'+S]],H[I['wrist.'+S]]; k=(H[I['finger3-1.'+S]]+H[I['finger4-1.'+S]])/2; f=(w-e)/np.linalg.norm(w-e); d=(k-w)/np.linalg.norm(k-w); return e,w,f,d
def angles(P,S):
    """(turn of the forearm from the elbow's hinge to the hand, bend of the wrist), against the body at rest"""
    r=P.r; I=r.i; G=P.G; e,w,f,d=frame_(r,S); rel=lambda a,b: qmul(inv(G[I[a+'.'+S]]),G[I[b+'.'+S]]); t=roll(rel('upperarm02','lowerarm01'),f)+roll(rel('lowerarm01','lowerarm02'),f)+roll(rel('lowerarm02','wrist'),f)
    return t,math.degrees(math.acos(np.clip((qmat(G[I['lowerarm02.'+S]])@f)@(qmat(G[I['wrist.'+S]])@d),-1,1)))-0.
def rings(r,S,V,lo=.18,hi=.93,n=7,key='body',A=None):
    """points of the arm in n slices from elbow to wrist (chosen on the man at rest)"""
    e,w,f,d=frame_(r,S); L=np.linalg.norm(w-e); x=(V-e)@f/L; off=np.linalg.norm(V-e-np.outer((V-e)@f,f),axis=1); ok=off<.095; u=np.linspace(lo,hi,n); return [np.flatnonzero(ok&(np.abs(x-c)<.045)) for c in u]
def thin(X,f):
    """smallest breadth of a slice, seen from all sides"""
    if len(X)<6: return np.nan
    a=np.cross(f,[.3,.5,.8]); a/=np.linalg.norm(a); b=np.cross(f,a); t=np.linspace(0,np.pi,18,endpoint=False); Y=X@np.stack([a,b],1)@np.stack([np.cos(t),np.sin(t)]); return float((np.quantile(Y,.97,0)-np.quantile(Y,.03,0)).min())
def fingers(P,S,g,s,rad):
    """greatest gap between the wood and the nearest part of each finger (metres)"""
    o=[]
    for k in (2,3,4,5):
        J=[np.array(P.head('finger%d-%d.%s'%(k,i,S))) for i in (1,2,3)]+[np.array(P.tail('finger%d-3.%s'%(k,S)))]; Q=np.concatenate([a+(b-a)*np.linspace(0,1,6)[:,None] for a,b in zip(J[1:],J[2:])]); D=np.linalg.norm(np.cross(Q-g,s),axis=1)-rad-.008; o.append((float(D.min()),float(D.max())))
    return o
def check(R,shots=(0,1,2),step=4,tmp=None,say=print):
    L=R.men_(); bad=[]; n=0
    for k in shots:
        for (m,a,b,lag,_) in R.LINES[k]:
            q=L[m]; r=q.rig; V=r.v[:13380]; rest={S:[thin(V[i],frame_(r,S)[2]) for i in rings(r,S,V)] for S in 'LR'}; z=None; f=tmp and os.path.join(tmp,'act_r_%s.npz'%m)
            if f and os.path.exists(f):
                z=np.load(f); j=[i for i,x in enumerate(z['names']) if str(x).startswith('fin_coat')][0]; C=z['c%d'%j]; org=z['org']; z0=float(z['t0']); import bpy, common
                with bpy.data.libraries.load(os.path.join(tmp,'act_r_%s.blend'%m)) as (x,y): y.objects=[o for o in x.objects if o=='fin_coat']
                co=y.objects[0]; c=np.zeros(len(co.data.vertices)*3,'f'); co.data.attributes['rest'].data.foreach_get('vector',c); c=c.reshape(-1,3); base=np.zeros(len(c)*3,'f'); co.data.vertices.foreach_get('co',base); base=base.reshape(-1,3)
            for F in sorted(set(list(range(R.SHOTS[k][0],R.SHOTS[k][1]+1,step))+([957,958,959] if k==2 else []))):
                u=R.run(F/24)-lag; P=q.motion(u); B=r.skin(V,P.G,P.t,r.idx[:13380],r.w[:13380]); M,W=q.shield_at(u),q.spear(u); n+=1
                for S in 'LR':
                    tu,be=angles(P,S); ax=qmat(P.G[r.i['lowerarm02.'+S]])@frame_(r,S)[2]; th=min(thin(B[i],ax)/t0 for i,t0 in zip(rings(r,S,V),rest[S])); g,s,rad=(M[:3,:3]@[0,.188,-.070]+M[:3,3],M[:3,0],.0142) if S=='L' else (W[:3,3],W[:3,2],.0135); fg=max(x[0] for x in fingers(P,S,g,s,rad)); sl=np.nan
                    if z is not None:
                        x=np.clip((u-z0)*24,0,len(C)-1); i=int(round(x)); Y=C[i]/16000.+org[i]; e,w=np.array(P.head('lowerarm01.'+S)),np.array(P.head('wrist.'+S)); ln=np.linalg.norm(w-e); near=(np.linalg.norm(np.cross(Y-e,(w-e)/ln),axis=1)<.12); t_=(Y-e)@(w-e)/ln/ln; sl=min([thin(Y[near&(np.abs(t_-v)<.05)],ax)/thin(B[rings(r,S,V,v,v,1)[0]],ax)/1. for v in (.3,.45,.6,.75,.88)])
                    why=[w_ for w_,c_ in (('turn',abs(tu)>TURN),('wrist',be>BEND),('forearm thin',th<THICK),('sleeve thin',sl<.97),('finger off the wood',fg>FAR)) if c_]
                    if why: bad.append(('ABC'[k],F,m,round(lag,2),'shield arm' if S=='L' else 'weapon arm','turn %d wrist %d forearm %.2f sleeve %.2f finger %.0f mm'%(tu,be,th,sl,fg*1000),', '.join(why)))
    return n,bad
if __name__=='__main__':
    import scene9r as R; sh=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else (0,1,2); n,bad=check(R,sh,int(sys.argv[2]) if len(sys.argv)>2 else 4,os.environ.get('HERO_TMP'))
    print('ARMS: men and pictures',n,'arms over the limits',len(bad),'of',2*n); [print('OVER',*x) for x in bad]
