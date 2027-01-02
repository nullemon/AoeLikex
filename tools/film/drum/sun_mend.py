"""sun_mend.py first last folder_of_finished_pictures new_folder patch_folder [step]: only the patch round the sun is drawn, without the host, once with FLATSUN and once as scene3m.py draws the sun now; the difference is added to the finished picture. Nothing else changes"""
import os,sys,time; a,b,src,dst,pat=int(sys.argv[1]),int(sys.argv[2]),*sys.argv[3:6]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1
X0,X1,Y0,Y1=320,576,240,700; os.environ.update(NOHOST='1',PART='%f,%f,%f,%f'%(X0/1920,X1/1920,1-Y1/1080,1-Y0/1080)); import scene3m as M; import numpy as np; from PIL import Image
import math,bpy; S=M.S; field=M.field; common=S.common; E=[]
def small(t,w,spp,out,seed):
    """sky, plain, hills and far trees only, same camera and lens as S.draw"""
    if not E: E.append(np.array(S.rider(t)[1]))
    common.reset(); e=E[0]; ease=S.ease; a,b,ln=S.camera(t); air=field.Air(S.sun(t),foot=S.FOOT,mist=float(os.environ.get('MIST',.0068)),high=3.2,far=1100,start=5.); air.t=t; air.world(); S.ground(air); land=S.land
    r=np.random.default_rng(9); T=[(x,y,float(land(x,y)),s) for x,y,s in ((-39,-58,1.5),(-52,-92,1.7),(66,-96,1.6),(78,-72,1.4),(-88,-128,1.9),(98,-150,1.8),(34,-205,1.8),(-104,-190,1.7),(-20,-262,1.9),(120,-240,2.),(-150,-250,2.),(70,-300,2.),(-70,-330,2.),(160,-330,2.1),(-180,-380,2.2),(-230,-470,2.4),(190,-450,2.3),(110,-540,2.4),(-170,-620,2.4),(60,-640,2.5),(250,-640,2.6))]; field.trees(air,T)
    common.light('SUN',2.2+3.2*ease((t-10.4)/2.6),(1,.60,.30),tuple(S.LAMP*50),(0,0,0),math.radians(1.2)); q=np.array([e[0],.02,1.62]); f_=(1-ease((t-10.6)/2.2)); far=np.array([0,-26,-5.]); field.finish(a,b,ln,5.6,q*f_+far*(1-f_) if f_>.02 else far,w,spp,out,seed,float(os.environ.get('EXPO',0.)),clamp=12.)
for d in (dst,pat): os.makedirs(d,exist_ok=True)
for i in range(a,b+1,st):
    o='%s/%d.png'%(dst,i+1000); t0=time.time()
    if os.path.exists(o): continue
    P=[]
    for n in ('flat','hill'):
        os.environ.pop('FLATSUN',0)
        if n=='flat': os.environ['FLATSUN']='1'
        q='%s/%d_%s.png'%(pat,i+1000,n); (M.S.draw(i/24,1920,64,q,i+500,.02) if os.environ.get('WHOLE') else small(i/24,1920,64,q,i+500)); M.field.tidy(); P.append(np.asarray(Image.open(q).convert('RGB')).astype(float))
    D=P[1]-P[0]; D[np.abs(D).max(2)<1.5]=0; im=np.asarray(Image.open('%s/%d.png'%(src,i+1000)).convert('RGB')).astype(float).copy(); h,w=D.shape[:2]; im[Y0:Y0+h,X0:X0+w]+=D; Image.fromarray(im.clip(0,255).round().astype('uint8')).save(o+'.part','PNG'); os.replace(o+'.part',o); ys,xs=np.nonzero(D.any(2)); print('SUN',i,'changed',len(ys),'points x',(X0+xs.min(),X0+xs.max()) if len(xs) else '','y',(Y0+ys.min(),Y0+ys.max()) if len(ys) else '','seconds',round(time.time()-t0),flush=True)
