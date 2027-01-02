"""Who stands where, in each century, at each picture (24 a second, 0 = the stroke of the drum).   crowd(c) -> list of Who; Who.at(k) -> x, y, z, turn, moment"""
from set8 import *
TMPS=field.TMP
ZL={}
class Who:
    """one figure: f(t) -> (x,y) or None; turn in degrees (-90: to the right of the picture, 0: into it)"""
    def __init__(s,name,x,y,turn,v=0.,ph=0,size=1.,start=0,once=False,zoff=0.,tint=(1.,1.,1.),acc=0.,z=None,hide=None): s.n,s.x,s.y,s.turn,s.v,s.ph,s.size,s.start,s.once,s.zoff,s.tint,s.acc,s.z,s.hide=name,x,y,turn,v,ph,size,start,once,zoff,tint,acc,z,hide; s.freeze=False
    def place(s,k):
        t=(k)/24.; a=s.turn*D; d=s.v*t; return s.x+math.sin(a)*d,s.y-math.cos(a)*d
def block(W,r,names,x,f,turn,wide,deep,v,gap=(1.05,1.5),loose=.13,miss=.05,size=(.96,1.05),sync=None,period=24,tint=None,keep=None):
    """a company: its first rank has its middle at (x, f); ranks stand behind one another against the way it goes; wide: number beside one another, deep: number of ranks"""
    a=turn*D; go=np.array([math.sin(a),-math.cos(a)]); sd=np.array([go[1],-go[0]]); ph=int(r.integers(0,24))
    for i in range(deep):
        for j in range(wide):
            if r.random()<miss: continue
            p=np.array([x,-f])-go*(i*gap[1]+r.normal(0,loose))+sd*((j-(wide-1)/2)*gap[0]+r.normal(0,loose))-go*.25*math.sin(j*.35+ph)
            if keep and not keep(p[0],p[1]): continue
            g=r.uniform(.82,1.14); W.append(Who(names[int(r.integers(0,len(names)))],p[0],p[1],turn+r.normal(0,4),v,(sync(i,j) if sync else int(r.integers(0,period)))%period,r.uniform(*size),tint=(g,g*r.uniform(.96,1.03),g*r.uniform(.92,1.06))))
def free(x,y): return np.hypot(x,y)>26 and river(x,y)>1.25
def crowd(c):
    W=[]; r=np.random.default_rng(100+c)
    if c==1:
        for i,(x,f,tn) in enumerate(((6.5,36,-80),(-1,47,-76),(8,58,-74),(-4,69,-72),(4,84,-70),(-7,98,-70))): W.append(Who('ch1',x,-f,tn,7.,(5*i)%12,1.,tint=(1,.97-.04*(i%3),.94)))
        for x,f,wd in ((20,50,18),(20,70,24),(20,92,30),(17,118,36),(44,98,20),(14,146,40)):
            block(W,r,['sh1a','sh1b','sh1c'],x-6,f,-50,wd,3,1.28,gap=(1.0,1.6)); block(W,r,['ar1a','ar1b','ar1c'],x-.5,f-5,-50,wd,4,0,gap=(1.4,1.8),period=60,sync=lambda i,j: 34-26+i*2+(j*7)%4)
        block(W,r,['sh1a','sh1b','sh1c'],-9,33,-52,10,4,1.28,gap=(1.1,1.7))
        for x,f,wd,dp in ((-22,66,20,9),(-27,88,24,10),(-31,112,28,10),(-35,142,30,10),(-62,100,20,9),(-70,130,24,9)): block(W,r,['pk1a','pk1b','pk1c'],x,f,128,wd,dp,1.28,gap=(.95,1.25),loose=.07,sync=lambda i,j: 3*(i%2))
    if c==2:
        for i,(x,f) in enumerate(((3.5,37),(-3.5,46),(6,55),(-2,65),(7.5,76),(-3,86),(4.5,99),(-5,112),(2,128),(-8,142))): W.append(Who(('bu2a','bu2b')[i%2],x,-f,-80+2*(i%3),2.16*1.15,(11*i)%30,(1.14,1.10,1.18)[i%3]))
        for x,f,wd,dp in ((20,42,12,6),(22,60,17,7),(22,81,22,8),(21,104,26,9),(17,132,30,9),(50,112,22,9),(-15,37,8,4)): block(W,r,['sp2a','sp2b','sp2c','sh1b'],x,f,-54,wd,dp,1.28*1.3)
        for x,f,wd,dp in ((-19,54,16,7),(-22,73,20,8),(-26,95,26,9),(-30,124,30,10),(-58,90,20,9),(-66,122,24,10)): block(W,r,['en2a','en2b','en2c'],x,f,126,wd,dp,.9,gap=(1.05,1.35))
        for i,(x,f) in enumerate(((-33,88),(-37,112))): W.append(Who('bu2c',x,-f,100,2.0,(13*i+4)%30,1.1))
    if c==3:
        n=0
        for f0 in np.arange(31,128,2.9):
            for q in range(5):
                x=20+7.4*q+.05*abs(f0-52)+r.normal(0,1.5); f=f0+r.normal(0,.9)
                if x>34+f*.25 or r.random()<.10: continue
                W.append(Who(('ri3a','ri3b','ri3c','ri3d')[int(r.integers(0,4))],x,-f,-83+r.normal(0,3)+4*(f>70),8*r.uniform(.93,1.05),int(r.integers(0,12)),r.uniform(.98,1.05),tint=(lambda g:(1.5*g,1.28*g,1.05*g))(r.uniform(.9,1.3)))); n+=1
        for f0 in np.arange(36,140,3.1):
            for q in range(4): W.append(Who(('re3a','re3b','re3c')[int(r.integers(0,3))],-29-8.*q-.06*abs(f0-62)+r.normal(0,1.6),-(f0+r.normal(0,1.)),94+r.normal(0,3),7*r.uniform(.93,1.05),int(r.integers(0,12)),r.uniform(.98,1.05)))
        for x,f,wd,dp in ((48,92,14,8),(52,118,16,9)): block(W,r,['sp4a','sp4b','sp4c'],x,f,-80,wd,dp,1.28)
    if c==4:
        for x,f,wd,dp,nm in ((15,35,11,3,'a'),(17,47,14,4,'a'),(9,71,16,4,'a'),(13,116,20,5,'a')): block(W,r,['ar4a','ar4b'],x,f,-38,wd,dp,0,gap=(1.3,1.8),period=60,sync=lambda i,j: 20+(j*5+i*3)%7)
        for x,f,wd,dp in ((-6,66,9,9),(-13,92,10,9),(-2,98,10,10)): block(W,r,['ru4a','ru4b','ru4c'],x,f,-30,wd,dp,3.1,gap=(1.3,1.7),period=16)
        for x,f,wd,dp in ((33,66,14,8),(38,92,16,9),(36,122,18,9)): block(W,r,['sp4a','sp4b','sp4c'],x,f,-60,wd,dp,1.28)
        for x,f,wd,dp in ((-14,42,13,4),(-22,57,14,5),(-30,74,13,6)): block(W,r,['sp4a','sp4b','sp4c'],x,f,-24,wd,dp,1.28,gap=(1.1,1.6))
        W+=engines4(r); W+=guards(r)
    if c==5:
        for n,(x0,sh) in enumerate(((6.5,0),(8.6,1),(10.7,2),(15.5,0),(17.6,1),(19.7,2),(25,0),(27.1,1))):
            for j,f in enumerate(np.arange(31,142,1.18)):
                if r.random()<.03 or (f%27)<2.2: continue
                W.append(Who(('ma5a','ma5b','ma5c','ma5d')[int(r.integers(0,4))],x0-.07*(f-31)+r.normal(0,.10),-f+r.normal(0,.1),-83+r.normal(0,2),0,(12-fire5(n,f)+72*2)%72 if n<3 else int(r.integers(0,3)),r.uniform(.96,1.05),tint=(lambda g:(g,g*.99,g*.97))(r.uniform(.82,1.1)))); W[-1].freeze=n>=3
        for f in range(34,140,27): W.append(Who('ri6a' if f%2 else 'ri6b',13.2-.07*(f-31),-f+6,-83,0,0,1.03))
        for x,f,wd,dp in ((42,82,16,8),(46,112,18,9)): block(W,r,['mu5a','mu5b'],x,f,-78,wd,dp,1.28)
        for x,f,wd,dp in ((-15,41,10,6),(-17,56,13,7),(-19,74,15,7),(-21,95,17,8),(-23,119,18,8),(-34,66,14,6)): 
            a=len(W); block(W,r,['ru5a','ru5b','ru5c'],x,f,97,wd,dp,3.6,gap=(1.5,2.2),loose=.4,miss=.12,period=16,keep=lambda x,y: not wallside(x,y))
            for w in W[a:]:
                d=-w.x-10
                if d<16 and r.random()<(.50 if d<9 else .30): w.fall=int(r.choice([14,15,16,17,37,38,39,40,61,62,63]))+int(max(d,0)*.06); w.who=('fa5a','fa5b')[int(r.integers(0,2))]
        W+=guards(r)
    if c==6:
        for i,(x,f) in enumerate(GUNS):
            a=aim6(i)*D; go=np.array([math.sin(a),-math.cos(a)]); sd=np.array([go[1],-go[0]]); p=np.array([x,-f])
            for nm,u,v,tn in (('gu6a',-2.1,1.5,-6),('gu6b',-1.0,-2.0,14),('gu6b',.6,-2.5,20),('gu6c',-3.4,-1.6,0),('gu6d',-4.6,1.9,0),('gu6b',-3.9,.2,0)):
                q=p+go*u+sd*v; W.append(Who(nm,q[0],q[1],aim6(i)+tn,0,int(r.integers(0,48)),r.uniform(.97,1.05)))
        for x,f,wd,dp in ((26,52,12,7),(27,72,14,8),(22,96,16,9),(18,122,18,9)): block(W,r,['mu6a','mu6b','mu6c'],x,f,-52,wd,dp,0.35,gap=(1.0,1.5),sync=lambda i,j: 0)
        for x,f,wd,dp in ((-9,84,12,8),(-14,102,12,7),(-9,40,11,5),(-16,54,13,6),(-22,72,14,6)): block(W,r,['ru4a','ru4b','ru4c'],x,f,-24,wd,dp,3.0,gap=(1.3,1.7),period=16)
        for i in range(26): W.append(Who(('ri6a','ri6b')[i%2],36+4.2*(i%7)+r.normal(0,.5),-(72+4.5*(i//7)*2+r.normal(0,.5)),-60,0,0,1.02))
        W+=guards(r,six=True)
    return [w for w in W if free(w.x,w.y) or w.z is not None]
def fire5(rank,f): return (0,24,48)[rank%3]+int(round((f-31)*.15))+(hash((rank,round(f,1)))%4)+1      # the picture at which this man fires: the first rank on the stroke, running away from us, the next a second later
GUNS=[(4.5,34.5),(10.5,43.),(1.5,50.),(8.,60.),(-.5,70.),(6.,83.)]
AIMS=[(-45,-129),(-48,-127),(-43,-130),(-49,-127),(-44,-129),(-47,-128)]
def aim6(i): x,f=GUNS[i]; X,Y=AIMS[i]; return math.degrees(math.atan2(X-x,-(Y+f)))
FIRE6=[0,5,9,2,13,7]
def guards(r,six=False):
    """the others on the great wall and on its towers"""
    import things8 as T; W=[]; P=np.array(WALL)
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); n=n*(1 if n[1]>0 else -1); tn=math.degrees(math.atan2(n[0],-n[1]))
        for u in np.arange(5,L-4,1.65):
            if r.random()<.35: continue
            if six and i==1: continue
            q=a+d*u+n*.55; W.append(Who(('wl4a','wl4b','wl4c')[int(r.integers(0,3))],q[0],q[1],tn+r.normal(0,14),0,int(r.integers(0,48)),1.,z=T.HI+.35))
    for (x,y),h in zip(P,(17,15,15,16.5,15,16)):
        for g in np.linspace(0,6.28,7)[:-1]: W.append(Who(('wl4a','wl4b','wl4c')[int(r.integers(0,3))],x+2.9*math.cos(g),y+2.9*math.sin(g),math.degrees(math.atan2(-x,y*-1)) if False else 160+r.normal(0,30),0,int(r.integers(0,48)),1.,z=h+.3))
    return W
THROW=[(22,54,0.),(3,78,10.),(24,98,18.)]      # the stone throwers: place and the picture at which each looses
HIT4=[(-34.,-131.),(-46.,-127.),(-58.,-119.)]
def aim4(i): x,f,_=THROW[i]; X,Y=HIT4[i]; return math.degrees(math.atan2(X-x,-(Y+f)))
def engines4(r):
    W=[]
    for i,(x,f,_) in enumerate(THROW):
        a=aim4(i)*D; go=np.array([math.sin(a),-math.cos(a)]); sd=np.array([go[1],-go[0]])
        for nm,u,v,tn in (('wo4a',-6.5,2.6,0),('wo4b',-3.5,3.8,0),('pu4a',-6.0,-2.6,178),('pu4b',-7.6,-2.3,178),('pu4a',-9.2,-2.8,178),('wo4a',1.6,-3.6,10),('wo4b',-9.4,2.4,0)): q=np.array([x,-f])+go*u+sd*v; W.append(Who(nm,q[0],q[1],aim4(i)+tn,0,int(r.integers(0,48)),r.uniform(.97,1.05)))
    return W
