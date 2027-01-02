"""Every second picture of a slow shot worked out from its two neighbours: the layers without mist are moved along the flow and mixed; mist, light and grain are then laid over all pictures alike by air.py.
    python tween.py <folder> first last        writes fNNN.npz for every picture that has no EXR but two neighbours"""
import sys,os,numpy as np,cv2,air
def flow(a,b):
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(0); g=lambda r: (np.clip(r.mean(-1)*3.2,0,1)**.45*255).astype('u1'); A,B=g(a),g(b); return D.calc(A,B,None),D.calc(B,A,None)
def warp(x,f,t): h,w=x.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); return np.dstack([cv2.remap(x[...,i:i+4],X-f[...,0]*t,Y-f[...,1]*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for i in range(0,x.shape[2],4)])
if __name__=='__main__':
    d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); p=lambda k: f'{d}/f{k:03d}'
    for k in range(a,b+1):
        if os.path.exists(p(k)+'.exr') or os.path.exists(p(k)+'.npz') or not (os.path.exists(p(k-1)+'.exr') and os.path.exists(p(k+1)+'.exr')): continue
        A,B=air.read(p(k-1)+'.exr'),air.read(p(k+1)+'.exr'); f,g=flow(A[0],B[0]); pack=lambda q: np.dstack([q[0]/(.15+q[0]),q[1],q[2]/(q[2]+60),q[3],q[4]]); m=.5*(warp(pack(A),f,.5)+warp(pack(B),g,.5)); q=np.clip(m[...,4],0,.9995)
        np.savez(p(k)+'.t.npz',rgb=(.15*(c:=np.clip(m[...,:3],0,.995))/(1-c)).astype('f2'),a=np.clip(m[...,3],0,1).astype('f2'),d=(60*q/(1-q)).astype('f4'),hi=m[...,5].astype('f4'),who=np.clip(m[...,6],0,1).astype('f2')); os.replace(p(k)+'.t.npz',p(k)+'.npz'); print('tween',k,flush=True)
