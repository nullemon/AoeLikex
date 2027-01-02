"""What all shots of part C share: the crowd in Blender, land, light, passes for the air, camera.
The air (mist, dust, light) is not drawn by Blender: every picture is written without it, with three even-edged passes (far: d/(d+60); high: height; who: what it is), and air.py lays mist and dust between the ranks afterwards."""
import sys,os,math,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.environ['SCENE2'],os.path.join(H,'..','..'),os.path.join(H,'..','..','..','..','blender'),os.path.join(H,'..','..','..','men','scripts')]
import mh, field, common, bpy, numpy as np
from mathutils import Matrix, Vector
from skin import NT
TMP=os.environ['HERO_TMP']
TURBAN=([(0,(.62,.22,.03)),(.28,(.50,.05,.03)),(.50,(.70,.55,.34)),(.68,(.66,.36,.04)),(.9,(.28,.05,.04))],[(0,(.11,.13,.17)),(.3,(.34,.36,.39)),(.55,(.06,.07,.10)),(.8,(.19,.22,.26))])      # ours: saffron, red, cream; theirs: slate, grey, blue-black
def crowdmat(name='crowd',shine=1.,side=0):
    """cloth takes the colour of the man's side (object colour; its fourth number = how much), everything else keeps its own"""
    N=NT(bpy.data.materials.new(name)); c=N.attr('c').outputs[0]; g=N.attr('g').outputs['Fac']; oi=N.add('ShaderNodeObjectInfo'); r=oi.outputs['Random']; r2=N.math('FRACT',N.math('MULTIPLY',r,17.31)); P=N.add('ShaderNodeTexCoord').outputs[3]; k=N.rng(N.noise(P,30,4,.6),.3,.7,.66,1.26); isq=lambda v: N.math('COMPARE',g,v,.4)
    cloth=isq(0); pl=isq(9); lum=N.add('ShaderNodeRGBToBW',{0:c}).outputs[0]; lum=N.rng(lum,.02,.45,.55,1.25); tint=N.mix(1,oi.outputs['Color'],N.add('ShaderNodeCombineColor',{0:lum,1:lum,2:lum}).outputs[0],'MULTIPLY'); tint=N.add('ShaderNodeHueSaturation',{'Hue':N.rng(r,0,1,.485,.515),'Saturation':N.rng(r2,0,1,.7,1.1),'Value':N.rng(r2,0,1,.62,1.25),'Color':tint}).outputs[0]
    legs=N.mix(1,N.mix(N.rng(r2,0,1),(.50,.43,.32),(.30,.25,.18)),N.mix(.35,(1,1,1),oi.outputs['Color']),'MULTIPLY'); r3=N.math('FRACT',N.math('MULTIPLY',r,91.7)); tur=N.mix(oi.outputs['Object Index'],N.ramp(r3,TURBAN[0],'CONSTANT'),N.ramp(r3,TURBAN[1],'CONSTANT')) if side==2 else N.ramp(r3,TURBAN[side],'CONSTANT'); col=N.mix(N.math('MULTIPLY',cloth,oi.outputs['Alpha']),c,tint); col=N.mix(N.math('MULTIPLY',isq(12),oi.outputs['Alpha']),col,legs); col=N.mix(N.math('MULTIPLY',isq(13),oi.outputs['Alpha']),col,tur); col=N.mix(1,col,k,'MULTIPLY'); iron=N.math('MAXIMUM',isq(1),pl); hide=isq(5); col=N.mix(hide,col,N.mix(1,col,(.50,.50,.53),'MULTIPLY'))
    b=N.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':N.math('SUBTRACT',.80,N.math('MULTIPLY',iron,.42)),'Metallic':N.math('MULTIPLY',iron,.9*shine),'Sheen Weight':.10,'Normal':N.bump(N.math('ADD',N.noise(N.scale(P,(1.,1.,2.6)),7,6,.7),N.math('MULTIPLY',N.noise(P,38,4,.7),.35)),N.mix(hide,(.02,.02,.02),(.055,.055,.055)),1.)}); N.out(b); passes(N); return N.m
def passes(N,who=0.):
    d=N.add('ShaderNodeCameraData').outputs[2]; f=N.math('DIVIDE',d,N.math('ADD',d,60.)); z=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeNewGeometry').outputs[0]}).outputs[2]
    for n,v in (('far',f),('high',z),('who',who)): a=N.add('ShaderNodeOutputAOV',aov_name=n); N.set(a,1,v)
def passes_on(mat,who=0.): N=NT.__new__(NT); N.m=mat; N.t=mat.node_tree; N.n=mat.node_tree.nodes; passes(N,who)
class Cast:
    """loops of cast.py; frames of a loop are meshes that stay alive, a man is moved by giving him the next one"""
    def __init__(s,names,mat,fine=1):
        s.m=mat; s.L={}; s.n={}; s.me={}; s.obs=[]; s.fine=fine; s.hold=bpy.data.collections.new('hold')
        for k in names:
            part=k[-1] if k[-1] in 'hm' else ''; z=np.load(f'{TMP}/c_{k.rstrip("hm")}.npz'); o=z['o']; s.L[k]=float(z['L']); V=z['v'].astype('f4')*o[3]+o[:3]; n=len(V); s.n[k]=n*fine; M=[]; F=z['f']; l=np.stack([np.linalg.norm(V[:,F[:,a]]-V[:,F[:,b]],axis=-1) for a,b in ((0,1),(1,2),(2,0))],0).max(0); g=z['g'][F[:,0]]; F=F[~((l.max(0)>.12)&(l.max(0)>2*np.maximum(l.min(0),.008))&np.isin(g,(4,5,7,12)))]      # where two legs touched when the figure was thinned out, a skin was left hanging between them
            if part: gg=z['g'][F]; hz=V[0][F][...,2].mean(1); m=(np.isin(gg,(7,12,13,9,10)).sum(1)>=2)|(hz>1.44)&(np.isin(gg,(0,1,2,11)).sum(1)>=2)&(np.abs(V[0][F][...,0].mean(1))<1.0)|(hz>2.05)&~np.isin(gg,(3,4)).any(1)|(V[0][F][...,0].mean(1)>1.55); F=F[m if part=='m' else ~m]      # the rider alone (m), the horse alone (h): he falls, the horse does not
           
            for i in range(n):
                for j in range(fine): w=j/fine; v=V[i]*(1-w)+V[(i+1)%n]*w if j else V[i]; v=v.copy(); v[:,2]=np.maximum(v[:,2],.003) if k[0] in 'rw' else v[:,2]; M.append(field.mesh(k,v,F,[mat],c=z['c'],g=z['g'].astype('f4')))
            s.me[k]=M
    def add(s,name,col=(1,1,1,0)): o=bpy.data.objects.new(name,s.me[name][0]); o.color=col; bpy.context.scene.collection.objects.link(o); s.obs.append(o); return o
    def put(s,o,name,way,x,y,z,yaw,size=1.,lean=0.,fall=0.,off=None,low=0.):
        """way: metres he has gone along his own line; yaw: degrees, 0 = towards +X"""
        n=s.n[name]; i=int(round((way/size/s.L[name]%1)*n))%n; o.data=s.me[name][i]; o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Z')@(Matrix.Translation(off) if off else Matrix())@Matrix.Rotation(fall,4,'X')@Matrix.Rotation(-lean,4,'Y')@Matrix.Translation((0,0,-low))@Matrix.Scale(size,4)
def start(w,spp,noise=.03,h=None,bounces=3):
    common.reset(); sc=common.setup((w,h or round(w*9/16/2)*2),spp,noise); c=sc.cycles; c.max_bounces=bounces; c.diffuse_bounces=2; c.transparent_max_bounces=10; c.sample_clamp_indirect=4; c.denoising_prefilter='FAST'; sc.render.use_persistent_data=True; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.cycles_curves.shape='RIBBONS'
    v=bpy.context.view_layer
    for n in ('far','high','who'): a=v.aovs.add(); a.name=n; a.type='VALUE'
    I=sc.render.image_settings; I.media_type='MULTI_LAYER_IMAGE'; I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='16'; I.exr_codec='ZIP'; return sc
def sky(low,top,strength=1.):
    w=bpy.data.worlds.new('sky'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); N=NT(w); e=N.add('ShaderNodeSeparateXYZ',{0:N.add('ShaderNodeTexCoord').outputs[0]}).outputs[2]; N.set(N.add('ShaderNodeOutputWorld'),0,N.add('ShaderNodeBackground',{0:N.mix(N.rng(e,-.05,.7,0,1,True),low,top),1:strength}))
def write(path): bpy.context.scene.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
def earth(name,a,b,scale=.8,bump=.25,rough=.9,own=False):
    N=NT(bpy.data.materials.new(name)); P=N.add('ShaderNodeTexCoord').outputs[3] if own else N.add('ShaderNodeNewGeometry').outputs[0]; n=N.noise(P,scale,8,.65); q=N.noise(P,scale*.13,4,.5); c=N.mix(N.rng(n,.35,.65),a,b); c=N.mix(N.rng(q,.35,.65,0,.6),c,N.mix(1,c,(.62,.66,.55),'MULTIPLY')); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':rough,'Specular IOR Level':.2,'Normal':N.bump(N.noise(P,3.,7,.7),bump,.8)})); passes(N); return N.m
def sheet(name,x,y,f,mat): X,Y=np.meshgrid(x,y,indexing='ij'); return common.link(bpy.data.objects.new(name,field.mesh(name,np.stack([X,Y,f(X,Y)],-1).reshape(-1,3),field.quads(*X.shape),[mat])))
def quiet(o): o.visible_shadow=False; return o
