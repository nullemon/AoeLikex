"""Scene 9 as the owner wants it (1 January 2027): "they just run to each other and just before they clash, we change scene". Place, light, clothes, figures: as scene9m.py. Nobody touches anybody.
    shot A, pictures 860..893: our line runs towards the low camera, which draws back before them
    shot B, pictures 894..923: the same from the other side: the blue line runs at us
    shot C, pictures 924..959: low in the grass from the side, long lens, half speed (at full speed the lines would have to start 15 metres apart); the last picture is the moment before they touch
The camera stays on one side of the line: ours always run to the right, the blue ones to the left.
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
FILE=os.path.join(HERE,'scene9r_men.npz'); SHOTS=((860,893),(894,923),(924,959)); SLOW=.5; F0,F1,G0=846,961,880; T_=lambda f: f/24
#      recordings one after the other, speed, seconds he begins later
RUN=dict(rider9=(['16_45','16_46','09_01','09_04','16_45','09_05'],1.10,.05),A1=(['09_11','35_21','09_09','35_24','09_06','09_02'],1.16,.31),A2=(['35_20','09_05','35_26','09_08','35_19','09_03'],1.14,.17),A3=(['09_03','35_24','09_07','35_21','09_02','35_18'],1.20,.42),
 E1=(['16_46','09_06','16_45','09_09','16_46'],1.08,.22),E2=(['35_26','09_02','35_23','09_11','35_24'],1.17,.07),E3=(['09_08','35_19','09_04','35_22','09_01'],1.15,.36),E4=(['35_18','09_03','35_21','09_05','09_07'],1.19,.13),E5=(['09_04','09_11','35_20','09_06','35_25'],1.14,.28))
ME=5.0      # where the lines meet in shot B, along U (ours have the gap behind them)
# who is where at the last picture of each shot (along U, along V); lag and another coat for a man who appears a second time
RED,OCH,PAL,BLU,GRY=(.33,.05,.03),(.42,.24,.07),(.55,.48,.38),(.05,.09,.20),(.10,.12,.15)
A=[('rider9',1.80,-.05,0.,None),('A1',.75,-1.50,0.,None),('A2',.50,1.25,0.,None),('A3',-.45,2.15,0.,None),('A2',-1.25,-.80,.33,RED),('A1',-1.75,.55,.21,OCH),('A3',-2.55,-1.55,.45,PAL)]
B=[('E1',7.2,-.05,0.,None),('E5',8.25,1.40,0.,None),('E2',8.45,-1.50,0.,None),('E3',9.3,-2.5,0.,None),('E4',9.8,.25,0.,None),('E2',10.4,2.1,.40,BLU),('E3',10.9,-.9,.27,GRY),('E4',12.2,.9,.18,BLU)]
C=[('rider9',ME-1.075,0.,0.,None),('A1',ME-2.15,.95,0.,None),('A2',ME-.66,2.0,0.,None),('A3',ME-1.80,3.1,0.,None),('A2',ME-3.0,2.0,.33,RED),('A1',ME-.90,4.2,.21,OCH),('A3',ME-3.5,.42,.45,PAL),
   ('E1',ME+1.075,0.,0.,None),('E5',ME+2.25,1.05,0.,None),('E2',ME+1.68,2.1,0.,None),('E3',ME+.55,3.2,0.,None),('E4',ME+2.80,3.1,0.,None),('E2',ME+1.60,4.3,.40,BLU),('E3',ME+3.60,.08,.27,GRY)]
LINES=(A,B,C)
def chain(t,end,names,sp,late):
    """recordings one after the other; each leaves and enters where feet, knees and their speed are most alike"""
    def feat(n):
        K=mocap.take(n); un=-K.yaw; a=np.stack([mocap.rot2z(un,K.ank[:,i]-K.hip) for i in (0,1)],1); X=np.concatenate([a.reshape(len(a),-1),.6*K.knee.reshape(len(a),-1),.25*K.wr.reshape(len(a),-1)],1); X=mocap.smooth(X,2,axis=0); return X,np.gradient(X,1/120,axis=0)*.07
    o=[]; x=.06+late; i=0; n=names[0]
    while t<end:
        o.append((t,n,x,sp,False,.13)); m=names[(i+1)%len(names)]; X,V=feat(n); Y,W=feat(m); a0=max(int(x*120)+50,len(X)-62); a=np.arange(a0,len(X)-14,2); b=np.arange(8,62,2); d=((X[a][:,None]-Y[b][None])**2).sum(2)+((V[a][:,None]-W[b][None])**2).sum(2); j=np.unravel_index(d.argmin(),d.shape); lead=.065*sp      # the mixing is centred on the best moment
        t=t+(a[j[0]]/120-lead-x)/sp; x=b[j[1]]/120-lead; x=max(x,.0); n=m; i+=1
    return o
def men_():
    if _R: return _R
    if os.path.exists(FILE) and not os.environ.get('LIVE'): _R.update(mocap.baked(FILE,look_())); return _R
    c0,c1=T_(941),T_(953)      # shot C shows these men at half speed from 941 on
    for n,(names,sp,late) in RUN.items():
        mine=n[0]!='E'; t0=T_(F0 if mine else G0)-.25; t1=T_(F1)+.25; p=chain(t0,t1,names,sp,late*.8); sw=n in ('rider9','E1'); h=ON if mine else OFF; k=(sum(map(ord,n))%7)/7
        kw=dict(shield=[(t0,.13+.03*k,-.37,1.17+.05*k),(c0,.13,-.38,1.20+.04*k),(c1,.07,-.43,1.27),(t1,.07,-.43,1.28)],turn=[(t0,.25+.15*k,-1,.06),(c0,.2,-1,.07),(c1,.02,-1,.10),(t1,.02,-1,.10)],free=(.40,.45),t0=t0,t1=t1,look=None,gaze=.85,tilt=[(t0,4+3*k),(t1,5+3*k)])
        if n=='rider9': kw.update(sword=True,hand=[(t0,-.37,-.16,1.22),(c0,-.37,-.14,1.28),(c1,-.36,-.06,1.64),(t1,-.36,-.06,1.66)],wood=[(t0,-.14,-.42,1),(c0,-.14,-.25,1),(c1,-.16,.30,1),(t1,-.16,.34,1)])
        elif sw: kw.update(shield=[(t0,.30,-.30,1.06),(T_(923),.27,-.32,1.06),(c1,.07,-.43,1.25),(t1,.07,-.43,1.27)],turn=[(t0,.55,-1,.05),(T_(923),.5,-1,.05),(c1,.02,-1,.10),(t1,.02,-1,.10)],sword=True,hand=[(t0,-.37,-.10,1.52),(T_(905),-.36,-.08,1.64),(t1,-.36,-.06,1.66)],wood=[(t0,-.14,-.15,1),(T_(905),-.16,.12,1),(c0,-.16,.18,1),(t1,-.16,.32,1)])
        else: d0,d1=(T_(858+6*k),T_(884+5*k)) if mine else (T_(G0)-.2,T_(900+6*k)); e=.42+.22*k; kw.update(hand=[(t0,-.31,-.24,1.26),(d1,-.31,-.20,1.19+.05*k),(t1,-.31,-.20,1.21+.05*k)],wood=[(t0,-.03,-.62,1),(d0,-.02,-.80,1),(d1,.02,-1,e),(t1,.02,-1,e)],elbow=(-.50,.90,-.45))
        q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h)],**kw); d=q.walk.path(T_(F1))-q.walk.path(T_(F0 if mine else G0)); w=U if mine else -U; off=math.degrees(math.atan2(d[0]*w[1]-d[1]*w[0],d@w)); q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h+off)],**kw); q.keyed=sw; _R[n]=q
    for n,(lk,fc) in look_().items(): _R[n].look,_R[n].mimic=lk,fc
    return _R
_R={}
def shot(t): return 0 if t<(893.5)/24 else 1 if t<(923.5)/24 else 2
def run(t):
    """film second -> second of the run"""
    return t if shot(t)<2 else T_(959)-(T_(959)-t)*SLOW
def place(n,a,b,lag,s):
    """the constant shift that brings this man to his place in this shot"""
    return U*a+V*b-men_()[n].walk.path(T_(SHOTS[s][1])-lag)
def at(n,a,b,lag,t): return men_()[n].walk.path(run(t)-lag)+place(n,a,b,lag,shot(t))
def look_():
    """ours look at the enemy's line, they at ours; in shot A the enemy is behind the camera. Seen from each man's own run (places are shifted afterwards)"""
    fight=lambda t: ease((t-35.9)/.5)
    def ahead(n,w,side,z): return lambda t: (lambda p: np.r_[p+w*9.+V*side,z])(_R[n].walk.path(t) if n in _R else np.zeros(2))
    def face(c,o): return lambda t: dict(frown=1.9,slit=.24,nose=.9,press=.15,down=.5,teeth=.55+.15*math.sin(t*5+c),open=.30+.16*math.sin(t*3.1+c*2)+.25*ease((t-39.2)/.5)*o,blink=.9*math.exp(-((((t+c*.37)%1.9)-.9)/.045)**2))
    R={}
    for i,n in enumerate(RUN): mine=n[0]!='E'; R[n]=(ahead(n,U if mine else -U,(0,.3,-.3,-.6,0,-.3,-.5,.2,.4)[i],1.55),face(i*1.7,1.))
    return R
def camera(t):
    """A and B: low before the line, drawing back slower than it comes; C: low in the grass at the side, long lens, pushing in while the gap closes"""
    k=shot(t); f0,f1=SHOTS[k]; q=(t-T_(f0))/T_(f1-f0)
    if k<2:
        w=1 if k==0 else -1; n,e,b_=LINES[k][0][:3]; c=e+w*(1.05 if k==0 else 1.40); a=np.array([*(U*(c-w*1.9*(1-q))+V*(-.66-.22*q*q)),.66+.12*q*q]); g=at(*LINES[k][0][:4],t); b=np.array([*(g*.8+(U*(e-w*2.4)+V*.75)*.2),1.16+.34*q*q*q]); return a,b,27.-2.*q*q
    e=.35*q+.65*q*q*(3-2*q); D=17.6+(7.3-17.6)*e; return np.array([*(U*ME-V*D),.55]),np.array([*(U*ME),1.02+.24*e]),70.+15.*e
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
    for f in (924,959): g=[L[x[0]].shield_at(run(T_(f)))[:3,3]+np.r_[place(*x[:4],2),0] for x in (C[0],C[7])]; print('picture',f,'shield to shield, metres',round(float((g[1]-g[0])[:2]@U),2))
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
def grey(d,first=860,last=959,step=1):
    import clay; common.reset(); L=men_(); os.makedirs(d,exist_ok=True); O=[]; col=dict(rider9=(.72,.70,.64),A1=(.45,.08,.05),A2=(.5,.3,.09),A3=(.6,.5,.36)); cyl=lambda r,h,n=24:(bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=n),bpy.context.object)[1]; paint=lambda o,c:(o.data.materials.append(common.plain('p',c)),o)[1]
    for s,X in enumerate(LINES):
        for n,a,b,lag,dye in X:
            q=L[n]; me=bpy.data.meshes.new(n); me.from_pydata(q.rig.v[:13380].tolist(),[],clay.faces()); me.shade_smooth(); me.materials.append(common.plain(n,(.42,.26,.17))); o=common.link(bpy.data.objects.new(n,me)); c=col.get(n,(.10,.16,.34)); bpy.ops.mesh.primitive_cone_add(radius1=.34,radius2=.155,depth=.46,vertices=28,end_fill_type='NOTHING'); k=paint(bpy.context.object,c); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=20,ring_count=10); tu=paint(bpy.context.object,(.70,.42,.04) if n=='rider9' else (.45,.05,.03) if n[0]=='A' else (.45,.47,.5)); bpy.ops.mesh.primitive_cylinder_add(radius=1,depth=1,vertices=24); to=paint(bpy.context.object,c); O.append((s,n,lag,np.r_[place(n,a,b,lag,s),0],o,paint(cyl(.285,.05),(.08,.04,.03)),paint(cyl(.013,1,10),(.7,.7,.7) if q.sword else (.3,.16,.07)),k,tu,to))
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
if __name__=='__main__':
    k=sys.argv[1]
    if k=='report': report()
    elif k=='grey': grey(sys.argv[2],*(int(x) for x in sys.argv[3:]))
    elif k=='cast':      # the files are called act_r_<name>, so they cannot be mixed up with those of scene 9 and 9m
        import cast
        for n in sys.argv[2:] or list(RUN):
            people.MEN['r_'+n]=people.MEN[n]
            if not os.path.exists(common.TMP+f'act_r_{n}.npz'): cast.cast('r_'+n,people.MEN[n],men_()[n].motion,T_(F0 if n[0]!='E' else G0),T_(F1),near=n in ('rider9','A1','E1','E5'))
