"""The rise after the sixth century: land, wall, guns and people together, the camera climbs from picture 72 on.
   python rise8.py field <first> <last> <width> <samples> <folder> [part of n, n]    -> r6_<k+100>.exr       (the commander: RISE=1 python cmd8.py draw 6 72 100 1920 14 <folder>)
   python rise8.py film <folder of the land and the sixth century> <folder of r6 and the commander> out.mp4 [only one picture: k out.png]"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import set8 as S
if sys.argv[1]=='field':
    from draw8 import *
    a,b,w,spp=map(int,sys.argv[2:6]); d=sys.argv[6]; F=Field(6,w,spp); G=F.G; A=F.A
    for o in list(bpy.context.scene.objects): o.visible_camera=True
    G.mesh(A,(0.,1.),-44*D,44*D,rmax=3800,near=70,nr=700,na=800); S.water(A); S.cliffs(6,A); S.plants(6,A,G); T8.wall(A,gap=True)
    for o in bpy.context.scene.objects:
        if o.type=='LIGHT': o.visible_camera=False
    bpy.context.scene.world.cycles_visibility.camera=True; r=F.sc.render; r.film_transparent=False; r.use_border=False; n,m=(int(sys.argv[7]),int(sys.argv[8])) if len(sys.argv)>8 else (0,1)
    for k in range(a+n,b+1,m):
        o=os.path.join(d,'r6_%03d.exr'%(k+100))
        if os.path.exists(o): continue
        t=time.time(); S.fly(k); F.draw(k,o); print('RISE',k,round(time.time()-t,1),'s',field.peak(),'GB',flush=True)
if sys.argv[1]=='film':
    import comp8 as C, numpy as np, cv2; from see8 import read; W,H=C.W,C.H; d,e,out=sys.argv[2:5]; one=int(sys.argv[5]) if len(sys.argv)>5 else None; R=np.random.default_rng(61)
    # the curtain: clouds that hang over the field; the camera climbs into them
    L=[(R.uniform(-.1,1.1)*W,R.uniform(-.05,1.1)*H,R.uniform(.55,1.1),R.uniform(0,1),R.uniform(-1,1),int(R.integers(0,3)),R.uniform(3,10)) for _ in range(150)]; last=None
    def picture(k):
        global last
        if k<72: return C.picture(d,6,k)
        S.fly(k); f=f'{e}/r6_{k+100:03d}.exr'; B,A,F=C.build(6)
        if os.path.exists(f):
            q=read(f); img=np.ascontiguousarray(C.scale(q['rgba'][...,:3]),'f4'); z=C.scale(q['z'],cv2.INTER_NEAREST); v=min(1,(k-72)/5.)
            C.glow(img,F,k,z,6); B.draw(img,k,6,z); c=C.layer(e,'c',6,k)
            if c is not None: c=C.scale(c['rgba'],cv2.INTER_LINEAR); img=img*(1-c[...,3:])+c[...,:3]
            last=img.copy()
        else: img=cv2.GaussianBlur(last,(0,0),6)
        t=(k-72)/24.; g=np.clip((t-.45)/1.15,0,1)
        for x,y,s,w,ro,kind,age in L:      # every cloud comes near at its own time: it grows, goes outward and closes the sight
            u=(t-.42-.85*w)/1.05
            if u<=0: continue
            u_=min(u,1.6); big=(620+1500*u_**1.3)*s; X=W/2+(x-W/2)*(1+.5*u_); Y=H*.55+(y-H*.55)*(1+.5*u_)+120*u_; C.stamp(img,C.sprite(kind,age+2*u_),X,Y,big,ro+.25*u_,min(.80,1.1*u)*(.75+.25*g),(.74,.62,.50),6)
        yy=np.linspace(0,1,H)[:,None,None]; fog=np.array([.50,.285,.15],'f4')*(1.15-.45*yy); a=.55*g**1.6; img=img*(1-a)+fog.astype('f4')*a
        o=C.grade(img,6,k); v=(k-71)/6.
        return o if v>=1 else C.picture(d,6,k)*(1-v)+o*v      # the first moments glide from the still camera into the climb
    if one is not None: cv2.imwrite(sys.argv[4],C.bgr(picture(one)))
    else:
        p=C.encode(out)
        for k in range(60,132): p.stdin.write(C.bgr(picture(k)).tobytes())
        p.stdin.close(); p.wait()
