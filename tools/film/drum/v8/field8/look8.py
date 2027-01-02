"""A row of the people of cast8.py, to look at them.   python look8.py out.png name:moment,name:moment ...  [width]   (Y=degrees turns them)"""
import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); D_=os.path.join(H_,'..','..'); sys.path[:0]=[os.environ['SCENE2'],D_,os.path.join(D_,'..','men','scripts')]
import mh, field, common, bpy, numpy as np, math
from mathutils import Matrix
common.reset(); out=sys.argv[1]; L=[q.split(':') for q in sys.argv[2].split(',')]; gap=float(os.environ.get('GAP','1.7')); air=field.Air((.6,.5,.5),far=1e7,mist=0.); m=field.hostmat(air); x=0
for n,k in L:
    z=np.load(os.path.join(field.TMP,'c8_%s.npz'%n)); o=z['x_o']; V=z['x_v'][int(k)].astype('f')*o[3]+o[:3]; me=field.mesh(n,V,z['x_f'],[m],c=z['x_c'],g=z['x_g']/6.); q=common.link(bpy.data.objects.new(n,me)); q.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(math.radians(float(os.environ.get('Y','-40'))),4,'Z'); x+=gap
common.light('SUN',4,(1,.9,.75),(4,-5,5),(0,0,0),.05); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.6,1)
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(common.plain('g',(.3,.25,.17)))
W=x; c=common.camera(((W-gap)/2,-20,3.2),((W-gap)/2,0,float(os.environ.get('Z','1.2'))),36*20/(W+.6)); s=common.setup((1600,int(os.environ.get('HGT','560'))),16,.05); s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
