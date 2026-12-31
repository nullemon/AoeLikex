"""A man with shield and spear (or sword): where he goes, what his arms do, when he lets go; and how spear and shield fall. All arm places are seen from him: x to his left, -y before him, z up from the ground."""
import base, bpy, math, numpy as np
from mathutils import Vector, Quaternion, Matrix
import mh, body, move, people, common
from move import Keys, ease, loc
G=9.81
class Soldier:
    """path/face/crouch/stance as in move.Walk; lean, twist [(t,deg)]; shield [(t,(x,y,z))], turn [(t,(nx,ny,nz))]; hand [(t,(x,y,z))], way [(t,(dx,dy,dz))] of the weapon; drop: time he lets spear and shield go (None: keeps them); look(t) -> place"""
    def __init__(s,name,path,face,shield,turn,hand,way,look,crouch=[(0,.03)],stance=[(0,0)],lean=[(0,4)],twist=[(0,0)],drop=None,fall=(1.,0.),throw=(0.,0.),sword=False,shift=0.,cad=1.,palm=(.95,-.10,0),elbow=(-.75,.55,-.75),shield_lag=.10,wide=.085,face_=None,kneel=[(0,0.)]):
        v=mh.shape(**people.MEN[name]['shape']); L=body.landmarks(v); s.name=name; r=s.rig=move.Rig(v); r.eye=(L['leye']+L['reye'])/2; s.walk=move.Walk(r,path,face,crouch,stance,wide,shift=shift,cad=cad,kneel=kneel); s.sh,s.tn,s.ha,s.wa,s.le,s.tw=(Keys(k) for k in (shield,turn,hand,way,lean,twist)); s.look=look; s.drop=drop; s.fall=np.array([*fall,0.])/np.hypot(*fall); s.throw=np.array([*throw,0.]); s.sword=sword; s.palm=palm; s.el=elbow; s.lag=shield_lag; s.mimic=face_ or (lambda t:{}); s.miss=[]
        hgt=np.linalg.norm(r.eye-[0,0,0])/1.66; s.k=r.eye[2]/1.66; m=lambda b: np.array([r.sub[r.i[b],j] for j in range(len(r.names))]); s.mR,s.mL=m('upperarm01.R'),m('upperarm01.L'); s.fing=np.array([n.startswith(('finger','metacarpal')) for n in r.names]); s._w=s._f=None
    def _body(s,t):
        P=move.Poser(s.rig); n=s.walk.hips(P,t); y=n['yaw']; br=.7*math.sin(2*math.pi*(t*.8+len(s.name)))
        move.spine(P,y,s.le(t)+br+1.5*n['run']*math.cos(4*math.pi*n['ph']),s.tw(t)+n['m']*(6-3*n['run'])*math.cos(2*math.pi*n['ph']),0); a=np.asarray(s.look(t),float); b=np.asarray(s.look(t-.12),float); move.look(P,.35*a+.65*b,.92); return P,n,y
    def world(s,t,p,n): bob=float(P[2]) if False else 0; b=s.walk.base(t); q=loc(b[2],np.asarray(p,float)*[1,1,s.k]); return np.array([b[0]+q[0],b[1]+q[1],q[2]])
    def arms(s,t):
        """pose with both hands closed round shield and weapon; their 4x4"""
        P,n,y=s._body(t); b=s.walk.base(t); z=float(P.t[0][2]+(move.qmat(P.G[0])@s.rig.H[0])[2]-s.rig.H[0][2])+.05; hop=np.array([0,0,z*.7])
        c=s.world(t,s.sh(t),n)+hop; nz=loc(b[2],s.tn(t)); M,m1=move.shield(P,c,nz,tuple(loc(b[2],[.75,.55,-.9])),up=loc(b[2],[-.75,0,.45])); g=s.world(t,s.ha(t),n)+hop; d=loc(b[2],s.wa(t)); d/=np.linalg.norm(d); move.reach(P,'R',g); m2=move.fist(P,'R',g,tuple(d),tuple(loc(b[2],s.palm)),tuple(loc(b[2],s.el))); s.miss.append((m1,m2))
        W=np.eye(4); f=loc(b[2],[0,-1,0]); f=f-d*(f@d); f/=np.linalg.norm(f); W[:3,:3]=np.stack([np.cross(f,d),f,d],1); W[:3,3]=g; return P,n,M,W
    def motion(s,t):
        if s.drop is None or t<s.drop: return s.arms(t)[0]
        P,n,y=s._body(t); [move.swing(P,S,n,1.) for S in 'LR']; b=P.local(); kr,kl=ease((t-s.drop)/.34),ease((t-s.drop-s.lag)/.36)
        if kr<1 or kl<1:
            a=s.arms(min(t,s.drop+.25))[0].local(); of=ease((t-s.drop)/.10),ease((t-s.drop-s.lag)/.10); q=b[1].copy()
            for m,k,o in ((s.mR,kr,of[0]),(s.mL,kl,of[1])): x=move.slerp(a[1],b[1],np.full((len(q),1),k)); xf=move.slerp(a[1],b[1],np.full((len(q),1),max(k,.8*o))); q[m]=x[m]; q[m&s.fing]=xf[m&s.fing]
            P.G,P.t=P.r.matrices(b[0],q)
        return P
    def spear(s,t):
        if s.drop is None or t<=s.drop+.03: return s.arms(t)[3]
        if s._w is None:
            M=s.arms(s.drop+.03)[3]; d=M[:3,2]; foot=M[:3,3]-d*1.08; s._w=(M,foot,d); L=2.75; h=s.fall; e=d*1.; al=1.5*G/L; T=np.arange(0,4,1/480); z=foot[2]; vz=0; q=e.copy(); w=h*.55; P_=[];D=[]
            for _ in T:      # it slips down to the ground, then tips over about its foot
                vz-=G/480; z=max(.016,z+vz/480); vz=0 if z<=.016 else vz; ac=al*(np.array([q[0],q[1],0.]))*(1 if q[2]>.0 else 0); w=w+ac/480; w=w-q*(w@q); q=q+w/480; q/=np.linalg.norm(q)
                if q[2]<.004: q[2]=.004; q/=np.linalg.norm(q); w=np.array([w[0]*0,w[1]*0,abs(w[2])*.16]) if abs(w[2])>.25 else w*0
                P_.append([foot[0],foot[1],z]); D.append(q.copy())
            s._path=(np.array(P_),np.array(D))
        x=(t-s.drop-.03)*480; i=int(min(x,len(s._path[0])-2)); p,q=s._path[0][i],s._path[1][i]; M0,_,d=s._w; R=np.array(Vector(d).rotation_difference(Vector(q)).to_matrix())@M0[:3,:3]; M=np.eye(4); M[:3,:3]=R; M[:3,3]=p+q*1.08; return M
    def shield_at(s,t):
        a=None if s.drop is None else s.drop+s.lag+.03
        if a is None or t<=a: return s.arms(t)[2]
        if s._f is None:
            M=s.arms(a)[2]; h=1/240; v=(M[:3,3]-s.arms(a-h)[2][:3,3])/h; f=M[:3,2]; f=f*[1,1,0]; f/=np.linalg.norm(f); s._f=(M,v*.3*[1,1,0]+s.throw,f)
        M,v,f=s._f; x=t-a; z0=M[2,3]; rest=.100; tf=math.sqrt(2*(z0-rest)/G); ax=np.cross([0,0,1.],f); full=math.pi/2+math.asin(np.clip(M[2,2],-1,1))
        if x<tf: an=full*(x/tf)*.92; p=M[:3,3]+v*x+[0,0,-.5*G*x*x]
        else: y=x-tf; an=full*(1-.08*math.exp(-6*y)*math.cos(17*y))+.13*math.exp(-3.2*y)*math.sin(15*y); p=M[:3,3]+v*(tf+(1-math.exp(-5*y))/5*.6)+[0,0,-(z0-rest)+.07*math.exp(-5*y)*abs(math.sin(9*y))]
        R=np.array(Matrix.Rotation(an,3,Vector(ax)))@M[:3,:3]; O=np.eye(4); O[:3,:3]=R; O[:3,3]=p; return O
def talwar():
    """the curved sword: a disc on the pommel, a small cross, a plain steel blade; the hand is at z=0, the edge looks to +y"""
    import gun; I=gun.iron('swordsteel',.10,(.46,.46,.47)); B=gun.brass('hilt',True); a=np.linspace(0,2*np.pi,24,endpoint=False); c,q=np.cos(a),np.sin(a); O=[gun.tube('swgrip',[(0,0,-.055),(0,0,-.03),(0,0,0),(0,0,.03),(0,0,.052)],[.0105,.0125,.0138,.0125,.0105],B,20),gun.tube('disc',[(0,0,-.056),(0,0,-.059),(0,0,-.064),(0,0,-.067)],[.012,.031,.031,.010],B,32),gun.tube('pommel',[(0,0,-.066),(0,0,-.074),(0,0,-.082)],[.012,.010,.002],B,16),gun.tube('cross',[(0,-.052,.058),(0,-.046,.058),(0,-.02,.058),(0,0,.058),(0,.02,.058),(0,.046,.058),(0,.052,.058)],[.003,.0095,.0055,.009,.0055,.0095,.003],B,16)]
    S=[]; t=np.linspace(0,1,48); L=.74
    for x in t: w=.0165*np.interp(x,[0,.7,.86,1],[1,.92,.86,.04]); h=.0030*np.interp(x,[0,.9,1],[1,.6,.2]); y=-.105*x**2.0+.010*x; an=math.atan(-2*.105*x/L*1.); yy=w*np.sign(c)*np.abs(c)**1.0; S.append(np.c_[h*q*(np.abs(c)<2)*np.where(c>0,1-np.abs(c)**2*.9,1.),y+yy*math.cos(an),.055+x*L+yy*math.sin(an)*-1])
    O.append(gun.loft('swblade',S,I)); return O
