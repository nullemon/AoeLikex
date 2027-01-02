"""Scene 3 of "The Drum", the host MARCHES. Beside scene3c.py (unchanged): same camera, light, rider, land, grass and mist; the far line of the enemy stands as before.
    python scene3m.py first last width samples folder [step]        pictures 232..335 (8 before the film's first, 240), file number = picture + 1000
First, once: march_host.py (march.npz), and what scene3c.py needs. At picture 335 everybody is where scene3c.py has him, so the composition stays; before that he is as far back as his own steps carry him.
Nobody has the pace of his neighbour (0.90 to 1.15), and place and step always go together: no foot slides. `plan` changes the pace of whoever would walk through somebody, an elephant or a tree."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import scene3c as C3, field, math, numpy as np, bpy
from mathutils import Matrix
from scipy.spatial import cKDTree
S=C3.S; FIRST,END=232,335; SPEED=dict(f=1.28,h=1.40*24/27,b=1.88*24/42)
TREES=((-39,-58,1.5),(-52,-92,1.7),(66,-96,1.6),(78,-72,1.4),(-88,-128,1.9),(98,-150,1.8),(34,-205,1.8),(-104,-190,1.7))
PACE=dict(f=np.array((.90,.95,1.,1.05,1.10,1.15)),h=np.array((.92,1.,1.07)),b=np.array((.95,1.04)))
DISC=dict(f=((0.,.27),),h=((-.85,.40),(0.,.42),(.85,.36)),b=((-1.5,1.0),(0.,1.05),(1.6,.85)))
PLAN=None; Z=None
def plan(rec):
    """for everybody: heading, pace, start of the step; who stands still"""
    r=np.random.default_rng(2027); n=len(rec); k=[a[0][0] for a in rec]; P=np.array([a[2:4] for a in rec]); size=np.array([a[6] for a in rec]); near=-P[:,1]<66
    yaw=np.array([np.clip(a[5]*.35,-14,14) if c!='f' else 0. for a,c in zip(rec,k)])+np.array([r.normal(0,3.2 if c=='f' else 1.) for c in k]); pc=np.array([int(np.clip(round(r.normal(2.3,1.25)),0,5)) if c=='f' else int(r.integers(0,len(PACE[c]))) for c in k]); start=r.integers(0,8,n); still=np.zeros(n,bool)
    who=[];off=[];rad=[]
    for i,c in enumerate(k):
        for o,q in DISC[c]: who.append(i); off.append(o); rad.append(q*size[i])
    who=np.array(who); off=np.array(off); rad=np.array(rad); m=len(who); T0=-(END-FIRST)/24.; tr=np.array([t[:2] for t in TREES],float); trad=np.array([.34*t[2] for t in TREES])
    def head(i): a=np.radians(yaw[i]); return np.stack([np.sin(a),-np.cos(a)],-1)
    def vel(i): return head(i)*(np.array([0. if still[j] else SPEED[k[j]]*PACE[k[j]][pc[j]]*size[j] for j in np.atleast_1d(i)]))[:,None]
    allx=np.r_[P[who]+head(who)*off[:,None],tr]; R=np.r_[rad,trad]; tree=cKDTree(allx); nb=tree.query_ball_point(allx[:m],9.)
    D=[np.flatnonzero(who==i) for i in range(n)]
    def pen(i,wide=3.9):
        """how deep he walks into others, added up"""
        s=0.
        for d in D[i]:
            j=np.array([q for q in nb[d] if q>=m or who[q]!=i],int)
            if not len(j): continue
            own=j<m; x=np.empty((len(j),2)); v=np.zeros((len(j),2)); w=who[j[own]]; x[own]=P[w]+head(w)*off[j[own]][:,None]; v[own]=vel(w); x[~own]=allx[j[~own]]; x0=P[i]+head(np.array([i]))[0]*off[d]; v0=vel(np.array([i]))[0]; dx=x-x0; dv=v-v0; tau=np.clip(-(dx*dv).sum(1)/np.maximum((dv*dv).sum(1),1e-9),T0,0); dm=np.hypot(*(dx+dv*tau[:,None]).T); need=np.minimum(R[j]+R[d],np.hypot(*dx.T)*.96); s+=np.maximum(need-dm,0).sum()
        return s
    bad=[i for i in range(n) if pen(i)>.01]; print('marching',n,'would touch',len(bad),flush=True)
    for turn in range(14):
        for i in r.permutation(bad):
            best=pen(i)
            if best<=.01: continue
            keep=(pc[i],yaw[i]); 
            for q in r.permutation(len(PACE[k[i]])):
                for y in (keep[1],r.normal(0,2.),keep[1]*.3):
                    pc[i],yaw[i]=q,y; e=pen(i)
                    if e<best-1e-6: best=e; keep=(q,y)
                    if best<=.01: break
                if best<=.01: break
            pc[i],yaw[i]=keep
        bad=[i for i in range(n) if pen(i)>.01]
        if not bad: break
    print('after the changes',len(bad),'deepest %.2f m'%max([pen(i) for i in bad] or [0]),flush=True)
    out=np.zeros(n,bool)      # the last few who would still touch somebody are left out (never an elephant)
    for i in bad:
        if k[i]!='b' and pen(i)>.03: out[i]=True; P[i]=(900.+i,900.)
    print('left out',out.sum(),flush=True)
    c=0      # a few hold still where the way behind them is free
    for i in r.permutation(np.flatnonzero(near&(np.array(k)=='f'))):
        if c>=14: break
        still[i]=True
        if pen(i)>.005: still[i]=False
        else: c+=1; yaw[i]=r.normal(0,28)
    print('standing',c,'paces',np.bincount(pc[np.array(k)=='f']).tolist(),flush=True); return dict(k=k,P=P,yaw=yaw,pc=pc,start=start,still=still,size=size,out=out)
def load():
    global Z
    if Z is None: f=os.path.join(field.TMP,'march.npz'); q=np.load(f); Z={n[:-2]:[q[n[:-2]+e] for e in ('_v','_o','_f','_c','_g')] for n in q.files if n.endswith('_v')}
    return Z
BASE=field.Host
class March(field.Host):
    last=None
    def __init__(s,*a): super().__init__(*a); s.rec=[]; March.last=s; C3.Seen.last=s
    def put(s,name,k,x,y,z,yaw,size=1.,lean=(0,0)):
        if y<-400: return super().put(name,k,x,y,z,yaw,size,lean)      # the other army
        s.spots.append((x,y)); s.rec.append((name,k,x,y,z,yaw,size,lean))
    def shape(s,name,f):
        v,o,F,c,g=load()[name]; n=len(v); f=f%n if n==24 else min(max(f,0),n-1.001); a=int(f); w=f-a; u=lambda q: q.astype('f')*o[3]+o[:3]; V=u(v[a])*(1-w)+u(v[(a+1)%n])*w
        if name[0]=='w': V[:,2]=np.maximum(V[:,2],.002)
        return field.mesh(name,V,F,[s.m],c=c,g=g/6.)
    def go(s,i,t):
        global PLAN
        if PLAN is None:      # worked out once and kept; PLANNEW=1 works it out again
            import pickle; f=os.path.join(field.TMP,'march_plan.pkl')
            if os.path.exists(f) and not os.environ.get('PLANNEW'): PLAN=pickle.load(open(f,'rb'))
            else: PLAN=plan(s.rec); pickle.dump(PLAN,open(f,'wb'))
            assert len(PLAN['k'])==len(s.rec) and np.allclose(PLAN['P'][~PLAN['out']],np.array([q[2:4] for q in s.rec])[~PLAN['out']])
        p=PLAN; have={}
        for j,(name,k0,x,y,z,yaw,size,lean) in enumerate(s.rec):
            if p['out'][j]: continue
            c=p['k'][j]; far=-y>112; q=int(name[4:] if c!='h' else name[5:]); st=int(p['start'][j]); pc=p['pc'][j]
            if p['still'][j]: BASE.put(s,name,0,x,y,z,p['yaw'][j],size,lean); s.spots.pop(); continue
            pace=PACE[c][pc]
            if c=='f': w=(q+7*(j%2))%14 if not far else q%7; st=st if not far else st//2*2; key=('walk%d'%w,pc,st); f=st*3+pace*(i-200)
            elif c=='h': key=('horse%d'%(q%5),pc,st%2); f=(st%2)*13+pace*(i-FIRST)
            else: key=('bull%d'%q,pc,st%2); f=((st%2)*15+pace*(i-FIRST))/2
            if key not in have: have[key]=s.shape(key[0],f)
            v=SPEED[c]*pace*size*(END-i)/24; a=math.radians(p['yaw'][j]); X,Y=x-math.sin(a)*v,y+math.cos(a)*v
            o=bpy.data.objects.new(name,have[key]); o.matrix_world=Matrix.Translation((X,Y,float(S.land(X,Y))-(.03 if c=='b' else .02)))@Matrix.Rotation(a-math.pi/2,4,'Z')@Matrix.Rotation(lean[0],4,'X')@Matrix.Rotation(lean[1],4,'Y')@Matrix.Scale(size,4); bpy.context.scene.collection.objects.link(o)
        print('marching',len(s.rec),'shapes',len(have),flush=True)
_old=C3._host
def _march(air,t): field.Host=March; _old(air,t); March.last.go(round(t*24),t)
C3.Seen=March; C3._host=_march      # scene3c.host calls these: first the host, then the grass between the ranks (it keeps clear of the places at picture 335, so it stands still)
LOW,HIGH,SIG=float(os.environ.get('LOW',.85)),float(os.environ.get('HIGH',3.2)),float(os.environ.get('SIG',.045))
WARM,GLOW,DISC=(float(q) for q in os.environ.get('SUN','.85,.9,4.5').split(','))
COOL=(1.00,1.05,1.10)
class Morning(field.Air):
    """Mist and sun after the owner's word ("the fog looks a bit unrealistic?", "the sun too?"). No sheets any more: for every line of sight the mist is added up at several places between the eye and what it meets, so nothing has an edge.
    Two layers on the plain: a low one (knee to waist, LOW metres, in patches with openings) and the old thin high one (HIGH). Far off one looks through more of both, so it closes towards the fort by itself."""
    def through(s,N,shader,thin=1.,layer=True):
        m=N.math; V=lambda op,a,b: N.add('ShaderNodeVectorMath',{0:a,1:b},operation=op).outputs[0]
        P=N.add('ShaderNodeNewGeometry').outputs[0]; dist=N.add('ShaderNodeCameraData').outputs[2]; tau=m('DIVIDE',m('MAXIMUM',m('SUBTRACT',dist,s.start),0),s.far)
        if layer:
            C=N.add('ShaderNodeVectorTransform',{0:(0,0,0)},vector_type='POINT',convert_from='CAMERA',convert_to='WORLD').outputs[0]; zc=N.add('ShaderNodeSeparateXYZ',{0:C}).outputs[2]; zp=m('MAXIMUM',N.add('ShaderNodeSeparateXYZ',{0:P}).outputs[2],s.foot-1.); dz=m('SUBTRACT',zc,zp); up=m('SUBTRACT',m('MULTIPLY',m('GREATER_THAN',dz,0),2),1); dz=m('MULTIPLY',up,m('MAXIMUM',m('ABSOLUTE',dz),.06)); zp=m('SUBTRACT',zc,dz); way=V('SUBTRACT',P,C)
            def part(H,sig,K,cloud):
                ex=lambda z: m('EXPONENT',m('DIVIDE',m('SUBTRACT',s.foot,z),H)); e1,e0=ex(zp),ex(zc); mass=m('MULTIPLY',m('ABSOLUTE',m('DIVIDE',m('MULTIPLY',m('SUBTRACT',e1,e0),H),dz)),m('MULTIPLY',dist,sig)); total=None
                for j in range(K):      # K places, each stands for the same share of the mist on this line
                    q=(j+.5)/K; e=m('ADD',m('MULTIPLY',e1,q),m('MULTIPLY',e0,1-q)); z=m('SUBTRACT',s.foot,m('MULTIPLY',m('LOGARITHM',m('MAXIMUM',e,1e-9),math.e),H)); f=m('MINIMUM',m('MAXIMUM',m('DIVIDE',m('SUBTRACT',zc,z),dz),0),1); n=cloud(V('ADD',C,N.add('ShaderNodeVectorMath',{0:way,'Scale':f},operation='SCALE').outputs[0])); total=n if total is None else m('ADD',total,n)
                return m('MULTIPLY',mass,m('DIVIDE',total,K))
            at=lambda Q,k,o: V('ADD',N.scale(Q,k),o); t=s.t
            def low(Q): a=N.rng(N.noise(at(Q,(.019,.023,0),(.009*t+3.1,.003*t,0)),1.,2,.5),.38,.64,.06,1.5,True); b=N.rng(N.noise(at(Q,(.10,.13,.35),(.034*t,.010*t,-.012*t)),1.,4,.55,.5),.30,.70,.30,1.5,True); return m('MULTIPLY',a,b)
            def high(Q): return N.rng(N.noise(at(Q,(.011,.017,.05),(.012*t,.005*t,0)),1.,3,.5),.30,.70,.45,1.55,True)
            tl=part(LOW,SIG,6,low); th=part(HIGH,s.mist,3,high); tau=m('ADD',tau,m('ADD',tl,th)); share=m('DIVIDE',m('ADD',tl,m('MULTIPLY',th,.5)),m('MAXIMUM',tau,1e-6))
        f=m('SUBTRACT',1,m('EXPONENT',m('MULTIPLY',tau,-thin))); I=V('MULTIPLY',N.add('ShaderNodeNewGeometry').outputs[4],(-1,-1,0)); d=V('ADD',N.add('ShaderNodeVectorMath',{0:I},operation='NORMALIZE').outputs[0],(0,0,.03)); c0=N.mix(1,s.colour(N,d),s.mistcol,'MULTIPLY'); c=s.near(N,c0,N.scale(N.add('ShaderNodeNewGeometry').outputs[4],(-1,-1,-1)))
        if layer: g=N.add('ShaderNodeRGBToBW',{0:c0}).outputs[0]; cool=N.mix(1,N.mix(.72,c0,g),COOL,'MULTIPLY'); c=N.mix(m('MULTIPLY',share,.80),c,cool)      # what lies low is white morning mist, not the gold of the sky: gold over earth looked like dust
        f=m('MULTIPLY',f,N.add('ShaderNodeLightPath').outputs[0])
        return N.add('ShaderNodeMixShader',{0:f,1:shader,2:N.add('ShaderNodeEmission',{0:c,1:s.sky})})
    def near(s,N,c,d):
        """the warm glow close about the sun, on sky, hills and mist alike; d: the true line of sight"""
        dt=N.math('MAXIMUM',N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='DOT_PRODUCT').outputs[1],0)
        c=N.mix(N.math('MULTIPLY',N.math('POWER',dt,34),WARM),c,N.mix(1,c,(1.08,.76,.40),'MULTIPLY'))      # the light about the sun is gold, not white
        for n,k,q in ((160,.16*GLOW,(1.,.50,.16)),(1500,.30*GLOW,(1.,.52,.16)),(9000,.40*GLOW,(1.,.56,.18))): c=N.mix(1,c,N.mix(1,q,N.math('MULTIPLY',N.math('POWER',dt,n),k*s.glow),'MULTIPLY'),'ADD')
        return c
    def world(s):
        """the sun itself: a golden disc, darker and redder at its rim and below, that comes out of the haze over the hills; no white coin. The true hills cut it (FLATSUN: it faded out a little above them, which looked like a flat edge in open sky)"""
        disc,s.disc=s.disc,0; w=super().world(); s.disc=disc; N=field.NT.__new__(field.NT); N.m=w; N.t=w.node_tree; N.n=w.node_tree.nodes; bg=next(n for n in N.n if n.type=='BACKGROUND'); c=bg.inputs[0].links[0].from_socket
        d=N.add('ShaderNodeTexCoord').outputs[0]; c=s.near(N,c,d); off=N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='CROSS_PRODUCT').outputs[0]},operation='LENGTH').outputs[1]; r=math.radians(.58); front=N.math('GREATER_THAN',N.add('ShaderNodeVectorMath',{0:d,1:tuple(s.sun)},operation='DOT_PRODUCT').outputs[1],.9)
        az=math.radians(S.AZ); edge=max(math.atan2(float(S.ridge(q,h,k,np.array(q*math.tan(az))))-2,q/math.cos(az)) for q,h,k in S.HILLS); e=N.add('ShaderNodeSeparateXYZ',{0:d}).outputs[2]; u=N.rng(e,math.sin(edge-.0006),math.sin(edge+math.radians(.62)),0,1,True)
        k=N.math('MULTIPLY',N.math('MULTIPLY',N.rng(off,r*1.10,r*.72,0,1,True),front),N.math('MULTIPLY',N.rng(u,0,.30,.0,1,True) if os.environ.get('FLATSUN') else N.rng(e,math.sin(edge-math.radians(1.6)),math.sin(edge-math.radians(1.4)),0,1,True),N.add('ShaderNodeLightPath').outputs[0])); col=N.mix(u,tuple(DISC*q for q in (1.9,.70,.11)),tuple(DISC*q for q in (2.7,1.38,.24))); N.set(bg,0,N.mix(k,c,col)); return w
import inspect
# the plain: short green-olive grass with a few worn patches of earth (it was bare brown)
_g=dict(S.__dict__); exec(C3.put(inspect.getsource(C3._ground),("(.150,.115,.060),(.105,.105,.045)","(.032,.125,.018),(.058,.160,.026)"),("N.rng(n2,.42,.68,0,.75),c,(.215,.165,.088)","N.rng(n2,.62,.80,0,.45),c,(.150,.120,.062)"),("(.060,.052,.026)","(.018,.060,.010)")),_g); C3._ground=_g['ground']
_h=C3.__dict__; exec(C3.put(inspect.getsource(C3.host),("np.array((1.30,1.02,.52))*.62","np.array((.56,1.15,.30))*.66")),_h); S.host=C3.host
if not os.environ.get('OLDMIST'): field.Air=Morning; field.wisps=lambda *a,**k: None
if __name__=='__main__': field.film(S.draw)
