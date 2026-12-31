"""python one_clay.py out_folder size views picture picture ... : clay of the one drum, seen by the film (f), from the front (a), from the side (b); prints how far a fist misses and what comes near what"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, numpy as np
from mathutils import Vector
import common, mh, men, body, d_pose, grip, swing, scene1, strong
d,w,V=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.makedirs(d,exist_ok=True); common.TMP=''; common.reset(); strong.on(); scene1.day.flanks(); v=mh.shape(**men.MEN['drummer']['shape']); bo,L=body.make(v,common.plain('clay',(.45,.3,.22))); arm,W=body.armature(v); body.bind(bo,arm,W); common.testlight(); m2=common.plain('st',(.10,.05,.03))
c=Vector((0,d_pose.DR['y'],d_pose.DR['z']))
for r,h,z,m in ((d_pose.DR['r'],.10,-.05,common.plain('hd',(.55,.42,.28))),(d_pose.DR['r']*.97,.5,-.36,common.plain('dr',(.35,.17,.08)))): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=c+d_pose.DR['n']*z,vertices=96,rotation=Vector((0,0,1)).rotation_difference(d_pose.DR['n']).to_euler()); bpy.context.object.data.materials.append(m)
def sd(p,q,a,b):
    A=p+(q-p)*np.linspace(0,1,40)[:,None]; B=a+(b-a)*np.linspace(0,1,40)[:,None]; return np.linalg.norm(A[:,None]-B[None],axis=2).min()
for f in map(float,sys.argv[4:]):
    t=f/24; C=swing.stance(t); P,G=grip.take(arm,C); st=[]; Q=lambda x: np.array(P.head(x)); E={S:(np.array(G[S][0]-G[S][1]*.09),np.array(G[S][0]+G[S][1]*d_pose.LEN)) for S in 'LR'}; he=Q('head'); hc=he+np.array([0,-.03,.12]); near={S:np.linalg.norm(E[S][0]+(E[S][1]-E[S][0])*np.linspace(0,1,60)[:,None]-hc,axis=1).min() for S in 'LR'}
    def bend(S):
        a=Q('wrist.'+S)-Q('lowerarm01.'+S); b=(Q('finger3-1.'+S)+Q('finger4-1.'+S))/2-Q('wrist.'+S); return round(math.degrees(math.acos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
    print('picture',f,'miss mm',{S:round(C['miss'][S]*1000,1) for S in 'LR'},'wrist',{S:bend(S) for S in 'LR'},'head to stick cm',{S:round(near[S]*100) for S in 'LR'},'stick to stick cm',round(sd(*E['L'],*E['R'])*100),'fists apart cm',round((G['L'][0]-G['R'][0]).length*100),'tips over the skin mm',{S:round(float((Vector(E[S][1])-c).dot(d_pose.DR['n']))*1000) for S in 'LR'},flush=True)
    for S in 'LR': g,s,_=G[S]; st.append(common.stick(g-s*.09,g+s*d_pose.LEN,.016,m2))
    for k in V:
        l,at,ln,z=dict(f=(*[tuple(x) for x in scene1.camera(t)[:2]],scene1.camera(t)[2],(w,round(w*9/16))),a=((-.2,-3.4,1.6),(0,-.3,1.4),45,(w,w)),b=((-3.3,-.9,1.5),(0,-.45,1.4),45,(w,w)))[k]; common.shot(os.path.join(d,'%s%04d.png'%(k,f+1000)),l,at,ln,z,spp=6)
    for o in st: bpy.data.objects.remove(o)
