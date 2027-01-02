"""Draws the land of a century and its people.   python draw8.py land <century> <width> <samples> <folder> [quick]     -> land<c>.exr: picture (linear), Z
   python draw8.py people <century> <first> <last> <width> <samples> <folder> [step]   -> p<c>_<k+100>.exr
Land stands still: land, river, hill, fort, sky."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from set8 import *
import set8, things8 as T8
def exr(s,out,z=True):
    v=s.view_layers[0]; v.use_pass_z=z; I=s.render.image_settings
    try: I.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='32'; I.exr_codec='ZIP'; s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
def land(c,w,spp,out,quick=False):
    common.reset(); A=air(c); A.world(); G=lawn(c); t=time.time(); G.mesh(A,(0.,1.),-44*D,44*D,rmax=3800,near=70,nr=700 if not quick else 300,na=800 if not quick else 300); water(A); cliffs(c,A); plants(c,A,G,quick)
    if c>=4: T8.wall(A,gap=c==6)
    lights(c); s=look(w,spp); print('built',round(time.time()-t),'s',flush=True)
    if os.environ.get('PART'): r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['PART'].split(',')); out=out[:-4]+'_part.exr'      # only a piece: patch8.py lays it into the whole
    exr(s,out); print('LAND',c,round(time.time()-t),'s',field.peak(),'GB',flush=True)
# ---- the people
def folk(A):
    """the stuff of all figures: colour of each point, each man a little lighter or darker than his neighbour"""
    N=NT(bpy.data.materials.new('folk')); c=N.attr('c').outputs[0]; g=N.attr('g').outputs['Fac']; oi=N.add('ShaderNodeObjectInfo'); P=N.add('ShaderNodeTexCoord').outputs[3]; k=N.rng(N.noise(P,34,3,.6),.3,.7,.46,.80); c=N.mix(1,N.mix(1,c,oi.outputs['Color'],'MULTIPLY'),k,'MULTIPLY'); near=lambda v: N.math('MULTIPLY',N.math('GREATER_THAN',g,v/6-.08),N.math('LESS_THAN',g,v/6+.08)); iron=near(1); brass=near(2); hide=near(5); met=N.math('ADD',N.math('MULTIPLY',iron,.75),N.math('MULTIPLY',brass,.95)); N.out(N.add('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.math('SUBTRACT',.84,N.math('MULTIPLY',met,.48)),'Metallic':met,'Sheen Weight':.12,'Normal':N.mix(hide,N.bump(N.noise(N.scale(P,(1.,1.,.3)),17,3,.6),.03,.8),N.bump(N.noise(N.scale(P,(1.,1.,2.4)),7,5,.7),.06,1.))})); A.veil([N.m]); return N.m
class Field:
    """a century with its people: built once, then to(k) sets picture k"""
    def __init__(s,c,w,spp,floor=False,only=None):
        import people8 as P; s.c=c; s.P=P; common.reset(); A=s.A=air(c); A.world(); s.G=lawn(c); s.m=folk(A); s.Z={}; s.M={}; s.W=P.crowd(c); s.O=[]
        if only: s.W=[q for q in s.W if only(q)]
        bpy.context.scene.world.cycles_visibility.camera=False
        for w_ in s.W: o=common.link(bpy.data.objects.new('p',s.shape(w_.n,0))); o.color=(*w_.tint,1); o.pass_index=1; s.O.append(o)
        s.ground=np.array([0. if q.z is None else q.z for q in s.W]); s.onland=np.array([q.z is None for q in s.W])
        s.things=[]; s.fx=[]
        if c==4: M=T8.mats(A); s.things=[T8.Thrower(M,x,-f,float(s.G.height(x,-f)),P.aim4(i),when,math.hypot(P.HIT4[i][0]-x,P.HIT4[i][1]+f)) for i,(x,f,when) in enumerate(P.THROW)]; [T8.ram(M,x,-f,float(s.G.height(x,-f)),t) for x,f,t in ((-17.5,98,-16),(28,42,-50))]
        if c==6: M=T8.mats(A); s.things=[T8.Gun(M,x,-f,float(s.G.height(x,-f)),P.aim6(i),P.FIRE6[i]) for i,(x,f) in enumerate(P.GUNS)]; s.fall=T8.Fall(A) if hasattr(T8,'Fall') else None
        for o in bpy.data.objects: o.pass_index=1; o.visible_camera=not floor
        if floor:      # the land takes their shadows
            a=np.linspace(-34*D,34*D,420); q=np.r_[np.linspace(22,80,260),np.geomspace(80.4,420,200)]; R,An=np.meshgrid(q,a,indexing='ij'); X,Y=-R*np.sin(An),-R*np.cos(An); g=common.link(bpy.data.objects.new('floor',field.mesh('floor',np.stack([X,Y,s.G.height(X,Y)],-1).reshape(-1,3),field.quads(460,420),[common.plain('floor',(.12,.10,.06),.95)]))); g.is_shadow_catcher=True; s.floor=g
        lights(c); sc=look(w,spp,.05); sc.render.film_transparent=True; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=1; sc.render.use_persistent_data=True; v=sc.view_layers[0]; v.use_pass_z=True; v.use_pass_object_index=True; sc.cycles.denoising_prefilter='FAST'; sc.cycles.denoising_quality='BALANCED'; s.sc=sc; r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,0,.64
        if os.environ.get('PART'): r=sc.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['PART'].split(','))
    def shape(s,n,j):
        if (n,j) not in s.M:
            if n not in s.Z: z=np.load(os.path.join(field.TMP,'c8_%s.npz'%n)); s.Z[n]={q:z[q] for q in z.files}
            z=s.Z[n]; o=z['x_o']; V=z['x_v'][j].astype('f')*o[3]+o[:3]; s.M[n,j]=field.mesh(n,V,z['x_f'],[s.m],c=z['x_c'],g=z['x_g']/6.)
        return s.M[n,j]
    def to(s,k):
        xy=np.array([q.place(k) for q in s.W]); gone=[]
        z=np.where(s.onland,s.G.height(xy[:,0],xy[:,1]),s.ground)
        for i,(q,o) in enumerate(zip(s.W,s.O)):
            n=q.n; f=getattr(q,'fall',None); x,y=xy[i]
            if f is not None and k>=f: n=q.who; x,y=q.place(f); m=min((k-f)//2,15); o.data=s.shape(n,m); zz=float(s.G.height(x,y))
            else:
                if n not in s.Z: s.shape(n,0)
                pr=int(s.Z[n]['p']); tot=int(s.Z[n]['n']); m=(((0 if q.freeze else k)+q.ph)%tot)//pr; o.data=s.shape(n,int(m)%len(s.Z[n]['x_v'])); zz=z[i]
            o.matrix_world=Matrix.Translation((x,y,zz+q.zoff))@Matrix.Rotation((q.turn-90)*D,4,'Z')@Matrix.Scale(q.size,4)
        s.at=[t.to(k) for t in s.things]
        if getattr(s,'fall',None): s.fall.to(k)
    def draw(s,k,out): s.to(k); s.sc.cycles.seed=k+50; exr(s.sc,out+'.part.exr'); os.replace(out+'.part.exr',out)
def people(c,a,b,w,spp,d,st=1,shade=False):
    """shade: only their shadows, a third as wide"""
    t=time.time(); F=Field(c,w//3 if shade else w,spp,shade); print('figures',len(F.W),'built',round(time.time()-t),'s',flush=True)
    for k in range(a,b+1,st):
        o=os.path.join(d,('s' if shade else 'p')+'%d_%03d.exr'%(c,k+100))
        if os.path.exists(o): continue
        t=time.time(); F.draw(k,o); print('PICTURE',c,k,round(time.time()-t,1),'s',field.peak(),'GB',flush=True)
if __name__=='__main__' and sys.argv[1]=='land': land(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),os.path.join(sys.argv[5],'land%s.exr'%sys.argv[2]),len(sys.argv)>6)

if __name__=='__main__' and sys.argv[1] in ('people','shade'): people(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7],int(sys.argv[8]) if len(sys.argv)>8 else 1,sys.argv[1]=='shade')
