import subprocess,numpy as np,sys
from scipy.ndimage import gaussian_filter,binary_dilation,label
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
W,H=1920,1080
r=subprocess.Popen('ffmpeg -v error -f concat -safe 0 -i l.txt -f rawvideo -pix_fmt rgb24 -'.split(),stdout=subprocess.PIPE)
w=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset fast -crf 11 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 earfix.mp4'.split(),stdin=subprocess.PIPE)
n=0
while True:
    b=r.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); y0,y1,x0,x1=330,560,960,1190
    p=a[y0:y1,x0:x1].astype(float); R,G,B=p[...,0],p[...,1],p[...,2]; red=R-np.maximum(G,B)
    m=gaussian_filter(np.clip((red-22)/40,0,1),2.0)
    L=.3*R+.59*G+.11*B; t=np.stack([L*1.22+14,L*.97+6,L*.86+4],-1); k=(m*.82)[...,None]
    a[y0:y1,x0:x1]=np.clip(p*(1-k)+t*k,0,255); q=a[470:540,1070:1143].astype(float); lum=q.mean(-1); mk=(lum>62)&((q[...,0]+q[...,1])/2-q[...,2]>12)
    if mk.sum()>1:
        mk=binary_dilation(mk,iterations=4); src=np.roll(q,(13,-9),(0,1)); src2=np.roll(mk,(13,-9),(0,1)); sh=gaussian_filter(q*(~mk)[...,None],(6,6,0))/np.maximum(gaussian_filter((~mk).astype(float),6),1e-3)[...,None]
        ss=gaussian_filter(q*(~mk)[...,None],(6,6,0))/np.maximum(gaussian_filter((~mk).astype(float),6),1e-3)[...,None]; det=np.roll(q-ss,(14,-22),(0,1)); det=np.clip(det,-10,10)
        f=gaussian_filter(mk.astype(float),1.2)[...,None]; f=np.maximum(f,mk[...,None]); a[470:540,1070:1143]=np.clip(q*(1-f)+(sh+det)*f,0,255); print(n,int(mk.sum()),end=' ')
    w.stdin.write(a.tobytes()); n+=1
w.stdin.close(); w.wait(); print(n)
