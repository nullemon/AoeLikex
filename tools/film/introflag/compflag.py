"""python compflag.py <layers> <out> range  : old flags out of the film (clean sky in), new ones over it"""
from geo import *; import cv2, bake as B; from scipy.ndimage import gaussian_filter as gf
S=os.environ['WORK']; K=F.unpack('horses'); OLD={i:K['flag%d'%i].astype(float) for i in (3,4,7)}
fc=F.OC.grid_faces(33,21)
def old(i,k):
    """where the old cloth and the top of the pole are, with their blur"""
    m=np.zeros((1080,1920),np.uint8)
    for d in (-.17,0,.17):
        j=k+1 if d>0 else max(k-1,0); w=abs(d); P=OLD[i][k]*(1-w)+OLD[i][min(j,97)]*w if k else OLD[i][k]; t=(k+d)/24; M=pole(i,t); L=float(Z['p%d'%i]); tip=(M@[0,0,L,1])[:3]
        q,z=proj(P+tip-[0,0,L],t); cv2.fillPoly(m,[np.round(q[f]).astype(np.int32) for f in fc],255)
        p,_=proj([(M@[0,0,a,1])[:3] for a in (L+.03,L-B.DOWNS.get(i,0)-.35)],t); cv2.line(m,*[tuple(int(round(v)) for v in a) for a in p],255,9)
    return m
VE=np.where(np.arange(1920)>1400,.32,.07)[None,:,None].astype(np.float32)
def comp(film,sky,lay,k,who=(3,7),full=False):
    f=film.astype(np.float32); s=sky.astype(np.float32); m=np.zeros((1080,1920),np.uint8)
    for i in who: m|=old(i,k)
    core=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))>0; soft=np.clip(gf(core.astype(np.float32),4)*2,0,1)   # one everywhere in the dilated core's inside, soft outside
    near=(np.abs(f-s).max(2)<9)&~core; near[520:]=False; w=gf(near.astype(np.float32),45)+1e-5; off=np.stack([gf((f-s)[...,c]*near,45)/w for c in range(3)],-1); off[w<.002]=0
    a=soft[...,None]; o=f*(1-a)+(s+off)*a; L=lay.astype(np.float32)/65535; al=L[...,3:]; o=o*(1-al)+(L[...,:3]*255*(1-VE)+(s+off)*VE)*al; return (o,core,s+off) if full else o
if __name__=='__main__':
    lay,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
    for k in eval(sys.argv[3]):
        o=comp(cv2.imread(S+'/f/%04d.png'%(415+k)),cv2.imread(S+'/sky/%04d.png'%k),cv2.imread('%s/%s/%04d.png'%(S,lay,k),-1),k); cv2.imwrite('%s/%04d.png'%(out,k),np.clip(o+.5,0,255).astype(np.uint8))
