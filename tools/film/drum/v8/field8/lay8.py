"""Only land and people laid together, to look at.   python lay8.py <folder> <century> <picture> out.png [stops]"""
import sys,os,numpy as np,cv2; from see8 import *
DEEP=1.25
def lay(L,P,Sh=None,DEEP=DEEP):
    """people over land: grass and walls that stand before a man hide him, his shadow lies on what is there"""
    h,w=L['z'].shape; a=P['rgba'][...,3:]; rgb=P['rgba'][...,:3]; who=a[...,0]>.02; z_=np.where(P['z']>1e8,0,P['z']); z_=np.maximum(z_,cv2.dilate(z_,np.ones((3,3),'u1'))*(z_==0)); hid=(L['z']<z_-np.where(z_>24,2.4,.35))&who; m=cv2.GaussianBlur(hid.astype('f4'),(0,0),.5)[...,None]; out=L['rgba'][...,:3]
    if Sh is not None: q=np.clip(cv2.resize(Sh['rgba'][...,3],(w,h),interpolation=cv2.INTER_CUBIC),0,1); q=q*(L['z']<400)*cv2.GaussianBlur(np.clip((L['z']-24)/3,0,1),(0,0),1.5)*np.exp(-np.minimum(L['z'],1e4)/380.); out=out*(1-.94*q[...,None])
    l=rgb.sum(-1,keepdims=True)/3/np.maximum(a,.05); near=np.clip((125-np.where(z_>0,z_,60))/60,0,1)[...,None]; rgb=rgb*(1-near*(1-np.minimum(1,l/(l+.055*DEEP)*(1+.055*DEEP/.34)))); rgb=np.maximum(rgb+(rgb-rgb.mean(-1,keepdims=True))*.28*near,0)      # the men stand out of the haze
    return out*(1-a*(1-m))+rgb*(1-m),np.where(who&~hid,np.maximum(z_,1),L['z'])
if __name__=='__main__':
    d,c,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); s=f'{d}/s{c}_{k+100:03d}.exr'; o,z=lay(read(f'{d}/land{c}.exr'),read(f'{d}/p{c}_{k+100:03d}.exr'),read(s) if os.path.exists(s) else None); cv2.imwrite(sys.argv[4],(agx(o,float(sys.argv[5]) if len(sys.argv)>5 else 0)[...,::-1]*255+.5).astype('u1'))
