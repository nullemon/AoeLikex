"""The dressed men of scene 9r, small enough for the repository, and back again, point for point the same.
    python wall/pack9r.py pack <folder with act_r_*.npz and .blend> <target>
    python wall/pack9r.py unpack <source> <folder>          (HERO_TMP; a minute or two)"""
import sys, os, glob, io, lzma, json, hashlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
LIMIT=90_000_000
def slim(f):
    """the fine body (half a million points) is never drawn: actor.py makes the skin anew"""
    import bpy; bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.name.split('.')[0]=='fin_body' and o.type=='MESH': o.shape_key_clear() if o.data.shape_keys else None; o.data.clear_geometry()
    bpy.ops.outliner.orphans_purge(do_recursive=True); g=f+'.slim'; bpy.ops.wm.save_as_mainfile(filepath=g,compress=False,copy=True); b=open(g,'rb').read(); os.remove(g); return b
def flat(a):
    """every point told from the one before it and from the picture before: small numbers"""
    a=a.astype(np.int32); d=np.diff(a,axis=0,prepend=np.zeros_like(a[:1])); d=np.diff(d,axis=1,prepend=np.zeros_like(d[:,:1])); d=((d+32768)%65536-32768).astype(np.int16); u=((d.astype(np.int32)<<1)^(d.astype(np.int32)>>31)).astype(np.uint16); u=u.transpose(2,0,1); return np.stack([(u&255).astype(np.uint8),(u>>8).astype(np.uint8)]).tobytes()
def round_(b,shape):
    n,m,_=shape; u=np.frombuffer(b,np.uint8).reshape(2,3,n,m).astype(np.uint16); u=(u[0]|(u[1]<<8)).transpose(1,2,0).astype(np.int32); d=(u>>1)^-(u&1); a=np.cumsum(np.cumsum(d,axis=1),axis=0); return ((a+32768)%65536-32768).astype(np.int16)
def split(data,name,to):
    for i in range(0,len(data),LIMIT): open(os.path.join(to,name+('.%02d'%(i//LIMIT))),'wb').write(data[i:i+LIMIT])
def one(a):
    f,to=a; n=os.path.basename(f)[:-4]; X=lambda b: lzma.compress(b,preset=6)
    if f.endswith('.npz'):
        z=np.load(f); H=[];B=[]; rest={}
        for k in z.files:
            if k[0]=='c' and k[1:].isdigit() and z[k].dtype==np.int16: b=X(flat(z[k])); H.append([k,list(z[k].shape),len(b)]); B.append(b)
            else: rest[k]=z[k]
        q=io.BytesIO(); np.savez_compressed(q,**rest); h=json.dumps([H,len(q.getvalue())]).encode(); data=len(h).to_bytes(4,'little')+h+q.getvalue()+b''.join(B); split(data,n+'.cloth',to)
    else: data=X(slim(f)); split(data,os.path.basename(f)+'.xz',to)
    return os.path.basename(f),os.path.getsize(f)//1000000,len(data)//1000000
def back(a):
    n,src,to=a; data=b''.join(open(p,'rb').read() for p in sorted(glob.glob(os.path.join(src,n+'.[0-9][0-9]')))); 
    if n.endswith('.xz'): o=os.path.join(to,n[:-3]); open(o+'.part','wb').write(lzma.decompress(data)); os.replace(o+'.part',o); return n
    l=int.from_bytes(data[:4],'little'); H,m=json.loads(data[4:4+l]); p=4+l; z=dict(np.load(io.BytesIO(data[p:p+m]))); p+=m
    for k,s,b in H: z[k]=round_(lzma.decompress(data[p:p+b]),s); p+=b
    o=os.path.join(to,n[:-6]+'.npz'); np.savez(o+'.part.npz',**z); os.replace(o+'.part.npz',o); return n
if __name__=='__main__':
    k,a,b=sys.argv[1:4]; os.makedirs(b,exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('CORES',4))) as E:
        if k=='pack': T=[(f,b) for f in sorted(glob.glob(os.path.join(a,'act_r_*.npz'))+glob.glob(os.path.join(a,'act_r_*.blend')))]; [print(*x,'MB',flush=True) for x in E.map(one,T)]
        else: T=sorted({f[:-3] for f in map(os.path.basename,glob.glob(os.path.join(a,'act_r_*.[0-9][0-9]')))}); [print(x,flush=True) for x in E.map(back,[(n,a,b) for n in T])]
