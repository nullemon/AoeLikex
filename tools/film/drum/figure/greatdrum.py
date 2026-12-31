"""The one great war drum (nagara) of the film, for scenes 1, 7 and 10a: a metre wide, straight before the man, beaten with both hands.
great(hit={'R':metres,'L':metres}) -> an empty with the whole drum, middle of the skin at 0, looking up; place it with .location.   R0 half width, SPOT[S] where each stick falls (x to his left, y towards him)"""
import math, numpy as np, bpy
import drums, gun
R0=.50; SPOT=dict(R=(-.115,.005),L=(.115,.005))
def hide2(R):
    """the skin of drums.py, worn dark and smooth in two places: under the right and under the left stick"""
    m=drums.hide(R); T=m.node_tree; n=T.nodes; L=T.links; sq=[q for q in n if q.type=='MATH' and q.operation=='SQRT'][0]; tc=[q for q in n if q.type=='TEX_COORD'][0]
    to=[l.to_socket for l in sq.outputs[0].links]; wear=[t for t in to if t.node.type=='MATH']      # only the worn place, not the dark edge
    d=[]
    for S in 'RL': v=n.new('ShaderNodeVectorMath'); v.operation='DISTANCE'; L.new(tc.outputs['Object'],v.inputs[0]); v.inputs[1].default_value=(*SPOT[S],0); d.append(v.outputs['Value'])
    k=n.new('ShaderNodeMath'); k.operation='SMOOTH_MIN'; L.new(d[0],k.inputs[0]); L.new(d[1],k.inputs[1]); k.inputs[2].default_value=.05
    for t in wear: L.new(k.outputs[0],t)
    b=[q for q in n if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Specular IOR Level'].default_value=.05; [setattr(q.inputs[1],'default_value',-.20) for q in n if q.type=='MATH' and q.operation=='MULTIPLY' and abs(q.inputs[1].default_value-.14)<1e-4]      # or the blue dawn lies on the worn places like two lamps
    return m
def great(hit=None,R=R0,mats=None,seed=5,floor=.93):
    mats=mats or (drums.copper(),hide2(R),gun.cord('drcord',(.44,.34,.22)),gun.leather('griplea',(.09,.035,.018))); e=drums.drum('great',R,mats,seed,0.,44,floor); hit=hit or {}
    for o in e.children:
        if o.name.startswith('bowl'):      # the kettle is open at the top: its lid shone red through the skin at the blow
            import bmesh; b=bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); top=max(v.co.z for v in b.verts); dead=[q for q in b.faces if all(v.co.z>top-.004 for v in q.verts)]; bmesh.ops.delete(b,geom=dead,context='FACES'); b.to_mesh(o.data); b.free(); print('kettle opened, faces',len(dead))
        if not o.name.startswith('hide'): continue
        q=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); r=np.linalg.norm(q[:,:2],axis=1)/R; edge=np.clip(1-r**6,0,1)*(r<.985)
        for S,a in hit.items(): x=np.linalg.norm(q[:,:2]-np.array(SPOT[S]),axis=1)/R; q[:,2]+=edge*(-a*np.exp(-(x/.34)**2)+a*.10*np.cos(x*26)*np.exp(-x*1.5))
        o.data.vertices.foreach_set('co',q.ravel()); o.data.update()
    return e
