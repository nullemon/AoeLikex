"""Measures the track of sound.py, for whoever cannot hear it.   python sound_check.py track.wav <report folder of sound.py> <older film or sound, or -> out.md out.jpg"""
import sys,json,subprocess,re,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,lfilter
from PIL import Image,ImageDraw
W,REP,OLD,MD,JPG=sys.argv[1:6]; FS=48000
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-f','f32le','-ac','2','-ar',str(FS),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).T.astype(float)
def ebu(f): e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; e=e[e.rindex('Summary'):]; g=lambda k:float(re.search(k+r':\s+(-?[\d.]+)',e)[1]); return g('I'),g('LRA'),g('Peak')
def kw(x): return lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=-1),axis=-1)
db=lambda p:10*np.log10(p+1e-12); x=rd(W); Z=np.load(REP+'/stems.npz'); J=json.load(open(REP+'/blows.json')); K=(kw(x)**2).sum(0); L=[]; P=L.append
def curve(k,w=1.): n=int(w*FS); return np.array([-.691+db(k[int(t*FS):int(t*FS)+n].mean()) for t in np.arange(0,len(k)/FS-w/2,.25)])
i,lra,tp=ebu(W); P('# The sound of the gameplay trailer, measured\n\nWritten by `tools/film/gameplay2/sound_check.py`; nobody has heard the track yet. Measured by ffmpeg (EBU R 128): **%.1f LUFS** over all, loudness range %.1f LU, **true peak %.1f dB**. Samples at or above full scale: %d.\n'%(i,lra,tp,int((np.abs(x)>=.999).sum())))
o=rd(OLD) if OLD!='-' else None
if o is not None: a=ebu(OLD); P('The last version: %.1f LUFS, range %.1f LU, true peak %.1f dB.\n'%a)
# sync: where in the finished track the sound of a blow begins to rise, against the picture
def onset(t):
    a=int((t-.045)*FS); s=x[:,a:a+int(.11*FS)]; h=sosfilt(butter(2,120,'high',fs=FS,output='sos'),x[:,a-4000:a+int(.11*FS)],axis=-1)[:,4000:]; e=(h**2).sum(0); w=48; e=np.convolve(e,np.ones(96)/96,'same')[::w]; d=e[4:]-e[:-4]; k=int(np.argmax(d>.5*d.max())); return t-.045+(k+2)*w/FS
big=lambda q:not re.search('foot|boat gun 0',q['name']) or q['name'] in('elephant foot 1',)
P('## Every blow: picture, sound, spectrum\n\n`off`: sound against picture in thousandths of a second (one picture of the game is 17, the limit 33). `phone`: how far the blow rises above what was heard just before when everything under 150 Hz is taken away. `share`: how much of its energy lies above 150 Hz. `music`: how far the music lies under the blow.\n\n| film | blow | what is seen | off | under 60 | 60-150 | 150-500 | 500-2k | over 2k | share >150 | phone | music |\n|---|---|---|---|---|---|---|---|---|---|---|---|')
hs=butter(4,150,'high',fs=FS,output='sos'); xh=sosfiltfilt(hs,x,axis=-1); bad=[]; offs=[]; mus=Z['mus'].astype(float); rest=(Z['fx']+Z['det']).astype(float); f60=butter(2,60,'high',fs=FS,output='sos'); mh=sosfilt(f60,mus,axis=-1); rh=sosfilt(f60,rest,axis=-1); foot=[]
for q in sorted(J['blows'],key=lambda q:q['t']):
    t=q['t']; off=(onset(t)-t)*1000; a=int(t*FS); s=x[:,a:a+int(.35*FS)]; F=(np.abs(np.fft.rfft(s*np.hanning(2*s.shape[1])[s.shape[1]:],axis=-1))**2).sum(0); f=np.fft.rfftfreq(s.shape[1],1/FS); B=[F[(f>=u)&(f<v)].sum()/F.sum()*100 for u,v in((20,60),(60,150),(150,500),(500,2000),(2000,20000))]
    ph=db((xh[:,a:a+int(.12*FS)]**2).mean())-db((xh[:,a-int(.14*FS):a-int(.012*FS)]**2).mean()); m=db((rh[:,a:a+int(.11*FS)]**2).mean())-db((mh[:,a:a+int(.11*FS)]**2).mean())
    if big(q): offs.append(off); P('| %.2f | %s | %s | %+.0f | %s | %.0f %% | %+.1f dB | %.1f dB |'%(t,('**%s**' if q['great'] else '%s')%q['name'],q['picture'],off,' | '.join('%.0f'%v for v in B),sum(B[2:]),ph,m)); bad+=[(q['name'],off,ph,m,sum(B[2:]))] if abs(off)>33 or m<6 or sum(B[2:])<20 else []
    else: foot.append((off,m,ph))
foot=np.array(foot); P('\nFeet of the great elephants (%d steps, close in the theatre and in shot 1): sound against picture in the middle %+.0f, nine in ten within %.0f thousandths; the music lies %.1f dB under them in the middle.\n'%(len(foot),np.median(foot[:,0]),np.percentile(np.abs(foot[:,0]),90),np.median(foot[:,1])))
P('Outside the limits (33 thousandths, 6 dB, 20 %% above 150 Hz): %s.\n'%('; '.join('%s (%+.0f, phone %+.1f, music %.1f, %.0f %%)'%b for b in bad) or 'none'))
P('## The three breaths\n')
for (a,m,e),n in zip(J['breaths'],('the tear','the wall','the name')): u=x[:,int((m+.01)*FS):int((e-.004)*FS)]; b=x[:,int((a-1)*FS):int(a*FS)]; v=x[:,int(e*FS):int((e+.15)*FS)]; P('- before %s (%.2f to %.2f s): %.0f dB under the second before it, the blow then stands %.0f dB above the silence'%(n,m,e,db((b**2).mean())-db((u**2).mean()),db((v**2).mean())-db((u**2).mean())))
P('\n## Scene by scene (LUFS)\n\n| scene | seconds | now | last version |\n|---|---|---|---|'); ko=(kw(o)**2).sum(0) if o is not None else None
for n,a,e,_ in J['scenes']: P('| %s | %.1f to %.1f | %.1f | %s |'%(n,a,e,-.691+db(K[int(a*FS):int(e*FS)].mean()),'%.1f'%(-.691+db(ko[int(a*FS):int(e*FS)].mean())) if ko is not None else ''))
# clicks: single samples that jump far more than their surroundings, away from the blows
d=np.abs(np.diff(x,2,axis=-1)).max(0); w=480; m=d[:len(d)//w*w].reshape(-1,w); rms=np.sqrt((m**2).mean(1)); pk=m.max(1); nb=np.sqrt(np.convolve(rms**2,np.ones(5)/5,'same')); C=[k*w/FS for k in np.where((pk>14*nb)&(pk>.02))[0] if min(abs(k*w/FS-q['t']) for q in J['blows'])>.05]; own=lambda c:max(('mus','fx','det','amb'),key=lambda n:np.abs(np.diff(Z[n][:,int(c*FS)-480:int(c*FS)+960].astype(float),2)).max()); NAMES=dict(mus='music',fx='a blow',det='an arrow, blade or little bell',amb='crackle of the fire, a drop')
cuts=[2.4,5,8.4,10.8,11.8,16.8,18.3,22.3,26.3,27.8,31.8,35.8,37.3,41.3,45.8,47.3,48.48,50.8,54.8]; cj=[(c,m[int(c*FS/w)-1:int(c*FS/w)+2].max()/(nb[int(c*FS/w)-3:int(c*FS/w)+4].mean()+1e-9)) for c in cuts]
P('\n## Joins and clicks\n\nJumps of a single sample away from any blow: %s. At the cuts of the film the largest jump is %.1f times its surroundings (a click would be above 14), at %.2f s.\n'%(', '.join('%.2f s (%s)'%(c,NAMES[own(c)]) for c in C[:20]) or 'none',max(v for _,v in cj),max(cj,key=lambda q:q[1])[0]))
gr=Z['gr']; P('The limiter takes more than 6 dB off during %.1f %% of the film, more than 3 dB during %.1f %%.\n'%((20*np.log10(gr)<-6).mean()*100,(20*np.log10(gr)<-3).mean()*100))
c=curve(K); co=curve(ko) if o is not None else None; P('![loudness, second by second](%s)\n'%JPG.split('/')[-1]); open(MD,'w').write('\n'.join(L)); print('\n'.join(L))
A,B_=1500,620; im=Image.new('RGB',(A,B_),(250,247,240)); g=ImageDraw.Draw(im); X=lambda t:60+t/63*(A-80); Y=lambda v:30+(-6-v)/44*(B_-90)
for v in range(-50,-5,5): g.line([(60,Y(v)),(A-20,Y(v))],fill=(222,215,203)); g.text((20,Y(v)-6),str(v),fill=(120,110,100))
for n,a,e,_ in J['scenes']: g.line([(X(a),30),(X(a),B_-60)],fill=(205,196,180)); g.text((X(a)+3,B_-55+(12 if J['scenes'].index([n,a,e,_])%2 else 0)),n[:16],fill=(90,80,70))
T=np.arange(len(c))*.25+.5
if co is not None: g.line([(X(t),Y(max(-50,v))) for t,v in zip(np.arange(len(co))*.25+.5,co)],fill=(150,160,175),width=3)
g.line([(X(t),Y(max(-50,v))) for t,v in zip(T,c)],fill=(178,34,28),width=4)
for q in J['blows']:
    if big(q): g.line([(X(q['t']),30),(X(q['t']),44 if not q['great'] else 70)],fill=(20,20,20),width=2 if not q['great'] else 4)
g.text((70,6),'Loudness second by second (LUFS). Red: the designed track. Grey: the last version. Marks above: the blows, long ones the three greatest.',fill=(40,30,20)); im.save(JPG,quality=92)
