"""The drummer at his drums, scene 1 of "The Drum".   python drummer.py view width samples out.png [right left]     right, left: 0 = the stick lies on the skin, 1 = arm high
views: hero, face, hands, skin"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, json, math, time, numpy as np
from mathutils import Vector
import common, mh, men, skin, body, hair, fabric, gun, cloth, d_pose, drums
def build(C,pose_,gaze=(-.55,-3.,1.50),strands=1.,hit=None):
    v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**C['skin'])); arm,W=body.armature(v); body.bind(b,arm,W); P,G=d_pose.take(arm,pose_)
    dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('skin',m)); head=arm.pose.bones['head']; M=np.array(head.matrix@head.bone.matrix_local.inverted()); B={p.name:np.array(p.head) for p in arm.pose.bones}
    bpy.data.objects.remove(b); bpy.data.objects.remove(arm); b=q; D=hair.dense(b); s=b.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
    at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]; em=skin.eye_material(C.get('iris',(.050,.021,.009)),white=.62)
    for k in 'lr': c=at(L[k+'eye']); skin.make_eye('eye_'+k,c,L[k+'eyeR'],np.array(gaze)-c,em)
    if strands:
        hair.face_hair(D,L,M,C['hair']); rng=np.random.default_rng(9); R=D[2]; J=lambda k: cloth.J(v,k); ch=J('spine-1'); x=np.abs(R[:,0]); z=R[:,2]; front=(D[1]*0+R)[:,1]<-.02      # grey hair on the chest, down to the belly, and on the forearms
        zc=J('l-shoulder')[2]; w=front*(np.exp(-((x-.045)/.055)**2-((z-(zc-.10))/.065)**2)+.55*np.exp(-(x/.018)**2)*(z<zc-.12)*(z>zc-.42)+.12*np.exp(-(x/.12)**2-((z-zc+.12)/.13)**2))*(x<.17)*(z>.9)
        r,n,q_=hair.sample(D,w,int(9000*strands),rng); comb=hair.norm(np.c_[-np.sign(q_[:,0])*.55,-.25+0*x[:len(q_)],-.75+.5*rng.random(len(q_))]); Q=hair.grow(r,n,comb,rng.uniform(.008,.026,len(q_)),rng,10,.45,.10,.9,clump=5,clumpk=.35); gr=rng.random(len(q_))<.8; g1,g2=hair.hairmat('chest_g',.14,.2,.38,.35),hair.hairmat('chest_d',.8,.4)
        hair.curves('chest_g',Q[gr],.000060,g1); hair.curves('chest_d',Q[~gr],.000060,g2)
        for S in 'lr':
            e,h=J(S+'-elbow'),J(S+'-hand'); u=(h-e)/np.linalg.norm(h-e); a=(R-e)@u; l=np.linalg.norm(h-e); ok=(a>0)&(a<l*.96)&(np.linalg.norm(R-e-a[:,None]*u,axis=1)<.07); w=ok*(.35+.65*(R[:,1]>(e+a[:,None]*u)[:,1])); e2,h2=B['lowerarm01.'+S.upper()],B['wrist.'+S.upper()]; u2=(h2-e2)/np.linalg.norm(h2-e2); r,n,q_=hair.sample(D,w,int(2100*strands),rng); comb=np.tile(u2,(len(r),1))+rng.normal(0,.25,(len(r),3)); Q=hair.grow(r,n,hair.norm(comb),rng.uniform(.006,.015,len(r)),rng,8,.22,.05,.3); hair.curves('arm_'+S,Q,.000045,g2 if S=='q' else g1)
    skin.sweat(D,L,M,C.get('sweat',260))
    tm=fabric.cotton('turban_cloth',C['turban_col'],pattern=fabric.border(col=(.50,.33,.12),hi=.16,edge=.016,wide=.010,one=True),dust=.14,trans=.14,sheen=.08,crease=.2); fabric.turban(D[2],L,M,C.get('turban',{}),tm); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.split('.')[0]=='fan']
    # waist: cloth wound about the hips, a sash over it
    pel=B['spine05']; zw=float(pel[2])+.03; X=D[0]; sec=X[(np.abs(X[:,2]-zw)<.02)&(np.abs(X[:,0])<.24)]; cx=sec[:,:2].mean(0); zs=X[(np.abs(X[:,0])<.25)&(X[:,2]>zw-.3)&(X[:,2]<zw+.2)]
    n=720; h=cloth.ring(cloth.hull(sec[:,:2]),n)
    if C.get('waist'):      # in a film the cloth keeps the place it has in the first picture
        f=C['waist']; z=np.load(f) if os.path.exists(f) else dict(h=h,zw=zw); np.savez(f,h=h,zw=zw) if not os.path.exists(f) else None; sw=pose_.get('sway',(0,0,0)); h,zw=z['h']+np.array(sw[:2]),float(z['zw'])+sw[2]      # and goes with the hips
    c=h.mean(0); d=(h-c); d/=np.linalg.norm(d,axis=1)[:,None]; rng=np.random.default_rng(4); N1,N2,N3=(fabric.Noise1(rng,k) for k in (9,14,6)); ph=np.linspace(0,2*np.pi,n,endpoint=False); wh=fabric.cotton('dhoti',(.47,.41,.31),dust=.75,crease=.8); S=[]
    for t in np.linspace(0,1,90):      # pleats that start under the sash, wander, join and open
        a=np.interp(t,[0,.10,.3,1],[0,.006,.017,.034]); w1=ph*26+3.2*N1(ph)+1.0*np.sin(t*3+ph*2); w2=ph*47+4*N2(ph)+t*2.2; r=.010+.085*t**.75+a*(1-np.abs(np.sin(w1*.5))**.6)*(.75+.5*N3(ph))+a*.35*np.sin(w2)+.004*np.sin(t*17+5*N1(ph))*min(1,t*4)
        S.append(np.c_[h+d*r[:,None],np.full(n,zw+.035-t*.62)+.006*N2(ph)*t])
    fabric.band_mesh('dhoti',np.array(S).transpose(1,0,2),.62,wh)
    sm=fabric.cotton('sash_cloth',(.30,.150,.035),pattern=fabric.border(col=(.22,.022,.016),hi=.16,edge=.016,wide=.014),dust=.35,crease=.6)
    for i,(z0,ti,w,out) in enumerate(((.045,.010,.060,.016),(-.012,-.014,.066,.020),(.020,.020,.058,.031),(.034,-.022,.050,.040),(.002,.006,.050,.045))):      # five rounds of a long cloth, one over the other
        nu=44; f=fabric.folds(rng,n,nu,rng.uniform(2.4,3.6),.0085,.5); Q=np.zeros((n,nu,3)); g1,g2=fabric.Noise1(rng,5),fabric.Noise1(rng,8); zc=zw+z0+ti*np.sin(ph+i)+.006*g1(ph); ww=w*(1+.22*g2(ph))
        for k,x in enumerate(np.linspace(0,1,nu)): an=np.pi*x; Q[:,k]=np.c_[h+d*(out-.012+(.013+f[:,k])*np.sin(an)**.5)[:,None],zc-.5*np.cos(an)*ww]
        fabric.band_mesh('sash%d'%i,Q,.16,sm)
    # bangle on his right wrist
    br=gun.brass('bangle',True); w0,e0=B['wrist.R'],B['lowerarm02.R']; u=(e0-w0)/np.linalg.norm(e0-w0); p=w0+u*.045; near=X[np.abs((X-p)@u)<.006]; near=near[np.linalg.norm(near-p,axis=1)<.06]; ce=near.mean(0); ax=np.cross(u,[.1,.3,.9]); ax/=np.linalg.norm(ax); ay=np.cross(u,ax); q1=(near-ce)@np.c_[ax,ay]; rr=cloth.ring(cloth.hull(q1),90)*1.10; pts=ce+rr[:,:1]*ax+rr[:,1:]*ay; gun.tube('bangle',np.vstack([pts,pts[:1]]),.0042,br,16)
    wd=gun.wood(); le=gun.leather('griplea',(.09,.035,.018)); [drums.stick(G[S][0],G[S][1],d_pose.LEN,wd,le) for S in 'LR']
    ms=(drums.copper(),drums.hide(d_pose.DR['r']),gun.cord('drcord',(.44,.34,.22)),le); rot=d_pose.DR['n'].to_track_quat('Z','Y')
    for i,S in enumerate('LR'): e=drums.drum('drum'+S,d_pose.DR['r'],ms,i+3,dent=hit.get(S,0.) if isinstance(hit,dict) else .010 if hit==S else 0.); e.location=d_pose.skinpt(S)-d_pose.DR['n']*(d_pose.DR['r']*0); e.rotation_mode='QUATERNION'; e.rotation_quaternion=rot
    return dict(M=M,B=B,G=G,eye=(at(L['leye'])+at(L['reye']))/2)
def dustcloud(c,n,rng,r=.30,up=.34):
    """what lay on the skin is thrown up by the blow: specks, dense and low at the edge of the ring, thin above"""
    a=rng.uniform(0,2*np.pi,n); q=np.abs(rng.normal(0,.45,n))**.8*r; z=rng.exponential(.28,n)*up*(1.1-.5*q/r); P=np.c_[np.cos(a)*q,np.sin(a)*q,z+.004]+np.array(c); s=rng.lognormal(math.log(.00042),.45,n); o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); V=(P[:,None]+s[:,None,None]*o[None]).reshape(-1,3); F=(np.arange(n)[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('dust'); me.from_pydata(V.tolist(),[],F.tolist()); m=common.plain('dust',(.75,.62,.45),1); me.materials.append(m); o=common.link(bpy.data.objects.new('dust',me)); o.visible_shadow=False
FL=None      # how far the flame leans, set by a film
def flame(p,h=.075,seed=1):
    """a still flame: blue foot, white heart, orange tongue"""
    from skin import NT
    t=np.linspace(0,1,40); r=h*.21*np.sin(np.pi*t**.62)**.9*(1-t*.35)+1e-5; rng=np.random.default_rng(seed); a,b=FL if FL else rng.uniform(-.14,.14,2); pts=np.c_[a*h*t**2,b*h*t**2,h*t]+np.array(p); N=NT(bpy.data.materials.new('flame')); g=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeTexCoord').outputs[3]}).outputs[2]; g=N.rng(g,float(p[2]),float(p[2])+h)
    c=N.ramp(g,[(.0,(.10,.18,1.)),(.14,(1,.42,.10)),(.42,(1,.62,.25)),(.8,(1,.33,.05)),(1.,(.9,.12,.01))]); fr=N.add('ShaderNodeLayerWeight',{0:.35}).outputs[1]; e=N.add('ShaderNodeEmission',{'Color':c,'Strength':N.math('MULTIPLY',N.rng(g,0,.25,4,34),N.rng(fr,0,1,1,.25))}); N.out(N.add('ShaderNodeMixShader',{0:N.rng(fr,.55,1,1,0,True),1:N.add('ShaderNodeBsdfTransparent'),2:e})); o=gun.tube('flame',pts,r,N.m,28); o.visible_diffuse=o.visible_glossy=False; return o
def lamp(p):
    """brass oil lamp on a tall foot"""
    br=gun.brass('lampbrass',False); en=gun.brass('lampband',True); p=np.array(p,float); a=np.linspace(0,2*np.pi,80,endpoint=False); prof=[(.004,-.62),(.085,-.62),(.088,-.605),(.050,-.590),(.018,-.57),(.012,-.50),(.022,-.47),(.012,-.44),(.010,-.24),(.024,-.20),(.012,-.16),(.013,-.09),(.030,-.075),(.060,-.052),(.080,-.026),(.084,-.004),(.080,0),(.074,-.006),(.05,-.030),(.004,-.036)]; q=np.array(prof); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; tt=np.linspace(0,t[-1],200); q=np.c_[np.interp(tt,t,q[:,0]),np.interp(tt,t,q[:,1])]
    gun.loft('lamp',[np.c_[np.cos(a)*r*(1+.20*np.clip(np.cos(a+.9),0,1)**8*(z>-.05)),np.sin(a)*r*(1+.20*np.clip(np.cos(a+.9),0,1)**8*(z>-.05)),np.full(80,z)]+p for r,z in q],br); f=p+[np.cos(-.9)*.080,np.sin(-.9)*.080,.004]; gun.rope('wick',[f+[-.03,.03,-.02],f+[-.01,.01,0],f+[0,0,.010]],.0035,gun.cord()); flame(f+[0,0,.008]); return f+[0,0,.045]
def fires(cam,rng,n=120):
    """the camp of the waiting army, far behind: only points of fire"""
    V=[];F=[]
    for i in range(n):
        y=rng.uniform(45,260); x=rng.uniform(-1,1)*y*.75; r=rng.uniform(.07,.20)*(.6+y/200); z=rng.uniform(.2,.9)+max(0,(y-150)*.055)*(1+math.sin(x*.03)); u=((i*.618034)%1)**1.3; z=min(z,1.5-y*(.019+.018*u)); k=len(V); V+=[(x+r*math.cos(a),y,z+r*1.4*math.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]]; F.append(list(range(k,k+24)))
    me=bpy.data.meshes.new('fires'); me.from_pydata(V,[],F); m=bpy.data.materials.new('fires'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(1,.27,.045,1); b.inputs['Emission Strength'].default_value=4.2; me.materials.append(m); o=common.link(bpy.data.objects.new('fires',me)); o.visible_diffuse=o.visible_glossy=o.visible_shadow=False
def night():
    from skin import NT
    sc=bpy.context.scene; w=bpy.data.worlds.new('night'); sc.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); a=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,5); ad=t.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; b=t.nodes.new('ShaderNodeBackground'); o=t.nodes.new('ShaderNodeOutputWorld'); L=t.links.new
    L(a.outputs['Generated'],s.inputs[0]); L(a.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); L(no.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.10; L(s.outputs[2],ad.inputs[2]); L(ad.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs[0]); L(b.outputs[0],o.inputs[0]); e=r.color_ramp; e.elements[0].position=.035; e.elements[0].color=(.004,.0045,.007,1); e.elements[1].position=.75; e.elements[1].color=(.0025,.004,.010,1)
    for p,c in ((.055,(.030,.030,.045,1)),(.13,(.018,.024,.045,1)),(.30,(.006,.010,.022,1))): x=e.elements.new(p); x.color=c
def light(e,lampat=None):
    """one oil lamp to his right, near and low; the grey before dawn behind him; everything else dark"""
    a=np.array(e); night(); f=lamp(a+[-.86,-.90,-.62]) if lampat is None else lamp(lampat); l=bpy.data.lights.new('lamp','POINT'); l.energy=float(os.environ.get('LAMP',105)); l.color=(1,.62,.34); l.shadow_soft_size=.028; o=common.link(bpy.data.objects.new('lamp',l)); o.location=f+[0,0,.02]
    common.light('AREA',11,(1,.66,.42),tuple(a+[-1.5,-1.7,.10]),tuple(a+[0,0,-.15]),.5); common.light('AREA',44,(.40,.58,1),tuple(a+[1.5,1.6,.9]),tuple(a+[0,0,-.15]),.7); common.light('AREA',12,(.45,.62,1),tuple(a+[-1.7,1.7,.6]),tuple(a+[0,0,-.1]),.7); fires(None,np.random.default_rng(12))
VIEWS=dict(hero=dict(d=(-.80,-2.62,-.26),at=(-.03,-.12,-.215),lens=45,asp=16/9,f=3.2),face=dict(d=(-.42,-1.30,-.05),at=(.05,0,-.055),lens=68,asp=16/9,f=2.8),hands=dict(d=(-.95,-1.35,-.25),at=(-.25,-.45,-.58),lens=55,asp=16/9,f=4),skin=dict(d=(-.2,-1.9,-.35),at=(-.20,-.55,-.66),lens=55,asp=16/9,f=2.8))
if __name__=='__main__':
    t0=time.time(); view,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; r,l=(float(x) for x in (sys.argv[5:7] or (1,0))); common.reset(); C=men.MEN['drummer']; I=build(C,{**d_pose.mix(d_pose.HIT,d_pose.UP,l,r),'nod':float(os.environ.get('NOD',-6)),'lean':float(os.environ.get('LEAN',4)),'look':float(os.environ.get('LOOK',0))},hit='L' if l<.02 else None); e=I['eye']; light(e)
    if l<.02: dustcloud(d_pose.skinpt('L',-.05,.06),2600,np.random.default_rng(1))
    print('built',round(time.time()-t0),'eye',e.round(3),flush=True); V=VIEWS[view]; loc=e+np.array(V['d']); common.camera(tuple(loc),tuple(e+np.array(V['at'])),V['lens'],fstop=V['f'],focus=tuple(e+[0,-.05,0]) if view!='skin' else tuple(I['G']['R'][2]))
    sc=common.setup((w,round(w/V['asp']/2)*2),spp,.015); sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPO',.3)); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0))
