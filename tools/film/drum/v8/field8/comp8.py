"""Puts a century together: land, people, shadows, smoke, arrows, fire, the commander, and the wave of dust and light that brings it.
    python comp8.py still <folder> <century> <picture> out.png        python comp8.py clip <folder> <century> <first> <last> out.mp4
<folder> holds land<c>.exr (draw8.py land), p<c>_, s<c>_ (people, shade) and c<c>_ (cmd8.py). Pictures 0 to 71 are the century; 0 is the stroke; before 0 stands the century before it."""
import sys,os,math,subprocess,numpy as np,cv2; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_)
from see8 import *; import lay8
from set8 import D,EYE,PITCH,LENS,LIGHT,sun,bare,project,WALL
import people8 as PP, things8 as T8, field; GAP=T8.GAP
cv2.setNumThreads(2); W,H=1920,1080; sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,'f4')-a)/(b-a),0,1))
EXPO={1:.52,2:.44,3:.06,4:.20,5:.34,6:.34}; SAT={1:1.16,2:1.18,3:1.18,4:1.20,5:1.18,6:1.22}; PUNCH={1:1.26,2:1.30,3:1.30,4:1.30,5:1.28,6:1.30}
AMB={1:(.34,.30,.33),2:(.30,.36,.44),3:(.36,.44,.56),4:(.34,.36,.42),5:(.42,.31,.24),6:(.30,.17,.14)}      # the light of the sky on smoke
WARM={q:np.array(v,'f4') for q,v in {1:(1.02,1.,.98),2:(1.06,1.,.90),3:(1.08,1.,.87),4:(1.06,1.,.90),5:(1.02,1.,.97),6:(1.,1.,1.)}.items()}
DUST=(.62,.47,.32); SMOKE=(.92,.90,.88)
_S={}
def sprite(kind,age):
    """kind 0..2, age 0..13 (glides): three lamps and cover"""
    def g(a):
        if (kind,a) not in _S:
            f=os.path.join(field.TMP,'puff','%d_%02d.exr'%(kind,a)); x=read(f)['rgba'] if os.path.exists(f) else read(os.path.join(field.TMP,'puff','%d_%02d.exr'%(kind,0)))['rgba']; x=np.pad(x,((2,2),(2,2),(0,0))); _S[kind,a]=x.astype('f4')
        return _S[kind,a]
    a=min(max(age,0),12.999); i=int(a); w=a-i; return g(i)*(1-w)+g(i+1)*w
def lamps(c):
    """how strong the sun falls on smoke from the left, the right and behind it"""
    s=sun(c); col=np.array(LIGHT[c]['col'],'f4'); up=.35*max(s[2],0); return np.array([max(s[0],0)+up,max(-s[0],0)+up,max(-s[1],0)*1.0+.15*up],'f4')*.95,col
def stamp(img,sp,x,y,size,rot,alpha,tint,c,zbuf=None,z=0.,soft=1.,flat=None):
    """one cloud into the picture (linear light); behind whatever is nearer than z"""
    n=sp.shape[0]; R=size*.75
    x0,x1,y0,y1=int(max(0,x-R)),int(min(W,x+R+1)),int(max(0,y-R)),int(min(H,y+R+1))
    if x1-x0<2 or y1-y0<2 or alpha<.004: return
    k=size/n; ca,sa=math.cos(rot)/k,math.sin(rot)/k; M=np.array([[ca,sa,n/2-ca*(x-x0)-sa*(y-y0)],[-sa,ca,n/2+sa*(x-x0)-ca*(y-y0)]],'f4'); S=cv2.warpAffine(sp if k>.35 else cv2.GaussianBlur(sp,(0,0),.35/k),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    l,col=lamps(c); lit=(S[...,:3]*l).sum(-1,keepdims=True)*col+S[...,3:]*np.array(AMB[c],'f4'); a=S[...,3:]*alpha; lit=lit*alpha*np.array(tint,'f4')*(np.array([1.12,.96,.78],'f4') if c==6 else np.array([1.12,1.,.84],'f4') if c==5 else 1.)
    if zbuf is not None: m=np.clip((zbuf[y0:y1,x0:x1]-z)/soft+.5,0,1); m=cv2.GaussianBlur(m,(0,0),1.1)[...,None]; a=a*m; lit=lit*m
    r=img[y0:y1,x0:x1]; r*=1-a; r+=lit
class Puffs:
    """many clouds: born at picture t0 at p, thrown with v (m/s, braked by drag), carried by the wind, growing from s0 to s1 metres"""
    def __init__(s): s.L=[]
    def add(s,t0,p,v=(0,0,0),s0=.5,s1=3.,life=2.,a=.5,tint=DUST,drag=2.,rise=.2,r=None): s.L.append((t0,*p,*v,s0,s1,life,a,*tint,drag,rise,*r.random(4)))
    def done(s): s.A=np.array(s.L,'f8')
    def draw(s,img,k,c,zbuf,wind=(-.7,.1)):
        if not s.L: return
        A=s.A; t=(k-A[:,0])/24.; q=(t>=0)&(t<A[:,9]); A=A[q]; t=t[q]
        if not len(A): return
        dr=A[:,14]; e=(1-np.exp(-dr*t))/dr; u=t/A[:,9]; P=A[:,1:4]+A[:,4:7]*e[:,None]; P[:,0]+=wind[0]*t; P[:,1]+=wind[1]*t; P[:,2]+=A[:,15]*t; sz=A[:,7]+(A[:,8]-A[:,7])*(1-np.exp(-2.6*u))/(1-math.exp(-2.6)); P[:,2]=np.maximum(P[:,2],sz*.30); al=A[:,10]*np.minimum(.25+t/.22,1)*(1-u)**1.25; X,Y,Z=project(P,W); px=sz*LENS/36*W/Z
        for i in np.argsort(-Z):
            if Z[i]<6 or px[i]<2: continue
            stamp(img,sprite(int(A[i,16]*3)%3,(u[i]**.75*11+1.5*A[i,17])),X[i],Y[i],px[i]*1.25,(A[i,18]-.5)*2.2,al[i],A[i,11:14],c,zbuf,Z[i],max(.6,sz[i]*.45))
_B={}
def ground(x,y): return np.asarray(bare(x,y))
def build(c):
    """all smoke, fire and arrows of a century"""
    if c in _B: return _B[c]
    r=np.random.default_rng(500+c); B=Puffs(); arrows=[]; fire=[]; WH=PP.crowd(c)
    def trail(w,every,back,s0,s1,life,a,z=.2,frm=-70,to=96):
        for k in range(frm+int(r.integers(0,every)),to,every): x,y=w.place(k); g=w.turn*D; x-=math.sin(g)*back; y+=math.cos(g)*back; q=r.normal(0,.5,2); B.add(k,(x+q[0],y+q[1],z),(r.normal(0,.5),r.normal(0,.5),r.uniform(.2,.9)),s0,s1*r.uniform(.7,1.3),life*r.uniform(.7,1.2),a*r.uniform(.6,1.2),DUST,2.,.25,r)
    for w in WH:
        if w.n=='ch1': trail(w,2,3.2,.7,3.6,1.7,.30)
        elif w.n[:3]=='bu2': trail(w,4,.5,1.2,4.5,2.2,.24)
        elif w.n[:3] in ('ri3','re3'): trail(w,6,1.0,1.1,5.8,2.2,.29)
        elif w.v and r.random()<.10: trail(w,24,0,.8,3.6,2.6,.10)
    def volley(src,to,t0,T,n,jit=6.,spread=5.):
        for i in range(n): p=src[int(r.integers(0,len(src)))]; q=np.array([to[0]+r.normal(0,spread),to[1]+r.normal(0,spread*.6),to[2]]); tt=T*r.uniform(.92,1.08); a=np.array([p[0],p[1],2.]); v=(q-a)/tt; v[2]+=4.905*tt; arrows.append((t0+r.normal(0,jit*.5),*a,*v,tt))
    if c==1:
        S=[(w.x,w.y) for w in WH if w.n[:3]=='ar1']; volley(S,(-36,-96,1),-22,3.0,260,5,16); volley(S,(-34,-100,1),25,3.0,460,7,17)
    if c==4:
        S=[(w.x,w.y) for w in WH if w.n[:3]=='ar4']; volley(S,(-52,-132,9),-34,4.0,1200,9,13); volley(S,(-54,-130,9),2,4.1,2100,10,14); volley(S,(-50,-132,9),40,4.0,1500,9,14); E_=[(-22-i*4.,-140+i*1.9) for i in range(20)]; volley(E_,(0,-64,1),-10,3.2,150,10,15); volley(E_,(-4,-74,1),34,3.2,170,12,15)
        for i,(x,f,when) in enumerate(PP.THROW):
            X,Y=PP.HIT4[i]; T=(math.hypot(X-x,Y+f)-3.3)/36.; hits=[when+24*T,when+24*T-58-7*i]
            for h in hits:
                for _ in range(16): B.add(h,(X+r.normal(0,1.2),Y+2.6,7.5+r.normal(0,1.2)),(r.normal(0,5),r.uniform(2,9),r.normal(1,4)),.8,r.uniform(3,6.5),2.6,.55,(.66,.52,.37),2.6,-.5,r)
            for _ in range(8): B.add(when-2,(x+r.normal(0,2.),-f+r.normal(0,2.),.3),(r.normal(0,2),r.normal(0,2),.5),1.,4.5,2.2,.22,DUST,2.,.2,r)
    if c==5:
        for w in WH:
            if w.n[:3]!='ma5' or w.freeze: continue
            t0=(12-w.ph)%72; t0=[t0-72,t0]
            g=w.turn*D; d=np.array([math.sin(g),-math.cos(g),.05]); p=np.array([w.x,w.y,1.46])+d*1.75
            for t in t0:
                if t>95: continue
                fire.append((t,*p,.55)); 
                for j in range(2): B.add(t,p+d*.3*j,d*r.uniform(5,17)+r.normal(0,.6,3),.28,r.uniform(1.6,3.0),r.uniform(1.5,2.6),.50,SMOKE,3.6,.45,r)
                B.add(t+3,p+d*2.,d*3+r.normal(0,.5,3),1.2,r.uniform(3.5,5.5),r.uniform(3.,4.5),.17,SMOKE,2.,.35,r)
    if c==6:
        for i,(x,f) in enumerate(PP.GUNS):
            g=PP.aim6(i)*D; d=np.array([math.sin(g),-math.cos(g),.09]); p=np.array([x,-f,1.45])+d*2.3; X,Y=PP.AIMS[i]; n=np.array([.45,.89,0])
            for t in (PP.FIRE6[i],PP.FIRE6[i]-66-4*i,PP.FIRE6[i]+66+6*((i*5)%6)):
                fire.append((t,*p,2.6)); 
                for j in range(15): B.add(t,p+d*.2*j,d*r.uniform(3,34)+r.normal(0,1.5,3),.8,r.uniform(4,8.5),r.uniform(3.,5.),.60,SMOKE,3.2,.45,r)
                for j in range(5): a=r.uniform(0,6.28); B.add(t,p-[0,0,1.3],(6*math.cos(a),6*math.sin(a),.4),.8,4.5,1.8,.30,DUST,3.,.1,r)
                if t>=0 or i<3:
                    for j in range(12): B.add(t+4,(X+r.normal(0,1.),Y+3.,5+r.normal(0,1.8)),n*r.uniform(1,9)+r.normal(0,2.5,3),.9,r.uniform(3.5,7.),r.uniform(1.8,3.),.50,(.66,.60,.54),2.4,-.3,r)
        a,b=np.array(WALL[1]),np.array(WALL[2]); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([.45,.89])
        for j in range(230):      # the dust of the falling wall
            t=18+56*r.random()**1.25; u=r.uniform(*GAP); z=max(.4,(1-(t-18)/40.)*r.uniform(0,12)); o=r.uniform(-1.5,3.5); q=a+d*u+n*o; B.add(t,(*q,z),(*(n*r.uniform(-2,9)+r.normal(0,2.,2)),r.uniform(-.5,4.5)),2.2,r.uniform(8,18),r.uniform(3.4,6.),.40,(.66,.60,.54),1.5,.5,r)
    B.done(); _B[c]=(B,np.array(arrows) if arrows else None,np.array(fire) if fire else None); return _B[c]
def shoot(img,A,k,zbuf,c):
    """arrows: dark fine strokes along their way"""
    t=(k-A[:,0])/24.; q=(t>.03)&(t<A[:,7]); A=A[q]; t=t[q][:,None]; p=A[:,1:4]+A[:,4:7]*t; p[:,2]-=4.905*t[:,0]**2; v=A[:,4:7].copy(); v[:,2]-=9.81*t[:,0]; v/=np.linalg.norm(v,axis=1)[:,None]; a=p-v*.55; b=p+v*.95; X0,Y0,Z=project(a,W); X1,Y1,_=project(b,W); m=np.zeros((H,W),'f4'); 
    for i in range(len(A)):
        if not(0<=X0[i]<W and 0<=Y0[i]<H): continue
        if zbuf[int(Y0[i]),int(X0[i])]<Z[i]-1: continue
        w=.030*LENS/36*W/Z[i]; lay=m; cv2.line(lay,(int(X0[i]*16),int(Y0[i]*16)),(int(X1[i]*16),int(Y1[i]*16)),float(min(.95,.30+w*.55)),1 if w<1.7 else 2,cv2.LINE_AA,4)
    m=np.clip(m,0,1)[...,None]; col=np.array(AMB[c],'f4')*.16; img*=1-m; img+=m*col
def glow(img,F,k,zbuf,c):
    for t,x,y,z,s in F:
        q=k-t
        if not 0<=q<3.: continue
        X,Y,Z=project(np.array([x,y,z]),W); R=s*LENS/36*W/Z
        if zbuf[int(np.clip(Y,0,H-1)),int(np.clip(X,0,W-1))]<Z-2: continue
        for rr,e,col in (((.30,(4.2,2.2,.5)[int(q)],(1.,.52,.16)),(2.2,(.22,.12,.04)[int(q)],(1.,.50,.18))) if s<1 else ((1.1,(26,15,4)[int(q)],(1.,.78,.42)),(4.0,(1.6,.9,.25)[int(q)],(1.,.50,.18)))):
            n=int(R*rr*(4.6 if s<1 else 2.4))+3; x0,x1,y0,y1=max(0,int(X)-n),min(W,int(X)+n),max(0,int(Y)-n),min(H,int(Y)+n)
            if x1-x0<2 or y1-y0<2: continue
            yy,xx=np.mgrid[y0:y1,x0:x1]; g=np.exp(-(((xx-X-(.35*R if s<1 else 0))/(R*rr*(1.7 if s<1 else 1)))**2+((yy-Y)/(R*rr*.75))**2)); img[y0:y1,x0:x1]+=(g*e)[...,None].astype('f4')*np.array(col,'f4')
_L={}
def sway(img,z,k):
    """the near grass moves in the wind"""
    w=sm(16,7,z)*(z<20); 
    if not hasattr(sway,'g'): sway.g=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
    x,y=sway.g; t=k/24.; hgt=np.clip((1080-y)/260,0,1); w=cv2.GaussianBlur(w.astype('f4'),(0,0),5)*hgt; dx=w*(5.5*np.sin(2*math.pi*.55*t+x*.011+y*.006)+2.2*np.sin(2*math.pi*1.3*t+x*.031)); return cv2.remap(img,x+dx,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def scale(a,order=cv2.INTER_CUBIC): return a if a.shape[:2]==(H,W) else cv2.resize(a,(W,H),interpolation=order)
def layer(d,what,c,k):
    """shadows and commander are drawn for every second picture; between two stands their middle"""
    f=lambda k: f'{d}/{what}{c}_{k+100:03d}.exr'
    if os.path.exists(f(k)): return read(f(k))
    if os.path.exists(f(k-1)) and os.path.exists(f(k+1)): return dict(rgba=(read(f(k-1))['rgba']+read(f(k+1))['rgba'])/2)
    return read(f(k-1)) if os.path.exists(f(k-1)) else None
def century(d,c,k,cmd=True):
    """the finished light of picture k of century c, without the wave"""
    if c not in _L:
        _L.clear() if len(_L)>1 else None; q=read(f'{d}/land{c}.exr'); _L[c]=dict(rgba=scale(q['rgba']),z=scale(q['z'],cv2.INTER_NEAREST))
    L=_L[c]; n='%d_%03d.exr'%(c,k+100); P=read(f'{d}/p{n}'); P=dict(rgba=scale(P['rgba'],cv2.INTER_LINEAR),z=scale(P['z'],cv2.INTER_NEAREST));
    if c==6: m=(P['z']>122)&(P['z']<165); P['rgba']=np.array(P['rgba']); P['rgba'][m,:3]*=(.78,.86,.92)      # the loose stones stand in the same shade as their wall
    sh=layer(d,'s',c,k); img,z=lay8.lay({'rgba':np.dstack([sway(L['rgba'][...,:3],L['z'],k),L['rgba'][...,3]]),'z':L['z']},P,sh,{1:1.25,2:.9,3:.45,4:.8,5:.9,6:1.}[c]); img=np.ascontiguousarray(img,'f4'); B,A,F=build(c)
    if A is not None: shoot(img,A,k,z,c)
    if F is not None: glow(img,F,k,z,c)
    B.draw(img,k,c,z)
    C=layer(d,'c',c,k) if cmd else None
    if C is not None: C=scale(C['rgba'],cv2.INTER_LINEAR); g=(L['z']<3.9)[...,None]; img=img*(1-C[...,3:])+C[...,:3]
    return img
def wave(new,old,k,c):
    """the stroke of the drum: a wall of dust and light runs from the left over the field in half a second, behind it stands the next century"""
    r=np.random.default_rng(40+c); x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); F=-260+(k+1)/12.*2420; n=cv2.resize(r.random((9,7)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)-.5; n2=cv2.resize(r.random((26,22)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)-.5; f=F-.16*(y-540)+n*330+n2*110-x
    m=sm(-60,130,f)[...,None]; out=old*(1-m)+new*m; hot=np.exp(-((f-20)/190.)**2)[...,None]; col=np.array(LIGHT[c]['col'],'f4'); fade=max(0,1-max(0,k-10)/9.)
    for j in range(64):      # the wall of dust itself, in depth: small and far at the horizon, great and near below
        yy=r.uniform(.33,1.06)*H; dep=(yy-.33*H)/(.73*H); size=(230+560*dep)*r.uniform(.75,1.3); lag=abs(r.normal(0,1))*240-70; v=1-.25*min(1,max(0,lag/500)); xx=F-.16*(yy-540)+(n[int(min(yy,H-1)),int(np.clip(F,0,W-1))])*330-lag*(1+.06*k); stamp(out,sprite(j%3,3.+5*r.random()+.25*k),xx,yy-size*.18,size,r.uniform(-1,1)+.05*k,min(.85,(.55+.3*r.random())*fade*1.1),(.80,.62,.43),c)
    out+=hot*col*(.70*fade)*np.clip(1.25-np.abs(y-470)/760,0,1)[...,None]; return out
def grade(x,c,k=0,mix=None):
    e,s,p=EXPO[c],SAT[c],PUNCH[c]
    if mix: q=mix[1]; e,s,p=(a[mix[0]]*(1-q)+a[c]*q for a in (EXPO,SAT,PUNCH))
    hi=np.maximum(x-1.1,0); hi=np.minimum(hi,8); b=cv2.resize(cv2.GaussianBlur(cv2.resize(hi,(480,270),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); x=x+b*.16; v=getattr(grade,'v',None)
    if v is None: yy,xx=np.mgrid[0:H,0:W]; v=grade.v=(1-.26*np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))-.45,0,1)**1.5)[...,None].astype('f4')
    o=agx(x*v*WARM[c],e,p,s); g=np.random.default_rng(900+k+100*c).normal(0,.0065,(H,W,1)).astype('f4'); return np.clip(o+g,0,1)
def picture(d,c,k):
    """c, k on the film: before 0 the older century, 0 to 20 under the wave"""
    if k<0 and c>1: return grade(century(d,c-1,72+k),c-1,72+k)
    if k>=72 and c<6: return picture(d,c+1,k-72)
    n=century(d,c,k)
    if c>1 and 0<=k<20: o=century(d,c-1,72+k) if k<12 else n; n=wave(n,o,k,c); return grade(n,c,k,(c-1,min(1,(k+1)/12.)))
    return grade(n,c,k)
def bgr(x): return (x[...,::-1]*255+.5).astype('u1')
def encode(f): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','10','-preset','slow','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart',f],stdin=subprocess.PIPE)
if __name__=='__main__':
    d=sys.argv[2]; c=int(sys.argv[3])
    if sys.argv[1]=='still': cv2.imwrite(sys.argv[5],bgr(picture(d,c,int(sys.argv[4]))))
    else:
        p=encode(sys.argv[6])
        for k in range(int(sys.argv[4]),int(sys.argv[5])+1): p.stdin.write(bgr(picture(d,c,k)).tobytes())
        p.stdin.close(); p.wait()
