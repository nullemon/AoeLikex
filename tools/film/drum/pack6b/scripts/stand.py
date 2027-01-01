"""The young rider beside his horse, one hand flat on its cheek.   python stand.py -> clay picture (horse rough)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
from mathutils import Vector, Quaternion, Matrix
import pose, horse
HAND=dict(s=.135,f=-.088,y=.062,su=.19,sf=.27,c={2:-7.6,3:-1.6,4:-.4,5:-8.4},th=-20.)      # where the palm lies on the cheek and how the cheek slopes there
HORSE=dict(at=(-.630,-.120,1.740),yaw=9.)      # where the poll is; yaw: nose turned towards him (degrees)
def world(p): q=np.asarray(p,float); a=math.radians(HORSE['yaw']); R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); return q@R.T+np.array(HORSE['at'])
def take(arm,L,C={}):
    P=pose.Poser(arm); X,Y,Z=(1,0,0),(0,1,0),(0,0,1); c={**dict(nod=2,turn=14,tilt=-4,lean=1.5,twist=-7),**C}
    for b,k in (('spine05',.1),('spine04',.2),('spine03',.25),('spine02',.25),('spine01',.2)): P.axis(b,X,c['lean']*k); P.axis(b,Z,c['twist']*k)
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,c['nod']*k); P.axis(b,Z,c['turn']*k); P.axis(b,Y,c['tilt']*k)
    # right hand: flat on the horse's cheek, fingers up and forward along the bone
    tp=Vector(world(horse.hp(HAND['s'],HAND['f'],HAND['y']))); nl=-horse.X-HAND['su']*horse.U+HAND['sf']*horse.F; n=(Vector(world(nl))-Vector(world((0,0,0)))).normalized(); s=Vector(world(horse.U))-Vector(world((0,0,0))); d=(Vector((0,-.45,.80))+s*.15); d=(d-n*d.dot(n)).normalized()
    for f,a in ((2,(3,3,1)),(3,(2,3,1)),(4,(3,4,2)),(5,(5,6,3))): P.curl('R',f,(a[0]+HAND['c'].get(f,0),a[1],a[2]),{2:-2,3:0,4:1,5:3}[f])
    if HAND['th']: P.curl('R',1,(HAND['th'],0,0),0)
    w=tp-d*.09
    for i in range(6): e=P.limb('upperarm01.R','lowerarm01.R','wrist.R',w,(-.75,.30,.55)); P.hand('R',d,n); g=(P.head('finger3-1.R')+P.head('finger4-1.R'))/2*.8+P.head('wrist.R')*.2+n*.016; w+=tp-g
    # left arm hangs, a little bent, thumb in the sash
    t=Vector((.235,-.120,1.02)); P.limb('upperarm01.L','lowerarm01.L','wrist.L',t,(.75,.55,1.15)); P.hand('L',(-.55,-.45,-.60),(-.35,.85,-.2)); [P.curl('L',f,(34,40,22)) for f in (2,3,4,5)]
    pose.up(); at=lambda k: pose.follow(arm,'head',L[k]); e_=(at('leye')+at('reye'))/2; print('reach',round(e*1000,1),'hand',round((g-tp).length*1000,1),'mm eye',tuple(round(x,3) for x in e_))
    hd=arm.pose.bones['head']; f=(hd.matrix.to_3x3()@hd.bone.matrix_local.to_3x3().inverted()@Vector((0,-1,0))).normalized()
    return P,dict(eye=list(e_),face=list(f),x=e_.x,z=e_.z,yb=0,gaze=list(e_+Vector((1.30,-2.6,.06))))
if __name__=='__main__':
    import mh, body, men, common
    common.reset(); C=men.MEN['rider']; v=mh.shape(**C['shape']); m=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W); common.testlight(); P,G=take(arm,L,C.get('pose',{})); e=Vector(G['eye'])
    o=horse.mesh(.0055); o.data.materials.append(common.plain('h',(.16,.07,.035))); O=[o]+[horse.ear(s,o.data.materials[0]) for s in (1,-1)]
    for q in O: q.rotation_euler=(0,0,math.radians(HORSE['yaw'])); q.location=HORSE['at']
    V=dict(a=(e+Vector((.40,-1.75,.0)),e+Vector((-.24,0,-.13)),52,(1000,562)),s=(e+Vector((.9,-1.0,-.05)),e+Vector((-.30,-.05,-.17)),62,(620,562)))
    for k,(l,a,ln,r) in V.items(): common.shot('r_'+k+'.png',tuple(l),tuple(a),ln,r,spp=10)
    common.sheet(['r_a.png','r_s.png'],'stand.png')
