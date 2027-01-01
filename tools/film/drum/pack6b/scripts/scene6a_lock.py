"""Scene 6a with living locks: the match cord hangs free beside the gun with a loose end (it was wound round the neck of the stock and seemed to grow out of the fist), the arm with the match falls into the pan at the shot and rises again,
the glowing end glows, the notch that floated behind the sight is gone. Everything else is scene6a.py, same seed.   PART=x0,x1,y0,y1 (0..1, y from below) draws only that part.
LOCKS=b does the same for scene 6b, LOCKS=c for its new version scene6c.py.
python scene6a_lock.py first last width samples folder [step]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np
from mathutils import Matrix, Vector
import common, gun, scene6a as A
if os.environ.get('LOCKS') in ('b','c'): S=__import__('scene6'+os.environ['LOCKS']); FIRE=S.FIRE[1:]
else: S=A; FIRE=A.FIRE
T=[0.]; old=common.render; PIV=Vector((0,-.352,.012)); a_=np.linspace(0,1,30); TIP=np.array([-.016,-.355-.03*math.sin(2.4)*1.2-.012,.012+.047*math.sin(1.75)])
def W(o):
    M=o.matrix_basis.copy(); return (W(o.parent)@o.matrix_parent_inverse@M) if o.parent else M
def angle(d):
    """how far the arm has fallen (radians), d seconds after the pan catches"""
    if d<-.055: return .0
    if d<0: return math.radians(43)*((d+.055)/.055)**2
    if d<.085: return math.radians(43-5*math.sin(math.pi*d/.085))
    return math.radians(43)*(1-A.ease((d-.62)/.75)*.92)
def cordline(th,d,i):
    R=np.array(Matrix.Rotation(th,3,'X')); p=np.array(PIV); rot=lambda q: p+R@(np.asarray(q)-p); tip=rot(TIP); s=.010*math.exp(-max(0,d)*2.2)*math.sin(max(0,d)*11) if d>0 else 0.; s+=.0018*math.sin(T[0]*2.1+i*1.7)
    z=tip[2]; y=tip[1]
    return [rot(TIP+[0,-.012,-.008]),rot(TIP+[0,-.004,0]),rot(TIP+[-.002,.009,.004]),rot(TIP+[-.014,.019,.003]),np.array([-.043,y+.016,z-.022]),np.array([-.050,y+.011+s*.3,min(z-.055,.004)]),np.array([-.049,y+.006+s*.7,-.040]),np.array([-.047,y+.004+s,-.070]),np.array([-.050,y-.006+s*1.3,-.094]),np.array([-.060,y-.022+s*1.5,-.103])]
def render():
    sc=bpy.context.scene; D=bpy.data.objects
    men=[(int((o.name+'.000').split('.')[1]),o.instance_collection.name,o.matrix_world.copy()) for o in list(sc.objects) if o.type=='EMPTY' and o.instance_type=='COLLECTION' and o.instance_collection and o.instance_collection.name.startswith('man_') and not o.instance_collection.name.split('.')[0].endswith('_bare')]; men.sort(key=lambda q:q[0]); parts={}
    for c in sorted({q[1] for q in men}):      # names and places first, then build: Blender moves its lists when objects are added
        N_=[o.name for o in bpy.data.collections[c].all_objects]; L=[n for n in N_ if n.split('.')[0] in ('serpent','jaw','ember')]; M=[n for n in N_ if n.startswith('match')]; g=W(D[L[0]].parent); parts[c]=([(n,g.inverted()@W(D[n])) for n in L],g,D[M[0]].data.materials[0].name)
        for n in N_:
            if n in L or n in M or n.startswith('notch'): D[n].hide_render=True
    for m in [bpy.data.materials[k] for k in sorted({D[n].data.materials[0].name for v in parts.values() for n,_ in v[0] if n.startswith('ember')})]:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); q=b.inputs['Emission Strength']
        if q.links: k=m.node_tree.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=4.; f=q.links[0].from_socket; m.node_tree.links.new(f,k.inputs[0]); m.node_tree.links.new(k.outputs[0],q)
    for i,(_,c,Mw) in enumerate(men):
        L,g,mat=parts[c]; d=T[0]-FIRE[i] if i<len(FIRE) else -9.; th=angle(d); X=Mw@g; R=Matrix.Translation(PIV)@Matrix.Rotation(th,4,'X')@Matrix.Translation(-PIV)
        for n,loc in L: q=D[n].copy(); q.hide_render=False; q.parent=None; sc.collection.objects.link(q); q.matrix_world=X@R@loc
        for q in gun.rope('cordfree',gun.spline(cordline(th,d,i),80),.0032,bpy.data.materials[mat]): q.matrix_world=X
    import turban_end
    if os.environ.get('LOCKS')=='c': turban_end.TIME=T[0]
    for c in [q for q in bpy.data.collections if q.name.startswith('man')]: turban_end.mend(c,W)
    for m in bpy.data.materials:      # softer rims for the flames
        if m.name.startswith(('muzzle','pan')) and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='MATH' and n.operation=='POWER': n.inputs[1].default_value=3.
    if os.environ.get('PART'): r=sc.render; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,os.environ['PART'].split(','))
    old()
common.render=render
if __name__=='__main__':
    a,b,w,spp,d=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(d,exist_ok=True)
    for i in range(a,b+1,st):
        o=os.path.join(d,'%04d.png'%(i+1000))
        if os.path.exists(o) and os.path.getsize(o)>1000: continue
        t0=time.time(); T[0]=i/24; q=o+'.part.png'; n=S.draw(i/24,w,spp,q); os.replace(q,o); print('PICTURE',i,'puffs',n,'seconds',round(time.time()-t0),flush=True)
