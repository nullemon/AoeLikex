"""python3 signature_sky.py film.mp4 MOMENT out.mp4 [y=.2] [width=.6]: the signature under a film that ends in a held picture;
on MOMENT (s) the last great note falls and the title rises in the sky; the last picture is held till the music has died away."""
import subprocess,sys,os
import numpy as np
from PIL import Image,ImageFilter
S=os.environ.get('WORK','')+'/'; film,mom,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; Y=float(sys.argv[4]) if len(sys.argv)>4 else .2; WID=float(sys.argv[5]) if len(sys.argv)>5 else .6
W=int(os.environ.get('WIDE',1280)); H=W*9//16; F=24; Q=W/1280; NOTE,LONG=6.5,10.3; sm=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u))); lead,skip=max(0,NOTE-mom),max(0,mom-NOTE); total=int((LONG+skip)*F)
b=subprocess.run(['ffmpeg','-v','error','-i',film,'-vf',f'scale={W}:{H}:flags=lanczos,fps={F}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout; f=np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
snd=bool(subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',film],capture_output=True).stdout.strip())
T=Image.open(S+'steam/letters/line.png').convert('RGBA'); T=T.crop(T.getchannel('A').getbbox()); w=int(W*WID); T=T.resize((w,int(w*T.height/T.width)),3)
L=Image.new('RGBA',(W,H)); L.paste(T,((W-w)//2,int(H*Y-T.height/2))); c=np.asarray(L).astype(float); al=c[...,3:]/255; A=L.getchannel('A')
blur=lambda r:np.asarray(A.filter(ImageFilter.GaussianBlur(r*Q))).astype(float)[...,None]/255
dark=np.clip(blur(5)*1.3,0,1)*.75; wide=np.clip(blur(40)*1.6,0,1)*.42; glow=blur(18)
sig=f'adelay={int(skip*1000)}:all=1,apad'
fc=(f'[1:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={int(lead*1000)}:all=1,volume=0.55,apad[a];[2:a]{sig}[b];[a][b]amix=2:normalize=0,alimiter=limit=0.8:level=0[m]' if snd else f'[2:a]{sig},alimiter=limit=0.8:level=0[m]')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',film,'-i',S+'sig/signature_1.wav','-filter_complex',fc,'-map','0:v','-map','[m]','-t',str(total/F),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
for n in range(total):
    t=n/F; k=int(round((t-lead)*F)); q=(t-lead)-mom; im=f[min(max(k,0),len(f)-1)].astype(float)*sm((k+1)/12)
    if q>0:
        s=sm(q/.35); im=im*(1-wide*s)*(1-dark*s); im=im*(1-al*s)+c[...,:3]*al*s*(1+.6*np.exp(-q/.4))+np.array([255,170,80])*glow*.5*np.exp(-q/.5)*s*(1-al)
    im*=sm((total/F-t)/.8); p.stdin.write(np.clip(im,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
