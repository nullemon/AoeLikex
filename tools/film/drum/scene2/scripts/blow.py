"""Scene 2 of "The Drum": the gunman stands at rest, the gun upright at his left side, and blows on his burning match.   python blow.py -> clay pictures"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
from mathutils import Vector, Quaternion, Matrix
import pose
GUN=dict(foot=(.285,-.235,.010),top=(.215,-.215,1.725),s=1.235)      # butt on the ground, muzzle beside his face; the left hand holds it s metres up
def grip(P,S,s,n,g0,elbow,bend,cl=0):
    """hand S closes round a rod through g0 with direction s; n: the way the palm looks"""
    sg=1 if S=='L' else -1; s=Vector(s).normalized(); n=Vector(n); n=(n-s*n.dot(s)).normalized(); d=s.copy(); d.rotate(Quaternion(n,math.radians(-68*sg))); g0=Vector(g0)
    for f,a in bend: P.curl(S,f,a)
    if cl: P.axis('clavicle.'+S,(0,1,0),cl)
    w=g0-d*.085-n*.03; k=lambda q:P.head(q+'.'+S)
    for i in range(6):
        e=P.limb('upperarm01.'+S,'lowerarm01.'+S,'wrist.'+S,w,elbow); P.hand(S,d,n); kn=sum((k(f'finger{f}-1') for f in (2,3,4,5)),Vector())/4; mid=sum((k(f'finger{f}-2') for f in (2,3,4,5)),Vector())/4; g=kn*.5+mid*.5+n*.027-d*.012; w+=g0-g
    print(S,'reach',round(e*1000,1),'mm grip',round((g-g0).length*1000,1),'mm'); return d,n,s
def take(arm,L,C={}):
    P=pose.Poser(arm); X,Y,Z=(1,0,0),(0,1,0),(0,0,1); c={**dict(nod=13,turn=-7,tilt=3,lean=4,off=.085),**C}
    for b,k in (('spine05',.1),('spine04',.2),('spine03',.25),('spine02',.25),('spine01',.2)): P.axis(b,X,c['lean']*k)
    for b,k in (('neck01',.25),('neck02',.25),('head',.5)): P.axis(b,X,c['nod']*k); P.axis(b,Z,c['turn']*k); P.axis(b,Y,c['tilt']*k)
    a,b=Vector(GUN['foot']),Vector(GUN['top']); u=(b-a).normalized(); p=a+u*GUN['s']
    grip(P,'L',u,(-1,-.10,0),p+Vector((0,0,-.004)),(1.2,.45,.75),[(2,(52,56,30)),(3,(56,58,32)),(4,(60,58,32)),(5,(62,58,32))])
    t=P.head('finger1-2.L'); P.limb('finger1-1.L','finger1-2.L','finger1-3.L',p+u*.040+Vector((-.012,.024,0)),p+u*.05+Vector((.1,.12,0)))
    # the match: its glowing end a hand's breadth before the lips
    lip=pose.follow(arm,'head',L['lip']); hd=arm.pose.bones['head']; f=(hd.matrix.to_3x3()@hd.bone.matrix_local.to_3x3().inverted()@Vector((0,-1,0))).normalized(); ember=lip+f*c['off']+Vector((.004,0,-.004)); axis=Vector((.80,.10,.42)).normalized(); pinch=ember-axis*.036      # the cord from between his fingers to the glow
    S='R'; k=lambda q:P.head(q+'.R'); n=Vector((.50,.66,.10)); d=Vector((.52,-.22,.82)).normalized()
    for f_,a_ in ((2,(48,46,22)),(3,(58,58,30)),(4,(68,66,36)),(5,(74,70,38))): P.curl('R',f_,a_)
    w=pinch-d*.13
    for i in range(7):
        e=P.limb('upperarm01.R','lowerarm01.R','wrist.R',w,(-1.25,-.30,.25)); P.hand('R',d,n); tip=P.tail('finger2-3.R')*.8+P.head('finger2-3.R')*.2; dd=(tip-k('finger2-3')).normalized(); w+=pinch-(tip+Vector(n).normalized()*.010)
    # the thumb meets the first finger; the cord lies between
    tt=pinch+Vector(n).normalized()*.011; l=(P.tail('finger1-3.R')-k('finger1-3')).length; back=(k('finger1-1')-tt).normalized(); j3=tt+(back+Vector((0,0,-.25))).normalized()*l
    m=P.limb('finger1-1.R','finger1-2.R','finger1-3.R',j3,j3+Vector((.02,.16,-.03))); q=P.tail('finger1-3.R')-k('finger1-3'); P.rot('finger1-3.R',q.rotation_difference(tt-k('finger1-3'))); pose.up()
    print('match reach',round(e*1000,1),'thumb',round((P.tail('finger1-3.R')-tt).length*1000,1),'mm','lip',tuple(round(x,3) for x in lip),'ember',tuple(round(x,3) for x in ember))
    e=(pose.follow(arm,'head',L['leye'])+pose.follow(arm,'head',L['reye']))/2
    return P,dict(ember=list(ember),pinch=list(pinch),lip=list(lip),axis=list(axis),eye=list(e),foot=list(a),top=list(b),face=list(f),knuckle=list(k('finger5-1')),wrist=list(k('wrist')),x=e.x,z=e.z,yb=0)
def em_(m,k=float(os.environ.get('EMBER',.075))):
    """the glow orange, not white"""
    n=m.node_tree; p=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED'); s=p.inputs['Emission Strength']; q=n.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; n.links.new(s.links[0].from_socket,q.inputs[0]); q.inputs[1].default_value=k; n.links.new(q.outputs[0],s); return m
def match(G):
    """the cord: from the glow through his fingers, under his hand and down in a long loose bow"""
    import gun
    e,p,ax=np.array(G['ember']),np.array(G['pinch']),np.array(G['axis']); kn=np.array(G['knuckle']); q=p-ax*.018
    path=[e-ax*.004,p,q,kn+[-.022,-.030,-.030],kn+[-.030,-.034,-.090],kn+[-.022,-.030,-.170],kn+[.004,-.022,-.250],kn+[.034,-.012,-.300],kn+[.060,-.004,-.262]]
    gun.rope('match',gun.spline(path,150),.0033,gun.cord()); a=np.linspace(0,1,14); r=np.interp(a,[0,.12,.5,.85,1],[.0010,.0030,.0040,.0038,.0033]); gun.tube('ember',(e+ax*.014)[None]-ax[None]*(a[:,None]*.022),r,em_(gun.ember()),18)
def place_gun(E):
    a,b=Vector(GUN['foot']),Vector(GUN['top']); E.rotation_mode='QUATERNION'; q=Vector((0,-1,0)).rotation_difference(b-a); E.rotation_quaternion=Quaternion((b-a).normalized(),math.radians(float(os.environ.get('GUNTURN',180))))@q; E.location=a
if __name__=='__main__':
    import mh, body, men, common, gun
    common.reset(); C=men.MEN['blower']; v=mh.shape(**C['shape']); m=common.plain('clay',(.45,.3,.22)); b,L=body.make(v,m); arm,W=body.armature(v); body.bind(b,arm,W); common.testlight(); P,G=take(arm,L,C.get('pose',{})); E=gun.build(); place_gun(E)
    common.stick(G['pinch'],G['ember'],.004,common.plain('g',(.9,.2,.02))); e=Vector(G['eye']); em=Vector(G['ember'])
    V=dict(a=(e+Vector((-.75,-2.7,-.05)),e+Vector((.02,0,-.42)),42,(520,640)),f=(e+Vector((.45,-1.35,-.02)),e+Vector((.02,-.05,-.10)),62,(760,640)),h=(em+Vector((-.15,-.62,.05)),em+Vector((-.03,.02,-.04)),62,(560,640)),s=(e+Vector((-1.5,-.35,.0)),e+Vector((0,-.05,-.12)),55,(520,640)))
    n=[]
    for q in (sys.argv[1:] or V): l,a_,ln,r=V[q]; common.shot('b_'+q+'.png',tuple(l),tuple(a_),ln,r,spp=10); n.append('b_'+q+'.png')
    common.sheet(n,'blow.png')
