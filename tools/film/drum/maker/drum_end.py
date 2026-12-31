"""A stand-in for the last picture of the maker's sign: ONE great drum in the night, until picture 0 of scene 1 with a single drum is there.
    python drum_end.py <width> <samples> <out.png>      writes out.png and out.json (where the rim lies: middle x y, half width, half height, turn in degrees; sky: where the dark ground begins; for 1920x1080)"""
import sys,os,json,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(H,'..','figure'),os.path.join(H,'..','..','men','scripts')]
import bpy,numpy as np
from mathutils import Vector
import common,gun,drums,drummer
w,spp,out=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]); common.reset(); R=.42; Z=.93; UP=math.radians(13.5); D=1.42; LENS=50
le=gun.leather('griplea',(.09,.035,.018)); e=drums.drum('drum',R,(drums.copper(),drums.hide(R),gun.cord('drcord',(.44,.34,.22)),le),4); e.location=(0,0,Z)
drummer.night(); drummer.fires(None,np.random.default_rng(12))
l=bpy.data.lights.new('fire','POINT'); l.energy=105; l.color=(1,.55,.26); l.shadow_soft_size=.05; o=common.link(bpy.data.objects.new('fire',l)); o.location=(-1.05,-.62,Z+.50); o.visible_camera=False
common.light('AREA',5,(1,.62,.36),(-1.5,-1.6,1.5),(0,0,Z),.6); common.light('AREA',26,(.40,.58,1),(1.5,1.7,2.3),(0,0,Z),.7)
c=np.array([0,-D*math.cos(UP),Z+D*math.sin(UP)]); f=LENS/36*1920; p=UP-math.atan(215/f); at=c+np.array([0,math.cos(p),-math.sin(p)]); common.camera(tuple(c),tuple(at),LENS,fstop=5.6,focus=(0,-.22,Z))
sc=common.setup((w,round(w*9/32)*2),spp,.015); sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.3; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
q=np.linspace(0,2*np.pi,200,endpoint=False); P=np.stack([R*np.cos(q),R*np.sin(q),np.full(200,Z)],1)-c; F=np.array([0,math.cos(p),-math.sin(p)]); U=np.array([0,math.sin(p),math.cos(p)]); z=P@F; x=960+f*P[:,0]/z; y=540-f*(P@U)/z
json.dump(dict(rim=[960,float((y.min()+y.max())/2),float((x.max()-x.min())/2),float((y.max()-y.min())/2),0.],sky=float(540-f*math.tan(p)+45)),open(out.rsplit('.',1)[0]+'.json','w')); print(open(out.rsplit('.',1)[0]+'.json').read())
