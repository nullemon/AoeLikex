"""python encode.py <out folder>: the film with the mended pictures of n/. Groups of pictures without a mended one are copied bit for bit; inside the others every untouched point keeps the value it had."""
import subprocess as sp, sys, os, numpy as np, cv2
S='/tmp/claude-0/s/687238595250/scratchpad/'; SRC='/home/user/AoeLikex/assets/film/intro.mp4'; out=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/687238595250/scratchpad/hold'; os.makedirs(out,exist_ok=True); T=S+'enc/'; os.makedirs(T,exist_ok=True); N,W,H=937,1920,1080; B=W*H*3//2
run=lambda *a,**k: sp.run([str(x) for x in a],check=True,capture_output=True,**k).stdout
COL=['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1']
def yuv_of(rgb): return np.frombuffer(run('ffmpeg','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int','-pix_fmt','yuv420p','-f','rawvideo','-',input=rgb.tobytes()),np.uint8)
def segment(a,b):
    """pictures a to b-1 as yuv, mended ones put in"""
    Y=np.frombuffer(run('ffmpeg','-v','error','-ss','%.6f'%(a/24),'-i',SRC,'-frames:v',b-a,'-pix_fmt','yuv420p','-f','rawvideo','-'),np.uint8).reshape(b-a,B).copy(); n=0
    for k in range(a,b):
        p=S+'n/%04d.png'%(k+1)
        if not os.path.exists(p): continue
        q,f=cv2.imread(p),cv2.imread(S+'f/%04d.png'%(k+1)); m=(q!=f).any(2); V=yuv_of(q); m2=m.reshape(540,2,960,2).any((1,3)); M=np.r_[m.ravel(),m2.ravel(),m2.ravel()]; Y[k-a][M]=V[M]; n+=1
    print('segment',a,b,'mended pictures',n,flush=True); return Y
SEG=[(0,240,1),(240,338,0),(338,510,1),(510,N,0)]
def main():
    L=[]
    for a,b,new in SEG:
        p=T+'s%d.mp4'%a; L.append(p)
        if new:
            Y=segment(a,b); Y.tofile(T+'%d.yuv'%a); X='ref=5:bframes=3:keyint=48:min-keyint=4:b-adapt=1:b-pyramid=normal:direct=auto:me=hex:subme=8:trellis=2:rc-lookahead=48:psy-rd=1.00,0.15:deblock=-1,-1:chroma-qp-offset=0:aq-mode=1:open-gop=0'
            run('ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r',24,*COL,'-i',T+'%d.yuv'%a,'-c:v','libx264','-profile:v','high','-level','5.0','-preset','slow','-crf','18' if a==0 else '15','-maxrate','16M','-bufsize','28M','-x264-params',X,*COL,'-video_track_timescale',12288,p)
        else: run('ffmpeg','-v','error','-y','-ss','%.6f'%(a/24),'-i',SRC,'-map','0:v','-c','copy','-frames:v',b-a,'-avoid_negative_ts','make_zero',p)
    open(T+'l.txt','w').write(''.join("file '%s'\n"%p for p in L)); o=out+'/intro-new.mp4'
    run('ffmpeg','-v','error','-y','-f','concat','-safe',0,'-i',T+'l.txt','-i',SRC,'-map','0:v','-map','1:a','-c','copy','-map_metadata','-1','-movflags','+faststart',o); print(os.path.getsize(o))
if __name__=='__main__': main()
