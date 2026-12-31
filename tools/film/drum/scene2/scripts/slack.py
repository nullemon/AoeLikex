"""stance 'slack': upright, arms hanging and a little away from the body, hands loose, one knee soft. For the far line of scene 6b: coming on, and lying."""
from mathutils import Vector
import pose
def take(arm,L,cfg):
    P=pose.Poser(arm); k=cfg.get('open',1.); lf,rf=P.head('foot.L'),P.head('foot.R'); P.move('root',(0,0,-.012)); P.limb('upperleg01.L','lowerleg01.L','foot.L',lf+Vector((.05*k,-.05,0)),(.4,-3,.5)); P.limb('upperleg01.R','lowerleg01.R','foot.R',rf+Vector((-.02,.10*k,.012)),(-.5,-3,.5))
    for S,s in (('L',1),('R',-1)):
        a=P.head('upperarm01.'+S); o=(.20 if s>0 else .27)*k; P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,a+Vector((s*o,-.06-.05*(s<0),-.47+.05*(s<0))),(s*1.4,1.6,a.z-.35)); P.hand(S,(s*.18,-.12,-.97),(-s*.85,.1,.0))
        for f,q in ((2,(16,24,14)),(3,(22,28,16)),(4,(26,30,18)),(5,(28,30,18))): P.curl(S,f,q)
    P.axis('neck01',(0,0,1),cfg.get('turn',14)); P.axis('head',(0,0,1),cfg.get('turn',14)); P.axis('head',(1,0,0),-6); pose.up(); e=pose.follow(arm,'head',L['reye']); sh=P.head('upperarm01.R'); G=dict(x=e.x+.004,z=e.z-.058,yb=sh.y-.015,y0=sh.y-.015,z0=e.z-.058,y1=sh.y-1.7,z1=e.z-.058); return P,G
