"""Recorded human movement on our own men (see ../HOW-MOCAP.md). Source: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, as BVH by B. Hahne.
    Take       one recording, in the measure of our men: places in leg lengths, turns against its own T-pose, seen from the way the hips look
    Score      several takes one after the other for ONE man: softly mixed (hips first, then trunk, then arms), led along a way, feet locked
    Fighter    the man himself: same words as soldier.Soldier (motion, shield_at, spear, walk.path), so cast.py and actor.py take him as he is
    Baked      the same man out of a small file: no recording is needed any more
Axes: he looks to -Y, x to his left, z up; yaw 0 = looks to -Y, + = turns to his left."""
import base, math, os, numpy as np
from mathutils import Vector, Quaternion
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as smooth
import mh, body, move, people, soldier
from move import Keys, ease, loc, rot2, qmul, qmat, slerp
DIR=os.environ.get('CMU',os.path.join(os.environ.get('HERO_TMP','.'),'cmu')); URL='https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/%03d/%s.bvh'; FPS=120
_C={}
def fetch(n):
    f=os.path.join(DIR,n+'.bvh')
    if not os.path.exists(f): import urllib.request; os.makedirs(DIR,exist_ok=True); urllib.request.urlretrieve(URL%(int(n.split('_')[0]),n),f)
    return f
def read(f):
    """BVH -> names, parents, world turns R[frame,joint], world places X[frame,joint]; frame 0 is the T-pose"""
    T=open(f).read().split(); i=0; N=[];P=[];O=[];C=[];st=[]
    while T[i]!='MOTION':
        w=T[i]
        if w in('ROOT','JOINT'): N.append(T[i+1]);P.append(st[-1] if st else -1);i+=2;continue
        if w=='End': N.append('end');P.append(st[-1]);C.append([]);i+=2;continue
        if w=='{': st.append(len(N)-1)
        elif w=='}': st.pop()
        elif w=='OFFSET': O.append([float(x) for x in T[i+1:i+4]]);i+=4;continue
        elif w=='CHANNELS': n=int(T[i+1]);C.append(T[i+2:i+2+n]);i+=2+n;continue
        i+=1
    n=int(T[i+2]); D=np.array(T[i+6:],float).reshape(n,-1); O=np.array(O); R=np.zeros((n,len(N),3,3)); X=np.zeros((n,len(N),3)); k=0
    for j in range(len(N)):
        L=np.tile(np.eye(3),(n,1,1)); tr=np.tile(O[j],(n,1))
        for c in C[j]:
            v=D[:,k]; k+=1; q='XYZ'.index(c[0])
            if 'pos' in c: tr[:,q]=v+(O[j][q] if P[j]>=0 else 0); continue
            a=np.radians(v); co,s=np.cos(a),np.sin(a); M=np.zeros((n,3,3)); u,w=(q+1)%3,(q+2)%3; M[:,q,q]=1; M[:,u,u]=M[:,w,w]=co; M[:,u,w]=-s; M[:,w,u]=s; L=L@M
        if P[j]<0: R[:,j],X[:,j]=L,tr
        else: R[:,j]=R[:,P[j]]@L; X[:,j]=X[:,P[j]]+np.einsum('nij,nj->ni',R[:,P[j]],tr)
    return N,P,R,X
def quat(M):
    """matrices (n,3,3) -> turns without jumps"""
    from scipy.spatial.transform import Rotation; q=Rotation.from_matrix(M).as_quat()[:,[3,0,1,2]]
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]=-q[i]
    return q
def qz(a): a=np.asarray(a,float); z=np.zeros_like(a); return np.stack([np.cos(a/2),z,z,np.sin(a/2)],-1)
def turned(q,v): return np.einsum('...ij,...j->...i',qmat(np.asarray(q)),np.asarray(v,float))
def rot2s(a,p): c,s=np.cos(a),np.sin(a); return np.stack([p[...,0]*c-p[...,1]*s,p[...,0]*s+p[...,1]*c],-1)
TRUNK=('Hips','Spine','Spine1','Neck1','Head')
def runs(c):
    d=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0])); return list(zip(d[::2],d[1::2]))
class Take:
    def __init__(s,n,mirror=False):
        N,P,R,X=read(fetch(n)); s.n=n; C=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); J={k:i for i,k in enumerate(N)}; D=np.einsum('ij,nkjl,lm->nkim',C,np.einsum('nkij,klj->nkil',R[1:],R[0]),C.T); X=X[1:]@C.T; side=('Left','Right'); F=len(X)
        L=sum(np.linalg.norm(X[0,J['Left'+a]]-X[0,J['Left'+b]]) for a,b in (('UpLeg','Leg'),('Leg','Foot'))); X=X/L
        hip=(X[:,J['LeftUpLeg']]+X[:,J['RightUpLeg']])/2; fw=D[:,J['Hips']]@np.array([0,-1.,0]); yaw=np.unwrap(np.arctan2(fw[:,0],-fw[:,1])); un=qz(-yaw)
        s.q={k:qmul(un,quat(D[:,J[k]])) for k in TRUNK}; s.hip,s.yaw=hip,yaw; s.ank=np.stack([X[:,J[a+'Foot']] for a in side],1); toe=np.stack([X[:,J[a+'ToeBase']] for a in side],1); s.knee=np.stack([rot2z(-yaw,X[:,J[a+'Leg']]-hip) for a in side],1)
        fl=[np.percentile(s.ank[:,i,2],3) for i in (0,1)]; ft=[np.percentile(toe[:,i,2],3) for i in (0,1)]; s.hip=s.hip-[0,0,np.mean(fl)]; s.ank=s.ank-np.array([[0,0,a] for a in fl]); toe=toe-np.array([[0,0,a] for a in ft]); f=np.stack([D[:,J[a+'Foot']]@np.array([0,-1.,0]) for a in side],1); s.fy=np.unwrap(np.arctan2(f[...,0],-f[...,1]),axis=0); s.pitch=-np.arcsin(np.clip(f[...,2],-1,1)); v=np.linalg.norm(np.gradient(smooth(toe,2,axis=0),1/FPS,axis=0),axis=-1); s.down=np.zeros((F,2),bool)
        for i in (0,1):
            c=(toe[:,i,2]<.065)&(v[:,i]<1.15)
            for a,b in runs(~c):
                if b-a<5 and a>0 and b<F: c[a:b]=True
            for a,b in runs(c):
                if b-a<7 and a>0 and b<F: c[a:b]=False
            s.down[:,i]=c; flat=c&(s.ank[:,i,2]<.03)&(v[:,i]<.25); w=s.pitch[flat,i] if flat.sum()>12 else s.pitch[s.ank[:,i,2]<.03,i]; s.pitch[:,i]-=np.median(w) if len(w) else 0
        s.arm=[];s.hand=[]; A=[];E=[]
        for a in side:
            sh,el,wr=(X[:,J[a+k]] for k in ('Arm','ForeArm','Hand')); l=np.linalg.norm(el[0]-sh[0])+np.linalg.norm(wr[0]-el[0]); A.append(rot2z(-yaw,(wr-sh)/l)); E.append(rot2z(-yaw,(el-sh)/l)); s.hand.append(qmul(un,quat(D[:,J[a+'Hand']])))
        s.wr,s.el=np.stack(A,1),np.stack(E,1); s.hand=np.stack(s.hand,1); s.len=F
        if mirror:      # his left becomes his right
            m=np.array([-1.,1,1]); mq=np.array([1.,1,-1,-1]); s.hip=s.hip*m; s.yaw=-s.yaw; s.q={k:v*mq for k,v in s.q.items()}; s.ank=(s.ank*m)[:,::-1]; s.knee=(s.knee*m)[:,::-1]; s.fy=-s.fy[:,::-1]; s.pitch=s.pitch[:,::-1]; s.down=s.down[:,::-1]; s.wr=(s.wr*m)[:,::-1]; s.el=(s.el*m)[:,::-1]; s.hand=(s.hand*mq)[:,::-1]
def rot2z(a,p): return np.concatenate([rot2s(a,p[...,:2]),p[...,2:]],-1)
STRIDE,LIFT=1.13,1.32
def take(n,mirror=False):
    """a name may end with + (longer strides, feet and knees higher; what stands still goes on standing still) and with m (left and right exchanged)"""
    if (n,mirror) not in _C:
        b=n.rstrip('m'); K=Take(b.rstrip('+'),mirror!=(n[-1]=='m'))
        if b[-1]=='+': h0=K.hip[0,:2].copy(); K.hip[:,:2]=h0+(K.hip[:,:2]-h0)*STRIDE; K.ank[...,:2]=h0+(K.ank[...,:2]-h0)*STRIDE; K.ank[...,2]+=(LIFT-1)*np.maximum(0,K.ank[...,2]-.05); K.knee[...,:2]*=STRIDE
        _C[n,mirror]=K
    return _C[n,mirror]
def at(a,x):
    """values at broken frames"""
    x=np.clip(x,0,len(a)-1.001); i=x.astype(int); k=(x-i).reshape((-1,)+(1,)*(a.ndim-1)); return a[i]*(1-k)+a[i+1]*k
def unit(q): return q/np.linalg.norm(q,axis=-1,keepdims=True)
def mixq(a,b,k): return slerp(a,b,np.broadcast_to(k.reshape((-1,)+(1,)*(a.ndim-1)),a.shape[:-1]+(1,)))
class Score:
    """parts [(film second, take, second of the take, speed, mirror)]; way [(t,x,y)] and face [(t,degrees)]: where the recording is led (None: as recorded); soft: seconds of a mixing; late: trunk and arms come later than the hips"""
    def __init__(s,parts,way,face,leg,t0,t1,soft=.34,late=(.0,.05,.11),soften=None):
        T=s.T=np.arange(t0,t1+.5/FPS,1/FPS); n=len(T); s.leg=leg; cur=None
        for j,p in enumerate(parts):
            tp,nm,ts=p[:3]; sp=p[3] if len(p)>3 else 1.; K=take(nm,p[4] if len(p)>4 else False); x=(ts+(T-tp)*sp)*FPS; g=lambda a: at(a,x); c=dict(hip=g(K.hip),yaw=g(K.yaw[:,None])[:,0],ank=g(K.ank),knee=g(K.knee),fy=g(K.fy),pitch=g(K.pitch),wr=g(K.wr),el=g(K.el),hand=unit(g(K.hand)),**{k:unit(g(v)) for k,v in K.q.items()}); dn=K.down[np.clip(x,0,K.len-1).astype(int)]; off=(x<0)|(x>K.len-1)
            if cur is None: y=c['yaw'][0]; s.start=c; cur,down=c,dn.copy(); cur['seg']=np.zeros(n,int); s.over=off.copy(); continue
            so=p[5] if len(p)>5 else soft; i=int(np.clip((tp+so/2-t0)*FPS,0,n-1)); da=cur['yaw'][i]-c['yaw'][i]; mid=c['hip'][i,:2].copy()      # the new take is laid on the old one where both count the same
            for k in ('hip','ank'): q=c[k]; o=np.concatenate([rot2s(da,q[...,:2]-mid)+cur['hip'][i,:2],q[...,2:]],-1); c[k]=o
            c['yaw']=c['yaw']+da; c['fy']=c['fy']+da; w=[ease((T-tp-l)/so) for l in late]
            for k in ('hip','yaw','ank','knee','fy','pitch'): W=w[0].reshape((-1,)+(1,)*(c[k].ndim-1)); cur[k]=cur[k]*(1-W)+c[k]*W
            cur['Hips']=mixq(cur['Hips'],c['Hips'],w[0])
            for k in TRUNK[1:]: cur[k]=mixq(cur[k],c[k],w[1])
            cur['wr'],cur['el']=(cur[k]*(1-w[2][:,None,None])+c[k]*w[2][:,None,None] for k in ('wr','el')); cur['hand']=mixq(cur['hand'],c['hand'],w[2]); down=np.where((w[0]>.5)[:,None],dn,down); s.over=np.where(w[0]>.5,off,s.over)
        s.c=c=cur; s.parts=parts
        for k in ('hip','ank'): c[k]=c[k]*leg
        c['knee']=c['knee']*leg
        # the man is led: first turned, then moved
        Y=c['yaw']; fk=[(f[0],f[1]+(f[2]+s.rel(f[0]) if len(f)>2 else 0)) for f in face]; want=np.radians([f[1] for f in fk]); have=np.interp([f[0] for f in fk],T,Y); have=have+2*np.pi*np.round((want[0]-have[0])/2/np.pi); d=PchipInterpolator([f[0] for f in fk],want-have)(np.clip(T,fk[0][0],fk[-1][0])) if len(fk)>1 else np.full(n,(want-have)[0]); h=c['hip'][:,:2].copy(); V=np.gradient(h,1/FPS,axis=0); V=rot2s(d,V); h2=np.cumsum(V,0)/FPS; rel=c['ank'][...,:2]-h[:,None]; rel=rot2s(np.broadcast_to(d[:,None],rel.shape[:2]),rel); c['yaw']=Y+d+2*np.pi*np.round(0); c['fy']=c['fy']+d[:,None]+(c['yaw']-Y-d)[:,None]; w_=np.array([[q[1],q[2]] for q in way]); tw=[q[0] for q in way]; hv=np.stack([np.interp(tw,T,h2[:,i]) for i in (0,1)],1); e=(PchipInterpolator(tw,w_-hv)(np.clip(T,tw[0],tw[-1])) if len(tw)>1 else np.tile((w_-hv)[0],(n,1))); h2=h2+e; s.led=np.linalg.norm(np.gradient(e,1/FPS,axis=0),axis=1); c['hip'][:,:2]=h2; c['ank'][...,:2]=rel+h2[:,None]; s.down=down; s.down=down.copy()
    def rel(s,t):
        """how far the recorded hips are turned at t, against the first moment of that take (there he looks at his opponent)"""
        p=[q for q in s.parts if q[0]<=t+1e-6][-1]; K=take(p[1],p[4] if len(p)>4 else False); return math.degrees(float(np.interp((p[2]+(t-p[0])*(p[3] if len(p)>3 else 1.))*FPS,np.arange(K.len),K.yaw))-K.yaw[4])
    def lock(s,rig,foot):
        """every foot that stands gets one place on the ground; between two places it goes as recorded, bent to begin and end there"""
        c=s.c; n=len(s.T); s.za=foot.za; A=c['ank'].copy(); A[...,2]+=foot.za; out=np.zeros((n,2,3)); s.plants=[[],[]]; busy=np.zeros(n,bool); pitch=np.clip(c['pitch'],-.45,1.25); fy=c['fy']
        for i,S in enumerate('LR'):
            d=s.down[:,i].copy(); bl=foot.ball[S]; ball=lambda a: A[a,i,:2]+rot2s(fy[a,i],np.broadcast_to(bl[:2]*[1,1],(len(a),2)))
            for a,b in runs(d):      # a standing foot that would have to slide far takes a step instead
                B=ball(np.arange(a,b)); L=b-a; k=a
                while L>30:
                    m=np.arange(k,b); q=np.linalg.norm(B[m-a]-B[k-a:k-a+6].mean(0),axis=1); j=np.flatnonzero(q>.20)
                    if not len(j) or k+j[0]+10>b: break
                    m0=k+int(j[0]); lo=max(k+(4 if k==a else 26),m0-12); hi=min(b-4,lo+32); u=0
                    while busy[lo:hi].any() and hi<b-5 and u<60: lo+=1; hi+=1; u+=1
                    if hi-lo<16: break
                    d[lo:hi]=False; busy[lo:hi]=True; k=hi; L=b-k
            busy|=~d; s.down[:,i]=d; out[:,i]=A[:,i]; R=runs(d); PL=[]
            for a,b in R:
                m=np.arange(a,b); xy=np.median(ball(m),0); y=float(np.median(fy[m,i])); st=(*(xy-rot2(y,bl[:2])),y); PL.append((a,b,st)); pt=pitch[m,i]; pt=np.where(np.abs(pt)<.07,0,pt-np.sign(pt)*.07*np.exp(-(np.abs(pt)-.07)/.1)); pitch[m,i]=pt; out[m,i]=[foot._down(S,st,x) for x in pt]; fy[m,i]=y
            s.plants[i]=PL
            ends=[(None,0)]+[(k,None) for k in range(len(PL))]
            for k in range(len(PL)+1):      # the ways through the air
                a=PL[k-1][1] if k else 0; b=PL[k][0] if k<len(PL) else n
                if b<=a: continue
                m=np.arange(a,b); ea=out[a-1,i]-A[a-1,i] if k else None; eb=out[b,i]-A[b,i] if k<len(PL) else None; ea=eb if ea is None else ea; eb=ea if eb is None else eb
                if ea is None: continue
                x=(m-a+1)/(b-a+1); w=ease(x)[:,None]; out[m,i]=A[m,i]+ea*(1-w)+eb*w
                if k and k<len(PL):
                    D=np.linalg.norm(out[b,i,:2]-out[a-1,i,:2]); up=min(.10,.03+.16*D)*np.sin(np.pi*x)**1.2; base_=out[a-1,i,2]*(1-x)+out[b,i,2]*x; out[m,i,2]=np.maximum(out[m,i,2],base_+up); ya,yb=fy[a-1,i],fy[b,i]; raw=c['fy'][m,i]; ka,kb=ya-raw[0],yb-raw[-1]; fy[m,i]=raw+ka*(1-w[:,0])+kb*w[:,0]
                tip=rot_low(pitch[m,i],bl); out[m,i,2]=np.maximum(out[m,i,2],tip+foot.za+.004)
        s.foot=out; c['fy']=fy; c['pitch']=pitch
        lim=np.full(n,9.)
        for i,S in enumerate('LR'): h=c['hip'][:,:2]+rot2s(c['yaw'],np.broadcast_to(foot.hip[S][:2],(n,2))); d=np.hypot(*(out[:,i,:2]-h).T); g=s.down[:,i]; lim=np.minimum(lim,out[:,i,2]+np.sqrt(np.maximum(.01,(foot.leg*.992)**2-d*d))+np.where(g,0,.07))
        from scipy.ndimage import minimum_filter1d; low=smooth(minimum_filter1d(lim,9),4); z=c['hip'][:,2]+foot.za; s.z=np.minimum(z,low); s.cut=z-s.z
def rot_low(p,bl):
    """how deep the sole would go under the ankle's rest height when tipped"""
    r=abs(bl[1]); h=-bl[2]; return np.where(p>0,np.maximum(r*np.sin(np.maximum(p,0))-h*(1-np.cos(p)),0),np.maximum(.045*np.sin(np.maximum(-p,0)),0))
class Foot:
    """only the measures of a man's feet, for Walk._down"""
    def __init__(s,rig): H,I=rig.H,rig.i; s.za=H[I['foot.L']][2]; s.g=lambda x,y:0.; s.ball={S:H[I['toe3-1.'+S]]-H[I['foot.'+S]] for S in 'LR'}; s.hip={S:H[I['upperleg01.'+S]] for S in 'LR'}; s.leg=sum(np.linalg.norm(H[I[b]]-H[I[a]]) for a,b in (('upperleg01.L','lowerleg01.L'),('lowerleg01.L','foot.L')))
    _down=move.Walk._down
class Way:
    """what scene9.py asks of soldier.walk"""
    def __init__(s,f): s.f=f
    def path(s,t): return s.f.val('hip',t)[:2]
    def cr(s,t): return s.f.stand-s.f.val_z(t)
    def base(s,t): return np.array([*s.path(t),s.f.val('yaw',t)])
class Fighter(soldier.Soldier):
    warp=None; meet=None      # warp(t): the body's own time (a man who is stopped); meet(t,centre,normal): leads the shield to a place
    keyed=False      # True: the sword is carried by the keys hand and wood, as a spear is
    """shield, turn, hand, way: keys as in Soldier, but seen from the CHEST (x to his left, -y before him, z above the ground when he stands upright), so they go with every turn and bend of the recorded trunk; free: how much of the recorded arm is added (shield arm, weapon arm). sword: 'rec' = the sword hand is the recorded hand. touch(t,P) may correct the sword."""
    def __init__(s,name,parts,way,face,look,shield=[(0,.16,-.34,1.18)],turn=[(0,.15,-1,.05)],hand=[(0,-.36,-.10,1.16)],wood=[(0,-.05,-.26,1)],free=(.35,.35),drop=None,fall=(1.,0.),throw=(0.,0.),sword=False,t0=35.1,t1=40.7,face_=None,gaze=.8,shield_lag=.10,tilt=[(0,0)],lower=[(0,0)],palm=(.87,-.50,0),elbow=(-.60,.80,-.40),late=(0.,.05,.11),soft=.34,tip=[(0,0,0)]):
        v=mh.shape(**people.MEN[name]['shape']); L=body.landmarks(v); s.name=name; r=s.rig=move.Rig(v); r.eye=(L['leye']+L['reye'])/2; s.ft=Foot(r); s.stand=r.H[r.i['upperleg01.L']][2]; s.sc=Score(parts,way,face,s.ft.leg,t0,t1,soft,late); s.sc.lock(r,s.ft); s.walk=Way(s); s.t0=t0; s.sh,s.tn,s.ha,s.wa,s.ti,s.lo,s.tp=(Keys(k) for k in (shield,turn,hand,wood,tilt,lower,tip)); s.look=look; s.drop=drop; s.fall=np.array([*fall,0.])/np.hypot(*fall); s.throw=np.array([*throw,0.]); s.sword=sword; s.palm=palm; s.elb=elbow; s.lag=shield_lag; s.mimic=face_ or (lambda t:{}); s.miss=[]; s.k=r.eye[2]/1.66; s.fr=free; s.gaze=gaze; s._w=s._f=None; s.kick=[]; s._c={}; s.mend=None; s._as=None; s.open=1.
        m=lambda b: np.array([r.sub[r.i[b],j] for j in range(len(r.names))]); s.mR,s.mL=m('upperarm01.R'),m('upperarm01.L'); s.fing=np.array([n.startswith(('finger','metacarpal')) for n in r.names]); s.mean=s.sc.c['wr'].mean(0); s.stands=smooth(s.sc.down.astype(float),9,axis=0); s.al=sum(np.linalg.norm(r.H[r.i[b]]-r.H[r.i[a]]) for a,b in (('upperarm01.L','lowerarm01.L'),('lowerarm01.L','wrist.L')))
        w=np.zeros(len(s.sc.T))      # where the take is true sword play the blade is the recorded one, elsewhere it follows the keys 'wood'
        for j,q in enumerate(parts): k=ease((s.sc.T-q[0]-late[2])/(q[5] if len(q)>5 else soft)) if j else 1.; w=w*(1-k)+k*(q[1].startswith('02_'))
        s.true=w
    def x(s,t): x=np.clip(((s.warp(t) if s.warp else t)-s.t0)*FPS,0,len(s.sc.T)-1.001); i=int(x); return i,x-i
    def val(s,k,t,q=False): a=s.sc.c[k] if isinstance(k,str) else k; i,f=s.x(t); r=a[i]*(1-f)+a[i+1]*f; return r/np.linalg.norm(r,axis=-1,keepdims=True) if q else r
    def val_z(s,t): return float(s.val(s.sc.z,t))
    def _body(s,t):
        P=move.Poser(s.rig); r=s.rig; yaw=float(s.val('yaw',t)); Y=qz(yaw); Q={k:qmul(Y,s.val(k,t,True)) for k in TRUNK}; lo=float(s.lo(t)); h=s.val('hip',t); z=float(s.val(s.sc.z,t))-lo; mid=(r.H[r.i['upperleg01.L']]+r.H[r.i['upperleg01.R']])/2
        P.rot('root',Quaternion(Q['Hips'])); now=(np.array(P.head('upperleg01.L'))+np.array(P.head('upperleg01.R')))/2; P.move('root',np.r_[h[:2],z]-now); ti=float(s.ti(t)); side=turned(Y,[1,0,0]); TT=np.array(Quaternion(Vector(side),math.radians(ti))); mx=lambda a,b,k: slerp(Q[a][None],Q[b][None],np.array([[k]]))[0]
        for b,q,g in (('spine05',mx('Hips','Spine',.35),.2),('spine04',mx('Hips','Spine',.7),.45),('spine03',Q['Spine'],.7),('spine02',mx('Spine','Spine1',.5),.9),('spine01',Q['Spine1'],1.)): P.set(b,qmul(np.array(Quaternion(Vector(side),math.radians(ti*g))),q))
        s1=qmul(TT,Q['Spine1']); P.set('neck01',slerp(s1[None],Q['Neck1'][None],np.array([[.3]]))[0]); P.set('neck02',slerp(s1[None],Q['Neck1'][None],np.array([[.7]]))[0]); P.set('neck03',Q['Neck1']); P.set('head',Q['Head'])
        for i,S in enumerate('LR'):
            a=s.val(s.sc.foot,t)[i]; fy=float(s.val('fy',t)[i]); pi=float(s.val('pitch',t)[i]); hp=np.array(P.head('upperleg01.'+S)); kn=rot2z(np.array(yaw),s.val('knee',t)[i])+np.r_[h[:2],0]-np.r_[0,0,0]; m=(hp+a)/2; kn[2]=m[2]; fo=np.r_[rot2(fy+(.10 if S=='L' else -.10),[0,-1.]),0]; bend=kn-m; bend=bend-(a-hp)*((a-hp)@bend)/((a-hp)@(a-hp)); ax=(a-hp)/np.linalg.norm(a-hp); dw=float(s.val(s.stands,t)[i]); fp=fo-ax*(fo@ax); be=bend/max(.05,np.linalg.norm(bend))*min(1,np.linalg.norm(bend)/.10); k=fp*(.95*dw+.12*(1-dw))+be*(.55*dw+1.*(1-dw)); limb=lambda: P.limb('upperleg01.'+S,'lowerleg01.'+S,'foot.'+S,tuple(a),tuple(hp+k*8)); limb(); wring(P,S,k/np.linalg.norm(k),fo,limb); P.set('foot.'+S,move.rz(fy)@move.rx(pi))
            dn=bool(s.sc.down[s.x(t)[0],i])
            if pi>0:
                for j in range(1,6): P.set(f'toe{j}-1.{S}',move.rz(fy)@move.rx(pi*(.10 if dn else .7)))
        a=np.asarray(s.look(t),float); b=np.asarray(s.look(t-.12),float); aim=.35*a+.65*b; f=turned(s1,[0,-1.,0]); e=aim-np.array(P.at('head',s.rig.eye)); back=abs(math.degrees(math.atan2(f[0]*e[1]-f[1]*e[0],f[0]*e[0]+f[1]*e[1]))); g=s.gaze*float(ease((128-back)/55))      # nobody looks at what is behind him: there the recorded head rules
        if g>.01: move.look(P,aim,g)
        return P,yaw,s1
    def chest(s,P,yaw,t):
        """the frame the arms live in: turns with the breast, leans half with it"""
        f=turned(s._s1,[0,-1.,0]); cy=s._cy=math.atan2(f[0],-f[1]); j=s.rig.i['spine01']; c0=s.rig.H[s.rig.i['clavicle.L']]*[0,1,1]; c=np.array(P.at('spine01',c0)); le=slerp(qz(cy)[None],np.asarray(s._s1)[None],np.array([[.45]]))[0]; return c,le,c0
    def put(s,C,p): c,q,c0=C; return c+turned(q,np.asarray(p,float)*[1,1,s.k]-c0)
    def rec(s,t,i): return s.val('wr',t)[i]-s.mean[i]
    def recorded(s,P,yaw,t,i):
        """wrist, way of the hand, palm, elbow of the recorded arm"""
        S='LR'[i]; h=np.array(P.head('upperarm01.'+S)); w=h+rot2z(np.array(yaw),s.val('wr',t)[i])*s.al; e=rot2z(np.array(yaw),s.val('el',t)[i]); q=qmul(qz(yaw),s.val('hand',t,True)[i]); return w,turned(q,[1. if S=='L' else -1.,0,0]),turned(q,[0,0,-1.]),e-rot2z(np.array(yaw),s.val('wr',t)[i])*.5
    def arms(s,t):
        k=round(t*9600)      # the same moment is asked for several times (pose, shield, weapon)
        if k not in s._c:
            if len(s._c)>5: s._c.pop(next(iter(s._c)))
            s._c[k]=s._arms(t)
        P,y,M,W=s._c[k]; Q=move.Poser(s.rig); Q.load((P.G,P.t)); return Q,y,M.copy(),W.copy()
    def guard(s,t):
        """only where the shield is (pose, yaw, chest, 4x4, miss)"""
        P,yaw,s._s1=s._body(t); C=s.chest(P,yaw,t); q=C[1]; rl=turned(qz(yaw),s.rec(t,0))*s.al*s.fr[0]; c=s.put(C,s.sh(t))+rl; nz=turned(q,s.tn(t)); nz/=np.linalg.norm(nz)
        if s.sword: c,nz=s.aside(C,c,nz,t)
        for tk,d,dur in s.kick: u=(t-tk)/dur; c=c+np.asarray(d)*(0 if u<0 else ease(u/.22)*math.exp(-2.6*max(0,u-.22))); nz=nz+np.asarray(d)*.9*(0 if u<0 else ease(u/.22)*math.exp(-4*max(0,u-.22))); nz/=np.linalg.norm(nz)
        if s.meet: c,nz=s.meet(t,c,nz)
        keep=P.save(); k=turned(q,[.75,.55,-.9]),turned(q,[-.75,0,.45]); lf=s.easy(t,'L') if s.natural else (0.,0.); k=(about(k[0],c-np.array(P.head('upperarm01.L')),lf[0]),k[1]) if s.natural else k; stop=s.held(t) if s.meet else None      # held(t): the way up of a shield that is stopped
        for _ in range(3):      # farther than his arm the shield cannot go
            P.load(keep); M,m1=move.shield(P,c,nz,tuple(k[0]),up=k[1] if stop is None else stop,n=6 if stop is None else 1,lean=lf[1])
            if m1<.003: break
            h=np.array(P.head('upperarm01.L'))-c; c=c+h/np.linalg.norm(h)*(m1*1.25+.004)
        return P,yaw,C,M,m1
    def _arms(s,t):
        P,yaw,C,M,m1=s.guard(t)
        if (s.sword=='rec' or s.sword is True) and not s.keyed:
            w,d,n,el=s.recorded(P,yaw,t,1); tp=s.tp(t); ax=np.cross(d,n); d=np.array(Quaternion(Vector(n),math.radians(tp[0]))@Vector(d)); g,W,m2=s.swing(P,w,d,n,el,M,t)
        else:
            g=s.put(C,s.ha(t))+turned(qz(yaw),s.rec(t,1))*s.al*s.fr[1]; d=turned(qz(yaw),s.wa(t)); d/=np.linalg.norm(d); move.reach(P,'R',g); pm,eb=turned(qz(yaw),s.palm),turned(qz(yaw),s.elb); e_=s.easy(t,'R') if s.natural else (0.,0.); pm,eb=(about(pm-d*(pm@d),d,e_[1]),about(eb,g-np.array(P.head('upperarm01.R')),e_[0])) if s.natural else (pm,eb); m2=move.fist(P,'R',g,tuple(d),tuple(pm),tuple(eb)); g,d,m2=s.slack(P,g,d,pm,eb,m2) if s.natural else (g,d,m2); W=frame(g,d,turned(qz(yaw),[0,-1.,0]))
        s.miss.append((m1,m2)); return P,yaw,M,W
    natural=False; _try=None; window=None; held=None; seedL=(62.,20.); seed=None      # seed: [(second, elbow, fist)], where the search for the weapon arm begins
    def easy(s,t,S):
        """(turn of the elbow about the line shoulder to hand, turn of the fist about the wood), in degrees: so chosen that the forearm is turned little and the wrist nearly straight; one calm curve over time"""
        if s._try is not None and S in s._try: return s._try[S]
        z=s.__dict__.setdefault('_easy',{})
        if S not in z:
            import armcheck; T=np.arange(s.t0+.02,s.t0+len(s.sc.T)/FPS-.05,.10); T=T if s.window is None else T[(T>s.window[0]/24-.5)&(T<s.window[1]/24+.25)]; O=[]; last=None; span=((-100,100),(-28,28)) if S=='L' else ((-110,110),(-180,180)); old=s._try; held,s.held=s.held,(lambda t: None)
            def cost(x,t,free=False):
                s._try={**(old or {}),S:tuple(x)}; s._c.clear()
                if S=='L': P,_,C,_,m=s.guard(t)
                else: s._try.setdefault('L',(0.,0.)); P,_,_,_=s._arms(t); m=s.miss.pop()[1]
                a,b=armcheck.angles(P,S); e=np.array(P.head('lowerarm01.'+S)); h=np.array(P.head('upperarm01.'+S)); q=np.array(P.head('spine02'))[:2]; near=max(0,.235-np.linalg.norm(e[:2]-q)) if e[2]<h[2]+.05 else 0.; up=max(0.,e[2]-h[2]-.06)+(2.5*max(0.,e[2]-h[2]+.145) if S=='L' else 0.)
                return (a/62)**2+(max(0,abs(a)-62)/12)**2+(b/24)**2+(max(0,b-26)/6)**2+900*near**2+(up/.10)**2+40*m+(0 if free else 0 if last is None else .25*(((x[0]-last[0])/22)**2+((x[1]-last[1])/22)**2))
            from scipy.optimize import minimize
            if S=='L': sd0=s.seedL
            elif s.seed is None: q=T[np.linspace(2,len(T)-3,6).astype(int)]; sd0=min([(a,b) for a in np.linspace(-90,90,7) for b in np.arange(-180,180,30.)],key=lambda x:sum(min(cost(x,t,True),25.) for t in q)); q=T[np.linspace(2,len(T)-3,9).astype(int)]; r=minimize(lambda x:sum(cost(x,t,True) for t in q),sd0,method='Nelder-Mead',options=dict(maxfev=40,initial_simplex=[sd0,(sd0[0]+14,sd0[1]),(sd0[0],sd0[1]+14)])); sd0=tuple(r.x)      # one steady way to hold it, good for the whole run
            for t in T:
                G=[(a,b) for a in np.linspace(*span[0],7) for b in np.linspace(*span[1],5 if S=='L' else 13)[:None if S=='L' else -1]] if last is None else [last]
                sd=sd0 if s.seed is None or S=='L' else tuple(float(np.interp(t,[k[0] for k in s.seed],[k[i] for k in s.seed])) for i in (1,2))
                if sd: G=[sd]; last=sd
                x0=min(G,key=lambda x:cost(x,t)); r=minimize(cost,x0,args=(t,),method='Nelder-Mead',options=dict(maxfev=34,initial_simplex=[x0,(x0[0]+9,x0[1]),(x0[0],x0[1]+7)],xatol=.5,fatol=.004)); last=tuple(r.x); O.append(last)
            s._try=old; s.held=held; s._c.clear(); O=np.array(O); O=smooth(O,.9,axis=0); z[S]=(T,O)
        T,O=z[S]; return float(np.interp(t,T,O[:,0])),float(np.interp(t,T,O[:,1]))
    def slack(s,P,g,d,pm,eb,m):
        """where the wrist would be bent more than 27 degrees the wood gives way a little"""
        import armcheck
        for _ in range(3):
            a,b=armcheck.angles(P,'R')
            if b<=26.5: break
            w=np.array(P.head('wrist.R')); h=(np.array(P.head('finger3-1.R'))+np.array(P.head('finger4-1.R')))/2-w; f=w-np.array(P.head('lowerarm01.R')); u=np.cross(h,f); k=min(b-26.,9.); d=about(d,u,k); pm=about(pm,u,k); m=move.fist(P,'R',g,tuple(d),tuple(pm),tuple(eb))
        return g,d,m
    def aside(s,C,c,nz,t):
        """the shield opens to his left while the sword hand crosses before him; a calm curve, looked ahead"""
        if s._as is None:
            g=np.arange(s.t0,s.t0+len(s.sc.T)/FPS,1/30); o=[]
            for u in g: w=s.val('wr',u)[1]; o.append(ease((w[0]+.02)/.45)*ease((-w[1]-.10)/.35))      # hand seen from the right shoulder, in arm lengths
            s._as=(g,smooth(np.array(o),3.2))
        k=float(np.interp(t,*s._as))*s.open; c=c+turned(C[1],[.27*k,.10*k,.0]); nz=nz+turned(C[1],[.95*k,0,0]); return c,nz/np.linalg.norm(nz)
    def swing(s,P,w,d,n,el,M,t):
        n=n-d*(d@n); n/=np.linalg.norm(n); i,f=s.x(t); tr=float(s.true[i]*(1-f)+s.true[i+1]*f)      # the recorded hand closes on the sword: where the wood lies in that hand
        z=s.rig.__dict__.get('_true')
        if z is None: move.truefist(move.Poser(s.rig),'R',np.array([-.3,-.3,1.2]),np.array([0,0,1.]),np.array([1.,0,0]),(-.5,.5,.8)); z=s.rig.__dict__['_true']
        sg=-1; q=Quaternion(Vector(n),sg*float(z['th'])); S_=np.array(q@Vector(d))
        if tr<1: cy=s._cy; wd=turned(qz(cy),s.wa(t)); wd/=np.linalg.norm(wd); S_=tr*S_+(1-tr)*wd; S_/=np.linalg.norm(S_); n=tr*n+(1-tr)*turned(qz(cy),s.palm); n=n-S_*(S_@n); n/=np.linalg.norm(n); el=tr*np.asarray(el)+(1-tr)*turned(qz(cy),s.elb)*.5; d=np.array(Quaternion(Vector(n),-sg*float(z['th']))@Vector(S_))
        ax=np.cross(d,n)*sg; ax=-ax if ax@S_<0 else ax; o=z['g']*z['big']; g=w+d*float(o[0])+n*float(o[1])+ax*float(o[2])
        if s.mend: g,S_=s.mend(t,g,S_,n,s)
        move.reach(P,'R',g); m=move.fist(P,'R',g,tuple(S_),tuple(n),tuple(el)); return g,frame(g,S_,d),m
    def loose(s,P,yaw,t,S):
        """an empty arm, as recorded"""
        i='LR'.index(S); P.free(S); w,d,n,el=s.recorded(P,yaw,t,i); move.reach(P,S,w,12.); h=np.array(P.head('upperarm01.'+S)); P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,tuple(w),tuple(h+el*6)); f=w-np.array(P.head('lowerarm01.'+S)); f/=np.linalg.norm(f); d=.5*d+.5*f; P.hand(S,tuple(d),tuple(n)); [P.curl(S,f_,(24+5*f_,34,20)) for f_ in (2,3,4,5)]
    def motion(s,t):
        if s.drop is None or t<s.drop: return s.arms(t)[0]
        P,yaw,s._s1=s._body(t); [s.loose(P,yaw,t,S) for S in 'LR']; b=P.local(); kr,kl=ease((t-s.drop)/.34),ease((t-s.drop-s.lag)/.36)
        if kr<1 or kl<1:
            a=s.arms(min(t,s.drop+.25))[0].local(); of=ease((t-s.drop)/.10),ease((t-s.drop-s.lag)/.10); q=b[1].copy()
            for m,k,o in ((s.mR,kr,of[0]),(s.mL,kl,of[1])): X=slerp(a[1],b[1],np.full((len(q),1),k)); xf=slerp(a[1],b[1],np.full((len(q),1),max(k,.8*o))); q[m]=X[m]; q[m&s.fing]=xf[m&s.fing]
            P.G,P.t=P.r.matrices(b[0],q)
        return P
def wring(P,S,knee,foot,limb):
    """the turn between hip and standing foot is shared by thigh and shank; else trousers and knee are wrung in one place"""
    def off(b,axis,want):      # how far the front of a bone is turned from the wanted way, about the length of the limb
        u=axis/np.linalg.norm(axis); f=qmat(P.G[P.r.i[b]])@np.array([0,-1.,0]); f=f-u*(f@u); w=want-u*(want@u)
        if min(np.linalg.norm(f),np.linalg.norm(w))<.15: return 0.,u
        return math.degrees(math.atan2(np.cross(f,w)@u,f@w)),u
    h,k=np.array(P.head('upperleg01.'+S)),np.array(P.head('lowerleg01.'+S)); d,u=off('upperleg01.'+S,k-h,knee); P.axis('upperleg01.'+S,tuple(u),d*.55); P.axis('upperleg02.'+S,tuple(u),d*.45); limb()
    k,a=np.array(P.head('lowerleg01.'+S)),np.array(P.head('foot.'+S)); d,u=off('lowerleg01.'+S,a-k,.35*knee+.65*foot); P.axis('lowerleg01.'+S,tuple(u),d*.6); P.axis('lowerleg02.'+S,tuple(u),d*.4); d,u=off('lowerleg02.'+S,a-k,foot); P.axis('lowerleg02.'+S,tuple(u),d*.7)
def about(v,u,deg): return np.array(Quaternion(Vector(u),math.radians(deg))@Vector(v))
def frame(g,d,f):
    f=np.asarray(f,float); f=f-d*(f@d); f/=np.linalg.norm(f); W=np.eye(4); W[:3,:3]=np.stack([np.cross(f,d),f,d],1); W[:3,3]=g; return W
class Blow:
    """a cut that lands on the other man's shield at tc: the blade is led there (within = seconds before), rests on it, and never goes through it"""
    def __init__(s,me,foe,tc,r=.52,up=.16,side=0.,within=.26,after=.40): s.f=foe; s.tc=tc; s.r=r; s.w=within; s.a=after; s.up=up; s.side=side; s.d=s.T=None; s.busy=False
    def spot(s,t): M=s.f.guard(t)[3]; z=M[:3,2]; u=np.array([0,0,1.])-z*z[2]; u/=np.linalg.norm(u); return M[:3,3]+u*s.up+np.cross(u,z)*s.side+z*.035
    def __call__(s,t,g,S_,n,me):
        if s.busy: s.raw=(g,S_); return g,S_
        if s.T is None:
            s.busy=True; me._arms(s.tc); g0,q0=s.raw; s.d=s.spot(s.tc)-(g0+q0*s.r); T=np.arange(s.tc-.5,s.tc+.9,1/60); O=[]
            for u in T:
                me._arms(u); g1,q1=s.raw; g1=g1+s.d*s.lead(u); M=s.f.guard(u)[3]; z=M[:3,2]; o=0.
                for r in np.linspace(.06,.79,16):
                    p=g1+q1*r-M[:3,3]; h=p@z; w=np.linalg.norm(p-z*h)
                    if w<.30 and -.45<h<.035: o=max(o,(.035-h)*min(1,(.30-w)/.03))
                O.append(z*o)
            from scipy.ndimage import maximum_filter1d; O=np.array(O); s.O=smooth(O,1.1,axis=0); s.T=T; s.busy=False; s.big=(np.linalg.norm(s.d),np.linalg.norm(s.O,axis=1).max())
        if s.T[0]<t<s.T[-1]: g=g+s.d*s.lead(t)+np.array([np.interp(t,s.T,s.O[:,i]) for i in range(3)])
        return g,S_
    def lead(s,t): x=t-s.tc; return float(ease((x+s.w)/s.w) if x<0 else 1-ease((x-.06)/s.a))
class Blows:
    def __init__(s,*b): s.b=b
    def __call__(s,t,g,S_,n,me):
        for b in s.b: g,S_=b(t,g,S_,n,me)
        return g,S_
def skate(s,a,b):
    """how far a standing ball of the foot wanders between two pictures (mm, worst); how deep a sole goes into the ground"""
    w=[];z=[]
    for i,S in enumerate('LR'):
        last=None
        for t in np.arange(a,b,1/24):
            P=s._body(t)[0]; p=np.array(P.head('toe3-1.'+S)); d=s.sc.down[s.x(t)[0],i] and s.sc.down[max(0,s.x(t)[0]-5),i]; z.append(p[2]-s.rig.H[s.rig.i['toe3-1.'+S]][2])
            if d and last is not None and on: w.append(np.hypot(*(p-last)[:2]))
            last,on=p,s.sc.down[s.x(t)[0],i]
    return 1000*max(w or [0]),1000*min(z)
class Baked:
    """a man out of the small file: the same words as Fighter, no recording needed"""
    def __init__(s,n,z):
        g=lambda k: z[n+'_'+k]; s.name=n; v=mh.shape(**people.MEN[n]['shape']); L=body.landmarks(v); s.rig=move.Rig(v); s.rig.eye=(L['leye']+L['reye'])/2; s.a=float(z['t0']); s.root=g('root').astype(float); s.q=unit(g('q').astype(float)/32000); s.S,s.W=g('shield').astype(float),g('wood').astype(float); d=float(g('drop')); s.drop=None if d<0 else d; s.sword=bool(g('sword')); s.walk=s; s.xy=g('way').astype(float); s.mend=None
    def _at(s,a,t,f): x=np.clip((t-s.a)*f,0,len(a)-1.001); i=int(x); return a[i],a[i+1],x-i
    def path(s,t): a,b,k=s._at(s.xy,t,24); return (a*(1-k)+b*k)[:2]
    def cr(s,t): a,b,k=s._at(s.xy,t,24); return float((a*(1-k)+b*k)[2])
    def motion(s,t): a,b,k=s._at(s.root,t,24); c,d,_=s._at(s.q,t,24); P=move.Poser(s.rig); r=move.mixed((a,c),(b,d),k); P.G,P.t=s.rig.matrices(*r); return P
    def _mat(s,a,t): x,y,k=s._at(a,t,96); M=np.eye(4); R=x[:3,:3]*(1-k)+y[:3,:3]*k; U_,_,Vt=np.linalg.svd(R); M[:3,:3]=U_@Vt; M[:3,3]=x[:3,3]*(1-k)+y[:3,3]*k; return M
    def shield_at(s,t): return s._mat(s.S,t) if s.sword else s._held(s.S,t,'wrist.L')      # (the leaders' shields must meet exactly)
    def spear(s,t): return s._held(s.W,t,'wrist.R')
    def _held(s,a,t,b):
        """the wood goes with the hand, as it lay in the hand in the two nearest key frames: no finger comes off it between them"""
        x=min(max((t-s.a)*24,0),len(s.root)-1.001); i=int(x); k=x-i; j=s.rig.i[b]
        def H(u): P=s.motion(u); M=np.eye(4); M[:3,:3]=move.qmat(P.G[j]); M[:3,3]=P.t[j]; return M
        if k<1e-4: return s._mat(a,t)
        r0,r1=[np.linalg.inv(H(s.a+(i+e)/24))@s._mat(a,s.a+(i+e)/24) for e in (0,1)]; R=r0*(1-k)+r1*k; U_,_,Vt=np.linalg.svd(R[:3,:3]); R[:3,:3]=U_@Vt; return H(t)@R
    def arms(s,t): return s.motion(t),0.,s.shield_at(t),s.spear(t)
def calm(s,L,wide=2.3):
    """necks over time: a head needs half a second to turn round, never one picture"""
    Q=np.array([x[1] for x in L])
    for b in ('neck01','neck02','neck03','head'):
        j=s.rig.i[b]; q=Q[:,j].copy()
        for i in range(1,len(q)):
            if q[i]@q[i-1]<0: q[i]=-q[i]
        Q[:,j]=unit(smooth(q,wide,axis=0))
    return [(x[0],q) for x,q in zip(L,Q)]
def bake(file,men,a,b):
    """our own men's key frames (24 a second; shield and weapon 96) into one file"""
    n=round((b-a)*24); O=dict(t0=a)
    for k,s in men.items():
        L=[s.motion(a+i/24).local() for i in range(n+1)]; L=calm(s,L); SW=[(s.shield_at(t),s.spear(t)) for t in (a+i/96 for i in range(4*n+1))]; O.update({k+'_root':np.array([x[0] for x in L],'f'),k+'_q':np.round(np.array([x[1] for x in L])*32000).astype('i2'),k+'_shield':np.array([x[0][:3] for x in SW],'f'),k+'_wood':np.array([x[1][:3] for x in SW],'f'),k+'_drop':-1. if s.drop is None else s.drop,k+'_sword':bool(s.sword),k+'_way':np.array([[*s.walk.path(a+i/24),s.walk.cr(a+i/24)] for i in range(n+1)],'f')})
    np.savez_compressed(file,**O); print('written',file,os.path.getsize(file)//1024,'kB')
def baked(file,looks):
    z=np.load(file); L={}
    for n,(lk,fc) in looks.items(): L[n]=Baked(n,z); L[n].look,L[n].mimic=lk,fc
    return L
