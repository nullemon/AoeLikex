"""The brown horse of the young rider, head and neck, finished.   python horse_full.py [fineness]  -> <tmp>/horse.blend (collection 'horse', poll at the origin)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline, PchipInterpolator
import common, horse, hair, gun, fabric
from horse import hp,U,F,X,K,NK,PROF,EYE
from skin import NT
def arr(o):
    me=o.data; me.calc_loop_triangles(); n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); T=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); return P.reshape(-1,3),N.reshape(-1,3),T.reshape(-1,3)
def apply(o):
    m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=m; m.shade_smooth(); return o
def hide(name,eye=False):
    N=NT(bpy.data.materials.new(name)); g=N.attr('tone').outputs['Fac']; w=N.attr('white').outputs['Fac']; P=N.add('ShaderNodeTexCoord').outputs[3]; n=N.noise(P,14,6,.6); n2=N.noise(P,900,3,.6); n3=N.noise(P,260,5,.65)
    c=N.mix(N.rng(n,.35,.65),(.150,.055,.021),(.235,.092,.036)); c=N.mix(g,c,(.017,.013,.012)); c=N.mix(w,c,(.50,.45,.40)); c=N.mix(N.math('MULTIPLY',N.rng(n3,.45,.7),.4),c,N.mix(.5,c,(.24,.17,.11)))
    N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.math('ADD',.42,N.math('MULTIPLY',n3,.3)),'Normal':N.bump(N.math('ADD',N.math('MULTIPLY',n3,.7),N.math('MULTIPLY',n2,.3)),.0004,.5),'Sheen Weight':.15,'Specular IOR Level':.4})); return N.m
def main(h):
    t0=time.time(); common.reset(); rng=np.random.default_rng(7); hm=hide('hide'); cache=common.TMP+'horse_%g.npz'%h
    if os.path.exists(cache): z=np.load(cache); me=bpy.data.meshes.new('horse'); me.from_pydata(z['V'].tolist(),[],z['Q'].tolist()); me.shade_smooth(); o=common.link(bpy.data.objects.new('horse',me))
    else:
        o=apply(horse.mesh(h)); V=arr(o)[0]; Q=np.zeros(len(o.data.polygons)*4,int); o.data.polygons.foreach_get('vertices',Q); np.savez_compressed(cache,V=V.astype('f'),Q=Q.reshape(-1,4))
    A_,B_,_=arr(o); k_=np.abs(A_[:,1]-.25)<.1
    if (B_[k_,0]*A_[k_,0]).mean()<0: o.data.flip_normals(); print('turned the skin outwards')
    o.data.materials.clear(); o.data.materials.append(hm); ears=[apply(horse.ear(s,hm)) for s in (1,-1)]; print('skin',len(o.data.vertices),round(time.time()-t0),flush=True)
    P,N,T=arr(o); s,f,y=P@U/K,P@F/K,P[:,0]/K; ay=np.abs(y); g=lambda x,a,b: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    headzone=g(s,-.02,.02)*(f>-.13)
    def tone(s,f,ay): 
        e=np.sqrt(((s-EYE['s'])/.030)**2+((f-EYE['f'])/.022)**2); return np.clip(g(s,.27,.375)+.85*(1-g(e,.55,1.25))*(ay>.03),0,1)
    tn=tone(s,f,ay)*headzone; wob=.004*np.sin(s*420+3*np.sin(f*300))+.003*np.sin(y*600+1); wh=(1-g(np.sqrt((y/.019)**2+((s-.130+wob)/.036)**2),.75,1.0))*(f>.03)*headzone
    for q,t_,w_ in [(o,tn,wh)]+[(e,np.interp(np.arange(len(e.data.vertices))/len(e.data.vertices),[0,.7,1],[.25,.4,1]),None) for e in ears]:
        for nm,a in (('tone',t_),('white',w_ if w_ is not None else 0*t_)): q.data.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,'f'))
    # ---- coat: short hairs that lie down the face and back along the neck
    tree=BVHTree.FromPolygons(P.tolist(),T.tolist()); D=(P,N,P,T); er=np.linalg.norm(np.c_[s-EYE['s'],f-EYE['f']],axis=1); mask=(P[:,1]<.52)*(er>.0125)*np.where(s>.35,.35,1.)*np.where(P[:,1]>.30,.45,1.); n=int(float(os.environ.get('FUR',420000))); r,nn,_=hair.sample(D,mask+1e-6,n,rng); rs,rf,ry=r@U/K,r@F/K,np.abs(r[:,0])/K
    k=(g(rs,-.03,.05)*(rf>-.15))[:,None]; back=np.array([0,.62,-.78]); fl=U*k+back*(1-k)+np.c_[np.sign(r[:,0])*.35*g(rs,.0,.10)*(1-g(rs,.16,.30)),0*rs,0*rs]; fl=fl+.22*np.c_[np.sin(r[:,1]*21+r[:,2]*13),np.sin(r[:,2]*17+r[:,0]*30),np.cos(r[:,1]*19)]; fl=hair.norm(fl-nn*(fl*nn).sum(1)[:,None]); ln=np.interp(rs,[-.05,.05,.25,.36,.40],[.0095,.0070,.0055,.0028,.0018])*rng.uniform(.65,1.25,n); Q=hair.grow(r,nn,fl,ln,rng,5,.24,.05)
    to=tone(rs,rf,ry)*k[:,0]; w2=(np.sqrt((r[:,0]/K/.019)**2+((rs-.130+.004*np.sin(rs*420+3*np.sin(rf*300)))/.036)**2)<rng.uniform(.8,1.05,n))&(rf>.03)&(rs>0); dk=(~w2)&(rng.random(n)<to); mid=(~w2)&(~dk)&(rng.random(n)<.30)
    M=dict(b=hair.hairmat('coat_b',.58,.80,.30,.10),m=hair.hairmat('coat_m',.76,.74,.32,.10),d=hair.hairmat('coat_d',.975,.4,.34,.05),w=hair.hairmat('coat_w',.05,.2,.35,.1)); rad=rng.uniform(.000050,.000085,n)
    for q,sel in (('w',w2),('d',dk),('m',mid),('b',~(w2|dk|mid))): hair.curves('fur_'+q,Q[sel],rad[sel],M[q],.2)
    for i,e in enumerate(ears):
        p,m_,t_=arr(e); r,nn,_=hair.sample((p,m_,p,t_),np.ones(len(p)),16000,rng); up=np.tile(F*.6-U*.8,(len(r),1)); up=hair.norm(up-nn*(up*nn).sum(1)[:,None]); hair.curves('earfur%d'%i,hair.grow(r,nn,up,rng.uniform(.004,.009,len(r)),rng,5,.25,.06),.00007,M['m'],.2)
    rn2=np.random.default_rng(77)
    for i,(sg,e) in enumerate(zip((1,-1),ears)):      # soft hair closes the root of the ear, on the head and on the ear itself
        b0=np.array(hp(.012,.052,sg*.030)); eu=F*.55-U*.83; eu=eu/np.linalg.norm(eu); w_=np.exp(-((np.linalg.norm(D[0]-b0,axis=1)-.022)/.010)**2)+1e-9; r,nn,_=hair.sample(D,w_,6500,rn2); dd=hair.norm(eu*.9+nn*.5+rn2.normal(0,.13,(len(r),3))); hair.curves('rootfur%d'%i,hair.grow(r,nn,dd,rn2.uniform(.012,.026,len(r)),rn2,7,.35,.06),.00007,M['b' if i else 'b'],.2)
        p,m_,t_=arr(e); h=(p-p.min(0))@eu*0+(p-b0)@eu; w_=np.exp(-(np.maximum(0,h)/.016)**2)+1e-9; r,nn,_=hair.sample((p,m_,p,t_),w_,5000,rn2); dd=hair.norm(-eu*.85+nn*.55+rn2.normal(0,.13,(len(r),3))); hair.curves('earfur%d'%i,hair.grow(r,nn,dd,rn2.uniform(.010,.022,len(r)),rn2,7,.35,.06),.00007,M['m'],.2)
    print('coat',round(time.time()-t0),flush=True)
    # ---- mane: locks that fall over the crest to his left side
    a=np.array([(c[0],c[1],w,d) for c,w,d in NK]); cs=CubicSpline(np.linspace(0,1,len(NK)),a); tt=np.linspace(0,1,1200); G=cs(tt); C=np.c_[0*tt,-G[:,0],G[:,1]]*K; dv=np.gradient(C,axis=0); dv/=np.linalg.norm(dv,axis=1)[:,None]; cr=np.cross(dv,X); cr*=np.sign(cr[:,2:3]); kd=cKDTree(C[:,1:]); m,k=26000,22; lock=rng.integers(0,330,m); lt=np.sort(rng.uniform(.035,.74,330)); tr=np.clip(lt[lock]+rng.normal(0,.0045,m),.02,.8); i=(tr*1199).astype(int); L=rng.uniform(.17,.30,330)[lock]*rng.uniform(.72,1.06,m); ph=rng.uniform(0,6.28,330)[lock]; am=rng.uniform(.003,.013,330)[lock]; sw=rng.normal(0,.055,330)[lock]; th=rng.uniform(.002,.022,m); base=C[i]+cr[i]*(G[i,3]*K-.004)[:,None]; base[:,0]+=rng.normal(0,.006,m); R=np.zeros((m,k,3)); u=np.linspace(0,1,k)
    for j,x in enumerate(u):
        d=np.maximum(0,x-.10)/.90*L; p=base.copy(); p[:,2]-=d*.97; p[:,1]+=d*(.10+sw)+am*np.sin(x*5+ph)+rng.normal(0,.0015,m)*x; q=kd.query(p[:,1:])[1]; e=((p-C[q])*cr[q]).sum(1); hh=G[q,3]*K; w=G[q,2]*K*(1-.42*np.clip(e/hh,0,1)**1.6)*np.sqrt(np.clip(1-(np.minimum(e,hh)/hh)**2,0,1)); on=g(np.full(m,x),.0,.22); R[:,j]=p; R[:,j,0]=base[:,0]*(1-on)+(w+.006+th*(.35+.65*min(1,x*2)))*on; R[:,j]+=cr[i]*(.020*np.sin(math.pi*min(1,x/.22)))[None].T if x<.22 else 0
    MM=hair.hairmat('mane',.985,.35,.30,.05); hair.curves('mane',R,rng.uniform(.00006,.00010,m),MM,.35)
    # forelock between the ears, down over the forehead
    m=4200; nl=34; lock=rng.integers(0,nl,m); y0=rng.normal(0,.010,nl)[lock]+rng.normal(0,.0018,m); y1=rng.normal(.010,.021,nl)[lock]+rng.normal(0,.0035,m); L=rng.uniform(.075,.125,nl)[lock]*rng.uniform(.75,1.05,m); top=PchipInterpolator(PROF[:,0],PROF[:,1]); wd=PchipInterpolator(PROF[:,0],PROF[:,3]); s0=-.012+rng.normal(0,.006,m); R=np.zeros((m,k,3)); th=rng.uniform(.002,.010,m); ph=rng.uniform(0,6.28,nl)[lock]
    for j,x in enumerate(u): ss=s0+L*x; yy=y0+(y1-y0)*x**.8+.004*np.sin(x*6+ph)*x; f_=top(np.clip(ss,-.03,.3))-.012*(yy/wd(np.clip(ss,-.02,.3))*1.0)**2-.9*np.abs(yy)**2/.05+.004+th+.016*np.sin(math.pi*min(1,x*2.2))*(x<.4545)+.006*x; R[:,j]=hp(ss,f_,yy)
    hair.curves('forelock',R,rng.uniform(.00006,.00010,m),MM,.35)
    # ---- eye, lashes, a few feelers on the nose
    E=NT(bpy.data.materials.new('horse_eye')); c=E.add('ShaderNodeTexCoord').outputs[3]; q=E.scale(c,(1,1,1)); n_=E.noise(q,220,4,.6); E.out(E.add('ShaderNodeBsdfPrincipled',{'Base Color':E.mix(E.rng(n_,.35,.65),(.010,.0045,.002),(.034,.013,.005)),'Roughness':.22,'Coat Weight':1,'Coat Roughness':.015,'Coat IOR':1.45}))
    for sg in (1,-1):
        c,r_=horse.eyeat(sg); bpy.ops.mesh.primitive_uv_sphere_add(radius=r_*.992,location=tuple(c),segments=128,ring_count=64); b=bpy.context.object; b.name='horse_eye'; b.data.shade_smooth(); b.data.materials.append(E.m)
        m=170; u_=rng.uniform(-.92,.80,m); es2=u_*.0160; ef2=.0082*np.sqrt(1-u_**2)*(1-.10*u_)+.0008; es=es2*.92-ef2*.38; ef=es2*.38+ef2*.92; r1=np.array([hp(EYE['s']+a_,EYE['f']+b_,sg*(EYE['y']-.0105+math.sqrt(max(1e-6,(EYE['r']+.0030)**2-a_*a_-b_*b_)))) for a_,b_ in zip(es,ef)]); dd=hair.norm(np.tile(X*sg*.9+U*.18+F*.05,(m,1))+rng.normal(0,.12,(m,3))); hair.curves('lash',hair.grow(r1,dd,hair.norm(dd-F*.75+U*.35),rng.uniform(.010,.021,m),rng,9,.8,.02),.00008,MM,.2)
    w=((s>.345)&(s<.40)&(f<.01)).astype(float)+1e-9; r,nn,_=hair.sample(D,w,75,rng); hair.curves('feelers',hair.grow(r,nn,hair.norm(nn*.6+U*.8+rng.normal(0,.2,(75,3))),rng.uniform(.012,.035,75),rng,8,.8,.02),.00007,MM,.2)
    # ---- bridle
    le=gun.leather('bridle',(.135,.022,.013)); br=gun.brass('hbrass',True); bp=gun.brass('hbrassp',False); th=fabric.cotton('hthread',(.60,.47,.28),dust=.1,trans=0,weave=.0004)
    def ray(a,d): h=tree.ray_cast(Vector(a),Vector(d)); return (np.array(h[0]),np.array(h[1])) if h[0] is not None else None
    def strap(name,pts,w=.021,closed=False,sm=5):
        A=np.array([p[0] for p in pts]); B=np.array([p[1] for p in pts]); ker=np.ones(7)/7
        for _ in range(sm):
            for Z in (A,B):
                for c_ in range(3): 
                    if closed: Z[:,c_]=np.convolve(np.r_[Z[-3:,c_],Z[:,c_],Z[:3,c_]],ker,'valid')
                    else: Z[3:-3,c_]=np.convolve(Z[:,c_],ker,'valid')
        B/=np.linalg.norm(B,axis=1)[:,None]; fabric.ribbon(name,A,B,w,.0034,le,off=.0042,closed=closed,nu=13); tg=np.gradient(A,axis=0); bt=np.cross(B,tg); bt/=np.linalg.norm(bt,axis=1)[:,None]
        for q_ in (-1,1): fabric.stitches(name+'st',A+bt*q_*(w*.5-.0032),B,th,step=.0055,ln=.0036,off=.0078,r=.00036)
        return A,B
    def ringpath(sfun,cf,n=220):
        out=[]
        for an in np.linspace(0,2*np.pi,n,endpoint=False):
            df,dy=math.cos(an),math.sin(an); s_=sfun(df); o_=hp(s_,cf,0); d_=F*df+X*dy; h=ray(o_+d_*.40,-d_)
            if h: out.append(h)
        return out
    def sidepath(pts,sg,n=90):
        c_=CubicSpline(np.linspace(0,1,len(pts)),np.array(pts))(np.linspace(0,1,n)); return [x for x in (ray(hp(a_,b_,sg*.25),-X*sg) for a_,b_ in c_) if x]
    strap('noseband',ringpath(lambda c_:.232+.012*(1-c_)/2,.000),.024,True)
    A=[ray(hp(.030+(1-math.cos(a_))*.022,.0,0)+(F*math.cos(a_)+X*math.sin(a_))*.4,-(F*math.cos(a_)+X*math.sin(a_))) for a_ in np.linspace(-1.60,1.60,130)]; strap('browband',[q for q in A if q],.022); ends=[]      # from rosette to rosette; ends=[]
    for sg in (1,-1):
        q=sidepath([(.234,-.010),(.17,-.020),(.10,-.018),(.045,.004),(.004,.012),(-.020,.030)],sg); Aq,Bq=strap('cheek',q,.020); ends.append((Aq,Bq))
        q=sidepath([(-.012,.024),(.020,-.035),(.040,-.085),(.050,-.118)],sg); strap('throat',q,.015)
        q=sidepath([(.240,-.012),(.285,-.016),(.318,-.020)],sg,40); strap('bitstrap',q,.017)
        # brass: rosettes at the crossings, buckle, bit ring
        def disk(p,nn_,r_,m_=br,nm='rosette'):
            a_=np.linspace(0,2*np.pi,64,endpoint=False); x_=np.cross(nn_,U); x_/=np.linalg.norm(x_); y_=np.cross(nn_,x_); gun.loft(nm,[p+nn_*(z_+.0065)+(np.cos(a_)[:,None]*x_+np.sin(a_)[:,None]*y_)*q_*(1+(.05*np.cos(a_*12) if q_>r_*.8 else 0*a_)[:,None]) for q_,z_ in ((r_,0),(r_,.0025),(r_*.86,.0040),(r_*.62,.0040),(r_*.50,.0075),(r_*.25,.0098),(r_*.02,.0102))],m_)
        for (s_,f_,r_) in ((.050,.004,.0185),(.235,-.010,.0150)): h=ray(hp(s_,f_,sg*.25),-X*sg); disk(h[0],h[1],r_)
        h=ray(hp(.324,-.0215,sg*.25),-X*sg); p=h[0]+h[1]*.010; a_=np.linspace(0,2*np.pi,72); e1=U; e2=F; rg=p+(np.cos(a_)[:,None]*e1+np.sin(a_)[:,None]*e2)*.026; gun.tube('bitring',rg,.0036,gun.iron('bit',.25,(.34,.33,.32)),14)
        # rein: hangs from the ring in a loose bow and goes back over the neck
        b0=p-F*.024; z_=np.array([b0,b0+[sg*.012,.10,-.11],b0+[sg*.050,.28,-.16],b0+[sg*.095,.47,-.07]]+([b0+[sg*.070,.68,.10]] if sg<0 else [b0+[sg*.092,.68,-.075],b0+[sg*.090,.90,-.070]])); c_=gun.spline(z_,150); on=False; out_=[]
        for q_ in c_:       # where it meets the neck it lies on it, up to the mane
            h_=ray(q_+np.array([sg*.5,0,0]),np.array([-sg*1.,0,0]))
            if h_ and q_[1]>b0[1]+.12 and sg*q_[0]<sg*h_[0][0]+.0065: q_=np.array([h_[0][0]+sg*.0065,q_[1],q_[2]]); on=True
            elif on and not h_: break
            out_.append(q_)
        c_=np.array(out_)
        for _ in range(6): c_[2:-2]=(c_[:-4]+c_[1:-3]+c_[2:-2]+c_[3:-1]+c_[4:])/5; nn_=np.cross(np.gradient(c_,axis=0),[0,0,1.]); nn_=np.tile([sg*1.,0,0],(len(c_),1)); fabric.ribbon('rein',c_,nn_,.017,.0032,le,off=0,nu=9)
    h=ray(hp(.052,.25,0),-F); disk(h[0],h[1],.021); poll=[ray(hp(-.020,.0,0)+np.cross(X,U)*0+(F*math.cos(a_)+X*math.sin(a_))*.4,-(F*math.cos(a_)+X*math.sin(a_))) for a_ in np.linspace(-1.35,1.35,70)]; strap('headstall',[x for x in poll if x],.022)
    print('bridle',round(time.time()-t0),flush=True)
    c=bpy.data.collections.new('horse'); sc=bpy.context.scene; sc.collection.children.link(c)
    for q in list(sc.collection.objects): c.objects.link(q); sc.collection.objects.unlink(q)
    bpy.ops.wm.save_as_mainfile(filepath=common.TMP+'horse.blend',compress=True); print('saved',round(time.time()-t0))
if __name__=='__main__': main(float(sys.argv[1]) if len(sys.argv)>1 else .0019)
