"""Stage 2: skin, eyes, hair, turban, sewing, leather, gun, light, cameras -> <tmp>/<man>.blend"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, json, math, time
import numpy as np
from mathutils import Vector
import kit, blow, common, skin, hair, fabric, gun, world, men, cloth, mh
who=(sys.argv[1:] or ['gunner'])[0]; C=men.MEN[who]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=common.TMP+who+'_1.blend',use_scripts=False)
sc=bpy.context.scene; I=json.loads(sc['info']); B=json.loads(sc['bones']); L=I['L']; G=I['G']; M=np.array(I['head']); zw=I['zw']; H=M[:3,:3]
at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]
TM=os.environ.get('T'); SM=None
if TM: import anim; SM=anim.state(who,float(TM)); C={**C,'shape':{**C['shape'],'targets':{**C['shape']['targets'],**SM['shape']}}}      # one moment of the film
# the face may have been changed since the cloth was simulated: put the new shape through the same pose
v0=mh.shape(**C['shape']); bo=bpy.data.objects['body']; bo.hide_viewport=False; cloth.put(bo,v0[:13380]); bo.data.attributes['rest'].data.foreach_set('vector',v0[:13380].astype('f').ravel())
for m in list(bo.modifiers):
    if m.type!='ARMATURE': bo.modifiers.remove(m)
rg=bpy.data.objects['rig']; rg.hide_viewport=False; bpy.context.view_layer.update()
if SM:
    import pose as ps_; q_=[(p.name,p.rotation_quaternion.copy(),p.location.copy()) for p in rg.pose.bones]; rg.animation_data_clear(); [(setattr(rg.pose.bones[n_],'rotation_quaternion',r_),setattr(rg.pose.bones[n_],'location',l_)) for n_,r_,l_ in q_]; PP=ps_.Poser(rg)
    for b_,k_ in (('neck01',.25),('neck02',.25),('head',.5)): PP.axis(b_,(0,0,1),SM['turn']*k_); PP.axis(b_,(1,0,0),SM['nod']*k_); PP.axis(b_,(0,1,0),SM['tilt']*k_)
    ps_.up(); hd_=rg.pose.bones['head']; M=np.array(hd_.matrix@hd_.bone.matrix_local.inverted()); H=M[:3,:3]
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); ev=bo.evaluated_get(dg).to_mesh(); a_=np.zeros(13380*3); ev.vertices.foreach_get('co',a_); cloth.put(bpy.data.objects['fin_body'],a_.reshape(-1,3)); bpy.data.objects['fin_body'].data.attributes['rest'].data.foreach_set('vector',v0[:13380].astype('f').ravel()); import body as body_; L={k:(x.tolist() if hasattr(x,'tolist') else float(x)) for k,x in body_.landmarks(v0).items()}
ob={k:bpy.data.objects['fin_'+k] for k in ('body','coat','skirt','trousers')}
for o in ob.values(): o.hide_render=False
def mat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def subs(o,n): m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=n
co=lambda o: cloth.coords(o)
def attr(o,n,k=3): a=np.zeros(len(o.data.vertices)*k,'f'); o.data.attributes[n].data.foreach_get('vector' if k==3 else 'value',a); return a.reshape(-1,3) if k==3 else a
# ---- skin and eyes
b=ob['body']; mat(b,skin.skin(**C['skin'])); D=hair.dense(b); em=skin.eye_material(C.get('iris',(.050,.021,.009)))
tgt=np.array([G['x'],-60,G['z']-C.get('gaze',9.)])   # a little lower than the true line: the iris stands free between the lids
BL=C.get('stance')=='blow'; ST=C.get('stance')=='stand'
if ST: tgt=np.array(G['gaze'])
if BL: mid_=(at(L['leye'])+at(L['reye']))/2; tgt=mid_+(np.array(G['ember'])+[0,0,.006]-mid_)*40      # both eyes look past the glow, else he squints
if SM:
    mid_=(at(L['leye'])+at(L['reye']))/2; g_=SM['gaze']; far=mid_+np.array(SM['look'])*(40 if BL else 1); a_=tgt-mid_ if BL else np.array(SM['horse'])-mid_; b_=far-mid_; ra,rb=np.linalg.norm(a_),np.linalg.norm(b_); d_=a_/ra*(1-g_)+b_/rb*g_; tgt=mid_+d_/np.linalg.norm(d_)*(ra**(1-g_)*rb**g_)
for k in 'lr': c=at(L[k+'eye']); skin.make_eye('eye_'+k,c,L[k+'eyeR'],tgt-c,em)
hair.face_hair(D,L,M,C['hair']); print('hair',round(time.time()-t0),flush=True)
# hide the body under the clothes
import bmesh
bm=bmesh.new(); bm.from_mesh(b.data); la=bm.verts.layers.float_vector['rest']; nz=cloth.J(v0,'neck')[2]; wr={s:(cloth.J(v0,f'{s}-hand'),cloth.J(v0,f'{s}-elbow')) for s in 'lr'}
def hidden(p):
    s='l' if p[0]>0 else 'r'; h,e=wr[s]; u=(h-e)/np.linalg.norm(h-e); a=(p-h)@u
    if abs(p[0])>.25: return a<-.035
    return .13<p[2]<nz-.055
kill=[f for f in bm.faces if all(hidden(np.array(v[la])) for v in f.verts)]; bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(b.data); bm.free(); subs(b,2)
if BL or ST: import hands; hands.detail(b,B,1. if BL else .5)
# ---- cloth pictures on the coat
coat=ob['coat']; R=attr(coat,'rest'); S=attr(coat,'s',1); me=coat.data; n=len(me.loops); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); uv=np.zeros((n,2)); J=lambda k: cloth.J(v0,k)
th=np.arctan2(R[:,0],-(R[:,1]+.02))*.155; U=np.c_[th,R[:,2]]; per=np.full(len(R),2*math.pi*.155)
for s in 'lr':
    a,e,h=J(s+'-shoulder'),J(s+'-elbow'),J(s+'-hand'); u0=(e-a)/np.linalg.norm(e-a); w=(S>-.5)&((R[:,0]>0)==(s=='l'))&((R-a)@u0>.035); q=R[w]; ss,l1,l2,u1,u2=cloth.limb_s(q,a,e,h); k=np.clip((ss-l1+.06)/.12,0,1)[:,None]; k=k*k*(3-2*k); ax=u1*(1-k)+u2*k; ax/=np.linalg.norm(ax,axis=1)[:,None]; cen=np.where((ss>l1)[:,None],e+(ss-l1)[:,None]*u2,a+ss[:,None]*u1); r=q-cen; r=r-ax*(r*ax).sum(1)[:,None]; up=np.cross(ax,[0,1.,0]); up/=np.linalg.norm(up,axis=1)[:,None]; sd=np.cross(ax,up); an=np.arctan2((r*sd).sum(1),(r*up).sum(1)); U[w]=np.c_[an*.0538,ss+.3]; per[w]=2*math.pi*.0538
lp=U[li]; 
for p in me.polygons:
    ix=list(p.loop_indices); r0=lp[ix[0],0]; pr=per[li[ix[0]]]
    for i in ix[1:]: lp[i,0]-=pr*round((lp[i,0]-r0)/pr)
    if S[li[ix]].min()<0<=S[li[ix]].max(): pass
(me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data.foreach_set('uv',lp.astype('f').ravel())
cm=fabric.cotton('coat_cloth',C['coat_col'],pattern=fabric.PATTERNS[C.get('pattern',('stripes',{}))[0]](**C.get('pattern',('stripes',{}))[1]),dust=.55,dye='dye_c'); mat(coat,cm); mat(ob['skirt'],cm); subs(coat,1); subs(ob['skirt'],1)
tm=fabric.cotton('trouser_cloth',C.get('trouser_col',(.56,.50,.40)),pattern=None,dust=.8); t=ob['trousers']; q=attr(t,'rest'); tu=np.c_[np.arctan2(q[:,0]-np.sign(q[:,0])*.16,-q[:,1])*.07,q[:,2]]; li2=np.zeros(len(t.data.loops),int); t.data.loops.foreach_get('vertex_index',li2); (t.data.uv_layers.get('UVMap') or t.data.uv_layers.new(name='UVMap')).data.foreach_set('uv',tu[li2].astype('f').ravel()); mat(t,tm); subs(t,1)
for o in (coat,ob['skirt'],t): m=o.modifiers.new('thick','SOLIDIFY'); m.thickness=.0011; m.offset=-1; o.modifiers.move(len(o.modifiers)-1,0)
# ---- borders, seams, stitches
trim=fabric.cotton('trim',C.get('trim_col',(.30,.045,.028)),pattern=fabric.border(col=(.60,.42,.17),hi=.018,edge=.004,wide=.006),dust=.4,trans=0); thread=fabric.cotton('thread',(.62,.52,.36),dust=.2,trans=0,weave=.0004)
OC=fabric.OnCloth(coat); P=co(coat)
def on(path,closed=False,smooth=2):
    q=[OC.at(p) for p in path]; Q=np.array([a for a,_ in q]); N=np.array([b for _,b in q]); k=np.array([1,2,3,2,1])/9
    for _ in range(smooth):
        for A in (Q,N):
            for c in range(3):
                if closed: A[:,c]=np.convolve(np.r_[A[-2:,c],A[:,c],A[:2,c]],k,'valid')
                else: A[2:-2,c]=np.convolve(A[:,c],k,'valid')
    N/=np.linalg.norm(N,axis=1)[:,None]; return Q,N
def loop_order(o,sel):
    adj={}
    from collections import Counter
    c=Counter(e for p in o.data.polygons for e in p.edge_keys)
    for (a,d),n in c.items():
        if n==1 and a in sel and d in sel: adj.setdefault(a,[]).append(d); adj.setdefault(d,[]).append(a)
    s=next(iter(adj)); o_=[s]; pv=None
    while True:
        x=[y for y in adj[o_[-1]] if y!=pv]; pv=o_[-1]
        if not x or x[0]==s: break
        o_.append(x[0])
    return o_
ed=cloth.boundary(coat); VN=cloth.normals(coat)
for s in 'lr':
    k=loop_order(coat,{i for i in ed if S[i]>.8 and (R[i,0]>0)==(s=='l')}); Q=P[k]; N=VN[k]; ax=(np.array(B['lowerarm01.'+s.upper()][0])-np.array(B['wrist.'+s.upper()][0])); ax/=np.linalg.norm(ax); 
    if ST:      # a calm edge at the wrist as well, the cloth flat and short under the band
        from scipy.spatial import cKDTree as KD_; Q=Q.copy(); N=N.copy()
        for _ in range(5):
            for Z_ in (Q,N): Z_[:]=(np.roll(Z_,2,0)+np.roll(Z_,1,0)+Z_+np.roll(Z_,-1,0)+np.roll(Z_,-2,0))/5
        N-=(N@ax)[:,None]*ax; N/=np.linalg.norm(N,axis=1)[:,None]; P_=co(coat).copy(); dd_,ii_=KD_(Q).query(P_); w_=dd_<.024; hh_=((P_-Q[ii_])*N[ii_]).sum(1); u_=w_&(hh_>-.0006); P_[u_]-=N[ii_[u_]]*(hh_[u_]+.0006)[:,None]; aa_=(P_-Q[ii_])@ax; u_=w_&(aa_<.003); P_[u_]+=ax*(.003-aa_[u_])[:,None]; cloth.put(coat,P_)
    Q2=fabric.ribbon('cuff_'+s,Q+ax*.009,N,.019,.0010,trim,off=.0022,closed=True); fabric.stitches('cs_'+s,np.vstack([Q,Q[:1]])+ax*.021,np.vstack([N,N[:1]]),thread,off=.0022)
nk=[i for i in ed if S[i]<0 and R[i,2]>nz-.06]; k=loop_order(coat,set(nk)); Q=P[k]; N=VN[k]; dn=np.array(B['spine01'][0])-np.array(B['neck01'][1]); dn/=np.linalg.norm(dn); 
if ST:      # the edge of the neck lies calm: no crumples in the band
    for _ in range(6):
        for Z_ in (Q,N): Z_[:]=(np.roll(Z_,2,0)+np.roll(Z_,1,0)+Z_+np.roll(Z_,-1,0)+np.roll(Z_,-2,0))/5
    N/=np.linalg.norm(N,axis=1)[:,None]; P_=co(coat).copy(); from scipy.spatial import cKDTree as KD_; dd_,ii_=KD_(Q).query(P_); hh_=((P_-Q[ii_])*N[ii_]).sum(1); w_=(dd_<.024)&(hh_>-.0008); P_[w_]-=N[ii_[w_]]*(hh_[w_]+.0008)[:,None]; cloth.put(coat,P_)      # under the band the cloth lies flat
fabric.ribbon('collar',Q+dn*.006,N,.016,.0016,trim,off=.0032 if ST else .0016,closed=True,puff=.0012)
# the crossing front: from the neck in a curve to his right armpit, then ties
def front(x,z): return np.array([x,-.40,z])
from mathutils.bvhtree import BVHTree
bv=OC.b; pts=[]; ctl=gun.spline([(.052,nz-.028),(.040,nz-.075),(.005,nz-.135),(-.055,nz-.185),(-.120,nz-.215),(-.158,nz-.235),(-.172,nz-.243)],150)
for x,z in ctl: z+=(z-zw)*C.get('coat',{}).get('bag',.18); h=bv.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0]; pts.append(np.array(h) if h is not None else np.array([x,-.05,z]))
Q,N=on(pts); FR=None if ST else fabric.ribbon('front',Q,N,.017,.0012,trim,off=.0012); BT=np.cross(N,np.gradient(Q,axis=0)); BT/=np.linalg.norm(BT,axis=1)[:,None]
for e in (() if ST else (-.0105,.0105)): fabric.stitches('fs%g'%e,Q+BT*e,N,thread,off=.0008)
# shoulder and sleeve seams (a fold with stitches beside it)
for s in 'lr':
    a,e,h=J(s+'-shoulder'),J(s+'-elbow'),J(s+'-hand'); u=(e-a)/np.linalg.norm(e-a); u2=np.cross(u,[0,1,0]); u3=np.cross(u,u2); c=a+u*.036; pa=[]
    for an in np.linspace(0,2*np.pi,110,endpoint=False): 
        d=u2*math.cos(an)+u3*math.sin(an); q=bv.ray_cast(Vector(c+d*.35),Vector(-d))[0]
        if q is not None and np.linalg.norm(np.array(q)-c)<.13: pa.append(np.array(q))
    if len(pa)>60: Q,N=on(pa,True); fabric.ribbon('seam_'+s,Q,N,.0060,.0002,cm,off=.0002,closed=True,puff=.0008,nu=5); fabric.stitches('ss_'+s,np.vstack([Q,Q[:1]])+u*.0045,np.vstack([N,N[:1]]),thread,off=.0006,r=.0002)
# hem of the skirt
sk=ob['skirt']; PS=co(sk); NS=cloth.normals(sk); z0=attr(sk,'rest')[:,2]; n=int((np.abs(z0-z0.min())<1e-4).sum()); last=np.arange(len(PS)-n,len(PS)); upv=PS[last-n]-PS[last]; upv/=np.linalg.norm(upv,axis=1)[:,None]
fabric.ribbon('hem',PS[last]+upv*.018,NS[last],.034,.0010,trim if False else fabric.cotton('hemtrim',C.get('trim_col',(.30,.045,.028)),pattern=fabric.border(col=(.60,.42,.17),hi=.034,edge=.008,wide=.009),dust=.75,trans=0),off=.0010,closed=True); fabric.stitches('hs',PS[last]+upv*.038,NS[last],thread)
# ---- sash, belt, strap
tors=P[S<0]; zsel=np.vstack([tors,PS[:n*12]]); cx=zsel[np.abs(zsel[:,2]-zw)<.02][:,:2].mean(0)
sm=fabric.cotton('sash_cloth',C.get('sash_col',(.045,.060,.115)),pattern=fabric.border(col=(.55,.30,.09),hi=.14,edge=.016,wide=.016),dust=.35); sash=fabric.sash(zsel,zw,cx,C.get('sash',{}),sm)
le,bp,be=gun.leather(),gun.brass('brass_b',False),gun.brass('brass_e',True)
SP=np.vstack([co(o) for o in sash]+[tors])
def strap(name,PT,p,nrm,w,th,mat,n=260,closed=True,off=.003):
    """leather pulled tight round the body in the plane (p,nrm)"""
    nrm=np.array(nrm,float)/np.linalg.norm(nrm); a=np.cross(nrm,[0,0,1.]); a/=np.linalg.norm(a); c=np.cross(nrm,a); q=PT[np.abs((PT-p)@nrm)<.010]; h=cloth.ring(cloth.hull(np.c_[(q-p)@a,(q-p)@c]),n); m=h.mean(0); d=np.roll(h,-1,0)-np.roll(h,1,0); nn=np.c_[d[:,1],-d[:,0]]; nn/=np.linalg.norm(nn,axis=1)[:,None]; nn*=np.sign((nn*(h-m)).sum(1))[:,None]
    k=np.ones(9)/9
    for _ in range(2):
        for A in (h,nn):
            for i in (0,1): A[:,i]=np.convolve(np.r_[A[-4:,i],A[:,i],A[:4,i]],k,'valid')
    Q=p+h[:,:1]*a+h[:,1:]*c; N=nn[:,:1]*a+nn[:,1:]*c; fabric.ribbon(name,Q,N,w,th,mat,off=off,closed=closed,nu=13); fabric.stitches(name+'_a',Q+nrm*(w*.5-.004),N,thread,step=.0055,ln=.0035,off=off+th+.0002,r=.0004); fabric.stitches(name+'_b',Q-nrm*(w*.5-.004),N,thread,step=.0055,ln=.0035,off=off+th+.0002,r=.0004); return Q,N
hipR=np.array(B['upperleg01.R'][0]); shL=np.array(B['upperarm01.L'][0]); shR=np.array(B['upperarm01.R'][0]); fwd=np.cross(shR-shL,[0,0,1.]); fwd/=np.linalg.norm(fwd); right=(shR-shL); right[2]=0; right/=np.linalg.norm(right)
if fwd@np.array([-.7,-.7,0])<0: fwd=-fwd
neck=np.array(B['neck01'][0]); p0=neck-right*.075; p1=np.array([cx[0],cx[1],zw-.01])+right*.17
sq,sn=strap('baldric',SP,(p0+p1)/2,np.cross(p1-p0,fwd),.036,.0035,le)
bq,bn=strap('belt',np.vstack([co(o) for o in sash]),np.array([cx[0],cx[1],zw-.018]),(.02,.05,1),.030,.0035,le,off=.002)
def frame(q,n): t=np.array([0,0,1.]); n=n/np.linalg.norm(n); s=np.cross(t,n); s/=np.linalg.norm(s); return s,np.cross(n,s),n
def place(objs,p,s,u,n):
    from mathutils import Matrix
    W=Matrix(np.vstack([np.c_[s,u,n,p],[0,0,0,1]]).tolist())
    for o in objs: o.matrix_world=W@o.matrix_world
# buckle (belt, front) and studs
i=np.argmax((bq-bq.mean(0))@(fwd+right*.25)); s,u,nn=frame(bq[i],bn[i]); a=np.linspace(0,2*np.pi,60,endpoint=False); e=.55; rx=np.sign(np.cos(a))*np.abs(np.cos(a))**e*.022; ry=np.sign(np.sin(a))*np.abs(np.sin(a))**e*.0225
bk=[gun.tube('buckle',np.c_[rx,ry,np.full(60,.0095)][list(range(60))+[0]],.0029,be,14),gun.tube('tongue',[(-.021,0,.0115),(0,0,.0125),(.024,0,.0118)],[.0024,.0022,.0015],bp,12)]; place(bk,bq[i],s,u,nn)
def stud(p,n,r=.0055,m=bp): 
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=24,ring_count=12); o=bpy.context.object; o.scale=(1,1,.45); o.data.materials.append(m); o.data.shade_smooth(); s,u,k=frame(p,n); bpy.context.view_layer.update(); place([o],p+n*.0062,s,u,k)
fr=np.where((sq-neck)@fwd>0)[0]; fr=fr[np.argsort(sq[fr,2])]
for z in np.linspace(zw+.09,neck[2]-.06,6): j=fr[np.argmin(np.abs(sq[fr,2]-z))]; stud(sq[j],sn[j])
# powder horn on his right hip, hung from two thongs
horn=gun.leather('horn',(.16,.105,.055)); HN=skin.NT(bpy.data.materials.new('hornstuff')); pp=HN.add('ShaderNodeTexCoord').outputs[3]; g=HN.noise(HN.scale(pp,(3,.4,3)),60,6,.6); HN.out(HN.add('ShaderNodeBsdfPrincipled',{'Base Color':HN.ramp(g,[(.3,(.035,.022,.014)),(.5,(.16,.095,.045)),(.68,(.42,.31,.18))]),'Roughness':.30,'Normal':HN.bump(g,.0008,.5),'Coat Weight':.3,'Coat Roughness':.2,'Subsurface Weight':.15,'Subsurface Scale':.003}))
j=np.argmax((bq-bq.mean(0))@(right*1.0+fwd*.55)); pb=bq[j]; nb_=bn[j]; s,u,nn=frame(pb,nb_); tt=np.linspace(0,1,50); an=-.5+tt*1.75; cur=np.c_[-.085+.115*np.sin(an)*1.0+.03,-.105-.10*np.cos(an)+.02,np.full(50,.034)-.006*tt]; rad=np.interp(tt,[0,.08,.5,.85,1],[.027,.029,.022,.011,.0085]); hs=[gun.tube('horn',cur,rad,HN.m,40)]
T=lambda t: np.array([np.interp(t,tt,cur[:,k]) for k in range(3)])
def collar(t,w,g): q=[T(t-w),T(t-w*.98),T(t-w*.3),T(t+w*.3),T(t+w*.98),T(t+w)]; r=np.interp(t,tt,rad)+g; return gun.tube('hornband',q,[r-.001,r+.0012,r+.0004,r+.0004,r+.0010,r-.001],be,40)
hs+=[collar(.04,.035,.0012),collar(.40,.022,.0014),collar(.88,.05,.0014)]; e0=T(1); d=T(1)-T(.97); d/=np.linalg.norm(d); hs+=[gun.tube('spout',[e0,e0+d*.004,e0+d*.028,e0+d*.034,e0+d*.040],[.0095,.0062,.0045,.0068,.0055],bp,24)]
for t in (.40,.88): 
    q=T(t); top=np.array([q[0]*.45,.012,.006]); hs+=gun.rope('thong',gun.spline([q+[0,np.interp(t,tt,rad),0],(q+top)/2+[0,0,.004],top],20),.0016,le,strands=2)
place(hs,pb,s,u,nn)
# pouch with flap behind the horn
j=np.argmax((bq-bq.mean(0))@(right*1.0-fwd*.75)); s,u,nn=frame(bq[j],bn[j]); q=[]
for k,z in enumerate(np.linspace(-1,1,16)): a=np.linspace(0,2*np.pi,64,endpoint=False); e=.45; bul=1-.35*abs(z)**3; q.append(np.c_[np.sign(np.cos(a))*np.abs(np.cos(a))**e*.055*(1-.1*(z<-.8)*(abs(z)-.8)*5),np.full(64,-.075+z*.055),.024+np.sign(np.sin(a))*np.abs(np.sin(a))**e*.020*bul])
pch=[gun.loft('pouch',q,le)]; fl=np.array([[0,-.016,.004],[0,-.013,.022],[0,-.020,.043],[0,-.050,.0475],[0,-.088,.0480],[0,-.096,.0475]]); cu=gun.spline(fl,40); Nn=np.cross(np.gradient(cu,axis=0),[1.,0,0]); Nn/=np.linalg.norm(Nn,axis=1)[:,None]; Nn*=np.sign(Nn[20][2]); pch.append(fabric.ribbon('flap',cu,Nn,.112,.0030,le,off=0,nu=17)); 
place(pch,bq[j],s,u,nn); stud(bq[j]+u*-.085+nn*.046,nn,.0065)
# coil of match cord on the left front of the belt
j=np.argmax((bq-bq.mean(0))@(fwd*1.0-right*.45)); s,u,nn=frame(bq[j],bn[j]); tw=np.linspace(0,2*np.pi*5.0,420); rng=np.random.default_rng(2); w=fabric.Noise1(rng,5); r1=.034+.004*w(tw*.21); hc=np.c_[r1*np.sin(tw),-.062-.056*np.cos(tw)-.004*np.sin(tw*.4)*0+.004*w(tw*.13),.022+.0075*np.sin(tw*.4+1)+.004*np.cos(tw)]; place(gun.rope('coil',hc,.0030,gun.cord()),bq[j],s,u,nn); 
# hanging ends of the sash
def tail(q0,s,u,nn,w,ln,seed,mat,hi):
    rng=np.random.default_rng(seed); m=70; k=41; P_=np.zeros((m,k,3)); a=fabric.Noise1(rng,5); x=np.linspace(-1,1,k); t=np.linspace(0,1,m)
    for i in range(m): sp=np.interp(t[i],[0,.12,1],[.28,.55,.92]); z=np.cos(x*7.5*(1)+a(np.array([t[i]*2]))[0]*1.4+seed)*np.interp(t[i],[0,.1,1],[.006,.009,.013])+.004*np.cos(x*17+seed+t[i]*3); P_[i]=q0+s*(x[:,None]*w*.5*sp+.010*np.sin(t[i]*3+seed)*t[i])-u*(t[i]*ln*(1+.03*x[:,None]))+nn*(z[:,None]+.012+.020*np.sin(min(1,t[i]*3)*np.pi)*.5)
    o=fabric.band_mesh('tail%d'%seed,P_,hi,mat,False); return o
j=np.argmax((bq-bq.mean(0))@(fwd*.8+right*.62)); s,u,nn=frame(bq[j],bn[j]); no=np.array([0,0,1.]); base=bq[j]+no*.012; dirn=np.array([bn[j][0],bn[j][1],0]); dirn/=np.linalg.norm(dirn); s=np.cross(no,dirn)
def outw(z):  # how far the skirt stands out below
    q=PS[np.abs(PS[:,2]-z)<.02]; d=(q-base); k=np.abs(d@s)<.05; return max(0,(d[k]@dirn).max() if k.any() else 0)
for sd,(dx,ln) in enumerate(((-.012,.36),(.028,.30))):
    o=tail(base+s*dx,s,no,dirn,.115,ln,sd+3,sm,.14); V=co(o); z=V[:,2]; g=np.array([outw(x) for x in np.linspace(base[2]-.45,base[2],24)]); g=np.maximum.accumulate(g[::-1])[::-1]; V+=dirn*np.interp(z,np.linspace(base[2]-.45,base[2],24),g)[:,None]*(z<base[2]-.02)[:,None]; cloth.put(o,V)
kn=[gun.tube('knot',base+dirn*.022+np.c_[.020*np.sin(np.linspace(0,6.6,40))]*s*1+np.c_[.017*np.cos(np.linspace(0,6.6,40))]*no+np.c_[np.linspace(-.004,.010,40)]*dirn,np.interp(np.linspace(0,1,40),[0,.5,1],[.010,.0145,.009]),sm,24)]
# ---- turban
v=v0[:13380]; tm2=fabric.cotton('turban_cloth',C['turban_col'],pattern=fabric.border(col=(.62,.42,.15),hi=.16,edge=.016,wide=.012,one=True),dust=.16,trans=.14,sheen=.08,crease=.2,dye='dye_t'); fabric.turban(D[2],L,M,C.get('turban',{}),tm2)
tail_pts=[]; Rb=at([0,L['leye'][1]+.19,L['leye'][2]+.005]); bv3=BVHTree.FromPolygons(co(coat).tolist(),[list(p.vertices) for p in coat.data.polygons]); hb=H@np.array([0,1.,0]); hb[2]=0; hb/=np.linalg.norm(hb); hs_=np.cross(hb,[0,0,1.])
fabric.neck_tail(at,L,hb,hs_,bv3,tm2,C.get('tail',.34)); 
skin.sweat(D,L,M,C.get('sweat',150))
# ---- shoes
def shoe(S_):
    A,Wt=cloth.dominant(mh.rig(v0)[1]); _,_,F,_,Gp=mh.load_obj(); q=bpy.data.objects['body']; P0=np.array(B['foot.'+S_][0]); toe=np.array(B['toe2-1.'+S_][0]); bd=D; r=D[2]; sgn=1 if S_=='L' else -1; k=(r[:,2]<.088)&(np.sign(r[:,0])==sgn); T=D[3][k[D[3]].all(1)]; ix=np.unique(T); re=-np.ones(len(r),int); re[ix]=np.arange(len(ix)); V=D[0][ix]+D[1][ix]*.0045; T=re[T]; o=cloth.mesh_obj('shoe'+S_,V,T.tolist(),gun.leather('shoe_leather',(.17,.065,.028)))
    m=o.modifiers.new('sm','LAPLACIANSMOOTH'); m.iterations=6; m.lambda_factor=1.2; m2=o.modifiers.new('sm2','SMOOTH'); m2.iterations=14; m2.factor=.5; bpy.context.view_layer.objects.active=o; [bpy.ops.object.modifier_apply(modifier=x) for x in ('sm','sm2')]
    V=co(o); N=cloth.normals(o); f=toe-P0; f[2]=0; f/=np.linalg.norm(f); a=V@f; a=(a-a.min())/np.ptp(a); V+=N*.005; tip=np.clip((a-.80)/.20,0,1); mid=V[a>.97].mean(0); sd=np.cross(f,[0,0,1]); V-= sd*((V-mid)@sd)[:,None]*(tip**1.5*.75)[:,None]; V+=f*(tip**2*.030)[:,None]+np.array([0,0,1.])*(tip**2.6*.040)[:,None]; V[:,2]=np.maximum(V[:,2],.004+tip**2.6*.03); cloth.put(o,V); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.003; m.offset=1
if BL or ST: kit.shoes(v0,C)      # his feet stand as in the unposed body
else: [shoe(S_) for S_ in 'LR']
# ---- gun
E=None if ST else gun.build()
if ST:      # a rider: no powder horn, no coil of match
    for o in list(sc.objects):
        if o.name.startswith(('horn','thong','spout','coil')): bpy.data.objects.remove(o)
elif BL:
    blow.place_gun(E)      # the match is not in the lock now: he holds it
    for o in list(E.children):
        if o.name.startswith(('match','ember')): bpy.data.objects.remove(o)
    blow.match(G,B,D[0],D[3])
else: E.location=(G['x'],G['yb'],G['z']); ly=G['yb']-.86; gun.rest(G['x'],ly,G['z'])
print('built',round(time.time()-t0),flush=True)
for o in list(sc.objects):
    if o.name in ('body','coat','skirt','trousers','rig','legs'): bpy.data.objects.remove(o)
e=(at(L['leye'])+at(L['reye']))/2; sc['eye']=e.tolist(); sc['G']=json.dumps(G); sc['mouth']=(at(L['lip'])+H@np.array([0,.025,-.001])).tolist()
man=bpy.data.collections.new('man'); sc.collection.children.link(man); bpy.context.view_layer.update()
for o in list(sc.collection.objects): man.objects.link(o); sc.collection.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('OUTB') or common.TMP+who+'.blend',compress=not SM); print('saved',round(time.time()-t0))
