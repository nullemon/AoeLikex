"""Version 6: the other army comes over a ridge in the storm. Figures of host.py, new ridge, new banners (plain, without signs), light from behind.
    python ridge.py first last width samples folder [step]      -> fNNN.exr (figures and ridge with alpha; film.py puts storm sky, lightning and rain behind and before them)      HERO_TMP with host.npz"""
import sys,os,math,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.environ['SCENE2'],os.path.join(H,'..'),os.path.join(H,'..','..','men','scripts')]
import mh, field, common, bpy, numpy as np
from skin import NT
a0,a1,w,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True)
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def land(x,y):
    """the ridge: its crest runs across the picture at y=0 and sinks to the right; behind it (y<0) the ground falls away"""
    x,y=np.asarray(x,float),np.asarray(y,float); crest=1.6*np.sin(x*.045+.6)+.5*np.sin(x*.17+1.)+.16*np.sin(x*.9)*np.cos(y*.7); return crest-.0125*y*y*(y<0)-.016*y*y*(y>0)+.05*np.sin(x*3.1+y*2.3)
SPEED=1.28
def draw(k):
    common.reset(); t=k/24; sc=bpy.context.scene; AIR=field.Air((.2,-1,.3),foot=-60.,mist=0.,far=1e7,disc=0.,cloud=0.,glow=0.,low=(.030,.040,.062),mid=(.022,.030,.050),top=(.012,.018,.032)); AIR.t=t; AIR.world(); A=field.Host(AIR,t); r=np.random.default_rng(8)
    x=np.linspace(-46,46,420); y=np.r_[np.linspace(-26,-4,40),np.linspace(-3.8,20,160)]; X,Y=np.meshgrid(x,y,indexing='ij'); N=NT(bpy.data.materials.new('earth')); P=N.add('ShaderNodeNewGeometry').outputs[0]; N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':N.mix(N.rng(N.noise(P,.8,7,.65),.35,.65),(.030,.026,.018),(.075,.062,.038)),'Roughness':.55,'Normal':N.bump(N.noise(P,3.,6,.7),.25,.8)})); common.link(bpy.data.objects.new('ridge',field.mesh('ridge',np.stack([X,Y,land(X,Y)],-1).reshape(-1,3),field.quads(*X.shape),[N.m])))
    g=r.random((60000,2)); G=np.c_[(g[:,0]-.5)*80,-5+g[:,1]**1.2*22,0*g[:,0]]; G[:,2]=land(G[:,0],G[:,1])-.02; field.grass(AIR,G,.34,3,t*1.8,((.05,.05,.025),(.12,.10,.05)),2.6,.004)
    step=SPEED*t
    def man(i,x,y0,sz=1.): y=y0+step; A.put('walk%d'%(i%7),k+5*i,x,y,float(land(x,y)),180+r.normal(0,5),sz)
    i=0
    for y0 in (-1.2,-3.0,-4.7,-6.6,-8.6,-10.8):      # ranks that come up over the crest one after the other
        for x in np.arange(-34,34,1.15):
            if r.random()<.90 and min(abs(x-q) for q in (-15.5,-3.,9.,21.))>1.5: man(i,x+r.normal(0,.2),y0+r.normal(0,.35),r.uniform(.96,1.06)); i+=1
    for j,x in enumerate((-15.5,-3.,9.,21.)): yh=-.4-.5*j%2+.25*step; A.put('horse%d'%j,k+17*j,x,yh,float(land(x,yh))-.02,180+r.normal(0,8),1.05)
    for j,(x,y0) in enumerate(((-25.,-9.),(15.5,-7.5))): yh=y0+.3*step; A.put('bull%d'%j,k+20*j,x,yh,float(land(x,yh))-.05,180+(8,-10)[j],1.08)
    # banners: long forked cloths, dark, without any sign
    for j,(x,y0,h,c) in enumerate(((-20.3,-1.6,5.6,(.035,.060,.045)),(-10.,-2.4,6.2,(.10,.085,.06)),(-.2,-1.0,5.9,(.035,.060,.045)),(5.4,-3.4,6.4,(.02,.02,.022)),(12.2,-1.4,5.7,(.10,.085,.06)),(24.5,-2.2,6.1,(.035,.060,.045)),(-29.,-2.8,6.,(.02,.02,.022)))):
        y=y0+step; z=float(land(x,y)); M=NT(bpy.data.materials.new('cloth%d'%j)); M.out(M.add('ShaderNodeMixShader',{0:.45,1:M.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.7}),2:M.add('ShaderNodeBsdfTranslucent',{0:tuple(2.2*q for q in c)})})); W=NT(bpy.data.materials.new('wood%d'%j)); W.out(W.add('ShaderNodeBsdfPrincipled',{'Base Color':(.05,.035,.02),'Roughness':.6})); sway=.05*math.sin(1.9*t+j)
        common.stick((x,y,z),(x+sway*h,y,z+h),.026,W.m); nu,nv=60,22; U,V=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij'); L=2.5+.4*(j%3); hh=1.35; cut=1-.30*(1-np.abs(2*V-1))*1.; u=U*cut; ph=2*math.pi*(1.35*t+j*.37); wv=u**.8*(.20*np.sin(7.5*u-ph+.9*V)+.07*np.sin(15*u-1.9*ph+2*V)); drop=.35*u*u+.10*u*np.sin(5*u-.8*ph); tap=1-.35*u
        Q=np.stack([x+sway*(h-hh*V)+L*u*.95,y+wv*1.0,z+h-.08-hh*(.5+(V-.5)*tap)-drop+.3*wv*.4],-1); common.link(bpy.data.objects.new('banner',field.mesh('banner',Q.reshape(-1,3),field.quads(nu,nv),[M.m])))
    common.light('SUN',5.5,(.62,.76,1.),(8,-40,17),(0,0,0),math.radians(3)); common.light('SUN',.35,(1.,.55,.28),(-20,30,8),(0,0,0),math.radians(5))
    e=np.array([-2.+.012*k,27.-.035*k,-1.1]); common.camera(tuple(e),(e[0]*.6,0.,3.7),40,fstop=8,focus=(0,0,2)); common.setup((w,round(w*9/16/2)*2),spp,.03); c=sc.cycles; c.max_bounces=3; c.seed=k; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; I=sc.render.image_settings; I.file_format='OPEN_EXR'; I.color_mode='RGBA'; I.color_depth='16'; sc.cycles_curves.shape='RIBBONS'; sc.render.use_motion_blur=False
    sc.render.filepath=os.path.abspath(f'{out}/f{k:03d}.exr'); bpy.ops.render.render(write_still=True)
for k in range(a0,a1+1,st):
    if os.path.exists(f'{out}/f{k:03d}.exr'): continue
    q=time.time(); draw(k); field.tidy(); print('PICTURE',k,round(time.time()-q),'s',field.peak(),'GB',flush=True)
