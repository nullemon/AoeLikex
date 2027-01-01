"""A true closed fist round a shaft of about 27 mm: the one the laptop solved for the drummer (figure/grip.py, fist2.py, thumb_solve.py there), kept here so that both branches close hands alike."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__))
import bpy, math, numpy as np
from mathutils import Vector, Quaternion
import pose
FILE=os.path.join(_h,'truefist.npz')
_z={}
def _load():
    if not _z: _z.update(np.load(FILE))
    return _z
CLOSED={2:(52,80,46),3:(60,84,46),4:(63,82,45),5:(62,76,42)}      # the riders of scene 5 have other hands than the drummer: closed all the way, so that no gap shows from a few metres
def fist(P,S,g,s,n,el,lo=0.,th=None,closed=True):
    """right or left hand closed round the point g of the stick that points along s; n: way the palm looks; el: towards where the elbow points. Gives the wrist's place and the way of the hand"""
    z=dict(_load()); z['th']=z['th'] if th is None else math.radians(th); z.update({'c%d'%f:np.array(c,float) for f,c in CLOSED.items()} if closed else {}); z['g']=np.array([.078,.027,.003]) if closed else z['g']; sg=1 if S=='L' else -1; g,s=Vector(g),Vector(s).normalized(); n=Vector(n); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,-sg*float(z['th']))); ax=d.cross(n)*sg       # ax: across the palm, from the little finger to the first
    if ax.dot(s)<0: ax=-ax
    o=z['g']; w=g-d*float(o[0])-n*float(o[1])-ax*float(o[2]); miss=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,el); P.hand(S,d,n)
    aim=Vector(w)
    for _ in range(6):      # turning the forearm pushes the wrist off its place (it was 23 mm): aim again until the hand is where the wood is
        off=P.head('wrist.'+S)-w; miss=off.length
        if miss<.0004: break
        aim=aim-off; P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,aim,el); P.hand(S,d,n)
    for f in (2,3,4,5): P.curl(S,f,z['c%d'%f]*(1-lo*{2:0.,3:.02,4:.05,5:.09}[f]),float(z['s%d'%f])*(1 if S=='R' else -1) if 's%d'%f in z else 0)      # lo: how loose the last fingers are
    k=lambda i: P.head(f'finger1-{i}.{S}')
    if closed:      # the thumb crosses before the shaft and lies on the first two fingers
        t3=g+n*.036+s*.012-d*.010; P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,t3,g+s*.10-d*.02+n*.03); v=P.tail('finger1-3.'+S)-k(3); P.rot('finger1-3.'+S,v.rotation_difference(d*.9-s*.42-n*.10)); return w,d,n,miss
    if 't' in z:      # the thumb goes round the wood and closes over the first finger (thumb_solve.py)
        M=np.array([d,n,ax]); dt=float(np.linalg.det(M)); W=lambda q: Vector(M.T@np.asarray(q,float)*dt); r=W(z['t']); q1=Quaternion(r.normalized(),r.length); P.rot('finger1-1.'+S,q1); a=W(z['ta']); a.rotate(q1)
        for i,bd in ((2,z['tb'][0]),(3,z['tb'][1])): P.rot('finger1-%d.%s'%(i,S),Quaternion(a.normalized(),float(bd)))
        return w,d,n,miss
    # the thumb lies along the wood towards the stick's head, on the side facing the fingertips; never through between the fingers
    x=s.cross(n)*(1 if S=='R' else -1); at=lambda a,b,c: g+s*a+n*b+x*c
    P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,at(.062,.010,.022),at(.045,0,.16)); v=P.tail('finger1-3.'+S)-k(3); P.rot('finger1-3.'+S,v.rotation_difference(s*.92+n*.20-x*.30)); return w,d,n,miss
