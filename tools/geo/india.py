"""python3 tools/geo/india.py <folder>: the heights of all India (66 to 98 degrees east, 5.5 to 37 north) at zoom 8, and which way the water flows from every point. Writes <folder>/india.npz (about 430 MB) for tools/blender/campmap.py.
Heights: Terrain Tiles on AWS (terrarium), see docs. Needs g++."""
import sys; os_ = __import__('os'); os_.makedirs(sys.argv[1] + '/dem', exist_ok=True); os_.chdir(sys.argv[1])
import numpy as np, os, math, io, urllib.request, concurrent.futures as cf, time, ctypes, subprocess
from PIL import Image
Z=8; n=2**Z
fx=lambda lon:(lon+180)/360*n; fy=lambda lat:(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
X0,X1,Y0,Y1=int(fx(66)),int(fx(98)),int(fy(37)),int(fy(5.5))
def get(t):
    x,y=t; f=f'dem/{Z}_{x}_{y}.png'
    if not os.path.exists(f):
        for k in range(4):
            try:
                b=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=30).read(); open(f,'wb').write(b); break
            except Exception as e: time.sleep(2+3*k)
    a=np.asarray(Image.open(f).convert('RGB'),np.float32); return x,y,a[...,0]*256+a[...,1]+a[...,2]/256-32768
T=[(x,y) for x in range(X0,X1+1) for y in range(Y0,Y1+1)]; print(len(T))
A=np.zeros(((Y1-Y0+1)*256,(X1-X0+1)*256),np.float32)
with cf.ThreadPoolExecutor(4) as p:
    for x,y,a in p.map(get,T): A[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=a
open('flow.cpp','w').write(r'''
#include <queue>
#include <vector>
#include <cstdint>
extern "C" void flow(const float*z,const uint8_t*sea,int h,int w,int32_t*to,float*acc,const float*cell){
 typedef std::pair<float,int64_t> P; long N=(long)h*w; std::vector<float> f(N,1e9f); std::vector<uint8_t> done(N,0); std::vector<int32_t> ord; ord.reserve(N);
 std::priority_queue<P,std::vector<P>,std::greater<P>> q; int64_t c=0;
 // key: height, then time of coming; index in low bits of a second array
 std::vector<int32_t> at; at.reserve(N);
 auto put=[&](long i,float v,int32_t t){done[i]=1;f[i]=v;to[i]=t;at.push_back(i);q.push(P(v,(int64_t)at.size()-1));};
 for(long i=0;i<N;i++){long y=i/w,x=i%w; if(sea[i]){done[i]=1;to[i]=-1;} }
 for(long i=0;i<N;i++) if(!done[i]){long y=i/w,x=i%w; bool e=(y==0||x==0||y==h-1||x==w-1); if(!e) for(int a=-1;a<2&&!e;a++)for(int b=-1;b<2;b++) if(sea[(y+a)*w+x+b]) e=true; if(e) put(i,z[i],-1);}
 while(!q.empty()){P p=q.top();q.pop(); long i=at[p.second]; ord.push_back(i); long y=i/w,x=i%w;
  for(int a=-1;a<2;a++)for(int b=-1;b<2;b++){long Y=y+a,X=x+b; if(Y<0||X<0||Y>=h||X>=w) continue; long j=Y*w+X; if(done[j]) continue; put(j, z[j]>p.first? z[j]:p.first+1e-4f, i);} }
 for(long i=0;i<N;i++) acc[i]=cell[i/w];
 for(long k=(long)ord.size()-1;k>=0;k--){long i=ord[k]; if(to[i]>=0) acc[to[i]]+=acc[i];}
}''')
subprocess.check_call(['g++','-O2','-shared','-fPIC','flow.cpp','-o','flow.so'])
import scipy.ndimage as nd
low=A<=0; lab,k=nd.label(low); big=np.bincount(lab.ravel()); big[0]=0; sea=np.isin(lab,np.nonzero(big>20000)[0]); print('sea parts',(big>20000).sum())
h,w=A.shape; row=(np.arange(h)+.5)/256+Y0; lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*row/n)))); cell=(40075.*np.cos(np.radians(lat))/n/256)**2; cell=cell.astype(np.float32)
L=ctypes.CDLL('./flow.so'); to=np.full(h*w,-1,np.int32); acc=np.zeros(h*w,np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); g=np.random.default_rng(1); noise=nd.gaussian_filter(g.standard_normal(A.shape).astype(np.float32),3); noise/=noise.std(); n2=nd.gaussian_filter(g.standard_normal(A.shape).astype(np.float32),8); n2/=n2.std(); Az=np.ascontiguousarray(A+noise*1.6+n2*2.2+(A.min()*0)); sb=np.ascontiguousarray(sea.astype(np.uint8))
t=time.time(); L.flow(p(Az),p(sb),h,w,p(to),p(acc),p(cell)); print('flow',time.time()-t, acc.max())
np.savez('india.npz',z=A.astype(np.int16),sea=sea,to=to,acc=acc,org=(X0,Y0,Z))
