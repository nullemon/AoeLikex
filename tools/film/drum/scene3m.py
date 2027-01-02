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
if __name__=='__main__': field.film(S.draw)
