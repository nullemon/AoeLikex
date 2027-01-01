"""render_m.py man picture view width samples out"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, common, world, numpy as np, newmen, math
from mathutils import Vector
who,f,view,w,spp,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
common.reset(); sc=bpy.context.scene; m=newmen.Moving(who,np.eye(4)); m.to(f); a,b=m.check(f); c=(a+b)/2; e=np.array([c[0],c[1],0])
V=dict(full=dict(d=(-1.7,-4.6,1.35),at=(0,0,1.02),lens=62,asp=1.),side=dict(d=(-4.6,-.8,1.3),at=(0,0,1.02),lens=62,asp=1.),left=dict(d=(4.3,-2.0,1.3),at=(0,0,1.02),lens=62,asp=1.),back=dict(d=(-1.5,4.6,1.5),at=(0,0,1.02),lens=62,asp=1.),bust=dict(d=(-.7,-1.9,1.55),at=(0,0,1.45),lens=60,asp=1.),hand=dict(d=(-1.1,-1.5,1.25),at=(-.2,-.1,1.1),lens=70,asp=1.),feet=dict(d=(-1.2,-2.0,.6),at=(0,0,.25),lens=55,asp=1.))[view]
loc=e+V['d']; at=e+V['at']; common.camera(tuple(loc),tuple(at),V['lens'],fstop=8,focus=tuple(at)); d=np.array(V['d'])*[1,1,0]; d/=np.linalg.norm(d); s=np.array([-d[1],d[0],0]); sd=Vector(tuple(-.35*d+.8*s+[0,0,.40])).normalized(); LC=dict(sky=.95); LC['from']=6.
world.veil(list(bpy.data.materials),sd,LC); world.world(sd,LC); world.ground(sd,LC); world.sun(sd,7.5); common.light('AREA',170,(1,.88,.74),tuple(at+d*3+s*-2.6+[0,0,1.8]),tuple(at),2.2)
sc=common.setup((w,round(w/V['asp'])),spp,.015); sc.cycles.max_bounces=6; sc.view_settings.look='AgX - High Contrast'; sc.cycles_curves.shape='RIBBONS'; sc.render.use_motion_blur=os.environ.get('BLUR')=='1'; sc.render.motion_blur_shutter=.5; sc.frame_set(1); sc.render.filepath=out; bpy.ops.render.render(write_still=True)
