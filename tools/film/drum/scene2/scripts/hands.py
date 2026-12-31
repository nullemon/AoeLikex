"""The backs of the hands: tendons, knuckles, creases over the finger joints, veins. Works on the finished, posed skin."""
import numpy as np, bpy
def detail(o,B,k=1.,seed=3):
    """o: the body with its subdivision; B: posed bones {name:(head,tail)}. The skin is made fine once and then lifted along its normals."""
    o.hide_viewport=False; o.data.update()
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=3
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); print('skin points',len(o.data.vertices),'->',len(me.vertices)); o.modifiers.clear(); o.data=me
    n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); H=np.zeros(n); rng=np.random.default_rng(seed); g=lambda d2,w: np.exp(-d2/(w*w))
    def seg(p,a,b): v=b-a; t=np.clip(((p-a)@v)/(v@v),0,1); r=p-a-t[:,None]*v; return (r*r).sum(1),t
    for S in 'LR':
        h=lambda q: np.array(B[q+'.'+S][0]); w=h('wrist'); J=[[h(f'finger{f}-{i}') for i in (1,2,3)] for f in (2,3,4,5)]; near=np.where(((P-(w+J[1][0])/2)**2).sum(1)<.17**2)[0]
        if not len(near): continue
        p,nn=P[near],N[near]; u=J[1][0]-w; u/=np.linalg.norm(u); a=J[3][0]-J[0][0]; d=np.cross(u,a); d/=np.linalg.norm(d); c=(J[0][1]+J[1][1]+J[2][1])/3-(J[0][0]+J[1][0]+J[2][0])/3
        if d@c>0: d=-d      # the fingers bend to the palm: the back is the other side
        on=np.clip((nn@d-.10)/.45,0,1); on=on*on*(3-2*on); x=np.zeros(len(near)); th=.012
        for i,f in enumerate(J):
            K=f[0]+d*th*.55; s0=w+d*th*.7+(f[0]-w-u*((f[0]-w)@u))*.35+u*.012; r2,t=seg(p,s0,K); lat=r2-((p-(s0+(K-s0)*t[:,None]))@d)**2; x+=.00125*np.sqrt(np.clip(t,0,1))*g(lat,.0024)*(r2<.02**2)                      # tendon
            dk=p-f[0]; dk=dk-(dk@d)[:,None]*d; x+=.0016*g((dk**2).sum(1),.0068)                                                      # knuckle
            if i<3: m=(f[0]+J[i+1][0])/2+u*.004; q=p-m; q=q-(q@d)[:,None]*d; x-=.0015*g((q**2).sum(1),.0056)                       # hollow between them
        v=np.zeros(len(near)); ac=a/np.linalg.norm(a); wd=np.linalg.norm(a); U_=(p-w)@u; A_=(p-w)@ac; Lh=(J[1][0]-w)@u
        for a0,a1,ph in ((-.18,-.30,.4),(.10,.22,2.1),(.30,.02,4.0)):
            y=((a0+(a1-a0)*U_/Lh)*wd)+.0032*np.sin(U_*105+ph)+.0016*np.sin(U_*230+ph*2); v=np.maximum(v,g((A_-y)**2,.0015)*np.clip(U_/.02,0,1)*np.clip((Lh*.86-U_)/.015,0,1))
        x+=.00075*v; H[near]+=x*on
        for f in J:                                                                                                              # the two joints of every finger
            for i in (1,2):
                e=f[i]; ax=f[i]-f[i-1]; ax/=np.linalg.norm(ax); q=p-e; r=np.linalg.norm(q,axis=1); b=f[0]-f[1] if i==1 else f[1]-f[2]; ot=(ax-( f[2]-f[1] if i==1 else ax)/max(1e-6,np.linalg.norm(f[2]-f[1] if i==1 else ax))); ot=ot-ax*(ot@ax); ot=ot/np.linalg.norm(ot) if np.linalg.norm(ot)>.05 else d
                fr=np.clip((nn@ot-.15)/.4,0,1)*np.clip((.0145-r)/.004,0,1); l=q@ax; H[near]+=fr*(.0006*g(l*l,.0055)-.00042*np.clip(np.sin(l*2*np.pi/.0026+1.2*np.sin((q@np.cross(ax,ot))*420)),0,1)**2*g(l*l,.0046))
    P=P+N*(H*k)[:,None]; me.vertices.foreach_set('co',P.ravel()); me.update(); me.shade_smooth(); print('hands: raised up to',round(H.max()*1000*k,2),'mm, lowered',round(H.min()*1000*k,2),'mm, points',n)
