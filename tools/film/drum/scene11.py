"""Scene 11 of "The Drum": 0:43 to 0:50. From the flag the camera draws back: the broken wall, the host going in, the great fort in clear morning light, the name.
    python scene11.py make                                   once, a minute: the young rider with his hand round the pole -> rider11.blend in HERO_TMP
    python scene11.py first last width samples folder [step]
Pictures 1020..1211 of the film (12 more before and after 1032..1199). File number = picture + 1000. Also needed: host.npz (host.py). PART=x0,x1,y0,y1 draws a part only; TITLE=0 leaves the name out.
The last chord falls on 44.0 s; from 44.3 s the sun runs along the letters."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,_h)
import field
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import RectBivariateSpline
import common, skin
from skin import NT
from scene3 import wave
ease=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x))); sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
TOPZ=9.; DEEP=3.; POLE=np.array([11.2,-1.0]); GAP=(3.6,5.0); HIGH=8.6; FORT=(-190.,-700.,-20.); AIR=dict(far=2600.,mist=.0030,high=6.,foot=0.,low=(.90,.74,.55),mid=(.38,.53,.72),top=(.075,.17,.42),glow=.45,disc=0,cloud=.75,start=6.,mistcol=(1.,.95,.88))
SUN=np.array([.80,.42,.42]); SUN/=np.linalg.norm(SUN)
RIDER11=lambda: os.path.join(common.TMP,'rider11.blend')
def make():
    """the young rider as in scene 2, standing, his right hand closed round the pole (ranks.py of the drummer's scene made the grip)"""
    import importlib.util; s=importlib.util.spec_from_file_location('men2',os.path.join(field.RIDER,'men.py')); m2=importlib.util.module_from_spec(s); s.loader.exec_module(m2)
    [sys.modules.pop(k,None) for k in ('men','hair','fabric','body','skin','mh','common','pose','gun')]; sys.path[:0]=[os.path.join(_h,'figure'),os.path.join(_h,'..','men','scripts')]
    import men, ranks, common as c2; men.MEN['rider']=m2.MEN['rider']; ranks.KIND.append(('rider',(.72,.69,.62),(.52,.235,.030),5)); c2.reset(); col=ranks.man(len(ranks.KIND)-1); bpy.data.libraries.write(RIDER11(),{col},fake_user=True,compress=True); print('written',RIDER11())
def camera(t):
    """one long move back from the flag, quick at first, then slower and slower"""
    x=min(1.,max(-.05,(t-42.9)/6.9)); g=1-(1-max(0,x))**2.7; g=g+.10*min(0,x); d=4.6*(50/4.6)**g; s=1-(1-g)**1.0; flag=np.array([POLE[0]-1.9,POLE[1],TOPZ+HIGH-1.35]); q=(d-4.6)/45.4; a=np.array([flag[0]-9.6*q**.85-.2,flag[1]+d,flag[2]+7.0*q**.9-.5*(1-q)]); p=math.radians(1.5*(1-q)-3.4*q**.5*(1)); w=math.radians(1.2*q); return a,np.array([-math.sin(w)*math.cos(p),-math.cos(w)*math.cos(p),math.sin(p)]),26.
# ---- stone
def stone(air,name,a,b,moss=.5):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeNewGeometry').outputs[0]; c=N.attr('c').outputs[0]; n=N.noise(P,1.1,7,.65,.4); n2=N.noise(P,14,6,.7); run=N.noise(N.scale(P,(1.6,1.6,.14)),1.,5,.6); q=N.mix(N.rng(n,.3,.7),a,b); q=N.mix(1,q,c,'MULTIPLY'); q=N.mix(N.rng(n2,.48,.72,0,.55),q,(.12,.080,.050)); q=N.mix(N.math('MULTIPLY',N.rng(run,.50,.70),moss),q,(.10,.075,.055)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':q,'Roughness':.92,'Specular IOR Level':.25,'Normal':N.bump(N.math('ADD',n,N.math('MULTIPLY',n2,.45)),.06,1.)})); air.veil([N.m]); return N.m
def blocks(name,C,S,Rz,col,m,rng,cut=.045):
    """many squared stones in one mesh: C middles, S half sizes, Rz (n,3,3) turns or None; every edge is worn off"""
    s=np.array([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)],float); n=len(C); V=[]
    for ax in range(3): e=np.ones(3); e[ax]=0; V.append(s[None]*(S[:,None]-cut*e))      # three points at each corner
    V=np.stack(V,2).reshape(n,24,3); V=V+rng.normal(0,.012,V.shape); V=np.einsum('nij,nkj->nki',Rz,V) if Rz is not None else V; V=V+C[:,None]; ix=lambda x,y,z,a: ((x*2+y)*2+z)*3+a; F=[]
    f4=lambda q: F.append(q)
    for ax in range(3):
        u,v=[k for k in range(3) if k!=ax]
        for e in (0,1):
            q=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)): i=[0,0,0]; i[ax]=e; i[u]=a; i[v]=b; q.append(ix(*i,ax))
            f4(q if (e==1)==(ax!=1) else q[::-1])
    for ax in range(3):      # the worn edges along ax
        u,v=[k for k in range(3) if k!=ax]
        for a in (0,1):
            for b in (0,1):
                i=[0,0,0]; i[u]=a; i[v]=b; j=list(i); j[ax]=1; f4([ix(*i,u),ix(*i,v),ix(*j,v),ix(*j,u)])
    F4=np.array(F); K=np.arange(n)[:,None,None]*24; Q=(F4[None]+K).reshape(-1,4); T=[(ix(x,y,z,0),ix(x,y,z,1),ix(x,y,z,2),ix(x,y,z,2)) for x in (0,1) for y in (0,1) for z in (0,1)]; Q=np.r_[Q,(np.array(T)[None]+K).reshape(-1,4)]
    me=bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1,3).tolist(),[],[list(dict.fromkeys(q)) for q in Q.tolist()]); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); c=np.c_[np.repeat(col,24,0),np.ones(n*24)]; me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',c.astype('f').ravel()); return common.link(bpy.data.objects.new(name,me))
def gone(x,z,r=0.):
    """where the wall has fallen: a ragged funnel, wider above"""
    c=GAP[0]+.5*np.sin(z*1.1); w=GAP[1]*(.62+.50*(z/TOPZ)**1.4)+.55*np.sin(z*2.3+1)+.35*np.sin(z*5.1); return np.abs(x-c)<w+r
def wall(air):
    r=np.random.default_rng(6); a=stone(air,'wall',(.36,.245,.140),(.56,.41,.255)); C=[];S=[]; z=-.6; row=0
    while z<TOPZ-.02:
        h=min(r.uniform(.42,.62),TOPZ-z) if TOPZ-z>.75 else TOPZ-z
        for k,y in enumerate(np.linspace(-DEEP+.3,-.3,5)):
            x=-75.+r.uniform(0,1)
            while x<66:
                w=r.uniform(.65,1.45); near=abs(x-GAP[0])<13
                if (k in (0,4) or near) and not gone(x+w/2,z+h/2,r.uniform(-.25,.45)): C.append((x+w/2,y,z+h/2)); S.append((w/2-.004,.30-.004 if near else .30,h/2-.004))
                x+=w
        z+=h; row+=1
    C,S=np.array(C),np.array(S); out=C[:,1]>-.6; C[out,1]+=r.normal(0,.018,out.sum()); col=np.clip(r.normal(1.,.13,(len(C),1)),.6,1.35)*np.c_[np.ones(len(C)),r.normal(1,.03,len(C)),r.normal(.98,.06,len(C))]; blocks('wall',C,S,None,col,a,r)
    core=[(x0,x1) for x0,x1 in ((-75,GAP[0]-13),(GAP[0]+13,66))]
    for x0,x1 in core: bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,-DEEP/2,TOPZ/2-.05),scale=(x1-x0,DEEP-1.0,TOPZ-.1)); bpy.context.object.data.materials.append(a)
    # battlements on both edges; at the gap some are gone
    k=[(-.5,0),(-.5,.52),(-.485,.62),(-.43,.71),(-.33,.785),(-.215,.84),(-.12,.895),(-.05,.95),(0,1.)]; p=np.array(k+[(-x,y) for x,y in k[-2::-1]]); n=len(p); V=np.r_[np.c_[p[:,0]*.92,np.full(n,-.21),p[:,1]*1.25],np.c_[p[:,0]*.92,np.full(n,.21),p[:,1]*1.25]]; me=bpy.data.meshes.new('merlon'); me.from_pydata(V.tolist(),[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,(i+1)%n,(i+1)%n+n,i+n][::-1] for i in range(n)]); me.attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.ones(8*n,'f')); me.materials.append(a); me.update()
    for x in np.arange(-74,65,1.12):
        if gone(x,TOPZ,.75) or abs(x-POLE[0])<1.7: continue
        if abs(x-GAP[0])<11 and r.random()<.22: continue
        o=common.link(bpy.data.objects.new('merlon',me)); o.location=(x,-.24,TOPZ-.02); o.rotation_euler=(r.normal(0,.012),0,r.normal(0,.02)); o.scale=(1,1,r.uniform(.96,1.03)); q=o.modifiers.new('b','BEVEL'); q.width=.03; q.segments=2
    # round towers
    for cx,R,H in ((-31,6.0,12.6),(38,6.4,12.8)):
        C=[];S=[];Q=[]; z=-.6
        while z<H:
            h=r.uniform(.45,.62); m=int(2*math.pi*R/1.0); f=r.uniform(0,6.28)
            for i in range(m): an=f+i*2*math.pi/m; rr=R+.10*max(0,(H-z))/2; C.append((cx+rr*math.cos(an),-1.2+rr*math.sin(an),z+h/2)); S.append((.28,math.pi*rr/m-.004,h/2-.004)); Q.append([[math.cos(an),-math.sin(an),0],[math.sin(an),math.cos(an),0],[0,0,1]])
            z+=h
        blocks('tower',np.array(C),np.array(S),np.array(Q),np.clip(r.normal(1,.13,(len(C),1)),.6,1.35)*np.ones(3),a,r); bpy.ops.mesh.primitive_cylinder_add(radius=R-.1,depth=H,vertices=64,location=(cx,-1.2,H/2-.1)); bpy.context.object.data.materials.append(a)
        for i in range(30): an=i*2*math.pi/30; o=common.link(bpy.data.objects.new('merlon',me)); o.location=(cx+(R-.1)*math.cos(an),-1.2+(R-.1)*math.sin(an),z-.05); o.rotation_euler=(0,0,an+math.pi/2)
    # what fell: a slope of stones on both sides of the gap
    n=1500; u=r.normal(0,1,(n,2)); x=GAP[0]+u[:,0]*3.4; y=-1.5+u[:,1]*3.3; h=heap(x,y); s=np.clip(r.lognormal(-1.15,.45,n),.09,.62); s=np.where(np.abs(x-GAP[0]+.4)<1.9,np.minimum(s,.20),s); S=np.c_[s*r.uniform(.9,1.6,n),s*r.uniform(.7,1.1,n),s*r.uniform(.55,.85,n)]; ax=r.normal(0,1,(n,4)); ax[:,1:]*=.55; ax[:,0]=np.abs(ax[:,0])+.6; ax/=np.linalg.norm(ax,axis=1)[:,None]; th=r.uniform(0,6.28,n); Q=np.array([np.array((Matrix.Rotation(t_,3,'Z')@Quat(q)).to_3x3()) for q,t_ in zip(ax,th)]); blocks('rubble',np.c_[x,y,h-s*.30],S,Q,np.clip(r.normal(1.,.16,(n,1)),.6,1.4)*np.ones(3),a,r,.03); return a
def Quat(q):
    from mathutils import Quaternion
    return Quaternion(q).to_matrix()
def heap(x,y): return 2.1*np.exp(-((np.asarray(x)-GAP[0])/4.4)**2-((np.asarray(y)+1.5)/3.6)**2)+.10*np.sin(np.asarray(x)*2.1)*np.cos(np.asarray(y)*1.7)*(np.exp(-((np.asarray(x)-GAP[0])/5)**2))
def land(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float); u,v=x-FORT[0],y-FORT[1]; q=np.hypot(u/1.12,v/.95)/175.; return heap(x,y)-.25*sm(0,3,np.abs(y+1.5))*0+.5*wave(x,y,70,2)*sm(15,60,-y)-5*sm(60,300,-y)+sm(1.35,.52,q)**1.15*(39+4*wave(u,v,48,3))+(14*sm(700,1700,-y)*(1+wave(x,y,300,4)))
def ground(air):
    r=np.r_[np.linspace(.3,70,260),np.geomspace(70.5,3600,300)]; a=np.linspace(-.92,.92,520); R,A=np.meshgrid(r,a,indexing='ij'); X,Y=2+R*np.sin(A),62-R*np.cos(A); V=np.stack([X,Y,land(X,Y)],-1).reshape(-1,3); N=NT(bpy.data.materials.new('earth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; n=N.noise(P,.022,6,.6); n2=N.noise(P,.5,7,.65); n3=N.noise(P,9,5,.7); c=N.mix(N.rng(n,.38,.62),(.33,.215,.105),(.125,.155,.045)); c=N.mix(N.rng(n2,.40,.68,0,.65),c,(.36,.265,.155)); c=N.mix(N.rng(n3,.5,.75,0,.5),c,(.13,.095,.050)); road=N.attr('road').outputs['Fac']; c=N.mix(N.math('MULTIPLY',road,N.rng(n2,.2,.7,1,.6)),c,(.42,.31,.19)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.95,'Specular IOR Level':.15,'Normal':N.bump(N.math('ADD',n3,N.math('MULTIPLY',n2,2.)),.05,.7)})); air.veil([N.m]); rd=np.exp(-((V[:,0]-way(V[:,1]))/4.5)**2); common.link(bpy.data.objects.new('earth',field.mesh('earth',V,field.quads(*R.shape)[:,::-1],[N.m],road=rd)))
    for d,h,s in ((1900,120,5),(2700,240,8),(3500,400,11)): x=np.linspace(-3000,3000,900); z=h*(.42+.45*wave(x,0*x,620,s)+.10*wave(x,0*x,120,s)); common.link(bpy.data.objects.new('hills',field.mesh('hills',np.r_[np.c_[x,0*x-d,z-8],np.c_[x,0*x-d,0*x-60]],field.quads(2,900),[N.m],road=np.zeros(1800))))
def way(y):
    """the road from the gap to the fort"""
    f=np.maximum(0,-np.asarray(y,float)); return GAP[0]-FORT[0]*0-.16*np.maximum(0,f-25)+9*np.sin(f/75.)*sm(20,90,f)
def host(air,t):
    H=field.Host(air,t); r=np.random.default_rng(17); k=t*24; n=0; busy=[]
    free=lambda x,y,d: all((x-a)**2+(y-b)**2>(d+c)**2 for a,b,c in busy)
    # those who go in: a loose stream over the fallen stones and up the road; each has his own pace, feet do not slide (1.28 m in 24 pictures)
    lanes=[]
    for i in range(420):
        y0=r.uniform(-250,46); off=r.normal(0,1.9 if y0<15 else 4.)*(1+min(1.5,max(0,-y0-20)/60)); lanes.append((y0,off,int(r.integers(0,7)),4*int(r.integers(0,6)),r.uniform(.95,1.06)))
    kept=[]
    for y0,off,q,ph,s in lanes:
        if any(abs(y0-a)<1.25 and abs(off-b)<.75 for a,b in kept): continue
        kept.append((y0,off)); v=1.28*s/24; y=y0-v*(k-1020); narrow=1-.55*math.exp(-((y+1.5)/9)**2); X=lambda y_: float(way(y_))+off*(1-.55*math.exp(-((y_+1.5)/9)**2)); x=X(y); yaw=math.degrees(math.atan2(X(y-.6)-x,.6)); H.put('walk%d'%q,(int(k)+ph)%24,x,y,float(land(x,y))+.10*math.exp(-((y+1.5)/4)**2)-.015,yaw,s); n+=1
    # waiting and gathered: outside before the wall, inside on both sides of the road
    big=[(-17,-34,-35),(23,-46,25),(-34,-78,-20),(41,-96,15),(-6,-150,-30),(30,-170,10),(-70,-140,-40),(18,17,20)]
    for i,(x,y,w) in enumerate(big): x=x if abs(x-float(way(y)))>7 else x+12; H.put('bull%d'%(i%2),int(k)%240+37*(i%4),x,y,float(land(x,y))-.03,w,(1.,1.08,.95)[i%3]); busy.append((x,y,3.))
    for x0,x1,a,b in ((-40,-20,18,30),(30,46,44,60),(-56,-34,92,108),(48,78,70,86),(20,44,120,134),(-30,-8,-22,-13),(14,34,186,204),(-110,-80,170,190)):
        for x,y in field.crowd(r,x0,x1,a,b,(2.0,3.2),3.5,.5,.12):
            if abs(x-float(way(-y)))>6 and free(x,-y,1.4): q=int(r.integers(0,6)); H.put('horse%d'%q,int(k)%240+11*q+66*int(r.integers(0,2)),x,-y,float(land(x,-y))-.02,r.normal(0,14),r.uniform(.95,1.05)); busy.append((x,-y,1.4)); n+=1
    for x0,x1,a,b in ((-20,-7,8,24),(13,32,10,24),(12,30,54,72),(-34,-12,48,66),(36,62,22,40),(-70,-44,40,62),(-84,-56,72,90),(-30,-6,92,116),(10,40,92,112),(52,84,100,124),(-8,-2,-40,-6),(13,40,-30,-7),(-60,-40,-20,-5),(-80,-40,122,150),(-22,14,140,170),(40,80,150,176),(-130,-90,110,140),(-60,-20,186,220),(20,70,214,240),(-140,-80,210,250),(-30,20,250,290),(80,140,190,230),(-110,-50,280,320)):
        for x,y in field.crowd(r,x0,x1,a,b,(1.0,1.5) if a<100 else (1.25,1.9),1.55 if a<100 else 2.1,.24,.10):
            if abs(x-float(way(-y)))>4.2+.02*y and free(x,-y,.7) and not (-4.3<-y<1.2): H.put('foot%d'%r.integers(0,12),0,x,-y,float(land(x,-y))-.02,r.normal(0,16)+(r.uniform(-150,150) if r.random()<.12 else 0),r.uniform(.95,1.05),(.012*math.sin(t*1.3+x*1.7),.010*math.sin(t*1.1+y*2.3))); n+=1
    for x in list(r.uniform(-24,-3,12))+list(r.uniform(-60,-38,6))+list(r.uniform(16,32,7)):       # on the wall
        if not gone(x,TOPZ,1.2): H.put('foot%d'%r.integers(0,12),0,x,-1.3+r.uniform(-.7,.3),TOPZ,r.uniform(-50,50),r.uniform(.96,1.04))
    print('figures',n,'shapes',len(H.have)); return busy
# ---- the flag
def flag(air,t):
    """a plain flag, deep red with a gold edge, no sign on it; its movement is the real cloth of tools/film/startflags.npz"""
    z=np.load(os.path.join(field._r,'tools','film','startflags.npz'))['chauhan_q']; f=(t*24*.92+300)%959; i=int(f); g=f-i; q=(z[i]*(1-g)+z[i+1]*g).reshape(31,19,3)/8192.; q[...,2]+=960/8192.; q=q*1.55; u,v=np.linspace(0,1,31),np.linspace(0,1,19); U,W=np.linspace(0,1,181),np.linspace(0,1,109); Q=np.stack([RectBivariateSpline(u,v,q[...,c],s=0)(U,W) for c in range(3)],-1)
    P=np.stack([POLE[0]-.045-Q[...,0],POLE[1]-Q[...,1],TOPZ+HIGH-.12+Q[...,2]],-1); d=np.linalg.norm(np.diff(P,axis=0),axis=-1); a=np.r_[np.zeros((1,109)),np.cumsum(d,0)]; b=np.c_[np.zeros(181),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=-1),1)]; edge=np.minimum(np.minimum(b,b[:,-1:]-b),a[-1:]-a)
    N=NT(bpy.data.materials.new('flag')); uv=N.attr('uv').outputs[1]; e=N.attr('edge').outputs['Fac']; s=N.add('ShaderNodeSeparateXYZ',{0:uv}).outputs; wv=N.add('ShaderNodeTexWave',{'Vector':uv,'Scale':210.},bands_direction='X').outputs[1]; wv2=N.add('ShaderNodeTexWave',{'Vector':uv,'Scale':210.},bands_direction='Y').outputs[1]; n=N.noise(uv,3.,5,.6); band=N.math('MULTIPLY',N.math('GREATER_THAN',e,.045),N.math('LESS_THAN',e,.135)); thin=N.math('MULTIPLY',N.math('GREATER_THAN',e,.165),N.math('LESS_THAN',e,.180)); c=N.mix(N.rng(n,.3,.7),(.34,.022,.016),(.44,.034,.022)); c=N.mix(N.math('MAXIMUM',band,thin),c,(.60,.33,.075)); c=N.mix(.12,c,N.mix(1,c,wv,'MULTIPLY')); sh=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.62,'Sheen Weight':.35,'Normal':N.bump(N.math('ADD',N.math('MULTIPLY',wv,.5),N.math('ADD',N.math('MULTIPLY',wv2,.5),N.math('MULTIPLY',n,3.))),.0012,.5)}); N.out(N.add('ShaderNodeMixShader',{0:.42,1:sh,2:N.add('ShaderNodeBsdfTranslucent',{0:N.mix(1,c,(1.5,1.3,1.1),'MULTIPLY')})})); air.veil([N.m])
    me=field.mesh('flag',P.reshape(-1,3),field.quads(181,109),[N.m],edge=edge.ravel()); me.attributes.new('uv','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([a,b,0*a],-1).astype('f').ravel()); o=common.link(bpy.data.objects.new('flag',me)); s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=.004
    import gun; w=gun.wood(); br=gun.brass('polebrass',True); ring=lambda z_,r_,k=20: np.c_[POLE[0]+r_*np.cos(np.arange(k)*2*np.pi/k),POLE[1]+r_*np.sin(np.arange(k)*2*np.pi/k),np.full(k,z_)]; gun.loft('pole',[ring(TOPZ-.3,.036),ring(TOPZ+4,.034),ring(TOPZ+HIGH,.026)],w); gun.loft('knob',[ring(TOPZ+HIGH+z_,r_) for z_,r_ in ((-.05,.030),(0,.045),(.03,.075),(.08,.095),(.14,.085),(.19,.045),(.22,.030),(.25,.045),(.30,.036),(.42,.002))],br)
    for z_ in (-.14,-.75,-1.35,-1.95): 
        p=TOPZ+HIGH+z_; gun.loft('tie',[ring(p-.03,.030),ring(p-.022,.043),ring(p+.022,.043),ring(p+.03,.030)],br)
    air.veil([w,br]); 
    # his footing: stones wedged round the pole
    r=np.random.default_rng(3); C=np.array([(POLE[0]+.34*math.cos(q_),POLE[1]+.30*math.sin(q_),TOPZ+.10) for q_ in (.4,1.6,2.9,4.1,5.4)]); 
    return C
def rider(air,t):
    with bpy.data.libraries.load(RIDER11()) as (a,b): b.collections=[x for x in a.collections if x.startswith('man')]
    c=b.collections[0]; g=c['grip'][:]; yaw=math.radians(152); M=Matrix.Translation((POLE[0],POLE[1],TOPZ+.0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(.006*math.sin(t*1.7),4,'X')@Matrix.Translation((-g[0],-g[1],0)); o=common.link(bpy.data.objects.new('rider',None)); o.instance_type='COLLECTION'; o.instance_collection=c; o.matrix_world=M; return c
def title(a,d,ln,t):
    """the letters stand before the camera, metal, lit by the same morning; they come out of the light one after the other"""
    if os.environ.get('TITLE')=='0' or t<44.2: return
    z=np.load(os.path.join(_h,'title_letters.npz')); f=Vector(d).normalized(); rt=f.cross(Vector((0,0,1))).normalized(); up=rt.cross(f); D=3.0; px=36/ln*D        # px: width of the picture at that depth
    B=Matrix((rt,up,-f)).transposed().to_4x4(); wide=dict(name=.72,by=.30); at=dict(name=.200,by=.143)
    lamp=bpy.data.collections.new('letters')
    for k in ('name','by'):
        V=z[k+'_v']/8000.; F=z[k+'_f']; S=z[k+'_s']/8000.; E=z[k+'_e']; w=np.ptp(V[:,0]); s=wide[k]*px/w; h=np.minimum(V[:,2],.075)*.95+.012*np.minimum(1,V[:,2]/.004); x=V[:,0]/w+.5
        deep=.10; n=len(S); P=np.r_[np.c_[V[:,0],V[:,1]-.5,h],np.c_[S[:,0],S[:,1]-.5,0*S[:,0]],np.c_[S[:,0],S[:,1]-.5,0*S[:,0]-deep]]; m=len(V); Q=np.r_[np.c_[F,F[:,2]],np.c_[E[:,0]+m,E[:,0]+m+n,E[:,1]+m+n,E[:,1]+m]]; Q=[list(dict.fromkeys(q)) for q in Q.tolist()]
        N=NT(bpy.data.materials.new('letter_'+k)); X=N.attr('x').outputs['Fac']; o_=N.add('ShaderNodeTexCoord').outputs[3]; nz=N.noise(o_,2.2,6,.65); nf=N.noise(o_,26,5,.7); g0=(t-(44.3 if k=='name' else 45.5))/(1.5 if k=='name' else 1.0); on=N.math('SUBTRACT',N.math('MULTIPLY',g0*1.35,1.),N.math('ADD',X,N.math('MULTIPLY',nz,.10))); show=N.rng(on,-.06,.16,0,1,True); flash=N.math('MULTIPLY',N.rng(on,-.04,.05,0,1,True),N.rng(on,.05,.42,1,0,True))
        c=N.mix(N.rng(nf,.42,.72,0,.55),(.92,.60,.24),(.42,.20,.065)); b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Metallic':1.,'Roughness':N.rng(nf,.3,.7,.24,.42),'Normal':N.bump(N.math('ADD',nz,N.math('MULTIPLY',nf,.35)),.05,.35),'Emission Color':(1.,.66,.28),'Emission Strength':N.math('MULTIPLY',flash,1.5)}); N.out(N.add('ShaderNodeMixShader',{0:show,1:N.add('ShaderNodeBsdfTransparent'),2:b}))
        me=bpy.data.meshes.new(k); me.from_pydata(P.tolist(),[],Q); me.materials.append(N.m); me.attributes.new('x','FLOAT','POINT').data.foreach_set('value',np.r_[x,S[:,0]/w+.5,S[:,0]/w+.5].astype('f')); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28)); o=common.link(bpy.data.objects.new(k,me)); o.matrix_world=Matrix.Translation(Vector(a)+f*D+up*(at[k]*px))@B@Matrix.Scale(s,4); lamp.objects.link(o); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
        # a dark edge behind each letter, so that the name reads before a bright sky
        q=o.copy(); q.data=me.copy(); K=NT(bpy.data.materials.new('edge_'+k)); K.out(K.add('ShaderNodeMixShader',{0:N_show(K,g0),1:K.add('ShaderNodeBsdfTransparent'),2:K.add('ShaderNodeBsdfPrincipled',{'Base Color':(.030,.010,.007),'Roughness':.6})})); q.data.materials.clear(); q.data.materials.append(K.m); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); T=np.zeros((len(v),2)); si=np.arange(n); nx=S[E[:,1]]-S[E[:,0]]; nn=np.zeros((n,2)); np.add.at(nn,E[:,0],np.c_[nx[:,1],-nx[:,0]]); np.add.at(nn,E[:,1],np.c_[nx[:,1],-nx[:,0]]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
        from scipy.spatial import cKDTree
        j=cKDTree(S).query(V[:,:2])[1]; T[:m]=nn[j]*(V[:,2]<.004)[:,None]; T[m:m+n]=T[m+n:]=nn; v[:,:2]+=T*(.020 if k=='name' else .032); v[:,2]=np.where(np.arange(len(v))<m,-.10,v[:,2]-.10); q.data.vertices.foreach_set('co',v.ravel()); q.data.update(); common.link(q); q.visible_shadow=q.visible_diffuse=q.visible_glossy=False; lamp.objects.link(q)
    def light(e,c,off,size): l=common.light('AREA',e,c,tuple(Vector(a)+f*D+rt*off[0]+up*off[1]-f*off[2]),tuple(Vector(a)+f*D+up*.5),size); l.light_linking.receiver_collection=lamp; return l
    light(60,(1,.84,.60),(-2.6,1.6,1.4),.8); light(26,(1,.93,.82),(1.2,2.6,2.2),1.8); light(14,(.62,.76,1.),(2.8,-.6,1.2),1.2)
def N_show(K,g0):
    X=K.attr('x').outputs['Fac']; nz=K.noise(K.add('ShaderNodeTexCoord').outputs[3],2.2,6,.65); return K.rng(K.math('SUBTRACT',g0*1.35,K.math('ADD',X,K.math('MULTIPLY',nz,.10))),-.06,.16,0,1,True)
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); a,d,ln=camera(t); air=field.Air(SUN,**AIR); air.t=t; part=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None; has=lambda k: part is None or k in part
    if has('rider'): rider(air,t); air.veil(list(bpy.data.materials))
    air.world(); flag(air,t)
    if has('wall'): wall(air)
    ground(air); field.fort(air,FORT,200.,1.15)
    busy=host(air,t) if has('host') else []
    r=np.random.default_rng(9); P=[]
    while len(P)<95:
        y=-r.uniform(22,560); x=r.uniform(-1,1)*(30+.75*-y); 
        if abs(x-float(way(y)))>12+.03*-y and math.hypot(x-FORT[0],y-FORT[1])>150 and all(math.hypot(x-q[0],y-q[1])>5+q[2] for q in busy): P.append((x,y,float(land(x,y)),r.choice([.8,1.,1.3,1.6,2.])*r.uniform(.85,1.15)))
    field.trees(air,P)
    field.wisps(air,[(-20,-210,-4.5,420,12,.45),(10,-330,-5,620,18,.6),(-60,-470,-4,900,30,.65)],t)
    common.light('SUN',5.6,(1,.80,.56),tuple(SUN*50),(0,0,0),math.radians(.6)); title(a,d,ln,t)
    dist=np.linalg.norm(a-np.array([POLE[0]-1.5,POLE[1],TOPZ+HIGH-1.3])); D=3.0; focus=a+d*max(3.,dist); field.finish(a,a+d*10,ln,11. if t<44.2 else 0,focus,w,spp,out,seed,float(os.environ.get('EXPO',-.05)),'AgX - High Contrast',clamp=12.)
if __name__=='__main__': make() if sys.argv[1:]==['make'] else field.film(draw)
