import sys,numpy as np
def rest(path,shift,show=True):
    o=np.fromfile(path,'<f4').reshape(-1,2).astype(float); m=np.fromfile('tmp/score.f32','<f4').reshape(-1,2).astype(float); m=np.vstack([np.zeros((shift,2)),m]); N=min(len(o),len(m)); o=o[:N];m=m[:N]
    S=48000; names=[('river',0),('dawn',8),('ages',14),('market',34),('fields',38),('tusker',42),('city',46),('beacon',52),('host',56),('ranks',64),('riders',66),('form',70),('stand',74),('charge',78),('horse',82),('clash',84),('tusks',86),('siege',88),('gate',94),('night',98),('nightnear',106),('p',110),('pr',113),('s',116),('d',119),('title',132),('end',141)]
    db=lambda x:10*np.log10((x**2).mean()+1e-12); res=o.copy(); w=960; g=[]
    for i in range(0,N-w,w): A=m[max(0,i-w):i+2*w];B=o[max(0,i-w):i+2*w]; g.append((A*B).sum()/((A*A).sum()+1e-6))
    G=np.interp(np.arange(N),np.arange(len(g))*w+w/2,g)[:,None]; res=o-G*m; out={}
    for (n,b),(q,e) in zip(names,names[1:]):
        s=slice(int(b*.5*S),min(N,int(e*.5*S))); out[n]=(db(o[s]),db(G[s]*m[s]),db(res[s])); show and print(f'{n:10s}{b/2:5.1f} all {out[n][0]:6.1f} music {out[n][1]:6.1f} rest {out[n][2]:6.1f} below music {out[n][2]-out[n][1]:6.1f}')
    return res,out
if __name__=='__main__': r,_=rest(sys.argv[1],143); r.astype('<f4').tofile(sys.argv[2])
