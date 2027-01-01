"""The upper part of the trousers. In the clothes of these men the trousers are two tubes that end 13 cm below the hip; standing men hide that under the skirt, a running man does not. Seat(actor) lays the same cloth over hip and thighs, on his own body, and lets the tubes run into it."""
import bpy, numpy as np, clay, common, move, cloth
LOW,HIGH,OFF=.62,1.03,.021
def normals(v,F):
    N=np.zeros_like(v)
    for k in (3,4):
        f=np.array([x for x in F if len(x)==k]); 
        if len(f): n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,-1]]-v[f[:,1]]); [np.add.at(N,f[:,i],n) for i in range(k)]
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
class Seat:
    def __init__(s,A):
        from scipy.spatial import cKDTree
        s.A=A; s.o,s.j=next(x for x in A.cl if x[0].name.split('.')[0]=='fin_trousers'); v=np.asarray(A.rig.v[:13380],float); F=[list(f) for f in clay.faces()]; hip=cloth.J(np.asarray(A.rig.v,float),'l-knee')[2]; in_=(np.abs(v[:,0])<.25)&(v[:,2]>hip+.10)&(v[:,2]<HIGH); F=[f for f in F if all(in_[i] for i in f)]
        N=normals(v,[list(f) for f in clay.faces()]); s.ix=np.unique(np.concatenate([np.array(f) for f in F])); new=np.full(len(v),-1); new[s.ix]=np.arange(len(s.ix)); G=[[int(new[i]) for i in f] for f in F]
        R0=cloth.coords(s.o).astype(float); q=np.zeros(len(R0)*3,'f'); s.o.data.attributes['rest'].data.foreach_get('vector',q); top=q.reshape(-1,3)[:,2].max(); s.top=top
        out=OFF*(.25+.75*ease((v[:,2]-(top-.16))/.13)); s.R=(v+N*out[:,None])[s.ix]; e=np.array([(f[i],f[(i+1)%len(f)]) for f in G for i in range(len(f))]); mid=v[s.ix,0]
        for _ in range(6): a=np.zeros_like(s.R); c=np.zeros(len(a)); np.add.at(a,e[:,0],s.R[e[:,1]]); np.add.at(c,e[:,0],1); np.add.at(a,e[:,1],s.R[e[:,0]]); np.add.at(c,e[:,1],1); lim=np.abs(v[s.ix,0])<.20; s.R=np.where(lim[:,None],.5*s.R+.5*a/np.maximum(c,1)[:,None],s.R); d=((s.R-v[s.ix])*N[s.ix]).sum(1); s.R+=N[s.ix]*np.maximum(out[s.ix]*.7-d,0)[:,None]      # cloth does not show every muscle
        me=bpy.data.meshes.new('seat'); me.from_pydata(s.R.tolist(),[],G); me.shade_smooth(); [me.materials.append(m) for m in s.o.data.materials]
        x=s.R; at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',v[s.ix].astype('f').ravel())
        m0=s.o.data; n=len(m0.loops); uv=np.zeros(n*2,'f'); m0.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(n,'i'); m0.loops.foreach_get('vertex_index',li); du=np.abs(uv[1:]-uv[:-1]); dx=np.linalg.norm(R0[li[1:]]-R0[li[:-1]],axis=1); ku=[np.median((du[:,i]/np.maximum(dx,1e-6))[(du[:,i]>du[:,1-i]*3)&(dx>1e-4)]) for i in (0,1)]
        cx=np.sign(mid)*.09; ang=np.arctan2(x[:,1],(x[:,0]-cx)*np.sign(mid+1e-9)); W=np.c_[ang*.09*ku[0],x[:,2]*ku[1]]; l2=np.concatenate([np.array(f) for f in G]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',W[l2].astype('f').ravel())
        s.me=me; s.ob=bpy.data.objects.new('seat',me); A.col.objects.link(s.ob); sub=s.ob.modifiers.new('s','SUBSURF'); sub.levels=sub.render_levels=1; s.vel=me.attributes.new('velocity','FLOAT_VECTOR','POINT'); s.i,s.w=A.rig.idx[s.ix],A.rig.w[s.ix]
        # the last hand's breadth of the tubes lies down on the seat
        z=q.reshape(-1,3)[:,2]; s.k=ease((z-(top-.14))/.12); t=cKDTree(v); d,ix=t.query(R0,k=6); w=1/(d+.004)**2; w/=w.sum(1)[:,None]; B=(v[ix]*w[:,:,None]).sum(1); M=(N[ix]*w[:,:,None]).sum(1); M/=np.linalg.norm(M,axis=1)[:,None]; h=((R0-B)*M).sum(1); s.R1=R0+M*((OFF*.9-h))[:,None]
        D=np.zeros((len(R0),len(A.rig.names)),'f'); r=np.arange(len(R0))
        for a in range(6):
            for b in range(A.rig.idx.shape[1]): np.add.at(D,(r,A.rig.idx[ix[:,a],b]),w[:,a]*A.rig.w[ix[:,a],b])
        s.ti=np.argsort(-D,1)[:,:6]; s.tw=np.take_along_axis(D,s.ti,1); s.tw/=s.tw.sum(1)[:,None]
        s.left=q.reshape(-1,3)[:,0]>0; s.sleft=v[s.ix,0]>0
    def within(s,Y,G,T,left):
        """above the knee the trousers stay inside the room that the skirt's solver keeps free (cast.py, LG), so no thigh looks through a coat"""
        I=s.A.rig.i; J=lambda b: move.qmat(G[I[b]])@s.A.rig.H[I[b]]+T[I[b]]; Y=np.array(Y,float)
        for S_,m in (('L',left),('R',~left)):
            a,b=J('upperleg01.'+S_),J('lowerleg01.'+S_); ab=b-a; t=((Y[m]-a)@ab/(ab@ab))[:,None]; c=a+t*ab; d=Y[m]-c; l=np.linalg.norm(d,axis=1)[:,None]; R=(.112*(1-t)+.076*t)*.95; k=ease((t-.05)/.20)*(1-ease((t-.90)/.25)); Y[m]=c+d*(1-k+k*np.minimum(1,R/np.maximum(l,1e-6)))
        return Y
    def tubes(s,Y,G,T): return s.within(Y*(1-s.k[:,None])+s.A.rig.skin(s.R1,G,T,s.ti,s.tw)*s.k[:,None],G,T,s.left)
    def put(s,t,blur):
        f=lambda t: (lambda p: s.within(s.A.rig.skin(s.R,p[2],p[3],s.i,s.w),p[2],p[3],s.sleft))(s.A.pose(t)); s.me.vertices.foreach_set('co',f(t).astype('f').ravel()); h=.25/24
        s.vel.data.foreach_set('vector',((f(t+h)-f(t-h))*2*(1 if blur else 0)).astype('f').ravel()); s.me.update()
