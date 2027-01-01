"""python build.py <out.mp4> : the whole new intro. Every scene is one input; a scene that is not whole yet keeps its old pictures.
scene       film pictures  first of its own   source
gate        0-203          0                  docs/film/intro-mend/gate-whole.mp4, fade-in 0-11, melt into the festive elephant 174-203
festive     174-269        48                 docs/film/intro-better/festive-gate-whole.mp4 or parts/ (else the old shot)
flag        360-413        -                  the storm flag joined into the old pictures (n/)
horses      414-509        0                  docs/film/intro-better/horses-whole.mp4 or parts/mac_horses_* (else the old shot with new flags)
elephant    510-605        0                  docs/film/intro-better/war-elephant-whole.mp4"""
import cv2,numpy as np,subprocess as sp,glob,os,re,sys,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gatejoin as G,encode as E
S=G.S; R='/home/user/AoeLikex/docs/film/'; BT=R+'intro-better/'; O=S+'nn/'; NEW=[]
def parts(pat,a,b):
    """the pictures a to b out of whole files or numbered parts; None if one is missing"""
    L=[]
    for f in sorted(glob.glob(pat)):
        m=re.search(r'_(\d+)-(\d+)\.mp4$',f); L.append((int(m[1]),int(m[2]),f)) if m else None
    have={k:(f,x) for x,y,f in L for k in range(x,y+1)}
    return [(f,x) for x,y,f in L] if all(k in have for k in range(a,b+1)) else None
def source(name,whole,pat,a,b,first=0):
    w=[f for f in whole if os.path.exists(f)]
    if w: print(name,'NEW from',os.path.basename(w[0])); return [(w[0],first)]
    p=parts(pat,a,b); print(name,'NEW from %d parts'%len(p) if p else 'STILL OLD'); return p
def pics(src,a,b):
    for f,x in src:
        for i,im in enumerate(G.read(f,0,9999)):
            if a<=x+i<=b: yield x+i,im
def put(k,x): cv2.imwrite(O+'%04d.png'%(k+1),np.clip(x+.5,0,255).astype(np.uint8))
GW=next(f for f in (R+'intro-mend/gate-whole-clouds.mp4',R+'intro-mend/gate-whole.mp4') if os.path.exists(f))
def main(out):
    print('gate from',os.path.basename(GW))
    shutil.rmtree(O,ignore_errors=True); os.makedirs(O)
    fe=source('festive',[BT+'festive-gate-whole.mp4',BT+'festive-whole.mp4'],BT+'parts/*gate_[0-9]*.mp4',48,143,48); ho=source('horses',[BT+'horses-whole.mp4',BT+'mac_horses-whole.mp4'],BT+'parts/mac_horses_[0-9]*.mp4',0,95); el=source('elephant',[BT+'war-elephant-whole.mp4'],BT+'parts/elephant_*.mp4',0,95)
    F={}
    if fe:
        for j,x in pics(fe,48,143):
            if 174+j-48<204: cv2.imwrite(O+'fe%d.png'%(174+j-48),x)
            else: put(174+j-48,x.astype(np.float32))
    G.old()
    for k,x in pics([(GW,0)],0,203):
        q=S+'full/gate/%04d.png'%k; n=(cv2.imread(q) if k<36 else x).astype(np.float32)
        if k<12: n=n*(k/12)
        if k>=174: w=(k-174)/30; n=(1-w)*n+w*(cv2.imread(O+'fe%d.png'%k).astype(np.float32) if fe else cv2.imread(S+'og/%04d.png'%k).astype(np.float32)-np.array((.75,1.35,.75),np.float32))
        put(k,n)
    for k in range(360,414 if ho else 510):
        p=S+'n/%04d.png'%(k+1)
        if os.path.exists(p): os.link(p,O+'%04d.png'%(k+1))
    if ho: [put(414+j,x.astype(np.float32)) for j,x in pics(ho,0,95)]
    if el: [put(510+j,x.astype(np.float32)) for j,x in pics(el,0,95)]
    c=len(glob.glob(O+'[0-9]*.png')); print('new pictures',c,flush=True)
    E.ND=O; E.SEG=[(0,338,1) if fe else (0,240,1)]+([] if fe else [(240,338,0)])+[(338,606,1),(606,E.N,0)]; d=S+'build'; os.makedirs(d,exist_ok=True); E.OUT=d; E.main(); shutil.move(d+'/intro-new.mp4',out)
if __name__=='__main__': main(sys.argv[1])
