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
def match(G,B,P,T):
    """the cord: from the glow between finger and thumb through the hollow of his fist, out below the little finger, then it hangs.  B: bones, P,T: his posed skin"""
    import gun
    from mathutils.bvhtree import BVHTree
    tr=BVHTree.FromPolygons(np.asarray(P).tolist(),np.asarray(T).tolist()); h=lambda k: np.array(B[k+'.R'][0]); t=lambda k: np.array(B[k+'.R'][1]); R=.0033
    def out(p):      # distance to the skin, below 0 inside
        q,n,_,d=tr.find_nearest(Vector(p)); return d if (Vector(p)-q).dot(n)>=0 else -d
    def free(p,r,g=9):      # the roomiest place near p
        a=np.linspace(-r,r,g); C=np.stack(np.meshgrid(a,a,a),-1).reshape(-1,3); C=C[np.linalg.norm(C,axis=1)<=r]; return p+max(C,key=lambda c: min(out(p+c),.007)-.12*np.linalg.norm(c))
    e,p,ax=np.array(G['ember']),np.array(G['pinch']),np.array(G['axis']); w=h('wrist'); hol=[]
    for f in (3,4,5): palm=h(f'finger{f}-1')*.55+w*.45; hol.append(free((palm+(h(f'finger{f}-2')+h(f'finger{f}-3')+t(f'finger{f}-3'))/3)/2,.016))
    # the way from room to room and out on the palm's side: the shortest one that keeps off the skin
    def frame(): x=h('finger5-1')-w; x=x/np.linalg.norm(x); z=np.cross(x,h('finger2-1')-w); z/=np.linalg.norm(z); return np.stack([x,np.cross(z,x),z],1)
    ref=os.environ.get('HERO_TMP','.')+'/cordway.npz'; F_=frame()
    if os.path.exists(ref) and not os.environ.get('CORDNEW'): return lay(G,np.load(ref),w,F_,e,p,ax,R,out)      # the same way in every picture
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
    st=.0025; nn=np.cross(h('finger5-1')-w,h('finger2-1')-w); nn/=np.linalg.norm(nn); nn*=np.sign(nn@((h('finger3-3')+h('finger4-3'))/2-(h('finger3-1')+h('finger4-1'))/2)); end=hol[2]+nn*.006+[.002,0,-.085]; pts=[p,*hol,end]; lo=np.min(pts,0)-.028; hi=np.max(pts,0)+.028; n=np.ceil((hi-lo)/st).astype(int); X_=np.stack(np.meshgrid(*[lo[k]+st*np.arange(n[k]) for k in range(3)],indexing='ij'),-1); D_=np.array([out(x) for x in X_.reshape(-1,3)]).reshape(n); I_=np.arange(D_.size).reshape(n); r_,c_,v_=[],[],[]
    pen=1+40*np.clip((R+.0022-D_)/.002,0,1)+4000*(D_<R*.75)
    for o_ in [(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1) if (a,b,c)>(0,0,0)]:
        A=tuple(slice(max(0,-q),n[k]-max(0,q)) for k,q in enumerate(o_)); Bq=tuple(slice(max(0,q),n[k]+min(0,q)) for k,q in enumerate(o_)); r_.append(I_[A].ravel()); c_.append(I_[Bq].ravel()); v_.append((np.linalg.norm(o_)*st*(pen[A]+pen[Bq])/2).ravel())
    W_=coo_matrix((np.concatenate(v_),(np.concatenate(r_),np.concatenate(c_))),shape=(D_.size,)*2).tocsr(); cell=lambda q: int(I_[tuple(np.clip(np.round((q-lo)/st).astype(int),0,n-1))]); way=[]
    for a_,b_ in zip(pts[:-1],pts[1:]):
        _,pr=dijkstra(W_,directed=False,indices=cell(a_),return_predecessors=True); k=cell(b_); q=[k]
        while k!=cell(a_): k=pr[k]; q.append(k)
        way+=q[::-1][1:]
    way=np.vstack([p[None],X_.reshape(-1,3)[way]]); ker=np.ones(5)/5
    for _ in range(9):
        for k in range(3): way[2:-2,k]=np.convolve(way[:,k],ker,'valid')
    i5=int(np.argmin(np.linalg.norm(way-hol[2],axis=1))); q5=way[max(2,i5-6):].copy()      # under the fist it bends slowly, no kink
    for _ in range(90):
        for k in range(3): q5[2:-2,k]=np.convolve(q5[:,k],ker,'valid')
    way=np.vstack([way[:max(2,i5-6)],q5])
    q=way[-1]; path=[e-ax*.004,*way[::3]]+[q+[x,y,z] for x,y,z in ((.002,0,-.03),(.004,-.001,-.09),(.002,0,-.17),(.006,.001,-.24),(.020,.002,-.28),(.032,.002,-.255))]
    c=gun.spline(path,260); dep=np.array([out(x) for x in c]); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; print('cuts at mm along the cord',[(int(1000*L_[k]),round(1000*dep[k],1)) for k in range(len(c)) if dep[k]<-.001],'pinch at',int(1000*np.linalg.norm(p-e))); print('rope inside the skin: %d of %d points, deepest %.1f mm'%((dep<-.001).sum(),len(c),-1000*min(0,dep.min())),'hollow room mm',[round(1000*out(x),1) for x in hol])
    i_h=int(np.argmin(np.linalg.norm(c-hol[2],axis=1))); i_p=int(np.argmin(np.linalg.norm(c-p,axis=1))); np.savez(ref,c=(c-w)@F_,i_h=i_h,w=w,F=F_); return lay(G,np.load(ref),w,F_,e,p,ax,R,out)
def lay(G,Z,w,F_,e,p,ax,R,out):
    """the cord on the way that was found once: inside and just under the fist it turns with the hand, further down it only hangs"""
    import gun
    q=Z['c']; i_h=int(Z['i_h']); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.clip((L_-L_[i_h]-.02)/.05,0,1)[:,None]; s=s*s*(3-2*s); k=int(np.searchsorted(L_,L_[i_h]+.045)); c=w+q@F_.T; hang=c[k]+(q-q[k])@Z['F'].T; c=c*(1-s)+hang*s; mc=gun.cord()
    dep=np.array([out(x) for x in c[max(0,i_h-3):]]); print('cord carried by the hand, hand turned',round(math.degrees(math.acos(min(1,(np.trace(F_.T@Z['F'])-1)/2))),2),'deg; seen part deepest in the skin mm',round(-1000*min(0,dep.min()),1),'top',np.round(c[i_h],4))
    for q_ in (gun.spline([(e+ax*.012)*.52+p*.48,(e+ax*.012)*.30+p*.70,p,p-ax*.007],40),c[max(0,i_h-3):]): gun.rope('match',q_,R,mc)      # what lies inside the fist is not seen and not built
    a=np.linspace(0,1,60); r=np.interp(a,[0,.05,.16,.45,.75,1],[.0008,.0020,.0028,.0032,.0034,.0033])*(1+.05*np.sin(a*41)+.035*np.sin(a*97+1)); tl=e+ax*.012; back=tl+(p-tl)*.52; q_=tl[None]*(1-a[:,None])**2+2*(a*(1-a))[:,None]*(e-ax*.006)[None]+back[None]*(a**2)[:,None]; o_=gun.tube('ember',q_,r,em_(gun.ember()),24); V_=np.array([v.co[:] for v in o_.data.vertices]); k_=np.argmin(((V_[:,None]-q_[None])**2).sum(-1),1); o_.data.attributes.new('along','FLOAT','POINT').data.foreach_set('value',(1-a[k_]).astype('f'))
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
