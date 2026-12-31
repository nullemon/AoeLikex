"""The drummer's stance: where the sticks are says everything; hands and arms follow.   python d_pose.py  -> clay pictures"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector, Quaternion
import pose
DR=dict(x=.355,y=-.60,z=.93,r=.33,n=Vector((0,.16,1)).normalized())     # the two drums: middle of the skin, half width, way it looks
LEN=.40                                                                 # stick from the fist to its head
def skinpt(S,u=0,v=0): s=1 if S=='L' else -1; n=DR['n']; e2=Vector((1,0,0)); e1=n.cross(e2); return Vector((s*DR['x'],DR['y'],DR['z']))+e2*u+e1*v
# tip: where the head of the stick is; dir: from the fist to the head; palm: way the palm looks; elbow: towards where the elbow points
HIT=dict(R=dict(tip=skinpt('R',.05,.06),dir=(.16,-.93,-.30),palm=(.12,-.25,-1),elbow=(-1.1,.30,.7)),L=dict(tip=skinpt('L',-.05,.06),dir=(-.16,-.93,-.30),palm=(-.12,-.25,-1),elbow=(1.1,.30,.7)),lean=11,nod=16,look=0)
UP=dict(R=dict(tip=(-.30,.12,2.06),dir=(.30,.62,.72),palm=(.25,-1,.25),elbow=(-1.3,-.4,.9)),L=dict(tip=(.30,.12,2.06),dir=(-.30,.62,.72),palm=(-.25,-1,.25),elbow=(1.3,-.4,.9)),lean=-3,nod=-2,look=0)
WAIT=dict(R=dict(tip=skinpt('R',.05,.06)+Vector((0,.02,.20)),dir=(.18,-.95,.10),palm=(.12,-.1,-1),elbow=(-1.0,.35,.7)),L=dict(tip=skinpt('L',-.05,.06)+Vector((0,.02,.20)),dir=(-.18,-.95,.10),palm=(-.12,-.1,-1),elbow=(1.0,.35,.7)),lean=7,nod=12,look=0)
def mix(A,B,t,right=None):
    """between two stances; right: the right arm may be at another moment than the left"""
    out={k:A[k]*(1-t)+B[k]*t for k in ('lean','nod','look')}
    for S in 'LR':
        q=t if S=='L' or right is None else right; out[S]={k:Vector(A[S][k])*(1-q)+Vector(B[S][k])*q for k in A[S]}
    return out
def take(arm,C):
    P=pose.Poser(arm); X,Z=(1,0,0),(0,0,1)
    for b in P.p: b.matrix_basis.identity()
    for b,k in (('spine05',.12),('spine04',.2),('spine03',.24),('spine02',.24),('spine01',.2)): P.axis(b,X,C['lean']*k); P.axis(b,Z,C['look']*.12)
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,C['nod']*k); P.axis(b,Z,C['look']*k)
    G={}
    for S in 'LR':
        c=C[S]; sg=1 if S=='L' else -1; s=Vector(c['dir']).normalized(); n=Vector(c['palm']); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,math.radians(-52*sg))); tip=Vector(c['tip'])
        for f,a in ((2,(58,84,48)),(3,(60,80,44)),(4,(66,82,44)),(5,(70,82,42))): P.curl(S,f,a)
        lift=max(0,tip.z-1.45); P.axis('clavicle.'+S,(0,1,0),-22*lift*sg)
        w=tip-s*LEN-d*.085
        for i in range(4):
            P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,c['elbow']); P.hand(S,d,n)
            k=lambda q:P.head(q+'.'+S); kn=sum((k(f'finger{f}-1') for f in (2,3,4,5)),Vector())/4; mid=sum((k(f'finger{f}-2') for f in (2,3,4,5)),Vector())/4; g=kn*.45+mid*.55+n*.012-d*.014; w+=(tip-s*LEN)-g
        # the thumb closes round the stick from the other side
        t3=g+s*.046+n*.021-d*.010; P.limb('finger1-1.'+S,'finger1-2.'+S,'finger1-3.'+S,t3,g+s*.16-d*.06); a=P.tail('finger1-3.'+S)-P.head('finger1-3.'+S); P.rot('finger1-3.'+S,a.rotation_difference((g+s*.040+n*.019+d*.022)-P.head('finger1-3.'+S)))
        G[S]=(g,s,tip)
    pose.up(); return P,G
if __name__=='__main__':
    import mh, body, men, common
    common.reset(); v=mh.shape(**men.MEN['drummer']['shape']); m=common.plain('clay',(.45,.3,.22)); m2=common.plain('st',(.2,.09,.04)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W); common.testlight(); print('height',v[:13380,2].max())
    wd=common.plain('dr',(.35,.17,.08)); 
    for s in (1,-1): bpy.ops.mesh.primitive_cylinder_add(radius=DR['r'],depth=.4,location=Vector((s*DR['x'],DR['y'],DR['z']))-DR['n']*.2,vertices=64); o=bpy.context.object; o.rotation_euler=DR['n'].to_track_quat('Z','Y').to_euler(); o.data.materials.append(wd)
    names=[]
    for nme,C in (('hit',HIT),('up',UP),('wait',WAIT)):
        P,G=take(arm,C); st=[]
        for S in 'LR': g,s,t=G[S]; print(nme,S,'miss',round((g+s*LEN-t).length*1000,1),'mm'); st.append(common.stick(g-s*.09,g+s*LEN,.011,m2))
        views={'a':((-1.3,-2.6,1.75),(0,-.2,1.35),42,(520,560)),'h':(tuple(G['R'][0]+Vector((-.25,-.55,.22))),tuple(G['R'][0]),50,(420,560))}
        for k,(l,a,ln,r) in views.items(): common.shot(f'd_{nme}_{k}.png',l,a,ln,r,spp=8); names.append(f'd_{nme}_{k}.png')
        for o in st: bpy.data.objects.remove(o)
    common.sheet(names,'d_pose.png')
