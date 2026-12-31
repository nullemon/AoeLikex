"""The jointed puppets of the shadow theatre: every limb of a figure of the game is cut whole, by itself, from the 3D model (so nothing is missing under a joint),
and the way of every joint through walk, gallop and shot is taken from the game's own movement, seen exactly from the side.
   python pieces.py <folder> <elephant|horse|spear|archer> [red|blue]     -> <folder>/<kind>_<side>_<piece>.png (painted, pierced leather) and <kind>.json
json: ppu (picture points per metre-like unit), pieces: {img, at: joint in the picture, dir: way to its other end}, order from far to near, moves: {name: {piece: [[x, z, angle, stretch] ...]}}, go: ground covered in one round"""
import sys,os,json,math
OUT,KIND=sys.argv[1:3]; SIDES=sys.argv[3:] or ['red','blue']; HERE=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(HERE,'..','..','blender'); sys.path[:0]=[B,HERE]; os.makedirs(OUT,exist_ok=True)
UNIT={'elephant':'warelephant','horse':'horseman','spear':'spearman','archer':'archer'}[KIND]
sys.argv=['pixel_art.py',OUT,UNIT+':0']; src=open(os.path.join(B,'pixel_art.py')).read(); G={'__name__':'px','__file__':os.path.join(B,'pixel_art.py')}; exec(compile(src[:src.index("def render_dir(kind, d):")],'pixel_art.py','exec'),G); globals().update({k:v for k,v in G.items() if not k.startswith('__')})
import numpy as np, bpy, OpenEXR
from PIL import Image
from mathutils import Vector
from scipy import ndimage as nd
import people, leather
PPU=840 if KIND in('elephant','horse') else 1260      # (after the import: core.py has a PPU of its own)
W0,H0=(3000,3000) if KIND=='elephant' else (2600,2400) if KIND=='horse' else (2600,3200); g=scene(W0,H0,W0//2,H0-60); sc=bpy.context.scene; g.hide_render=True
J=Mounted(UNIT) if UNIT in MOUNTED else soldier(UNIT); MT=UNIT in MOUNTED; N=24; PI={}; upd=lambda: bpy.context.view_layer.update()
# ---------------------------------------------------------------- the moves
people.NW=N; WK={'spear':people.spear_walk,'archer':people.bow_walk}.get(KIND,lambda:None)()
if KIND=='elephant':
    import moves_elephant; K=moves_elephant.SCORE['warelephant']; K['walk']=[i/3 for i in range(N)]
if KIND=='horse':      # a trot for the slow march: the legs go in crossed pairs, half of the time each pair stands
    import moves_horse as mh; _m=mh.moment; LT=1.30
    def trot(t):
        c=lambda a,k=2: math.cos(2*math.pi*k*(t-a)); h={}
        for n,o_ in (('FL',0),('RR',0),('FR',.5),('RL',.5)):
            q=(t-o_)%1; f=n[0]=='F'; A=LT*.25
            if q<.5: h[n]=(A-LT*q+(.05 if f else .02),0,22*max(0,q-.36)/.14)
            else: u=(q-.5)*2; e=u*u*(3-2*u); h[n]=(-A+2*A*e+(.05 if f else .02),(.20 if f else .13)*math.sin(math.pi*u)**1.1,30*(1-u)**2)
        return mh.HO(z=-.020+.016*c(.30),pitch=-1.2*c(.05),neck=4+2*c(.1),head=-6-2*c(.15),tail=18+4*c(.2),swish=6*math.sin(2*math.pi*t),ears=(12,12),**h)
    def rides(t): r=mh.ride('horseman',t); return r
    mh.moment=lambda who,anim,i,n: (trot(i/n),rides(i/n)) if anim=='trot' else _m(who,anim,i,n)
def setpose(a,i):
    if KIND=='horse': J.pose('idle',0,1,0) if a=='idle' else J.pose(a,i,N,0)
    elif KIND=='elephant': J.pose(a,i,N,0)
    else:
        fr=[x for x in frames_of(UNIT) if x[0]==a]
        if a=='walk': apply(J,WK[i],0,a,i,fr[0][3])
        else: _,_,n,item,keys=fr[min(i,len(fr)-1)]; apply(J,frame_pose(UNIT,a,i,n,keys),0,a,i,item)
    upd()
MOVES={'horse':[('walk',N),('trot',N),('idle',1)],'elephant':[('walk',N),('attack',7)],'spear':[('walk',N),('attack',8),('idle',1)],'archer':[('walk',N),('attack',8),('idle',1)]}[KIND]
# ---------------------------------------------------------------- the pieces: name -> (joint that carries it, its other end: joint or offset, how it is chosen)
def man(P,pre,R,item,legs=True):
    """the pieces of one person; R: his table of joints. near = his right side"""
    for sd,q in (('L','f'),('R','n')):
        if legs: P[pre+'an'+q]=(R['an'+sd],(.10,0,0)); P[pre+'kn'+q]=(R['kn'+sd],R['an'+sd]); P[pre+'hip'+q]=(R['hip'+sd],R['kn'+sd])
        P[pre+'arm'+q]=(R['arm'+sd],R['el'+sd]); P[pre+'el'+q]=(R['el'+sd],R['hand'+sd]); P[pre+'hand'+q]=(R['hand'+sd],(.2,0,0))
    if R.get('shield'): P[pre+'shield']=(R['shield'],(0,0,.2))
    P[pre+'torso']=(R['pel'],R['neck']); P[pre+'head']=(R['neck'],(0,0,.2)); PI.setdefault('body',{})[pre]=(R['body'],R['spine'],R['flap'])
P={}; skin={}
if KIND=='horse':
    b=J.beasts[0][0]; j={k:v[2] for k,v in b.J.items()}; M=lambda *k:k
    for n in ('FL','RL','FR','RR'):
        q=n[0].lower()+('f' if n[1]=='L' else 'n')
        for k in range(4): P[q+str(k)]=(j[n+str(k)],j[n+str(k+1)] if k<3 else (0,0,-.08)); skin[q+str(k)]=(n+str(k),)
    P['trunk']=(j['trunk'],(.3,0,0)); skin['trunk']=('trunk',); P['neck']=(j['neck'],j['head']); skin['neck']=('neck',); P['head']=(j['head'],(.2,0,-.1)); skin['head']=('head',)
    for k,e in (('tail',j['tail1']),('tail1',j['tail2']),('tail2',(0,0,-.2))): P[k]=(j[k],e); skin[k]=(k,)
    P['gear']=(j['trunk'],(.3,0,0)); R=J.riders[0][0]; man(P,'r_',R,'spear'); skins=[(o,names,W) for o,_,names,W in b.skins]; carry={j['trunk']:'gear'}
    ORDER='tail2 tail1 tail ff3 ff2 ff1 ff0 rf3 rf2 rf1 rf0 r_anf r_knf r_hipf r_handf r_elf r_armf rn3 rn2 rn1 rn0 fn3 fn2 fn1 fn0 trunk head neck gear r_ann r_knn r_hipn r_torso r_head r_armn r_eln r_handn'.split()
    ORDER='tail2 tail1 tail ff3 ff2 ff1 ff0 rf3 rf2 rf1 rf0 r_anf r_knf r_hipf r_handf r_elf r_armf trunk rn3 rn2 rn1 rn0 fn3 fn2 fn1 fn0 head neck gear r_ann r_knn r_hipn r_torso r_head r_armn r_eln r_handn'.split()
elif KIND=='elephant':
    b=J.beasts[0][0]; nm=b.S['J']; ch=dict(zip(nm,b.chain)); carry={}
    for n in ('FL','RL','FR','RR'):
        q=n[0].lower()+('f' if n[1]=='L' else 'n'); P[q+'0']=(ch[n+'0'],ch[n+'1']); P[q+'1']=(ch[n+'1'],ch[n+'2']); P[q+'2']=(ch[n+'2'],(.12,0,0)); skin[q+'0']=(n+'0',); skin[q+'1']=(n+'1',); skin[q+'2']=(n+'2',)
    P['trunk']=(ch['tr'],(.5,0,0)); skin['trunk']=('tr','neck'); P['head']=(ch['head'],(.3,0,0)); skin['head']=('head',); P['tail']=(b.tail,(0,0,-.5))
    for a,c in (('n0','n0'),('n1','n1 n2'),('n3','n3 n4'),('n5','n5')): c=c.split(); i=int(c[-1][1])+1; P[a]=(ch[a],ch['n%d'%i] if i<6 else (0,0,-.15)); skin[a]=tuple(c); [carry.update({ch[x]:a}) for x in c]
    P['gear']=(ch['tr'],(.5,0,0)); carry.update({ch['tr']:'gear',ch['neck']:'gear',b.skull:'head'}); T=J.extra[0]; P['tower']=(T,(.3,0,0))
    for q,(R,item,_,_) in enumerate(J.riders): man(P,'dab'[q]+'_',R,item,legs=q==0)
    skins=[(b.hide,nm,np.array(b.S['W']))]
    ORDER='tail ff2 ff1 ff0 rf2 rf1 rf0 d_anf d_knf d_hipf trunk rn2 rn1 rn0 fn2 fn1 fn0 gear b_handf b_elf b_armf b_torso b_head b_armn b_eln b_handn a_handf a_elf a_armf a_torso a_head a_armn a_eln a_handn tower n5 n3 n1 n0 d_handf d_elf d_armf d_ann d_knn d_hipn d_torso d_head d_armn d_eln d_handn head'.split()
else:
    man(P,'',J,KIND); skins=[]; carry={}; ORDER='handf elf armf shield anf knf hipf ann knn hipn torso head armn eln handn'.split()
    if KIND=='archer': ORDER='anf knf hipf ann knn hipn handf elf armf torso head armn eln handn'.split()
if KIND!='elephant': ORDER=[q for q in ORDER if q in P]
for q,(a,e) in P.items(): carry.setdefault(a,q)
if 'body' in PI:
    for pre,L in PI['body'].items():
        for x in L: carry[x]=pre+'torso'
def owner(o):
    x=o.parent
    while x is not None:
        if x in carry: return carry[x]
        x=x.parent
    return None
# ---------------------------------------------------------------- where every joint goes
A0,anim0=MOVES[0][0],0; REST=dict(horse=('idle',0),elephant=('walk',4),spear=('walk',0),archer=('walk',0))[KIND]; setpose(*REST); E={}
def pt(o,v): return o.matrix_world@v
for q,(a,e) in P.items():
    end=a.matrix_world.inverted()@e.matrix_world.translation if hasattr(e,'matrix_world') else Vector(e); E[q]=end
def ways(): return {q:(pt(a,Vector()),pt(a,E[q])) for q,(a,e) in P.items()}
base=ways(); moves={}; go={}; strings={}; allfeet={}; drawn={'attack':[1,1,1,0,0,0,0]} if KIND=='elephant' else {}
SOLE={'horse':['ff3','rf3','fn3','rn3'],'elephant':['ff2','rf2','fn2','rn2']}.get(KIND,['anf','ann'])
def soles():
    """lowest point of every foot and where it is"""
    D=bpy.context.evaluated_depsgraph_get(); o_={}
    for q in SOLE:
        V=[]
        for o in bpy.data.objects:
            if o.type!='MESH' or o.hide_get(): continue
            if any(o is s for s,_,_ in skins): s,names,Wt=next(s for s in skins if s[0] is o); k=np.max([Wt[list(names).index(x)] for x in skin[q]],0)>.5 if set(skin[q])<=set(names) else None
            elif owner(o)==q: k=slice(None)
            else: continue
            if k is None: continue
            v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)[k]; m=np.array(o.matrix_world); V.append(v@m[:3,:3].T+m[:3,3])
        V=np.concatenate(V); o_[q]=(float(V[:,2].min()),float(pt(P[q][0],Vector()).x))
    return o_
for a,n in MOVES:
    rows={q:[] for q in P}; so=[]
    for i in range(n):
        if KIND=='elephant' and a=='attack' : pass
        setpose(a,i); w=ways(); so.append(soles())
        for q,(s,t) in w.items():
            s0,t0=base[q]; d0=(t0.x-s0.x,t0.z-s0.z); d1=(t.x-s.x,t.z-s.z); rows[q].append([s.x,s.z,math.atan2(d1[1],d1[0]),math.hypot(*d1)/max(math.hypot(*d0),1e-4)])
        if KIND in('archer','elephant') :
            for pre,R in ((('a_',J.riders[1][0]),('b_',J.riders[2][0])) if KIND=='elephant' else (('',J),)): bw=R['items']['bow']; strings.setdefault(a,{}).setdefault(pre,[]).append([[p.x,p.z] for p in (pt(bw,Vector((-.54,0,.126))),pt(bw,Vector((.54,0,.126))))])
    for q in rows:
        r=np.array(rows[q]); r[:,2]=np.unwrap(r[:,2]); rows[q]=r.round(5).tolist()
    moves[a]=rows
    if n==N:      # how far one round goes: from the feet that stand
        sp=[]; low=min(v[0] for s in so for v in s.values())
        for q in SOLE:
            for i in range(N):
                (z0,x0),(z1,x1)=so[i][q],so[(i+1)%N][q]
                if z0<low+.012 and z1<low+.012 and x1<x0: sp.append((x0-x1)*N)
        go[a]=float(np.median(sp)); print(a,'round',round(go[a],3),'from',len(sp),'spread',np.round(np.percentile(sp,[10,90]),3),'lowest',round(low,4),flush=True); allfeet[a]={q:[[round(s[q][0]-low,4),round(s[q][1],4)] for s in so] for q in SOLE}
# ---------------------------------------------------------------- cutting the leather
setpose(*REST); r=sc.render; r.resolution_x,r.resolution_y=W0,H0; cam=sc.camera; cam.data.ortho_scale=max(W0,H0)/PPU; cx=.12 if MT else .05; at=Vector((cx,0,(H0/2-60)/PPU)); cam.location=at+Vector((0,-60,0)); cam.rotation_euler=(math.pi/2,0,0)
sc.cycles.samples=4; vl=bpy.context.view_layer; r.use_compositing=False; vl.use_pass_diffuse_color=vl.use_pass_normal=vl.use_pass_z=True; im=r.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'
px=lambda v:((v.x-cx)*PPU+W0/2,H0/2-(v.z-at.z)*PPU)
show=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o is not g]; lines=set(getattr(J,'lines',[]) if MT else []); FA={o.name for x in ([J] if not MT else [q[0] for q in J.riders]) for s in x.get('strings',[]) for o in s}
for o,names,Wt in skins: o.vertex_groups.clear(); o.vertex_groups.new(name='cut'); m=o.modifiers.new('cut','MASK'); m.vertex_group='cut'
bones=getattr(b,'bones',set()) if MT else set(); pool_=set()
def load(p):
    F=OpenEXR.File(p); c={}
    for q in F.parts:
        for k in q.channels: c[q.name()+'/'+k]=np.asarray(q.channels[k].pixels)
    def get(key):
        q=[k for k in c if key in k]; m={k.rsplit('.',1)[-1][-1]:c[k] for k in q}; return c[q[0]] if c[q[0]].ndim==3 or len(q)==1 else np.dstack([m[x] for x in ('XYZ' if 'X' in m else 'RGB')])
    A=get('Combined'); col=get('DiffCol') if any('DiffCol' in k for k in c) else get('Diffuse Color'); d=get('Depth'); d=d if d.ndim==2 else d[...,0]; return dict(cov=A[...,3],col=col[...,:3],nrm=get('Normal')[...,:3],dep=np.minimum(d,99))
sR=lambda x: np.where(x<.0031308,12.92*x,1.055*np.maximum(x,1e-6)**(1/2.4)-.055); info={}; SC={'elephant':1.8,'horse':1.5}.get(KIND,1.7)
for q in ORDER:
    any_=False
    for o in show: o.hide_render=True
    for o in show:
        if o.name in lines or o.name in FA or o.name in bones: continue
        sk=next((s for s in skins if s[0] is o),None)
        if sk:
            if q not in skin or not set(skin[q])&set(sk[1]): continue
            w=sum(sk[2][list(sk[1]).index(k)] for k in skin[q] if k in sk[1]); lim=.16 if q!='trunk' else .30 if KIND=='elephant' else .07; v=np.nonzero(w>lim)[0]
            if q=='trunk' and o is b.__dict__.get('flesh'):      # shoulder and haunch belong to the body too, down to the line of the belly: no light between belly and legs
                c0=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',c0); z0=c0.reshape(-1,3)[:,2]; up=z0>np.percentile(z0[w>.6],3); top=sum(sk[2][list(sk[1]).index(n+'0')] for n in('FL','FR','RL','RR')); v=np.nonzero((w>lim)|((top>.25)&up))[0]
            if o.name!=(b.flesh.name if KIND=='horse' else b.hide.name):       # cloths and hair: whole, with the part that carries most of them
                big={k:float(sk[2][i].sum()) for i,k in enumerate(sk[1])}; top=max(big,key=big.get)
                if top=='trunk': 
                    if q!='gear': continue
                    v=np.arange(len(w))
            if len(v)<4: continue
            vg=o.vertex_groups['cut']; vg.remove(range(len(o.data.vertices))); vg.add([int(i) for i in v],1.,'REPLACE'); o.hide_render=False; any_=True
        elif owner(o)==q: o.hide_render=False; any_=True
    if q=='gear' and KIND=='horse':
        for o,names,Wt in skins:
            big={k:float(Wt[i].sum()) for i,k in enumerate(names)}
            if o is not b.flesh and max(big,key=big.get)=='trunk': vg=o.vertex_groups['cut']; vg.add(range(len(o.data.vertices)),1.,'REPLACE'); o.hide_render=False; any_=True
    if not any_: print('nothing for',q); continue
    upd(); dg=bpy.context.evaluated_depsgraph_get(); V=[]      # only the part of the picture where the piece is
    for o in show:
        if not o.hide_render: e=o.evaluated_get(dg); v=np.empty(len(e.data.vertices)*3); e.data.vertices.foreach_get('co',v); m=np.array(o.matrix_world); V.append(v.reshape(-1,3)@m[:3,:3].T+m[:3,3])
    V=np.concatenate(V); u=(V[:,0]-cx)*PPU/W0+.5; v=.5+(V[:,2]-at.z)*PPU/H0; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=max(0,u.min()-.01),min(1,u.max()+.01),max(0,v.min()-.01),min(1,v.max()+.01)
    p=os.path.join(OUT,'_%s.exr'%KIND); r.filepath=p; bpy.ops.render.render(write_still=True); z=load(p); os.remove(p); c=z['cov']>.5
    if c.sum()<60: print('empty',q); continue
    ys,xs=np.nonzero(c); y0,y1,x0,x1=max(0,ys.min()-24),min(H0,ys.max()+25),max(0,xs.min()-24),min(W0,xs.max()+25); z={k:np.array(v[y0:y1,x0:x1]) for k,v in z.items()}; s,t=base[q]; a_,e_=px(s),px(t)
    info[q]=dict(at=[round(a_[0]-x0,1),round(a_[1]-y0,1)],size=[int(x1-x0),int(y1-y0)],ang=math.atan2(t.z-s.z,t.x-s.x)); limb=q[-1].isdigit() or any(k in q for k in('hip','kn','arm','el')) and 'shield' not in q
    for side in SIDES:
        leather.FL.clear(); C,al=leather.puppet(z,side,SC,hide=KIND=='elephant' and (q in skin)); I=(np.dstack([sR(C),al])*255).clip(0,255)
        if q=='trunk' and KIND=='horse':      # what the cut left open inside the body is closed with the leather around it
            m=I[...,3]>90; l,n_=nd.label(~m); z_=np.bincount(l.ravel()); small=(~m)&(z_[l]<900); m=m|small; sol=nd.binary_fill_holes(nd.binary_closing(np.pad(m,60),iterations=30)[60:-60,60:-60]); gap=nd.binary_dilation(sol&~m,iterations=9)&sol&~nd.binary_dilation(~sol,iterations=6)
            ok=~gap&m&(I[...,:3].sum(-1)>190)&(I[...,3]>200); near=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); I[gap,:3]=I[near[0],near[1]][gap][:,:3]; I[gap,3]=255; edge=sol&~m&~gap; I[edge]=(16,11,9,255)
        yy,xx=np.mgrid[:I.shape[0],:I.shape[1]]
        for (u,v),yes in (((a_[0]-x0,a_[1]-y0),limb or q in('head','neck','tail')),):       # the rivet: a black ring round a point of light
            if yes and 0<=u<I.shape[1] and 0<=v<I.shape[0]:
                d=np.hypot(xx-u,yy-v); ink=np.clip(6.5*SC-d+.5,0,1)[...,None]*(I[...,3:]>40); I[...,:3]=I[...,:3]*(1-ink)+np.array([16,11,9])*ink; I[...,3]*=np.clip(d-2.6*SC+.5,0,1)
        Image.fromarray(I.astype('u1'),'RGBA').save(os.path.join(OUT,'%s_%s_%s.png'%(KIND,side,q)))
    print(q,info[q]['size'],flush=True)
if KIND=='horse':      # the near hind foot is as dark as the others: it is cut like the far one
    for a_ in ('rn2','rn3'):
        info[a_]=dict(info[a_.replace('n','f')])
        for side in SIDES: Image.open(os.path.join(OUT,'horse_%s_%s.png'%(side,a_.replace('n','f')))).save(os.path.join(OUT,'horse_%s_%s.png'%(side,a_)))
if KIND=='archer': drawn['attack']=[int(frame_pose(UNIT,'attack',i,x[2],x[4])['ikR']>.5) for i,x in enumerate(x for x in frames_of(UNIT) if x[0]=='attack')]; print('drawn',drawn)
json.dump(dict(ppu=PPU,order=[q for q in ORDER if q in info],pieces=info,moves=moves,go=go,feet=allfeet,strings=strings,drawn=drawn,n=N),open(os.path.join(OUT,KIND+'.json'),'w')); print('CUT',KIND,len(info))
