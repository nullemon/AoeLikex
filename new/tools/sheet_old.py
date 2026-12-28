from PIL import Image, ImageDraw
import numpy as np, sys
def col(im):
    a=np.array(im.convert('RGBA')).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; m=np.maximum(r,b); t=(m>20)&(g<m*.62)&(abs(r-b)<m*.45)&(a[...,3]>200); L=np.minimum(1,m/255*1.12)[...,None]; q=(g/np.maximum(m,1))[...,None]
    a[...,:3]=np.where(t[...,None],(np.array((200,55,45))*(1-q)+255*q)*L,a[...,:3]); return Image.fromarray(a.astype(np.uint8))
def sheet(out,names,cols,d='../work/bld/'):
    I=[col(Image.open(d+n+'.png')) for n in names]; w=max(i.width for i in I)+10; h=max(i.height for i in I)+18; S=Image.new('RGBA',(w*cols,h*-(-len(I)//cols)),(98,128,58,255)); D=ImageDraw.Draw(S)
    for k,(n,i) in enumerate(zip(names,I)): x,y=k%cols*w,k//cols*h; S.alpha_composite(i,(x+(w-i.width)//2,y+h-i.height)); D.text((x+4,y+2),n,fill='white')
    S.convert('RGB').save(out)
if __name__=='__main__': sheet(sys.argv[1],sys.argv[3:],int(sys.argv[2]))
