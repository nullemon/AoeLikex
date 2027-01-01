"""where old and new flag of the storm rider stand in the picture -> fortbox.json, fortmask/*.png"""
import sys,os,json; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender')); sys.argv=['x','draw','.','0']; import numpy as np, cv2, opening_fort as FO, bake_fort as B
K=FO.unpack('fort'); A=K['flag'].astype(float); N=np.load('flagfort.npz')['P'].astype(float); J={}; os.makedirs('fortmask',exist_ok=True); g=FO.OC.grid_faces
def pr(P,t): M=FO.eye_at(t); q=(P@FO.TILT[:3,:3].T+FO.TILT[:3,3]-M[:3,3])@M[:3,:3]; k=27/36*1920; z=-q[:,2]; return np.stack([960+q[:,0]/z*k,540-q[:,1]/z*k],1),z
for k in range(0,144):
    m=np.zeros((1080,1920),np.uint8); new=m.copy(); old=m.copy()
    for d in (0,1):
        for w in (0,.15) if d==0 else ():
            t=(k+w)/24; M=B.pole_f(t); L=float(B.PF['p']); tip=(M@[0,0,L,1])[:3]; P0=A[k]*(1-w)+A[k+1]*w+tip-[0,0,L]; P1=N[k+1]*(1-w)+N[k+2]*w+[B.VX*t,0,0]; H=np.array([(M@[0,0,z,1])[:3] for z in (L+.16,L-.05,L-1.4)])
            for P,f,to in ((P0,g(33,21),old),(P1,g(B.NU,B.NV),new)):
                q,z=pr(P,t)
                if z.min()>.4: [cv2.fillConvexPoly(w_,np.round(np.clip(q[e],-4000,6000)).astype(np.int32),255) for e in f for w_ in (m,to)]
            q,z=pr(H,t)
            if z.min()>.4: [cv2.line(w_,*[tuple(int(c) for c in np.clip(x,-4000,6000)) for x in (q[i],q[i+1])],255,7) for i in (0,1) for w_ in (m,new)]
    if m.any():
        el=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); cv2.imwrite('fortmask/%04d_new.png'%k,cv2.dilate(new,el(9))); cv2.imwrite('fortmask/%04d_old.png'%k,cv2.dilate(old,el(45)))
        m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))); cv2.imwrite('fortmask/%04d.png'%k,m); y,x=np.where(m); p=40; J[k]=[max(0,(x.min()-p)/1920),min(1,(x.max()+p)/1920),max(0,1-(y.max()+p)/1080),min(1,1-(y.min()-p)/1080)]
json.dump(J,open('fortbox.json','w')); print(len(J),list(J)[:1],list(J)[-1:],{k:np.round(v,2).tolist() for k,v in J.items() if k%10==0})
