"""Second step: from a figure (npz of figures.py) to a painted, pierced leather puppet.   python leather.py in.npz out.png [red|blue]
Colour = what the lamp shines through; alpha 1 = leather (black = opaque line), alpha 0 = hole or nothing.
Own manner: flat dyes, thick black contour round every part, rows of small round holes along the lines, flower holes on the great cloths."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
def lum(c): return c@np.array([.3,.59,.11])
PAL=np.array([[.015,.012,.010],[.60,.035,.020],[.85,.24,.015],[.95,.50,.045],[.10,.24,.035],[.30,.12,.04],[.46,.235,.105],[.24,.05,.02],[.045,.10,.30]])
def puppet(z,side='red',scale=1.0,hol=1.0,hide=False):
    A=z['cov'].astype('f4')>.5; c=np.clip(z['col'].astype('f4'),0,None); n=z['nrm'].astype('f4'); d=z['dep'].astype('f4'); H,W=A.shape
    team=(np.minimum(c[...,0],c[...,2])>2.2*c[...,1])&(c.max(-1)>.03); team=nd.binary_opening(team,iterations=1)
    s=lambda x,k: nd.gaussian_filter(x,k); c=np.stack([nd.median_filter(c[...,i],7) for i in range(3)],-1)
    # flat dyes: brightened, pulled to the few colours of the workshop
    L=np.maximum(lum(c),1e-3)[...,None]; hue=c/L; b=np.clip(L*3.2,.0,1.)**.75
    q=np.stack([np.linalg.norm((hue-P/max(lum(P),1e-3))*np.array([1,1.2,.5]),axis=-1)*.5+np.abs(np.log(b[...,0]+.02)-np.log(lum(P)**.5+.02))*.75 for P in PAL],-1).astype('f4')
    grey=(c.max(-1)-c.min(-1))<.42*np.maximum(c.max(-1),1e-3); q[...,4]+=grey*9; q[...,8]+=grey*9; q[...,1]+=grey*9; q[...,[2,3,5,7]]+=(9*grey if hide else 0*grey)[...,None]      # hide and ash take no green or blue
    k=q.argmin(-1); k=nd.median_filter(k,9); C=PAL[k]*.8+.2*np.clip(hue*b*.6,0,1)
    t={'red':(.80,.030,.018),'blue':(.030,.13,.62)}[side]; C=np.where(nd.median_filter(team.astype(np.uint8),5)[...,None]>0,t,C)
    # lines: outline, steps in depth, folds of the form, borders between dyes
    dd=np.where(A,d,d[A].max()+2); e=nd.gaussian_gradient_magnitude(dd,1.2)>.018; nn=sum(nd.gaussian_gradient_magnitude(np.where(A,n[...,i],0),1.6)**2 for i in range(3))**.5>.13
    kk=nd.maximum_filter(k,3)!=nd.minimum_filter(k,3); rim=A&~nd.binary_erosion(A,iterations=max(2,int(5*scale)))
    def clean(m,a): l,m_=nd.label(m,np.ones((3,3))); sz=np.bincount(l.ravel()); return m&(sz[l]>a)
    line=nd.binary_dilation(clean(e&A,60),iterations=max(1,int(2*scale)))|clean(nn&A,140)|clean(nd.binary_dilation(kk&A,iterations=1),160)|rim; line=nd.gaussian_filter(line.astype('f4'),1.3)>.42; line&=A
    # holes: on lines of equal distance from the contour, evenly spaced
    D=nd.distance_transform_edt(A&~line); r=max(1.6,3.1*scale)*hol; pitch=r*4.1; cand=np.argwhere(np.abs(D-r*2.5)<.75); rng=np.random.default_rng(3); hole=np.zeros_like(A); order=np.lexsort((cand[:,1]+cand[:,0]*.02,)); used=np.zeros((int(H/pitch)+3,int(W/pitch)+3,2))-1e9
    pts=[]
    for y,x in cand[order]:
        i,j=int(y/pitch)+1,int(x/pitch)+1; u=used[i-1:i+2,j-1:j+2].reshape(-1,2)
        if (np.hypot(u[:,0]-y,u[:,1]-x)>pitch).all(): used[i,j]=(y,x); pts.append((y,x,r))
    deep=nd.maximum_filter(D,int(r*9))==D
    for y,x in np.argwhere(deep&(D>r*6.5)):
        if all(np.hypot(y-a,x-b)>r*12 for a,b in FL): FL.append((y,x)); pts+= [(y+r*3.1*np.sin(v),x+r*3.1*np.cos(v),r*1.05) for v in np.arange(8)*np.pi/4]+[(y,x,r*1.25)]
    yy,xx=np.mgrid[-9:10,-9:10]
    al=np.ones((H,W))
    for y,x,q_ in pts:
        iy,ix=int(round(y)),int(round(x))
        if 10<iy<H-10 and 10<ix<W-10: al[iy-9:iy+10,ix-9:ix+10]=np.minimum(al[iy-9:iy+10,ix-9:ix+10],np.clip(np.hypot(yy+iy-y,xx+ix-x)-q_+.5,0,1))
    skin=.82+.18*s(np.random.default_rng(5).random((H,W)),3)/.5; lf=s(line.astype('f4'),.9)[...,None]; C=np.clip(C*skin[...,None],0,1)*(1-lf)+np.array([.006,.004,.003])*lf
    return C,np.clip(s(A.astype('f4'),.8)*np.minimum(1,al+0),0,1)
FL=[]
if __name__=='__main__':
    C,a=puppet(np.load(sys.argv[1]),sys.argv[3] if len(sys.argv)>3 else 'red',float(sys.argv[4]) if len(sys.argv)>4 else 1.,hide='elephant' in sys.argv[1]); sR=lambda x: np.where(x<.0031308,12.92*x,1.055*np.maximum(x,1e-6)**(1/2.4)-.055)
    Image.fromarray((np.dstack([sR(C),a])*255).astype('u1'),'RGBA').save(sys.argv[2]); print(sys.argv[2],a.mean().round(3))
