"""Pictures and words of a tall film.   from join import film
film(out, [(clip.mp4, from, to), ...], words=[(png or list of pngs, second, until, middle down the picture 0..1, dark behind 0..1)], loop=.4, name_at=second)
Clips are 1080x1920, 30 a second. The last `loop` seconds melt into the film's own first picture, so that it begins again without a seam. A dark cloth of soft shadow lies behind the words only."""
import subprocess,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
W,H,F=1080,1920,30
def clip(f,a,b,slow=1):      # slow=2: half as fast, from a clip that was filmed with ALL=1
    n=round((b-a)*F*slow); p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a:.5f}','-i',f,'-vf',f'setpts={slow}*(PTS-STARTPTS),fps={F}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); last=None
    for _ in range(n):
        q=p.stdout.read(W*H*3)
        if len(q)==W*H*3: last=np.frombuffer(q,np.uint8).reshape(H,W,3)
        yield last
    p.stdout.close(); p.wait()
def plate(f,big,y,blur):
    i=Image.open(f).convert('RGBA'); w,h=i.size; i=i.resize((round(w*big),round(h*big)),Image.LANCZOS); o=Image.new('RGBA',(W,H)); o.paste(i,((W-i.width)//2,round(y*H-i.height/2))); a=np.asarray(o).astype(np.float32)
    al=a[...,3]/255; sh=None
    if blur is None:
        s=Image.fromarray(np.uint8(al*255)).resize((W//8,H//8),Image.BILINEAR); g=np.asarray(s).astype(np.float32)/255; g=gaussian_filter(g,9)*2.1+gaussian_filter(g,26)*1.6; sh=np.asarray(Image.fromarray(np.uint8(np.clip(g,0,1)*255)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
    return a[...,:3],al,sh
def film(out,clips,words=(),loop=.4,crf=17,sound=None,rate=14):
    n=sum(round((c[2]-c[1])*F*(c[3] if len(c)>3 else 1)) for c in clips); enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-']+(['-i',sound,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k'] if sound else [])+['-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-profile:v','high','-preset','slow','-crf',str(crf),'-maxrate',f'{rate}M','-bufsize',f'{rate*1.4:.0f}M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-t',f'{n/F:.4f}',out],stdin=subprocess.PIPE)
    base={}; k=0; first=None
    for c in clips:
        for p in clip(*c):
            t=k/F; x=p
            if first is None: first=p.astype(np.float32)
            for m,(pic,a,b,y,dark) in enumerate(words):
                if not a-1e-6<=t<b: continue
                L=[pic] if isinstance(pic,str) else pic; u=t-a; v=min(1,(u+1/F)/.1)*min(1,(b-t)/.22); big=1+.05*max(0,1-u/.16)**2+.012*u; j=min(len(L)-1,int(max(0,u-.12)*F/1.5))
                if (m,'s') not in base: base[m,'s']=plate(L[0],1.02,y,None)[2]
                rgb,al,_=plate(L[j],big,y,1); al=(al*v)[...,None]; x=x.astype(np.float32); x*=1-(np.clip(base[m,'s'],0,1)*dark*v)[...,None]; x=x*(1-al)+rgb*al
            left=n/F-t
            if loop and left<=loop+1e-6: q=1-left/loop+1/F/loop; q=min(1,q); q=q*q*(3-2*q); x=x.astype(np.float32)*(1-q)+first*q
            enc.stdin.write((x if x.dtype==np.uint8 else np.uint8(np.clip(x+.5,0,255))).tobytes()); k+=1
    enc.stdin.close(); enc.wait(); print(out,k,'pictures')
