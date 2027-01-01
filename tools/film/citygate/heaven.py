"""The morning sky over the royal city: heaped clouds as true volumes in the light of a low sun, drawn once as a wide picture of the sky (linear light). The eye moves only some metres, so one picture serves the whole flight and cannot flicker.

    python heaven.py <out.exr> A|B|C            W=1200 SAMPLES=64 THREADS=4
The picture covers 110 degrees in breadth (left is +y, the middle is the palace, +x) and -4 to 51 degrees in height."""
import sys,os,math,json,numpy as np
WIDE,LOW,HIGH=110.,-4.,51.; U=100.          # one unit is 100 m
# a cloud: bearing (left is +), how far (units), breadth, height of its top over its foot, foot over the land, seed
SKIES=dict(
 D=dict(sun=(62.,21.),clouds=[(13.5,92,43,39,7,31),(-18,98,50,24,7,32),(41,80,42,25,7,33),(-49,84,46,28,7,34),(-2,165,60,17,9,35),(-32,150,40,16,10,36),(9.5,66,8,4.,13,37),(-7.5,60,5,2.3,15,38)]),
 # the same clouds for the climb, cut off flat by their true bottoms (last number: how high over the old foot), so that haze and far hills are seen beneath them
 G=dict(sun=(62.,21.),clouds=[(13.5,92,43,39,7,31,11.5),(-18,98,50,24,7,32,13.),(41,80,42,25,7,33,11.),(-49,84,46,28,7,34,12.),(-2,165,60,17,9,35,9.),(-32,150,40,16,10,36,9.),(9.5,66,8,4.,13,37,0.),(-7.5,60,5,2.3,15,38,0.)]),
 # one sky for the whole flight (the owner, 1 January 2027: the clouds could be better): great heads with smaller ones on them, sun from the side, flat bottoms, more blue
 J=dict(sun=(112.,30.),big=1,clouds=[(14.,92,28,33,7,61,12.5),(29.5,104,24,21,7,62,13.),(-17.5,98,31,28,7,63,13.),(-36,92,32,30,7,64,12.5),(47,88,34,31,7,65,12.),(-3.5,165,44,15,9,66,8.5),(24,160,40,16,9,67,8.5),(-29,150,36,15,10,68,8.5)]),
 E=dict(sun=(70.,24.),clouds=[(-21,88,46,33,7,41),(26,100,56,24,7,42),(-53,84,40,24,7,43),(54,82,42,31,7,44),(8,160,48,15,10,45),(-4,180,60,10,11,46),(-11,64,8,4,16,47),(14,60,7,3.4,21,48)]),
 F=dict(sun=(50.,18.),clouds=[(17,110,40,26,7,51),(38,84,44,36,7,52),(-18,104,44,31,7,53),(-44,84,48,27,7,54),(0,175,70,12,10,55),(60,86,36,22,7,56),(-61,90,36,30,7,57),(6,62,7,3.,18,58)]))
VOX=float(os.environ.get('VOX',.14))


def noise3(n,beta,g):
    """Cloudy noise that closes on itself, mean 0, spread 1."""
    k=np.fft.fftfreq(n)*n; r=np.sqrt(k[:,None,None]**2+k[None,:,None]**2+(np.fft.rfftfreq(n)*n)[None,None]**2); r[0,0,0]=1; F=np.fft.rfftn(g.normal(size=(n,n,n)).astype(np.float32))*r**(-beta/2)*(r>2.5); q=np.fft.irfftn(F,(n,n,n)); return (q/q.std()).astype(np.float32)
def worley(n,cells,g):
    """Round knobs, 0 to 1, that close on themselves."""
    from scipy.spatial import cKDTree
    P=g.rand(cells**3,3)*n; x=np.arange(n)+.5; X=np.stack(np.meshgrid(x,x,x,indexing='ij'),-1).reshape(-1,3); d,_=cKDTree(P,boxsize=n).query(X,workers=2); d=d.reshape(n,n,n)/(n/cells); return np.clip(1-d*1.15,0,1).astype(np.float32)


def heap(w,h,seed,NO,base=0.,big_=0):
    """One cumulus: towers of round heads on a flat foot, head upon head, bitten by the air at the edges. Returns density 0..1 and the corner."""
    from scipy.ndimage import map_coordinates,gaussian_filter
    g=np.random.RandomState(seed); B=[]; towers=max(3,int(3+w/h*1.7))
    for i in range(towers):
        x=(i+.5)/towers*2-1+g.uniform(-.12,.12); top=h*(1-.66*abs(x)**1.7)*g.uniform(.74,1.02); y=g.uniform(-.26,.26)*w*.5; r=w/towers*g.uniform(.80,1.1); z=r*.35; cx=x*w*.40
        while z<top-r*.55:
            B.append((cx+g.normal()*r*.20,y+g.normal()*r*.2,z,r)); z+=r*g.uniform(.45,.70); r*=g.uniform(.88,.97); cx+=g.normal()*r*.10
    big=list(B)
    for lev,(n,f) in enumerate(((11,.50),(8,.46))):          # smaller heads grow out of the larger ones, mostly upwards and outwards
        new=[]
        for (x,y,z,r) in (big if lev==0 else big2):
            for _ in range(n):
                d=g.normal(size=3); d[2]=abs(d[2])*.9+.15*g.normal(); d/=np.linalg.norm(d); q=r*f*g.uniform(.6,1.15); new.append((x+d[0]*r*.86,y+d[1]*r*.86,z+d[2]*r*.86,q))
        big2=new; B+=new
    B=np.array(B); B=B[B[:,2]+B[:,3]*.3>0]; B=B[B[:,3]>.30]; pad=.8; lo=(B[:,:3]-B[:,3:]).min(0)-pad; hi=(B[:,:3]+B[:,3:]).max(0)+pad; lo[2]=-.9; n=np.ceil((hi-lo)/VOX).astype(int); F=np.full(n,-4.,np.float32)
    for x,y,z,r in B:          # how deep every place lies in the nearest head, in units
        a=np.maximum(((np.array((x,y,z))-r*1.5-lo)/VOX).astype(int),0); b=np.minimum(((np.array((x,y,z))+r*1.5-lo)/VOX).astype(int)+2,n)
        if (b<=a).any(): continue
        X,Y,Zz=[(np.arange(a[i],b[i])+.5)*VOX+lo[i]-c for i,c in enumerate((x,y,z))]; d=r-np.sqrt(X[:,None,None]**2+Y[None,:,None]**2+Zz[None,None]**2); s=F[a[0]:b[0],a[1]:b[1],a[2]:b[2]]; np.maximum(s,d,out=s)
    W1,W2,N1=NO; m=W1.shape[0]; out=np.empty(n,np.float32); o=g.uniform(0,m,3)
    X1=g.uniform(-1,1)
    for i in range(n[0]):          # knobs of two sizes push the skin out, fine noise frays it
        p=np.stack(np.meshgrid([i*VOX+lo[0]],np.arange(n[1])*VOX+lo[1],np.arange(n[2])*VOX+lo[2],indexing='ij')); q=lambda A,size: map_coordinates(A,[(p[c]/size*m+o[c])%m for c in range(3)],order=1,mode='grid-wrap')[0]
        zz=p[2][0]; k=np.clip(zz/2.5,.25,1); f=F[i]+(k*(1.9*(q(W1,30.)-.42)+1.15*(q(W2,19.)-.42)+.92*(q(W1,7.4)-.42)+.62*(q(W2,4.3)-.42)+.30*(q(W1,1.9)-.42)+.10*q(N1,5.)) if big_ else 0) if big_ else F[i]+k*(1.15*(q(W1,7.)-.42)+.55*(q(W2,3.6)-.42)+.16*q(N1,5.)); foot=np.clip((zz-.25*q(N1,9.))/.35,0,1) if not base else np.clip((zz-base-.55*q(N1,11.)-.7*(q(W2,5.)-.42))/.9,0,1); out[i]=np.clip(f/(.18 if big_ else .20),0,1)*foot
    return out,lo


def sky(path,which,W,samples,threads):
    import bpy,tempfile
    here=os.path.dirname(os.path.abspath(__file__)); [sys.path.append(q) for q in (os.path.join(here,'..','..','blender'),)]; a=sys.argv; sys.argv=['x']; import opening_film as F; sys.argv=a
    bpy.utils.expose_bundled_modules(); import openvdb as vdb
    K=SKIES[which]; az,el=K['sun']; F.SAMPLES,F.W,F.H=samples,W,W//2; s,cam=F.scene(sun=(az,el),clouds=0.,power=1.); c=s.cycles; s.render.use_motion_blur=False; s.render.threads_mode='FIXED'; s.render.threads=threads; c.max_bounces=c.volume_bounces=int(os.environ.get('VB',14)); c.diffuse_bounces=1; c.volume_biased=True; c.volume_step_rate=1.4; c.adaptive_threshold=.03; c.sample_clamp_indirect=0; c.use_denoising=True
    cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; cam.data.longitude_min,cam.data.longitude_max=math.radians(-WIDE/2),math.radians(WIDE/2); cam.data.latitude_min,cam.data.latitude_max=math.radians(LOW),math.radians(HIGH); cam.data.clip_end=2000; cam.matrix_world=__import__('mathutils').Matrix(F.look((0,0,0),(1,0,0)).tolist())
    sun=bpy.data.objects['sun']; sun.data.energy=float(os.environ.get('SUN',11.)); sun.data.color=(1.,.70,.40); sun.data.angle=math.radians(1.2); bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[1].default_value=float(os.environ.get('BLUE',.32))
    n=F.Mat('cloud'); v=n.node('VolumePrincipled'); q=v.node; q.inputs['Color'].default_value=(.9995,.999,.9985,1); q.inputs['Density'].default_value=float(os.environ.get('DENS',5.5)); q.inputs['Density Attribute'].default_value='density'; q.inputs['Anisotropy'].default_value=.55; n.L.new(v,n.o.inputs['Volume']); [n.L.remove(l) for l in list(n.o.inputs[0].links)]; g=np.random.RandomState(9); NO=(worley(96,7,g),worley(96,9,g),noise3(96,3.2,g)); tmp=tempfile.mkdtemp()
    for i,(b,far,w,h,foot,seed,*base) in enumerate(K['clouds']):
        D,lo=heap(w,h,seed,NO,*(base or [0.]),big_=K.get('big',0)); g_=vdb.FloatGrid(); g_.copyFromArray(D,tolerance=.002); g_.name='density'; g_.gridClass=vdb.GridClass.FOG_VOLUME; g_.transform=vdb.createLinearTransform(VOX); f=os.path.join(tmp,'%d.vdb'%i); vdb.write(f,grids=[g_]); o_=bpy.data.volumes.new('c'); o_.filepath=f; o_.materials.append(n.m); ob=bpy.data.objects.new('c%d'%i,o_); s.collection.objects.link(ob); r=math.radians(b); ca,sa=math.cos(r),math.sin(r)
        # the cloud's breadth lies across the line of sight
        M=np.array([[sa,ca,0,far*ca],[-ca,sa,0,far*sa],[0,0,1,foot-9.+far*.0],[0,0,0,1.]])@np.array([[1,0,0,lo[0]],[0,1,0,lo[1]],[0,0,1,lo[2]],[0,0,0,1.]]); ob.matrix_world=__import__('mathutils').Matrix(M.tolist()); print('cloud',i,D.shape,flush=True)
    s.render.film_transparent=True
    if os.environ.get('SEEN'): s.render.use_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=.5-38/WIDE,.5+38/WIDE,0.,31/(HIGH-LOW)          # only what the flight sees
    im=s.render.image_settings; im.file_format='OPEN_EXR'; im.color_depth='16'; im.color_mode='RGBA'; s.render.filepath=path[:-4]+'_clouds.exr'; bpy.ops.render.render(write_still=True)


def read(p):
    import OpenEXR
    with OpenEXR.File(p,separate_channels=True) as f: c=f.parts[0].channels; return np.stack([np.asarray(c[k].pixels,np.float32) for k in ('RGBA' if 'A' in c else 'RGB')],-1)
def compose(path,which):
    """The blue behind the clouds: deep above, pale and warm at the edge of the land, a soft glow where the sun comes up; thin high streaks; the farther and lower a cloud, the more air lies before it."""
    import OpenEXR
    from scipy.ndimage import map_coordinates
    C=read(path[:-4]+'_clouds.exr'); h,w=C.shape[:2]; az=np.radians(np.linspace(WIDE/2,-WIDE/2,w,dtype=np.float32))[None]; el=np.radians(np.linspace(HIGH,LOW,h,dtype=np.float32))[:,None]; e=np.degrees(el); up=np.maximum(e,0)
    K=np.array([(0,1.04,.74,.44),(1.5,.94,.70,.48),(3,.74,.64,.56),(5,.48,.55,.66),(7,.35,.48,.67),(10,.29,.44,.64),(13,.21,.37,.62),(22,.130,.275,.53),(34,.070,.185,.43),(52,.040,.125,.34)] if which in 'GJ' else [(0,.92,.70,.50),(3,.80,.68,.56),(7,.42,.51,.65),(13,.21,.37,.62),(22,.130,.275,.53),(34,.070,.185,.43),(52,.040,.125,.34)],np.float32); B=np.stack([np.interp(np.broadcast_to(up,(h,w)),K[:,0],K[:,i]) for i in (1,2,3)],-1).astype(np.float32); d=np.hypot((np.degrees(az)-16)/34,(e-1)/13); B+=np.exp(-d**2*1.1)[...,None]*np.array((.42,.25,.10),np.float32)
    x,y=np.cos(az)/np.maximum(np.tan(np.maximum(el,.03)),.05)*.5,np.sin(az)/np.maximum(np.tan(np.maximum(el,.03)),.05)*.5; g=np.random.RandomState(77); N=noise2(512,2.6,g); q=lambda a,b,o: map_coordinates(N,[(a*40+o)%512,(b*40+2*o)%512],order=1,mode='grid-wrap'); wx=x+.25*q(x*.5,y*.5,11)*.4; s_=.6*q(wx*1.1+.5*y,y*.35-.2*x,40)+.4*q(wx*3.2+1.4*y,y*.8-.5*x,90); m=np.clip((s_+.55)/1.9,0,1)**1.5*np.clip((e-9)/12,0,1)*(.62+.25*np.exp(-((np.degrees(az)-2)/16)**2)); B=B*(1-m[...,None])+np.array((.98,.80,.66),np.float32)*m[...,None]
    if which=='J': from scipy.ndimage import gaussian_filter,median_filter; C=np.stack([gaussian_filter(median_filter(C[...,i],3),.55) for i in range(4)],-1)          # no grain at the soft undersides
    a=np.clip(C[...,3:],0,1); rgb=C[...,:3]; B*=np.array((.80,.90,1.22),np.float32)
    # the low sun gilds what it meets; the shade keeps lilac and rose from the sky and the land, never grey
    if which=='J':
        l=(rgb@np.array((.3,.5,.2),np.float32))[...,None]/np.maximum(a,.05); hi=np.percentile(l[a>.9],97); q=np.clip(l/hi,1e-3,1.1); px=w/WIDE; lq,wt=np.log(q[...,0]),a[...,0]+1e-4; far_=lambda s_: gaussian_filter(lq*wt,s_*px)/(gaussian_filter(wt,s_*px)+1e-6); gain=np.exp(np.clip(float(os.environ.get('FORM',.25))*(lq-far_(1.1))+float(os.environ.get('FORM',.25))*.7*(lq-far_(.28)),-.9,.9))[...,None]; q=np.clip(q*gain,0,1.15)          # the forms in the shade too: what is darker or lighter than the cloud around it is drawn a little stronger
        s=np.clip((q-.12)/.86,0,1)**1.25; shade,sun_=np.array((.43,.53,.80),np.float32)*float(os.environ.get('SHADE',1.)),np.array((2.12,1.72,1.20),np.float32)*float(os.environ.get('LIT',1.)); rgb=a*(shade*(1-s)+sun_*s)*(.60+.48*q)*(1+.35*(np.clip(gain,.6,1.5)-1)*(1-s))
    l=(rgb@np.array((.3,.5,.2),np.float32))[...,None]/np.maximum(a,.05); hi=np.percentile(l[a>.9],98); q=np.clip(l/hi,0,1.15); g_=np.clip((q-.12)/.95,0,1); tone=np.array((.74,.76,1.10),np.float32)*(1-g_)+np.array((1.34,1.04,.66),np.float32)*g_; rose=np.exp(-((g_-.42)/.24)**2); tone=tone+np.array((.20,-.01,-.07),np.float32)*rose; rgb=rgb if which=='J' else a*tone*(.06+1.16*q**1.05)*float(os.environ.get('CLOUD',1.38)); air=(.10+.62*np.exp(-np.maximum(e,0)/4.6))[...,None]*(.75 if which=='J' else 1); low=np.stack([np.interp(np.broadcast_to(np.minimum(up,9),(h,w)),K[:,0],K[:,i]) for i in (1,2,3)],-1); O=B*(1-a)+(rgb*(1-air)+low*a*air); ground=e<0; O=(hills(O,np.degrees(az),e) if which in 'GJ' else np.where(ground[...,None],np.array((.30,.24,.18),np.float32),O)).astype(np.float32); OpenEXR.File({'compression':OpenEXR.DWAB_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':O.astype(np.float16)}).write(path)
    t=lambda c: np.clip(1-np.exp(-1.55*c),0,1)**(1/2.2); from PIL import Image; Image.fromarray((t(O)*255).astype(np.uint8)).save(path[:-4]+'.png')
def hills(O,az,e):
    """Far hills and woods, one behind the other, each dissolving in the haze towards its foot. Under the horizon the haze simply goes on: no line."""
    edge=np.where(e[:,0]>=0)[0][-1]; O=np.where((e<0)[...,None],O[edge][None],O); g=np.random.RandomState(5); a=az[0]
    for k,(top,var,col,thick) in enumerate(((1.75,.75,(.50,.53,.66),.45),(1.15,.50,(.42,.45,.52),.55),(.62,.26,(.30,.34,.33),.62))):
        x=np.zeros_like(a)
        for o in range(7): x+=np.interp(a*(.055*2**o)*(1+.3*k)+g.uniform(0,300),np.arange(-400,1000),g.normal(size=1400))*.62**o
        if k==2: x+=.35*np.abs(np.interp(a*7+50,np.arange(-800,1400),g.normal(size=2200)))          # crowns of trees
        ridge=np.maximum(top+var*x*.55,.05)[None]; m=np.clip((ridge-e)/.05+.5,0,1); body=np.clip((e+.9)/np.maximum(ridge+.9,.2),0,1)**1.6*thick; O=O*(1-(m*body)[...,None])+np.array(col,np.float32)*(m*body)[...,None]
    k=np.clip((.25-e)/.9,0,1); k=(k*k*(3-2*k))[...,None]; return O*(1-k)+np.array((.52,.43,.355),np.float32)*k          # towards the colour of the last land, so that its end does not show
def noise2(n,beta,g):
    k=np.fft.fftfreq(n)*n; r=np.hypot(k[:,None],(np.fft.rfftfreq(n)*n)[None]); r[0,0]=1; q=np.fft.irfft2(np.fft.rfft2(g.normal(size=(n,n)))*r**(-beta/2)*(r>2),(n,n)); return (q/q.std()).astype(np.float32)


if __name__=='__main__': p=os.path.abspath(sys.argv[1]); os.path.exists(p[:-4]+'_clouds.exr') or sky(p,sys.argv[2],int(os.environ.get('W',1200)),int(os.environ.get('SAMPLES',64)),int(os.environ.get('THREADS',4))); compose(p,sys.argv[2])
