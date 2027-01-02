"""From light to picture: reads the linear files of Blender and gives them the film's own look (AgX). Used by comp8.py.   python see8.py in.exr out.png [stops]"""
import sys,numpy as np, OpenEXR
def read(f):
    """{'rgba','z','i'} of a multilayer file"""
    with OpenEXR.File(f) as F:
        C={k:c for p in F.parts for k,c in p.channels.items()}; o={}
        for k,c in C.items():
            p=c.pixels; n=k.lower()
            if 'combined' in n: o['rgba']=np.array(p,'f4') if p.ndim==3 else o.get('rgba')
            elif 'depth' in n or n.endswith('.z') or n.endswith('.v'): o['z' if 'depth' in n or n.endswith('.z') else 'x']=np.array(p,'f4')
            elif 'index' in n: o['i']=np.array(p,'f4')
        if o.get('rgba') is None:
            g=lambda e: next(np.array(c.pixels,'f4') for k,c in C.items() if 'ombined' in k and k.endswith('.'+e)); o['rgba']=np.stack([g(e) for e in 'RGBA'],-1)
        for q in ('z','i'):
            if q in o and o[q].ndim==3: o[q]=o[q][...,0]
    return o
IN=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],'f4')
OUT=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]],'f4')
def agx(x,stops=0.,punch=1.22,sat=1.12):
    """linear light -> 0..1 for the screen; punch and sat: a little more contrast and colour than the plain curve"""
    x=np.maximum(x*2.**stops,1e-10)@IN.T; x=np.clip((np.log2(x)+12.47393)/(4.026069+12.47393),0,1); x2=x*x; x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    l=np.maximum((x@np.array([.2126,.7152,.0722],'f4'))[...,None],0); x=np.maximum(x,0)**punch; x=l**punch+sat*(x-l**punch); x=x@OUT.T; return np.clip(x,0,1)
if __name__=='__main__':
    import cv2; a=read(sys.argv[1]); print({k:v.shape for k,v in a.items()},a['rgba'].max()); cv2.imwrite(sys.argv[2],(agx(a['rgba'][...,:3],float(sys.argv[3]) if len(sys.argv)>3 else 0)[...,::-1]*255+.5).astype('u1'))
