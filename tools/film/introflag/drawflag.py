"""python drawflag.py flag|sky <outdir> 0-95   layers of the riders' shot: new flags with see-through ground, or the empty sky"""
import os,sys; what,out,fr=sys.argv[1:4]; os.environ.update(W='1920',SAMPLES=os.environ.get('SAMPLES','96'))
from geo import *; import bpy,opening_cloth as OC,bake as B
a,_,b=fr.partition('-'); L=range(int(a),int(b or a)+1); os.makedirs(out,exist_ok=True); F.SAMPLES=int(os.environ['SAMPLES']); F.W,F.H=1920,1080
s,cam=F.scene(sun=(64.,10.),exposure=-.62,clouds=.7,cloudseed=8.,power=27.); c=s.cycles; c.max_bounces,c.diffuse_bounces,c.transparent_max_bounces=4,2,10; s.render.motion_blur_shutter=.32; cam.data.lens=58; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=4.; cam.data.dof.focus_distance=9.2; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('THREADS',2)); r=s.render
if what=='sky': r.use_motion_blur=False; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,.55,1; c.use_denoising=False; c.samples=8
else:
    r.film_transparent=True; r.image_settings.color_mode='RGBA'; r.image_settings.color_depth='16'; c.adaptive_threshold=.008
    import json; art=os.path.abspath('redflag.png')
    if not os.path.exists(art): F.sun_flag(art,(B.LONG,B.HIGH),1100,5)
    g=F.flat_mesh('earth',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],F.plain('earth','#9a7d58',.95,.001,3)); g.visible_camera=False
    M=F.flag_mat(art); T=M.node_tree; im=next(n for n in T.nodes if n.type=='TEX_IMAGE' and 'redflag.png' in n.image.name); to=[l.to_socket for l in im.outputs[0].links]; mx=T.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=tuple(json.loads(os.environ.get('TONE','[0.95,0.85,0.8,1]'))); T.links.new(im.outputs[0],mx.inputs[6]); [T.links.new(mx.outputs[2],q) for q in to]
    wood=F.plain('wood','#5a2a1c',.6,.002,60); N=F.Mat('brass'); q=N.attr('rest'); g_=N.noise(q,34.,5,.65); N.set(Base_Color=N.mix(N.map(g_,.42,.66),'#c79a45','#6b4a1e'),Metallic=.9,Roughness=N.map(g_,.35,.7,.3,.55))
    class Show:
        def __init__(s_,i):
            s_.i=i; z=np.load('flag%d.npz'%i); s_.P=z['P'].astype(float); s_.L=float(Z['p%d'%i])-B.DOWNS[i]; nu,nv=B.NU,B.NV; a,b=(nu-1)*3+1,(nv-1)*3+1; uv=OC.finer(np.c_[z['uv'],0*z['uv'][:,:1]].astype(float),nu,nv,3).reshape(-1,3); met=OC.finer(z['rest'].astype(float),nu,nv,3).reshape(-1,3)[:,[0,2,1]]
            s_.cloth=F.Mover(F.flat_mesh('flag',s_.sheet(0),OC.grid_faces(a,b),M,dict(at=np.c_[uv[:,0],1-uv[:,1],0*uv[:,0]],metre=met)))
            n,k=120,20; H=B.SIZE[i][1]; zz=np.linspace(-B.TOPGAP+.012,-B.TOPGAP-H*.992-.012,n); w=np.arange(k+1)*2*np.pi/k; ties=np.linspace(zz[0]-.03,zz[-1]+.03,6); near=np.exp(-((zz[:,None]-ties)/.03)**2).max(1); rr=(.0235-.004*near)[:,None]+.0015*np.sin(w*5+zz[:,None]*11)*(1-near)[:,None]; Vv=np.stack([rr*np.cos(w),rr*np.sin(w),np.broadcast_to(zz[:,None],rr.shape)],-1).reshape(-1,3); v_=np.broadcast_to(((-B.TOPGAP-zz)/H)[:,None],rr.shape).ravel(); u_=np.broadcast_to(.006+.012*np.abs(np.sin(w)),rr.shape).ravel()
            s_.st=[F.flat_mesh('sleeve',Vv,OC.grid_faces(n,k+1),M,dict(at=np.c_[u_,1-np.clip(v_,0,1),0*u_],metre=np.c_[np.broadcast_to(w*.02,rr.shape).ravel(),Vv[:,2],0*u_]))]
            zp=np.linspace(-(H+.10),.01,50); full=float(Z['p%d'%i]); P,f,_=F.pipe(np.c_[0*zp,0*zp,zp],np.interp(zp+s_.L,np.linspace(-.9,full,24),np.linspace(.020,.014,24)),16); s_.st.append(F.flat_mesh('pole',P,f,wood,dict(rest=P)))
            h=np.array((0,.02,.035,.05,.075,.10,.125,.14,.155,.19,.25,.32,.40,.45))*.38; q_=np.array((.030,.034,.027,.030,.052,.058,.048,.026,.020,.040,.052,.036,.014,.002))*.50; P,f,_=F.pipe(np.c_[0*h,0*h,h],q_,20); s_.st.append(F.flat_mesh('knob',P,f,N.m,dict(rest=P)))
        def sheet(s_,k):
            P=s_.P[k+1].copy(); return OC.finer(P,B.NU,B.NV,3).reshape(-1,3)+[VXs[s_.i]*k/24,0,0]
        def to(s_,k):
            s_.cloth.to(s_.sheet(k),s_.sheet(k+1)); Q=[]
            for j in (k,k+1): m=pole(s_.i,j/24)@np.array([[1,0,0,0],[0,1,0,0],[0,0,1,s_.L],[0,0,0,1.]]); Q.append(m)
            [F.rail(o,Q) for o in s_.st]
    VXs=B.VXS; WHO=eval(os.environ.get('WHO','(3,7)')); A=[Show(i) for i in WHO]; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y={(3,):(0,.30,.55,1),(7,):(.86,1,.55,1)}.get(WHO,(0,1,.45,1))
for k in L:
    p=os.path.join(out,'%04d.png'%k)
    if os.path.exists(p): continue
    if what!='sky': [x.to(k) for x in A]
    F.rail(cam,(eye(k/24),eye((k+1)/24))); s.frame_set(1); c.seed=k; r.filepath=p+'.part.png'; F.shoot(p)
