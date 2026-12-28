import bpy,sys,os,numpy as np
from mathutils import Matrix
E=os.environ; num=lambda k,d: tuple(float(v) for v in E.get(k,d).split(','))
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s=bpy.context.scene; cam=s.camera
def look(at,to):
    at,to=np.array(at,float),np.array(to,float); z=at-to; z/=np.linalg.norm(z); x=np.cross((0,0,1),z); x/=np.linalg.norm(x); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=x,np.cross(z,x),z,at; return M
AIR=float(E.get('AIR',.62)); TURN=float(E.get('TURN',38))
def turn(c):
    from mathutils import Vector
    import math
    P=Matrix.Translation(Vector((c[0],c[1],0))); M=P@Matrix.Rotation(math.radians(TURN),4,'Z')@P.inverted()
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('fort','hill'): o.matrix_world=M@o.matrix_world
turn((12,-12))
def light(az,el,power=27.,sky=.32):
    import math; R=math.radians; w=s.world.node_tree.nodes; k=next(n for n in w if n.type=='TEX_SKY'); k.sun_elevation=R(el); k.sun_rotation=R(90-az); next(n for n in w if n.type=='BACKGROUND').inputs[1].default_value=sky
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='TEX_SKY': n.sun_elevation=R(el); n.sun_rotation=R(90-az)
                if n.type=='EMISSION' and any(l.to_node.type=='MIX_SHADER' for l in n.outputs[0].links): n.inputs['Strength'].default_value=sky*AIR
    o=bpy.data.objects['sun']; q=math.exp(-.22/(math.sin(R(el))+.05)); o.data.energy=power*q; o.data.color=(1,.50+.42*q,.20+.62*q); d=(math.cos(R(az))*math.cos(R(el)),math.sin(R(az))*math.cos(R(el)),math.sin(R(el))); o.matrix_world=Matrix(look(d,(0,0,0)).tolist())
for v in sys.argv[2:]:
    # name;eye;to;lens;WxH;samples;exposure
    n,e,t,l,r,sa,ex,sun,warm,dust=(v.split(';')+['','','1'])[:10]
    if sun: light(*[float(q) for q in sun.split(',')])
    if warm: s.view_settings.white_balance_temperature=float(warm); w,h=map(int,r.split('x')); cam.matrix_world=Matrix(look(eval('('+e+')'),eval('('+t+')')).tolist()); cam.data.lens=float(l); s.render.resolution_x,s.render.resolution_y=w,h; s.cycles.samples=int(sa); s.view_settings.exposure=float(ex); cam.data.dof.use_dof=False
    s.render.filepath=os.path.join(E.get('OUTD',os.path.dirname(os.path.abspath(sys.argv[1]))),n+'.png'); bpy.ops.render.render(write_still=True); print('done',n,flush=True)
