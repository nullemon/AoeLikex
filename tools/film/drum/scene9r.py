"""Scene 9 as the owner wants it (1 January 2027): "they just run to each other and just before they clash, we change scene". Place, light, clothes, figures: as scene9m.py. Nobody touches anybody.
    shot A, pictures 860..909: our line runs towards the low camera, which draws back before them
    shot B, pictures 910..959: from the side, low in the grass: both lines run at each other; the last picture is the moment before they touch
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
FILE=os.path.join(HERE,'scene9r_men.npz'); CUT=910; F0,F1=846,961; T_=lambda f: f/24
#      recordings one after the other, speed, seconds he begins later
RUN=dict(rider9=(['16_45','16_46','09_01','09_04','16_45','09_05'],1.10,.05),A1=(['09_11','35_21','09_09','35_24','09_06','09_02'],1.16,.31),A2=(['35_20','09_05','35_26','09_08','35_19','09_03'],1.14,.17),A3=(['09_03','35_24','09_07','35_21','09_02','35_18'],1.20,.42),
 E1=(['16_46','09_06','16_45','09_09','16_46'],1.08,.22),E2=(['35_26','09_02','35_23','09_11','35_24'],1.17,.07),E3=(['09_08','35_19','09_04','35_22','09_01'],1.15,.36),E4=(['35_18','09_03','35_21','09_05','09_07'],1.19,.13),E5=(['09_04','09_11','35_20','09_06','35_25'],1.14,.28))
ME=5.0      # where the lines meet in shot B, along U (ours have the gap behind them)
# who is where: shot A at picture 909, shot B at picture 959 (along U, along V); lag and another coat for a man who appears a second time
A=[('rider9',1.80,-.05,0.,None),('A1',.85,-1.45,0.,None),('A2',.50,1.20,0.,None),('A3',-.30,2.15,0.,None),('A2',-1.25,-.70,.33,(.33,.05,.03)),('A1',-1.75,.65,.21,(.42,.24,.07)),('A3',-2.55,-1.55,.45,(.55,.48,.38))]
B=[('rider9',ME-1.075,0.,0.,None),('A1',ME-1.95,-1.95,0.,None),('A2',ME-1.80,1.25,0.,None),('A3',ME-2.85,2.35,0.,None),('A2',ME-3.30,-.75,.33,(.33,.05,.03)),('A1',ME-4.10,1.60,.21,(.42,.24,.07)),
   ('E1',ME+1.075,.05,0.,None),('E5',ME+2.00,-2.05,0.,None),('E2',ME+1.85,1.30,0.,None),('E3',ME+2.95,2.40,0.,None),('E4',ME+3.35,.45,0.,None),('E2',ME+3.70,-.85,.40,(.05,.09,.20)),('E3',ME+4.60,1.70,.27,(.10,.12,.15))]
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
    up=T_(959)-.62
    for n,(names,sp,late) in RUN.items():
        mine=n[0]!='E'; t0=T_(F0 if mine else 894)-.25; t1=T_(F1)+.25; p=chain(t0,t1,names,sp,late*.8); sw=n in ('rider9','E1'); h=ON if mine else OFF; k=(sum(map(ord,n))%7)/7
        kw=dict(shield=[(t0,.13+.03*k,-.37,1.17+.05*k),(up,.13,-.38,1.19+.04*k),(up+.5,.07,-.43,1.27),(t1,.07,-.43,1.28)],turn=[(t0,.25+.15*k,-1,.06),(up,.2,-1,.07),(up+.5,.02,-1,.10),(t1,.02,-1,.10)],free=(.40,.60),t0=t0,t1=t1,look=None,gaze=.85,tilt=[(t0,4+3*k),(t1,5+3*k)])
        if sw: kw.update(sword=True,hand=[(t0,-.37,-.16,1.22),(up,-.37,-.14,1.26),(up+.46,-.36,-.02,1.66),(t1,-.36,.0,1.70)],wood=[(t0,-.14,-.42,1),(up,-.14,-.30,1),(up+.46,-.22,.42,1),(t1,-.22,.50,1)])
        else: kw.update(hand=[(t0,-.31,-.24,1.26+.05*k),(up,-.31,-.24,1.28),(up+.5,-.33,-.20,1.42),(t1,-.33,-.20,1.44)],wood=[(t0,-.05+.05*k,-.34-.12*k,1),(up,-.04,-.40,1),(up+.5,-.03,-.62,1),(t1,-.03,-.66,1)],elbow=(-.50,.90,-.45))
        q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h)],**kw); d=q.walk.path(T_(F1))-q.walk.path(T_(F0 if mine else 896)); w=U if mine else -U; off=math.degrees(math.atan2(d[0]*w[1]-d[1]*w[0],d@w)); q=Fighter(n,p,[(T_(909),0.,0.)],[(T_(909),h+off)],**kw); q.keyed=sw; _R[n]=q
    for n,(lk,fc) in look_().items(): _R[n].look,_R[n].mimic=lk,fc
    return _R
_R={}
def shot(t): return 0 if t<(CUT-.5)/24 else 1
def place(n,a,b,lag,s):
    """the constant shift that brings this man to his place in this shot"""
    e=T_((909,959)[s]); q=men_()[n].walk.path(e-lag); return U*a+V*b-q
def at(n,a,b,lag,t): return men_()[n].walk.path(t-lag)+place(n,a,b,lag,shot(t))
def look_():
    """ours look at the enemy's line, they at ours; in shot A the enemy is behind the camera. Seen from each man's own run (places are shifted afterwards)"""
    fight=lambda t: ease((t-35.9)/.5)
    def ahead(n,w,side,z): return lambda t: (lambda p: np.r_[p+w*9.+V*side,z])(_R[n].walk.path(t) if n in _R else np.zeros(2))
    def face(c,o): return lambda t: dict(frown=1.9,slit=.24,nose=.9,press=.15,down=.5,teeth=.55+.15*math.sin(t*5+c),open=.30+.16*math.sin(t*3.1+c*2)+.25*ease((t-39.2)/.5)*o,blink=.9*math.exp(-((((t+c*.37)%1.9)-.9)/.045)**2))
    R={}
    for i,n in enumerate(RUN): mine=n[0]!='E'; R[n]=(ahead(n,U if mine else -U,(-.6,.5,-.3,-.9,0,-.4,-.9,.2,.6)[i],1.55),face(i*1.7,1.))
    return R
def camera(t):
    """A: low before them, drawing back slower than they come; B: low in the grass at the side, at first along with our line, until the others come in from the right and the gap closes"""
    if shot(t)==0:
        q=(t-T_(860))/(49/24); a=np.array([*(U*(-.75+3.62*q)+V*(-.66-.22*q*q)),.66+.12*q*q]); b=np.array([*(at('rider9',*A[0][1:4],t)*.75+(U*(-.6)+V*.2)*.25),1.16+.34*q*q*q]); return a,b,27.-2.*q*q
    q=(t-T_(910))/(49/24); e=q*q*(3-2*q); a_=-2.5+(ME+2.5)*(.62*q+.38*e); a=np.array([*(U*a_+V*(-5.7-1.5*math.sin(math.pi*q)**1.2)),.52]); b=np.array([*(U*(a_+.1+1.5*math.sin(math.pi*q))+V*.3),1.12]); return a,b,23.5+3.*e
def report():
    L=men_()
    for n,s in L.items():
        a=T_(F0 if n[0]!='E' else 896); b=T_(F1); w=[]; v=np.linalg.norm(s.walk.path(b)-s.walk.path(a))/(b-a); I=s.rig.i
        P=[s.motion(t) for t in np.arange(a,b,1/48)]
        for S_ in 'LR': c=s.rig.H[I['toe3-1.'+S_]]*[1,1,0]+[0,0,.012]; z0=.012; X=np.array([np.array(p.at('foot.'+S_,c)) for p in P]); i='LR'.index(S_); dn=[s.sc.down[s.x(t)[0],i] and s.sc.down[max(0,s.x(t)[0]-3),i] and s.sc.down[min(len(s.sc.T)-1,s.x(t)[0]+4),i] for t in np.arange(a,b,1/48)]; d=np.linalg.norm(np.diff(X[:,:2],axis=0),axis=1); m=np.array(dn[1:])&np.array(dn[:-1]); w.append(1000*float((d*m).max())); big=[(round(float(a+(j+1)/48)*24),int(1000*d[j])) for j in np.flatnonzero((d*m)>.012)]; print('   slips',n,S_,big) if big else None; w.append(1000*float(X[:,2].min()-z0))
        K=np.array([[np.array(p.head(k)) for k in ('lowerleg01.L','lowerleg01.R','lowerarm01.L','lowerarm01.R','head')] for p in P])[::2]; J=np.linalg.norm(K[2:]-2*K[1:-1]+K[:-2],axis=2).max(0)*100
        s.miss.clear(); s._c.clear(); [s._arms(t) for t in np.arange(a,b,.1)]
        print(n,'%.1f m/s'%v,'standing foot moves mm L %.1f R %.1f'%(w[0],w[2]),'sole lowest mm %.0f %.0f'%(w[1],w[3]),'jerk cm knees %d %d elbows %d %d head %d'%tuple(J),'hands beside mm %.1f'%(1000*np.max(s.miss)),'ends too early' if s.sc.over[20:-30].any() else '',[q[1] for q in s.sc.parts],flush=True)
    g=[s_.shield_at(T_(959))[:3,3]+np.r_[place(n,*[x for x in B if x[0]==n][0][1:4],1),0] for n,s_ in ((k,L[k]) for k in ('rider9','E1'))]; print('last picture: shield to shield, metres along, aside',np.round([(g[1]-g[0])[:2]@U,(g[1]-g[0])[:2]@V],2))
    for s,X in ((0,A),(1,B)):
        T=np.arange(*((860,910),(910,960))[s])/24; P=[np.array([at(*x[:4],t) for t in T]) for x in X]; near=[(round(float(np.linalg.norm(P[i]-P[j],axis=1).min()),2),X[i][0],X[j][0]) for i in range(len(X)) for j in range(i)]; print('shot','AB'[s],'nearest two men',sorted(near)[:4])
def grey(d,first=860,last=959,step=1):
    import clay; common.reset(); L=men_(); os.makedirs(d,exist_ok=True); O=[]; col=dict(rider9=(.72,.70,.64),A1=(.45,.08,.05),A2=(.5,.3,.09),A3=(.6,.5,.36)); cyl=lambda r,h,n=24:(bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=n),bpy.context.object)[1]; paint=lambda o,c:(o.data.materials.append(common.plain('p',c)),o)[1]
    for s,X in ((0,A),(1,B)):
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
            q=L[n]; u=t-lag; P=q.motion(u); r=q.rig; o.data.vertices.foreach_set('co',(r.skin(r.v[:13380],P.G,P.t,r.idx[:13380],r.w[:13380])+off).astype('f').ravel()); o.data.update(); E=np.eye(4); E[:3,3]=off; sh.matrix_world=Matrix((E@q.shield_at(u)).tolist()); hi,lo=(.80,-.06) if q.sword else (1.67,-1.08); K=np.eye(4); K[2,2]=hi-lo; K[2,3]=(hi+lo)/2; we.matrix_world=Matrix((E@q.spear(u)@K).tolist())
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
            if not os.path.exists(common.TMP+f'act_r_{n}.npz'): cast.cast('r_'+n,people.MEN[n],men_()[n].motion,T_(F0 if n[0]!='E' else 896),T_(F1),near=n in ('rider9','A1','E1','E5'))
