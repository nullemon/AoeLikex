"""The storm rider's new flag: cloth of bake_fort.py with sleeve and point, on the ramp (T: how the ramp lies)."""
import numpy as np, os, opening_film as F, opening_cloth as OC, bake_fort as B
from mathutils import Matrix
H_=os.path.dirname(os.path.abspath(__file__))
class Show:
    def __init__(s,T):
        import bpy
        s.T=np.array(T); z=np.load(H_+'/flagfort.npz'); s.P=z['P'].astype(float); s.L=float(B.PF['p'])-B.DOWN; nu,nv=B.NU,B.NV; a,b=(nu-1)*3+1,(nv-1)*3+1; fin=lambda q: OC.finer(q.astype(float),nu,nv,3).reshape(-1,3); uv=fin(np.c_[z['uv'],0*z['uv'][:,:1]]); met=fin(z['rest'])[:,[0,2,1]]; M=F.flag_mat(H_+'/redflag.png')
        for b_ in (k for k in M.node_tree.nodes if k.type=='BSDF_PRINCIPLED'): b_.inputs['Coat Weight'].default_value=0.; b_.inputs['Sheen Weight'].default_value=0.; b_.inputs['Specular IOR Level'].default_value=.12
        s.c=F.Mover(F.flat_mesh('flag',s.sheet(0),OC.grid_faces(a,b),M,dict(at=np.c_[uv[:,0],1-uv[:,1],0*uv[:,0]],metre=met))); H=B.HIGH; n,k=120,20
        zz=np.linspace(-B.TOPGAP+.012,-B.TOPGAP-H*.992-.012,n); w=np.arange(k+1)*2*np.pi/k; r=np.full((n,1),.0235)+.0015*np.sin(w*5+zz[:,None]*11); V=np.stack([r*np.cos(w),r*np.sin(w),np.broadcast_to(zz[:,None],r.shape)],-1).reshape(-1,3); v_=np.broadcast_to(((-B.TOPGAP-zz)/H)[:,None],r.shape).ravel(); u_=np.broadcast_to(.006+.012*np.abs(np.sin(w)),r.shape).ravel()
        s.st=[F.flat_mesh('sleeve',V,OC.grid_faces(n,k+1),M,dict(at=np.c_[u_,1-np.clip(v_,0,1),0*u_],metre=np.c_[np.broadcast_to(w*.02,r.shape).ravel(),V[:,2],0*u_]))]
        h=np.array((0,.02,.035,.05,.075,.10,.125,.14,.155,.19,.25,.32,.40,.45))*.38; q=np.array((.030,.034,.027,.030,.052,.058,.048,.026,.020,.040,.052,.036,.014,.002))*.5; P,f,_=F.pipe(np.c_[0*h,0*h,h],q,20); N=F.Mat('fbrass'); N.set(Base_Color='#8f6c30',Metallic=.9,Roughness=.4); s.st.append(F.flat_mesh('knob',P,f,N.m))
    def sheet(s,k): P=OC.finer(s.P[k+1],B.NU,B.NV,3).reshape(-1,3)+[B.VX*k/24,0,0]; return P@s.T[:3,:3].T+s.T[:3,3]
    def to(s,k):
        s.c.to(s.sheet(k),s.sheet(k+1)); U=np.eye(4); U[2,3]=s.L; Q=[s.T@B.pole_f(j/24)@U for j in (k,k+1)]; [F.rail(o,Q) for o in s.st]
