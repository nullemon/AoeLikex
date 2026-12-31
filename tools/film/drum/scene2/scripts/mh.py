"""Reads the CC0 MakeHuman base (mesh, shape targets, bones, weights) with numpy only.
No add-on needed.  Units: metres, Z up, the man looks along -Y, his left is +X."""
import os, gzip, json, glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
BASE=os.environ.get('MH_DATA') or next((p for p in (os.path.join(HERE,'..','base','mpfb_data'),
      os.path.join(HERE,'..','dl','mpfb2','src','mpfb','data')) if os.path.isdir(p)),None)
SKIN=os.environ.get('MH_SKIN') or next((p for p in (os.path.join(HERE,'..','base','textures'),
      os.path.join(HERE,'..','dl','npm','ara3d-data','package','assets','textures')) if os.path.isdir(p)),None)
def conv(a): return np.stack([a[:,0],-a[:,2],a[:,1]],1)*0.1
_obj=None
def load_obj():
    global _obj
    if _obj: return _obj
    v=[];vt=[];F=[];T=[];G=[];g=''
    for l in open(os.path.join(BASE,'3dobjs','base.obj')):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '):
            p=[q.split('/') for q in l.split()[1:]]
            F.append([int(q[0])-1 for q in p]);T.append([int(q[1])-1 for q in p]);G.append(g)
    _obj=(conv(np.array(v)),np.array(vt),F,T,G); return _obj
_cache={}
def target(name):
    if name in _cache: return _cache[name]
    p=os.path.join(BASE,'targets',name+'.target.gz')
    a=np.array([[float(x) for x in l.split()] for l in gzip.open(p,'rt') if l.strip() and l[0]!="#"]).reshape(-1,4)
    _cache[name]=(a[:,0].astype(int),conv(a[:,1:4])); return _cache[name]
def shape(targets,age=0.5,muscle=0.6,weight=0.5,height=0.0,race=(0.45,0.15,0.40),ideal=0.0,sex='male'):
    """age 0=25 years, 1=old; muscle/weight 0..1; height -1..1; race = caucasian, african, asian mix of
    MakeHuman's three neutral average heads (a starting point only: the face is made by 'targets')"""
    v=load_obj()[0].copy()
    def add(n,k):
        if abs(k)>1e-4:
            i,d=target(n); v[i]+=k*d
    def mix(x,lo,mid,hi): 
        return {lo:max(0,1-2*x),mid:1-abs(2*x-1),hi:max(0,2*x-1)}
    ages={'young':1-age,'old':age}; M=mix(muscle,'minmuscle','averagemuscle','maxmuscle'); W=mix(weight,'minweight','averageweight','maxweight')
    for a,ka in ages.items():
        for r,kr in zip(('caucasian','african','asian'),race): add(f'macrodetails/{r}-{sex}-{a}',ka*kr)
        for m,km in M.items():
            for w,kw in W.items():
                add(f'macrodetails/universal-{sex}-{a}-{m}-{w}',ka*km*kw)
                if height: add(f'macrodetails/height/{sex}-{a}-{m}-{w}-'+('maxheight' if height>0 else 'minheight'),ka*km*kw*abs(height))
                if ideal: add(f'macrodetails/proportions/{sex}-{a}-{m}-{w}-idealproportions',ka*km*kw*ideal)
    for n,k in targets.items():
        if n.startswith('*'):      # both sides
            d,f=n[1:].split('/',1)
            add(f'{d}/l-{f}',k); add(f'{d}/r-{f}',k)
        else: add(n,k)
    v[:,2]-=v[:13380,2].min(); return v
GROUPS=json.load(open(os.path.join(BASE,'mesh_metadata','basemesh_vertex_groups.json')))
def group(n): return np.concatenate([np.arange(a,b+1) for a,b in GROUPS[n]])
def rig(v,name='default'):
    r=json.load(open(os.path.join(BASE,'rigs','standard',f'rig.{name}.json')))
    w=json.load(open(os.path.join(BASE,'rigs','standard',f'weights.{name}.json')))['weights']
    def pos(e):
        s=e['strategy']
        if s=='CUBE': return v[group(e['cube_name'])].mean(0)
        if s=='VERTEX': return v[e['vertex_index']]
        return v[e['vertex_indices']].mean(0)
    B={k:dict(head=pos(b['head']),tail=pos(b['tail']),roll=b.get('roll',0),parent=b.get('parent') or None) for k,b in r.items()}
    return B,w
