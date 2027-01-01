"""makes stage1m.py and stage2m.py (men who move) out of the delivered stage1.py and stage2.py"""
s=open('stage1.py',encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b,n)
rep("import mh, skin, body, men, pose, common, cloth","import mh, skin, body, watch as men, pose, common, cloth, act")
a=s.index("F0,F1,F2=1"); b=s.index("top,zw=cloth.coat_top")
s=s[:a]+"""K=50; A=C['act']; fit=18; F0=A['f0']-fit-12+K; F2=A['f1']+1+K; BF=A['f0']+K; sc.frame_start=F0; sc.frame_end=F2; A={**A,'f1':A['f1']+1}; r,out=act.act(arm,A,L); act.keys(arm,r,out,A,fit)
G=dict(x=0,z=float(L['leye'][2]),yb=0); sc.frame_set(F0)
"""+s[b:]
rep("sc.frame_set(1)\n","sc.frame_set(F0)\n")
a=s.index("for f in range(F0,F2+1):"); b=s.index("head=arm.pose.bones['head']")
s=s[:a]+"""T={k:[] for k in ('body','coat','skirt','trousers','head')}; hb=arm.pose.bones['head']
def grab(o,dg):
    e=o.evaluated_get(dg); m=e.to_mesh(); a=np.zeros(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',a); e.to_mesh_clear(); return a.reshape(-1,3)
for f in range(F0,F2+1):
    sc.frame_set(f)
    if f%10==0: print('frame',f,round(time.time()-t0),'s',flush=True)
    if f<BF: continue
    dg=bpy.context.evaluated_depsgraph_get()
    for o in (b,top,sk,tr): T[o.name].append(grab(o,dg))
    T['head'].append(np.array(hb.matrix@hb.bone.matrix_local.inverted()))
    if f==BF:
        for o in (b,top,sk,tr):
            m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=common.link(bpy.data.objects.new('fin_'+o.name,m)); q.hide_viewport=True
            if o is not b:
                R=np.zeros(len(o.data.vertices)*3,'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co',R); m.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',R)
        M=hb.matrix@hb.bone.matrix_local.inverted(); bones={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}
fr=list(range(A['f0'],A['f1']+1)); n=len(fr); assert len(T['head'])==n,(len(T['head']),n)
foot=lambda b: np.array([Fk[b] for Fk in FK])
FK=[]
for f in fr:
    r.B=[m.copy() for m in out[f][0]]
    for i in range(len(r.names)):
        if r.par[i]<0: r.down(i)
    FK.append({b:r.delta(b) for b in ('foot.L','foot.R','toe3-1.L','toe3-1.R')})
np.savez(common.TMP+who+'.npz',f=fr,spear=np.array([out[f][1] for f in fr]),shield=np.array([out[f][2] for f in fr]),**{k.replace('.','_').replace('-','_'):foot(k) for k in FK[0]},**{k:np.array(v,'f') for k,v in T.items()})
for o in bpy.data.objects:
    if o.name.startswith('fin_'): o.hide_viewport=False
"""+s[b:]
rep("head=arm.pose.bones['head']; M=head.matrix@head.bone.matrix_local.inverted()\n","")
rep("bones={p.name:[list(p.head),list(p.tail)] for p in arm.pose.bones}; ","")
rep("s(sk,air=2.0,","s(sk,air=.45,mass=.38,quality=9,")
open('stage1m.py','w',encoding='utf8').write(s)

s=open('stage2.py',encoding='utf8').read()
rep("world, men, cloth, mh","world, watch as men, cloth, mh, kit")
a=s.index("v0=mh.shape("); b=s.index("import body as body"); s=s[:a]+"v0=mh.shape(**C['shape']); "+s[b:]
rep("la=bm.verts.layers.float_vector['rest'];","la=bm.verts.layers.float_vector['rest'];")
rep("bm=bmesh.new(); bm.from_mesh(b.data)","b.data.attributes.new('vid','INT','POINT').data.foreach_set('value',np.arange(len(b.data.vertices),dtype='i')); bm=bmesh.new(); bm.from_mesh(b.data)")
rep("mat(coat,cm); mat(ob['skirt'],cm)","kit.quilt(cm,C.get('quilt')); mat(coat,cm); mat(ob['skirt'],cm)")
rep("(tors-","(tors-") if "(tors-" in s else None
a=s.index("# powder horn on his right hip"); b=s.index("# pouch with flap"); s=s[:a]+s[b:]
a=s.index("# coil of match cord"); b=s.index("# hanging ends of the sash"); s=s[:a]+s[b:]
a=s.index("# ---- shoes"); b=s.index("print('built'"); s=s[:a]+"kit.shoes(v0,C); kit.arms(C,sc)\n"+s[b:]
rep("[-.7,-.7,0]","[0,-1,0]")
open('stage2m.py','w',encoding='utf8').write(s)
