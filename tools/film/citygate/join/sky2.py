"""The sky of each picture, calculated from the wide picture of heaven.py with the camera of gatecity.py."""
import sys,os,numpy as np,cv2,math,json,ast
sys.dont_write_bytecode=True; import view as V; S=V.S; R='/home/user/AoeLikex/tools/film/citygate/'; sys.path.insert(0,R); import heaven as HV
ease=V.ease; WB={int(a):b for a,b in json.load(open(S+'w/wb.json')).items()}
src=open(R+'gatecity.py').read(); T=ast.parse(src); NS=dict(np=np,math=math,ease=ease,R=math.radians,FPS=24,V3=lambda *a: np.array(a,float))
def look(p,q): # as opening_film.look
    return F_look(p,q)
fs=open(R+'../../blender/opening_film.py').read()
for n in ast.parse(fs).body:
    if isinstance(n,ast.FunctionDef) or (isinstance(n,ast.Assign) and isinstance(n.value,ast.Lambda)):
        try: exec(compile(ast.Module([n],[]),'f','exec'),NS)
        except Exception: pass
NS['ease']=ease; NS['rot']=lambda a,r: np.eye(4)
for n in T.body:
    if isinstance(n,ast.FunctionDef) and n.name in ('lens','eye','way'): exec(compile(ast.Module([n],[]),'f','exec'),NS)
    if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='WAY': exec(compile(ast.Module([n],[]),'f','exec'),NS)
def rays(k,W=1920,H=1080):
    """bearing and height of every point, in the picture pixels of the wide sky (0..1)"""
    M=np.array(NS['eye'](k/24),float)[:3,:3]; f=NS['lens'](k/24)/36*W; x=np.arange(W)+.5-W/2; y=H/2-(np.arange(H)+.5); d=x[None,:,None]*M[:,0]+y[:,None,None]*M[:,1]-f*M[:,2]; d/=np.linalg.norm(d,axis=-1,keepdims=True); az,el=np.degrees(np.arctan2(d[...,1],d[...,0])),np.degrees(np.arcsin(d[...,2])); return (HV.WIDE/2-az)/HV.WIDE,(HV.HIGH-el)/(HV.HIGH-HV.LOW),el
def sky(P,uv):
    h,w=P.shape[:2]; return cv2.remap(P,(uv[0]*w-.5).astype(np.float32),(uv[1]*h-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def old(k,uv,_={}):
    if not _: _[0],_[1]=[HV.read(R+n)[...,:3] for n in ('heaven.exr','heaven_climb.exr')]
    w=ease(k/24,119/24,6.5); a=sky(_[0],uv) if w<1 else 0; return a*(1-w)+(sky(_[1],uv)*w if w>0 else 0)
if __name__=='__main__':
    for k in (40,84,108,135,180):
        uv=rays(k); x=V.fwd(old(k,uv).astype(np.float32),k,WB)*255; p=cv2.imread(S+'full/gate/%04d.png'%k) if k<36 else None
        if p is None:
            import gatejoin as G; f=G.P+'../gate-whole.mp4'; p=next(G.read(f,k,1))
        d=np.abs(x-p[...,::-1]).mean(-1); top=d[20:200]; print(k,'eye el centre',round(float(uv[2][540,960]),2),'upper band: median diff',round(float(np.median(top)),2),'share within 4:',round(float((d<4).mean()),3),'bias',np.round(np.median((x-p[...,::-1])[20:200].reshape(-1,3),0),2))
        cv2.imwrite(S+'w/sk%d.jpg'%k,np.hstack([cv2.resize(np.clip(x[...,::-1],0,255).astype(np.uint8),(800,450)),cv2.resize(p,(800,450)),cv2.cvtColor(np.clip(cv2.resize(d,(800,450))*12,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)]))
