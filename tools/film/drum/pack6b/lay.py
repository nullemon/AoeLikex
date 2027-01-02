# lay.py in out folder first last : lays the strips of a folder into the pictures with a soft edge; says how far the rim differs
import sys,os,numpy as np; from PIL import Image
A,B,S,a,b=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); os.makedirs(B,exist_ok=True)
for n in range(a,b+1):
    f='%s/%d.png'%(S,n+1000)
    if not os.path.exists(f): print(n,'NO STRIP'); continue
    x=np.asarray(Image.open('%s/%d.png'%(A,n+1000)).convert('RGB')).astype(float); I=Image.open(f); q=np.asarray(I.convert('RGBA')); p=q[...,:3].astype(float); k=(q[...,3]>0) if q[...,3].min()==0 else q[...,:3].max(2)>0
    X,Y=np.where(k.any(0))[0],np.where(k.any(1))[0]; x0,x1,y0,y1=X[0]+1,X[-1],Y[0]+1,Y[-1]; yy,xx=np.mgrid[0:1080,0:1920]; d=np.minimum(np.minimum(xx-x0 if x0>3 else xx*0+99,x1-1-xx),np.minimum(yy-y0,y1-1-yy)); w=np.clip(d/12,0,1); w=(w*w*(3-2*w))[...,None]; e=p-x; ring=(d>=0)&(d<12)
    Image.fromarray(np.clip(np.rint(x*(1-w)+p*w),0,255).astype('uint8')).save('%s/%d.png'%(B,n+1000)); print(n,(int(x0),int(y0),int(x1),int(y1)),'rim %.2f'%np.abs(e[ring]).mean(),'mean %.2f'%e[ring].mean(),'inside %.2f'%np.abs(e[d>=12]).mean())
