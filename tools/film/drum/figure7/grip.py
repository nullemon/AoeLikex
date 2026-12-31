"""A closed fist round the stick, solved: no finger goes through the wood, every finger lies on it.   python grip.py  -> grip.npz beside this file"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector, Quaternion
import pose, d_pose
FILE=os.environ.get('GRIP') or os.path.join(_h,'grip.npz'); LEN=d_pose.LEN; STICK=.0125
RF={2:(.0098,.0088,.0076),3:(.0100,.0088,.0076),4:(.0094,.0083,.0072),5:(.0084,.0073,.0064)}       # half thickness of the parts of the fingers
_z={}
def _load():
    if not _z: _z.update(np.load(FILE))
    return _z
def fist(P,S,g,s,n,el,lo=0.):
    """right or left hand closed round the point g of the stick that points along s; n: way the palm looks; el: towards where the elbow points. Gives the wrist's place and the way of the hand"""
    z=_load(); sg=1 if S=='L' else -1; g,s=Vector(g),Vector(s).normalized(); n=Vector(n); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,-sg*float(z['th']))); ax=d.cross(n)*sg       # ax: across the palm, from the little finger to the first
    if ax.dot(s)<0: ax=-ax
    o=z['g']; w=g-d*float(o[0])-n*float(o[1])-ax*float(o[2]); miss=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,el); P.hand(S,d,n)
    aim=Vector(w)
    for _ in range(6):      # turning the forearm pushes the wrist off its place (it was 23 mm): aim again until the hand is where the wood is
        off=P.head('wrist.'+S)-w; miss=off.length
        if miss<.0004: break
        aim=aim-off; P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,aim,el); P.hand(S,d,n)
    for f in (2,3,4,5): P.curl(S,f,z['c%d'%f]*(1-lo*{2:0.,3:.02,4:.05,5:.09}[f]),float(z['s%d'%f])*(1 if S=='R' else -1) if 's%d'%f in z else 0)      # lo: how loose the last fingers are
    k=lambda i: P.head(f'finger1-{i}.{S}')
    if 't' in z:      # the thumb goes round the wood and closes over the first finger (thumb_solve.py)
        M=np.array([d,n,ax]); dt=float(np.linalg.det(M)); W=lambda q: Vector(M.T@np.asarray(q,float)*dt); r=W(z['t']); q1=Quaternion(r.normalized(),r.length); P.rot('finger1-1.'+S,q1); a=W(z['ta']); a.rotate(q1)
        for i,bd in ((2,z['tb'][0]),(3,z['tb'][1])): P.rot('finger1-%d.%s'%(i,S),Quaternion(a.normalized(),float(bd)))
        return w,d,n,miss
    # the thumb lies along the wood towards the stick's head, on the side facing the fingertips; never through between the fingers
    x=s.cross(n)*(1 if S=='R' else -1); at=lambda a,b,c: g+s*a+n*b+x*c
    P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,at(.062,.010,.022),at(.045,0,.16)); v=P.tail('finger1-3.'+S)-k(3); P.rot('finger1-3.'+S,v.rotation_difference(s*.92+n*.20-x*.30)); return w,d,n,miss
def take(arm,C):
    P=pose.Poser(arm); X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
    for b in P.p: b.matrix_basis.identity()
    P.move('root',C.get('sway',(0,0,0)))
    for b,k in (('spine05',.12),('spine04',.2),('spine03',.24),('spine02',.24),('spine01',.2)): P.axis(b,X,C['lean']*k); P.axis(b,Z,C['look']*.12)
    turn=C.get('turn',0.); [P.axis(b,Z,turn*k) for b,k in (('spine04',.2),('spine03',.3),('spine02',.3),('spine01',.2))]
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,C['nod']*k); P.axis(b,Z,(C['look']-turn*.75)*k); P.axis(b,Y,C.get('tilt',0.)*k)
    G={}
    for S in 'LR':
        c=C[S]; sg=1 if S=='L' else -1; s=Vector(c['dir']).normalized(); tip=Vector(c['tip']); r=c.get('raise',0.)      # the shoulder goes with the arm: collar bone and shoulder blade
        P.axis('clavicle.'+S,Y,-(24*r-5)*sg if 'raise' in c else -22*max(0,tip.z-1.45)*sg); P.axis('shoulder01.'+S,Y,-(15*r)*sg)
        if 'raise' in c: P.axis('clavicle.'+S,Z,-(9*(1-r))*sg)
        g=tip-s*LEN; C.setdefault('miss',{})[S]=fist(P,S,g,s,c['palm'],c['elbow'],c.get('loose',0.))[3]; G[S]=(g,s,tip)
    pose.up(); return P,G
def solve():
    import mh, men, body, common
    common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); b,L=body.make(v,common.plain('c',(.4,.3,.2))); arm,W=body.armature(v); P=pose.Poser(arm); S='R'; k=lambda q: np.array(P.head(q+'.R')); w=k('wrist'); d=(k('finger3-1')+k('finger4-1'))/2-w; d/=np.linalg.norm(d); ac=k('finger2-1')-k('finger5-1'); n=-np.cross(d,ac); n/=np.linalg.norm(n); cx=np.cross(d,n); x=cx if cx@ac>0 else -cx; F=lambda p: np.array([(p-w)@d,(p-w)@n,(p-w)@x])
    J={f:np.array([F(k(f'finger{f}-{i}')) for i in (1,2,3)]+[F(np.array(P.tail(f'finger{f}-3.R')))]) for f in (1,2,3,4,5)}; print({f:J[f].round(3).tolist() for f in J})
    def fk(f,a):
        q=[J[f][0]]; t=0
        for i in range(3): t+=math.radians(a[i]); u=J[f][i+1]-J[f][i]; c,s_=math.cos(t),math.sin(t); q.append(q[-1]+np.array([u[0]*c-u[1]*s_,u[0]*s_+u[1]*c,u[2]]))
        return np.array(q)
    A=np.array([(a,b,c) for a in range(20,96,5) for b in range(30,111,5) for c in range(5,66,6)],float); PT={}; T0=[np.linspace(.15,1,7),np.linspace(0,1,7),np.linspace(0,1,7)]
    for f in (2,3,4,5): q=np.array([fk(f,a) for a in A]); PT[f]=np.stack([q[:,j,None]+(q[:,j+1]-q[:,j])[:,None]*T0[j][None,:,None] for j in range(3)],1)      # every bend of every finger
    def cost(p,full=False):
        """for this place of the stick: the best bend of each finger; into the wood is dear, away from it is cheap"""
        g=p[:3]; s=np.array([math.cos(p[3]),0,math.sin(p[3])]); tot=0; out=[]
        for i,f in enumerate((2,3,4,5)):
            D=np.linalg.norm(np.cross(PT[f]-g,s),axis=-1)-STICK-np.array(RF[f])[None,:,None]; c=(4000*np.minimum(D,0)**2).sum((1,2))+(np.array([12,40,45])*np.maximum(D.min(2),0)**2).sum(1)*4+2.5e-6*((A-np.array([50,52,40]))**2).sum(1); j=c.argmin(); tot+=c[j]; out.append((A[j],D[j].min(1)*1000))
        K=np.array([J[f][0]*[[x],[1],[1]] for f in (2,3,4,5) for x in (.6,.8,1.)]).reshape(-1,3) if False else np.vstack([J[f][0]*np.array([[.6],[.8],[1.]])*[1,1,1] for f in (2,3,4,5)]); D=np.linalg.norm(np.cross(K-g,s),axis=1)-STICK-.0125; tot+=4000*(np.minimum(D,0)**2).sum()+300*max(0,D.min())**2+.4*(p[3]-1.1)**2*.05
        return (tot,out,D.min()*1000) if full else tot
    from scipy.optimize import differential_evolution
    q=differential_evolution(cost,[(.06,.13),(.015,.055),(-.03,.03),(float(os.environ.get('TH0',1.08)),float(os.environ.get('TH1',1.24)))],maxiter=int(os.environ.get('ITER',22)),popsize=8,seed=1,polish=False); p0=q.x; tot,out,palm=cost(p0,True); p=np.r_[p0,np.concatenate([o[0] for o in out])]; print('cost',tot,'g',p0[:3].round(4),'angle',round(math.degrees(p0[3])),'palm free',round(palm,1)); [print(f,o[0],o[1].round(1),'mm free') for f,o in zip((2,3,4,5),out)]
    np.savez(FILE,g=p[:3],th=p[3],thumb=np.array([.040,.021,.010,.35]),**{'c%d'%f:p[4+3*i:7+3*i] for i,f in enumerate((2,3,4,5))})
if __name__=='__main__': solve()
