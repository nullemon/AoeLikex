"""Scene 3 of "The Drum", once more, beside scene3.py (accepted, unchanged): same seed, camera and light. New: sparse dry grass between the ranks on the plain, the bare patch on the near crest closed,
the loose end of the turban falls in soft folds over neck, collar and strap and stirs in the air, and the camera stands still when its move is over.
    python scene3c.py first last width samples folder [step]
Pictures 228..347 (film 240..335), file number = picture + 1000. Needs what scene3.py needs. PLAIN=0 without the grass on the plain."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import scene3 as S, field, ground as earth, inspect, math, numpy as np, bpy
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
def put(src,*pairs):
    for a,b in pairs: assert src.count(a)==1,a; src=src.replace(a,b)
    return src
exec(put(inspect.getsource(S.camera),("min(1.04,max(-.04,","min(1.,max(0.,")),S.__dict__)      # the cosine went past its end and the camera came back a little
def hang(man,t):
    """the loose end of the turban, 80 rows of 46 points: pleats under the roll that open downwards; each column lies on what is behind it (neck, collar, coat, strap) and bridges the hollows"""
    V=[]
    for o in man:
        if o.type!='MESH' or o.name.startswith(('necktail','turban','wind','crown')): continue
        n=len(o.data.vertices); q=np.empty(n*3,'f'); o.data.vertices.foreach_get('co',q); M=np.array(o.matrix_world); q=q.reshape(-1,3)@M[:3,:3].T+M[:3,3]; V.append(q[(q[:,2]>1.22)&(q[:,2]<1.78)&(q[:,1]>-.03)])
    V=np.concatenate(V); T=cKDTree(V[:,[0,2]])
    def f(P):
        Q0=P.reshape(80,46,3); x0=Q0[0,:,0].mean(); u=np.linspace(0,1,80)[:,None]; s=np.linspace(-1,1,46)[None]; gust=1+.9*np.exp(-((t-9.9)/.55)**2)      # a breath of wind at the beginning
        w=.027+.036*u**.7+.006*u; x=x0+.004+.020*u**1.4+w*(s+.10*np.sin(2.1*s+1.3)*u); z=1.742-u*(.395+.014*np.sin(2.3*s+.6)+.004*np.sin(5.1*s+2.))-.010*u*s
        h=np.full(x.shape,-.05); near=T.query_ball_point(np.stack([x,z],-1).reshape(-1,2),.013)
        h=np.array([V[i,1].max() if len(i) else -.05 for i in near]).reshape(x.shape); h=np.maximum(h,gaussian_filter(h,(1.5,2.5),mode='nearest')); first=np.interp(-z,[-1.745,-1.715,-1.70,-1.66,-1.60],[-.012,.010,.030,.052,.046]); y=np.maximum(h+.007,np.where(z>1.60,first,-1)); dz=np.abs(np.diff(z,axis=0))
        for i in range(1,80): y[i]=np.maximum(y[i],y[i-1]-.30*dz[i-1])
        y=np.maximum(gaussian_filter(y,(2.5,2.),mode='nearest'),y-.0015)
        ph=6.3*s+.9*np.sin(2.2*u+.4)+.5*np.sin(4.*s+1.); pl=.0052*(1-.35*u)*(1+np.cos(ph*1.15))+.0026*(1+np.cos(13.5*s+2.4*u+.8)); y=y+pl*np.clip((1.704-z)/.035,0,1)
        sw=u**1.7*gust; x=x+sw*(.0120*math.sin(1.75*t+.5)+.0050*np.sin(3.7*t-3.2*u+.8*s)); y=y+sw*(.0050*(1+math.sin(1.35*t+1.))+.0045*(1+np.sin(3.1*t-4.2*u+1.2*s))); x=x+.004*np.sin(7*u+1.)*u; return np.stack([x,y,z],-1).reshape(-1,3)
    return f
S.hang=hang; exec(put(inspect.getsource(S.rider),("if o.name=='necktail'],tail)","if o.name=='necktail'],hang(man,t))")),S.__dict__)
_ground,_host=S.ground,S.host
def ground(air):
    """the same ground; on the crest the grass grows where it was bare too"""
    _ground(air); r=np.random.default_rng(91); t=air.t
    for n,far,ln,sd,rad in ((90000,9.,.115,41,.0012),(15000,9.,.24,42,.0011)):
        g=r.random((n,2)); f=.6+far*g[:,0]**.85; x=.4+(g[:,1]-.5)*2*(1.5+f*.95); k=np.sin(x*1.9+f*.7)+np.sin(x*.8-f*1.6)+r.normal(0,.55,n)<-.45; P=np.c_[x,-f,0*x][k]; P[:,2]=S.land(P[:,0],P[:,1])-.01; field.grass(air,P,ln,sd,t,((.10,.105,.035),(.30,.25,.10)),1.,rad)
class Seen(field.Host):
    last=None
    def __init__(s,*a): super().__init__(*a); Seen.last=s
def host(air,t):
    """the same host; then dry grass in the lanes between the companies, thin, in patches, none under the feet"""
    field.Host=Seen
    _host(air,t)
    if os.environ.get('PLAIN')=='0': return
    r=np.random.default_rng(77); T=cKDTree(np.array(Seen.last.spots)); m=earth.leafy('plaingrass',air); kinds=('turf','mid','gold','gold'); O=[]; ix={}
    for lod in (0,1,2):
        for i,k in enumerate(kinds):
            for p in range(3): V,F,C=earth.tuft(k,500+i,t,-2*math.pi*p/3,lod); g=C.mean(1,keepdims=True); C=C*.45+g*np.array((1.30,1.02,.52))*.62; ix[lod,i,p]=len(O); O.append(bpy.data.objects.new('pg',field.mesh('pg',V,F,[m],False,c=C)))
    PP,I,R_,Z=[],[],[],[]
    for a,b,dens,lod in ((21,70,1.5,0),(70,170,.50,1),(170,420,.075,2)):
        half=.78; n=int(half*(b*b-a*a)*dens*2); f=np.sqrt(r.uniform(a*a,b*b,n)); x=f*r.uniform(-half,half,n)*1.15; y=-f; c=.6*earth.rough(x,y,19,301,3)+.4*earth.noise(x,y,4.5,305); k=(r.random(n)<earth.sm(.42,.66,c)*.9+.05)&(T.query(np.c_[x,y])[0]>.42); x,y,c=x[k],y[k],c[k]; n=len(x); e=c+r.normal(0,.07,n); kd=np.where(e<.50,0,np.where(e<.57,1,2+r.integers(0,2,n))); ph=np.floor(((x*-1+y*.35)/17+.3*earth.noise(x,y,11,307))%1*3).astype(int)%3
        PP.append(np.c_[x,y,S.land(x,y)-.02]); I.append(np.array([ix[lod,int(q),int(p)] for q,p in zip(kd,ph)],int)); R_.append(np.c_[r.normal(0,.08,(n,2)),r.normal(0,.4,n)]); Z.append(r.uniform(.45,.85,n))
    earth.scatter('plaingrass',O,np.concatenate(PP),np.concatenate(I),np.concatenate(R_),np.concatenate(Z)); print('tufts on the plain',sum(map(len,PP)))
S.ground,S.host=ground,host
if __name__=='__main__': field.film(S.draw)
