"""The fort alone, near.   python fort_look.py out.png width samples      CAM=a or b"""
import sys,os; os.environ.setdefault('CAM','a'); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import field,bpy,common,numpy as np,math,fort,os
common.reset(); import scene11 as S; A={**S.AIR,'foot':-2,'mist':.0006,'far':3500}; air=field.Air(S.SUN,**A); air.world(); F=fort.Fort((-190,-700,-20),200.,1.15,-5.); 
F.build(air); F.ranges(air)
x,y=np.meshgrid(np.linspace(-900,600,300),np.linspace(-1500,-100,300),indexing='ij'); m=F.rock(air); q=x.size; common.link(bpy.data.objects.new('p',field.mesh('p',np.stack([x,y,-5+F.land(x,y)-.3],-1).reshape(-1,3),field.quads(300,300),[m],True,rock=np.zeros(q),grass=np.full(q,.8),way=np.zeros(q))))
common.light('SUN',8.6,(1,.70,.40),tuple(S.SUN*50),(0,0,0),math.radians(.6)); w,spp=int(sys.argv[2]),int(sys.argv[3])
C=dict(a=((-80,-270,48),(-186,-690,22),46),b=((-60,-420,40),(-200,-690,25),40))[os.environ.get('CAM','a')]
field.finish(np.array(C[0],float),np.array(C[1],float),C[2],0,(0,0,0),w,spp,sys.argv[1],1,.05,'AgX - High Contrast',clamp=12.); print(field.peak())
