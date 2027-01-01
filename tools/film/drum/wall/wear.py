"""Nothing is new and washed: dust of the march and sweat on cloth, leather that is worn, dull and scratched shields, sweat on the faces, eyes in the shadow of the brow. Laid over the materials that are there."""
import base, bpy, math
from skin import NT
def _nt(m): N=NT.__new__(NT); N.m=m; N.t=m.node_tree; N.n=m.node_tree.nodes; return N
def _under(N,name):
    """what goes into 'Base Color' of every shader of the cloth"""
    return [(n,i) for n in N.n if n.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT') for i in n.inputs if i.name in ('Base Color','Color') and i.is_linked]
def over(N,f):
    done={}
    for n,i in _under(N,None):
        s=i.links[0].from_socket; k=s.as_pointer()
        if k not in done: done[k]=f(s)
        N.t.links.new(done[k],i)
DRY=set()      # names of the men whose clothes have no sweat marks: under a raised arm the mark's edge shows as a round grey patch (scene10b.py)
def cloth(m,hem,seed=0.,neck=1.45,dry=False):
    """rest: the point on the uncut coat: sweat under the arms, on chest and back; dust on shoulders and sleeves; earth on the hem"""
    N=_nt(m); P=N.attr('rest').outputs[1]; s=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; off=N.add('ShaderNodeVectorMath',{0:P,1:(seed*3.1,seed*1.7,0)},operation='ADD').outputs[0]; a=N.noise(off,6,6,.65,.4); b=N.noise(off,28,5,.65); ax=N.math('ABSOLUTE',s[0])
    d=lambda x,y,z,r: N.rng(N.add('ShaderNodeVectorMath',{0:N.add('ShaderNodeCombineXYZ',{0:ax,1:s[1],2:s[2]}),1:(x,y,z)},operation='DISTANCE').outputs[1],r*.45,r,1,0,True)
    wet=N.math('MAXIMUM',N.math('MAXIMUM',d(.19,0,neck-.17,.17),N.math('MULTIPLY',d(0,-.12,neck-.10,.19),.75)),N.math('MULTIPLY',d(0,.12,neck-.16,.22),.9)); wet=N.math('MULTIPLY',N.rng(N.math('ADD',wet,N.math('MULTIPLY',N.math('SUBTRACT',a,.5),.9)),.42,.62,0,.62,True),N.rng(s[2],.95,1.05,0,1))
    if dry: wet=0.
    low=N.math('MULTIPLY',N.rng(N.math('ADD',s[2],N.math('MULTIPLY',N.math('SUBTRACT',a,.5),.30)),hem-.01,hem+.26,.88,0,True),N.rng(b,.30,.62,.35,1)); spots=N.math('MULTIPLY',N.rng(a,.55,.72,0,1),N.rng(b,.42,.66,0,.55)); arm=N.math('MULTIPLY',N.rng(ax,.24,.55),N.rng(a,.38,.62,0,.55)); dirt=N.math('MAXIMUM',N.math('MAXIMUM',low,spots),arm)
    def f(c): c=N.mix(wet,c,N.mix(1,c,(.50,.44,.38),'MULTIPLY')); return N.mix(dirt,c,N.mix(.35,(.235,.150,.030),N.mix(1,c,(.45,.36,.27),'MULTIPLY')))
    over(N,f)
def torn(m,hem):
    """a few tears and threads at the hem"""
    N=_nt(m); P=N.attr('rest').outputs[1]; s=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; an=N.math('ARCTAN2',s[0],s[1]); q=N.add('ShaderNodeCombineXYZ',{0:N.math('MULTIPLY',an,7.),1:0,2:0}); n=N.noise(q,1.6,5,.75); t=N.noise(N.add('ShaderNodeCombineXYZ',{0:N.math('MULTIPLY',an,60.),1:N.math('MULTIPLY',s[2],3.),2:0}),2.,3,.6); up=N.math('ADD',N.rng(n,.56,.74,0,.030),N.math('MULTIPLY',N.math('SUBTRACT',t,.4),.03)); out=next(x for x in N.n if x.type=='OUTPUT_MATERIAL'); old=out.inputs[0].links[0].from_socket; k=N.math('LESS_THAN',N.math('SUBTRACT',s[2],hem+.002),up); N.set(out,0,N.add('ShaderNodeMixShader',{0:k,1:old,2:N.add('ShaderNodeBsdfTransparent')}).outputs[0])
def generic(m,k=.6,seed=0.):
    """sash, turban, belts, seams: dust and grease in patches"""
    N=_nt(m); P=N.add('ShaderNodeTexCoord').outputs[3]; a=N.noise(P,9,6,.68,.5); b=N.noise(P,45,5,.65); d=N.math('MULTIPLY',N.rng(a,.45,.68,0,k),N.rng(b,.32,.62,.4,1)); over(N,lambda c: N.mix(d,c,N.mix(.4,(.24,.155,.09),N.mix(1,c,(.45,.37,.30),'MULTIPLY'))))
def shield(m):
    """dull hide: long scratches down to the lighter skin, rubbed rim, dust in the grain"""
    N=_nt(m); P=N.add('ShaderNodeTexCoord').outputs[3]; sc=None
    for k,(r,x) in enumerate((((1,16,1),0),((14,1.5,1),1),((9,12,1),2))):
        w=N.add('ShaderNodeMapping',{'Vector':P,'Rotation':(0,0,.6*k+.3),'Scale':r}); q=N.noise(w,9+3*k,2,.4); l=N.rng(N.math('ABSOLUTE',N.math('SUBTRACT',q,.5)),0,.012,1,0,True); l=N.math('MULTIPLY',l,N.rng(N.noise(P,7+k,3,.6),.50,.60)); sc=l if sc is None else N.math('MAXIMUM',sc,l)
    s=N.add('ShaderNodeSeparateXYZ',{0:P}).outputs; rad=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',s[0],s[0]),N.math('MULTIPLY',s[1],s[1]))); rim=N.math('MULTIPLY',N.rng(rad,.235,.283,0,1),N.rng(N.noise(P,22,4,.6),.40,.60)); du=N.rng(N.noise(P,7,6,.72),.40,.72,.05,.38); over(N,lambda c: N.mix(N.math('MULTIPLY',N.math('MAXIMUM',sc,N.math('MULTIPLY',rim,.8)),.75),N.mix(du,c,(.125,.080,.048)),(.20,.125,.072)))
    for n in N.n:
        if n.type=='BSDF_PRINCIPLED': N.set(n,'Roughness',N.rng(N.noise(P,14,5,.65),.3,.7,.50,.80)); n.inputs['Coat Weight'].default_value=0.
def sweaty(m,k=1.):
    """a thin wet layer in patches on brow, nose, cheeks and neck; dust in the folds"""
    N=_nt(m); b=next(n for n in N.n if n.type=='BSDF_PRINCIPLED'); P=N.attr('rest').outputs[1]; w=N.rng(N.noise(P,30,5,.62),.38,.60,.25,1,True); f=N.rng(N.noise(P,210,4,.6),.35,.62,.35,1,True); N.set(b,'Coat Weight',N.math('MULTIPLY',N.math('MULTIPLY',w,f),.75*k,clamp=True)); N.set(b,'Coat Roughness',.21); d=N.math('MULTIPLY',N.rng(N.noise(P,17,6,.66),.50,.70,0,.42),N.rng(N.noise(P,120,4,.6),.35,.62,.4,1)); over(N,lambda c: N.mix(d,N.mix(1,c,(1.13,.94,.80),'MULTIPLY'),N.mix(1,c,(.80,.60,.45),'MULTIPLY')))      # warmer, as in new-man.jpg
def eyeball(m,white=.33):
    """less white: eyes that have looked into sun and dust; the lids' shade lies on their upper part"""
    N=_nt(m)
    def f(c): s=N.add('ShaderNodeSeparateXYZ',{0:N.attr('eyeco').outputs[1]}).outputs; return N.mix(1,N.mix(1,c,(white,white*.93,white*.86),'MULTIPLY'),N.mix(N.rng(s[1],-.10,.45),(1,1,1),(.34,.28,.24)),'MULTIPLY')
    over(N,f)
def dress(A,hem,near=True):
    """all that belongs to one man of actor.py"""
    seen=set()
    for o in [bpy.data.objects[n] for n in A.o if n in bpy.data.objects]+[A.body]:
        k=o.name.split('.')[0]
        for m in (o.data.materials if o.type in('MESH','CURVES') else []):
            if m is None or m.name in seen: continue
            seen.add(m.name); q=m.name.split('.')[0]; sd=(sum(map(ord,A.name))%17)/3.
            if q in('coat_cloth','trouser_cloth'): cloth(m,hem if q=='coat_cloth' else .10,sd,dry=A.name in DRY); (torn(m,hem) if q=='coat_cloth' and A.name not in('rider9','rider10') else None)
            elif q in('trim','hemtrim','sash_cloth','turban_cloth'): generic(m,.45 if q=='turban_cloth' else .75,sd)
            elif q=='eyeball': eyeball(m)
            elif k.startswith('skin_'): sweaty(m)
