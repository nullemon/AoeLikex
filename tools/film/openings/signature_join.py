"""python3 join.py film.mp4 MOMENT out.mp4 [end]: the signature under a film; its last great note falls on MOMENT (s in the film), where the title appears."""
import subprocess,sys,os
import numpy as np
from PIL import Image,ImageFilter
S=os.environ.get('WORK','')+'/'      # folder with steam/letters/line.png (tools/shop) and sig/signature_1.wav (tools/music/signature.py)
film,mom,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; W,H,F=1280,720,24; NOTE,LONG=6.5,10.3
lead=max(0,NOTE-mom); skip=max(0,mom-NOTE); total=int((LONG+skip)*F)
b=subprocess.run(['ffmpeg','-v','error','-i',film,'-vf',f'scale={W}:{H}:flags=lanczos,fps={F}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout; f=np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
T=Image.open(S+'steam/letters/line.png').convert('RGBA'); T=T.crop(T.getchannel('A').getbbox()); sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',film,'-i',S+'sig/signature_1.wav','-filter_complex',
 f'[1:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={int(lead*1000)}:all=1,volume=0.55,apad[a];[2:a]adelay={int(skip*1000)}:all=1,apad[b];[a][b]amix=2:normalize=0,alimiter=limit=0.8:level=0[m]','-map','0:v','-map','[m]','-t',str(total/F),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for n in range(total):
    t=n/F; k=int(round((t-lead)*F)); q=(t-lead)-mom
    im=f[k].astype(float) if 0<=k<len(f) else np.zeros((H,W,3)); 
    if 0<=k<len(f): im=im*sm((k+1)/12)
    if q>=0: im=im*max(0,1-q/.12)          # hard cut to black at the moment
    if q>=.04:
        w=int(W*.72*(1+.010*(q))); a=T.resize((w,int(w*T.height/T.width)),3); L=Image.new('RGBA',(W,H)); L.paste(a,((W-a.width)//2,(H-a.height)//2)); g=np.asarray(L.filter(ImageFilter.GaussianBlur(22))).astype(float); c=np.asarray(L).astype(float)
        s=sm((q-.04)/.18)*sm((total/F-t)/.9); al=c[...,3:]/255; fl=1+.7*np.exp(-q/.35); im=im*(1-al*s)+c[...,:3]*al*s*fl+np.array([255,150,60])*g[...,3:]/255*(.10+.45*np.exp(-q/.5))*s*(1-al)
    p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
