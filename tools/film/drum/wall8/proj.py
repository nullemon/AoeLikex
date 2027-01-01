import numpy as np, sys, json
S=np.load('stones8n.npz'); T=S['T']; nf,nc=int(S['nfr']),int(S['ncore']); rel=S['rel']; V=[S['fr_V'],S['core_V'],S['spl_V']]
def verts(i,f):
    v=V[0][i] if i<nf else V[1][i-nf] if i<nf+nc else V[2][i-nf-nc]; w,x,y,z=T[f,i,3:]; R=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]); return v@R.T+T[f,i,:3]
def sm(f,a,b): q=np.clip((f-a)/(b-a),0,1); return q*q*(3-2*q)
def P(X,f,xw=0.,N=108.,B1=31):
    sh=sm(f,30,118); at=np.array([11.2-1.75*sh,-2.3-.10*sh,1.15-.33*sh]); to=np.array([-.2,.10+.10*sh,3.0+.10*sh]); d=to-at; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); L=X-at; z=L@d; k=28/36*640; return np.c_[320+k*(L@r)/z,180-k*(L@u)/z],z
if __name__=='__main__':
    for f,(x0,x1,y0,y1) in ((107,(197,275,205,262)),(96,(190,260,200,262)),(76,(215,300,105,160))):
        print('picture',f+12)
        for i in range(len(rel)):
            p,z=P(verts(i,f),f); a,b=p.min(0),p.max(0); ar=(b-a).prod()
            if ar<250 or b[0]<x0 or a[0]>x1 or b[1]<y0 or a[1]>y1: continue
            print(i,'box',a.round(),b.round(),'far %.1f'%z.mean(),'at',T[f,i,:3].round(2),'rel',rel[i])
