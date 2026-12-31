"""The drummer at his drums, scene 1 of "The Drum".   python drummer.py view width samples out.png [right left]     right, left: 0 = the stick lies on the skin, 1 = arm high
views: hero, face, hands, skin"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, json, math, time, numpy as np
from mathutils import Vector
import common, mh, men, skin, body, hair, fabric, gun, cloth, d_pose, drums
def build(C,pose_,gaze=(-.35,-3.,1.55),strands=1.,hit=None):
    v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**C['skin'])); arm,W=body.armature(v); body.bind(b,arm,W); P,G=d_pose.take(arm,pose_)
    dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('skin',m)); head=arm.pose.bones['head']; M=np.array(head.matrix@head.bone.matrix_local.inverted()); B={p.name:np.array(p.head) for p in arm.pose.bones}
    bpy.data.objects.remove(b); bpy.data.objects.remove(arm); b=q; D=hair.dense(b); s=b.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
    at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]; em=skin.eye_material(C.get('iris',(.050,.021,.009)))
    for k in 'lr': c=at(L[k+'eye']); skin.make_eye('eye_'+k,c,L[k+'eyeR'],np.array(gaze)-c,em)
    if strands:
        hair.face_hair(D,L,M,C['hair']); rng=np.random.default_rng(9); R=D[2]; J=lambda k: cloth.J(v,k); ch=J('spine-1'); x=np.abs(R[:,0]); z=R[:,2]; front=(D[1]*0+R)[:,1]<-.02      # grey hair on the chest, down to the belly, and on the forearms
        zc=J('l-shoulder')[2]; w=front*(np.exp(-((x-.045)/.055)**2-((z-(zc-.10))/.065)**2)+.55*np.exp(-(x/.018)**2)*(z<zc-.12)*(z>zc-.42)+.12*np.exp(-(x/.12)**2-((z-zc+.12)/.13)**2))*(x<.17)*(z>.9)
        r,n,q_=hair.sample(D,w,int(5200*strands),rng); comb=hair.norm(np.c_[-np.sign(q_[:,0])*.55,-.25+0*x[:len(q_)],-.75+.5*rng.random(len(q_))]); Q=hair.grow(r,n,comb,rng.uniform(.008,.026,len(q_)),rng,10,.45,.10,.9,clump=5,clumpk=.35); gr=rng.random(len(q_))<.8; g1,g2=hair.hairmat('chest_g',.14,.2,.38,.35),hair.hairmat('chest_d',.8,.4)
        hair.curves('chest_g',Q[gr],.000038,g1); hair.curves('chest_d',Q[~gr],.000040,g2)
        for S in 'lr':
            e,h=J(S+'-elbow'),J(S+'-hand'); u=(h-e)/np.linalg.norm(h-e); a=(R-e)@u; l=np.linalg.norm(h-e); ok=(a>0)&(a<l*.96)&(np.linalg.norm(R-e-a[:,None]*u,axis=1)<.07); w=ok*(.35+.65*(R[:,1]>(e+a[:,None]*u)[:,1])); e2,h2=B['lowerarm01.'+S.upper()],B['wrist.'+S.upper()]; u2=(h2-e2)/np.linalg.norm(h2-e2); r,n,q_=hair.sample(D,w,int(2100*strands),rng); comb=np.tile(u2,(len(r),1))+rng.normal(0,.25,(len(r),3)); Q=hair.grow(r,n,hair.norm(comb),rng.uniform(.006,.015,len(r)),rng,8,.22,.05,.3); hair.curves('arm_'+S,Q,.000030,g2 if S=='q' else g1)
    skin.sweat(D,L,M,C.get('sweat',260))
    tm=fabric.cotton('turban_cloth',C['turban_col'],pattern=fabric.border(col=(.50,.33,.12),hi=.16,edge=.016,wide=.010,one=True),dust=.14,trans=.14,sheen=.08,crease=.2); fabric.turban(D[2],L,M,C.get('turban',{}),tm)
    # waist: cloth wound about the hips, a sash over it
    pel=B['spine05']; zw=float(pel[2])+.03; X=D[0]; sec=X[(np.abs(X[:,2]-zw)<.02)&(np.abs(X[:,0])<.24)]; cx=sec[:,:2].mean(0); zs=X[(np.abs(X[:,0])<.25)&(X[:,2]>zw-.3)&(X[:,2]<zw+.2)]
    n=520; h=cloth.ring(cloth.hull(sec[:,:2]),n); c=h.mean(0); d=(h-c); d/=np.linalg.norm(d,axis=1)[:,None]; rng=np.random.default_rng(4); N1=fabric.Noise1(rng,9); ph=np.linspace(0,2*np.pi,n,endpoint=False); wh=fabric.cotton('dhoti',(.50,.44,.34),dust=.6); S=[]
    for t in np.linspace(0,1,50): a=.004+.030*t; S.append(np.c_[h+d*(.012+.10*t**.8+a*np.sin(ph*31+2.5*N1(ph)+t*1.5)*(.6+.4*N1(ph*2)))[:,None],np.full(n,zw+.03-t*.62)])
    P_=np.array(S).transpose(1,0,2); fabric.band_mesh('dhoti',P_,.62,wh); 
    fabric.sash(zs,zw+.01,cx,C.get('sash',{}),fabric.cotton('sash_cloth',(.36,.20,.045),pattern=fabric.border(col=(.28,.03,.02),hi=.14,edge=.016,wide=.016),dust=.3))
    # bangle on his right wrist
    br=gun.brass('bangle',True); w0,e0=B['wrist.R'],B['lowerarm02.R']; u=(e0-w0)/np.linalg.norm(e0-w0); p=w0+u*.045; near=X[np.abs((X-p)@u)<.006]; near=near[np.linalg.norm(near-p,axis=1)<.06]; ce=near.mean(0); ax=np.cross(u,[.1,.3,.9]); ax/=np.linalg.norm(ax); ay=np.cross(u,ax); q1=(near-ce)@np.c_[ax,ay]; rr=cloth.ring(cloth.hull(q1),90)*1.10; pts=ce+rr[:,:1]*ax+rr[:,1:]*ay; gun.tube('bangle',np.vstack([pts,pts[:1]]),.0042,br,16)
    wd=gun.wood(); le=gun.leather('griplea',(.09,.035,.018)); [drums.stick(G[S][0],G[S][1],d_pose.LEN,wd,le) for S in 'LR']
    ms=(drums.copper(),drums.hide(d_pose.DR['r']),gun.cord('drcord',(.44,.34,.22)),le); rot=d_pose.DR['n'].to_track_quat('Z','Y')
    for i,S in enumerate('LR'): e=drums.drum('drum'+S,d_pose.DR['r'],ms,i+3,dent=.010 if hit==S else 0.); e.location=d_pose.skinpt(S)-d_pose.DR['n']*(d_pose.DR['r']*0); e.rotation_mode='QUATERNION'; e.rotation_quaternion=rot
    return dict(M=M,B=B,G=G,eye=(at(L['leye'])+at(L['reye']))/2)
def dustcloud(c,n,rng,r=.30,up=.34):
    """what lay on the skin is thrown up by the blow: specks, dense and low at the edge of the ring, thin above"""
    a=rng.uniform(0,2*np.pi,n); q=np.abs(rng.normal(0,.45,n))**.8*r; z=rng.exponential(.28,n)*up*(1.1-.5*q/r); P=np.c_[np.cos(a)*q,np.sin(a)*q,z+.004]+np.array(c); s=rng.lognormal(math.log(.00042),.45,n); o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); V=(P[:,None]+s[:,None,None]*o[None]).reshape(-1,3); F=(np.arange(n)[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('dust'); me.from_pydata(V.tolist(),[],F.tolist()); m=common.plain('dust',(.75,.62,.45),1); me.materials.append(m); o=common.link(bpy.data.objects.new('dust',me)); o.visible_shadow=False
def light(e):
    """one oil lamp to his right, near; the grey before dawn behind him; everything else dark"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('night'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.014,.024,1)
    a=np.array(e); common.light('AREA',30,(1,.50,.18),tuple(a+[-1.15,-1.0,-.05]),tuple(a+[0,-.1,-.22]),.16); common.light('AREA',1.6,(1,.55,.25),tuple(a+[1.2,-1.5,-.5]),tuple(a+[0,0,-.2]),1.2)
    common.light('AREA',30,(.42,.60,1),tuple(a+[1.3,1.5,.75]),tuple(a+[0,0,-.15]),.9); common.light('AREA',10,(.45,.62,1),tuple(a+[-1.5,1.7,.5]),tuple(a+[0,0,-.1]),.8)
VIEWS=dict(hero=dict(d=(-.85,-2.75,-.30),at=(.02,-.12,-.13),lens=44,asp=16/9,f=3.2),face=dict(d=(-.42,-1.30,-.03),at=(.03,0,-.045),lens=68,asp=16/9,f=2.8),hands=dict(d=(-.95,-1.35,-.25),at=(-.25,-.45,-.58),lens=55,asp=16/9,f=4),skin=dict(d=(-.2,-1.9,-.35),at=(-.20,-.55,-.66),lens=55,asp=16/9,f=2.8))
if __name__=='__main__':
    t0=time.time(); view,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; r,l=(float(x) for x in (sys.argv[5:7] or (1,0))); common.reset(); C=men.MEN['drummer']; I=build(C,{**d_pose.mix(d_pose.HIT,d_pose.UP,l,r),'nod':float(os.environ.get('NOD',3)),'lean':float(os.environ.get('LEAN',4)),'look':float(os.environ.get('LOOK',0))},hit='L' if l<.02 else None); e=I['eye']; light(e)
    if l<.02: dustcloud(d_pose.skinpt('L',-.05,.06),2600,np.random.default_rng(1))
    print('built',round(time.time()-t0),'eye',e.round(3),flush=True); V=VIEWS[view]; loc=e+np.array(V['d']); common.camera(tuple(loc),tuple(e+np.array(V['at'])),V['lens'],fstop=V['f'],focus=tuple(e+[0,-.05,0]) if view!='skin' else tuple(I['G']['R'][2]))
    sc=common.setup((w,round(w/V['asp']/2)*2),spp,.015); sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPO',.3)); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0))
