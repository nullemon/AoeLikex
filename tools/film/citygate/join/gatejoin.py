"""python gatejoin.py : the new gate pictures (own ones and the parts of the others) into the film, with its fade-in (0-11) and its melt into the elephant (174-203)"""
import cv2,numpy as np,subprocess as sp,glob,os,sys
S='/tmp/claude-0/s/687238595250/scratchpad/'; P='/home/user/AoeLikex/docs/film/intro-mend/parts/'; B=1920*1080*3; VF='scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int'
def read(f,a=0,n=99): 
    p=sp.Popen(['ffmpeg','-v','error','-threads','1','-ss','%.6f'%(a/24),'-i',f,'-vf',VF,'-frames:v',str(n),'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
    while True:
        b=p.stdout.read(B)
        if len(b)<B: return
        yield np.frombuffer(b,np.uint8).reshape(1080,1920,3)
film=lambda k: cv2.imread(S+'f/%04d.png'%(k+1)).astype(np.float32)
def old(): # the elephant shot for the melt, from the earlier film it was cut from
    if not os.path.exists(S+'og/0203.png'): [cv2.imwrite(S+'og/%04d.png'%(174+i),x) for i,x in enumerate(read(S+'hist/adc97fe5de17.mp4',288,30))]
def put(k,n):
    n=n.astype(np.float32)
    if k<12: n=n*(k/12)
    if k>=174: w=(k-174)/30; n=(1-w)*n+w*(cv2.imread(S+'og/%04d.png'%k).astype(np.float32)-np.array((.75,1.35,.75),np.float32))
    cv2.imwrite(S+'n/%04d.png'%(k+1),np.clip(n+.5,0,255).astype(np.uint8))
if __name__=='__main__':
    old(); done=set()
    for f in sorted(glob.glob(P+'gate_*.mp4')):
        a=int(os.path.basename(f)[5:9])
        for i,x in enumerate(read(f)):
            q=S+'full/gate/%04d.png'%(a+i); put(a+i,cv2.imread(q) if a+i<36 and os.path.exists(q) else x); done.add(a+i)
    print('joined',len(done),'missing',[k for k in range(204) if k not in done])
