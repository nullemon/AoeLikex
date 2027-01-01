"""The loose end of the turban, new: it comes out from UNDER the lowest roll at the back of the head, hangs free past the neck, lies on the collar and the back, in a few broad soft folds, with a slanting, slightly frayed hem.
mend(collection): hides the old 'necktail' (it began on the skin of the neck, in stiff cords) and hangs the new one in its place."""
import bpy, math, zlib, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import fabric
def co(o,M):
    n=len(o.data.vertices); V=np.empty(n*3,'f'); o.data.vertices.foreach_get('co',V); M=np.array(M); return V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
TIME=None      # film second: then the end lives in the morning wind, hangs in softer folds and is of the same cloth as the turban (scene6c)
def mend(c,W,ln=.27,w=.088):
    O=[o for o in c.all_objects if o.type=='MESH']; old=[o for o in O if o.name.startswith('necktail')]
    if not old: return None
    old=old[0]; who=zlib.crc32(old.data.materials[0].name.encode()+str(len(O)).encode()); rng=np.random.default_rng(who%9999); N=co(old,W(old)); T=np.concatenate([co(o,W(o)) for o in O if o.name.startswith(('wind','crown'))]); mid=(T.min(0)+T.max(0))/2
    b=N[:800].mean(0)-mid; b[2]=0; b/=np.linalg.norm(b); s=np.cross(b,[0,0,1.]); s0=float((N[:800]-mid).mean(0)@s); D=(T-mid)@b; S=(T-mid)@s; Z=T[:,2]; k=(np.abs(S-s0)<.030)&(D>0); rim=float(np.percentile(Z[k],1)); low=k&(Z<rim+.030); dr=float(np.percentile(D[low],60))
    body=[o for o in O if o.name.startswith(('fin_coat','collar','baldric'))]; tr=[]
    for o in body: o.data.calc_loop_triangles(); tr.append(BVHTree.FromPolygons(co(o,W(o)).tolist(),[list(t.vertices) for t in o.data.loop_triangles]))
    def behind(p):      # how far back the clothes stand here
        r=[h[0] for t in tr for h in [t.ray_cast(Vector(p+b*(.40)),Vector(-b),.55)] if h[0] is not None]; return max([(np.array(q)-mid)@b for q in r],default=-1.)
    if TIME is not None and c.name.startswith('man_youth'): s0-=.016      # covers the dark fold at the neck of the white coat
    m,n=120,64; t=np.linspace(0,1,m); x=np.linspace(-1,1,n); up=.034; z=rim+up-t*(ln+up); below=np.clip((rim-z)/ln,0,1)
    lie=np.array([max(behind(mid+s*(s0+dx)+np.array([0,0,zz-mid[2]])) for dx in (-.03,0,.03)) for zz in z]); lie[z>rim-.02]=-1.
    d=np.maximum(dr-.016+0*z,-1); d=np.where(z<rim,np.maximum(d-.030*sm(below/.30),lie+.010),d); g=np.hanning(23); g/=g.sum(); q=np.convolve(np.r_[[d[0]]*11,d,[d[-1]]*11],g,'valid'); d=np.where(z<rim,np.maximum(q,lie+.008),q)
    fo=fabric.folds(rng,m,n,1.25,1.0,.50); f2=fabric.folds(rng,m,n,2.6,1.0,.6); G=fabric.Noise1(rng,4); wide=np.interp(below,[0,.06,.35,1],[.62,.60,.80,1.])*w*.5; ph=G(t*2.6)*1.1; P=np.zeros((m,n,3)); amp=np.interp(below,[0,.1,.5,1],[.008,.012,.014,.011])
    for i in range(m):
        xx=x+.10*np.sin(x*3.1+ph[i]); off=s0+.006*np.sin(t[i]*2.6+who%7)+wide[i]*xx; h=amp[i]*(.55+.55*np.sign(np.cos(xx*4.6+1.6*ph[i]))*np.abs(np.cos(xx*4.6+1.6*ph[i]))**.8+.30*np.cos(xx*9.7-2.3*ph[i]+1.)*(.5+.5*below[i]))+.0035*f2[i]*(below[i]>0); h-=(.008-.005*below[i])*np.abs(x)**5; h=h*(1-.45*sm((below[i]-.75)/.25))      # edges turn in
        zz=z[i]-below[i]**3*(.007*x+.003*np.cos(x*5.+1.)-.010*np.abs(x)**6+.002*G(np.array([1.3+x*.9]).ravel())[:n])
        P[i]=mid+b*(d[i]+h)[:,None]+s*off[:,None]; P[i,:,2]=zz
    for i in range(0,m):      # no point inside the coat
        if z[i]<rim-.02:
            for j in range(0,n,3):
                e=behind(P[i,j]-b*((P[i,j]-mid)@b)+b*0)+.004; cur=(P[i,j]-mid)@b
                if e>cur: P[i,max(0,j-1):j+2]+=b*(e-cur)
    stuff=old.data.materials[0]
    if TIME is not None:
        ph0=(who%97)*.7; B=below[:,None]; X_=x[None,:]; gust=.55+.45*math.sin(.9*TIME+ph0)
        out=(.016*B**1.3*(1+np.sin(2.3*TIME+ph0-3.2*B+.5*X_))*gust+.010*B*np.maximum(0,np.sin(X_*2.2+ph0+2.6*B-1.7*TIME))+.006*np.sin(X_*6.+2.*B+ph0)*np.clip(B*3,0,1)); side=.020*B**1.6*np.sin(1.7*TIME+ph0*1.3-1.5*B)+.006*B*np.sin(4.1*TIME+ph0-4*B)-.10*w*X_*np.sin(B*3.1)*.9
        P=P+b*(out+.0045*np.abs(X_)**5*np.clip(B*4,0,1))[:,:,None]+s*side[:,:,None]; P[:,:,2]+=.030*B**2*(out/.05)*.6
        q=[u.data.materials[0] for u in O if u.name.startswith('wind') and u.data.materials]; stuff=q[0] if q else stuff
    o=fabric.band_mesh('turbanend',P,.13,stuff,False); [u.objects.unlink(o) for u in list(o.users_collection)]; old.users_collection[0].objects.link(o); md=o.modifiers.new('thick','SOLIDIFY'); md.thickness=.0011; old.hide_render=True; old.hide_viewport=True
    print('turban end',c.name,'rim',round(rim,3),'hangs',round(float(z[-1]),3),'body parts',[q.name for q in body]); return o
