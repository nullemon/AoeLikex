# The maker's sign before The Drum: a spark opens into a sun of light, the sun folds down into the ropes of a war drum, and that is the real drum of scene 1.
# python intro.py <first> <last> <folder> <first picture of scene 1> <letters.png>      24 pictures a second, 6 seconds
import math,sys,os,random
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFilter,ImageChops
a,b=int(sys.argv[1]),int(sys.argv[2]); out=sys.argv[3]; real=np.asarray(Image.open(sys.argv[4]).convert('RGB').resize((1920,1080)),np.float32)/255
word=Image.open(sys.argv[5]).convert('RGBA'); W,H,Q=1920,1080,2; os.makedirs(out,exist_ok=True)
END=(1003,832,918,176,math.radians(-7.3)); N=48
def ease(t,p,q): u=min(1,max(0,(t-p)/(q-p))); return u*u*u*(u*(6*u-15)+10)
def out3(t,p,q): u=min(1,max(0,(t-p)/(q-p))); return 1-(1-u)**3
rnd=random.Random(4); sparks=[(rnd.random()*6.283,.25+rnd.random()*1.0,rnd.random(),rnd.random()) for _ in range(150)]
def frame(n):
    t=n/24; k=ease(t,3.9,5.9); tilt=ease(t,3.9,5.8)*math.acos(END[3]/END[2]); turn=(1-out3(t,.3,3.6))*1.1+ .02*t
    A=390+(END[2]-390)*k; cx=960+(END[0]-960)*k; cy=545+(END[1]-545)*k; r=END[4]*k; A*=1+.02*math.sin(min(t,3.9)*.8)
    ct,st=math.cos(tilt),math.sin(tilt); cr,sr=math.cos(r),math.sin(r)
    def P(rad,ang,z=0.):
        x=rad*math.cos(ang); y=rad*math.sin(ang); X=A*x; Y=A*(y*ct-z*st); return ((cx+X*cr-Y*sr)*Q,(cy+X*sr+Y*cr)*Q)
    im=Image.new('F',(W*Q,H*Q),0); hot=Image.new('F',(W*Q,H*Q),0); d=ImageDraw.Draw(im); dh=ImageDraw.Draw(hot)
    def line(p,v,w=2.2,h=0):
        w=max(1,round(w*Q*(1+.5*k))); (dh if h else d).line(p,fill=v,width=w,joint='curve')
    def ring(rad,v,w,upto=1,z=0.,wob=0,ph=0,cnt=48):
        m=max(2,int(360*upto)); line([P(rad+wob*math.sin(cnt*q+ph),q-1.5708,z) for q in (i*2*math.pi/360 for i in range(m+1))],v,w)
    # 1 the spark, and the rays that shoot out of it and come to rest as a sun
    s=out3(t,.3,1.5); back=ease(t,1.2,2.5); fold=ease(t,3.7,5.3)
    if t<2.6:
        g=max(0,1-ease(t,1.3,2.4)); rr=(5+16*out3(t,.0,.45))*Q*(1+.25*math.sin(t*40)*(t<.5)); c=P(0,0); dh.ellipse([c[0]-rr*g,c[1]-rr*g,c[0]+rr*g,c[1]+rr*g],fill=1.6*g*min(1,t*5))
    if s>0:
        for i in range(N*2):
            q=i*math.pi/N+turn; far=s*(4.2 if i%2 else 3.2); lo=(.0+.62*ease(t,1.0,1.9)); hi=far+((1.60 if i%4==0 else 1.34 if i%2==0 else 1.18)-far)*back
            z=0
            if i%2 and back>.95: lo=1.06
            v=.95 if i%2==0 else .55
            if i%2==0: # the long rays leave the skin free and stand outside the rim
                lo=lo+(1.06-lo)*back
            if hi<=lo: continue
            f=fold; lo2=lo+(1.0-lo)*f*back; hi2=hi+(.80-hi)*f; zz=-.95*f*(1 if i%2==0 else .5)
            m=1 if f<.02 else 1
            if f>.0 and i%2: v*=(1-f)
            twist=(math.pi/N)*f # ropes run slantwise, up and down again
            if f>.0 and math.sin(q)<0: v*=1-ease(t,4.2,5.0)*min(1,-math.sin(q)*4) # what is behind the skin is not seen
            if v>.02:
                line([P(lo2,q),P(hi2,q+twist,zz)],v,2.0)
                if f>.05 and i%2==0: line([P(hi2,q+twist,zz),P(lo2,q+2*twist)],v*f,2.0)
    # 2 the rim closes: a twisted rope and the inner circle of the skin
    c=ease(t,1.2,2.05)
    if c>0:
        for ph in (0,math.pi): ring(.985,.95,2.4,c,0,.022,ph+turn*N,48)
        ring(1.035,.7,1.6,c); ring(.93,.7*(1-.6*fold),1.6,c); 
        if t<4.9: ring(.80,.55*(1-ease(t,4.2,4.9)),1.3,ease(t,1.5,2.4))
        if fold>.1: ring(.80,.7*fold*(1-ease(t,4.2,5)),2,1,-.95*fold)
        # small petals of brass nails between the two circles
        o=ease(t,2.2,2.8)*(1-ease(t,4.3,5))
        if o>0:
            for i in range(N): x,y=P(.865,i*2*math.pi/N+turn); e=5*Q*o; d.ellipse([x-e,y-e*max(ct,.25),x+e,y+e*max(ct,.25)],fill=.8*o)
    # 3 each blow: a ring of light runs over the skin
    for hit in (2.0,4.0):
        u=(t-hit)/.8
        if 0<=u<1: ring(.1+1.5*u**.7,1.1*(1-u)**2,3)
    # sparks fly up at the blow
    for q,sp,x,y in sparks:
        for hit in (2.0,4.0):
            u=t-hit
            if 0<u<1.5:
                p=P(.98+sp*u*.55,q,0); px,py=p[0],p[1]-(60*u-70*u*u)*Q*x*2; e=(1.1+1.6*y)*Q*(1-u/1.5); dh.ellipse([px-e,py-e,px+e,py+e],fill=1.3*(1-u/1.5))
    L=np.asarray(im.resize((W,H),Image.BOX),np.float32); G=np.asarray(hot.resize((W,H),Image.BOX),np.float32); T=L+G
    def blur(x,s):
        q=max(1,int(s/3)); y=gaussian_filter(np.asarray(Image.fromarray(x).resize((W//q,H//q),Image.BOX)),s/q); return np.asarray(Image.fromarray(y).resize((W,H),Image.BICUBIC),np.float32)
    gl=blur(T,5)*.9+blur(T,22)*1.0+blur(T,90)*1.3
    img=T[...,None]*np.array([1.,.86,.62])+gl[...,None]*np.array([1.,.48,.14])
    # 4 the maker's name, gold on the skin; it lies on the drum and goes with it
    o=ease(t,2.45,3.3)*(1-ease(t,4.35,5.1))
    if o>0:
        w=1.42*A; s=w/word.width; hh=word.height*s; X0,Y0=cx,cy
        # out -> in: undo turn, tilt and size
        M=np.array([[cr*s,-sr*s*ct],[sr*s,cr*s*ct]]); I=np.linalg.inv(M); ox=word.width/2-I[0,0]*X0-I[0,1]*Y0; oy=word.height/2-I[1,0]*X0-I[1,1]*Y0
        lay=np.asarray(word.transform((W,H),Image.AFFINE,(I[0,0],I[0,1],ox,I[1,0],I[1,1],oy),Image.BICUBIC),np.float32)/255
        xs=np.arange(W,dtype=np.float32)[None,:]; sweep=np.clip((960-w/2+w*1.5*out3(t,2.45,3.5)-xs)/(w*.22),0,1); al=lay[...,3]*sweep*(1-ease(t,4.35,5.1)); shine=np.exp(-((xs-(960-w/2+w*1.6*ease(t,2.5,3.9)))/60)**2)
        col=lay[...,:3]*np.array([1.12,.90,.62])*(1.12+1.6*shine[...,None]); img=img*(1-al[...,None])+col*al[...,None]
    # 5 the real drum comes up under the lines
    m=ease(t,4.75,5.95); img=1-np.exp(-img*1.15); img=img*(1-ease(t,5.35,6.0)*1.0); R=real*m
    img=1-(1-np.clip(img,0,1))*(1-R)
    img*= .80+.20*(1-(((np.arange(W)-960)/1300)**2)[None,:,None])*1.0 if m<.01 else 1
    g=np.random.default_rng(n).normal(0,.006,(H,W,1)); return Image.fromarray((np.clip(img+g*(1-m),0,1)*255+.5).astype('uint8'))
for n in range(a,b+1): frame(n).save(f'{out}/{n:04d}.png',compress_level=1)
