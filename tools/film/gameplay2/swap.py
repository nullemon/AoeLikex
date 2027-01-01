"""Puts newly filmed shots into the finished film; every other picture stays as it is, to the bit (the film has a key picture at each of its cuts).

    python swap.py film.mp4 out.mp4 track.wav 3=shot3.mp4 [8=shot8.mp4]
track.wav: the whole sound, 63 s. Prints whether the pictures outside the new shots are the same as before."""
import subprocess,sys,os,tempfile,re
AT={1:(13.,3.8),2:(18.3,4.),3:(22.3,4.),4:(27.8,4.),6:(31.8,4.),5:(37.3,4.),7:(41.3,4.5),8:(47.3,7.5)}
film,out,track=sys.argv[1:4]; new={int(a.split('=')[0]):a.split('=',1)[1] for a in sys.argv[4:]}
RATE=os.environ.get('RATE','11500k'); D=tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
def ff(*a): return subprocess.run(['ffmpeg','-v','error','-y',*map(str,a)],check=True,capture_output=True)
cuts=sorted({t for n in new for t in (AT[n][0],AT[n][0]+AT[n][1])})
ff('-i',film,'-map','0:v','-c','copy','-f','segment','-segment_times',','.join('%.4f'%(c-.002) for c in cuts),'-reset_timestamps',1,'-segment_format','mp4',D+'/p%02d.mp4')
edge=[0.]+cuts; names=[]
for i,t in enumerate(edge):
    n=next((n for n in new if abs(AT[n][0]-t)<.001),None); p=f'{D}/p{i:02d}.mp4'
    if n:
        q=f'{D}/n{n}.mp4'; x=['-i',new[n],'-an','-frames:v',round(AT[n][1]*60),'-vf','setparams=colorspace=unknown:color_primaries=unknown:color_trc=unknown:range=unknown','-c:v','libx264','-profile:v','high','-preset','medium','-b:v',RATE,'-maxrate','20000k','-bufsize','24000k','-pix_fmt','yuv420p','-r',60,'-x264-params','sps-id=%d'%n,'-video_track_timescale',15360,'-passlogfile',D+'/log']
        ff(*x,'-pass',1,'-f','mp4',os.devnull); ff(*x,'-pass',2,q); p=q
    names.append(p)
def boxes(b,i,e):
    while i<e: z=int.from_bytes(b[i:i+4],'big'); yield b[i+4:i+8],i,z; i+=z
def avcc(f):
    """(the path of the box with the heads of the pictures, its content)"""
    b=open(f,'rb').read(); way=[]; i,e=0,len(b)
    for want,skip in ((b'moov',8),(b'trak',8),(b'mdia',8),(b'minf',8),(b'stbl',8),(b'stsd',16),(b'avc1',86),(b'avcC',8)): _,i,z=next(q for q in boxes(b,i,e) if q[0]==want); way.append(i); e=i+z; i+=skip
    return b,way,b[i:e]
def sets(c):
    o=[]; k=5
    for m in (31,255):
        n=c[k]&m; k+=1; L=[]
        for _ in range(n): z=int.from_bytes(c[k:k+2],'big'); L.append(c[k+2:k+2+z]); k+=2+z
        o.append(L)
    return o,c[k:]
open(D+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in names))
ff('-f','concat','-safe',0,'-i',D+'/l.txt','-i',track,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-t',63,D+'/all.mp4')
# the new shots were made with heads of their own number; the film's box of heads gets them all, so that every player finds them at the start
b,way,c=avcc(D+'/all.mp4'); (S0,P0),_=sets(avcc(names[0])[2]); S_,P_=list(S0),list(P0)
for p in names:
    (s1,p1),_=sets(avcc(p)[2])
    S_+=[q for q in s1 if q not in S_]; P_+=[q for q in p1 if q not in P_]
k=b''.join(len(q).to_bytes(2,'big')+q for q in S_); m=b''.join(len(q).to_bytes(2,'big')+q for q in P_); tail=sets(c)[1]; full=c[:5]+bytes([0xE0|len(S_)])+k+bytes([len(P_)])+m+tail; z=int.from_bytes(b[way[-1]:way[-1]+4],'big'); b=bytearray(b[:way[-1]+8]+full+b[way[-1]+z:]); more=len(full)+8-z
assert b.find(b'mdat')<way[0]
for i in way: b[i:i+4]=(int.from_bytes(b[i:i+4],'big')+more).to_bytes(4,'big')
open(D+'/all2.mp4','wb').write(b); ff('-i',D+'/all2.mp4','-c','copy','-movflags','+faststart',out); (S1,P1),_=sets(avcc(out)[2]); print('heads in the film:',len(S1),'+',len(P1))

md=lambda f:[l.split(',')[-1].strip() for l in subprocess.run(['ffmpeg','-v','error','-i',f,'-map','0:v','-f','framemd5','-'],capture_output=True,text=True).stdout.splitlines() if l[0]!='#']
a,b=md(film),md(out); ins=lambda i:any(round(AT[n][0]*60)<=i<round((AT[n][0]+AT[n][1])*60) for n in new); print(len(a),len(b),'pictures; changed outside the new shots:',sum(x!=y for i,(x,y) in enumerate(zip(a,b)) if not ins(i)),' inside:',sum(x!=y for i,(x,y) in enumerate(zip(a,b)) if ins(i)),' size',os.path.getsize(out)//10**6,'MB')
