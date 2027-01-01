"""The kit of scene 6b (scene6c.py), small enough for the repository, and back again, point for point the same.
    python pack6b.py unpack <folder with the .xz.NN files> <folder to draw in>        (needs numpy only)
    python pack6b.py pack <order30> <kit>"""
import sys,os,glob,io,lzma,json,hashlib; import numpy as np; from concurrent.futures import ProcessPoolExecutor
LIMIT=45_000_000
def flat(a):
    a=a.astype(np.int32); d=np.diff(a,axis=0,prepend=np.zeros_like(a[:1])); d=np.diff(d,axis=1,prepend=np.zeros_like(d[:,:1])); d=((d+32768)%65536-32768).astype(np.int16); u=((d.astype(np.int32)<<1)^(d.astype(np.int32)>>31)).astype(np.uint16).transpose(2,0,1); return np.stack([(u&255).astype(np.uint8),(u>>8).astype(np.uint8)]).tobytes()
def round_(b,shape):
    n,m,_=shape; u=np.frombuffer(b,np.uint8).reshape(2,3,n,m).astype(np.uint16); u=(u[0]|(u[1]<<8)).transpose(1,2,0).astype(np.int32); d=(u>>1)^-(u&1); a=np.cumsum(np.cumsum(d,axis=1),axis=0); return ((a+32768)%65536-32768).astype(np.int16)
def one(a):
    f,rel,to=a; raw=open(f,'rb').read()
    if rel.startswith('run9/') and not rel.endswith('joints.npz'):
        z=dict(np.load(f,allow_pickle=False)); V=z.pop('V'); q=io.BytesIO(); np.savez(q,**z); h=json.dumps([list(V.shape),len(q.getvalue())]).encode(); raw=b'RUN9'+len(h).to_bytes(4,'little')+h+q.getvalue()+flat(V)
    d=lzma.compress(raw,preset=6); n=rel.replace('/','__')+'.xz'; [open(os.path.join(to,n+'.%02d'%(i//LIMIT)),'wb').write(d[i:i+LIMIT]) for i in range(0,len(d),LIMIT)]; return rel,os.path.getsize(f)//10**6,len(d)//10**6
def back(a):
    n,src,to=a; d=lzma.decompress(b''.join(open(p,'rb').read() for p in sorted(glob.glob(os.path.join(src,n+'.[0-9][0-9]'))))); o=os.path.join(to,n[:-3].replace('__','/')); os.makedirs(os.path.dirname(o),exist_ok=True)
    if d[:4]==b'RUN9': l=int.from_bytes(d[4:8],'little'); s,m=json.loads(d[8:8+l]); p=8+l; z=dict(np.load(io.BytesIO(d[p:p+m]),allow_pickle=False)); z['V']=round_(d[p+m:],s); np.savez(o,**z)
    else: open(o,'wb').write(d)
    return o
if __name__=='__main__':
    k,a,b=sys.argv[1:4]; os.makedirs(b,exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('CORES',4))) as E:
        if k=='pack':
            F=['work6/%s.blend'%n for n in ('gunner','scarred','elder','youth')]+['run9/%s.npz'%n for n in ('E1','E2','E3','E4','E5','A1','A2','A3','E1_joints')]+['work9r_small/act_r_%s.blend'%n for n in ('E1','E2','E3','E4','E5','A1','A2','A3')]
            [print(*x,'MB',flush=True) for x in E.map(one,[(os.path.join(a,f),f.replace('work9r_small','work9r'),b) for f in F])]
        else: [print(x,flush=True) for x in E.map(back,[(n,a,b) for n in sorted({os.path.basename(f)[:-3] for f in glob.glob(os.path.join(a,'*.xz.[0-9][0-9]'))})])]
