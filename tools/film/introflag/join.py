"""python join.py storm|gallop|gate [range] : mended pictures into n/ (film picture k, counted from 0, is n/<k+1>.png)"""
import sys,os; what=sys.argv[1]; rg=eval(sys.argv[2]) if len(sys.argv)>2 else None; sys.argv=['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cv2,json,numpy as np
S=os.environ['WORK']+'/'; os.makedirs(S+'n',exist_ok=True)
def put(k,o): cv2.imwrite(S+'n/%04d.png'%(k+1),np.clip(o+.5,0,255).astype(np.uint8))
film=lambda k: cv2.imread(S+'f/%04d.png'%(k+1)).astype(np.float32)
if what=='storm':
    for q in rg or range(90,144):
        p=S+'ft/fort/%04d.png'%q
        if not os.path.exists(p): continue
        n=cv2.imread(p,-1).astype(np.float32)/257; f=film(270+q); m=cv2.imread('fortmask/%04d.png'%q,0); in_=(n.max(2)>0).astype(np.uint8); y,x=np.where(in_); box=np.zeros_like(in_); box[y.min():y.max()+1,x.min():x.max()+1]=1; core=cv2.erode(box,np.ones((13,13),np.uint8),borderType=cv2.BORDER_REPLICATE)
        g=lambda s_: cv2.GaussianBlur((cv2.imread('fortmask/%04d_%s.png'%(q,s_),0)>0).astype(np.float32)*core,(0,0),2.5)[...,None]*box[...,None]; new,old=g('new'),g('old'); soft=cv2.GaussianBlur(n,(0,0),1.5); soft=cv2.GaussianBlur(n,(0,0),9)*.35+soft*.65          # the film's own rain is softer than a fresh picture
        o=f*(1-old)+soft*old; o=o*(1-new)+n*new; put(270+q,np.where((old+new)>.004,o,f))
elif what=='gallop':
    import comp2
    for k in rg or range(96): put(414+k,comp2.both(k))
else:
    import gatecomp as G
    d=S+'go/gate/'; N=json.load(open(d+'gate.json'))
    for k in rg or range(28,91):
        p=d+'%04da.png'%k
        if not os.path.exists(p): continue
        n=cv2.imread(p,-1).astype(np.float32)/257; f=film(k); o,q=G.comp(f,n,p[:-4]+'.exr',N); h=float(np.interp(k,(28,36,41,47,54,60,63),(.07,.085,.11,.175,.29,.36,.5)))
        if h<.499: x=np.abs((np.arange(1920)+.5)/1920-.5); w=np.clip((h-x)*1920/24-.3,0,1); w=(w*w*(3-2*w))[None,:,None]; o=f*(1-w)+o*w
        e=min(1,(k-27)/3)*min(1,(91-k)/4); put(k,f*(1-e)+o*e)
