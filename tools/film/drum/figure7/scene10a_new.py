"""Scene 10a of "The Drum", made new: 0:40 to 0:41.5, the last blow dies away.    python scene10a_new.py first last width samples folder [step]
Pictures 960..995 of the film. File number = picture + 1000. A picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only. ranks.py has to be run once before, as for scene 7.
Place, light, grass and army of scene 7 (scene7.py, used as it is); a shot of its own: nearer to the skin, sinking slowly. The blow fell at 957, just before the cut. The sand drops back and lies still from about 980, the skin trembles out,
the sticks sink and rest with their heads on the rim of the drum at the right edge of the picture. Only drum, forearms, hands and sticks: never belly, waist or face (python scene10a_new.py check)."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, copy, numpy as np
from mathutils import Vector, Quaternion
import scene7 as s7
from scene7 import common, men, d_pose, drummer, day, meadow, strong, swing, greatdrum, ease, E, SUN, CFG, T0, C0, NN, EY
BLOW=957; SHIFT=BLOW/24-T0                      # film time minus the time of scene 7, whose blow falls at T0
G=11.                                           # the sand falls faster than in scene 7: it lies after 20 pictures
DOWN=dict(R=(963.,983.),L=(965.,986.))          # from picture to picture each stick sinks to the rim; the far one goes first
def rim(x,r=.482,h=0.): return C0+x*np.array([1.,0,0])+math.sqrt(r*r-x*x)*EY+(swing.RB+.0005+h)*NN      # middle of a stick's head that lies on the edge of the drum, x to his left
# at rest, found by search for a straight wrist: where the stick's head lies, where the stick comes from, how far the fist is rolled round it (degrees), towards where the elbow points. The left hand is outside the picture
REST=dict(R=dict(tip=rim(-.38),hand=(-.42,-.05,.978),roll=1.,elbow=(-.607,-.459,-.234)),L=dict(tip=rim(-.19),hand=(.11,-.35,.995),roll=65.,elbow=(.60,-.10,-.40)))
_A=swing.arm
def soft(x): x=min(1.,max(0.,x)); return x*x*x*(x*(x*6-15)+10)
def arm(t,S):
    """scene 7's stroke and the spring back; then hand and stick go to their place on the rim in one calm way, lifted a little over the edge, and stay there without any trembling"""
    c=_A(t,S); i=BLOW+(t-swing.H2)*24; a,b=DOWN[S]; q=(i-a)/(b-a); w=soft(q)
    if w<=0: return c
    R=REST[S]; d0=Vector(c['dir']).normalized(); d1=Vector(R['tip']-np.array(R['hand'])).normalized(); turn=d0.rotation_difference(d1); d=Quaternion().slerp(turn,w)@d0; s=1 if S=='L' else -1
    h0=np.array(c['tip'])-np.array(d0)*swing.LEN; h1=R['tip']-np.array(d1)*swing.LEN; h=h0+(h1-h0)*w+NN*LIFT[S]*math.sin(math.pi*w)
    pr=Vector((-s,0,-.10)); pr=(pr-d1*pr.dot(d1)).normalized(); pr.rotate(Quaternion(d1,math.radians(-s*R['roll']))); p=(Quaternion().slerp(turn,w)@Vector(c['palm']).normalized()).lerp(pr,w); b=Vector((s*.2,-.05,1.42)); e=(Vector(c['elbow'])-b).normalized()
    c.update(tip=Vector(h+np.array(d)*swing.LEN),dir=d,palm=p,elbow=b+10*e.lerp(Vector(R['elbow']).normalized(),w).normalized()); return c
LIFT=dict(R=.035,L=.075)
swing.arm=arm
def stance(o):
    C=swing.stance(o); w=soft((BLOW+(o-swing.H2)*24-962)/20); C['turn']+=-8*w; x,y,z=C['sway']; C['sway']=(x-.02*w,y+.05*w,z); return C      # he straightens up and steps back a little from the drum
def camera(t):
    """a hand above the skin, sinking; nearer than in scene 7"""
    k=s7.mix(t*24,[(948,.800,-1.045,1.040,179.9,-5.6),(960,.795,-1.043,1.030,179.9,-5.4),(968,.790,-1.041,1.021,179.3,-5.2),(980,.782,-1.038,1.006,177.9,-4.8),(995,.775,-1.035,.990,177.8,-4.4),(1007,.770,-1.033,.980,177.8,-4.2)]); z,p=math.radians(k[3]),math.radians(k[4]); a=k[:3]; return a,a+np.array([math.cos(z)*math.cos(p),math.sin(z)*math.cos(p),math.sin(p)]),25.
def man(t,strands=1.):
    o=s7.own(t-SHIFT); strong.FLESH=swing.flesh(o); strong.SINEW=.35+.65*math.exp(-((o-4.)/.13)**2); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']['lash']=.000012; C['waist']=os.path.join(_h,'waist1one.npz')
    return drummer.build(C,stance(o),gaze=tuple(d_pose.skinpt('R')),strands=strands,hit={S:s7.dent(t-SHIFT,S) for S in 'RL'})
def draw(t,w,spp,out,seed,strands=1.):
    u=t-SHIFT; common.reset(); a,b,ln=camera(t); I=man(t,strands); day.wet(1.,.22)
    if strands: day.drops(2600)
    day.morning(t,SUN,CFG,E('SONNE',21.),(1,.72,.38),False); s7.army(t); meadow.grass(t,SUN,CFG,s7.GRASS,seed=7,box=(-26,6,-14,20),dens=6.5,tall=.80); s7.sand(u,G=G)
    for S,s in (('R',1),('L',2)): day.leap(u,T0+swing.HIT[S][1]-swing.H2,S,8000,s,1.6,greatdrum.SPOT[S])
    for q in bpy.data.objects:
        if q.type=='MESH' and q.name.split('.')[0]=='dust' and len(q.data.vertices)>4:      # the finest dust melts into the air, gone when the sand lies
            q.data.materials[0]=s7.gold(); V=np.zeros(len(q.data.vertices)*3); q.data.vertices.foreach_get('co',V); V=V.reshape(-1,4,3); m=V.mean(1,keepdims=True); q.data.vertices.foreach_set('co',(m+(V-m)*(1-ease((u-T0-.10)/.85))).ravel()); q.data.update()
    L=common.light('AREA',E('FILL',9.),(1,.86,.70),(1.1,-2.3,1.9),(0.,-.55,1.05),1.3); L.visible_glossy=False
    f=soft((t*24-966)/18); day.finish(a,b,ln,1.8,(1-f)*np.array(d_pose.skinpt('R',-.03,.06))+f*rim(-.25)+[0,0,.02],w,spp,out,seed,E('EXPO',-.25),'AgX - Medium High Contrast'); return I
def speed(t): return s7.speed(t-SHIFT)
def check(a=960,b=995,st=5):
    """numbers instead of pictures: what of him is in the picture (only hands and forearms may be), how the wrists bend, how deep hand and stick stand in the drum"""
    for i in range(a,b+1,st):
        t=i/24; common.reset(); I=man(t,0.); bpy.context.view_layer.update(); p,q,ln=camera(t); f=(q-p)/np.linalg.norm(q-p); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); hx=18/ln
        def W(o): v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); M=np.array(o.matrix_world); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        def seen(v): d=v-p; z=d@f; x,y=d@r/np.maximum(z,1e-6)/hx,d@u/np.maximum(z,1e-6)/hx*16/9; return (z>.01)&(abs(x)<1)&(abs(y)<1),x
        bad=[]
        for o in bpy.data.objects:
            if o.type!='MESH' or o.parent or o.name.startswith(('stick','grip','bangle')): continue
            v=W(o); k=np.ones(len(v),bool)
            if o.name=='skin':
                for S in 'RL': e,w=I['B']['lowerarm01.'+S],I['B']['wrist.'+S]; l=(w-e)/np.linalg.norm(w-e); g=v-e; x=g@l; k&=~((x>-.05)&(np.linalg.norm(g-np.outer(x,l),axis=1)<.16)&(np.linalg.norm(v-w,axis=1)<.42))
            s,x=seen(v); s&=k
            if s.any(): bad.append((o.name,int(s.sum()),round(float(x[s].min()),2)))
        out=[]
        for S in 'RL':
            B=I['B']; w=B['wrist.'+S]; fa=w-B['lowerarm02.'+S]; ha=(B['finger3-1.'+S]+B['finger4-1.'+S])/2-w; an=math.degrees(math.acos(fa@ha/np.linalg.norm(fa)/np.linalg.norm(ha))); g,d,tp=(np.array(x) for x in I['G'][S]); _,hx_=seen(np.array([g,tp])); out.append('%s wrist %2.0f  head over skin %4.0f mm r %.3f  in picture: hand %.2f head %.2f'%(S,an,((tp-C0)@NN-swing.RB)*1000,np.linalg.norm((tp-C0)-((tp-C0)@NN)*NN),*hx_))
        v=W(bpy.data.objects['skin'])-C0; h=v@NN; rr=np.linalg.norm(v-np.outer(h,NN),axis=1); deep=(rr<.50)&(h<0)&(h>-.10)
        print('CHECK',i,'; '.join(out),'; flesh in drum',int(deep.sum()),'; not wanted in picture:',bad,flush=True)
if __name__=='__main__':
    if sys.argv[1:2]==['check']: check(*map(int,sys.argv[2:5]))
    else: day.film(draw,speed,12,.5,.5,.016)
