# The trailer as a film (30 December): only scenes of our own Blender films, one line of sound.  python3 cut.py out.mp4
import subprocess,sys,numpy as np
OP='/tmp/claude-0/s/147468862314/scratchpad/openings/';IN='/home/user/AoeLikex/assets/film/intro.mp4';MU='/home/user/AoeLikex/assets/music/intro.mp3';SR=44100;F=24;out=sys.argv[1]
ST,FO,AR,MI=OP+'2.mp4',OP+'1_dusty.mp4',OP+'4.mp4',OP+'5_calm.mp4'
# file, from, to, more
CUT=[(ST,0,7.0,'fade=t=in:st=0:d=0.3,fade=t=out:st=6.75:d=0.25'),(IN,.25,6.25,'fade=t=in:st=0:d=0.5'),(IN,11.5,14.5,''),(MI,0,6.25,''),(FO,1.25,5.75,''),(IN,17.5,19.25,''),(IN,25.5,27.0,''),(AR,0,5.125,''),(None,0,1.125,''),(IN,30.25,38.75,'')]
T=[0]
for f,a,b,_ in CUT:T.append(T[-1]+b-a)
print([round(t,3) for t in T])
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
y=np.zeros((int(T[-1]*SR)+1,2));g=np.random.RandomState(1)
def room(x,sec,wet):  # the last sound rings on as in a great hall
    n=int(sec*SR);k=g.normal(size=(n,2))*np.exp(-np.arange(n)/SR*5.5/sec)[:,None];N=len(x)+n;L=1<<int(np.ceil(np.log2(N)));w=np.fft.irfft(np.fft.rfft(x,L,axis=0)*np.fft.rfft(k,L,axis=0),L,axis=0)[:N]
    q=np.fft.rfftfreq(N,1/SR);w=np.fft.irfft(np.fft.rfft(w,axis=0)*(1/(1+(q/2600)**2))[:,None],N,axis=0);w*=wet*np.abs(x).max()/np.abs(w).max();w[:len(x)]+=x;return w
def lay(f,a,b,t,db,fi=.02,fo=.05,ring=None):
    x=rd(f)[int(a*SR):int(b*SR)].copy();n=len(x);e=np.minimum(1,np.minimum(np.arange(n)/SR/fi,(n-np.arange(n))/SR/fo));x*=e[:,None]*10**(db/20)
    if ring:
        k=int((b-a-ring[2])*SR);tail=room(x[k:],ring[0],ring[1]);x=np.concatenate([x[:k],tail])
    i=int(round(t*SR));m=min(len(x),len(y)-i);y[i:i+m]+=x[:m]
G=dict(stone=-5,foot=-8,mist=-6,arrow=-5)
lay(ST,0,7.0,0,G['stone'],.05,.12,(2.2,.5,.5))
lay(IN,.25,7.6,T[1],1.5,.3,1.2)                        # gate and horns as in the intro
A0=11.5-T[2]                                          # the intro's own sound runs through from the night riders to the end of the flag
lay(IN,11.2,28.9,11.2-A0,2.,.5,.3)
lay(MI,2.6,6.4,T[3]+2.6,G['mist'],.3,.9);lay(MI,0,2.6,T[3],G['mist']-6,.3,.3)
lay(FO,.6,5.75,T[4]-.65,G['foot'],.5,.9)
lay(AR,0,6.0,T[7],G['arrow'],.02,.1)
lay(MU,40.0,44.2,T[7]+1.15,-1.5,.03,.25)
lay(IN,29.6,38.75,T[9]-.65,0.,.1,.02)
y*=.8/max(.8,np.abs(y).max()*.75);y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.2*np.tanh((np.abs(y)-.7)/.2)),y);y.astype(np.float32).tofile(out+'.f32')
import os;HDD=os.environ.get('HD','/dev/shm/tr/hd/');HD={ST:'2.mp4',FO:'1.mp4',AR:'4.mp4',MI:'5.mp4'};HD={f:HDD+n for f,n in HD.items() if os.path.exists(HDD+n)};print('in full HD:',sorted(HD.values()))  # the sharp pictures; the sound stays that of the small films
fs=[f for f in dict.fromkeys(c[0] for c in CUT) if f];a=[];s='';fr=lambda v:int(round(v*F))
for f in fs:a+=['-i',HD.get(f,f)]
use={f:[k for k,c in enumerate(CUT) if c[0]==f] for f in fs}
for i,f in enumerate(fs):s+=f'[{i}:v]split={len(use[f])}'+''.join(f'[s{k}]' for k in use[f])+';'
FIT='scale=1920:1080:flags=lanczos,setsar=1,fps=24,format=yuv420p'
for k,(f,p,q,more) in enumerate(CUT):
    if f is None:s+=f'color=black:s=1920x1080:r=24,trim=end_frame={fr(q)},setsar=1,format=yuv420p[v{k}];';continue
    sh=',cas=0.45' if f!=IN and f not in HD else ''
    s+=f'[s{k}]trim=start_frame={fr(p)}:end_frame={fr(p)+fr(T[k+1])-fr(T[k])},setpts=PTS-STARTPTS,{FIT}{sh}'+(','+more if more else '')+f'[v{k}];'
s+=''.join(f'[v{k}]' for k in range(len(CUT)))+f'concat=n={len(CUT)}:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-y',*a,'-f','f32le','-ar',str(SR),'-ac','2','-i',out+'.f32','-filter_complex',s,'-map','[v]','-map',f'{len(fs)}:a','-c:v','libx264','-profile:v','high','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','256k','-shortest',out],check=True)
