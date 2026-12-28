import sys, numpy as np
from PIL import Image
d,n=sys.argv[1],int(sys.argv[2]); F=[np.asarray(Image.open('%s/%04d.png'%(d,f)).convert('L').resize((480,270),3),float) for f in range(n)]
m=np.array([f.mean() for f in F]); s=np.abs(m[2:]-2*m[1:-1]+m[:-2]); print('mean', m[::8].round(1)); print('jumps >1.2 at', [(i+1,round(x,2)) for i,x in enumerate(s) if x>1.2])
dark=np.array([np.quantile(f,.3) for f in F]); q=np.abs(dark[2:]-2*dark[1:-1]+dark[:-2]); print('dark part jumps', [(i+1,round(x,2)) for i,x in enumerate(q) if x>.8])
def shift(a,b):
    a=a-a.mean(); b=b-b.mean(); w=np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1])); X=np.fft.fft2(a*w)*np.conj(np.fft.fft2(b*w)); r=np.fft.ifft2(X/(abs(X)+1e-3)).real; i=np.unravel_index(r.argmax(),r.shape); return [int((j+k//2)%k-k//2) for j,k in zip(i,r.shape)]
if n>150: print('camera at rest: shift of the hill between 145 and later', [shift(F[145][60:200,100:380],F[k][60:200,100:380]) for k in (150,170,200)]); R=np.stack(F[150:n]); sd=R.std(0); print('hold: std median',np.median(sd).round(2),'sky',np.median(sd[:60]).round(2),'95%',np.quantile(sd,.95).round(1))
S=Image.new('RGB',(1920,1080))
for i,f in enumerate(np.linspace(4,n-2,9).astype(int)): S.paste(Image.open('%s/%04d.png'%(d,f)).resize((640,360),3),((i%3)*640,(i//3)*360))
S.save('sheet.png')
