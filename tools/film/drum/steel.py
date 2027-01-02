"""Scene 6b: the raised swords mirror the blue sky too strongly and glow. Blue, bright, thin = steel grey with a trace of blue. steel.py in.mp4 out.mp4 [proof.jpg]"""
import sys,subprocess,numpy as np
from scipy import ndimage as N
from PIL import Image
W,H=1920,1080
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout,'u1').reshape(-1,H,W,3)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',sys.argv[2]],stdin=subprocess.PIPE)
for k,f in enumerate(a):
    x=f.astype('f4'); r,g,b=x[...,0],x[...,1],x[...,2]
    m=np.clip((b-r+4)/10,0,1)*np.clip((g-106)/14,0,1)
    m[620:]=0; m=N.gaussian_filter(N.grey_dilation(m,(3,3)),.8)
    y=.2126*r+.7152*g+.0722*b; s=np.stack([y*1.12,y*1.07,y*1.03],-1)
    o=x+(s-x)*(m[...,None]*.92); p.stdin.write(np.clip(o,0,255).astype('u1').tobytes())
    print(k,int((m>.5).sum()),end=' ')
    if len(sys.argv)>3 and k in(0,len(a)-1):
        q=Image.fromarray(np.hstack([f[250:700,250:1150],np.clip(o,0,255).astype('u1')[250:700,250:1150]])); (q.save(sys.argv[3].replace('.',f'{k}.')) )
p.stdin.close(); p.wait()
