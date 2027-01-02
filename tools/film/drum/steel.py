"""Scene 6b: raised swords mirror the blue sky and glow. Where the blade is bluer than warm steel, its colour is held to one steel tone, brightness kept. steel.py in.mp4 out.mp4"""
import sys,subprocess,numpy as np
from scipy import ndimage as N
W,H=1920,1080
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout,'u1').reshape(-1,H,W,3)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',sys.argv[2]],stdin=subprocess.PIPE)
T=np.array([10.,1.,-8.])                       # warm steel: a little more red than blue
for k,f in enumerate(a):
    x=f.astype('f4'); r,g,b=x[...,0],x[...,1],x[...,2]
    seed=((b-r)>2)&(g>112); seed[620:]=False
    seed=N.binary_opening(seed,np.ones((4,1)))|N.binary_opening(seed,np.ones((3,2)))
    lab,n=N.label(N.binary_dilation(seed,np.ones((5,5))))
    m=np.zeros((H,W),'f4')
    for i,s in enumerate(N.find_objects(lab),1):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start; q=(lab[s]==i)
        if h>=14 and q.sum()<9*h*1.6: m[s][q]=1   # long and thin = blade, never coat or smoke
    m=N.gaussian_filter(m,1.0)*np.clip((b-r+12)/8,0,1)
    y=.2126*r+.7152*g+.0722*b; o=x+(y[...,None]*1.04+T-x)*m[...,None]
    p.stdin.write(np.clip(o,0,255).astype('u1').tobytes()); print(k,int((m>.5).sum()),end=' ')
p.stdin.close(); p.wait()
