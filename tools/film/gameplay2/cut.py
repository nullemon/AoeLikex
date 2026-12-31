"""The gameplay trailer, joined with one command (docs/next-work-31-gameplay.md): 63 seconds, 1920x1080, 60 pictures a second.

    python cut.py <theatre> <shots> <out.mp4> [width]
<theatre>: folder with the pictures 0000.png to 0390.png and the folders card1 to card4 (0000 to 0044) and end (0000 to 0239)
<shots>:   folder with shot1.mp4 to shot8.mp4 and their .wav
Needs ffmpeg in the PATH; numpy, pillow, scipy in this Python. A part that is missing is named before anything is made. Pieces already made are kept in <out>_parts; delete a piece to make it anew."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__)); T,S,OUT=(os.path.abspath(q) for q in sys.argv[1:4]); W=int(sys.argv[4]) if len(sys.argv)>4 else 1920; HH=W*9//16//2*2; P=OUT[:-4]+'_parts'; os.makedirs(P,exist_ok=True); FPS=60
R=11.8      # the cloth tears
sh=lambda n:os.path.join(S,f'shot{n}')
# name, seconds in the film, where the pictures come from, second at which the piece starts in its source
LIST=[('opening',13.,T,0.),('shot1',3.8,sh(1),1.2),('card1',1.5,T+'/card1',0.),('shot2',4.,sh(2),0.),('shot3',4.,sh(3),0.),('card2',1.5,T+'/card2',0.),('shot4',4.,sh(4),0.),('shot5',4.,sh(5),0.),('card3',1.5,T+'/card3',0.),('shot6',4.,sh(6),0.),('shot7',4.5,sh(7),0.),('card4',1.5,T+'/card4',0.),('shot8',7.5,sh(8),0.),('end',8.2,T+'/end',0.)]
need={'opening':391,'end':240}; bad=[]
for n,s,q,_ in LIST:
    if n[0]=='s' and n[1]=='h': bad+=[q+e for e in ('.mp4',) if not os.path.exists(q+e)]
    else: c=len([f for f in os.listdir(q) if f.endswith('.png')]) if os.path.isdir(q) else 0; k=need.get(n,45); bad+=[f'{n}: {c} of {k} pictures'] if c<k else []
if bad: sys.exit('missing: '+'; '.join(bad))
def run(*a): subprocess.run([str(x) for x in a],check=True)
enc=['-an','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-r',FPS,'-video_track_timescale','15360']
at=0.; snd=[]
for n,s,q,o in LIST:
    p=f'{P}/{n}.mp4'; game=n.startswith('shot')
    if not os.path.exists(p):
        src=q+'.mp4'
        if not game: src=f'{P}/{n}_raw.mp4'; run(sys.executable,os.path.join(H,'..','shadow','join.py'),q,src,sh(1)+'.mp4' if n=='opening' else '-')
        run('ffmpeg','-v','error','-y','-i',src,'-vf',f'trim=start={o},setpts=PTS-STARTPTS,fps={FPS},scale={W}:{HH}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=1','-frames:v',round(s*FPS),*enc,p)
    if game and os.path.exists(q+'.wav'): snd.append((q+'.wav',0. if n=='shot1' else o,s+(1.2 if n=='shot1' else 0),R if n=='shot1' else at))
    print(f'{at:6.2f}  {n}',flush=True); at+=s
open(P+'/list.txt','w').write(''.join(f"file '{n}.mp4'\n" for n,*_ in LIST)); m=P+'/music.wav'
if not os.path.exists(m): run(sys.executable,os.path.join(H,'..','drum','gameplay_score.py'),m)
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P+'/list.txt','-c','copy',P+'/pictures.mp4')
# the game's own sounds lie far under the music, each fades in and out softly
ins=['-i',P+'/pictures.mp4','-i',m]; f=['[1:a]aresample=48000,apad[m]']
for i,(w,o,s,t) in enumerate(snd): ins+=['-i',w]; f.append(f'[{i+2}:a]atrim={o}:{o+s},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-26:TP=-8:LRA=7,aresample=48000,afade=t=in:d=0.12,afade=t=out:st={s-.25}:d=0.25,adelay={round(t*1000)}:all=1[g{i}]')
f.append('[m]'+''.join(f'[g{i}]' for i in range(len(snd)))+f'amix=inputs={len(snd)+1}:normalize=0:duration=first,atrim=0:{at},alimiter=limit=0.89:level=0,afade=t=out:st={at-.3}:d=0.3[a]')
run('ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','320k','-t',at,'-movflags','+faststart',OUT); print(OUT,at,'seconds')
