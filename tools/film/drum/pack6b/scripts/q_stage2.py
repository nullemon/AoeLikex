"""Her skin, eyes, hair, coat, mail, plates, helmet, arm guards, bangles, sash, talwar -> q.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, json, math, time, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import common, skin, hair, fabric, gun, cloth, mh, body as body_, q_skin, q_hair, q_helm
from q_parts import *
from q_who import QUEEN as C
if not os.path.isfile(os.path.join(mh.SKIN,C['skin']['tex'][0])): mh.SKIN=os.path.join(mh.HERE,'..','dl','npm','ara3d-data','package','assets','textures')
t0=time.time(); bpy.ops.wm.open_mainfile(filepath=common.TMP+'q_1.blend',use_scripts=False); sc=bpy.context.scene; I=json.loads(sc['info']); B=I['bones']; M=np.array(I['head']); zw=I['zw']; f=np.array(I['F']['f']); r=np.array(I['F']['r']); up=np.array([0,0,1.])
at=lambda p: np.asarray(p,float)@M[:3,:3].T+M[:3,3]
v0=mh.shape(**C['shape']); J=lambda k: cloth.J(v0,k); bo=bpy.data.objects['body']; bo.hide_viewport=False; cloth.put(bo,v0[:13380]); bo.data.attributes['rest'].data.foreach_set('vector',v0[:13380].astype('f').ravel())
for m in list(bo.modifiers):
    if m.type!='ARMATURE': bo.modifiers.remove(m)
# the thumb closes round the hilt
rig=bpy.data.objects['rig']; rig.hide_viewport=False; rig.animation_data_clear(); import pose as pose_; PP=pose_.Poser(rig)
for bn_,dr_,k_ in (('finger1-1.R',f*.45-r*.55+up*.70,.55),('finger1-2.R',f*.93-r*.12+up*.22,1.),('finger1-3.R',f*.80+r*.50-up*.12,1.)):
    from mathutils import Quaternion; cur_=(PP.tail(bn_)-PP.head(bn_)).normalized(); PP.rot(bn_,Quaternion().slerp(cur_.rotation_difference(Vector(dr_).normalized()),k_))
bpy.context.view_layer.update(); ev=bo.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a_=np.zeros(13380*3); ev.vertices.foreach_get('co',a_); b=bpy.data.objects['fin_body']; cloth.put(b,a_.reshape(-1,3)); b.data.attributes['rest'].data.foreach_set('vector',v0[:13380].astype('f').ravel()); L=body_.landmarks(v0)
a=np.zeros(13380*4,'f'); q=b.data.attributes['mask'].data; q.foreach_get('color',a); a=a.reshape(-1,4); q_skin.mask(v0,L,a,C); q.foreach_set('color',a.ravel()); sc_=np.zeros(len(b.data.vertices),'f'); sc_[:13380]=np.clip((v0[:13380,2]-L['leye'][2]-.058)/.006,0,1); (b.data.attributes.get('scalp') or b.data.attributes.new('scalp','FLOAT','POINT')).data.foreach_set('value',sc_)
def mat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def subs(o,n): m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=n
mat(b,skin.skin(**C['skin'])); D=hair.dense(b); em=skin.eye_material(C['iris'],.6,.05,.66,.00002); e=(at(L['leye'])+at(L['reye']))/2
gz=np.array(C.get('look',(-.27,-1,-.045)))
for k in 'lr': skin.make_eye('eye_'+k,at(L[k+'eye']),L[k+'eyeR'],gz,em)
hair.face_hair(D,L,M,C['hair']); H=I['H']
def stud_():
    n0=np.array(L['nose'])+[.0155,.013,-.002]; i=np.argmin(np.linalg.norm(D[2]-n0,axis=1)); dome(D[0][i]+D[1][i]*.0004,D[1][i],.0015,gun.brass('studgold',False),.8)
stud_()
def earring():
    e0=np.array(L['leye']); R2=D[2]; mt=gun.brass('eargold',False)
    for sg in (-1,1):
        k=(R2[:,0]*sg>.060)&(R2[:,1]>e0[1]+.075)&(R2[:,1]<e0[1]+.125)&(R2[:,2]<e0[2]-.035)&(R2[:,2]>e0[2]-.066); c=np.where(k)[0]; c=c[R2[c,0]*sg>(R2[c,0]*sg).max()-.012]; i=c[np.argmin(R2[c,2])]; p=D[0][i]; print('lobe',sg,np.round(R2[i]-e0,3)); t=np.linspace(0,2*np.pi,49); rr=.0085; fw=M[:3,:3]@np.array([.35*sg,-1,0]); fw=fw-up*(fw@up); fw=unit(fw); sd=np.cross(up,fw); gun.tube('earring%d'%sg,p+up*.0035-up*rr+fw*0+sd*(np.cos(t)*rr)[:,None]+up*(np.sin(t)*rr)[:,None],.0011,mt,12)
earring()
rg=np.random.default_rng(12)
for sg_ in (-1,1):
    n_=80 if sg_<0 else 26; ph0=sg_*((.80 if sg_<0 else .93)+rg.normal(0,.07,n_)); R0=q_helm.rim(H,ph0,-.003,-.006); on_=np.stack([np.sin(ph0),-np.cos(ph0),0*ph0],-1); cb=hair.norm(np.c_[np.full(n_,sg_*-.05),np.full(n_,-.10),-np.ones(n_)]+rg.normal(0,.05,(n_,3))); Q_=hair.grow(R0,on_,cb,rg.uniform(.05,.125,n_)*rg.uniform(.5,1,n_),rg,22,.30,.022,.22,clump=11,clumpk=.75); Q_+=(on_*.007)[:,None]*np.sin(np.linspace(0,np.pi*.8,22))[None,:,None]; hair.curves('strand%d'%sg_,at(Q_.reshape(-1,3)).reshape(Q_.shape),rg.uniform(.00004,.00006,n_),hair.hairmat('strand',.97,.28,.30,.12),.3)
q_hair.tied(D,L,M,36000,grey=.03); skin.sweat(D,L,M,C.get('sweat',170)); print('hair',round(time.time()-t0),flush=True)
nz=J('neck')[2]; wr={s:(J(f'{s}-hand'),J(f'{s}-elbow')) for s in 'lr'}
bm=bmesh.new(); bm.from_mesh(b.data); la=bm.verts.layers.float_vector['rest']
def hidden(p):
    h,e_=wr['l' if p[0]>0 else 'r']; u=(h-e_)/np.linalg.norm(h-e_)
    return (p-h)@u<-.075 if abs(p[0])>.25 else p[2]<nz-.03
bmesh.ops.delete(bm,geom=[x for x in bm.faces if all(hidden(np.array(w[la])) for w in x.verts)],context='FACES'); bm.to_mesh(b.data); bm.free(); subs(b,2)
# ---------- coat and mail: pictures of the cloth laid out flat
def flat(o):
    R=attr(o,'rest'); S=attr(o,'s',1); me=o.data; n=len(me.loops); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); th=np.arctan2(R[:,0],-(R[:,1]+.02))*.155; U=np.c_[th,R[:,2]]; per=np.full(len(R),2*math.pi*.155)
    for s in 'lr':
        a,e_,h=J(s+'-shoulder'),J(s+'-elbow'),J(s+'-hand'); u0=(e_-a)/np.linalg.norm(e_-a); w=(S>-.5)&((R[:,0]>0)==(s=='l'))&((R-a)@u0>.035); q=R[w]; ss,l1,l2,u1,u2=cloth.limb_s(q,a,e_,h); k=np.clip((ss-l1+.06)/.12,0,1)[:,None]; k=k*k*(3-2*k); ax=u1*(1-k)+u2*k; ax/=np.linalg.norm(ax,axis=1)[:,None]; cen=np.where((ss>l1)[:,None],e_+(ss-l1)[:,None]*u2,a+ss[:,None]*u1); rr=q-cen; rr=rr-ax*(rr*ax).sum(1)[:,None]; p_=np.cross(ax,[0,1.,0]); p_/=np.linalg.norm(p_,axis=1)[:,None]; sd=np.cross(ax,p_); an=np.arctan2((rr*sd).sum(1),(rr*p_).sum(1)); U[w]=np.c_[an*.0538,ss+.3]; per[w]=2*math.pi*.0538
    lp=U[li]; pr=per[li]; sw_=np.zeros(len(R)); 
    for s in 'lr':      # the faces between trunk and sleeve get the trunk's measure throughout
        a,e_=J(s+'-shoulder'),J(s+'-elbow'); u0=(e_-a)/np.linalg.norm(e_-a); w=(S>-.5)&((R[:,0]>0)==(s=='l'))&((R-a)@u0>.035); sw_[w]=1
    T_=np.c_[th,R[:,2]]
    for p in me.polygons:
        ix=list(p.loop_indices); mx=sw_[li[ix]].mean()
        if 0<mx<1: lp[ix]=T_[li[ix]]; pr[ix]=2*math.pi*.155
        lp[ix[1:],0]-=pr[ix[0]]*np.round((lp[ix[1:],0]-lp[ix[0],0])/pr[ix[0]])
    (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data.foreach_set('uv',lp.astype('f').ravel())
def keep(o,sel):
    """keeps the points for which sel is true"""
    g=bmesh.new(); g.from_mesh(o.data); g.verts.ensure_lookup_table(); bmesh.ops.delete(g,geom=[g.verts[i] for i in np.where(~sel)[0]],context='VERTS'); g.to_mesh(o.data); g.free()
def relax(o,n,w=None):
    E=np.zeros(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); P=co(o); deg=np.bincount(E.ravel(),minlength=len(P))[:,None]
    bd=np.zeros(len(P),bool); bd[cloth.boundary(o)]=True; w=np.ones(len(P)) if w is None else w; w=(w*(~bd))[:,None]
    for _ in range(n): A=np.zeros_like(P); np.add.at(A,E[:,0],P[E[:,1]]); np.add.at(A,E[:,1],P[E[:,0]]); P=P*(1-.6*w)+.6*w*A/deg
    cloth.put(o,P)
coat=bpy.data.objects['fin_coat']; flat(coat); shirt=coat.copy(); shirt.data=coat.data.copy(); common.link(shirt); shirt.name='mailshirt'
R=attr(shirt,'rest'); S=attr(shirt,'s',1); P=co(shirt); lsh=J('l-shoulder')[2]; chest=(S<0)*np.clip((P@f-(P[S<0]@f).mean())/.05,0,1); relax(shirt,22); relax(shirt,40,chest); cloth.put(shirt,co(shirt)+cloth.normals(shirt)*(np.where(S>0,.0056,.0065)+.002*chest)[:,None])
ed=cloth.boundary(shirt); nk=[i for i in ed if S[i]<0 and R[i,2]>nz-.06]; dn=np.min(np.linalg.norm(P[:,None]-P[nk][None],axis=2),axis=1); keep(shirt,(S<.385)&(dn>.012))
LA=np.linalg.norm(J('l-elbow')-J('l-shoulder'))+np.linalg.norm(J('l-hand')-J('l-elbow')); Sh=attr(shirt,'s',1); bd_=[i for i in cloth.boundary(shirt) if Sh[i]>.3]; Pq=co(shirt)
for i in bd_: X_='L' if (Pq[i]-np.array(B['neck01'][0]))@r<0 else 'R'; Pq[i]+=unit(np.array(B['lowerarm01.'+X_][0])-np.array(B['upperarm01.'+X_][0]))*(.392-Sh[i])*LA
cloth.put(shirt,Pq); sm_=mail('mail_shirt',p=.0062,brass_from=.385*LA+.3-.036,brass_to=.8); mat(shirt,sm_); subs(shirt,1); m=shirt.modifiers.new('thick','SOLIDIFY'); m.thickness=.003; m.offset=-1
red=C.get('coat_col',(.105,.009,.011)); cm=quilt(fabric.cotton('coat_cloth',red,dust=.30,trans=.04,sheen=.35,crease=.35)); S2=attr(coat,'s',1)
ed=cloth.boundary(coat); Pc=co(coat); Sc=attr(coat,'s',1); Rc=attr(coat,'rest'); k=loop_order(coat,{i for i in ed if Sc[i]<0 and Rc[i,2]>nz-.06 and dn[0]>=0 and np.linalg.norm(Rc[i]-[0,Rc[i,1],nz+.02])<.12}); Q=Pc[k]
keep(coat,((S2>.31)&(S2<.90))|((S2<0)&(dn<.05)&(dn>.008))); SC_=attr(coat,'s',1); cloth.put(coat,co(coat)-cloth.normals(coat)*(.006*np.clip((.43-SC_)/.05,0,1))[:,None]); mat(coat,cm); subs(coat,1); m=coat.modifiers.new('thick','SOLIDIFY'); m.thickness=.003; m.offset=-1
# hems of the mail sleeves: two rows of brass rings
gold=gun.brass('gold',True,1.3); goldp=gun.brass('gold_plain',False); le=gun.leather('strapleather',(.085,.030,.016)); st=steel('steel',(.36,.35,.335),.34,.6,dents=1); iron_=steel('hilt',(.34,.33,.32),.28,.2); thread=fabric.cotton('thread',(.55,.42,.22),dust=.1,trans=0,weave=.0004)
trim=fabric.cotton('trim',C.get('trim_col',(.055,.060,.125)),pattern=fabric.border(col=(.60,.40,.14),hi=.018,edge=.004,wide=.006),dust=.2,trans=0)
# ---------- standing collar of the quilted coat
c0=Q.mean(0); nd=unit(np.array(B['neck02'][0])-np.array(B['neck01'][0])); n=240; Q=cloth.ring(Q,n); kk=np.ones(9)/9
for _ in range(3):
    for i in range(3): Q[:,i]=np.convolve(np.r_[Q[-4:,i],Q[:,i],Q[:4,i]],kk,'valid')
hgt=C.get('collar',.031); prof=[(-.40,1.13,0),(-.15,1.05,0),(.0,1.03,.0),(.33,.985,0),(.66,.955,0),(1,.945,0),(1.04,.93,0),(1.0,.905,0),(.5,.915,0),(0,.95,0)]; CP=[]; NB=D[0][(D[2][:,2]>nz-.02)&(D[2][:,2]<nz+.10)&(np.abs(D[2][:,0])<.12)]
for h,s,_ in prof: CP.append(c0+(Q-c0)*s+nd*hgt*h)
CP=np.array(CP); ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([Q,Q[:1]]),axis=0),axis=1))]; hh=np.array([-.02,-.01,0,.015,.03,.044,.046,.05,.07,.09]); UV=np.stack([np.tile(ar,(len(prof),1)),np.tile(hh[:,None],(1,n+1))],-1); col=surf('collar',CP,UV,[0]*(len(prof)-1),[cm]); subs(col,2)
top=c0+(Q-c0)*.955+nd*hgt*.86; Nn=Q-c0; Nn-=nd*(Nn@nd)[:,None]; Nn/=np.linalg.norm(Nn,axis=1)[:,None]; fabric.ribbon('collartrim',top,Nn,.013,.0012,trim,off=.0025,closed=True,puff=.0010)
j=np.argmax(Q@unit(f-0*r)); 
for h in (.22,.62): dome(c0+(Q[j]-c0)*(1.0-.06*h)+nd*hgt*h+Nn[j]*.004,Nn[j],.0055,goldp,.8)
# bound neck edge of the mail
eb=cloth.boundary(shirt); Rs=attr(shirt,'rest'); Ss=attr(shirt,'s',1); Pn=co(shirt); Vn=cloth.normals(shirt); kn_=loop_order(shirt,{i for i in eb if Ss[i]<.1 and Rs[i,2]>nz-.09}); print('neck edge',len(kn_)); Qn=cloth.ring(Pn[kn_],200); Nn2=cloth.ring(Pn[kn_]+Vn[kn_]*.01,200)-Qn
for _ in range(5):
    for A in (Qn,Nn2):
        for i in range(3): A[:,i]=np.convolve(np.r_[A[-4:,i],A[:,i],A[:4,i]],np.ones(9)/9,'valid')
Nn2=np.array([unit(Vn[kn_][np.argmin(np.linalg.norm(Pn[kn_]-q,axis=1))]) for q in Qn])
for i in range(3): Nn2[:,i]=np.convolve(np.r_[Nn2[-7:,i],Nn2[:,i],Nn2[:7,i]],np.ones(15)/15,'valid')
Nn2/=np.linalg.norm(Nn2,axis=1)[:,None]; fabric.ribbon('mailneck',Qn-nd*.003,Nn2,.017,.003,le,off=.0025,closed=True,puff=.001); fabric.stitches('mailneck_s',np.vstack([Qn,Qn[:1]])-nd*.003,np.vstack([Nn2,Nn2[:1]]),thread,step=.005,ln=.003,off=.0066,r=.0004)
# ---------- mail skirt and sash
sk=bpy.data.objects['fin_skirt']; mat(sk,sm_); subs(sk,1); PS=co(sk); Pm=co(shirt); Sm=attr(shirt,'s',1); tors=Pm[Sm<0]; zsel=np.vstack([tors,PS[:360*12]]); cx=zsel[np.abs(zsel[:,2]-zw)<.02][:,:2].mean(0)
smt=fabric.cotton('sash_cloth',C.get('sash_col',(.022,.030,.085)),pattern=fabric.border(col=(.62,.40,.12),hi=.14,edge=.016,wide=.016),dust=.20,sheen=.5,rough=.6); sash=fabric.sash(zsel,zw,cx,dict(winds=[(.016,.095,.004,.03),(-.014,.085,.0085,-.05),(.004,.066,.013,.055)]),smt)
be=gun.brass('buckle',True); bq,bn=strap('belt',np.vstack([co(o) for o in sash]),np.array([cx[0],cx[1],zw-.012]),(.02,.05,1),.026,.0035,le,off=.002,thread=thread)
i=np.argmax((bq-bq.mean(0))@f); s,u,nn=frame(bq[i],bn[i]); a=np.linspace(0,2*np.pi,61); ex=.55; rx=np.sign(np.cos(a))*np.abs(np.cos(a))**ex*.021; ry=np.sign(np.sin(a))*np.abs(np.sin(a))**ex*.020; place([gun.tube('buckle',np.c_[rx,ry,np.full(61,.0095)],.0028,be,14),gun.tube('tongue',[(-.021,0,.0115),(0,0,.0125),(.024,0,.0118)],[.0024,.0022,.0015],goldp,12)],bq[i],s,u,nn)
j=np.argmax((bq-bq.mean(0))@(f*.75+r*.66)); no=up; base=bq[j]+no*.010; dirn=unit([bn[j][0],bn[j][1],0]); s=np.cross(no,dirn)
def outw(z): q=PS[np.abs(PS[:,2]-z)<.02]; d=q-base; k=np.abs(d@s)<.05; return max(0,(d[k]@dirn).max() if k.any() else 0)
for sd,(dx,ln) in enumerate(((-.012,.34),(.028,.28))):
    o=tail(base+s*dx,s,no,dirn,.115,ln,sd+3,smt,.14); V=co(o); zz=np.linspace(base[2]-.45,base[2],24); g=np.maximum.accumulate(np.array([outw(x) for x in zz])[::-1])[::-1]; V+=dirn*np.interp(V[:,2],zz,g)[:,None]*(V[:,2]<base[2]-.02)[:,None]; cloth.put(o,V)
t=np.linspace(0,6.6,40)[:,None]; gun.tube('knot',base+dirn*.022+.020*np.sin(t)*s+.017*np.cos(t)*no+np.linspace(-.004,.010,40)[:,None]*dirn,np.interp(np.linspace(0,1,40),[0,.5,1],[.010,.0145,.009]),smt,24)
# ---------- the plates (chahar-aina: breast and sides), laid on the mail
me=shirt.data; TB=BVHTree.FromPolygons(co(shirt).tolist(),[list(p.vertices) for p in me.polygons if max(attr(shirt,'s',1)[list(p.vertices)])<.12]) if False else None
S_=attr(shirt,'s',1); TB=BVHTree.FromPolygons(co(shirt).tolist(),[list(p.vertices) for p in me.polygons if S_[list(p.vertices)].max()<.10]); neck=np.array(B['neck01'][0]); axis=np.array([cx[0],cx[1],0])*.5+np.array([neck[0],neck[1],0])*.5
def outline(w,h,cor=.026,n=220,arch=0):
    """rectangle whose corners are cut in by quarter circles"""
    p=[]; q=np.linspace(0,1,14); x,y=w/2,h/2
    for sx,sy,a0 in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
        cx_,cy=sx*x,sy*y; an=np.pi*(1.5 if a0==0 else 0 if a0==1 else .5 if a0==2 else 1.)-q*np.pi/2; p+= [(cx_+cor*math.cos(t),cy+cor*math.sin(t)) for t in an]
    p=np.array(p); p[:,1]+=arch*(1-(p[:,0]/x)**2)*(p[:,1]>0); return cloth.ring(p,n)
TS=BVHTree.FromPolygons(co(shirt).tolist(),[list(p.vertices) for p in me.polygons if S_[list(p.vertices)].max()<0])
def plate(name,d,zc,w,h,arch=0,cor=.026,lift=.006,dome_=.006,xoff=0,T_=None):
    T_=T_ or TB; small=T_ is not TB
    d=unit(d); sx=np.cross(d,up); o0=axis+up*zc+sx*xoff; gx,gz=np.meshgrid(np.linspace(-w/2,w/2,31),np.linspace(-h/2,h/2,31)); dep=[]
    for x,z in zip(gx.ravel(),gz.ravel()): q=T_.ray_cast(Vector(o0+sx*x+up*z+d*.5),Vector(-d))[0]; dep.append((np.array(q)-o0)@d if q is not None else np.nan)
    dep=np.array(dep); dep[dep<.03]=np.nan; ok=~np.isnan(dep); X=(lambda x,z: np.stack([np.ones_like(x),x,z,x*x],-1)) if small else (lambda x,z: np.stack([np.ones_like(x),x,z,x*x,z*z,x*z,x**2*z,z**3],-1)); A=X(gx.ravel()/w,gz.ravel()/h); cf=np.linalg.lstsq(A[ok],dep[ok],rcond=None)[0]; res=(dep[ok]-A[ok]@cf); off=np.percentile(res,80 if small else 97)+lift
    if small: print('plate',name,np.round(np.where(ok,dep,np.nan).reshape(31,31)[::10,::10],3).tolist(),np.round(cf,3).tolist(),flush=True)
    dn_=lambda x,z: .0010*np.sin(x*61+1.3*np.sin(z*47))*np.sin(z*53+1.1*np.sin(x*39)+.7)-.0030*np.exp(-(((x-.031)/.014)**2+((z-.055)/.011)**2))-.0024*np.exp(-(((x+.040)/.011)**2+((z+.050)/.016)**2)); F=lambda x,z: X(x/w,z/h)@cf+off-(0 if small else .010)*(2*x/w)**2-(0 if small else .004)*np.abs(2*z/h)**3+dn_(x,z); O=outline(w,h,cor,240,arch); sz=[(1.,-.006,0),(1.012,-.002,0),(1.008,.0022,0),(.985,.0034,0),(.965,.0030,0),(.955,.0010,0),(.95,.0010,1),(.865,.0010,1),(.858,.0012,0),(.848,.0026,0),(.836,.0026,0),(.826,.0008,0),(.80,.0010,2),(.75,.001,2),(.70,.001,2),(.65,.001,2),(.60,.0010,2),(.5,.001,2),(.4,.0010,2),(.3,.001,2),(.2,.001,2),(.1,.001,2),(.001,.001,2)]
    # the mail is pressed flat under the plate
    Pw=co(shirt); q_=Pw-o0; x_=q_@sx; z_=q_[:,2]; d_=q_@d; lim=F(np.clip(x_,-w/2,w/2),np.clip(z_,-h/2,h/2))-.0035; ed_=np.maximum(np.maximum(np.abs(x_)-w/2,np.abs(z_)-h/2),0); k_=(d_>.02)&(S_<.12)&(ed_<.03)&(d_>lim+ed_*.55); Pw[k_]-=d*((d_-lim-ed_*.55)[k_])[:,None]; cloth.put(shirt,Pw)
    P=[];UV=[];al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([O,O[:1]]),axis=0),axis=1))]
    ins=lambda t: O*[max(.0005,1-(1-t)*min(w,h)/w*1.0),max(.0005,1-(1-t)*min(w,h)/h*1.0)] if t>.6 else O*[max(.0005,1-(.4)*min(w,h)/w),max(.0005,1-.4*min(w,h)/h)]*(t/.6)
    for t,z,mi in sz: q=ins(t); x,y=q[:,0],q[:,1]; bul=dome_*(1-np.clip((x/w*2)**2,0,1))*(1-np.clip((y/h*2)**2,0,1)); P.append(o0+sx*x[:,None]+up*y[:,None]+d*(F(x,y)+z+bul)[:,None]); UV.append(np.c_[al,np.full(len(al),t*min(w,h)/2)])
    o=surf(name,np.array(P),np.array(UV),[z[2] for z in sz[1:]],[goldp,gold,st]); 
    P=np.array(P); Oi=np.linspace(0,240,29)[:-1].astype(int)
    N=np.cross(np.roll(P[6],-1,0)-P[6],P[7]-P[6]); N/=np.linalg.norm(N,axis=1)[:,None]; N*=np.sign(N@d)[:,None]
    for i in Oi: dome((P[6][i]+P[7][i])/2,N[i],.0026,goldp,.7)
    return lambda x,z: o0+sx*x+up*z+d*(F(np.array(x),np.array(z))+.003)
zt=neck[2]; pz=(zw+.075+zt-.055)/2; ph=(zt-.055)-(zw+.075); side=C.get('sideplate',74)
rot=lambda v_,deg: np.array([v_[0]*math.cos(math.radians(deg))-v_[1]*math.sin(math.radians(deg)),v_[0]*math.sin(math.radians(deg))+v_[1]*math.cos(math.radians(deg)),0])
PW=C.get('pw',.186)
F0=plate('breastplate',f,pz,PW,ph,cor=.028); 
def rosette(FF,x0,z0,R_):
    nn_=C.get('petals',8); a=np.linspace(0,2*np.pi,161)[:-1]; P=[];UV=[]; pt=np.abs(np.cos(a*nn_/2))**.6
    for t,h in ((1.03,-.001),(1.03,.0012),(.97,.0022),(.80,.0020),(.62,.0012),(.40,.0030),(.36,.0014),(.30,.0014),(.27,.0042),(.15,.0062),(.001,.0068)):
        rr=R_*t*((.80+.20*pt) if t>.5 else 1); x=x0+rr*np.cos(a); z=z0+rr*np.sin(a); P.append(FF(x,z)-f*.003+f*h+f*.006*(1-(z0/(ph/2))**2)); UV.append(np.c_[np.linspace(0,2*np.pi*R_,161),np.full(161,t*R_)])
    P=[np.array(p) if p.ndim==2 else p for p in P]; surf('rosette',np.array(P),np.array(UV),[1,0,1,1,0,0,1,0,0,0],[goldp,gold])
_F=F0; F0=lambda x,z: _F(x,z)
def Fv(x,z): return np.array([_F(float(p),float(q)) for p,q in zip(np.ravel(x),np.ravel(z))])
rosette(Fv,0.,.0,.034)
FL=plate('sideplateL',rot(f,side),pz-.045,.105,ph*.60,cor=.018,dome_=.002,T_=TS); FR=plate('sideplateR',rot(f,-side),pz-.045,.105,ph*.60,cor=.018,dome_=.002,T_=TS)
def lay(name,p,q,w=.019,n=40,cen=None):
    """a strap from p to q over the mail"""
    c=np.array([axis[0],axis[1],0]); Q=[];N=[]
    for t in np.linspace(0,1,n):
        if cen is None: x=p*(1-t)+q*t; c_=np.array([c[0],c[1],x[2]])
        else: x=p*(1-t)+q*t; c_=cen
        d=unit((unit(p-c_)*(1-t)+unit(q-c_)*t)); h=TB.ray_cast(Vector(c_+d*.5),Vector(-d)); y=np.array(h[0]) if h[0] is not None else x; k=min(t,1-t)*8; y=c_+d*max((y-c_)@d+.001,((p-c_)@d*(1-t)+(q-c_)@d*t)-.004 if k<1 else 0); Q.append(y); N.append(d)
    Q=np.array(Q);N=np.array(N)
    for _ in range(3):
        for A in (Q,N): A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4
    fabric.ribbon(name,Q,N,w,.003,le,off=.001,nu=11); B_=np.cross(N,np.gradient(Q,axis=0)); B_/=np.linalg.norm(B_,axis=1)[:,None]
    for e_ in (-1,1): fabric.stitches(name+'s%d'%e_,Q+B_*e_*(w*.5-.003),N,thread,step=.005,ln=.0032,off=.0044,r=.00035)
    i=n//2; s,u,nn=frame(Q[i],N[i]); tt=np.linspace(0,2*np.pi,41); sgn=np.gradient(Q,axis=0)[i]; ang=math.atan2(sgn@u,sgn@s); bx=np.sign(np.cos(tt))*np.abs(np.cos(tt))**.5*.0105; by=np.sign(np.sin(tt))*np.abs(np.sin(tt))**.5*(w*.5+.003); place([gun.tube('sbk',np.c_[bx*math.cos(ang)-by*math.sin(ang),bx*math.sin(ang)+by*math.cos(ang),np.full(41,.0055)],.0017,goldp,10)],Q[i],s,u,nn)
for sg,FF in ((1,FL),(-1,FR)):
    for dz in (.045,-.035): lay('ps%d%g'%(sg,dz),F0(sg*-(PW/2-.008),dz-.045),FF(sg*.045,dz))
    c=np.array([axis[0],axis[1],zt-.14])-np.cross(f,up)*sg*.080; a0=F0(-sg*(PW/2-.028),ph/2-.012); b0=c-f*.12+up*.03; lay('sh%d'%sg,a0,b0,.024,70,cen=c)
# ---------- the mail curtain and the helmet
av=bpy.data.objects['fin_curtain']; U=attr(av,'flat'); li=np.zeros(len(av.data.loops),int); av.data.loops.foreach_get('vertex_index',li); av.data.uv_layers.new(name='UVMap').data.foreach_set('uv',U[li][:,:2].astype('f').ravel()); relax(av,2); mat(av,mail('mail_curtain',p=.0056,brass_from=float(U[:,1].max())-.021)); subs(av,1); m=av.modifiers.new('thick','SOLIDIFY'); m.thickness=.0028; m.offset=0
nr=288; ph_=np.linspace(0,2*np.pi,nr,endpoint=False); htop=H['top']-H['zf']+.012; RG=[]; ut=[]; mi=[]
def ringat(s,out): 
    base_=q_helm.rim(H,ph_,out); c=np.array([0,H['yc'],0]); k=math.cos(s*math.pi/2)**.86 if s<1 else 0.; z=base_[:,2]*(1-min(1,s*1.4))+ (H['zf'])*min(1,s*1.4); p=np.c_[(base_[:,0])*k,(base_[:,1]-H['yc'])*k+H['yc'],z+htop*(math.sin(s*math.pi/2)**1.02)]; return p
fl=lambda s: .0016*np.clip((s-.24)/.1,0,1)*np.clip((.95-s)/.15,0,1)*np.abs(np.sin(ph_*12))**.7
seq=[(0,.0005,0),(0,.0045,0),(.012,.0060,0),(.030,.0060,0),(.040,.0042,1),(.150,.0038,1),(.160,.0058,0),(.180,.0058,0),(.190,.0034,2)]+[(x,.0034,2) for x in np.linspace(.21,.93,40)]+[(.94,.0034,0),(.945,.0055,0),(.97,.0055,0),(.985,.006,0)]
for s,o_,mi_ in seq: RG.append(ringat(s,o_+fl(s))); ut.append(s*.19); mi.append(mi_)
RG=np.array(RG); al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([RG[4],RG[4][:1]]),axis=0),axis=1))]; UV=np.stack([np.tile(al,(len(seq),1)),np.tile(np.array(ut)[:,None],(1,nr+1))],-1); hs=steel('helmsteel',(.47,.46,.445),.26,.5); hl=surf('helmet',at(RG.reshape(-1,3)).reshape(RG.shape),UV,mi[1:],[goldp,gold,hs])
tp=np.array([0,H['yc'],H['zf']+htop]); zz=np.array([-.004,.0,.004,.008,.012,.018,.024,.030,.036,.044,.060,.080,.094]); rr=np.array([.020,.019,.013,.0085,.0075,.0105,.0125,.0105,.0065,.0060,.0045,.0028,.0004]); a=np.linspace(0,2*np.pi,40,endpoint=False); S3=[at(np.c_[tp[0]+q*np.cos(a),tp[1]+q*np.sin(a),np.full(40,tp[2]+z*.62)]) for z,q in zip(np.interp(np.linspace(0,12,61),range(13),zz),np.interp(np.linspace(0,12,61),range(13),rr))]; gun.loft('finial',S3,goldp)
# padded lining that shows under the rim, studs along the band
pr=[at(q_helm.rim(H,ph_,o_,z_)) for o_,z_ in ((-.001,.004),(.001,-.001),(-.001,-.0055),(-.006,-.0065),(-.010,-.002),(-.010,.008))]; UV=np.stack([np.tile(al,(6,1)),np.tile(np.array([0,.004,.008,.012,.016,.02])[:,None],(1,nr+1))],-1); lin=surf('lining',np.array(pr),UV,[0]*5,[quilt(fabric.cotton('lining_cloth',(.030,.026,.040),dust=.2,trans=0))]); subs(lin,1)
for i in range(0,nr,12): p=at(RG[5][i]*.45+RG[4][i]*.55); n_=M[:3,:3]@np.array([math.sin(ph_[i]),-math.cos(ph_[i]),.1]); dome(p,n_,.0032,goldp,.75)
# two sockets with short dark plumes
def plume(phi,lean,seed):
    k=np.argmin(np.abs(ph_-phi%(2*np.pi))); p=RG[7][k]; n_=np.array([math.sin(phi),-math.cos(phi),0]); q0=p+n_*.004-[0,0,.018]; q=np.array([q0,q0+[0,0,.02]+n_*.001,q0+[0,0,.052]+n_*.004]); gun.tube('socket',at(gun.spline(q,20)),np.interp(np.linspace(0,1,20),[0,.05,.1,.5,.8,.9,1],[.003,.0055,.0045,.0045,.0050,.0068,.0062]),goldp,20)
    rng=np.random.default_rng(seed); nn=2600; t=np.linspace(0,1,14); base_=q[-1]; ln=.115; th=rng.uniform(0,1,nn)**.8; axp=lambda t: base_+np.stack([lean*.030*t**2,.045*t**2,ln*(t-.18*t**2)],-1); root=axp(th); side_=rng.choice([-1,1],nn); L_=.024*np.sin(np.pi*np.clip(th*.86+.14,0,1))**.7*rng.uniform(.7,1.1,nn)+.002; d=np.c_[side_*.75,rng.normal(.15,.30,nn),np.full(nn,.75)]; d/=np.linalg.norm(d,axis=1)[:,None]; Q=root[:,None]+d[:,None]*(L_[:,None]*t[None])[...,None]+np.array([0,.3,-.9])[None,None]*(L_[:,None]*t[None]**2.2*.45)[...,None]; hair.curves('plume%d'%seed,at(Q.reshape(-1,3)).reshape(Q.shape),.00016,PM,.3); gun.tube('quill%d'%seed,at(axp(np.linspace(0,1,20))),np.linspace(.0011,.0003,20),PM,6)
PM=skin.NT(bpy.data.materials.new('plume')); PM.out(PM.add('ShaderNodeBsdfPrincipled',{'Base Color':(.030,.010,.012),'Roughness':.5,'Sheen Weight':.4})); PM=PM.m
if C.get('plumes',False): plume(math.radians(-40),-1,1); plume(math.radians(40),1,2)
# ---------- her braid, over the left shoulder
def braid():
    l=-r; AB=BVHTree.FromPolygons(np.vstack([co(shirt)]).tolist(),[list(p.vertices) for p in shirt.data.polygons]); nk_=np.array(B['neck01'][0]); w=C.get('braid',[(.035,-.075,.075),(.062,-.035,.045),(.082,.020,.010),(.100,.060,-.050),(.112,.080,-.110),(.118,.090,-.180),(.120,.095,-.255)]); P=gun.spline([tuple(nk_+l*a+f*b_+up*c) for a,b_,c in w],160); O=[]
    for p in P:
        h,n_,_,_=AB.find_nearest(Vector(p)); h=np.array(h); n_=np.array(n_); q=unit(p-h) if (p-h)@n_>0 else n_; O.append(np.r_[h+n_*.0135,n_])
    O=np.array(O); k=np.ones(13)/13
    for c in range(6): O[:,c]=np.convolve(np.r_[np.full(6,O[0,c]),O[:,c],np.full(6,O[-1,c])],k,'valid')
    Q=O[:,:3]; N=O[:,3:]; N/=np.linalg.norm(N,axis=1)[:,None]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X=np.cross(N,T); X/=np.linalg.norm(X,axis=1)[:,None]; rng=np.random.default_rng(3); dk=bpy.data.materials['q_dark']; tp=np.interp(d/d[-1],[0,.75,1],[1,.82,.60]); pit=.056
    for j in range(3):
        a=2*np.pi*(d/pit+j/3); C0=Q+X*(.0105*np.sin(a)*tp)[:,None]+N*(.0050*np.sin(2*a)*tp)[:,None]; m_=1500; rr=.0078*np.sqrt(rng.random(m_)); an=rng.random(m_)*6.28; tw=an[:,None]+d[None]*22; loose=1+rng.exponential(.10,m_)[:,None]; H_=C0[None]+(X[None]*(np.cos(tw)*rr[:,None]*loose*tp[None])[...,None]+N[None]*(np.sin(tw)*rr[:,None]*loose*tp[None]*.8)[...,None]); hair.curves('braid%d'%j,H_[:,::2],rng.uniform(.00005,.00008,m_),dk,.9)
    m_=260; rr=.017*np.sqrt(rng.uniform(.6,1,m_)); i0=rng.integers(4,140,m_); an=rng.random(m_)*np.pi; st=Q[i0]+X[i0]*(np.cos(an)*rr)[:,None]+N[i0]*(np.sin(an)*rr*.7)[:,None]; hair.curves('fly',hair.grow(st,hair.norm(X[i0]*np.cos(an)[:,None]+N[i0]*np.sin(an)[:,None]),T[i0],rng.uniform(.008,.03,m_),rng,10,.45,.08,.2),.00003,dk,.3)
    e0=Q[-1]; t_=T[-1]; gun.tube('tie',np.array([e0-t_*.010,e0-t_*.006,e0+t_*.004,e0+t_*.008]),[.0085,.0100,.0100,.0085],trim,24); m_=1500; rr=.007*np.sqrt(rng.random(m_)); an=rng.random(m_)*6.28; dd=X[-1]*np.cos(an)[:,None]+N[-1]*np.sin(an)[:,None]; hair.curves('tuft',hair.grow(e0+dd*rr[:,None],np.tile(t_,(m_,1)),hair.norm(t_+dd*.10),rng.uniform(.03,.06,m_),rng,12,.5,.03,.1,gravity=.2),.00006,dk,.3)
braid()
# ---------- arm guards and bangles
CO=co(coat); SO=attr(coat,'s',1)
def guard(S_):
    el=np.array(B['lowerarm01.'+S_][0]); w=np.array(B['wrist.'+S_][0]); sh=np.array(B['upperarm01.'+S_][0]); u=unit(w-el); ln=np.linalg.norm(w-el); q=CO[(SO>.55)&(((CO@r)>(axis@r))==(S_=='R'))]; t=(q-el)@u/ln; T=np.linspace(.12,.80,18); cen=[];rad=[]; out_=el-sh; out_=unit(out_-u*(out_@u)); sd=np.cross(u,out_)
    for x in T: k=np.abs(t-x)<.05; p=q[k]-el; p=p-u*(p@u)[:,None]; c=(p.max(0)+p.min(0))/2; cen.append(c); rad.append(np.percentile(np.linalg.norm(p-c,axis=1),74))
    cen=np.array(cen); pc=[np.polyfit(T,cen[:,i],1) for i in range(3)]; pr_=np.polyfit(T,rad,2); n=160; an=np.linspace(0,2*np.pi,n,endpoint=False)
    def pt(x,ang,o_): c=np.stack([np.polyval(pc[i],x) for i in range(3)],-1); R_=np.polyval(pr_,np.clip(x,.10,.82))+.0020+o_; return el+c+u*(x*ln)[...,None]+(np.cos(ang)*R_)[...,None]*out_+(np.sin(ang)*R_)[...,None]*sd
    a0=(an+np.pi)%(2*np.pi)-np.pi; start=.17-.20*np.exp(-(np.abs(a0)/.90)**3); end=.845+0*an
    row=[(0,-.004,0),(-.004,.0005,0),(.0,.0030,0),(.018,.0030,0),(.026,.0012,1),(.115,.0012,1),(.124,.0028,0),(.140,.0028,0),(.148,.0010,2)]+[(x,.0010+.0004*0,2) for x in np.linspace(.17,.83,16)]+[(.852,.0010,0),(.860,.0028,0),(.876,.0028,0),(.885,.0012,1),(.965,.0012,1),(.974,.0030,0),(.996,.0030,0),(1.0,.0005,0),(.998,-.004,0)]
    P=np.array([pt(start*(1-s)+end*s,an,o_) for s,o_,_ in row]); al=np.r_[0,np.cumsum(np.full(n,2*np.pi*.045/n))]; UV=np.stack([np.tile(al,(len(row),1)),np.tile(np.array([x[0] for x in row])[:,None]*ln*.7,(1,n+1))],-1); surf('guard'+S_,P,UV,[x[2] for x in row[1:]],[goldp,gold,st])
    for s in (.36,.68):   # straps with small buckles
        k=pt(np.full(n,start.max()*(1-s)+.845*s),an,.0016); N_=np.cos(an)[:,None]*out_+np.sin(an)[:,None]*sd; fabric.ribbon('gs%s%g'%(S_,s),k,N_,.016,.0026,le,off=.0006,closed=True,nu=11)
        for j in (int(n*C.get('gbk',.22)),int(n*(1-C.get('gbk',.22)))): bt=np.cross(N_[j],u); tt=np.linspace(0,2*np.pi,41); bx=np.sign(np.cos(tt))*np.abs(np.cos(tt))**.5*.009; by=np.sign(np.sin(tt))*np.abs(np.sin(tt))**.5*.0105; gun.tube('gb',k[j]+N_[j]*.0048+bt*bx[:,None]+u*by[:,None],.0016,goldp,10)
    for x in np.linspace(0,2*np.pi,17)[:-1]: a_=np.array([x]); i=int(x/(2*np.pi)*n); dome(pt(np.array([start[i]*(1-.07)+.845*.07]),a_,.0012)[0],np.cos(x)*out_+np.sin(x)*sd,.0024,goldp,.7)
    # bangles, loose on the bare wrist
    bp=D[0]; Rr=D[2]; h=wr['l' if S_=='L' else 'r'][0]; rng=np.random.default_rng(7 if S_=='R' else 9)
    for i,(x,th,mt) in enumerate(((.895,.0021,goldp),(.914,.0016,gold2),(.931,.0021,goldp),(.950,.0016,goldp))):
        c=el+u*(x*ln); p=bp[(np.abs((bp-c)@u)<.006)&(np.linalg.norm(bp-c,axis=1)<.06)]; p=p-c; p=p-u*(p@u)[:,None]; m_=(p.max(0)+p.min(0))/2; X=(p-m_)@out_; Y=(p-m_)@sd; ra=max(np.abs(X).max(),np.abs(Y).max())+.0035; an2=np.linspace(0,2*np.pi,97); tl=rng.normal(0,.10,2); drop=-up+u*(up@u); drop=drop/max(.2,np.linalg.norm(drop)); w_=np.cos(an2)[:,None]*out_*ra+np.sin(an2)[:,None]*sd*ra; gun.tube('bangle%s%d'%(S_,i),c+m_+drop*.0022+w_+u*(w_@out_*tl[0]+w_@sd*tl[1])[:,None],th*(1+.12*np.sin(an2*24)*(i==1)),mt,14)
gold2=gun.brass('gold_bangle',False); guard('R'); guard('L')
# ---------- the talwar in her right hand
gc,ga=(np.array(x) for x in I['gR']); ga=unit(ga+np.array(C.get('swordtilt',(0,0,0)))); tw_=math.radians(float(os.environ.get('TW',C.get('bladeturn',-17)))); fr=unit(f-ga*(f@ga)); fr=fr*math.cos(tw_)+np.cross(ga,fr)*math.sin(tw_); sw=np.cross(ga,fr)     # fr: the edge looks forward
W=lambda x,y,z: gc+fr*np.asarray(x)[...,None]+sw*np.asarray(y)[...,None]+ga*np.asarray(z)[...,None]
def ell(rx,ry,n=40): a=np.linspace(0,2*np.pi,n,endpoint=False); return rx*np.cos(a),ry*np.sin(a)
S4=[]
for z in np.linspace(-.052,.052,30): k=z/.052; q=ell(.0125+.0045*(1-k*k)**1.5,.0100+.0030*(1-k*k)**1.5); S4.append(W(q[0],q[1],np.full(40,z)))
gun.loft('grip',S4,gold)
S4=[W(ell(ra,ra)[0],ell(ra,ra)[1],np.full(40,z)) for ra,z in ((.010,-.050),(.030,-.0535),(.0355,-.055),(.0365,-.057),(.0355,-.059),(.028,-.061),(.0145,-.0635),(.013,-.066),(.0135,-.069),(.010,-.074),(.004,-.077),(.0005,-.078))]; gun.loft('pommel',S4,gold)
x=np.linspace(-1,1,41); S4=[]
for k in x: q=ell(.0075-.0025*abs(k)**2+.0035*np.exp(-((abs(k)-.92)/.10)**2),.0072-.002*abs(k)**2+.0035*np.exp(-((abs(k)-.92)/.10)**2)); S4.append(W(np.full(40,k*.043),q[0],.058+q[1]+.004*k*k))
gun.loft('guardbar',S4,gold); S4=[]
for z,w_ in ((.036,.003),(.046,.010),(.060,.012),(.074,.009),(.086,.003)): q=ell(w_,.0085-.0025*abs(z-.06)/.025); S4.append(W(q[0],q[1],np.full(40,z)))
gun.loft('langet',S4,gold); bow=gun.spline([(.041,0,.058),(.056,0,.040),(.058,0,.005),(.049,0,-.030),(.036,0,-.050)],50); gun.tube('bow',W(bow[:,0],bow[:,1],bow[:,2]),np.interp(np.linspace(0,1,50),[0,.5,1],[.0038,.0030,.0042]),gold,14)
LB=.76; m_=140; prof=np.array([(1,0),(.80,.22),(.45,.42),(.0,.50),(-.45,.50),(-.62,.50),(-.66,.36),(-.86,.40),(-.97,.42),(-1,.30),(-1,-.30),(-.97,-.42),(-.86,-.40),(-.66,-.36),(-.62,-.50),(-.45,-.50),(0,-.50),(.45,-.42),(.80,-.22)]); S5=[];UVb=[]
for t in np.linspace(0,1,m_): wd=np.interp(t,[0,.6,.80,.93,.98,1],[.0165,.0148,.0150,.0105,.0050,.0004]); tk=np.interp(t,[0,.7,1],[.0062,.0040,.0012]); cv=-.115*t**2.1+.004*np.sin(t*3.1); S5.append(W(cv+prof[:,0]*wd-(1-wd/.0165)*.010*(t>.8),prof[:,1]*tk,np.full(len(prof),.064+t*LB)))
bl=steel('blade',(.56,.56,.57),.15,.45,age=.10); o=surf('blade',np.array(S5),np.zeros((m_,len(prof)+1,2)),[0]*(m_-1),[bl]); o.data.shade_flat(); 
for p in o.data.polygons: p.use_smooth=True
o.data.set_sharp_from_angle(angle=math.radians(24))
# ---------- the scabbard in her left hand
lc,la_=(np.array(x) for x in I['gL']); la_=unit(la_); fb=unit(-f-la_*(-f@la_)); sb=np.cross(la_,fb); vel=fabric.cotton('velvet',(.10,.010,.014),dust=.25,trans=0,sheen=.9,crease=.15); S6=[];Kc=[]; Ts=np.linspace(0,1,120)
for t in Ts: z=.115-t*.86; g=1.10 if t<.085 or t>.90 or .24<t<.275 or .40<t<.435 else 1.; q=ell(.0205*g*np.interp(t,[0,.8,1],[1,.88,.45]),.0100*g*np.interp(t,[0,1],[1,.75])); cv=.10*np.clip(t-.05,0,1)**2; S6.append(lc+fb*(q[0]+cv)[:,None]+sb*q[1][:,None]+la_*z); Kc.append(1 if g>1 else 0)
S6=np.array(S6); a=np.linspace(0,.098,41); surf('scabbard',S6,np.stack([np.tile(a,(120,1)),np.tile((Ts*.86)[:,None],(1,41))],-1),Kc[1:],[vel,gold])
for o in list(sc.objects):
    if o.name in ('body','rig'): bpy.data.objects.remove(o)
sc['eye']=e.tolist(); man=bpy.data.collections.new('man'); sc.collection.children.link(man); bpy.context.view_layer.update()
for o in list(sc.collection.objects): man.objects.link(o); sc.collection.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=common.TMP+'q.blend',compress=True); print('saved',round(time.time()-t0))
