"""Scene 9 as the owner wants it (1 January 2027): only the run, cut back and forth between the two sides; nobody meets, nobody touches. Place, light, clothes, figures: as scene9m.py.
    shot A1, pictures 860..886: our line comes through the gap at the low camera, which draws back before them
    shot B1, pictures 887..911: the blue line comes, seen from the other side
    shot A2, pictures 912..935: ours again, the run goes on; camera nearer and lower
    shot B2, pictures 936..959: the blue line again, nearer and lower
Ours always run to the right, the blue ones to the left. (An older third shot with the clash of two shields is still in this file, switched off: lines C, clash(), blow().)
    python scene9r.py report | grey <folder> [first last step]
    python scene9r.py bake                                   (only after a change; needs the recordings)
    python scene9r.py cast [name ...]                        own empty HERO_TMP
    python scene9r.py first last width samples folder [step]
Every man runs an unbroken chain of recorded runs (CMU), joined where the two poses are most alike; he is not led, so his steps fit the ground."""
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import scene9m as M, scene9 as S, math, numpy as np
from scene9 import *
import mocap
from mathutils import Matrix
from mocap import Fighter
FILE=os.path.join(HERE,'scene9r_men.npz'); SHOTS=((860,886),(887,911),(912,935),(936,959)); SLOW=1.; HIT=99999; F0,F1,G0=846,961,870; T_=lambda f: f/24
#      recordings one after the other, speed, seconds he begins later
RUN=dict(rider9=(['16_46+','09_06+','16_45+m','09_01+','16_46+m','09_11+'],1.18,.395),A1=(['09_11+','16_45+','09_04+m','16_46+','09_01+m'],1.17,.31),A2=(['16_45+m','09_10+','16_46+','09_06+m','16_45+'],1.11,.17),A3=(['09_04+','16_46+m','09_01+','09_11+m','16_45+'],1.10,.42),
 E1=(['16_45+','09_04+','16_46+m','09_11+'],1.24,.225),E2=(['09_01+m','16_46+','09_06+','16_45+m'],1.13,.07),E3=(['16_46+','09_11+m','16_45+','09_10+'],1.05,.36),E4=(['09_06+m','16_45+m','09_04+','16_46+'],1.16,.13),E5=(['16_45+','09_01+','16_46+m','09_06+'],1.09,.28),
 A4=(['09_10+m','16_45+','09_06+','16_46+m','09_04+'],1.08,.24))
FRONT=('A1','E2')      # they carry a levelled spear, all others a sword
people.MEN['A4']=people.m('gunner',shape=people.face('youth',{'nose/nose-hump-incr':.8,'head/head-square':.5},age=.42,weight=.52),hair=dict(grey=.05,beard=people.B(16000,.030,.015)),coat_col=(.36,.060,.040),pattern=('stripes',dict(col=(.56,.40,.22),col2=(.20,.03,.02))),turban_col=(.43,.25,.06),sash_col=(.46,.40,.28),trim_col=(.50,.36,.12),skin=dict(dark=.8),skirt=dict(hem=.57,seed=61,flutes=25))
import copy
def who(n):
    """the men as they look in this scene: the rider with a short full beard, his coat slimmer and in small folds; woven patterns for the blue line"""
    d=copy.deepcopy(people.MEN[n])
    if n=='rider9': d['hair'].update(beard=dict(n=24000,chin=.030,side=.019,cheekline=.006,curl=.5),moustache=dict(n=4300,len=.031,up=.30,twist=.45),brows=dict(n=1700)); d['coat']=dict(crumple=1.05,torso=.016,sleeve=.0165,bag=.20,full=.14,long=(.14,.65)); d['pattern']=('dots',dict(col=(.52,.40,.24),period=.017,r=.0013))
    if n=='E1': d['coat'].update(crumple=.75,torso=.015,sleeve=.015,bag=.15,full=.10); d['pattern']=('dots',dict(col=(.30,.35,.43),period=.021,r=.0021)); d['sash_col']=(.085,.090,.105)
    d['hair']['moustache'].update(up=.05,twist=.10)      # ends that point up read as a smile
    return d
ME=5.0      # where the lines meet in shot B, along U (ours have the gap behind them)
# who is where at the last picture of each shot (along U, along V); lag and another coat for a man who appears a second time
RED,OCH,PAL,BLU,GRY=(.33,.05,.03),(.42,.24,.07),(.55,.48,.38),(.05,.09,.20),(.10,.12,.15)
A=[('rider9',.05,-.35,6/24,None),('A1',-.25,1.45,11/24,None),('A2',.10,-1.08,11/24,None),('A3',-.20,.55,6/24,None),('A4',-.05,-1.78,1/24,None),('A3',-.15,2.35,2/24,OCH),('A4',-.95,1.00,10/24,PAL),('A2',-1.05,-.80,2/24,PAL),('A1',-1.15,-2.65,1/24,OCH)]
B=[('E1',7.2,.16,2/24,None),('E5',7.45,-1.45,1/24,None),('E2',7.5,.98,5/24,None),('E3',7.35,-.55,9/24,None),('E4',7.25,1.62,1/24,None),('E3',7.4,-2.35,5/24,BLU),('E4',8.25,.80,6/24,GRY),('E5',8.35,-.95,5/24,GRY),('E2',8.45,2.65,1/24,BLU)]
# shot C: the leaders are foremost and nearest to the camera; everybody else is behind his leader and deeper in the picture
C=[('rider9',ME-1.075,0.,0.,None),('A1',ME-2.60,.95,0.,None),('A2',ME-2.35,1.6,0.,None),('A3',ME-1.95,3.3,0.,None),('A4',ME-2.9,2.5,0.,None),('A4',ME-1.65,4.7,9/24,OCH),('A3',ME-3.7,1.3,11/24,PAL),
   ('E1',ME+1.075,0.,0.,None),('E5',ME+2.35,1.9,0.,None),('E2',ME+2.65,1.0,0.,None),('E3',ME+1.90,3.5,0.,None),('E4',ME+3.0,2.7,0.,None),('E4',ME+1.90,4.9,10/24,BLU),('E3',ME+3.75,1.4,6/24,GRY)]
# the same men one cut later: closer together, closer to the camera
A2=[(n,a+4.6,b*.83,l,c) for n,a,b,l,c in A]; B2=[(n,a-1.6,b*.78,l,c) for n,a,b,l,c in B]
# small moves (along, aside), found by search for every shot: no body and no weapon nearer than about 10 cm to another man
ROOM=[[[0.2,0.0],[0.3,-0.2],[0.2,0.1],[-0.2,0.1],[-0.3,0.0],[-0.2,0.0],[-0.2,-0.1],[-0.3,0.4],[0.0,0.0]],[[0.0,0.0],[0.1,0.0],[-0.2,0.1],[0.1,0.1],[-0.3,0.0],[-0.1,0.0],[0.3,-0.1],[0.0,0.0],[0.3,-0.1]],[[-0.2,0.0],[0.3,0.0],[0.1,0.1],[0.3,-0.2],[-0.1,0.0],[-0.3,0.0],[-0.2,0.0],[-0.6,0.0],[0.0,0.0]],[[-0.3,0.0],[-0.2,0.2],[0.3,0.3],[0.2,0.3],[-0.1,-0.3],[-0.2,0.0],[0.4,0.0],[0.2,-0.2],[-0.2,-0.1]]]
LINES=tuple([(n,round(a+m[0],3),round(b+m[1],3),l,c) for (n,a,b,l,c),m in zip(X,R)] for X,R in zip((A,B,A2,B2),ROOM)); TC=T_(958)      # second of the run in which the shields meet
def chain(t,end,names,sp,late):
    """recordings one after the other; each leaves and enters where feet, knees and their speed are most alike"""
    def feat(n):
        K=mocap.take(n); un=-K.yaw; a=np.stack([mocap.rot2z(un,K.ank[:,i]-K.hip) for i in (0,1)],1); X=np.concatenate([a.reshape(len(a),-1),.6*K.knee.reshape(len(a),-1),.25*K.wr.reshape(len(a),-1)],1); X=mocap.smooth(X,2,axis=0); return X,np.gradient(X,1/120,axis=0)*.07
    o=[]; x=.06+late; i=0; n=names[0]
    while t<end:
        o.append((t,n,x,sp,False,.13)); m=names[(i+1)%len(names)]; X,V=feat(n); Y,W=feat(m); a0=max(int(x*120)+50,len(X)-62); a=np.arange(a0,len(X)-14,2); b=np.arange(8,62,2); d=((X[a][:,None]-Y[b][None])**2).sum(2)+((V[a][:,None]-W[b][None])**2).sum(2); j=np.unravel_index(d.argmin(),d.shape); lead=.065*sp      # the mixing is centred on the best moment
        t=t+(a[j[0]]/120-lead-x)/sp; x=b[j[1]]/120-lead; x=max(x,.0); n=m; i+=1
    return o
LEAN=dict(rider9=24,A1=26,A2=21,A3=28,A4=25,E1=18,E2=22,E3=17,E4=21,E5=24)      # degrees the trunk is bent forward beyond the recording, each man another
LOW=dict(rider9=.10,A1=.12,A2=.08,A3=.13,A4=.10,E1=.09,E2=.12,E3=.11,E4=.08,E5=.13)      # how much lower the hips are
# every weapon arm another: fist seen from the breast, way of the blade, where the search for elbow and fist begins
POSE=dict(rider9=((-0.5,0.04,1.84),(0.29,-0.78,1),(108.0,-128.0)),A3=((-0.51,-0.27,1.42),(0.19,0.1,1),(78.0,-37.0)),A4=((-0.36,-0.08,1.52),(0.15,1.44,1),(61.0,-21.0)),A2=((-.38,-.13,.95),(.45,-5.2,1),(40.,-24.)),
    E1=((-.30,-.33,1.39),(.05,0.,1),(82.,-16.)),E3=((-0.48,0.06,1.89),(0.28,-0.79,1),(103.0,-137.0)),E4=((-0.41,-0.08,1.46),(0.26,0.82,1),(64.0,-35.0)),E5=((-0.39,-0.29,1.31),(0.13,-0.4,1),(86.0,-38.0)),
    A1=((-.25,-.06,1.00),(-.34,-1,.07),(-39.,20.)),E2=((-.25,-.06,.96),(.30,-1,.07),(-39.,20.)))
SHZ=dict(rider9=1.16,A1=1.06,A2=1.24,A3=1.02,A4=1.18,E1=1.10,E2=1.20,E3=1.04,E4=1.24,E5=1.08)      # the shields before the breast, each at another height
WINDOW=tuple(float(x) for x in os.environ['WINDOW'].split(',')) if os.environ.get('WINDOW') else None      # only these pictures (for stills)
def men_():
    if _R: return _R
    if os.path.exists(FILE) and not os.environ.get('LIVE'): 
        z=np.load(FILE); lk=look_()
        for n in RUN: _R[n]=mocap.Baked(n,{**{k:z[k] for k in z.files if k.startswith(n+'_')},'t0':z[n+'_t0']}); _R[n].look,_R[n].mimic=lk[n]
        return _R
    c0,c1=T_(941),T_(953)      # shot C shows these men at half speed from 941 on
    for n,(names,sp,late) in RUN.items():
        mine=n[0]!='E'; t0=T_(F0 if mine else G0)-.25; t1=T_(F1)+.25; p=chain(t0,t1,names,sp,late*.8); sw=n not in FRONT; h=ON if mine else OFF; k=(sum(map(ord,n))%7)/7
        kw=dict(shield=[(t0,.13+.03*k,-.37,1.17+.05*k),(c0,.13,-.38,1.20+.04*k),(c1,.07,-.43,1.27),(t1,.07,-.43,1.28)],turn=[(t0,.25+.15*k,-1,.06),(c0,.2,-1,.07),(c1,.02,-1,.10),(t1,.02,-1,.10)],free=(.40,.45),t0=t0,t1=t1,look=None,gaze=.85,tilt=[(t0,LEAN[n])],lower=[(t0,LOW[n])])
        H_,W_,_=POSE[n]; kw.update(sword=sw,hand=[(t0,*H_)],wood=[(t0,*W_)],shield=[(t0,.12,-.38,SHZ[n])],turn=[(t0,.12,-1,.06)],free=(.15,.05))      # the arms do not follow the recording
        q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h)],**kw); d=q.walk.path(T_(F1))-q.walk.path(T_(F0 if mine else G0)); w=U if mine else -U; off=math.degrees(math.atan2(d[0]*w[1]-d[1]*w[0],d@w)); q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h+off)],**kw); q.keyed=sw; _R[n]=q
    for n,(lk,fc) in look_().items(): _R[n].look,_R[n].mimic=lk,fc
    for q in _R.values(): q.natural=True
    _R['E1'].seedL=(94.,20.); _R['A2'].seedL=(82.,20.)
    for n,q in _R.items(): q.seed=[(0.,*POSE[n][2])]; q.window=WINDOW; q.seedL=(82.,20.)
    return _R
_R={}; _K={}
def blow(s,w):
    """the leader's shield is led to the place of the blow; there it stops dead, the body comes on a hand's breadth, shoulders and head forward"""
    s.warp=lambda t: t if t<TC else TC+(t-TC)*.24
    h=np.r_[s.walk.path(TC),0]; mine=w is U; left=V if mine else -V; spot=h+np.r_[w*(.505 if mine else .475)+left*(.07 if mine else .16),0]+[0,0,1.19 if mine else 1.16]; nz=np.r_[w*1.+V*(.10 if mine else .04),.06 if mine else .24]; nz/=np.linalg.norm(nz)
    def meet(t,c,n):
        k=ease((t-TC+.20)/.20); at_=spot if t>=TC else spot+np.r_[s.walk.path(t),0]-h; m=n*(1-k)+nz*k; return c*(1-k)+at_*k,m/np.linalg.norm(m)
    s.meet=meet; f=s.ti; s.ti=lambda t: f(t)+(4. if mine else -6.)*ease((t-TC+.55)/.5)+5.*ease((t-TC)/.075); Y=[]
    def held(t):      # from the blow on the shield does not turn any more
        if t<TC-1e-6: return None
        if not Y: Y.append(None); Y[0]=s.guard(TC)[3][:3,1].copy()
        return Y[0]
    s.held=held
def shapes():
    """points of the two leaders' shields (scene9.props), once from Blender, then from a small file"""
    z=np.load(os.path.join(HERE,'scene9r_shields.npz')); return z['rider9'],z['E1']
def clash():
    """places of the two leaders in shot C: their shields, as they really are, touch at picture 957 and nowhere go through each other"""
    if _K: return _K
    L=men_(); M1,M2=L['rider9'].shield_at(TC),L['E1'].shield_at(TC); P1,P2=shapes(); u=np.r_[U,0]; v=np.r_[V,0]; X1=P1@M1[:3,:3].T; X2=P2@M2[:3,:3].T; d=np.r_[V*(-.07)-V*.07,M2[2,3]-M1[2,3]]; X2=X2+d      # the middle of theirs is a little aside and higher
    g=.008; H1,H2={},{}
    for X,H,sg in ((X1,H1,1),(X2,H2,-1)):
        for a,b,x,p in zip(np.round(X@v/g).astype(int),np.round(X[:,2]/g).astype(int),X@u*sg,X):
            if (a,b) not in H or x>H[a,b][0]: H[a,b]=(x,p)
    D,k=max((H1[k][0]+H2[k][0],k) for k in H1 if k in H2); D+=.003; c1=np.r_[U*(ME-D/2)+V*.07,M1[2,3]]; c2=c1+u*D+d; _K['rider9']=(c1-M1[:3,3])[:2]; _K['E1']=(c2-M2[:3,3])[:2]; _K['spot']=c1+H1[k][1]; _K['D']=D; return _K
def shot(t): return sum(t>(b+.5)/24 for a,b in SHOTS[:-1])
def run(t):
    """film second -> second of the run"""
    return t
def place(n,a,b,lag,s):
    """the constant shift that brings this man to his place in this shot"""
    return U*a+V*b-men_()[n].walk.path(run(T_(SHOTS[s][1]))-lag)
def at(n,a,b,lag,t): return men_()[n].walk.path(run(t)-lag)+place(n,a,b,lag,shot(t))
def look_():
    """ours look at the enemy's line, they at ours; in shot A the enemy is behind the camera. Seen from each man's own run (places are shifted afterwards)"""
    LEAD=(0,4*1.7)
    def ahead(n,w,side,z): return lambda t: (lambda p: np.r_[p+w*9.+V*side,.55])(_R[n].walk.path(t) if n in _R else np.zeros(2))
    grit_=lambda o,d,t: (lambda q: {x:d[x]*(1-q)+o.get(x,d[x])*q for x in d})(ease((t-T_(930))/.25))      # in shot C the leaders' teeth are shut
    def face(c,o): return lambda t: shout(c,o,t)
    def shout(c,o,t): w=int(round(c/1.7)); return dict(frown=2.5,slit=.34,nose=1.0,press=.45,down=1.0,teeth=0.,open=0.,blink=.9*math.exp(-((((t+c*.37)%1.9)-.9)/.045)**2))      # every third has his teeth set, the others shout; nobody smiles
    R={}
    for i,n in enumerate(RUN): mine=n[0]!='E'; R[n]=(ahead(n,U if mine else -U,(0,.3,-.3,-.6,0,-.3,-.5,.2,.4,.1)[i],1.55),face(i*1.7,1.))
    return R
def gap_():
    """how far the two leaders are from each other at the first picture of shot C and at the blow"""
    if 'gap' not in _K: clash(); _K['gap']=[float((at('E1',0,0,0.,T_(f))-at('rider9',0,0,0.,T_(f)))@U) for f in (924,HIT)]
    return _K['gap']
def camera(t):
    """A and B: low before the line, drawing back slower than it comes; C: low in the grass at the side, long lens, pushing in while the gap closes"""
    k=shot(t); f0,f1=SHOTS[k]; q=(t-T_(f0))/T_(f1-f0)
    w=1 if k%2==0 else -1; f=t*24; X=LINES[k][:6]; m=float(np.mean([at(*x[:4],t)@U for x in X])); d0,d1=((4.6,3.65),(4.7,3.90),(4.0,3.2),(4.0,2.75))[k]; d=d0+(d1-d0)*q
    sh=lambda p,s_: s_*(math.sin(f*.83+p)+.6*math.sin(f*1.57+p*2.3)+.35*math.sin(f*2.9+p*.7))      # carried by hand, going slowly back before the line
    return np.array([*(U*(m+w*d)+V*.05),.50])+[sh(1,.005),sh(2,.005),sh(3,.007)],np.array([*(U*m),.97+(.22*q if k==3 else 0.)])+[sh(4,.008),sh(5,.008),sh(6,.011)],27.
    x=t*24-924; y=max(0.,x-33); g0,g1=gap_(); G=g0+(g1-g0)*min(x,33)/33-.20*(1-math.exp(-y/1.2)); w=1.35+.95*G; l=70.+15.*min(1,max(0,x/35)); D=w*l/36      # as wide as the gap asks for
    lo=np.polyval(_LO,w); z=lo+w*9/32; j=(1-math.exp(-3.*y))*math.exp(-y/1.3)*.018*w; g=np.array([*(U*j*math.cos(5.2*y)),j*.9*math.sin(4.1*y+.6)*(y>0)])      # the blow goes through the camera, 1 to 2 in a hundred of the picture, and dies away
    return np.array([*(U*ME-V*D),.30])+g,np.array([*(U*ME),z])+g,l
_LO=np.polyfit([9.1,3.9,2.3],[-1.34,-.05,.62],2)      # lower edge of the picture where the leaders are: feet to be seen until 950, then from the knee up
def report():
    L=men_()
    for n,s in L.items():
        a=T_(F0 if n[0]!='E' else G0); b=T_(F1); w=[]; v=np.linalg.norm(s.walk.path(b)-s.walk.path(a))/(b-a); I=s.rig.i
        P=[s.motion(t) for t in np.arange(a,b,1/48)]
        for S_ in 'LR': c=s.rig.H[I['toe3-1.'+S_]]*[1,1,0]+[0,0,.012]; z0=.012; X=np.array([np.array(p.at('foot.'+S_,c)) for p in P]); i='LR'.index(S_); dn=[s.sc.down[s.x(t)[0],i] and s.sc.down[max(0,s.x(t)[0]-3),i] and s.sc.down[min(len(s.sc.T)-1,s.x(t)[0]+4),i] for t in np.arange(a,b,1/48)]; d=np.linalg.norm(np.diff(X[:,:2],axis=0),axis=1); m=np.array(dn[1:])&np.array(dn[:-1]); w.append(1000*float((d*m).max())); big=[(round(float(a+(j+1)/48)*24),int(1000*d[j])) for j in np.flatnonzero((d*m)>.012)]; print('   slips',n,S_,big) if big else None; w.append(1000*float(X[:,2].min()-z0))
        K=np.array([[np.array(p.head(k)) for k in ('lowerleg01.L','lowerleg01.R','lowerarm01.L','lowerarm01.R','head')] for p in P])[::2]; J=np.linalg.norm(K[2:]-2*K[1:-1]+K[:-2],axis=2).max(0)*100
        s.miss.clear(); s._c.clear(); [s._arms(t) for t in np.arange(a,b,.1)]
        print(n,'%.1f m/s'%v,'standing foot moves mm L %.1f R %.1f'%(w[0],w[2]),'sole lowest mm %.0f %.0f'%(w[1],w[3]),'jerk cm knees %d %d elbows %d %d head %d'%tuple(J),'hands beside mm %.1f'%(1000*np.max(s.miss)),'ends too early' if s.sc.over[20:-30].any() else '',[q[1] for q in s.sc.parts],flush=True)
    from scipy.spatial import cKDTree
    Q=shapes()
    for f in (924,940,950,955,956,957,957.5,958,959):
        W=[]
        for x,p in zip((C[0],C[7]),Q): m=L[x[0]].shield_at(run(T_(f))); W.append(p@m[:3,:3].T+m[:3,3]+np.r_[place(*x[:4],2),0])
        g=.008; H=[{},{}]
        for h,X,sg in zip(H,W,(1,-1)):
            for a_,b_,x_ in zip(np.round(X[:,:2]@V/g).astype(int),np.round(X[:,2]/g).astype(int),X[:,:2]@U*sg): h[a_,b_]=max(h.get((a_,b_),-99),x_)
        both=[H[0][k]+H[1][k] for k in H[0] if k in H[1]]; h=[L[x[0]].walk.path(run(T_(f)))+place(*x[:4],2) for x in (C[0],C[7])]; print('picture',f,'free way between the shields mm',round(-1000*max(both)) if both else '-','hips apart m',round(float((h[1]-h[0])@U),2))
    for s,X in enumerate(LINES):
        T=np.arange(SHOTS[s][0],SHOTS[s][1]+1,2)/24; best=(9,); W=(9,)
        for t in T:
            Y=[]
            for n,a_,b_,lag,_ in X: q=L[n]; u=run(t)-lag; P=q.motion(u); Y.append(q.rig.skin(q.rig.v[:13380:9],P.G,P.t,q.rig.idx[:13380:9],q.rig.w[:13380:9])+np.r_[place(n,a_,b_,lag,s),0])
            K=[cKDTree(y) for y in Y]
            for i,(n,a_,b_,lag,_) in enumerate(X):
                w=L[n].spear(run(t)-lag); p=w[:3,3]+np.r_[place(n,a_,b_,lag,s),0]+w[:3,2]*np.linspace(.1 if L[n].sword else -1.05,.79 if L[n].sword else 1.66,40)[:,None]
                for j in range(len(X)):
                    if j!=i: W=min(W,(round(float(K[j].query(p)[0].min()),2),'weapon of',n,i,'to',X[j][0],j,round(t*24)))
                    if j<i: best=min(best,(round(float(K[j].query(Y[i])[0].min()),2),n,i,X[j][0],j,round(t*24)))
        print('shot','ABC'[s],'nearest bodies m',best,'| nearest weapon',W)
def near():
    """shot C, 950..959 in half pictures: every weapon against every body of the other side and of his own"""
    from scipy.spatial import cKDTree
    L=men_()
    for f in np.arange(950,959.1,.5):
        t=f/24; K=[]; W=[]
        for n,a,b,lag,_ in C:
            q=L[n]; u=run(t)-lag; o=np.r_[place(n,a,b,lag,2),0]; P=q.motion(u); K.append(cKDTree(q.rig.skin(q.rig.v[:13380:2],P.G,P.t,q.rig.idx[:13380:2],q.rig.w[:13380:2])+o)); w=q.spear(u); W.append(w[:3,3]+o+w[:3,2]*np.linspace(.1 if q.sword else -1.05,.79 if q.sword else 1.66,120)[:,None])
        e=lambda same: min((round(float(K[j].query(W[i])[0].min()),2),C[i][0],i,C[j][0],j) for i in range(len(C)) for j in range(len(C)) if i!=j and ((C[i][0][0]=='E')==(C[j][0][0]=='E'))==same)
        print('picture',f,'weapon to a man of the other side m',e(False),'| to one of his own',e(True),flush=True)
def grey(d,first=860,last=959,step=1):
    import clay; common.reset(); L=men_(); os.makedirs(d,exist_ok=True); O=[]; col=dict(rider9=(.72,.70,.64),A1=(.45,.08,.05),A2=(.5,.3,.09),A3=(.6,.5,.36)); cyl=lambda r,h,n=24:(bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=n),bpy.context.object)[1]; paint=lambda o,c:(o.data.materials.append(common.plain('p',c)),o)[1]
    for s,X in enumerate(LINES):
        for n,a,b,lag,dye in X:
            q=L[n]; me=bpy.data.meshes.new(n); me.from_pydata(q.rig.v[:13380].tolist(),[],clay.faces()); me.shade_smooth(); me.materials.append(common.plain(n,(.42,.26,.17))); o=common.link(bpy.data.objects.new(n,me)); c=col.get(n,(.10,.16,.34)); bpy.ops.mesh.primitive_cone_add(radius1=.34,radius2=.155,depth=.46,vertices=28,end_fill_type='NOTHING'); k=paint(bpy.context.object,c); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=20,ring_count=10); tu=paint(bpy.context.object,(.70,.42,.04) if n=='rider9' else (.45,.05,.03) if n[0]=='A' else (.45,.47,.5)); bpy.ops.mesh.primitive_cylinder_add(radius=1,depth=1,vertices=24); to=paint(bpy.context.object,c); O.append((s,n,lag,np.r_[place(n,a,b,lag,s),0],o,paint(cyl(.285,.05),(.08,.04,.03)),paint(cyl(.013,1,10),(.7,.7,.7) if q.sword else (.3,.16,.07)),k,tu,to))
    import bmesh; p=shapes()[0]; p=p[p[:,2]>-.02][::3]; bm=bmesh.new(); [bm.verts.new(x) for x in p]; bmesh.ops.convex_hull(bm,input=bm.verts); dome=bpy.data.meshes.new('dome'); bm.to_mesh(dome); bm.free(); dome.materials.append(common.plain('dome',(.10,.05,.035)))      # the shields as they bulge, not flat
    for x in O: x[5].data=dome
    bpy.ops.mesh.primitive_plane_add(size=120); paint(bpy.context.object,(.20,.27,.10)); M_=S.wallmat()
    for u0,u1 in ((-8.6,-2.5),(2.95,30)): bpy.ops.mesh.primitive_cube_add(size=1); w=paint(bpy.context.object,(.45,.35,.22)); K=np.eye(4); K[0,0],K[1,1],K[2,2]=u1-u0,1.1,8.6; K[:3,3]=((u0+u1)/2,.55,4.3); w.matrix_world=Matrix((M_@K).tolist())
    common.testlight()
    for f in range(first,last+1,step):
        t=f/24; s=shot(t)
        for (s_,n,lag,off,o,sh,we,k,tu,to) in O:
            for x in (o,sh,we,k,tu,to): x.hide_render=s_!=s
            if s_!=s: continue
            q=L[n]; u=run(t)-lag; P=q.motion(u); r=q.rig; o.data.vertices.foreach_set('co',(r.skin(r.v[:13380],P.G,P.t,r.idx[:13380],r.w[:13380])+off).astype('f').ravel()); o.data.update(); E=np.eye(4); E[:3,3]=off; sh.matrix_world=Matrix((E@q.shield_at(u)).tolist()); hi,lo=(.80,-.06) if q.sword else (1.67,-1.08); K=np.eye(4); K[2,2]=hi-lo; K[2,3]=(hi+lo)/2; we.matrix_world=Matrix((E@q.spear(u)@K).tolist())
            bone=lambda b,p,Sc=(1,1,1): (lambda R: [R.__setitem__((slice(0,3),slice(0,3)),move.qmat(P.G[r.i[b]])@np.diag(Sc)),R.__setitem__((slice(0,3),3),move.qmat(P.G[r.i[b]])@np.array(p)+P.t[r.i[b]]+off),R][-1])(np.eye(4)); H=r.H; z=H[0][2]; k.matrix_world=Matrix(bone('root',(0,0,z-.16)).tolist()); tu.matrix_world=Matrix(bone('head',r.eye*[0,0,1]+[0,-.035,.10],(.125,.145,.095)).tolist()); to.matrix_world=Matrix(bone('spine03',(0,.005,z+.27),(.185,.135,.50)).tolist())
        a,b,l=camera(t); common.shot('g.png',tuple(a),tuple(b),l,(640,360),spp=5); os.replace(common.TMP+'g.png',os.path.join(d,'%04d.png'%(f+1000)))
def merge(names):
    """these men anew into the file, the others stay"""
    z=dict(np.load(FILE))
    for n in names: f=FILE+'.%s.npz'%n; q=np.load(f); z.update({k:q[k] for k in q.files if k!='t0'}); z[n+'_t0']=q['t0']; q.close(); os.remove(f)
    np.savez_compressed(FILE,**z); print('written',FILE)
def bake(names=()):
    """key frames of our own men; ours from picture 846 on, theirs from 880. Three men at a time in processes of their own (their arms are searched for: one to two minutes a man)"""
    if names:
        for n in names: mocap.bake(FILE+'.%s.npz'%n,{n:men_()[n]},T_(F0 if n[0]!='E' else G0),T_(F1))
        return
    import subprocess; N=list(RUN); q=[subprocess.Popen([sys.executable,os.path.abspath(__file__),'bake',*N[i::4]]) for i in range(4)]
    if any([p.wait() for p in q]): raise SystemExit('bake failed')
    z={}
    for n in N: f=FILE+'.%s.npz'%n; q=np.load(f); z.update({k:q[k] for k in q.files if k!='t0'}); z[n+'_t0']=q['t0']; q.close(); os.remove(f)
    np.savez_compressed(FILE,**z); print('written',FILE,os.path.getsize(FILE)//1024,'kB')
def draw(todo,w,spp,d):
    """the pictures of ONE shot: only its men are built"""
    import actor, shoot, dress9, time; M.SHUTTER=.20; actor.LONG=(*actor.LONG,*('r_'+n for n in RUN)); k=shot(T_(todo[0])); X=LINES[k]; t0=time.time(); common.reset(); os.makedirs(d,exist_ok=True); blur=os.environ.get('BLUR','1')!='0'
    path=[camera(T_(f))[0][:2] for f in range(SHOTS[k][0],SHOTS[k][1]+1,3)]; ahead=[camera(T_(f)) for f in range(SHOTS[k][0],SHOTS[k][1]+1,5)]
    dress9.CLEAR[:]=[(*p,.45) for p in path]+[(*(a+(b-a)/np.linalg.norm(b-a)*g)[:2],.16+.05*g) for a,b,l in ahead for g in (.8,1.4)]
    if k==9: dress9.EXTRA[:]=[(i,a,b,z,-d) for i,a,b,z,d in ((1,-1.5,16.5,.95,2.4),(0,1.6,15.2,.80,3.0),(1,4.4,15.,.85,2.3),(3,7.2,15.6,.72,3.4),(1,10.,16.2,.95,2.4),(0,13.,17.,.85,3.1))]      # a wall of leaves behind the blow: crowns that begin at the ground, no trunks
    if k%2==1: dress9.EXTRA[:]=[(1,27.,-3.5,1.1),(0,31.,5.5,1.15),(3,36.,-11.,1.2),(4,39.,12.,1.25),(2,24.5,10.5,1.),(5,44.,1.,1.3),(1,48.,-20.,1.4),(0,50.,20.,1.4)]
    def calm(P): a,b=P@U,P@V; o=np.maximum(np.maximum(np.abs(b-.9)-2.9,0),np.maximum(a-17,0)); return np.clip(o/1.6,0,1)
    S.calm=calm      # the place is built without the men of the fight
    class Nothing:
        def __init__(s,*a,**k): pass
        def put(s,*a): pass
    class Any(dict):
        def items(s): return []
        def values(s): return []
        def __iter__(s): return iter(())
        def __missing__(s,n): return men_()['rider9' if n[0]!='E' else 'E1']
    S.men_=lambda: Any(); S.Grit=Nothing; B0,C0=S.BEHIND,S.COMING; S.BEHIND,S.COMING=[],[]; S.COL.clear(); 
    B_=S.BEAR,S.SUN
    if k%2==1: S.BEAR=(S.BEAR[0]+180.,13.); S.SUN=np.array([math.cos(math.radians(S.BEAR[0]))*math.cos(math.radians(S.BEAR[1])),math.sin(math.radians(S.BEAR[0]))*math.cos(math.radians(S.BEAR[1])),math.sin(math.radians(S.BEAR[1]))])      # the low sun stands behind those who come
    S.CFG=dict(S.CFG,dist=26,warm=(.92,.70,.44),cool=(.40,.385,.37)); M._build(1.); mood(k,S.SUN)
    ups=[]; men=[]; L=men_();
    for i,(n,a,b,lag,dye) in enumerate(X):
        s=L[n]; people.MEN['r_'+n]=who(n); off=np.r_[place(n,a,b,lag,k),0]; c=bpy.data.collections.new('man%d'%i); bpy.context.scene.collection.children.link(c); far=0 if i==0 else 1 if i<6 else 2
        A_=actor.Actor('r_'+n,s.mimic,(lambda t,s=s,off=off: s.look(t)+off),far=far,col=c); A_.shift=off; men.append(A_); O,Wp=S.props(Still(s,run(T_((873,899,923,947)[k]))-lag),None); [(c.objects.link(o),bpy.context.scene.collection.objects.unlink(o)) for o in O+Wp]; E=np.eye(4); E[:3,3]=off; near=[(o,np.array(o.matrix_basis)) for o in O]; ww=[(o,np.array(o.matrix_basis)) for o in Wp]
        if n=='rider9': M.blade()
        reshape(A_.V0,n)
        if n in WEAVE: weave(A_,n)
        calmer(A_,.7,True)
        if dye: redye(A_,dye)
        def up(t,bl,A_=A_,s=s,lag=lag,E=E,near=near,ww=ww):
            u=run(t)-lag; h=.25/24*(SLOW if k==9 else 1.); A_.put(u,bl*(SLOW if k==9 else 1.))
            for L_,g in ((near,s.shield_at),(ww,s.spear)):
                for o,m in L_: shoot.key(o,*[E@g(u+q)@m for q in (-h,0,h)],bl)
        ups.append(up)
    for A_ in men:      # men at the back: a third of the hairs, the leaders keep theirs, each a little thicker (beards take much memory)
        if k==9:
            nh,th=(1,1.) if A_ in (men[0],men[7]) else (3,1.65)
            for o in A_.o.values():
                try: me=o.data if o.type=='CURVES' else None
                except ReferenceError: continue
                if me is None or len(me.curves)<60 or nh==1:
                    if me is not None and nh==1 and o.name.startswith(('beard','nape','stub','moust','brow')): w_=me.attributes['radius'].data; q=np.zeros(len(w_),'f'); w_.foreach_get('value',q); w_.foreach_set('value',q*1.55)
                    continue      # (an empty list would take all hairs away)
                me.remove_curves(indices=[i for i in range(len(me.curves)) if i%nh]); w_=me.attributes['radius'].data; q=np.zeros(len(w_),'f'); w_.foreach_get('value',q); w_.foreach_set('value',q*th)
            for o in A_.o.values():      # down and single sewing threads: not to be seen from here
                try: o.hide_render=o.hide_render or o.name.startswith(('down','cs_','ss_','hs','fs'))
                except ReferenceError: pass
    for A_ in men:
        for o in A_.o.values():
            try: ms=list(o.modifiers)
            except ReferenceError: continue
            for m in ms:
                if m.type=='SUBSURF' and not (A_ is men[0] or (k==9 and A_ is men[7])): m.render_levels=0
    if k==9:      # the blow: sparks, a few chips of brass from the bosses, a little dust; they fly from the very place where the shields touch
        spot=clash()['spot']; w0=_K['rider9']; spot=np.r_[spot[:3]]; sun=S.SUN; G1=M.HITS([(T_(HIT),spot,230),(T_(HIT)+.006,spot+[0,0,.05],110)],sun,S.CFG,True); G1.s[:]*=1.9; G1.v[:]*=1.25; G2=M.HITS([(T_(HIT),spot,46)],sun,S.CFG); G2.s[:]=np.random.default_rng(3).uniform(.0020,.0052,len(G2.s)); N=skin_NT('brasschips'); G2.ob.data.materials.clear(); G2.ob.data.materials.append(N); G3=M.HITS([(T_(HIT),spot,500)],sun,S.CFG); G3.s[:]=np.minimum(G3.s,.0012); ups+=[lambda t,bl,g=g: g.put(t,bl) for g in (G1,G2,G3)]
    for im in bpy.data.images:      # the skin pictures lie in this checkout, wherever that is
        q=os.path.join(os.environ['MH_SKIN'],os.path.basename(im.filepath.replace('\\','/')))
        if im.filepath and os.path.exists(q) and os.path.abspath(bpy.path.abspath(im.filepath))!=os.path.abspath(q): im.filepath=q; im.reload()
    import seat; seats={a:seat.Seat(a) for a in men}; ups=[(lambda t,bl,u=u,q=q,lag=x[3]: (u(t,bl),q.put(run(t)-lag,bl))) for u,q,x in zip(ups,seats.values(),X)]+ups[len(men):]
    import teethlight; teeth=[]; lag_of={id(a):x[3] for a,x in zip(men,X)}; ups+=[(lambda t,bl,q=q: q.put(run(t)-lag_of[id(q.A)],bl)) for q in teeth]; FP=float(os.environ.get('FILL',42)); fills=[teethlight.Fill([men[0]] if k==9 else men,FP)]+([teethlight.Fill([men[7]],FP)] if k==9 else [])
    if k==9: unseen(ahead)
    for m in bpy.data.materials:      # low sun: less light goes through ears and noses
        if m.node_tree and any(m.name.startswith(q) for q in ('skin','face')):
            for q in m.node_tree.nodes:
                if q.type=='BSDF_PRINCIPLED': q.inputs['Subsurface Scale'].default_value*=.34
    import sleeves; slv={a:sleeves.of(a) for a in men}
    crowd(k,len(X)); smoke(k)
    nc=bpy.data.collections.new('noskin'); [nc.objects.link(o) for o in bpy.data.objects if o.type in('MESH','CURVES') and not o.name.startswith(teethlight.SHOW[:-2])]; RIM[-1].light_linking.receiver_collection=nc      # the bright edge lies on cloth, steel and turbans, not on cheeks
    c0=actor.Actor.cloth
    for a in men: a._full={o_[1]:M.full(a,*o_) for o_ in a.cl if o_[0].name.split('.')[0]=='fin_trousers'}
    def dressed(s,j,i,q):
        Y=c0(s,j,i,q)
        if s in slv and j in slv[s].p: g=move.mixed((s.z['root'][i],s.z['q'][i]),(s.z['root'][i+1],s.z['q'][i+1]),q); Y=slv[s](j,Y,*s.rig.matrices(g[0]+s.shift,g[1])).astype('f')
        if k==9 and s in (men[0],men[7]) and NOW[0]>HIT-1 and not next(o_ for o_ in s.cl if o_[1]==j)[0].name.startswith('fin_trousers'):      # the men stop, their skirts and sashes swing on
            w_=np.r_[U if s is men[0] else -U,0]; r_=s.z['root'][min(i,len(s.z['root'])-1)]+s.shift; d_=(Y-r_)@w_; Y=Y+w_*(np.interp(NOW[0],[HIT-1,HIT,HIT+1,HIT+2],[0,.03,.105,.165])*np.clip((r_[2]+.04-Y[:,2])/.42,0,1)**1.3*np.clip(.45+d_*1.6,.3,1))[:,None]
        f=s.__dict__.get('_full',{}).get(j)
        if f is None: return Y
        g=move.mixed((s.z['root'][i],s.z['q'][i]),(s.z['root'][i+1],s.z['q'][i+1]),q); m_=s.rig.matrices(g[0]+s.shift,g[1]); return seats[s].tubes(f(np.asarray(Y,float),*m_),*m_).astype('f')
    def moving(a,t):      # how fast the sleeves go (for the blur): from the sleeves as they are drawn
        def at_(u,j): x=np.clip((u-a.t0)*24,0,a.n-1); i=min(int(x),a.n-2); return a.cloth(j,i,x-i)
        for o,j in a.cl:
            if j in slv[a].p: v_=o.data.attributes.get('velocity'); v_ and v_.data.foreach_set('vector',((at_(t+.25/24,j)-at_(t-.25/24,j))*2).astype('f').ravel())
    if blur: ups=[(lambda t,bl,u=u,a=a,lag=x[3]: (u(t,bl),moving(a,run(t)-lag))) for u,a,x in zip(ups,men,X)]+ups[len(men):]
    actor.Actor.cloth=dressed; bpy.ops.outliner.orphans_purge(do_recursive=True)
    sc=shoot.setup(w,spp,S.EXPO+.38,blur=blur); sc.cycles.debug_use_compact_bvh=True; sc.render.motion_blur_shutter=M.SHUTTER; shoot.eyes(); M.sharper(shoot); cam=common.camera((0,0,1),(0,1,1),50,fstop=5.6,focus=(0,1,1)); print('built',round(time.time()-t0),'s',flush=True)
    for f in todo:
        if sys.platform.startswith('linux'): import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0)
        t1=time.time(); t=T_(f); NOW[0]=f; o=os.path.join(d,'%04d.png'%(f+1000)); sc.frame_set(f); [u(t,1. if blur else 0.) for u in ups]; Ms=[]
        for h in (-.25,0,.25): h*=.25 if f>=HIT else 1.; p,q,l=camera(min(max(t+h/24,T_(SHOTS[k][0])),T_(SHOTS[k][1]))); common.look(cam,tuple(p),tuple(q)); bpy.context.view_layer.update(); Ms.append(np.array(Matrix.LocRotScale(cam.location,cam.rotation_euler,None)))
        shoot.key(cam,*Ms,blur); p,q,l=camera(t)
        for L_,i in zip(fills,(0,7)): L_.put(p,np.r_[at(*X[i][:4],t),1.55])
        cam.data.lens=l; v=(q-p)/np.linalg.norm(q-p); g=np.r_[at(*X[0][:4],t),1.45]; cam.data.dof.focus_distance=float((g-p)@v); cam.data.dof.aperture_fstop=4.; sc.cycles.seed=f+500; sc.render.filepath=os.path.abspath(o)+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(o+'.part.png',o); print('PICTURE',f,'seconds',round(time.time()-t1),flush=True)
def unseen(cams):
    """stones, pebbles and leaves that no picture of this shot sees are taken away (memory)"""
    import bmesh
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.name.split('.')[0] not in ('rubble','chunks','pebbles','vine') or o.data.users>1: continue
        me=o.data; X=np.zeros(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',X); Mw=np.array(o.matrix_world); X=X.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]; see=np.zeros(len(X),bool)
        for a,b,l in cams: w=(b-a)/np.linalg.norm(b-a); s_=np.cross(w,[0,0,1.]); s_/=np.linalg.norm(s_); u=np.cross(s_,w); d=X-a; z=d@w; see|=(z>.05)&(np.abs(d@s_)<z*18/l*1.12+.3)&(np.abs(d@u)<z*10.2/l*1.15+.3)
        if see.all(): continue
        bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v,q in zip(bm.verts,see) if not q],context='VERTS'); bm.to_mesh(me); bm.free(); print('unseen:',o.name,len(X),'->',len(me.vertices),flush=True)
FACES=dict(E1={'nose/nose-point-down':-.60,'nose/nose-point-up':.12,'nose/nose-scale-depth-decr':.16,'nose/nose-scale-vert-decr':.12,'nose/nose-hump-incr':-.10,'nose/nose-volume-incr':-.25},rider9={'mouth/mouth-angles-down':.70,'eyebrows/eyebrows-trans-down':.35})
def reshape(V,n):
    """last touches on two faces, without dressing the men again"""
    import mh
    for k,x in {'mouth/mouth-angles-down':.55,**FACES.get(n,{})}.items(): a,d=mh.target(k); g=a<len(V); V[a[g]]+=x*d[g]
    return V
RIM=[]
def mood(k,sun):
    """a heavy sky of smoke, grey above, gold where the sun stands behind it"""
    from skin import NT; w=bpy.data.worlds.new('smokesky'); bpy.context.scene.world=w; w.use_nodes=True; N=NT.__new__(NT); N.t=w.node_tree; N.n=N.t.nodes; N.n.clear(); P=N.add('ShaderNodeTexCoord').outputs[0]; z=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2]
    d=N.add('ShaderNodeVectorMath',{0:P,1:tuple(sun)},operation='DOT_PRODUCT').outputs[1]; n1=N.noise(N.scale(P,(1,1,2.6)),1.7,6,.62,.5); n2=N.noise(N.scale(P,(1,1,3.5)),4.6,5,.6,.4); c=N.mix(N.rng(z,-.02,.55),(.44,.385,.31),(.150,.148,.150)); c=N.mix(N.rng(N.math('ADD',N.math('MULTIPLY',n1,.7),N.math('MULTIPLY',n2,.3)),.34,.66,0,1),c,N.mix(1,c,(.56,.56,.58),'MULTIPLY')); c=N.mix(N.math('POWER',N.rng(d,.35,1.),2.2),c,(1.10,.74,.40))
    b=N.add('ShaderNodeBackground',{0:c,1:1.0}); o=N.add('ShaderNodeOutputWorld'); N.t.links.new(b.outputs[0],o.inputs[0])
    for l in bpy.data.lights:
        if l.type=='SUN': l.angle=math.radians(3.); l.energy*=1.3; l.color=(1.,.76,.48)
    b_=sun/np.linalg.norm(sun); w_=1 if k%2==0 else -1; m=float(np.mean([x[1] for x in LINES[k][:6]])); p=U*(m-w_*5.5); ar=common.light('AREA',1500,(1.,.78,.50),(*p,4.6),(*(U*m),1.2),5.); ar.visible_camera=False; RIM.append(ar)      # bright edges on shoulders, turbans and steel
def smoke(k):
    """gun smoke drifting between the rows: wide soft veils, one behind the other, thinner towards every edge"""
    from skin import NT; w=1 if k%2==0 else -1; m=float(np.mean([x[1] for x in LINES[k][:6]])); R=np.random.default_rng(40+k)
    for i,(far,dens,wide,high) in enumerate(((1.45,.16,11.,2.9),(2.55,.24,14.,3.6),(3.75,.30,18.,4.6),(5.8,.38,26.,6.5),(9.5,.42,38.,9.),(16.,.48,60.,13.),(27.,.52,95.,20.))):
        N=NT(bpy.data.materials.new('veil%d'%i)); uv=N.add('ShaderNodeTexCoord').outputs[2]; q=N.add('ShaderNodeSeparateXYZ',{0:uv}).outputs; P=N.add('ShaderNodeTexCoord').outputs[3]; o_=tuple(R.uniform(0,40,3)); Q=N.add('ShaderNodeVectorMath',{0:P,1:o_},operation='ADD').outputs[0]; n=N.math('ADD',N.math('MULTIPLY',N.noise(Q,.55,6,.60,.8),.65),N.math('MULTIPLY',N.noise(Q,1.9,5,.6,.5),.35)); ed=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(q[0],0,.22,0,1,True),N.rng(q[0],.78,1.,1,0,True)),N.math('MULTIPLY',N.rng(q[1],.0,.16,0,1,True),N.rng(q[1],.40,1.,1,0,True))); al=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(n,.36,.66,.10,1.,True),ed),dens*1.5)
        N.out(N.add('ShaderNodeMixShader',{0:N.math('MULTIPLY',al,1.,clamp=True),1:N.add('ShaderNodeBsdfTransparent'),2:N.add('ShaderNodeEmission',{0:(.56,.455,.33),1:.80})})); N.m.surface_render_method='BLENDED' if hasattr(N.m,'surface_render_method') else None if False else 'BLENDED'
        me=bpy.data.meshes.new('veil'); c=U*(m-w*far); a=V*wide/2; me.from_pydata([(*(c-a),0.),(*(c+a),0.),(*(c+a),high),(*(c-a),high)],[],[(0,1,2,3)]); u_=me.uv_layers.new(name='UVMap'); u_.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f')); me.materials.append(N.m); ob=common.link(bpy.data.objects.new('veil',me)); ob.visible_shadow=False; ob.visible_diffuse=False; ob.visible_glossy=False
def crowd(k,n):
    """the mass behind the front row: the men of this shot again, each standing for another one farther back (they cost no memory)"""
    w=1 if k%2==0 else -1; R=np.random.default_rng(7+k); src=LINES[k]; slots=[(far,b) for far,m,sp in ((2.0,6,.95),(3.1,7,1.0),(4.4,8,1.15)) for b in (np.arange(m)-(m-1)/2)*sp]
    for i,(far,b) in enumerate(slots):
        j=int((i*5+3)%n); a0,b0=src[j][1:3]; e=float(np.mean([x[1] for x in src[:6]])); p=U*(e-w*(far+R.uniform(-.35,.35)))+V*(b+R.uniform(-.28,.28)); d=p-(U*a0+V*b0); o=bpy.data.objects.new('more%d'%i,None); o.instance_type='COLLECTION'; o.instance_collection=bpy.data.collections['man%d'%j]; o.location=(*d,0.); common.link(o)
class Still:
    """the man as he stands at one moment of this shot: there the strap goes round his forearm"""
    def __init__(s,q,t): s.name,s.sword=q.name,q.sword; s.arms=lambda _: q.arms(t)
WEAVE=dict(E2=((.140,.153,.170),('stripes',dict(col=(.045,.060,.105),col2=(.30,.31,.33),period=.030)),(.022,.034,.070)),E4=((.085,.100,.128),('dots',dict(col=(.33,.35,.37),period=.026,r=.0028)),(.028,.040,.075)),E3=(None,None,(.045,.050,.065)),E5=(None,None,(.070,.072,.085)))
def weave(A_,n):
    """the blue line's coats get a woven pattern like ours, and a darker sash; only the colours, the cloth itself stays"""
    import fabric, wear; col,pat,sash=WEAVE[n]; new={}
    if col: m=fabric.cotton('coat_cloth',col,pattern=fabric.PATTERNS[pat[0]](**pat[1]),dust=.55,dye='dye_c'); wear.cloth(m,people.MEN['r_'+n]['skirt']['hem'],sum(map(ord,n))%17/3.); wear.torn(m,people.MEN['r_'+n]['skirt']['hem']); new['coat_cloth']=m
    new['sash_cloth']=fabric.cotton('sash_cloth',sash,pattern=fabric.border(col=(.24,.20,.13),hi=.14,edge=.016,wide=.016),dust=.30)
    for o in list(A_.o.values()):
        try: q=o.data.materials if o.type=='MESH' else []
        except ReferenceError: continue
        for i,m in enumerate(q):
            if m and m.name.split('.')[0] in new: q[i]=new[m.name.split('.')[0]]
def calmer(A_,k,folds=False):
    """cotton, not plaster: the small creases drawn on the cloth are much flatter, the folds are those of the cloth itself"""
    for m in {m.name:m for o,_ in A_.cl if o and o.type=='MESH' for m in o.data.materials if m}.values():
        if m.name.split('.')[0]=='coat_cloth' and not m.get('calm'):
            m['calm']=1
            for q in m.node_tree.nodes:
                if q.type=='BUMP' and not q.inputs['Distance'].is_linked and q.inputs['Distance'].default_value>.0012: q.inputs['Distance'].default_value*=k
            if folds:      # the cloth is drawn together at the arm pit: long folds run from there over breast, side and back
                import wear; N=wear._nt(m); J=lambda b: np.asarray(A_.rig.H[A_.rig.i[b]]); a=J('upperarm01.L'); P=N.attr('rest').outputs[1]; x=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; M_=N.math; dx=M_('SUBTRACT',M_('ABSOLUTE',x[0]),float(a[0])-.012); dy=M_('SUBTRACT',x[1],float(a[1])); dz=M_('SUBTRACT',x[2],float(a[2])-.095); u=M_('ADD',dy,M_('MULTIPLY',dx,M_('SIGN',dy))); an=M_('ARCTAN2',u,M_('MULTIPLY',dz,-1.)); rr=M_('SQRT',M_('ADD',M_('ADD',M_('MULTIPLY',dx,dx),M_('MULTIPLY',dy,dy)),M_('MULTIPLY',dz,dz)))
                v=N.add('ShaderNodeCombineXYZ',{0:M_('MULTIPLY',an,2.1),1:M_('MULTIPLY',rr,4.4),2:M_('SIGN',x[0])}).outputs[0]; h=M_('ABSOLUTE',M_('SUBTRACT',N.noise(v,1.5,3,.5,.5),.5)); h=M_('MULTIPLY',M_('SUBTRACT',1.,M_('MULTIPLY',h,5.),clamp=True),M_('MULTIPLY',N.rng(rr,.05,.17),M_('MULTIPLY',N.rng(rr,.22,.42,1,.15),N.rng(N.noise(P,7.,3,.5),.40,.62,.1,1.))))
                for b in [q for q in m.node_tree.nodes if q.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT')]: old=b.inputs['Normal'].links[0].from_socket; N.set(b,'Normal',N.bump(h,.013,.62,old))
NOW=[0]
def skin_NT(name):
    from skin import NT; N=NT(bpy.data.materials.new(name)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':(.80,.52,.16),'Metallic':1.,'Roughness':.28})); return N.m
def redye(A_,dye):
    """another coat for a man who appears a second time (as in scene9.second)"""
    for o,_ in A_.cl:
        for m in (o.data.materials if o else []):
            if m and m.name.startswith('coat_cloth'):
                N=m.node_tree
                for q in N.nodes:
                    if q.type=='BSDF_PRINCIPLED': l=q.inputs['Base Color'].links[0].from_socket; h=N.nodes.new('ShaderNodeMix'); h.data_type='RGBA'; h.inputs[0].default_value=.85; N.links.new(l,h.inputs[6]); h.inputs[7].default_value=(*dye,1); N.links.new(h.outputs[2],q.inputs['Base Color'])
if __name__=='__main__':
    k=sys.argv[1]
    if k=='report': report()
    elif k=='near': near()
    elif k=='merge': merge(sys.argv[2:])
    elif k=='grey': grey(sys.argv[2],*(int(x) for x in sys.argv[3:]))
    elif k=='cast':      # the files are called act_r_<name>, so they cannot be mixed up with those of scene 9 and 9m
        import cast; cast.BRIDGE=tuple('r_'+n for n in RUN)
        for n in sys.argv[2:] or list(RUN):
            people.MEN['r_'+n]=who(n)
            if not os.path.exists(common.TMP+f'act_r_{n}.npz'): cast.cast('r_'+n,who(n),men_()[n].motion,T_(WINDOW[0] if WINDOW else F0 if n[0]!='E' else G0),T_(WINDOW[1] if WINDOW else F1),near=n in ('rider9','A1','E1','E5'))
    elif k=='bake': os.environ['LIVE']='1'; bake(sys.argv[2:])
    else:
        import subprocess; A_=sys.argv[1:]; st=int(A_[5]) if len(A_)>5 else 1; todo=[f for f in range(int(A_[0]),int(A_[1])+1,st) if not os.path.exists(os.path.join(A_[4],'%04d.png'%(f+1000)))]; n=int(os.environ.get('PORTION',20)); part=[]
        for a,b in SHOTS: q=[f for f in todo if a<=f<=b]; part+=[q[i:i+n] for i in range(0,len(q),n)]
        if len(part)==1: draw(part[0],int(A_[2]),int(A_[3]),A_[4])
        for q in part if len(part)>1 else []:      # each shot, and no more than 20 pictures, in a fresh process: only the men of that shot are in the memory
            r=subprocess.run([sys.executable,os.path.abspath(__file__),str(q[0]),str(q[-1]),*A_[2:5],str(st)])
            if r.returncode: raise SystemExit('stopped near picture %d, code %d (the same command goes on from here)'%(q[0],r.returncode))
