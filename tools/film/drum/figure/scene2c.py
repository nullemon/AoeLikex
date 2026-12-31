"""Scene 2c of "The Drum": 0:08 to 0:10. The commander of the other side hears the drum.   python scene2c.py first last width samples folder [step]
Pictures 180..251 of the film (12 more before and after 192..239). File number = picture + 1000. First: python commander_coat.py (once).
He looks out over his land; the stroke at 8.0 s reaches him; the eyes go first, then the head. PART=x0,x1,y0,y1 draws a part only."""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import bpy, math, time, numpy as np
from mathutils import Vector
import common, mh, men, body, skin, hair, fabric, gun, cloth
from skin import NT
from commander_coat import stand
from scene1 import ease, kf
E0=np.array([0.,-.10,1.62])
def stone():
    N=NT(bpy.data.materials.new('fortstone')); P=N.add('ShaderNodeTexCoord').outputs[3]; a=N.noise(P,3,8,.65,.4); b=N.noise(P,40,6,.7); c=N.mix(N.rng(a,.3,.7),(.20,.125,.085),(.34,.23,.155)); c=N.mix(N.rng(b,.45,.7,0,.6),c,(.10,.066,.048)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9,'Normal':N.bump(N.math('ADD',a,N.math('MULTIPLY',b,.35)),.02,.8)})); return N.m
def merlon(x,y,z,w,h,d,m,rot=0.):
    """a battlement tooth with the pointed, shouldered top of Indian forts"""
    k=[(-.5,0),(-.5,.52),(-.485,.62),(-.43,.71),(-.33,.785),(-.215,.84),(-.12,.895),(-.05,.95),(0,1.)]; p=k+[(-a,b) for a,b in k[-2::-1]]; n=len(p); V=[(a*w,s*d/2,b*h) for s in (-1,1) for a,b in p]; F=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,(i+1)%n+0,(i+1)%n+n,i+n][::-1] for i in range(n)]
    me=bpy.data.meshes.new('merlon'); me.from_pydata(V,[],F); me.materials.append(m); o=common.link(bpy.data.objects.new('merlon',me)); o.location=(x,y,z); o.rotation_euler=(0,0,rot); q=o.modifiers.new('b','BEVEL'); q.width=.022; q.segments=3; return o
def dawn():
    """the hour before the sun: a cold sky, a pale band low in the east (behind his left shoulder)"""
    sc=bpy.context.scene; w=bpy.data.worlds.new('dawn'); sc.world=w; w.use_nodes=True; N=w.node_tree; N.nodes.clear(); L=N.links.new; n=N.nodes.new; a=n('ShaderNodeTexCoord'); s=n('ShaderNodeSeparateXYZ'); L(a.outputs['Generated'],s.inputs[0]); r=n('ShaderNodeValToRGB'); mp=n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,7); no=n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.4; no.inputs['Detail'].default_value=7; L(a.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); m=n('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; L(no.outputs[0],m.inputs[0]); m.inputs[1].default_value=.11; L(s.outputs[2],m.inputs[2]); L(m.outputs[0],r.inputs[0]); b=n('ShaderNodeBackground'); L(r.outputs[0],b.inputs[0]); b.inputs[1].default_value=1.; o=n('ShaderNodeOutputWorld'); L(b.outputs[0],o.inputs[0])
    e=r.color_ramp; e.elements[0].position=.02; e.elements[0].color=(.030,.034,.045,1); e.elements[1].position=.85; e.elements[1].color=(.022,.040,.085,1)
    for p,c in ((.055,(.150,.110,.100,1)),(.12,(.155,.135,.140,1)),(.22,(.075,.090,.130,1)),(.42,(.032,.052,.105,1))): x=e.elements.new(p); x.color=c
def hills(m):
    rng=np.random.default_rng(8)
    for d,h,c in ((900,34,(.030,.036,.050)),(420,15,(.018,.021,.029))):
        x=np.linspace(-d*1.2,d*1.2,300); f=fabric.Noise1(rng,9); z=-14+h*(.55+.45*f(np.linspace(0,2*np.pi,300,endpoint=False)))+h*.05*np.random.default_rng(3).normal(0,1,300); V=[(a,d,b) for a,b in zip(x,z)]+[(a,d,-90) for a in x]; F=[(i,i+1,i+301,i+300) for i in range(299)]; me=bpy.data.meshes.new('hill'); me.from_pydata(V,[],F); q=bpy.data.materials.new('hill'); q.use_nodes=True; k=q.node_tree; k.nodes.clear(); e=k.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); k.links.new(e.outputs[0],k.nodes.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(q); common.link(bpy.data.objects.new('hill',me))
LOOK=[(7,20),(8.10,20),(8.75,-13),(9.2,-15.5),(11,-16.5)]; NOD=[(7,5),(8.12,5.5),(8.6,0),(9.2,-1.5),(11,-2)]; TILT=[(7,0),(8.1,1),(8.8,-2.5),(11,-3)]
def camera(t): g=(t-7.5)/3; return E0+np.array([-.55+.17*g,-1.78+.62*g,-.040+.030*g]),E0+np.array([.075-.035*g,0,-.015+.035*g]),74
def draw(t,w,spp,out,seed,strands=1.):
    common.reset(); bpy.ops.wm.open_mainfile(filepath=common.TMP+'commander_coat.blend',use_scripts=False); C=men.MEN['commander']; v=mh.shape(**C['shape']); b,L=body.make(v,skin.skin(**C['skin'])); arm,W=body.armature(v); body.bind(b,arm,W); br=math.sin(2*math.pi*(t+.2)/3.6); stand(arm,kf(t,LOOK),kf(t,NOD)-.3*br,kf(t,TILT))
    dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(b.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('skin',m)); head=arm.pose.bones['head']; M=np.array(head.matrix@head.bone.matrix_local.inverted()); bpy.data.objects.remove(b); bpy.data.objects.remove(arm); b=q; D=hair.dense(b); at=lambda p: M[:3,:3]@np.asarray(p,float)+M[:3,3]
    # eyes: far over the land, then quickly to the sound, before the head follows
    g=ease((t-8.06)/.16); a0=np.array([.75,-3.,1.40]); a1=np.array([-1.05,-3.,1.25]); jit=.012*np.array([math.sin(t*5.1),0,math.sin(t*3.7+1)]); eye=(at(L['leye'])+at(L['reye']))/2; em=skin.eye_material((.040,.017,.007),white=.62); gz=a0*(1-g)+a1*g+jit
    for k in 'lr': c=at(L[k+'eye']); skin.make_eye('eye_'+k,c,L[k+'eyeR'],gz-c,em)
    if strands: hair.face_hair(D,L,M,C['hair'])
    tm=fabric.cotton('turban_cloth',C['turban_col'],pattern=fabric.border(col=(.52,.36,.13),hi=.16,edge=.016,wide=.012,one=True),dust=.1,trans=.1,sheen=.2,crease=.2); fabric.turban(D[2],L,M,C['turban'],tm); [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.split('.')[0]=='fan']      # no loose end
    import bmesh      # what the coat covers is not drawn
    bm=bmesh.new(); bm.from_mesh(b.data); la=bm.verts.layers.float_vector['rest']; nz=cloth.J(v,'neck')[2]; bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(x[la][2]<nz-.055 for x in f.verts)],context='FACES'); bm.to_mesh(b.data); bm.free(); s=b.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2
    for o in bpy.context.scene.objects:      # a breath in the cloth
        if o.type in('MESH','CURVES') and o.name.split('.')[0] in ('fin_coat','collar','front') or o.name.startswith(('fs','seam_','ss_')): o.scale=(1+.0022*br,1+.0045*br,1); 
    st=stone(); [merlon(x,y,.62,.56,1.02,.30,st,r) for x,y,r in [(-3.55+.70*i,2.1,0) for i in range(11)]]; bpy.ops.mesh.primitive_cube_add(size=1,location=(0,2.1,-.1),scale=(14,.42,1.50)); bpy.context.object.data.materials.append(st); hills(st); dawn(); bpy.context.scene.world.cycles_visibility.glossy=False      # or the pale sky lies like milk on the eyes
    L_=lambda e,c,p,a,s,gl=False: setattr(common.light('AREA',e,c,tuple(E0+p),tuple(E0+a),s) or [o for o in bpy.context.scene.objects if o.type=='LIGHT'][-1],'visible_glossy',gl)
    fl=1+.05*math.sin(t*9)+.035*math.sin(t*15.3+1)+.02*math.sin(t*27)
    L_(15*fl,(1,.60,.32),[.95,-1.15,.22],[0,0,-.05],.40); L_(34,(.50,.66,1),[-1.6,1.5,.75],[0,0,-.1],.9,True); L_(20,(.60,.72,1),[-1.7,-1.9,.8],[0,0,-.1],1.3)
    a,bb,ln=camera(t); 
    for p,e,c,r in (([.62,.80,.33],110,(1,.76,.50),.055),):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=tuple(a+np.array(p))); o=bpy.context.object; m=bpy.data.materials.new('glint'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); q=n.nodes.new('ShaderNodeEmission'); q.inputs[0].default_value=(*c,1); q.inputs[1].default_value=e; n.links.new(q.outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
    near=eye+(a-eye)/np.linalg.norm(a-eye)*.012; common.camera(tuple(a),tuple(bb),ln,fstop=6.3,focus=tuple(near)); sc=common.setup((w,round(w*9/16/2)*2),spp,.015)
    if os.environ.get('PART'): sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=map(float,os.environ['PART'].split(','))
    sc.cycles.seed=seed; sc.cycles.max_bounces=6; sc.cycles.sample_clamp_indirect=4; sc.cycles.denoising_prefilter='ACCURATE'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.5; sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000)); t0=time.time()
        if os.path.exists(o): continue
        draw(i/24,w,spp,o+'.part.png',i+500,float(os.environ.get('STRANDS',1))); os.replace(o+'.part.png',o); print('PICTURE',i,'seconds',round(time.time()-t0),flush=True)
