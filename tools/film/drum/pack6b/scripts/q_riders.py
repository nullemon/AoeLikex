"""Her riders far behind in the mist: horses and men from soft lumps, only shapes (always out of focus)."""
import bpy, math, numpy as np, world, common
from skin import NT
def rider(name,seed,mat):
    rng=np.random.default_rng(seed); mb=bpy.data.metaballs.new(name); mb.resolution=.07; mb.render_resolution=.045; mb.threshold=.35; o=common.link(bpy.data.objects.new(name,mb))
    def limb(p,q,r0,r1,n=None):
        p,q=np.array(p,float),np.array(q,float); n=n or max(2,int(np.linalg.norm(q-p)/(min(r0,r1)*.55)))
        for t in np.linspace(0,1,n): e=mb.elements.new(); e.co=tuple(p*(1-t)+q*t); e.radius=(r0*(1-t)+r1*t)*1.42
    h=rng.uniform(-.05,.08); g=lambda s: rng.uniform(-.13,.13)*s
    limb((0,-.55,1.18),(0,.62,1.20),.27,.27); limb((0,.55,1.24),(0,.80,1.16),.27,.20); limb((0,-.62,1.28),(0,-.98,1.72+h),.19,.115); limb((0,-.98,1.74+h),(0,-1.36,1.50+h),.105,.062); limb((.05,-.95,1.86+h),(.06,-.94,1.93+h),.03,.02); limb((-.05,-.95,1.86+h),(-.06,-.94,1.93+h),.03,.02)
    for x in (.13,-.13):
        a=g(1); limb((x,-.60,1.05),(x,-.62+a,.55),.11,.055); limb((x,-.62+a,.55),(x,-.58+a*1.2,.06),.045,.045); a=g(1); limb((x,.70,1.05),(x,.80+a,.58),.14,.06); limb((x,.80+a,.58),(x,.72+a,.06),.048,.045)
    limb((0,.92,1.28),(0,1.12,.62),.07,.045)
    limb((0,-.02,1.42),(0,-.05,1.98),.20,.17); limb((0,-.06,2.10),(0,-.07,2.20),.10,.10); limb((0,-.06,2.27),(0,-.05,2.31),.125,.07)
    for x in (1,-1): limb((x*.17,-.05,1.92),(x*.27,-.18,1.62),.075,.06); limb((x*.27,-.18,1.62),(x*.13,-.38,1.55),.055,.045); limb((x*.16,-.05,1.42),(x*.31,-.28,1.10),.12,.08); limb((x*.31,-.28,1.10),(x*.31,-.14,.68),.07,.05)
    mb.materials.append(mat); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.shade_smooth(); me.materials.clear(); me.materials.append(mat); o=common.link(bpy.data.objects.new(name+'m',me)); print(name,len(me.vertices))
    from gun import tube
    t=rng.uniform(-.10,.10); s=tube(name+'spear',np.array([(-.30,-.22,.9),(-.30+t*.4,-.22,2.2),(-.30+t,-.22,3.55)]),.017,mat,8); s2=tube(name+'tip',np.array([(-.30+t,-.22,3.5),(-.30+t*1.02,-.22,3.6),(-.30+t*1.06,-.22,3.82)]),[.018,.040,.002],mat,8); return [o,s,s2]
def line(sun,LC):
    N=NT(bpy.data.materials.new('rider')); c=(.060,.043,.030); N.out(world.haze(N,N.add('ShaderNodeBsdfDiffuse',{0:c}),sun,LC,LC.get('rdist',19))); kinds=[]
    for i in range(4):
        co_=bpy.data.collections.new('r%d'%i); 
        for o in rider('rider%d'%i,i+3,N.m): co_.objects.link(o); bpy.context.scene.collection.objects.unlink(o)
        kinds.append(co_)
    rng=np.random.default_rng(LC.get('rseed',8)); P=[(-3.3,10.5),(-5.4,12.5),(-1.9,14.5),(3.1,11.2),(5.2,13.0),(1.7,15.5),(-7.6,14.5),(7.7,15.5),(-4.0,17.5),(3.9,18.5),(-.3,19.5),(-9.0,18.5),(9.3,19.5),(6.4,21),(-6.6,22),(1.3,23),(-2.4,24)]
    for i,(x,y) in enumerate(P):
        o=bpy.data.objects.new('inst',None); o.instance_type='COLLECTION'; o.instance_collection=kinds[i%4]; o.location=(x+rng.uniform(-.3,.3),y,0); o.rotation_euler=(0,0,math.radians(rng.uniform(-38,-8))); k=rng.uniform(.95,1.07); o.scale=(k,k,k); bpy.context.scene.collection.objects.link(o)
