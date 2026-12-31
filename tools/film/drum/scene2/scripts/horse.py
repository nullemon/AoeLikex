"""A horse's head and neck for near pictures: one skin from a distance field.   python horse.py -> clay pictures
Head space (metres): s from the poll down the face, f out of the forehead, y to the side.   World here: the horse looks along -Y, poll at the origin."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Vector
import common
K=1.46; TILT=math.radians(float(os.environ.get('TILT',50)))      # face against the ground
U=np.array([0,-math.cos(TILT),-math.sin(TILT)]); F=np.array([0,-math.sin(TILT),math.cos(TILT)]); X=np.array([1.,0,0])
hp=lambda s,f,y=0.: (U*np.asarray(s)[...,None]+F*np.asarray(f)[...,None]+X*np.asarray(y)[...,None])*K      # head space (units of K) to world
EYE=dict(s=.128,f=.022,y=.0545,r=.0145)
PROF=np.array([(-.060,.020,-.030,.020),(-.03,.045,-.045,.036),(.02,.062,-.068,.047),(.07,.070,-.098,.054),(.105,.071,-.108,.0565),(.14,.068,-.103,.055),(.175,.062,-.083,.049),(.21,.056,-.062,.042),(.25,.050,-.050,.0365),(.295,.045,-.043,.034),(.335,.041,-.041,.036),(.365,.034,-.039,.036),(.388,.020,-.034,.031),(.404,.004,-.024,.022),(.412,-.008,-.016,.008)])
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
smax=lambda a,b,k: -smin(-a,-b,k)
def ell(P,c,r): q=(P-np.array(c,'f'))/np.array(r,'f'); k0=np.sqrt((q*q).sum(-1)); return (k0-1)*min(r)
def cap(P,a,b,ra,rb):
    a,b=np.array(a,'f'),np.array(b,'f'); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def path(P,pts,rad):
    d=None
    for a,b,r,q in zip(pts[:-1],pts[1:],rad[:-1],rad[1:]): e=cap(P,a,b,r,q); d=e if d is None else np.minimum(d,e)
    return d
def line2(s,f,pts,amp):
    """a soft ridge along a line drawn on the side of the head: height at every point"""
    out=np.zeros_like(s)
    for (a,b,w0,k0),(c,d,w1,k1) in zip(pts[:-1],pts[1:]):
        v0,v1=c-a,d-b; t=np.clip(((s-a)*v0+(f-b)*v1)/(v0*v0+v1*v1),0,1); r2=(s-a-t*v0)**2+(f-b-t*v1)**2; w=w0+(w1-w0)*t; out=np.maximum(out,(k0+(k1-k0)*t)*np.exp(-r2/(w*w)))
    return out*amp
def head(P):
    """P: s,f,|y|"""
    from scipy.interpolate import PchipInterpolator as I
    s,f,y=P[...,0],P[...,1],P[...,2]; q=np.clip(s,PROF[0,0],PROF[-1,0]); top,bot,w=(I(PROF[:,0],PROF[:,k])(q) for k in (1,2,3)); c,h=(top+bot)/2,(top-bot)/2; v=(f-c)/h
    w=w*(1-.30*np.clip(v,0,1)**2*np.interp(q,[.15,.24,.33,.37],[.1,1,1,.2])-.34*np.clip(-v,0,1)**1.5*np.interp(q,[.0,.10,.20,.36],[.2,.35,.7,.3])); p=2.35
    r=(np.abs(y/w)**p+np.abs(v)**p)**(1/p); d=(r-1)*np.minimum(w,h)*.92; d=np.maximum(d,np.maximum(PROF[0,0]-s,s-PROF[-1,0]))
    d=smin(d,ell(P,(.100,-.062,.0310),(.060,.052,.0235)),.024)                       # round jowl
    side=np.clip((y-.012)/.012,0,1); d=d-side*line2(s,f,[(.140,-.006,.008,.2),(.160,-.006,.009,1),(.20,-.007,.009,.9),(.245,-.008,.010,.45),(.285,-.008,.012,0)],.0062)      # crest of the cheek
    d=smin(d,ell(P,(.105,.041,.047),(.026,.0125,.0125)),.012)                       # brow bone
    d=smax(d,-ell(P,(.072,.040,.058),(.017,.010,.010)),.014)                        # hollow above the eye
    d=smax(d,-ell(P,(.225,.018,.0555),(.066,.014,.0125)),.026)                       # dish between the nose bone and the cheek
    # eye: a round place for the ball, two lids over it
    E=EYE; c=(E['s'],E['f'],E['y']-.0105); ball=np.linalg.norm(P-np.array(c,'f'),axis=-1); lid=ball-(E['r']+.0036); d=smin(d,lid,.009)
    es,ef=s-E['s'],f-E['f']; es2=es*.92+ef*.38; ef2=-es*.38+ef*.92; u=np.clip(es2/.0168,-1.2,1.2); up=.0082*np.sqrt(np.clip(1-u*u,0,1))*(1-.10*u); lo=-.0062*np.sqrt(np.clip(1-u*u,0,1)); slit=np.maximum(np.maximum(ef2-up,lo-ef2),(np.abs(es2)-.0160)*1.0)
    win=np.clip(1-np.abs(es2)/.024,0,1)**.6*side; d=d+.0021*win*np.exp(-((ef2-up-.0062)/.0016)**2)+.0011*win*np.exp(-((ef2-up-.0108)/.0016)**2)+.0010*win*np.exp(-((ef2-lo+.0062)/.0016)**2)
    d=np.where(y>E['y']-.018,smax(d,-np.maximum(slit,(E['r']-.004)-ball),.0022),d); d=np.maximum(d,-(ball-(E['r']-.0002))) 
    # nose: the wings stand out to the front and side; a comma-shaped opening that is seen from in front: wide above and outside, running in and down
    d=smin(d,ell(P,(.352,.014,.0270),(.027,.0215,.0135)),.012); ring=[(.343,.0270,.0350),(.356,.0265,.0375),(.370,.0180,.0355),(.381,.0065,.0290),(.383,-.0010,.0225)]
    d=smin(d,path(P,ring,[.0060,.0098,.0100,.0082,.0040]),.0075)                      # the rim
    out=lambda q,o: [(a+.25*o,b+.72*o,c+.62*o) for a,b,c in q]; hole=out(ring,.0085); d=smax(d,-path(P,hole,[.0012,.0066,.0074,.0050,.0014]),.0030); d=smax(d,-path(P,ring[1:4],[.0052,.0060,.0036]),.0030); d=smax(d,-cap(P,(.364,.018,.034),(.325,.006,.018),.0062,.004),.004)
    d=d+.0016*np.exp(-(y/.0045)**2)*np.interp(s,[.34,.365,.395,.41],[0,1,1,0])*(f>-.02)                       # the shallow groove between the nostrils
    # lips and chin: the upper lip hangs a little over the lower, the chin is a round knob
    d=smin(d,ell(P,(.389,-.010,.012),(.021,.018,.021)),.011); d=smin(d,ell(P,(.377,-.0385,.006),(.021,.0120,.0190)),.0055); d=smin(d,ell(P,(.352,-.050,.004),(.016,.011,.014)),.006)
    m=np.interp(s,[.318,.34,.37,.40,.415],[-.0190,-.0225,-.0262,-.0270,-.0265]); ms=np.maximum(np.abs(f-m)-.0014,.318-s); d=smax(d,-np.maximum(ms,-(d+.0105)),.0032)
    d=d+side*0+.0007*np.clip(1-np.abs(s-.392)/.02,0,1)*np.sin(y*900)*(f<.0)                       # fine creases of the lip
    # veins under the thin skin
    d=d-side*(line2(s,f,[(.150,-.030,.0022,.2),(.178,-.028,.0024,1),(.205,-.022,.0024,1),(.24,-.016,.0022,.9),(.285,.000,.0020,.5),(.31,.010,.0018,0)],.0017)+line2(s,f,[(.240,-.016,.0020,.9),(.27,-.024,.0019,.8),(.305,-.021,.0018,.2)],.0014)+line2(s,f,[(.150,.004,.0020,.2),(.185,.016,.0020,.9),(.225,.022,.0018,.2)],.0013))
    return d
NK=[((.03,-.030),.050,.088),((-.055,-.045),.056,.106),((-.16,-.105),.064,.128),((-.28,-.215),.078,.158),((-.41,-.36),.098,.200),((-.56,-.52),.125,.250),((-.75,-.66),.155,.285)]      # neck in side view: (back is minus, height), half width, half depth
def field(P):
    """P in world/K"""
    s,f,y=P@U.astype('f'),P@F.astype('f'),np.abs(P[...,0]); d=head(np.stack([s,f,y],-1))
    n=150; k=np.linspace(0,1,len(NK)); t=np.linspace(0,1,n); from scipy.interpolate import CubicSpline as C; g=np.array([(a[0],a[1],w,h) for a,w,h in NK]); g=C(k,g)(t); yy,zz=-P[...,1],P[...,2]; best=np.full(P.shape[:-1],9.,'f')
    for a,b in zip(g[:-1],g[1:]):
        v=b[:2]-a[:2]; L=np.linalg.norm(v); v=v/L; o=((yy-a[0])*v[0]+(zz-a[1])*v[1])/L; q=np.clip(o,0,1); e=(yy-a[0])*-v[1]+(zz-a[1])*v[0]; w,h=a[2]+(b[2]-a[2])*q,a[3]+(b[3]-a[3])*q; e=-e      # e>0: crest side
        ww=w*(1-.42*np.clip(e/h,0,1)**1.6); r=np.sqrt((y/ww)**2+(e/h)**2); r=np.maximum((r-1)*np.minimum(ww,h),np.abs(o-q)*L*(np.abs(o-q)*L>.004)-9*(np.abs(o-q)*L<=.004)); best=np.minimum(best,r)
    # groove of the great vein along the throat, muscle above it
    d=smin(d,best,.030); return d
def mesh(h=.0022,name='horse'):
    bpy.utils.expose_bundled_modules(); import openvdb as vdb
    lo=np.array([-.17,-.42,-.62]); hi=np.array([.17,.52,.17]); m2=int(np.ceil(.17/h)); lo[0]=-m2*h; n=np.ceil((hi-lo)/h).astype(int); n[0]=2*m2+1
    if os.environ.get('NEAR'): hi[1]=.10; n=np.ceil((hi-lo)/h).astype(int); n[0]=2*m2+1
    ax=[(lo[i]+h*np.arange(n[i])).astype('f') for i in range(3)]; D=np.zeros(n,'f')
    from concurrent.futures import ThreadPoolExecutor as T
    def part(i): j=min(n[1],i+16); q=field(np.stack(np.meshgrid(ax[0][m2:],ax[1][i:j],ax[2],indexing='ij'),-1)); D[m2:,i:j]=q; D[:m2,i:j]=q[:0:-1]
    with T(int(os.environ.get('HERO_THREADS','8') or 8)) as p: list(p.map(part,range(0,n[1],16)))
    bw=h*4; D=np.clip(D,-bw,bw); g=vdb.FloatGrid(bw); g.copyFromArray(D); V,Q=g.convertToQuads(0.); V=(np.array(V)*h+lo)*K; Q=np.array(Q)[:,::-1]
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],Q.tolist()); me.validate(); me.shade_smooth(); o=common.link(bpy.data.objects.new(name,me)); m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=2; return o
def ear(sgn,mat,flick=0.):
    """long, thin, curved inwards at the tip, as with the horses of Marwar"""
    n,k=44,40; V=[]; base=hp(.012,.052,sgn*.030); t=np.linspace(0,1,n); up=F*.55-U*.83; up/=np.linalg.norm(up); side=X*sgn; fr=np.cross(side,up)*sgn; fr/=np.linalg.norm(fr); ln=.188; op=side*.62-np.cross(up,side)*.0+(-F*0+U*.78); op=op-up*(op@up); op/=np.linalg.norm(op); wd=np.cross(up,op)
    for x in t:
        c=base+up*ln*x+side*(.024*math.sin(math.pi*x)-.040*x**3.2)+U*(.018*math.sin(x*3)); w=np.interp(x,[0,.12,.35,.6,.82,.95,1],[.019,.027,.031,.026,.016,.007,.001]); a=np.linspace(-2.45,2.45,k)*np.interp(x,[0,.15,.5,1],[1.25,1.15,.92,.8]); V.append(c-op*w*np.cos(a)[:,None]*np.interp(x,[0,.3,1],[1,.95,.8])+wd*w*np.sin(a)[:,None])
    V=np.array(V); W=V.reshape(-1,3); Q=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n-1) for j in range(k-1)]; me=bpy.data.meshes.new('ear'); me.from_pydata(W.tolist(),[],Q); me.materials.append(mat); me.shade_smooth(); o=common.link(bpy.data.objects.new('ear%d'%sgn,me)); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.0035; m.offset=0; m=o.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=1; return o
def eyeat(sgn): return hp(EYE['s'],EYE['f'],sgn*(EYE['y']-.0105)),EYE['r']*K
if __name__=='__main__':
    t0=time.time(); common.reset(); m=common.plain('clay',(.42,.27,.19),.55); o=mesh(float(os.environ.get('H',.0030))); o.data.materials.append(m); print('skin',len(o.data.vertices),round(time.time()-t0)); common.testlight()
    for s in (1,-1):
        ear(s,m); c,r=eyeat(s); bpy.ops.mesh.primitive_uv_sphere_add(radius=r*.985,location=tuple(c),segments=64,ring_count=32); q=bpy.context.object; q.data.shade_smooth(); q.data.materials.append(common.plain('e',(.01,.006,.004),.08))
    V=dict(side=((-2.1,-.15,-.10),(0,-.12,-.22),52,(700,620)),three=((-1.15,-1.65,.0),(0,-.10,-.20),58,(700,620)),eye=((-.62,-.62,.02),tuple(hp(.13,.02,-.05)),85,(560,620)),nose=((-.62,-.95,-.30),tuple(hp(.35,0,-.02)),80,(560,620)),front=((.45,-1.95,-.35),tuple(hp(.33,0,0)),110,(560,620)),low=((.30,-1.7,-.55),tuple(hp(.36,0,0)),130,(560,620))); n=[]
    for k in (sys.argv[1:] or V): l,a,ln,r=V[k]; common.shot('h_'+k+'.png',l,a,ln,r,spp=12); n.append('h_'+k+'.png')
    common.sheet(n,'horse.png'); print('done',round(time.time()-t0))
