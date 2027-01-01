"""Poses the standard MakeHuman bones by saying where hands, feet and eyes go (own small IK, no constraints)."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
def up(): bpy.context.view_layer.update()
class Poser:
    def __init__(s,arm): s.a=arm; s.p=arm.pose.bones; [setattr(b,'rotation_mode','QUATERNION') for b in s.p]
    def head(s,b): up(); return s.p[b].head.copy()
    def tail(s,b): up(); return s.p[b].tail.copy()
    def rot(s,b,q):
        """turn a bone (with all that hangs on it) about its head by the rotation q given in world axes"""
        up(); pb=s.p[b]; h=pb.head.copy(); pb.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@pb.matrix; up()
    def axis(s,b,ax,deg): s.rot(b,Quaternion(Vector(ax).normalized(),math.radians(deg)))
    def move(s,b,d): up(); s.p[b].matrix=Matrix.Translation(Vector(d))@s.p[b].matrix; up()
    def limb(s,b1,b2,end,target,pole):
        """b1 (upper) and b2 (lower): bend so that the head of 'end' reaches target, the joint pointing to 'pole'"""
        t=Vector(target); a=s.head(b1); m=s.head(b2); e=s.head(end); l1=(m-a).length; l2=(e-m).length
        d=t-a; D=min(d.length,(l1+l2)*.998); u=d.normalized(); pl=Vector(pole)-a; pl=(pl-u*pl.dot(u)).normalized()
        c=(l1*l1+D*D-l2*l2)/(2*l1*D); c=max(-1,min(1,c)); k=a+u*(l1*c)+pl*(l1*math.sqrt(1-c*c))
        s.rot(b1,(m-a).rotation_difference(k-a)); m=s.head(b2); e=s.head(end)
        s.rot(b2,(e-m).rotation_difference(t-m)); return (s.head(end)-t).length
    def twist(s,b,axis_to,deg): s.axis(b,axis_to,deg)
    def orient(s,b,frm_dir,frm_n,to_dir,to_n):
        def fr(d,n): d=Vector(d).normalized(); n=Vector(n); n=(n-d*n.dot(d)).normalized(); return Matrix((d,n,d.cross(n))).transposed()
        q=(fr(to_dir,to_n)@fr(frm_dir,frm_n).inverted()).to_quaternion(); s.rot(b,q); return q
    def hand(s,S,to_dir,to_n,twist=(.35,.65)):
        """S='L'/'R'. to_dir: wrist to knuckles; to_n: out of the palm. The turning is shared by the forearm."""
        k=lambda n: n+'.'+S
        def cur():
            w=s.head(k('wrist')); kn=(s.head(k('finger3-1'))+s.head(k('finger4-1')))/2; d=kn-w
            ac=s.head(k('finger2-1'))-s.head(k('finger5-1')); n=d.cross(ac)*(-1 if S=='R' else 1)
            return d,n
        fa=(s.head(k('wrist'))-s.head(k('lowerarm01'))).normalized(); d,n=cur()
        # wanted twist about the forearm
        q=(d.normalized()).rotation_difference(Vector(to_dir).normalized()); n2=q@n; ta=Vector(to_dir).normalized()
        n2=(n2-ta*n2.dot(ta)); tn=Vector(to_n); tn=tn-ta*tn.dot(ta); ang=math.degrees(n2.angle(tn))*(1 if n2.cross(tn).dot(ta)>0 else -1)
        for b,f in zip(('lowerarm01','lowerarm02'),twist): s.axis(k(b),fa,ang*f)
        d,n=cur(); s.orient(k('wrist'),d,n,to_dir,to_n); d,n=cur(); return ang,n.normalized(),d.normalized()
    def curl(s,S,f,a,spread=0):
        """finger f (2..5) bent by the three angles a; about the axis across the palm"""
        k=lambda n: n+'.'+S
        w=s.head(k('wrist')); kn=(s.head(k('finger3-1'))+s.head(k('finger4-1')))/2; d=(kn-w).normalized(); ac=(s.head(k('finger2-1'))-s.head(k('finger5-1')))
        n=(d.cross(ac)*(-1 if S=='R' else 1)).normalized(); ax=d.cross(n)
        if spread: s.axis(k(f'finger{f}-1'),n,spread)
        for i,x in enumerate(a): s.axis(k(f'finger{f}-{i+1}'),ax,x)
def key(arm,f):
    for b in arm.pose.bones:
        b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f)
def aim(arm,cfg):
    """The matchlockman's aim. Gun line along -Y. Returns the frame of the gun: a point below the eye and its direction."""
    P=Poser(arm); X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
    yaw=cfg.get('yaw',-48)
    lf=P.head('foot.L'); rf=P.head('foot.R')
    P.move('root',(0,0,-.035)); P.axis('root',Z,yaw)
    # leaning a little into the gun
    fw=Vector((0,-1,0))
    for b,k in (('spine05',2),('spine04',3),('spine03',3),('spine02',2),('spine01',2)): P.axis(b,X,k)
    for b,k in (('spine03',5),('spine02',6),('spine01',5)): P.axis(b,Z,k)
    # feet: the left one forward
    L=Vector((.05,-.30,lf.z)); R=Vector((-.10,.26,rf.z))
    P.limb('upperleg01.L','lowerleg01.L','foot.L',L,(-.05,-2,.5)); P.limb('upperleg01.R','lowerleg01.R','foot.R',R,(-1.6,-1.2,.5))
    # keep the soles flat, toes out
    for S,b,y in (('L',L,-22),('R',R,-68)):
        f=P.head('toe3-1.'+S)-P.head('foot.'+S); want=Vector((0,-1,0)); want.rotate(Quaternion(Z,math.radians(y)))
        n=(Vector(P.p['foot.'+S].bone.head_local)-Vector(P.p['toe3-1.'+S].bone.head_local)).z
        ln=f.length; want=want*math.sqrt(max(.0001,ln*ln-n*n))+Vector((0,0,-n)); P.rot('foot.'+S,f.rotation_difference(want))
        f=P.head('toe3-1.'+S)-P.head('foot.'+S); side=P.head('toe1-1.'+S)-P.head('toe5-1.'+S); ax=f.normalized(); s2=side-ax*side.dot(ax); h=Vector((0,0,1)); 
        flat=ax.cross(h); flat=flat if flat.dot(s2)>0 else -flat; P.rot('foot.'+S,s2.rotation_difference(flat))
    # head: face back towards the target, cheek to the stock
    for b,k in (('neck01',10),('neck02',10),('head',10)): P.axis(b,Z,k-0)
    for b,k in (('neck01',13),('neck02',13),('neck03',10),('head',-13)): P.axis(b,X,k)
    for b,k in (('neck02',cfg.get('tilt',12)*.4),('head',cfg.get('tilt',12)*.6)): P.axis(b,Y,-k)
    f=P.p['head'].matrix.to_3x3()@P.p['head'].bone.matrix_local.to_3x3().inverted()@Vector((0,-1,0)); 
    yawleft=math.degrees(math.atan2(f.x,-f.y)); P.axis('head',Z,-yawleft*cfg.get('face',.92)); 
    f=P.p['head'].matrix.to_3x3()@P.p['head'].bone.matrix_local.to_3x3().inverted()@Vector((0,-1,0)); el=math.degrees(math.asin(f.normalized().z)); P.axis('head',Vector((0,0,1)).cross(f),el-cfg.get('pitch',-13)); print('head pitch was',round(el,1))
    return P
def follow(arm,bone,p):
    """where a point of the unposed body goes with a bone"""
    up(); b=arm.pose.bones[bone]; return b.matrix@b.bone.matrix_local.inverted()@Vector(p)
def hold(P,arm,L):
    """gun to the shoulder, hands to the gun"""
    e=follow(arm,'head',L['reye']); sh=P.head('upperarm01.R')
    P.axis('clavicle.R',(0,1,0),14); P.axis('clavicle.R',(0,0,1),14); sh=P.head('upperarm01.R')
    G=dict(x=e.x+.004,z=e.z-.058,yb=sh.y-.015)           # butt at the shoulder
    x,z=G['x'],G['z']; yb=G['yb']
    G.update(y0=yb,z0=z,y1=yb-1.72,z1=z)
    # right hand: on the wrist of the stock just behind the lock, from the right and below
    P.axis('clavicle.L',(0,0,1),-8)
    wy=yb-.315
    P.limb('upperarm01.R','lowerarm01.R','wrist.R',(x-.058,wy+.050,z-.046),(x-1.0,wy+.35,z-.62))
    P.hand('R',(.42,-.70,.02),(.78,.28,.42))
    for f,a in ((2,(38,48,28)),(3,(58,62,36)),(4,(66,66,38)),(5,(70,64,38))): P.curl('R',f,a)
    # thumb over the top
    P.axis('finger1-1.R',(0,1,0),18); P.axis('finger1-2.R',(0,1,0),22); P.axis('finger1-3.R',(0,1,0),20)
    # left hand: under the fore-end
    ly=yb-.72
    P.limb('upperarm01.L','lowerarm01.L','wrist.L',(x+.046,ly+.060,z-.062),(x+.35,ly+.25,z-1.2))
    P.hand('L',(-.50,-.82,.06),(-.05,-.05,1))
    for f,a in ((2,(30,45,30)),(3,(38,50,32)),(4,(44,52,32)),(5,(48,50,30))): P.curl('L',f,a)
    P.axis('finger1-1.L',(0,1,0),-14); P.axis('finger1-2.L',(0,1,0),-14)
    print('shoulder',tuple(P.head('upperarm01.R')),'gun z',z); return G
