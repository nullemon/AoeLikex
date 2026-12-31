"""Scene 1 of "The Drum": 0:00 to 0:05, 24 pictures a second.    python scene1.py first last width samples folder [step]
Pictures -12..131 (12 more before and after). File number = picture + 1000. A picture that exists is not drawn again.
Near the skin of the drum; one stroke at 2.0 s (picture 48); the camera rises to his face; he strikes again at 4.0 s (96) and lifts his eyes.
Everything is built anew for each picture, so any picture can be drawn alone. The graphics card is used by itself if it is there (common.py)."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, time, numpy as np
from mathutils import Vector
import common, men, d_pose, drummer
from d_pose import HIT,UP,WAIT
E0=np.array([0.,-.10,1.60])          # about where his eyes are; lamp and camera hang on this fixed point
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x)))
def between(A,B,q): return {k:Vector(A[k])*(1-q)+Vector(B[k])*q for k in A}
def track(t,keys):
    """keys: (time, stance, way of moving). 's' soft, 'h' falls faster and faster into the blow, 'r' springs back"""
    if t<=keys[0][0]: return keys[0][1]
    for (a,A,_),(b,B,w) in zip(keys[:-1],keys[1:]):
        if t<=b: x=(t-a)/(b-a); return between(A,B,ease(x) if w=='s' else x**2.4 if w=='h' else 1-(1-x)**2.6)
    return keys[-1][1]
R,L=[{k:s[S] for k,s in (('hit',HIT),('up',UP),('wait',WAIT))} for S in 'RL']
low=between(R['wait'],{**R['wait'],'tip':Vector(R['wait']['tip'])+Vector((-.10,.10,.16))},1)
half=between(R['wait'],R['up'],.62); reb=between(R['hit'],R['wait'],.55); reb2=between(R['hit'],R['wait'],.9)
KR=[(-.6,low,''),(.7,R['wait'],'s'),(1.05,R['wait'],'s'),(1.72,half,'s'),(2.0,R['hit'],'h'),(2.14,reb,'r'),(2.7,reb2,'s'),(3.62,R['up'],'s'),(4.0,R['hit'],'h'),(4.15,reb,'r'),(5.6,R['wait'],'s')]
KL=[(-.6,L['wait'],''),(6,between(L['wait'],L['hit'],.25),'s')]
kf=lambda t,k: (lambda i: k[i][1]+(k[i+1][1]-k[i][1])*ease((t-k[i][0])/(k[i+1][0]-k[i][0])))(max(0,min(len(k)-2,sum(t>=q[0] for q in k)-1)))
_E=os.path.join(_h,'elbow_r.npz')
def stance(t):
    """the elbow of the right arm is led by elbow.py between 2.55 and 4.6 s, or it would flip over"""
    c=stance0(t)
    for f in (_E,_E.replace('_r.npz','_r1.npz')):      # the second stroke, the first stroke (elbow1.py)
        if not os.path.exists(f): continue
        z=np.load(f); T,p=z['t'],z['p']
        if T[0]<=t<=T[-1]: c['R']={**c['R'],'elbow':Vector([float(np.interp(t,T,p[:,k])) for k in range(3)])}
    return c
def stance0(t):
    br=.55*math.sin(2*math.pi*(t+.4)/3.4)
    return dict(R=track(t,KR),L=track(t,KL),lean=kf(t,[(-1,8),(1.05,7),(1.75,3),(2.02,10),(2.7,7.5),(3.62,-1),(4.02,8),(4.8,5),(6,4)])+br,nod=kf(t,[(-1,15),(2.0,14),(2.3,17),(3.62,10),(4.02,12),(4.75,-4),(6,-5)])-br*.6,look=kf(t,[(-1,-5),(3,-6),(4.8,-8.5),(6,-8.5)]))
def ring(t,t0,a): d=t-t0; return a*math.exp(-6.5*d)*math.cos(2*math.pi*7.3*d) if d>=0 else 0.
def dust(t,t0,c,n,seed):
    d=t-t0
    if d<=0 or d>3: return
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,n); q=np.abs(r.normal(0,.45,n))**.8*.33; z=r.exponential(.30,n)*.42*(1.1-.5*q/.33); up=1-np.exp(-11*d*r.uniform(.7,1.3,n)); P=np.c_[np.cos(a)*q*(1-np.exp(-7*d)),np.sin(a)*q*(1-np.exp(-7*d)),z*up-.055*d*d*r.uniform(.5,1.6,n)]; P[:,0]+=.05*d*d+.012*np.sin(d*3+a*3)*d; P[:,1]+=.012*np.cos(d*2.6+a*5)*d; k=(P[:,2]>.0)&(r.random(n)>(d-1.2)/1.8); P=P[k]+np.array(c); s=(r.lognormal(math.log(.00042),.45,n))[k]
    o=np.array([[1,0,-.7],[-1,0,-.7],[0,1,.7],[0,-1,.7]]); V=(P[:,None]+s[:,None,None]*o[None]).reshape(-1,3); F=(np.arange(len(P))[:,None,None]*4+np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]])[None]).reshape(-1,3); me=bpy.data.meshes.new('dust'); me.from_pydata(V.tolist(),[],F.tolist()); me.materials.append(common.plain('dust',(.75,.62,.45),1)); common.link(bpy.data.objects.new('dust',me)).visible_shadow=False
def camera(t):
    q=ease((t-2.15)/1.75); s=.035*(t/5)      # one move: it creeps, then rises to his face
    a=E0+np.array([-1.22,-1.02,-.44])*(1-q)+np.array([-.43,-1.20,-.09])*q+np.array([.35*s,s*1.6,-.2*s]); b=E0+np.array([-.30,-.44,-.60])*(1-q)+np.array([.03,.0,-.045])*q; a[1]-=.16*math.sin(math.pi*q)
    f=np.array(d_pose.skinpt('R',.05,.06)+Vector((0,.10,.03)))*(1-q)+(E0+np.array([0,.02,0]))*q; return a,b,50+18*q,f,2.2+2.0*q
def camblur(o,t,sh):
    """the camera's own movement during the open shutter (sh: part of a picture), without steps"""
    sc=bpy.context.scene; sc.frame_set(1); q0=None
    for k in (-1,0,1):
        a,b,ln,f,fs=camera(t+k*.5*sh/24); common.look(o,tuple(a),tuple(b)); o.rotation_mode='QUATERNION'; q=(Vector(b)-Vector(a)).to_track_quat('-Z','Y')
        if q0 is not None and q.dot(q0)<0: q.negate()
        q0=q.copy(); o.location=tuple(a); o.rotation_quaternion=q; o.data.lens=ln; fr=1+k*.5
        o.keyframe_insert('location',frame=fr); o.keyframe_insert('rotation_quaternion',frame=fr); o.data.keyframe_insert('lens',frame=fr)
    for d in (o,o.data):
        for c in d.animation_data.action.fcurves if hasattr(d.animation_data.action,'fcurves') else d.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in c.keyframe_points: p.interpolation='LINEAR'
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=1.; sc.render.motion_blur_position='CENTER'; sc.frame_set(1)
def cammove(t): a,b=camera(t-.25/24),camera(t+.25/24); return float(np.linalg.norm(np.array(a[0])-b[0])+np.linalg.norm(np.array(a[1])-b[1]))*1000      # mm in half a picture
def draw(t,w,spp,out,seed,strands=1.,sh=.5):
    common.reset(); C={**men.MEN['drummer'],'hair':{**men.MEN['drummer']['hair'],'lash':.000012},'waist':os.path.join(common.TMP,'waist1.npz')}; g=ease((t-4.12)/.42); far=camera(6)[0]+np.array([0,0,-.20]); down=np.array(d_pose.skinpt('R'))+np.array([0,.02,0])
    # his eyes: on the skin of the drum, then up and past the camera
    I=drummer.build(C,stance(t),gaze=down*.45*(1-g)+far*(.55+.45*g),strands=strands,hit=dict(R=ring(t,2.,.011)+ring(t,4.,.012),L=(ring(t,2.02,.0012)+ring(t,4.02,.0013))))
    fl=sum(math.sin(t*k+p)*a for k,p,a in ((7.1,0,.5),(12.3,1,.3),(23.7,2,.2))); jolt=sum(math.exp(-4*(t-h))*math.sin(26*(t-h)) for h in (2.,4.) if t>=h); drummer.FL=(.10*fl+.30*jolt,.07*fl-.12*jolt); os.environ['LAMP']=str(105*(1+.045*fl-.12*jolt)); drummer.light(E0,E0+[-.86,-.10,-.60])
    for h,n,s in ((2.,3200,1),(4.,3200,2)): dust(t,h,d_pose.skinpt('R',.05,.06),n,s)
    for o in bpy.context.scene.objects:      # no big white cards mirrored in his eyes
        if o.type=='LIGHT' and o.location.y<E0[1]-.5: o.visible_glossy=False
    a,b,ln,f,fs=camera(t); qf=ease((t-2.15)/1.75); f=f*(1-qf)+(np.array(I['eye'])+[-.01,-.012,-.005])*qf; common.light('AREA',4.*qf,(1,.74,.50),tuple(E0+[-.60,-1.25,.07]),tuple(I['eye']),.07);      # a little light for his eyes
    cam_=common.camera(tuple(a),tuple(b),ln,fstop=fs,focus=tuple(f)); sc=common.setup((w,round(w*9/16/2)*2),spp,.015)
    if cammove(t)>1.2: camblur(cam_,t,sh)
    if os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))      # only a part, to look at closely
    if qf>0:      # the glint of the lamp in his eyes: seen by mirrors only
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=tuple(a+np.array([-.42,.05,.34]))); o=bpy.context.object; m=bpy.data.materials.new('glint'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.72,.42,1); e.inputs[1].default_value=30*qf; n.links.new(e.outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
    sc.cycles.seed=seed; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.3-.95*(1-ease((t-2.15)/1.75)); sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); return I
def tip(t): return np.array(track(t,KR)['tip'])
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True); blur=int(os.environ.get('BLUR',5)); str_=float(os.environ.get('STRANDS',1))
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time(); t=i/24
        if os.path.exists(o): continue
        v=np.linalg.norm(tip(t+.25/24)-tip(t-.25/24))/(.5/24); n=blur if v>1.1 and blur>1 else 1      # where the stick is fast, several moments become one picture: real blur
        if n==1: draw(t,w,spp,o+'.part.png',i+500,str_); os.replace(o+'.part.png',o)
        else:
            from PIL import Image
            S=0
            for k in range(n): p=o+'.%d.tmp.png'%k; draw(t+((k+.5)/n-.5)*.5/24,w,max(8,spp*2//n),p,i*10+k,str_,.5/n); S=S+(np.asarray(Image.open(p).convert('RGB'),float)/255)**2.2/n; os.remove(p)
            Image.fromarray((np.clip(S,0,1)**(1/2.2)*255+.5).astype('u1')).save(o)
        print('PICTURE',i,'speed',round(v,1),'camera mm',round(cammove(t),1),'moments',n,'seconds',round(time.time()-t0),flush=True)
