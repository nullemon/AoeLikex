"""Pictures of opening.py + the first moments of shot 1 behind the torn cloth -> film.
   python join.py <pictures> out.mp4 [game.mp4|game.jpg] [sound.wav] [step]     step 3: a test with every third picture"""
import sys,os,subprocess,numpy as np
from PIL import Image
from scipy import ndimage as nd
P,out=sys.argv[1:3]; game=sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!='-' else None; snd=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None; st=int(sys.argv[5]) if len(sys.argv)>5 else 1
F=sorted(f for f in os.listdir(P) if f.endswith('.png')); w,h=Image.open(P+'/'+F[0]).size; G=[]
if game and game.endswith('.mp4'): r=subprocess.run(['ffmpeg','-v','error','-t','2','-i',game,'-vf',f'fps={30/st},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; G=np.frombuffer(r,'u1').reshape(-1,h,w,3)
elif game: G=[np.array(Image.open(game).convert('RGB').resize((w,h),Image.LANCZOS))]
yy,xx=np.mgrid[:h,:w]; V=1-.50*np.clip(np.hypot((xx/w-.5)*1.05,(yy/h-.5)*.95)/.70,0,1)[...,None]**2.4; g=np.random.default_rng(1)
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(30/st),'-i','-']+(['-i',snd,'-shortest'] if snd else [])+['-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-r','60','-c:a','aac','-b:a','256k','-movflags','+faststart',out]; p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in F:
    k=int(f[:4]); a=np.array(Image.open(P+'/'+f).convert('RGBA')).astype('f4')/255; x=a[...,:3]; s=w/1920; hot=np.clip(x-.62,0,1)*1.3; x=1-(1-x)*(1-.55*np.stack([nd.gaussian_filter(hot[...,i],34*s) for i in range(3)],-1)*np.array([1,.86,.6])); x=x*V; x+=g.normal(0,.008,(h,w,1))
    al=a[...,3:]
    if k>=354 and al.min()<.999:
        b=(G[min(len(G)-1,(k-354)//st)].astype('f4')/255 if len(G) else np.full((h,w,3),.2)); q=nd.gaussian_filter(al[...,0],16*s)[...,None]; b=b*(1-.55*np.clip(q*1.6,0,1)); x=x*al+b*(1-al)      # the cloth throws its shadow on the picture behind
    p.stdin.write((x.clip(0,1)*255).astype('u1').tobytes())
p.stdin.close(); p.wait(); print(out,len(F))
