"""Her stance: weight even, body a little turned, the talwar upright in the right hand, the left hand on the scabbard."""
import math, numpy as np
from mathutils import Vector, Quaternion
import pose
def stand(arm,C,L):
    P=pose.Poser(arm); X,Y,Z=(1,0,0),(0,1,0),(0,0,1); c=C.get('pose',{}); yaw=c.get('yaw',-26)
    P.axis('root',Z,yaw); q=Quaternion(Z,math.radians(yaw)); f=q@Vector((0,-1,0)); r=q@Vector((-1,0,0))
    for b,k in (('spine03',-2),('spine02',-2),('spine01',-1)): P.axis(b,r,k*-1)
    # shoulders down and back, chest open
    P.axis('clavicle.R',f,-3); P.axis('clavicle.L',f,3)
    sR=P.head('upperarm01.R'); sL=P.head('upperarm01.L'); at=lambda o,a,b,z: tuple(o+r*a+f*b+Vector((0,0,z)))
    a,b,z=c.get('sword',(.120,.235,-.135)); w=at(sR,a,b,z); print('reach R',P.limb('upperarm01.R','lowerarm01.R','wrist.R',w,at(sR,.55,-.5,-1.1)))
    d=c.get('hdir',(-.15,.90,.30)); hd=r*d[0]+f*d[1]+Vector((0,0,d[2])); pn=-r*.97+f*-.22
    P.hand('R',tuple(hd),tuple(pn))
    for k,x in ((2,(58,72,38)),(3,(64,76,40)),(4,(68,78,42)),(5,(72,74,42))): P.curl('R',k,x)
    P.axis('finger1-1.R',(0,0,1),-14); P.axis('finger1-1.R',tuple(r),-12); P.axis('finger1-2.R',tuple(f*.4-r*-.2+Vector((0,0,.6))),26); P.axis('finger1-3.R',tuple(f*.4+Vector((0,0,.8))),22)
    a,b,z=c.get('left',(-.085,.12,-.425)); w=at(sL,a,b,z); print('reach L',P.limb('upperarm01.L','lowerarm01.L','wrist.L',w,at(sL,-.75,-.75,-.5)))
    P.hand('L',tuple(r*.50+f*.62+Vector((0,0,-.42))),tuple(r*.55-f*.62-Vector((0,0,.25))))
    for k,x in ((2,(28,34,20)),(3,(33,38,24)),(4,(38,40,26)),(5,(42,42,26))): P.curl('L',k,x)
    # head: turned back from the body towards what comes, chin level
    hy=c.get('face',-11); el=c.get('pitch',-5)
    for b_,k in (('neck01',.25),('neck02',.25),('head',.25)): P.axis(b_,Z,(hy-yaw)*k)
    def fw(): return (P.p['head'].matrix.to_3x3()@P.p['head'].bone.matrix_local.to_3x3().inverted()@Vector((0,-1,0))).normalized()
    g=fw(); P.axis('head',Z,hy-math.degrees(math.atan2(g.x,-g.y))); g=fw(); P.axis('head',Vector((0,0,1)).cross(g),math.degrees(math.asin(g.z))-el); g=fw(); P.axis('head',g,c.get('tilt',2)); print('face',[round(x,3) for x in fw()])
    pose.up(); return P,dict(f=list(f),r=list(r))
def grip(arm,S):
    """middle of the closed hand and the axis of what it holds (towards the thumb)"""
    h=lambda b: np.array(arm.pose.bones[f'{b}.{S}'].head); t=lambda b: np.array(arm.pose.bones[f'{b}.{S}'].tail)
    c=np.mean([(h(f'finger{i}-1')+t(f'finger{i}-1')+t(f'finger{i}-2')+t(f'finger{i}-3'))/4 for i in (2,3,4,5)],0); ax=h('finger2-2')-h('finger5-2'); ax=ax/np.linalg.norm(ax); return c,ax
