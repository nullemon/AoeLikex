"""The commander on the knoll, a man of each of the six centuries, seen from behind and the side. A true human base (tools/film/men), his clothes made here.
    python cmd8.py make <century>                 -> HERO_TMP/cmd<c>.blend
    python cmd8.py draw <century> <first> <last> <width> <samples> <folder> [step]   -> c<c>_<k+100>.exr (he alone, with alpha)"""
import sys,os,math; H_=os.path.dirname(os.path.abspath(__file__)); D_=os.path.join(H_,'..','..'); sys.path[:0]=[H_,os.path.join(D_,'figure7'),os.path.join(D_,'..','men','scripts')]
import bpy,numpy as np
from mathutils import Vector,Matrix
import common,mh,men,skin,body,hair,fabric,grip,pose
from skin import NT
LOOK={      # who, upper cloth, lower cloth, head cloth, sash
 1:dict(who='commander',top=None,low=(.62,.52,.36),head=(.55,.10,.045),sash=(.50,.28,.05),arm='bow'),
 2:dict(who='scarred',top=None,low=(.48,.10,.05),head=(.60,.42,.16),sash=(.58,.33,.06),arm='spear'),
 3:dict(who='gunner',top='mail',low=(.42,.075,.045),head='helmet',sash=(.50,.26,.05),arm='spear'),
 4:dict(who='elder',top=(.46,.24,.06),low=(.46,.24,.06),head=(.50,.08,.04),sash=(.18,.035,.03),arm='sword'),
 5:dict(who='commander',top=(.60,.53,.40),low=(.60,.53,.40),head=(.58,.17,.04),sash=(.38,.055,.035),arm='sword'),
 6:dict(who='gunner',top=(.64,.27,.05),low=(.64,.27,.05),head=(.66,.56,.38),sash=(.40,.05,.035),arm='point')}
GZ=1.16
def folds(P,rng,a,sc):
    f=np.zeros(len(P))
    for i in range(9): k=rng.normal(0,1,3); k/=np.linalg.norm(k); w=rng.uniform(.5,1.6)*sc; f+=np.sin(P@k*w+rng.uniform(0,6)+1.7*np.sin(P@rng.normal(0,1,3)*sc*.35))/9**.5
    return a*f
def metal(name,c,rough=.32):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3]; n=N.noise(P,22,6,.7); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(n,.35,.7),tuple(.55*q for q in c),c),'Roughness':N.rng(n,.3,.7,rough,rough+.25),'Metallic':1.,'Normal':N.bump(n,.01,.5)})); return N.m
def mailmat():
    N=NT(bpy.data.materials.new('mailcoat')); uv=N.add('ShaderNodeTexCoord').outputs[3]; v=N.add('ShaderNodeTexVoronoi',{'Vector':uv,'Scale':150.},feature='DISTANCE_TO_EDGE'); d=v.outputs[0]; n=N.noise(uv,6,5,.6); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(d,.02,.12),(.05,.045,.04),N.mix(N.rng(n,.35,.65),(.30,.28,.25),(.56,.53,.48))),'Roughness':.42,'Metallic':.85,'Normal':N.bump(d,.02,1.)})); return N.m
def tube(name,C,r,m,seg=10):
    import opening_army as OA; V,F=OA.tube(np.asarray(C,float),r,seg); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[tuple(dict.fromkeys(q)) for q in F.tolist()]); me.shade_smooth(); me.materials.append(m); return common.link(bpy.data.objects.new(name,me))
def grow(b,V,N,R,use_on,off,mat,name,rng,fa=.0075,even=120,big=None):
    """cloth: the skin once more, farther out, made even over chest and back, in folds"""
    ok=[f for f in b.data.polygons if all(use_on[k] for k in f.vertices)]; use=sorted({k for f in ok for k in f.vertices}); ix={k:j for j,k in enumerate(use)}; E=np.array([(ix[x],ix[y]) for f in ok for x,y in zip(f.vertices,list(f.vertices)[1:]+[f.vertices[0]])]); E=np.r_[E,E[:,::-1]]; dg=np.maximum(np.bincount(E[:,0],minlength=len(use)),1)[:,None]; XS=V[use].copy(); NS=N[use].copy(); ax=np.abs(R[use][:,0]); tr=(ax<.21)[:,None]
    def ev(A,k):
        for _ in range(k): m_=np.stack([np.bincount(E[:,0],A[E[:,1],c],minlength=len(use)) for c in range(3)],1)/dg; A=A+(m_-A)*(.6*tr+.12*(~tr))
        return A
    XS=ev(XS,even); NS=ev(NS,60); NS/=np.linalg.norm(NS,axis=1)[:,None]; RU=R[use]; o=off[use] if np.ndim(off) else off; Y=XS+NS*(o+folds(RU*[1.5,1.5,.45],rng,fa,46)+folds(RU*[1,1,.8],rng,fa*.38,110))[:,None]; Y=Y+N[use]*np.maximum(0,.010-((Y-V[use])*N[use]).sum(1))[:,None]
    me=bpy.data.meshes.new(name); me.from_pydata(Y.tolist(),[],[[ix[k] for k in f.vertices] for f in ok]); uv=me.uv_layers.new(name='UVMap'); me.shade_smooth(); me.materials.append(mat); vi=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',Y[vi][:,[0,2]].ravel()); q=common.link(bpy.data.objects.new(name,me)); s=q.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2; return q
def make(c):
    L_=LOOK[c]; C=men.MEN[L_['who']]; rng=np.random.default_rng(70+c); common.reset(); v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**{**C['skin'],'name':'skin'})); arm,W=body.armature(v); body.bind(b,arm,W); P=pose.Poser(arm)
    P.axis('spine02',(0,0,1),-5); P.axis('neck02',(1,0,0),2); P.axis('head',(0,0,1),-16); sh=P.head('upperarm01.R'); g=None
    if L_['arm'] in ('bow','spear'): g=Vector((sh.x-.16,sh.y-.26,GZ)); grip.fist(P,'R',g,(0,0,1),(.9,.35,0),(-3,2.5,-3.5))
    elif L_['arm']=='point': P.limb('upperarm01.R','lowerarm01.R','wrist.R',(sh.x-.20,sh.y-.47,sh.z+.06),(-2,1.,-3))
    else: P.limb('upperarm01.R','lowerarm01.R','wrist.R',(sh.x-.17,sh.y+.02,sh.z-.50),(-3,2.5,.2))
    h=P.head('upperarm01.L'); 
    if L_['arm'] in ('sword','point'): P.limb('upperarm01.L','lowerarm01.L','wrist.L',(h.x+.07,h.y-.20,h.z-.42),(3,2.5,-.5))
    else: P.limb('upperarm01.L','lowerarm01.L','wrist.L',(h.x+.13,h.y-.03,h.z-.48),(3,2.5,.2))
    hip=P.head('spine05').copy(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('body',me)); hd=arm.pose.bones['head']; M=np.array(hd.matrix@hd.bone.matrix_local.inverted()); J={k:v[mh.group('joint-'+k)].mean(0) for k in ('neck','l-hand','l-elbow','spine-4','l-knee')}; wl=np.array(P.head('wrist.L')); wr=np.array(P.head('wrist.R')); bpy.data.objects.remove(b); bpy.data.objects.remove(arm); b=q; Dn=hair.dense(b)
    em=skin.eye_material(C.get('iris',(.03,.012,.005)),white=.62); at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]
    for k in 'lr': e_=at(L[k+'eye']); skin.make_eye('eye'+k,e_,L[k+'eyeR'],np.array([-1.,-3,1.5])-e_,em)
    hc=dict(C['hair']); hc['beard']=hc.get('beard') and {**hc['beard'],'n':9000}; hair.face_hair(Dn,L,M,hc)
    gold=metal('gold',(.83,.53,.17),.25); steel=metal('steel',(.55,.55,.55),.28); lea=common.plain('leather',(.075,.035,.018),.55); wood=common.plain('wood',(.16,.085,.040),.5)
    n=len(b.data.vertices); gt=lambda k,a=None: (lambda X: X.reshape(-1,3))((lambda X: (b.data.vertices.foreach_get(k,X) if a is None else b.data.attributes[a].data.foreach_get('vector',X),X)[1])(np.zeros(n*3))); X=gt('co'); N=gt('normal'); R=gt('','rest'); ax=np.abs(R[:,0]); w=J['l-hand']; e=J['l-elbow']; u=(w-e)/np.linalg.norm(w-e); al=(np.c_[ax,R[:,1:]]-e)@u; nz=J['neck'][2]; hz=J['spine-4'][2]; fl=np.linalg.norm(w-e)
    if L_['head']=='helmet':
        import q_helm as QH; H=QH.measure(v,L); f=np.linspace(0,2*np.pi,97); rows=[]
        for t in np.linspace(0,1,26): r=QH.rim(H,f); z=r[:,2]; k=math.cos(t*math.pi/2)**.72; top=H['top']+.02; cy=H['yc']; rows.append(np.c_[r[:,0]*k,cy+(r[:,1]-cy)*k,z+(top-z)*math.sin(t*math.pi/2)**.95])
        V=np.array(rows)@M[:3,:3].T+M[:3,3]; me=bpy.data.meshes.new('helmet'); me.from_pydata(V.reshape(-1,3).tolist(),[],[(i*97+j,i*97+j+1,i*97+98+j,i*97+97+j) for i in range(25) for j in range(96)]); me.shade_smooth(); me.materials.append(steel); common.link(bpy.data.objects.new('helmet',me)); tube('rimg',V[0]*1.0,.0075,gold,8); tube('rimg2',V[3],.004,gold,8)
        tip=at((0,H['yc'],H['top']+.02)); up=M[:3,2]; tube('spike',[tip-up*.01,tip+up*.02,tip+up*.05,tip+up*.16],[.022,.016,.011,.001],steel,10)
        for s_ in range(14): a0=rng.uniform(0,6.28); d=np.linspace(0,1,14)[:,None]; c0=tip+up*.14; tube('plume',c0+np.c_[.03*np.cos(a0)*d[:,0]+.03*d[:,0]**2,.02*np.sin(a0)*d[:,0]+.13*d[:,0]+.02*np.sin(5*d[:,0]+s_),.05*np.sin(d[:,0]*2.6)-.13*d[:,0]**2],.006*(1-.7*d[:,0]),common.plain('plume%d'%s_,(.45,.045,.025),.8),5)
        rows=[]      # the curtain of mail about neck and shoulders
        for t in np.linspace(0,1,22): r=QH.rim(H,np.linspace(.9,2*np.pi-.9,81),.003+.055*t**1.3+.006*math.sin(t*9),-.155*t); rows.append(r)
        V=np.array(rows)@M[:3,:3].T+M[:3,3]; V[:,:,1]+=.012*np.sin(np.arange(81)*.8)[None]*np.linspace(0,1,22)[:,None]; me=bpy.data.meshes.new('curtain'); me.from_pydata(V.reshape(-1,3).tolist(),[],[(i*81+j,i*81+j+1,i*81+82+j,i*81+81+j) for i in range(21) for j in range(80)]); me.shade_smooth(); me.materials.append(mailmat()); common.link(bpy.data.objects.new('curtain',me))
    else: fabric.turban(Dn[2],L,M,{**C.get('turban',{}),'seed':60+7*c},fabric.cotton('turban',L_['head'],dust=.15,crease=.3)); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.split('.')[0]=='fan']
    top=L_['top']
    on=(R[:,2]<nz+.012)&((ax<.24)&(R[:,2]>hz-.12)|(ax>=.17)&(al<(fl-.012 if top!='mail' else .03))&(R[:,2]>hz-.30)); off=.022+.016*np.clip((ax-.2)/.1,0,1)*np.clip(1-np.abs(al-.05)/.25,0,1)-.012*np.clip((al-.12)/.10,0,1)+.010*(ax<.21)
    if top is not None:
        mt=mailmat() if top=='mail' else fabric.cotton('coat',top,dust=.35,crease=.7); grow(b,X,N,R,on,off,mt,'coat',rng,.0075 if top!='mail' else .004)
        if top=='mail': on2=(R[:,2]<nz+.0)&((ax<.215)&(R[:,2]>hz-.12)); grow(b,X,N,R,(ax>=.20)&(al>-.06)&(al<fl-.012)&(R[:,2]>hz-.30),.008,fabric.cotton('under',(.42,.075,.045),dust=.3,crease=.7),'under',rng)
    else:      # bare shoulders, a shawl from the left shoulder across the back, gold at neck and arms
        t=np.linspace(0,1,60); ctr=X[(ax<.05)&(np.abs(R[:,2]-(nz-.05))<.03)].mean(0); sel=(R[:,2]<nz+.02)&(ax<.235)&(R[:,2]>hz-.12); s_=R[:,0]*.80+(R[:,2]-(nz-.16))*.62*1.; band=sel&(np.abs(s_-.02)<.10); grow(b,X,N,R,band,.030,fabric.cotton('shawl',L_['sash'],dust=.25,crease=.8),'shawl',rng,.009,6)
        for sd,w_ in ((1,wl),(-1,wr)):
            pq=np.linalg.norm((np.c_[ax,R[:,1:]]-e)-np.outer(al,u),axis=1); A=X[(np.sign(R[:,0])==sd)&(np.abs(al-(fl-.035))<.012)&(pq<.055)]
            if len(A)>5: m_=A.mean(0); U_,S_,Vt=np.linalg.svd(A-m_); r_=np.linalg.norm((A-m_)@Vt[:2].T,axis=1).max()+.004; a=np.linspace(0,2*np.pi,40); tube('bangle',m_+np.outer(np.cos(a),Vt[0])*r_+np.outer(np.sin(a),Vt[1])*r_*.9,.008,gold,8)
        A=X[(np.abs(R[:,2]-(nz-.01)+.30*(R[:,1]-J['neck'][1]))<.012)&(ax<.11)]; m_=A.mean(0); an=np.arctan2(A[:,1]-m_[1],A[:,0]-m_[0]); a=np.linspace(-np.pi,np.pi,49); ring=[]
        for a_ in a: d=np.abs((an-a_+np.pi)%(2*np.pi)-np.pi); q=A[d<.3]; ring.append(q.mean(0)+np.array([math.cos(a_),math.sin(a_),0])*.014 if len(q) else m_)
        from scipy.ndimage import gaussian_filter1d as gf; ring=gf(np.array(ring)[:-1],3,axis=0,mode='wrap'); ring=np.r_[ring,ring[:1]]
        tube('necklace',ring,.009,gold,8); tube('necklace2',np.array(ring)-[0,0,.022]+np.c_[np.cos(a)*.012,np.sin(a)*.012,0*a],.007,gold,8)
    # below the sash: an open skirt in flutes, or the wrapped cloth of the old days
    lo=.62 if top is not None else .66; cm=fabric.cotton('skirt',L_['low'],dust=.45,crease=.7); c0=np.array([hip.x,hip.y]); a=np.linspace(0,2*np.pi,360,endpoint=False); rows=[]; ph=rng.uniform(0,6)
    for t in np.linspace(0,1,48): r=.178+(.125 if top is not None else .075)*t**.8; f=(.004+.034*t)*np.sin(a*13+ph+1.2*np.sin(a*3+ph))+.012*t*np.sin(a*29+3*np.sin(a*2)); rows.append(np.c_[c0[0]+np.cos(a)*(r+f),c0[1]+np.sin(a)*(r*.80+f),np.full(360,hip.z+.07-lo*t)])
    fabric.band_mesh('skirt',np.array(rows).transpose(1,0,2),lo,cm); sm=fabric.cotton('sash',L_['sash'],dust=.2,crease=.6)
    hem=np.array(rows[-2]); tube('hem',np.r_[hem,hem[:1]]+[0,0,.004],.0065,sm if top!='mail' else gold,6)
    for j in range(5):
        fo=fabric.folds(rng,360,24,3.,.007,.5); Q=np.zeros((360,24,3)); z0=hip.z+.055+.022*(j-2)*.9
        for k,x in enumerate(np.linspace(0,1,24)): rr=.190+(.014+fo[:,k])*np.sin(np.pi*x)**.5+.003*j; Q[:,k]=np.c_[c0[0]+np.cos(a)*rr,c0[1]+np.sin(a)*rr*.80,z0+.008*np.sin(a+j*2)-.030*np.cos(np.pi*x)]
        fabric.band_mesh('sash%d'%j,Q,.12,sm)
    # the ends of the sash and of the head cloth hang free: the wind moves them (names with wind_)
    def ribbon(name,top_,W_,Lg,m,dy=.02):
        nu,nv=60,20; U,V_=np.meshgrid(np.linspace(0,1,nu),np.linspace(-.5,.5,nv),indexing='ij'); Q=np.stack([top_[0]+V_*W_*(1+.35*U)+.012*np.sin(3*U),top_[1]+dy*np.sin(np.pi*np.minimum(U*3,1)/2)+.010*np.cos(V_*26+2*U)*(.4+U),top_[2]-Lg*U],-1); fabric.band_mesh(name,Q,W_,m); o=bpy.data.objects[name]; o['wind']=float(Lg); o['top']=[float(q) for q in top_]
    ribbon('wind_sash',(hip.x-.05,hip.y+.165,hip.z+.05),.085,.46,sm); ribbon('wind_sash2',(hip.x-.015,hip.y+.168,hip.z+.05),.075,.36,sm)
    if L_['head']!='helmet': nk=at((0,.085,L['leye'][2]+.0)); ribbon('wind_head',(nk[0],nk[1]+.02,nk[2]+.02),.085,.42,bpy.data.materials['turban'],.03)
    # arms
    if L_['arm']=='bow':
        g_=np.array(g); u=np.linspace(-1,1,40); tube('bow',np.c_[g_[0]-.02+0*u,g_[1]-.10*(1-u*u)*1.4+.13,g_[2]+.02+u*.98],.0135-.006*np.abs(u)**2,wood,12); tube('string',[(g_[0]-.02,g_[1]+.13,g_[2]+.02+z) for z in (-.96,0,.96)],.0018,common.plain('gut',(.7,.62,.45),.6),6)
        for u_ in (-.55,-.25,.25,.55): tube('bind',[(g_[0]-.02,g_[1]-.14*(1-u_*u_)+.13,g_[2]+.02+u_*.98+z) for z in (-.025,.025)],.0165,gold,12)
    if L_['arm']=='spear':
        g_=np.array(g); tube('shaft',[(g_[0],g_[1],z) for z in (.01,.8,1.6,2.35)],.0145,wood,12); z=np.array([2.30,2.36,2.40,2.47,2.60,2.78]); r=np.array([.017,.020,.012,.036,.028,.001]); o=tube('blade',np.c_[np.full(6,g_[0]),np.full(6,g_[1]),z],r,steel,14); V=np.array([q.co for q in o.data.vertices]); m=V[:,2]>2.41; V[m,1]=g_[1]+(V[m,1]-g_[1])*.22; o.data.vertices.foreach_set('co',V.ravel()); tube('ringg',[(g_[0],g_[1],z) for z in (2.27,2.31)],.022,gold,12)
        for s_ in range(40): a0=rng.uniform(0,6.28); q=rng.uniform(.02,.05); tube('tuft',[(g_[0],g_[1],2.28),(g_[0]+q*.7*math.cos(a0),g_[1]+q*.7*math.sin(a0),2.24),(g_[0]+q*math.cos(a0),g_[1]+q*math.sin(a0)+.01,2.13)],[.003,.003,.001],common.plain('hairtuft',(.34,.035,.02),.9) if s_==0 else bpy.data.materials['hairtuft'],4)
    # sword at the left side, shield on the back (3 and 4), powder horn (5)
    hx=hip.x+.215; t=np.linspace(0,1,30); tube('scabbard',np.c_[hx+.02*t+.03*t*t,hip.y-.12+.66*t,hip.z+.02-.52*t+.13*t*t],.021*(1-.4*t),lea if c<5 else common.plain('velvet',(.20,.02,.02),.8),12); d=np.array([.0,-.66,.52]); d/=np.linalg.norm(d); o_=np.array([hx,hip.y-.12,hip.z+.02]); tube('hilt',[o_,o_+d*.05,o_+d*.13],[.013,.016,.014],gold,10); tube('pommel',[o_+d*.13,o_+d*.135,o_+d*.155],[.030,.032,.004],gold,14); tube('guard',[o_+[-.05,0,0],o_,o_+[.05,0,0]],[.006,.012,.006],gold,8); tube('chape',np.c_[hx+.02*t+.03*t*t,hip.y-.12+.66*t,hip.z+.02-.52*t+.13*t*t][-4:],.0155,gold,10)
    if c in (3,4,6):
        bk=X[(ax<.05)&(np.abs(R[:,2]-(nz-.24))<.03)]; y=bk[:,1].max()+.055; cz=bk[:,2].mean(); q=np.linspace(0,1,14); R_=.235; V=[];F=[]
        for i,t_ in enumerate(q):
            for j in range(48): a_=j*2*np.pi/48; V.append((hip.x+.02+R_*t_*math.cos(a_),y+.075*(1-t_*t_),cz+R_*t_*math.sin(a_)))
        F=[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(13) for j in range(48)]; me=bpy.data.meshes.new('shield'); me.from_pydata(V,[],F); me.shade_smooth(); me.materials.append(common.plain('lacquer',{3:(.10,.018,.012),4:(.035,.02,.014),6:(.03,.016,.012)}[c],.28)); common.link(bpy.data.objects.new('shield',me)); a_=np.linspace(0,2*np.pi,61); tube('shrim',np.c_[hip.x+.02+R_*np.cos(a_),np.full(61,y),cz+R_*np.sin(a_)],.009,gold,8)
        for j in range(4): a_=j*np.pi/2+.78; p=np.array([hip.x+.02+.105*math.cos(a_),y+.062,cz+.105*math.sin(a_)]); tube('boss',[p,p+[0,.010,0],p+[0,.024,0],p+[0,.026,0]],[.026,.024,.010,.001],gold,16)
        tube('crescent',[(hip.x+.02+.05*math.cos(x),y+.078,cz+.05*math.sin(x)) for x in np.linspace(0,6.283,30)],.005,gold,6)
    if top is not None and c not in (3,4,6):      # a belt across the back
        s_=R[:,0]*.72-(R[:,2]-(nz-.20))*.62; grow(b,X,N,R,(R[:,2]<nz+.0)&(ax<.22)&(R[:,2]>hz-.02)&(np.abs(s_)<.022),.044,lea,'belt',rng,.001,10)
    kill=np.zeros(n,bool)
    if top is not None: kill=(ax<.25)&(R[:,2]<hz-.02)&(R[:,2]>.50)|on&(R[:,2]<nz-.045)&((ax<.17)|(al<fl-.05))&(top!='mail')
    import bmesh; bm=bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[k] for k in np.where(kill)[0]],context='VERTS'); bm.to_mesh(b.data); bm.free()
    bpy.ops.wm.save_as_mainfile(filepath=common.TMP+'cmd%d.blend'%c,compress=True); print('commander',c,'made',len(bpy.data.objects),flush=True)
AT=(1.92,-3.95); TURN=-24.      # where he stands (left in the picture), and how far he is turned to the field
def stir(t,P0):
    """the wind in the free ends of his cloth"""
    for o in bpy.data.objects:
        if 'wind' not in o: continue
        V=P0.setdefault(o.name,(lambda a:(o.data.vertices.foreach_get('co',a),a.reshape(-1,3))[1])(np.zeros(len(o.data.vertices)*3,'f'))); u=np.clip((o['top'][2]-V[:,2])/o['wind'],0,1); ph=2*math.pi*t; s=len(o.name)*.7; Q=V.copy(); g=.75+.25*math.sin(.8*ph+s); Q[:,0]-=u**1.4*(.17*g+.045*np.sin(5*u-1.15*ph+s)); Q[:,1]+=u**1.2*(.09*g+.05*np.sin(6.5*u-1.35*ph+s)); Q[:,2]+=u**2*(.11*g+.02*np.sin(6*u-1.2*ph)); 
        if o.name=='wind_head' and 'shrim' in bpy.data.objects:      # the end of the turban lies over the shield, not through it
            B=np.array(bpy.data.objects['shrim'].bound_box); m=(B.min(0)+B.max(0))/2; R=(B[:,0].max()-B[:,0].min())/2; q=np.hypot(Q[:,0]-m[0],Q[:,2]-m[2])/R; y=m[1]+.022+.080*np.clip(1-q*q,0,1)+.03*np.clip(Q[:,1]-V[:,1],0,.3); Q[:,1]=np.where(q<1.25,np.maximum(Q[:,1],y-.16*np.clip(q-1.02,0,1)),Q[:,1])
        o.data.vertices.foreach_set('co',Q.ravel()); o.data.update()
def draw(c,a,b,w,spp,d,st=1):
    import set8 as S, time; bpy.ops.wm.open_mainfile(filepath=common.TMP+'cmd%d.blend'%c); A=S.air(c); A.world(); bpy.context.scene.world.cycles_visibility.camera=False; S.lights(c,1.); root=bpy.data.objects.new('root',None); common.link(root)
    for o in bpy.context.scene.objects:
        if o is not root and o.type in ('MESH','CURVES','CURVE') and o.parent is None: o.parent=root
    bpy.ops.mesh.primitive_circle_add(radius=60,fill_type='NGON',location=(0,-40,S.TOP-3.)); g=bpy.context.object; g.data.materials.append(common.plain('below',(.11,.10,.045),.95)); g.visible_camera=False
    sc=S.look(w,spp,.03); sc.render.film_transparent=True; sc.render.use_persistent_data=True; sc.view_layers[0].use_pass_z=True; sc.cycles.max_bounces=4; r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,.50,0,1; import draw8 as D8; P0={}; z=float(S.rise(np.array(AT[0]),np.array(-AT[1])))
    for k in range(a,b+1,st):
        o=os.path.join(d,'c%d_%03d.exr'%(c,k+100))
        if os.path.exists(o): continue
        t0=time.time(); t=k/24.; br=math.sin(2*math.pi*t/3.4); stir(t,P0); root.matrix_world=Matrix.Translation((AT[0],AT[1],z))@Matrix.Rotation(math.radians(TURN+1.2*math.sin(t*.9+c)),4,'Z')@Matrix.Rotation(.006*math.sin(t*1.1+c),4,'Y')@Matrix.Diagonal((1+.002*br,1+.004*br,1+.0015*br,1)); S.fly(k) if os.environ.get('RISE') else None; D8.exr(sc,o+'.part.exr'); os.replace(o+'.part.exr',o); print('COMMANDER',c,k,round(time.time()-t0,1),'s',flush=True)
if __name__=='__main__':
    if sys.argv[1]=='make': make(int(sys.argv[2]))
    else: draw(*[int(q) for q in sys.argv[2:7]],sys.argv[7],int(sys.argv[8]) if len(sys.argv)>8 else 1)
