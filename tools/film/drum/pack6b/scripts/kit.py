"""Shoes with a real shape, quilting, spear and shield."""
import bpy, math
import numpy as np
import gun, common, mh, skin, fabric
def quilt(m,per):
    """a padded coat: seams in lozenges, the cloth swells between them"""
    if not per: return
    N=skin.NT(m) if False else None; t=m.node_tree; nd=t.nodes; p=next(n for n in nd if n.type=='BSDF_PRINCIPLED'); old=p.inputs['Normal'].links[0].from_socket
    def math_(op,a,b=None):
        n=nd.new('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: t.links.new(x,n.inputs[i])
        return n.outputs[0]
    u=nd.new('ShaderNodeUVMap'); u.uv_map='UVMap'; s=nd.new('ShaderNodeSeparateXYZ'); t.links.new(u.outputs[0],s.inputs[0]); k=math.pi/per; f=lambda g: math_('POWER',math_('ABSOLUTE',math_('SINE',math_('MULTIPLY',math_('ADD',s.outputs[0],math_('MULTIPLY',s.outputs[1],g)),k))),.5); h=math_('MULTIPLY',f(.8),f(-.8)); b=nd.new('ShaderNodeBump'); b.inputs['Distance'].default_value=.011; b.inputs['Strength'].default_value=.85; t.links.new(h,b.inputs['Height']); t.links.new(old,b.inputs['Normal'])
    for n in nd:
        if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'): t.links.new(b.outputs[0],n.inputs['Normal'])
def sole(v0,S):
    """outline of the foot from the unposed body: heel, ball, tip"""
    b=v0[:13380]; k=(b[:,2]<.09)&((b[:,0]>0)==(S=='L')); p=b[k]; return p
def shoes(v0,C):
    le=gun.leather('shoeleather',C.get('shoe_col',(.15,.055,.026))); so=gun.leather('soleleather',(.055,.030,.018))
    for S in 'LR':
        p=sole(v0,S); heel=p[p[:,1].argmax()]; tip=p[p[:,1].argmin()]; low=p[p[:,2]<.05]; a=heel[:2]; f=tip[:2]-a; ln=np.linalg.norm(f); f/=ln; sd=np.array([-f[1],f[0]]); n=64; R=[]; Q=[]; ss=np.linspace(0,1.10,46)
        mid=[];wid=[]
        for s in ss:
            q=low[np.abs((low[:,:2]-a)@f-min(s,.97)*ln)<.014]; e=(q[:,:2]-a)@sd if len(q) else np.array([0.]); mid.append((e.min()+e.max())/2); wid.append((e.max()-e.min())/2)
        kk=np.ones(7)/7; pad=lambda x: np.convolve(np.r_[[x[0]]*3,x,[x[-1]]*3],kk,'valid'); mid,wid=pad(np.array(mid)),pad(np.array(wid)); wid=np.interp(ss,[0,.03,.12,.5,.72,.88,.97,1.04,1.10],[.012,.024,.034,.040,.049,.040,.024,.009,.003])*np.clip(wid.max()/.049,.9,1.12)
        hgt=np.interp(ss,[0,.03,.10,.22,.36,.50,.70,.86,.97,1.04,1.10],[.030,.058,.078,.094,.092,.076,.055,.043,.032,.018,.007]); lift=np.interp(ss,[0,.9,1.0,1.05,1.10],[0,0,.014,.036,.066]); back_=np.interp(ss,[0,1.04,1.10],[0,0,-.030])
        for s,m,w,h,l,bk in zip(ss,mid,wid,hgt,lift,back_):
            t=np.linspace(0,2*np.pi,n,endpoint=False); c,q=np.cos(t),np.sin(t); x=w*np.sign(c)*np.abs(c)**.80; z=np.where(q>0,.010+(h-.010)*np.abs(q)**.85,.010-.006*np.abs(q)**.5)+l; o=a+f*(s*ln+bk)+sd*m; R.append(np.c_[o+sd[None]*x[:,None],z])
            z2=np.where(q>0,.0125,.0005)+l*.98; Q.append(np.c_[o+sd[None]*(x*1.05+np.sign(x)*.0015)[:,None],z2])
        o=gun.loft('shoe'+S,R,le); q=gun.loft('sole'+S,Q,so)
        # rim of the opening and a sewn line over the instep
        i=[7,9,12,15,18,20]; rim=[]
        o['toe']=1; q['toe']=1; o['ball']=[float(x) for x in np.r_[a+f*.70*ln,0]]; q['ball']=o['ball']
        for g in (o,q):
            V=np.array([v.co[:] for v in g.data.vertices]); w=np.clip(((V[:,:2]-a)@f/ln-.60)/.16,0,1); g.data.attributes.new('toew','FLOAT','POINT').data.foreach_set('value',(w*w*(3-2*w)).astype('f'))
def shield(C):
    """buffalo hide, black with age and dust, scratched; four brass bosses and a rim; outward is +Z"""
    r=C.get('shield_r',.285); hide=gun.leather('hide',C.get('hide',(.050,.022,.013))); be=gun.brass('brass_s',True); bp=gun.brass('brass_sp',False); prof=[]; u=np.linspace(.004,1,40); dome=lambda x: .085*(1-x**2)**1.0*(1-.18*np.exp(-((x-1)/.1)**2)) -.012+.012*np.exp(-((x-.97)/.05)**2); a=np.linspace(0,2*np.pi,96,endpoint=False); rg=lambda x,z: np.c_[x*np.cos(a),x*np.sin(a),np.full(96,z)]
    S=[rg(x*r,dome(x)*r/.285) for x in u]+[rg(r*1.006,-.010)]+[rg(x*r,dome(x)*r/.285-.009) for x in u[::-1]]; O=[gun.loft('shield',S,hide)]
    O.append(gun.tube('rim',np.vstack([rg(r*.995,-.004),rg(r*.995,-.004)[:1]]),.0062,bp if C.get('rimbrass') else hide,12))
    for k in range(4):
        t=math.pi/4+k*math.pi/2+.1; x=.42*r; c=np.array([x*math.cos(t),x*math.sin(t),dome(.42)]); q=[c+[rr*math.cos(z)*0,0,0]+np.c_[rr*np.cos(a),rr*np.sin(a),np.full(96,h)] for z,(rr,h) in enumerate([(.034,.000),(.034,.004),(.028,.0065),(.020,.0085),(.0185,.016),(.012,.022),(.004,.0245)])]; O.append(gun.loft('boss',q,be))
    q=[np.c_[rr*np.cos(a),rr*np.sin(a),np.full(96,dome(0)*1.0+h)] for rr,h in [(.052,-.003),(.052,.003),(.044,.006),(.030,.010),(.012,.013),(.004,.0135)]]; O.append(gun.loft('boss',q,be) if C.get('midboss') else O[-1]); O=list(dict.fromkeys(O))
    # arm straps inside
    sl=gun.leather('strapl',(.12,.06,.03)); O.append(gun.tube('grip',gun.spline([(-.062,.185,.018),(-.05,.186,-.03),(-.02,.188,-.070),(.02,.188,-.070),(.05,.186,-.03),(.062,.185,.018)],40),.0085,sl,12)); O.append(gun.tube('armstrap',gun.spline([(-.072,-.05,.035),(-.066,-.05,-.055),(-.035,-.05,-.118),(.035,-.05,-.118),(.066,-.05,-.055),(.072,-.05,.035)],40),.0075,sl,12))
    return O
def spear(C):
    """ash pole about 2.5 m, iron leaf blade with a rib, socket, brass ring, a red horse-hair tassel; the hand is at z=0"""
    W=gun.wood(); I=gun.iron('blade',C.get('rust',.35),(.36,.35,.34)); D=gun.iron('socketiron',.6); hand=C.get('hand',1.08); top=C.get('spear',2.45)-hand; z=np.linspace(-hand+.02,top,60); wob=.003*np.sin(z*4+C.get('seed',1)); O=[gun.tube('pole',np.c_[wob,wob*.6,z],np.interp(z,[-hand,top],[.0152,.0118]),W,20)]
    O.append(gun.tube('butt',[(0,0,-hand+.10),(0,0,-hand+.095),(0,0,-hand+.03),(0,0,-hand-.0)],[.0155,.0172,.0135,.003],D,16)); t=np.linspace(0,1,34); wd=C.get('blade_w',.029)*np.interp(t,[0,.06,.22,.36,.7,1],[.34,.40,.86,1,.62,.02]); th=.0072*np.interp(t,[0,.2,.9,1],[1,.8,.45,.1]); L=C.get('blade',.30); S=[]
    for x,w,h in zip(t,wd,th):
        a=np.linspace(0,2*np.pi,24,endpoint=False); c,s=np.cos(a),np.sin(a); S.append(np.c_[w*np.sign(c)*np.abs(c)**1.3,h*np.sign(s)*np.abs(s)**1.9,np.full(24,top+.10+x*L)])
    O.append(gun.loft('blade',S,I)); O.append(gun.tube('socket',[(0,0,top-.05),(0,0,top-.045),(0,0,top+.04),(0,0,top+.11)],[.0135,.0150,.0128,.0078],D,18)); O.append(gun.tube('ring',[(0,0,top-.058),(0,0,top-.054),(0,0,top-.044),(0,0,top-.040)],[.0140,.0172,.0172,.0140],gun.brass('brass_r',True),20))
    import hair
    rng=np.random.default_rng(3); n=1500; a=rng.uniform(0,6.28,n); P=np.zeros((n,9,3)); ln=rng.uniform(.07,.125,n); q=np.linspace(0,1,9)
    for j,x in enumerate(q): R=.013+.026*np.sin(x*2.3)*rng.uniform(.4,1.1,n); P[:,j]=np.c_[R*np.cos(a+.25*x),R*np.sin(a+.25*x),top-.052-x*ln]
    N=skin.NT(bpy.data.materials.new('tassel')); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':C.get('tassel',(.26,.022,.014)),'Roughness':.6})); O.append(hair.curves('tassel',P,.00055,N.m,.4)); return O
def arms(C,sc):
    for nm,O in (('shield',shield(C)),('spear',spear(C))):
        for o in O: o['rigid']=nm
