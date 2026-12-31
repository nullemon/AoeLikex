"""The name for scene 11, cut like a mason's letters: our own shapes (tools/blender/glyphs_title.py), every stroke rising from its edges to a ridge.
    python title_letters.py        once, needs shapely (only here, not for the drawing) -> title_letters.npz beside this file. Measures: capital = 1, the line runs from its middle"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(_h,'..','..','blender'))
import numpy as np
from scipy.spatial import Delaunay, cKDTree
from shapely import affinity, contains_xy, get_coordinates
import glyphs_title as G
def line(text,gap=1.,step=7.,plate=15.):
    glyphs,chars,sh,kern=G.design(); x=0.; V=[];F=[];S=[];SF=[];PV=[];PF=[]; nv=ns=npl=0; prev=None
    for ch in text:
        if ch==' ': x+=300*gap; prev=None; continue
        n=chars[ch]; q,l,adv=sh[n]; k=kern.get((prev,n),0) if isinstance(kern,dict) else 0; x+=k; p=affinity.translate(q,x+l,0); x+=adv+26*gap; prev=n
        w_=p.buffer(plate,16)
        for g in (w_.geoms if w_.geom_type=='MultiPolygon' else [w_]):      # the dark plate behind each letter, a little larger all round
            B=np.concatenate([np.array([r.interpolate(d).coords[0] for d in np.arange(0,r.length-2,5.)]) for r in [g.exterior,*g.interiors]]); t=Delaunay(B).simplices; c=B[t].mean(1); t=t[contains_xy(g,c[:,0],c[:,1])]; PV.append(B); PF.append(t+npl); npl+=len(B)
        for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
            B=[]
            for r in [g.exterior,*g.interiors]:
                L=r.length; m=max(12,int(L/step)); c=np.array([r.interpolate(L*i/m).coords[0] for i in range(m)]); a=len(B) and sum(len(b) for b in B); B.append(c)
            E=np.concatenate(B); x0,y0,x1,y1=g.bounds; X,Y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step*.87)); X[1::2]+=step/2; I=np.c_[X.ravel(),Y.ravel()]; I=I[contains_xy(g,I[:,0],I[:,1])]; fine=np.concatenate([np.array([r.interpolate(d).coords[0] for d in np.arange(0,r.length,1.5)]) for r in [g.exterior,*g.interiors]]); T=cKDTree(fine); d=T.query(I)[0]; I,d=I[d>step*.55],d[d>step*.55]; P=np.r_[E,I]; D=np.r_[np.zeros(len(E)),d]; t=Delaunay(P).simplices; c=P[t].mean(1); t=t[contains_xy(g,c[:,0],c[:,1])]; a_,b_=P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]; ar=a_[:,0]*b_[:,1]-a_[:,1]*b_[:,0]; t=t[np.abs(ar)>1e-3]; ar=ar[np.abs(ar)>1e-3]; t[ar<0]=t[ar<0][:,::-1]
            V.append(np.c_[P,D]); F.append(t+nv); nv+=len(P); a=0
            for c in B: m=len(c); i=np.arange(m); S.append(c); SF.append(np.c_[ns+i,ns+(i+1)%m]); ns+=m
    V=np.concatenate(V); S=np.concatenate(S); mid=(V[:,0].min()+V[:,0].max())/2; V[:,0]-=mid; S[:,0]-=mid; PV=np.concatenate(PV); PV[:,0]-=mid; return V/700,np.concatenate(F),S/700,np.concatenate(SF),PV/700,np.concatenate(PF)
if __name__=='__main__':
    O={}
    for k,t in (('name','LEGENDS OF INDIA'),('by','A Game by Kang Way')):
        V,F,S,E,P,T=line(t,1. if k=='name' else 1.25,9. if k=='name' else 12.,13. if k=='name' else 26.); O.update({k+'_v':np.round(V*8000).astype('i2' if np.abs(V).max()*8000<32000 else 'i4'),k+'_f':F.astype('i4'),k+'_s':np.round(S*8000).astype('i4'),k+'_e':E.astype('i4'),k+'_p':np.round(P*8000).astype('i4'),k+'_t':T.astype('i4')}); print(t,len(V),len(F),'wide',np.ptp(V[:,0]).round(2))
    np.savez_compressed(os.path.join(_h,'title_letters.npz'),**O); print(os.path.getsize(os.path.join(_h,'title_letters.npz'))//1000,'kB')
