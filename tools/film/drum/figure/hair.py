"""Real strands (Blender hair curves): beard, moustache, brows, lashes, nape, fine down."""
import bpy, math
import numpy as np
from skin import NT
import common
def dense(o,level=2):
    """the skin's true (subdivided) surface: posed points, normals, unposed points, triangles"""
    q=o.copy(); q.data=o.data; common.link(q); q.modifiers.clear(); m=q.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=level; q.hide_viewport=False; bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); e=q.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.vertices)
    P=np.zeros(n*3); me.vertices.foreach_get('co',P); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); R=np.zeros(n*3); me.attributes['rest'].data.foreach_get('vector',R)
    T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); e.to_mesh_clear(); bpy.data.objects.remove(q)
    return P.reshape(-1,3),N.reshape(-1,3),R.reshape(-1,3),T.reshape(-1,3)
def sample(D,mask,n,rng):
    P,N,R,T=D; w=mask[T].mean(1); a=np.linalg.norm(np.cross(R[T[:,1]]-R[T[:,0]],R[T[:,2]]-R[T[:,0]]),axis=1)*w   # by the unposed skin: the same hairs in every picture of a film
    i=rng.choice(len(T),n,p=a/a.sum()); u=rng.random((n,2)); f=u.sum(1)>1; u[f]=1-u[f]; b=np.c_[1-u.sum(1),u]
    g=lambda A: (A[T[i]]*b[...,None]).sum(1); nn=g(N); return g(P),nn/np.linalg.norm(nn,axis=1)[:,None],g(R)
def norm(a): return a/np.maximum(np.linalg.norm(a,axis=-1),1e-9)[...,None]
def grow(roots,nrm,comb,length,rng,k=12,lift=.5,frizz=.0,curl=0,clump=None,clumpk=.5,settle=1.0,gravity=0,flat=0):
    """each strand leaves the skin between its normal and the comb direction and bends into the comb direction"""
    n=len(roots); d=norm(nrm*lift+comb*(1-lift)+rng.normal(0,.10,(n,3))); P=[roots]; st=length/(k-1); wob=norm(np.cross(comb,nrm)); ph=rng.random(n)*6.28; fr=rng.uniform(.7,1.4,n)
    down=np.array([0,0,-1.])
    for j in range(1,k):
        t=j/(k-1); tgt=comb+down*gravity*t; d=norm(d*(1-.30*settle)+tgt*.30*settle+rng.normal(0,frizz,(n,3)))
        s=(wob*np.sin(ph+t*6.28*fr)[:,None]+nrm*np.cos(ph+t*6.28*fr)[:,None])*curl*t; P.append(P[-1]+norm(d+s)*st[:,None])
    P=np.stack(P,1)
    if clump:
        from scipy.spatial import cKDTree
        gi=rng.choice(n,max(2,n//clump),replace=False); idx=cKDTree(roots[gi]).query(roots)[1]; G=P[gi][idx]; t=np.linspace(0,1,k)[None,:,None]; off=G-G[:,:1]+roots[:,None]; tight=G+ (P-P[:,:1]+roots[:,None]-off)*.35+ (roots[:,None]-G[:,:1])*.25; ck=(clumpk*rng.uniform(.3,1.2,n))[:,None,None]; P=P*(1-ck*t**1.3)+tight*(ck*t**1.3)
    return P
def curves(name,P,r,mat,taper=.25):
    n,k=P.shape[:2]; h=bpy.data.hair_curves.new(name); h.add_curves([k]*n); h.attributes['position'].data.foreach_set('vector',P.astype('f').ravel()) if 'position' in h.attributes else h.points.foreach_set('position',P.astype('f').ravel())
    rr=np.broadcast_to(np.asarray(r)[...,None] if np.ndim(r) else r,(n,k))*np.interp(np.linspace(0,1,k),[0,.1,.6,1],[1,1,.85,taper])[None]
    (h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',rr.astype('f').ravel()); h.materials.append(mat); o=common.link(bpy.data.objects.new(name,h)); return o
def hairmat(name,mel=.92,red=.35,rough=.32,var=.12,tint=None):
    N=NT(bpy.data.materials.new(name)); i=N.add('ShaderNodeHairInfo'); b=N.add('ShaderNodeBsdfHairPrincipled',{'Melanin':mel,'Melanin Redness':red,'Roughness':rough,'Radial Roughness':.45,'Random Color':var,'Random Roughness':.3,'Coat':.0,'IOR':1.5},parametrization='MELANIN'); N.set(b,'Random',i.outputs['Random']); N.out(b); return N.m
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def face_hair(D,info,M,cfg,seed=1):
    """info: landmarks (unposed), M: 4x4 of the head"""
    rng=np.random.default_rng(seed); P,N,R,T=D; L=info; H=np.array(M)[:3,:3]; nose=np.array(L['nose']); lip=np.array(L['lip']); ey=np.array(L['leye']); out={}
    ax=np.abs(R[:,0]); z=R[:,2]; y=R[:,1]; dy=y-nose[1]; mz=lip[2]; dz=z-mz; to=lambda v: norm(np.asarray(v,float))@H.T
    near=(z>mz-.13)&(z<ey[2]+.12)&(ax<.10)
    grey=cfg.get('grey',.2); dark=hairmat('hair_dark',cfg.get('mel',.96),.30); gr=hairmat('hair_grey',.12,.2,.35,.35); mid=hairmat('hair_mid',.62,.45,.33,.25)
    def lay(name,Q,r,root,gk):
        g=gk>rng.random(len(Q)); m=(~g)&(rng.random(len(Q))<.18)
        for tag,sel,mt in (('g',g,gr),('m',m,mid),('d',~g&~m,dark)):
            if sel.sum()>3: out[name+tag]=curves(name+tag,Q[sel],r[sel] if np.ndim(r) else r,mt)
    # --- beard
    b=cfg.get('beard')
    up=np.interp(dy,[.0,.030,.045,.060,.080,.095,.105],[-.020,-.012,-.002,.008,.024,.050,.075])+cfg.get('cheekline',0); low=np.interp(dy,[.0,.03,.06,.09,.11],[-.075,-.075,-.068,-.045,-.02])
    mouth=np.exp(-((ax/.027)**4+((dz)/.0105)**4)); under=np.exp(-((ax/.011)**2+((dz+.017)/.006)**2))
    side=np.clip(1-sm(dy,.092,.112),0,1)
    bm=near*sm(up-dz,-.004,.010)*sm(dz-low,-.006,.012)*side*(1-np.clip(mouth*1.6,0,1))*(ax<.095)
    # keep off the ear and nostril region
    if b:
        pat=np.sin(R[:,0]*230+2*np.sin(R[:,2]*170))*np.sin(R[:,2]*260+2*np.sin(R[:,1]*190)); pat=np.clip(.72+.45*pat+.55*sm(-dz,.0,.03),.12,1); r,n,q=sample(D,bm*pat*(.45+.55*sm(-dz,-.01,.03)),b.get('n',15000),rng); a=np.abs(q[:,0]); s=np.sign(q[:,0]); dq=q[:,2]-mz; dyq=q[:,1]-nose[1]
        comb=norm(np.c_[(s if b.get('part',True) else np.clip(q[:,0]/.016,-1,1))*.18-q[:,0]*6*sm(-dq,.02,.06),-.30-.55*sm(dyq,.03,.09)+.35*sm(-dq,.05,.08),-1.0*np.ones(len(q))])@H.T
        chin=np.exp(-((q[:,0]/.024)**2+((dyq-.025)/.035)**2+((dq+.040)/.028)**2)); ln=(b.get('side',.012)+(b.get('chin',.045)-b.get('side',.012))*chin)*rng.uniform(.38,1.12,len(q))*(1-.55*np.exp(-((a/.016)**2+((dq+.020)/.010)**2)))*np.clip(sm(np.interp(dyq,[.0,.030,.045,.060,.080,.095,.105],[-.020,-.012,-.002,.008,.024,.050,.075])-dq,-.004,.016)+.25,.25,1)
        Q=grow(r,n,comb,ln,rng,14,b.get('lift',.62),.055,b.get('curl',.50),clump=16,clumpk=.62,settle=.8,gravity=.35); old=grey*(.25+1.6*chin+.5*np.exp(-((a-.018)/.008)**2)*np.exp(-((dq+.03)/.02)**2)); soft=grey*(.30+.85*np.exp(-(a/.040)**4)*sm(-dq,-.002,.030)); lay('beard',Q,rng.uniform(.000035,.000058,len(q)),r,soft if b.get('soft') else old)      # soft: the grey runs out into the dark beard, no edge
        # stubble at the edges and under the lip
        r,n,q=sample(D,near*np.clip(sm(up+.006-dz,-.004,.012)*side*(ax<.09)*sm(dz-low+.014,-.004,.01)*(1-np.clip(mouth*1.7,0,1)),0,1),7000,rng); Q=grow(r,n,norm(np.tile([0,-.3,-1.],(len(q),1)))@H.T,rng.uniform(.0015,.0045,len(q)),rng,5,.6,.05); lay('stub',Q,.00004,r,np.full(len(q),grey*.8))
    # --- moustache
    m=cfg.get('moustache')
    if m:
        top=np.interp(ax,[0,.008,.016,.026,.034],[.0135,.0145,.0135,.006,-.004]); bot=np.interp(ax,[0,.012,.024,.034],[.0055,.0058,.0025,-.007]); mk=near*(dy<.04)*sm(top-dz,-.0015,.003)*sm(dz-bot,-.0015,.002)*sm(.036-ax,0,.004)
        lie=.62
        if m.get('onlip',True):      # only on the skin of the upper lip: not on the nose (all that stands farther forward than the lip) and not on its underside
            gx=np.linspace(0,.036,13); fr=[]
            for g in gx: k=(np.abs(ax-g)<.0022)&(np.abs(dz+.003)<.0015)&(dy<.055); fr.append(dy[k].min() if k.any() else np.nan)
            fr=np.array(fr); w=~np.isnan(fr); fr=np.interp(gx,gx[w],fr[w]); RN=N@H
            top=np.interp(ax,[0,.008,.016,.026,.034],[.0085,.0095,.0105,.006,-.003]); bot=np.interp(ax,[0,.012,.024,.034],[-.0015,-.0015,-.003,-.009]); mk=near*(dy<.042)*sm(top-dz,-.001,.002)*sm(dz-bot,-.0015,.002)*sm(.036-ax,0,.004)*sm(dy-np.interp(ax,gx,fr),-.0022,-.0004)*sm(RN[:,2],-.50,-.25); lie=.95
        r,n,q=sample(D,mk,m.get('n',3800),rng); a=np.abs(q[:,0]); s=np.where(np.abs(q[:,0])<.0012,rng.choice([-1,1],len(q)),np.sign(q[:,0])); o=sm(a,.0,.03)
        cl=m.get('close',0.); comb=norm(np.c_[s*(lie+(.5-.45*cl)*o),-.18+(.62+.75*cl)*o,-.70+m.get('up',.45)*o])@H.T; ln=np.interp(a,[0,.012,.03],[.015 if lie<.7 else .0105,.022 if lie<.7 else .018,m.get('len',.034)])*rng.uniform(.65,1.12,len(q))
        Q=grow(r,n,comb,ln,rng,14,.50-.22*cl,.030,.08,clump=22,clumpk=.75,settle=.9,gravity=.10)
        # the twisted ends rise
        t=np.linspace(0,1,14); rise=(t**2.2)[None,:]*(o*ln*m.get('twist',.55))[:,None]; Q=Q+rise[...,None]*(np.array([0,0,1.])@H.T); lay('moust',Q,rng.uniform(.00004,.000062,len(q)),r,grey*(.35+.5*rng.random(len(q))))
    # --- eyebrows
    e=cfg.get('brows',{}); ex,ez=ey[0],ey[2]; u=(ax-ex+.020)/.043; bz=ez+e.get('up',.0135)+e.get('arch',.0065)*np.sin(np.clip(u,0,1)*2.4)-.004*np.clip(u,0,1)**2+e.get('slope',0)*(np.clip(u,0,1)-.35); hw=e.get('w',1.)*np.interp(u,[-.12,0,.25,.65,1.05],e.get('hw',[.0018,.0050,.0052,.0036,.0010]))
    gap=.45+.55*np.sin(R[:,0]*900+3*np.sin(R[:,0]*310))**2; mk=(dy<.075)*near*np.exp(-np.abs((z-bz)/(hw*(.8+.35*np.sin(R[:,0]*420+1))))**2.2)*((u>e.get('start',-.12))&(u<1.06))*gap; r,n,q=sample(D,mk,e.get('n',1150),rng); s=np.sign(q[:,0]); uq=np.clip((np.abs(q[:,0])-ex+.020)/.043,0,1); bq=ez+e.get('up',.0135)+e.get('arch',.0065)*np.sin(uq*2.4)-.004*uq**2+e.get('slope',0)*(uq-.35); v=(q[:,2]-bq)/.004
    comb=norm(np.c_[s*(.25+1.0*sm(uq,0,.35)),.25*uq-.1,.95-1.05*sm(uq,0,.45)-.45*v])@H.T; Q=grow(r,n,comb,np.interp(uq,[0,.4,1],[.0085,.0105,.0070])*rng.uniform(.4,1.25,len(q)),rng,8,.34,.05,.10,clump=7,clumpk=.3); lay('brow',Q,rng.uniform(.000035,.00005,len(q)),r,np.full(len(q),grey*.45))
    LN=cfg.get('lashn',170)
    # --- lashes: along the rims of the lids
    for sx in (1,-1):
        c=np.array([sx*ex,ey[1],ez]); d=R-c; rad=np.linalg.norm(d,axis=1); Re=L['leyeR']; rim=(np.abs(rad-Re*1.05)<Re*.09)&(d[:,1]<-Re*.35)
        for upper in (1,0):
            cand=np.where(rim)[0]
            # the rim is the innermost ring of skin points seen from the front
            an=np.arctan2(d[cand,2],d[cand,0]*sx); bins=np.linspace(.15,np.pi-.15,40) if upper else np.linspace(-np.pi+.3,-.3,30); pick=[]
            for lo,hi in zip(bins[:-1],bins[1:]):
                w=cand[(an>=lo)&(an<hi)]
                if len(w): pick.append(w[np.argmin(np.hypot(d[w,0],d[w,2]))])
            if len(pick)<6: continue
            pk=np.array(pick); lnp=np.linspace(0,len(pk)-1,LN if upper else 80)+rng.normal(0,.25,LN if upper else 80); lnp=np.clip(lnp,0,len(pk)-1); i0=np.floor(lnp).astype(int); i1=np.minimum(i0+1,len(pk)-1); fr=(lnp-i0)[:,None]; rp=P[pk[i0]]*(1-fr)+P[pk[i1]]*fr; rd=d[pk[i0]]*(1-fr)+d[pk[i1]]*fr
            h=rd[:,0]/Re; comb=norm(np.c_[h*.9,-np.ones(len(h)),np.full(len(h),.28 if upper else -.42)])@H.T; nn=norm(np.c_[h*.2,-np.ones(len(h)),np.full(len(h),-.25 if upper else -.1)])@H.T
            Q=grow(rp,nn,comb,(rng.uniform(.0055,.0085,len(h)) if upper else rng.uniform(.0028,.0045,len(h))),rng,8,.75,.02,clump=5,clumpk=.5); Q=Q+(np.linspace(0,1,8)**2)[None,:,None]*(.0022 if upper else -.0006)*(np.array([0,0,1.])@H.T); out[f'lash{sx}{upper}']=curves(f'lash{sx}{upper}',Q,cfg.get('lash',.00004),dark,.15)
    # --- hair of the head showing under the turban: temples and nape
    nh=near&(ax<.1); hz=np.interp(dy,[.06,.085,.10,.13,.17,.22],[.075,.055,.045,-.005,-.035,-.04]); bk=(z>mz-.06)*(z<ez+.05)*sm(dy,.080,.094)*sm(dz-hz,-.008,.010); ear=(ax>.066)&(dy>.095)&(dy<.135)&(dz>-.01)&(dz<.075); r,n,q=sample(D,bk*(~ear),5200,rng); comb=norm(np.c_[0*q[:,0],.55+0*q[:,0],-1+0*q[:,0]])@H.T; Q=grow(r,n,comb,rng.uniform(.008,.022,len(q)),rng,10,.35,.03,.12,clump=14,clumpk=.5); lay('nape',Q,.000045,r,np.full(len(q),grey*.9))
    # --- down on cheeks, ears, brow: seen only against the light
    r,n,q=sample(D,near*(dy<.14)*(1-np.clip(mouth*1.5,0,1)),9000,rng); Q=grow(r,n,norm(np.c_[np.sign(q[:,0])*.3,.2+0*q[:,0],-1+0*q[:,0]])@H.T,rng.uniform(.0008,.0022,len(q)),rng,5,.45,.05); out['down']=curves('down',Q,.000012,hairmat('hair_down',.25,.4,.4,.2),.3)
    return out
def arm_hair(D,A,B,mat,n=2600,seed=5):
    pass
