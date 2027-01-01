"""The sound of the gameplay trailer: one designed track, 63 seconds, 48000 stereo. No voices, no shouts, nothing downloaded.
    python sound.py out.wav [report folder]
    python sound.py pictures.mp4 <folder with shot1.mp4 ... shot8.mp4> out.wav [report folder]      the same, and first looks whether this film is cut where the sound expects it, and whether a shot was filmed anew
Three layers. BLOWS: every picture that hits, built of a crack, a body for small speakers and a weight under it, at the very picture. DETAIL: feet, hooves, arrows, blades, rain, where the game itself says
they happen (heard/shotN.json, written by `node film.cjs shotN --events heard/shotN.json`; make them anew when a shot is filmed anew). MUSIC: one line, LINE, that comes small in the theatre, grows by a voice at
every word card and returns whole at the name. The music is never cut: it steps back under every blow (at least 8 dB) and comes back. Three breaths of near silence: before the tear, the wall and the name.
Sounds: calculated here and by tools/music/compose.py, and the game's own (assets/sound, docs/sound-sources.md). With a report folder the track is measured: sync, spectra, loudness, peaks."""
import os,sys,json,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../..'); FS=48000; END=63.; N=int(END*FS); R=11.8; rng=np.random.default_rng(11)
# What is seen, read off the finished films picture by picture (the game calls a wall fallen when it only begins to crack): seconds within the shot. Look again when a shot is filmed anew.
SEEN=dict(gate_cracks=1.55,gate_arch=2.28,gate_falls=2.80,ship=1.183,hull=1.600,pole=2.20,tent=2.90,gun1=1.483,gun2=1.683,wall_cracks=(2.02,2.13,2.21,2.30,2.39,2.45),wall=2.65,wall_more=(2.76,2.86,2.98),hall=(5.60,5.93,6.28),hall_more=(6.68,6.95))      # the hall: eave and pillars of the near corner, the corner kiosk, the marble storey strikes; then the far walls
SHOT={1:R,2:18.3,3:22.3,4:27.8,6:31.8,5:37.3,7:41.3,8:47.3}      # where the first picture of a shot stands in the film (cut.py); shot 1 begins behind the tearing cloth
CARD={1:16.8,2:26.3,3:35.8,4:45.8}; NAME=54.8
def look(film,shots):                              # does the sound fit this film? Says what does not, and goes on
    import hashlib; ok=True; d=float(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',film],capture_output=True,text=True,check=True).stdout.strip().strip(','))
    if abs(d-END)>.05: ok=False; print(f'CAREFUL: the film is {d:.2f} s long, the sound {END:.0f} s')
    raw=subprocess.run(['ffmpeg','-v','error','-i',film,'-vf','fps=60,scale=64:36','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True,check=True).stdout; F=np.frombuffer(raw,np.uint8).reshape(-1,36*64).astype(float); J=np.abs(np.diff(F,axis=0)).mean(1)      # J[k]: from picture k to k+1
    for t in sorted([v for n,v in SHOT.items() if n>1]+list(CARD.values())+[NAME,SHOT[8]+1.18,SHOT[8]+3.5]):
        if t*60>len(J)-1: break
        k=int(round(t*60))-1; w=J[max(0,k-20):k+21]; j=max(0,k-20)+int(w.argmax())
        if abs(j-k)>1: ok=False; print(f'CAREFUL: a cut is expected at {t:.2f} s, the film has one at {(j+1)/60:.2f} s')
    known=json.load(open(os.path.join(HERE,'heard','films.json')))
    for n in range(1,9):
        f=os.path.join(shots,f'shot{n}.mp4')
        if not os.path.exists(f): ok=False; print('CAREFUL: not there:',f)
        elif hashlib.sha1(open(f,'rb').read()).hexdigest()!=known[f'shot{n}']: ok=False; print(f'CAREFUL: shot {n} is another film than the one the sound was made for (HOW.md, The sound)')
    print('the film and its sound fit together' if ok else 'the sound is made all the same; see above',flush=True)
if len(sys.argv)>3 and sys.argv[1].lower().endswith(('.mp4','.mkv','.mov')): look(sys.argv[1],sys.argv[2]); del sys.argv[1:3]
# ---------------------------------------------------------------- the music
src=open(os.path.join(HERE,'..','drum','score.py')).read(); __file__=os.path.join(HERE,'..','drum','score.py')
exec(compile(src[:src.index('T1 = [')].replace('END = 50.0','END_ = 63.0').replace('100, 30, .40','126, 30, .40'),'score.py','exec')); HERE=os.path.join(ROOT,'tools/film/gameplay2')      # its instruments: s, nagara, stroke, bed, ost
b=lambda t:t*2.                                    # a beat is half a second
LINE=[(0,1),(2,.5),(3,.5),(4,3),(6,1),(4,1),(3,.5),(2,.5),(3,1),(4,2)]; CALL=LINE[:4]                  # the one line that stays in the head; CALL: its first four notes
RIDE='0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
def slow(L,k): return [(q[0],q[1]*k,*q[2:]) for q in L]
def ride(a,e,v,x=0.):
    A,E_=b(a),b(e); ost(A,E_,RIDE,.72*v,.9*v)
    if x: ost(A,E_,RIDE,.4*x,.5*x,1)
    s.beats('X.tTN.tT D.D.NtTt',A,E_,.72*v,.1); s.pound(A,E_,((0,1.1,1),(.75,.5,0),(1.5,.75,1),(2,.8,1),(2.75,.5,0),(3.5,.7,0)),.6*v)
def roll(a,e,v0,v1,deep=1.1):
    T=np.arange(b(a),b(e)-1e-6,.25)
    for k,q in enumerate(T): s.put(s.war(deep if k%4 else .9),q,v0+(v1-v0)*k/max(1,len(T)-1),.12*(-1)**k,.9)
# the theatre: a hand drum with the gallop, the call on one flute, then on the harp, then on the strings
bed(b(.7),b(11.5),SA/4,.42,3,.6); bed(b(5),b(11.5),SA/2,.22,3,.6)
s.sing([(0,1,'kan'),(2,.5),(3,.5),(4,2.4,'shake')],b(.95),.46,.12)
for k,t in enumerate(np.arange(.95,2.35,.25)): s.put(s.hand('t' if k%2 else 'G'),b(t),.22,.1,.6)
s.harp('0 . 2 3 4 . . . . .',b(2.65),.40,dur=3.2); s.harp('0 . . . 4 .',b(2.65),.22,base=SA/2,dur=4)
s.beats('G.t.N.t. D.t.N.tT',b(5.),b(8.4),.42,.5); ost(b(5.),b(8.4),'0 . 0 2 . 0 3 2',.22,.62); s.follow(LINE[:7],b(5.),.34,busy=False); s.sing(LINE[:7],b(5.),.32,.15)
s.harp('0+4+7',b(8.82),.6,dur=4.5); s.harp('0 . 2 3 4',b(9.3),.44,dur=3); s.sing([(4,1.6,'shake'),(3,.5),(2,.8)],b(9.55),.26,.2)
roll(10.8,11.5,.12,.42); bed(b(10.2),b(11.6),SA/4,.5,1.4,.1)
# the game, behind the cloth
bed(b(11.9),b(27.8),SA/4,.55,.6,3); bed(b(26),b(48.9),SA/4,.55,2,.5); bed(b(27.8),b(35.8),SA/2,.30,2,3); bed(b(36),b(46),SA*.75/2,.20,2,3); bed(b(48.4),b(51.2),SA/4,.34,.5,.5); bed(b(50.9),b(54.7),SA/4,.62,.5,.3); bed(b(55.02),b(62.6),SA/4,.66,.1,3); bed(b(55.02),b(61.6),SA/2,.36,.6,3)
ride(12.3,16.8,.92,.5); s.blow(LINE[:7],b(12.8),.26); s.follow(LINE[:7],b(12.8),.28,busy=False)
s.harp('0 2 3 4 . .',b(17.25),.42,dur=3,step=.5)                                                                      # card 1: the call, harp
s.sing(LINE,b(18.3),.46,.12); s.follow(LINE,b(18.3),.34); s.beats('G.tTN.tT D...N.t.',b(18.3),b(22.3),.56,.2); s.harp('0 . 4 . 7 . 4 .',b(18.3),.24,dur=2); s.harp('0 2 4 7 9 11 14',b(18.75),.30,dur=2.4,step=.25)
ride(22.3,26.3,.84); s.blow([(0,1),(2,.5),(3,.5),(4,1.6)],b(22.3),.26); s.blow([(6,1.),(4,1.),(3,.5),(2,1.)],b(24.6),.26)
s.harp('0 2 3 4 . .',b(26.75),.42,dur=3,step=.5); s.sing(CALL[:3]+[(4,1.4,'shake')],b(26.75),.40,.15)                  # card 2: harp and flute
ride(27.8,31.8,.96,.6); s.blow(LINE[:6],b(27.8),.32); s.follow(LINE[:6],b(27.8),.32,busy=False); roll(31.05,31.8,.25,.5)
s.sing(slow(LINE[:4],1.0),b(31.8),.44,.12); s.blow([(0,2.6),(4,4.)],b(31.8),.20); s.beats('D.t.N.tT G.t.N.tT',b(31.8),b(35.8),.62,.2); ost(b(31.8),b(35.8),'0 . 2 . 4 . 2 .',.55,.82); s.pound(b(33.8),b(35.8),((0,.9,1),(1.5,.6,0),(2,.8,1),(3.5,.7,0)),.62); s.follow(LINE[4:],b(33.8),.36,busy=False)
s.harp('0 2 3 4 . .',b(36.25),.42,dur=3,step=.5); s.sing(CALL[:3]+[(4,1.4,'shake')],b(36.25),.38,.15); ost(b(36.25),b(37.3),'0 0 2 2 3 3 4 4 4 4',.6,.95)      # card 3: and strings
ost(b(37.3),b(41.3),'0 0 1 0 0 0 2 1',.80,1.); ost(b(37.3),b(41.3),'0 . . . 0 . . .',.4,.6,1); s.pound(b(37.3),b(41.3),((0,1.,1),(1,.55,0),(1.5,.7,1),(2,.9,1),(3,.7,0),(3.5,.75,0)),.68); s.blow(slow(CALL,1.5)+[(6,1.5)],b(37.3),.34)
s.harp('0 . 2 3 4',b(41.4),.34,dur=3); [s.put(s.war(1.2),b(41.8+.5*k),.20+.06*k,(-1)**k*.1,1.) for k in range(4)]; ride(43.3,45.8,1.0,.7); s.blow(LINE[4:],b(43.55),.34); s.follow(LINE[4:],b(43.55),.32,busy=False)
s.harp('0 2 3 4 . .',b(46.25),.44,dur=3,step=.5); s.blow(CALL[:3]+[(4,1.2)],b(46.25),.34); ost(b(46.25),b(47.3),'0 0 2 2 3 3 4 4 4 4',.7,1.); roll(46.55,47.3,.2,.6)   # card 4: and horns
ride(47.3,48.7,1.05,.9); s.blow([(0,1),(2,.5),(3,.5),(4,.9)],b(47.3),.40)
ride(50.8,54.55,1.12,1.); s.blow([(0,1),(2,.5),(3,.5),(4,2.2),(6,.8),(4,.8),(3,.8)],b(50.8),.46); s.follow([(0,1),(2,.5),(3,.5),(4,2.2),(6,.8),(4,.8),(3,.8)],b(50.8),.38,busy=False)
# the name: the whole line, everybody
END_LINE=slow(LINE[:-1],1.02)+[(2,1.),(0,3.4,'glide')]; T0=b(55.02)
s.blow(END_LINE,T0,.52); s.follow(END_LINE,T0,.46,busy=False); s.sing(END_LINE,T0,.44,.12); ost(T0+2,b(60.2),RIDE,.62,.80); ost(T0+2,b(60.2),RIDE,.34,.44,1); s.pound(T0+4,b(60.),((0,1.1,1),(1.5,.7,1),(2,.9,1),(3,.6,0),(3.5,.7,0)),.70); s.beats('X.tTN.tT D.D.NtTt',T0+4,b(60.2),.70); s.harp('0+4+7',T0,.6,dur=6)
s.harp('0 . 2 3 4 . . .',b(60.9),.34,dur=3)      # the call once more on one harp while the lamp goes out
def up(m): m=resample_poly(m,3,2,axis=1)[:,:N]; return np.pad(m,((0,0),(0,max(0,N-m.shape[1]))))
MUS=up(s.finish())
_s=s; s=Song('plain',.5,126,31,.42)                # the strokes of the great drum that fall together with a picture are part of the blows
DRUM={}
def drum(v=1.,bell=0.,war=0.):                     # one stroke, dry and with its room, as a sound of its own
    global s; k=(v,bell,war)
    if k not in DRUM:
        s=Song('plain',.5,10,31,.42); stroke(0,v,bell); 
        if war: s.put(s.war(1.3),0,war,.1,1.4,0)
        DRUM[k]=resample_poly(s.finish(),3,2,axis=1)
    return DRUM[k]
# ---------------------------------------------------------------- matter: what sounds are made of
def T_(d): return np.arange(int(d*FS))/FS
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,FS*.46)],'band',fs=FS,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=FS,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=FS,output='sos'),x)
def nz(d): return rng.normal(0,1,int(d*FS))
def unit(x): return x/(np.abs(x).max()+1e-9)
def end(x,d=.02): k=min(int(d*FS),x.shape[-1]//2); x=x.copy(); x[...,-k:]*=np.linspace(1,0,k); return x
def drop(f0,f1,d,fall,bend=18.): t=T_(d); return end(np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*bend))/FS)*np.exp(-t*fall)*(1-np.exp(-t*700)),d*.25)
def modes(L,d): t=T_(d); return end(sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t*q) for i,(f,a,q) in enumerate(L))*(1-np.exp(-t*2500)),d*.25)
def two(l,r=None): r=l if r is None else r; n=max(len(l),len(r)); return np.stack([np.pad(l,(0,n-len(l))),np.pad(r,(0,n-len(r)))])
def mix(*P):                                       # (sound, seconds later, loudness)
    P=[(x if x.ndim==2 else two(x),int(d*FS),v) for x,d,v in P]; o=np.zeros((2,max(x.shape[1]+d for x,d,_ in P)))
    for x,d,v in P: o[:,d:d+x.shape[1]]+=x*v
    return o
def warm(x,k=1.6): return np.tanh(x*k)/np.tanh(k)      # thick, as a drum that is struck too hard: lifts the body, not the peak
_rd={}
def rd(n,rate=1.):                                 # a sound of the game
    if n not in _rd: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{ROOT}/assets/sound/{n}.mp3','-f','f32le','-ac','1','-ar',str(FS),'-'],capture_output=True,check=True).stdout,'<f4').astype(float); k=np.argmax(np.abs(x)>.02*np.abs(x).max()); _rd[n]=unit(x[max(0,k-60):])
    x=_rd[n]
    if rate!=1.: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    x=x.copy(); k=min(60,len(x)//4); x[:k]*=np.linspace(0,1,k); return end(x)
def crack(d=.05,lo=900,hi=9000): return unit(bp(nz(d),lo,hi)*np.exp(-T_(d)*110))
def splash(d=.6,big=1.):
    t=T_(d); x=bp(nz(d),260/big,5200)*(1-np.exp(-t*90/big))*np.exp(-t*8/big); 
    for _k in range(int(9*big)):
        i=int(rng.uniform(.03,.6)*len(x)*.8); q=T_(.05); f=rng.uniform(380,1100); w=np.sin(2*np.pi*(f*q+f*5*q*q))*np.exp(-q*70)*rng.uniform(.1,.35)*np.abs(x).max(); m=min(len(w),len(x)-i); x[i:i+m]+=w[:m]
    return end(unit(x))
def stones(d,n,lo=170,hi=2600,settle=2.2,first=0.):    # single stones: dense at first, then fewer and smaller until the last one rolls
    o=np.zeros((2,int((d+.3)*FS))); T=first+np.minimum(rng.exponential(d/settle,n),d)
    for t in T:
        z=1-.75*t/d; f=np.exp(rng.uniform(np.log(lo),np.log(hi)))*(1+.5*t/d); k=T_(rng.uniform(.04,.16)); x=(bp(rng.normal(0,1,len(k)),f*.7,f*1.5)*2+np.sin(2*np.pi*f*k)*.8)*np.exp(-k*rng.uniform(28,75))*z*rng.uniform(.25,1.)**1.5; i=int(t*FS); a=(rng.uniform(-.8,.8)+1)*np.pi/4; m=min(len(x),o.shape[1]-i); o[0,i:i+m]+=x[:m]*np.cos(a); o[1,i:i+m]+=x[:m]*np.sin(a)
    return o/np.abs(o).max()
def rumble(d,lo=32,hi=150,rise=30.,fall=2.): t=T_(d); return end(unit(bp(nz(d),lo,hi)*(1-np.exp(-t*rise))*np.exp(-t*fall)),.1)
def bell(f=560.,d=1.8): return modes(((f,1,2.6),(f*1.006,.8,2.9),(f*2.32,.55,4.5),(f*3.71,.4,7),(f*5.9,.22,12)),d)*.5      # the bell at an elephant's neck: bronze, short and low
def anklet(d=.35,n=16):                            # ghungroo: many little bells, never together
    x=np.zeros(int(d*FS))
    for _k in range(n):
        q=T_(.09); f=rng.uniform(3300,7800); w=np.sin(2*np.pi*f*q)*np.exp(-q*rng.uniform(35,80))*rng.uniform(.3,1); i=int(abs(rng.normal(0,.35))*.3*len(x)); m=min(len(w),len(x)-i); x[i:i+m]+=w[:m]
    return unit(x)
# ---------------------------------------------------------------- the blows
def elefoot(v=1.,wet=0,front=1):
    x=mix((drop(74,37,.62,6.5),0,.95),(drop(190,96,.30,13,30),0,.80),(unit(bp(nz(.22),170,760)*np.exp(-T_(.22)*24)),0,.46),(crack(.05,1100,4200),0,.12 if not wet else .05))
    if wet: x=mix((x,0,.85),(splash(.55,1.5),.012,.40))
    return warm(x*(1. if front else .78),1.8)*v*.8
def tear():
    d=.80; t=T_(d); out=[]
    for side in (0,1):      # each side of the cloth tears for itself: threads that snap one after the other, faster and faster
        f=70+150*(t/d)**1.4; ph=np.cumsum(f*(1+.25*np.convolve(rng.normal(0,1,len(t)),np.ones(900)/30,'same')))/FS; pull=np.exp(-((ph%1)*4.6)); z=rng.normal(0,1,len(t)); body=bp(z,420,2600)*pull*1.3+bp(z,2600,9500)*pull**.6*.8
        snap=np.zeros(len(t)); I=rng.integers(0,len(t),420); snap[I]=rng.uniform(.3,1,len(I))**2*np.sign(rng.normal(0,1,len(I))); snap=bp(np.convolve(snap,np.exp(-np.arange(160)/38),'same'),900,8000)*5
        e=(.55+.45*np.exp(-t*30)+.55*np.sin(np.pi*np.clip(t/d,0,1))**.7)*np.clip((d-t)/.10,0,1); out.append((body+snap)*e)
    rip=two(*out); rip/=np.abs(rip).max(); flap=lambda q,l,h: unit(bp(nz(q),l,h)*np.sin(np.pi*np.clip(T_(q)/q,0,1))**2)
    return mix((np.tanh(rip*2.6),0,1.15),(crack(.09,350,9000),0,1.2),(unit(bp(nz(.25),200,1500)*np.exp(-T_(.25)*16)),0,.9),(warm(drop(105,34,1.4,2.8,9),2.),0,.60),(warm(drop(290,135,.5,7,16),2.),0,.75),(drum(1.4,.9,.8),0,.60),(flap(.42,110,620),.30,.55),(flap(.50,90,520),.62,.45))
def panel(v=1.,b_=1.,wood=1.):                         # the leather panel falls into the light and is caught by its cords
    air=unit(bp(nz(.20),260,1800)*np.linspace(0,1,int(.20*FS))**3); hit=mix((drum(v,0.),0,.95),(warm(drop(240,128,.4,9,22),1.8),0,.80),(unit(bp(nz(.18),220,1700)*np.exp(-T_(.18)*24)),0,.80),(modes(((410,1,22),(655,.7,30),(1120,.45,42)),.25),0,.24*wood),(bell(540),0,.32*b_),(anklet(.5,26),.02,.13*b_),(unit(bp(nz(.12),240,1300)*np.exp(-T_(.12)*38)),.10,.16))
    return air*.22,hit
def ram():                                         # iron on teak, a door as big as a house
    return mix((warm(drop(120,46,.9,5.5,20),2.),0,.9),(warm(modes(((92,1,7),(148,.9,9),(233,.8,13),(371,.55,19),(590,.4,28),(960,.25,40)),.8),1.7),0,.85),(crack(.06,700,7000),0,.75),(rd('ram_1'),0,.55),(rd('gate_close_1',.7),.02,.25))
def fall(big=1.,wood=0.):                          # masonry: the crack, the weight, the stones, the last ones that settle
    P=[(crack(.09,600,9000),0,.95),(unit(bp(nz(.30),240,2400)*np.exp(-T_(.30)*13)),0,.80),(warm(drop(96,34,1.5,2.7,10),2.),.0,.95),(warm(drop(240,112,.6,7,14),1.8),0,.62),(rumble(2.4,34,170,40,1.8),.02,.62),(stones(2.2*big**.5,int(240*big)),.04,.95),(rd('collapse_1',.82),.0,.55),(rd('collapse_2',.74),.22,.45)]
    if wood: P+=[(modes(((130,1,8),(208,.8,12),(334,.7,17),(540,.4,26)),.7),.05,.6*wood),(crack(.05,900,6000),.13,.5*wood),(crack(.05,900,6000),.27,.35*wood)]
    return mix(*P)*big**.25
def gun(k=1,far=1.):
    x=mix((crack(.035,1200,12000),0,1.),(unit(bp(nz(.25),160,1700)*np.exp(-T_(.25)*19)),0,.95),(warm(drop(150,40,1.1,4.2,16),2.2),0,.95),(warm(drop(270,120,.4,9,20),2.),0,.6),(rumble(1.6,40,260,80,3.2),0,.55),(rd(f'cannon_{k}',.86),0,.62)); m=lp(x[0],1100); m=m[:int(1.1*FS)]*np.linspace(1,0,min(len(m),int(1.1*FS)))
    return mix((x,0,1.),(two(m*.2,m),.37,.20),(two(m,m*.2),.71,.13),(two(lp(m,600)*.6,lp(m,600)),1.18,.08))      # the hills answer, one after the other
def shipram():
    t=T_(1.1); creak=unit(sum(np.sin(2*np.pi*np.cumsum(f*(1+.10*np.sin(2*np.pi*3.1*t+i)))/FS)*a for i,(f,a) in enumerate(((176,1),(353,.6),(531,.45),(890,.25))))*(np.abs(np.sin(2*np.pi*np.cumsum(23+16*t)/FS))**5)*np.sin(np.pi*np.clip(t/1.1,0,1)))
    return mix((warm(drop(110,38,1.3,3.6,14),2.),0,.95),(warm(modes(((84,1,6),(131,.9,8),(214,.85,11),(347,.6,16),(562,.45,24),(910,.3,34)),.9),1.8),0,.9),(crack(.08,600,8000),0,.85),(rd('ramming_1',.85),0,.6),*[(crack(.04,rng.uniform(500,1400),6500),.03+.05*k+rng.uniform(0,.03),.5*.86**k) for k in range(9)],(splash(1.2,2.4),.05,.55),(creak,.16,.34))
def shipbreak(): return mix((warm(drop(90,42,.9,5,14),1.8),0,.7),(modes(((118,1,8),(187,.9,11),(300,.7,15),(480,.5,24)),.7),0,.75),*[(crack(.05,rng.uniform(400,1200),7000),.045*k+rng.uniform(0,.03),.75*.88**k) for k in range(12)],(rd('treefall_1',1.1),0,.4),(splash(1.4,2.8),.22,.6))
def snapstone(): return mix((crack(.05,700,8000),0,.9),(modes(((310,1,38),(520,.8,46),(870,.6,60)),.2),0,.6),(unit(bp(nz(.12),200,1400)*np.exp(-T_(.12)*40)),0,.7))
def pole(): return mix((modes(((172,1,17),(287,.8,24),(466,.6,33),(1130,.3,50)),.4),0,.9),(crack(.05,700,7000),0,.8),(unit(bp(nz(.6),160,1300)*np.sin(np.pi*T_(.6)/.6)**2),.02,.45),(warm(drop(150,72,.35,11,20),1.7),0,.6))
def tentfall():
    c=lambda d,l,h,u: unit(bp(nz(d),l,h)*np.clip(T_(d)/u,0,1)**1.5*np.exp(-np.clip(T_(d)-u,0,9)*7)); t=T_(.5)
    return mix((modes(((205,1,19),(344,.8,25),(700,.4,36)),.35),0,.6),(crack(.04,800,6500),0,.6),(warm(drop(150,58,.7,7,20),1.7),0,.95),(c(.7,90,900,.03),0,.95),(unit(bp(nz(1.5),90,1500)*np.clip(T_(1.5)/.4,0,1)*np.exp(-T_(1.5)*1.5)),.25,.40))      # canvas and poles in one heap, and the fire takes hold
def lampcatch(): return mix((unit(bp(nz(.55),160,1500)*np.clip(T_(.55)/.05,0,1)*np.exp(-T_(.55)*7)),0,.55),(crack(.02,2500,9000),-0,.35),(drop(120,70,.4,9),.0,.3))
GREAT=(R,SHOT[8]+SEEN['wall'],NAME+.22); FX=np.zeros((2,N)); DET=np.zeros((2,N)); AMB=np.zeros((2,N)); BLOWS=[]
def lay(bus,x,t,v=1.,pan=0.):
    x=x if x.ndim==2 else two(x); a=(pan+1)*np.pi/4; g=(np.cos(a)*2**.5,np.sin(a)*2**.5); i=int(round(t*FS)); o=max(0,-i); m=min([x.shape[1]-o,N-i-o]+[int(e*FS)-i-o for e in GREAT if t<e-.001 and bus is not AMB])      # what was before a great blow ends with it: no old stone rolls on into the name
    if m>0:
        for c in (0,1): bus[c,i+o:i+o+m]+=x[c,o:o+m]*v*g[c]
def blow(name,t,x,v=1.,pan=0.,picture=None,great=0): BLOWS.append(dict(name=name,t=t,v=v,great=great,picture=picture or name)); lay(FX,x,t,v,pan); BLOWS[-1]['x']=x*v
EV={n:json.load(open(f'{HERE}/heard/shot{n}.json')) for n in SHOT}; ev=lambda n,w:[e for e in EV[n]['events'] if e[1]==w]
# the theatre (its moments: tools/film/shadow/opening.py)
blow('lamp catches',.50,lampcatch(),.42)
sys.path.insert(0,os.path.join(HERE,'..','shadow'))
def feet(kind,ph,v,size,x0=0.,M=None):             # when a puppet's feet come down: [(second, which foot)], v: metres a second
    j=json.load(open(os.path.join(HERE,'..','shadow','leather',kind+'.json'))); F=j['feet'].get('walk',j['feet']); go=j['go']['walk']*PUPPET*size; o=[]
    for q,r in F.items():
        n=len(r); down=[k for k in range(n) if r[k][0]<.02 <=r[k-1][0]]
        for k in down: o+=[((k/n-ph+m)*go/v,q) for m in range(-3,14)]
    return sorted(o)
PUPPET=.262                                        # stage.py: M, metres on the cloth for one unit of the game's world
def hoof(v=1.,wet=0,wood=0):
    if wet: return mix((splash(.34,.9),0,.8),(drop(150,82,.13,30),0,.55))*v
    return mix((drop(190,88,.16,26,40),0,.85),(unit(bp(nz(.09),320,1700)*np.exp(-T_(.09)*62)),0,.55),(crack(.02,1800,5200),0,.14))*v
for x0,ph,g in ((-1.16,.1,1.),(-2.10,.55,.94)):
    for t,q in feet('horse',ph,1.12,g):
        tt=t+.45
        if .56<tt<2.4: X=x0+1.12*(tt-.45); lay(DET,hoof(1.),tt,.42*np.exp(-(X-.1)**2/.9),np.clip(X,-.8,.8))
for (x0,ph,g,v) in ((-.66,.1,1.25,.34),(-2.02,.6,1.2,.34)):
    k=0
    for t,q in feet('elephant',ph,v,g):
        if .02<t<2.55:
            near=x0>-1; w=(.72 if near else .34)*(1. if q[0]=='f' else .8)
            if near: blow(f'elephant foot {k+1}',2.4+t,elefoot(1.,0,q[0]=='f'),w,-.15,'close, the painted foot comes down'); k+=1
            else: lay(DET,elefoot(.8),2.4+t,w,-.5)
            lay(DET,anklet(.4,22),2.4+t+.01,.20 if near else .08,-.2)
for t in (3.1,4.35): lay(DET,bell(505),t,.11,.1)
for i in range(2):
    for t,q in feet('spear',.35*i,.33,1.22):
        if 0<t<2.6: lay(DET,hoof(.5),2.4+t,.12,.4)
for t in (5.60,7.20): lay(DET,mix(*[(rd(f'shoot_{k%3+1}',rng.uniform(.9,1.1)),.015*k,.6) for k in range(4)]),t,.40,-.45); lay(DET,unit(bp(nz(.7),1500,5200)*np.sin(np.pi*T_(.7)/.7)**2),t+.05,.09,.3)
for T,ph,g in ((1.42,.0,1.),(2.52,.42,.96)):
    for t,q in feet('horse',ph,.62,g):
        for sg in (-1,1):
            c=sg*(abs(t)+.11)
            if t>0 and 0<T+c<3.4: lay(DET,hoof(1.),5+T+c,.20,.55)
    lay(DET,rd('horse_neigh_1' if T<2 else 'horse_snort_2',1.05),5+T-.1,.20 if T<2 else .22,.5)
for t,q in feet('elephant',.2,.065,1.04):
    if 0<t<3.4: lay(DET,elefoot(.7),5+t,.30,-.6)
air,hit=panel(1.12,1.1); lay(FX,air,8.62,.8); blow('the name falls',8.82,hit,.82,0,'the leather panel is caught by its cords'); lay(DET,anklet(.3,14),8.95,.10)
lay(FX,mix((rd('elephant_rumble_1',.8),0,.8),(rumble(.75,38,210,7,1.2),0,.6)),10.80,.34,.1)      # out of the lamp: first a huge soft shadow
for k,(a,v) in enumerate(((.445,.62),(.600,.86),(.702,1.15))): blow(f'he comes, foot {k+1}',10.8+a,elefoot(1.),v,-.25+.1*k,'a foot comes down, the shadow grows')      # comes() in opening.py: where xe crosses the pictures in which a foot lands
blow('THE CLOTH TEARS',R,tear(),1.32,0,'first picture with a hole in the cloth (354)',1)
# the cards and the name
for n,t in CARD.items(): air,hit=panel((1.0,1.05,1.1,1.18)[n-1],(.8,.9,1.,1.1)[n-1]); lay(FX,air,t+.0,.8); blow(f'card {n}',t+.20,hit,(.86,.90,.94,1.0)[n-1],0,'the panel is caught by its cords')
for n,kind,sp,sz,gap in ((1,'horse',.72,.62,.86),(2,'elephant',.19,.44,1.12),(3,'spear',.21,.80,.40),(4,'horse',.72,.62,.86)):
    for i in range(5):
        for t,q in feet(kind,i*.37,sp,sz):
            tt=t+.4
            if 0<tt<1.5: lay(DET,elefoot(.5) if kind[0]=='e' else hoof(.6 if kind[0]=='h' else .3),CARD[n]+tt,.12*np.exp(-((-1.75+gap*i+sp*(tt-.4))/1.3)**2),float(np.clip(-1.75+gap*i,-.9,.9)))
air,hit=panel(1.6,1.5); lay(FX,air,NAME,1.); blow('THE NAME',NAME+.22,mix((hit,0,1.),(drum(1.4,1.2,.8),0,.55),(warm(drop(98,36.7,2.6,1.5,8),2.),0,.45),(warm(drop(260,146.8,1.0,3.6,12),1.8),0,.62),(crack(.08,400,8000),0,.55),(bell(392,3.),0,.30),(bell(587,3.),.0,.20)),1.02,0,'the leather panel is caught by its cords, end picture 7',1)
for i,(kind,x,sz) in enumerate((('spear',0.,.66),('spear',-.24,.66),('elephant',-.78,.44),('elephant',-2.50,.44))):
    for t,q in feet(kind,i*.31 if i<3 else 5*.31,.175,sz):
        if .3<t<7.0: X=-.50+.175*t+x+.55; lay(DET,elefoot(.8) if kind[0]=='e' else hoof(.4),NAME+t,(.26 if kind[0]=='e' else .08)*np.exp(-(X/1.4)**2)*min(1,(7.2-t)/1.2),float(np.clip(X/1.5,-.9,.9)))
for t in (57.6,59.3,61.0): lay(DET,bell(505),t,.10,-.1)
blow('last stroke, the lamp goes',61.05,mix((drum(1.05,.5),0,1.),(bell(392,3.),0,.35)),1.2,0,'the light sinks (from 61.1)')
lay(DET,unit(bp(nz(.5),300,2600)*np.exp(-T_(.5)*8)),62.05,.10)
# the shots: what the game says
q_=ev(1,'snd:elephant_trumpet'); q_=SHOT[1]+(q_[0][0] if q_ and q_[0][0]>1 else 1.38); blow('he trumpets',q_,two(rd('elephant_trumpet_2',.96)),.95,-.1,'the hole in the cloth is open, he stands there')
AGE=SHOT[2]+.35; blow('the new age',AGE,mix((drum(.8,1.),0,.7),(bell(784,2.6),0,.5),*[(bell(784*2**(k/5),1.6),.09*k,.26) for k in range(1,9)],(anklet(1.6,120),.1,.25)),1.05,-.05,'the light runs outward from the hall')
c=[e for e in ev(3,'snd:ram')][0][0]; blow('the ram strikes',SHOT[3]+c,ram(),1.02,.15,'the head meets the gate'); blow('the gate cracks',SHOT[3]+SEEN['gate_cracks'],mix((snapstone(),0,1.),(crack(.07,500,6000),.01,.7),(stones(.8,60),.02,.6),(warm(drop(210,95,.4,9,18),1.8),0,.8)),1.6,.2,'the door bursts inward, cracks run through the stones')
lay(FX,stones(1.3,90),SHOT[3]+1.74,.30,.18); blow('the arch falls',SHOT[3]+SEEN['gate_arch'],fall(.7,.8),.72,.18,'the mass of the arch meets the ground'); blow('the gate falls',SHOT[3]+SEEN['gate_falls'],fall(1.1,1.),1.22,.25,'the nearer tower has broken over and lands')
lead=[e for e in EV[4]['events'] if e[1]=='kill:spearman']
for k,e in enumerate(lead[:8]): blow(f'horse against man {k+1}',SHOT[4]+e[0],mix((drum(.55),0,.7),(warm(drop(170,72,.4,10,24),1.9),0,.85),(unit(bp(nz(.16),260,1900)*np.exp(-T_(.16)*30)),0,.6),(rd(f'shield_{k%3+1}'),.0,.5),(rd(f'horsefall_{k%3+1}'),.05,.35)),.95 if k else 1.25,float((e[2]-.5)*1.2),'a man is thrown down')
blow('ship rams ship',SHOT[6]+SEEN['ship'],shipram(),1.14,.25,'the bow strikes her side, first spray'); blow('she breaks in two',SHOT[6]+SEEN['hull'],shipbreak(),1.15,.3,'second burst, wood flies, the mast goes')
for t,p,v in ((.35,-.2,.5),(.8,.8,.35),(2.5,-.5,.80)): lay(FX,gun(int(p*10)%3+1),SHOT[6]+t,v,p); BLOWS.append(dict(name=f'boat gun {t}',t=SHOT[6]+t,v=v,great=0,picture='smoke at the bow',x=gun()*v))
e=ev(5,'kill:spearman')[0]; blow('Bajiprabhu strikes',SHOT[5]+e[0],mix((drum(.8),0,.7),(rd('sword_1'),0,.6),(rd('cut_1'),.01,.6),(warm(drop(160,70,.4,10,22),1.8),0,.8),(modes(((168,1,15),(262,.7,22),(420,.5,30)),.4),.16,.5)),1.35,-.05,'the spearman falls')
blow('a tent pole breaks',SHOT[7]+SEEN['pole'],pole(),1.0,.25,'the tent sags'); blow('the tent falls',SHOT[7]+SEEN['tent'],tentfall(),1.20,.2,'the canvas comes down')
blow('gun 1',SHOT[8]+SEEN['gun1'],gun(1),1.12,-.55,'smoke at the first muzzle'); blow('gun 2',SHOT[8]+SEEN['gun2'],gun(2),1.45,-.35,'smoke at the second muzzle')
for k,w in enumerate(SEEN['wall_cracks']): lay(FX,mix((snapstone(),0,1.),(stones(.35,14),.03,.35)),SHOT[8]+w,.34+.05*k,.1+.12*(-1)**k)      # only stone that gives way, in empty air
W=SEEN['wall']; blow('THE WALL FALLS',SHOT[8]+W,mix((fall(1.7),0,1.),(drum(1.5,.6,1.),0,.8),*[(fall(.7),w-W,.42) for w in SEEN['wall_more']]),1.36,.1,'the wall bursts open',1)
for k,(d,v) in enumerate(zip(SEEN['hall'],(1.05,1.25,1.5))): blow(f'the hall falls, storey {k+1}',SHOT[8]+d,mix((fall(.8+.3*k,.5),0,1.),(drum(.7+.2*k),0,.6),*[(fall(.7),w-d,.30) for w in SEEN['hall_more'] if k==2]),v,.35,('the corner gives way','the corner kiosk strikes','the marble storey strikes')[k])
# feet, hooves, arrows, blades
KEEP={'snd:shoot':('shoot',.30),'snd:arrowhit':('arrowhit',.24),'snd:arrowshield':('arrowshield',.26),'snd:arrowground':('arrowground',.16),'snd:sword':('sword',.44),'snd:shield':('shield',.42),'snd:spear':('spear',.36),'snd:stab':('stab',.30),'snd:cut':('cut',.36),'snd:hammer':('hammer',.17),'snd:hoe':('hoe',.14),'snd:horse_snort':('horse_snort',.20),'snd:horse_neigh':('horse_neigh',.26),'snd:bulbul':('bulbul',.1)}
GOT={1:1.,2:1.,3:1.,4:1.,5:1.25,6:1.,7:1.,8:1.}
for n,at in SHOT.items():
    last={}; close=[]
    for e in EV[n]['events']:
        t,w,x,y,h=e[:5]
        if t<0 or t>7.4: continue
        behind=1. if n>1 else min(1.,.15+t/.8)      # shot 1 is behind the cloth at first
        out=max(0,-x,x-1)+max(0,-y,y-1.05); g=np.exp(-out*5)*(1.15-.9*min(.8,np.hypot(x-.5,(y-.55)*.8)))*(h/.11)**.7*behind*GOT[n]; pan=float(np.clip((x-.5)*1.7,-.95,.95))
        if n==8 and any(c-.03<t<c for c in (1.18,3.5)): g*=.3
        if w.startswith('foot'):
            f,wet,kind,own,i=e[5:10]
            if w=='foot:elephant':
                if f%2: continue
                star=kind=='kalingaking'; v=(.80 if star else .40)*g*(1. if f in(2,6) else .8); lay(FX if star else DET,elefoot(1.,wet,f in(2,6)),at+t,v,pan)
                if star: BLOWS.append(dict(name=f'the King\'s elephant, foot {t:.2f}',t=at+t,v=v,great=0,picture='the foot comes down',x=elefoot(1.,wet)*v)); lay(DET,anklet(.3,14),at+t+.01,.07,pan)
            elif w=='foot:cav':
                if f not in(0,1,3) or g<.25: continue
                lay(DET,hoof(1.,wet),at+t+rng.uniform(0,.006),(.27 if wet else .20)*g*(1.2 if f==3 else .85),pan)
            else:
                if g<.45: continue
                wood=n==5 and .25<y<.6 and .2<x<.75; lay(DET,modes(((158,1,30),(246,.7,40),(415,.4,55)),.16) if wood else hoof(.7,wet),at+t,(.12 if wood else .065)*g,pan)
        elif w in KEEP:
            k,v=KEEP[w]
            if t-last.get(w,-1)<(.045 if n!=2 else .02): continue
            last[w]=t; m=[q for q in (1,2,3) if os.path.exists(f'{ROOT}/assets/sound/{k}_{q}.mp3')]; lay(DET,rd(f'{k}_{rng.choice(m)}',rng.uniform(.93,1.07)),at+t,v*g,pan)
            if k in('sword','spear','shield') and g>.6: lay(DET,modes(((rng.uniform(1900,2500),1,7),(rng.uniform(3300,4100),.7,9),(5600,.4,14)),.6),at+t,.05*g,pan)
# ---------------------------------------------------------------- the air of each place
def loop(n,d,rate=1.):
    x=rd(n,rate); x=x[int(.05*len(x)):int(.95*len(x))]; k=min(int(.4*FS),len(x)//4); o=x.copy()
    while len(o)<d*FS: q=x.copy(); q[:k]*=np.linspace(0,1,k)**.5; o[-k:]*=np.linspace(1,0,k)**.5; o=np.concatenate([o[:-k],o[-k:]+q[:k],q[k:]])
    return o[:int(d*FS)]
def air_(a,e,parts,fade=.06):
    d=e-a+2*fade; x=np.zeros((2,int(d*FS)))
    for p in parts: q=p[0]() if callable(p[0]) else p[0]; q=q[...,:x.shape[1]]; q=two(q,np.roll(q,int(.37*FS))) if q.ndim==1 else q; x[:,:q.shape[1]]+=q/(np.sqrt((q**2).mean())+1e-9)*p[1]
    w=np.clip(np.minimum(T_(d)[:x.shape[1]]/(2*fade),(d-T_(d)[:x.shape[1]])/(2*fade)),0,1); x*=np.sin(w*np.pi/2); lay(AMB,x,a-fade)
D_=lambda t:10**(t/20)
def surf(d): t=T_(d); return bp(nz(d),120,2600)*(.6+.4*np.sin(2*np.pi*.33*t+1))
def drops(d,rate=900,lo=480,hi=1900):                  # rain on planks
    x=np.zeros(int(d*FS)); I=rng.integers(0,len(x),int(rate*d)); x[I]=rng.uniform(.1,1,len(I))**3; return sum(fftconvolve(x*rng.uniform(.4,1,len(x)),np.sin(2*np.pi*f*T_(.05))*np.exp(-T_(.05)*q))[:len(x)] for f,q in ((lo,90),(760,110),(1180,140),(hi,190)))
air_(.05,11.75,[(lambda:bp(nz(12),90,700),D_(-50)),(lambda:loop('fire_1',12),D_(-47))],.05)
AMB*=np.interp(np.arange(N)/FS,[.40,.60],[.4,1.])
air_(12.0,16.8,[(lambda:loop('river_1',5),D_(-38)),(lambda:loop('wind_1',5),D_(-44))],.2)
air_(18.3,22.3,[(lambda:loop('market_1',4.3),D_(-36)),(lambda:loop('village_1',4.3),D_(-38))])
air_(22.3,26.3,[(lambda:loop('wind_2',4.3),D_(-38))]); air_(27.8,31.8,[(lambda:loop('river_2',4.3),D_(-37)),(lambda:loop('wind_1',4.3),D_(-44))])
air_(31.8,35.8,[(lambda:surf(4.3),D_(-32)),(lambda:loop('river_1',4.3,.7),D_(-37))])
air_(35.8,37.3,[(lambda:loop('rain_hush_1',1.8),D_(-40))],.2)
air_(37.3,41.3,[(lambda:loop('rain_hush_1',4.3),D_(-30)),(lambda:loop('rain_patter_1',4.3),D_(-32)),(lambda:drops(4.3),D_(-31)),(lambda:loop('river_1',4.3,.72),D_(-32))])
air_(41.3,45.8,[(lambda:loop('crickets_1',4.7),D_(-41)),(lambda:loop('fire_1',4.7),D_(-35))])
air_(47.3,48.48,[(lambda:loop('river_1',1.5),D_(-33))]); air_(48.48,54.6,[(lambda:loop('wind_2',6.5),D_(-41))],.1)
lay(DET,rd('thunder_2'),CARD[3]+.25,.42,.3)      # far thunder brings the monsoon in, under the card
# ---------------------------------------------------------------- the open land answers the blows and the details
def land(x,d,mix_,cut=2000,seed=3):
    r=np.random.default_rng(seed); t=T_(d); o=[]
    for c in (0,1): ir=hp(lp(r.normal(0,1,len(t))*np.exp(-t*6.9/d),cut),110); ir[:int(.018*FS)]=0; ir/=np.sqrt((ir**2).sum()); o.append(x[c]+mix_*fftconvolve(x[c],ir)[:N])
    return np.stack(o)
FX=FX-.36*lp(FX,100)+.75*bp(FX,170,950,1)      # less weight under 100, more body above 150: small speakers have only that
FX=land(FX,2.4,.30); DET=land(DET,1.4,.22,2600,5)
# ---------------------------------------------------------------- the music steps back under every blow: as far as that blow needs, 8 dB and more
MUS*=.80/np.percentile(np.abs(MUS),99.9); MUS*=np.interp(np.arange(N)/FS,[0,54.9,55.0,60.3,61.0,63],[1,1,1.7,1.7,.95,.95]); FX*=.52; DET*=.62; AMB*=1.1
step=int(.002*FS); K=N//step; need=np.ones(K)
hpf=lambda x:sosfilt(butter(2,60,'high',fs=FS,output='sos'),x,axis=-1); mh,fh=hpf(MUS),hpf(FX); T=np.arange(K)*step/FS
SIDE=[(n,a) for n,a in SHOT.items()]
for q in BLOWS:
    i=int(q['t']*FS); w=slice(i,i+int(.11*FS)); mu=np.sqrt((mh[:,w]**2).mean())+1e-9; fx=np.sqrt((fh[:,w]**2).mean()); g=float(np.clip(fx/mu*D_(-10),.10,1)); q['duck']=20*np.log10(g); hold=.13+(.25 if q['great'] else .0); back=.28+(.5 if q['great'] else 0)+.15*(g<.4)
    need=np.minimum(need,np.where(T<q['t']-.012,1,np.where(T<q['t'],1-(1-g)*(T-q['t']+.012)/.012,np.where(T<q['t']+hold,g,g+(1-g)*np.clip((T-q['t']-hold)/back,0,1)))))
need=np.convolve(np.pad(need,2,mode='edge'),np.ones(5)/5,'valid'); DUCK=np.interp(np.arange(N),np.arange(K)*step,need)
# the three breaths
BREATH=[(11.57,11.67,R),(SHOT[8]+2.47,SHOT[8]+2.52,SHOT[8]+W),(54.42,54.66,NAME+.22)]; gate=np.ones(N); tt=np.arange(N)/FS
for a,m,e in BREATH: gate=np.where((tt>a)&(tt<e-.0015),np.maximum(D_(-38),1-np.clip((tt-a)/(m-a),0,1)*(1-D_(-38))),gate)
# in the breath the blow itself is not held back: all that belongs to it begins at its own picture
MUS_=MUS*DUCK*gate; FX_=FX*gate; DET_=DET*gate; AMB_=AMB*gate
MUS_*=np.interp(tt,[0,62.3,62.95],[1,1,0]); X=hp(MUS_+FX_+DET_+AMB_,27)
# ---------------------------------------------------------------- loudness: every scene stands a little higher than the one before, the name highest
def kw(x):      # ITU-R BS.1770
    from scipy.signal import lfilter
    b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]; b2,a2=[1,-2,1],[1,-1.99004745483398,.99007225036621]; return lfilter(b2,a2,lfilter(b1,a1,x,axis=-1),axis=-1)
def lufs_of(p): return -.691+10*np.log10(p+1e-12)
def power(x): return (kw(x)**2).sum(0)
def integrated(x):
    p=power(x); w=int(.4*FS); h=int(.1*FS); c=np.concatenate([[0],np.cumsum(p)]); B=np.array([(c[i+w]-c[i])/w for i in range(0,len(p)-w,h)]); B=B[lufs_of(B)>-70]; return lufs_of(B[lufs_of(B)>lufs_of(B.mean())-10].mean())
SCENE=[('lamp, riders',.4,2.4,-25.5),('the foot',2.4,5.,-21.5),('two armies',5.,8.4,-20.),('the name in leather',8.4,10.8,-18.8),('THE TEAR',11.8,13.,-11.6),('shot 1',13.,16.8,-15.2),('card 1',16.8,18.3,-15.6),('shot 2, town',18.3,22.3,-15.8),('shot 3, gate',22.3,26.3,-15.),('card 2',26.3,27.8,-15.),('shot 4, ford',27.8,31.8,-14.6),('shot 6, ships',31.8,35.8,-14.2),('card 3',35.8,37.3,-14.4),('shot 5, bridge',37.3,41.3,-13.8),('shot 7, night',41.3,45.8,-13.9),('card 4',45.8,47.3,-13.7),('shot 8, guns',47.3,49.4,-13.6),('THE WALL',49.95,50.8,-10.3),('shot 8, gap',50.8,54.4,-12.8),('THE NAME',55.02,56.3,-9.6),('the whole line',56.3,61.,-11.5)]
gain=np.zeros(len(SCENE)); mid=[]; 
for _a,a,e,_l in SCENE: mid+=[a+.05,e-.12]
def curve_(g): v=[]; [v.extend([q,q]) for q in g]; return 10**(np.interp(tt,mid,v)/20)
def limit(x,top=D_(-2.0)):      # looks 4 ms ahead, four times finer than the samples
    pk=np.zeros(N); 
    for c in (0,1): u=np.abs(resample_poly(x[c],4,1)); u=np.pad(u,(0,max(0,4*N-len(u))))[:4*N].reshape(N,4).max(1); pk=np.maximum(pk,u)
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    g=np.minimum(1,top/(pk+1e-9)); L=int(.004*FS); g=minimum_filter1d(g,2*L+1); m=g[::48]; o=np.empty_like(m); a=1.
    for i,v in enumerate(m): a=min(v,a+(1-a)*.012); o[i]=a      # lets go within about a tenth of a second
    g=np.minimum(g,np.interp(np.arange(N),np.arange(0,N,48),o)); return x*uniform_filter1d(g,L),g
def dense(x): a=np.abs(x); return np.where(a>.95,np.sign(x)*(.95+.6*np.tanh((a-.95)/.6)),x)      # rounds the highest peaks before the limiter
for it in range(6):
    Y,GR=limit(dense(X*curve_(gain))); p=power(Y)
    for k,(_n,a,e,l) in enumerate(SCENE): gain[k]+=.85*np.clip(l-lufs_of(p[int(a*FS):int(e*FS)].mean()),-6,6)
    gain=np.clip(gain,-14,16)
Y,GR=limit(dense(X*curve_(gain))); trim=0.
for it in range(4): d=-14.-integrated(Y); trim+=d*.9; Y,GR=limit(dense(X*curve_(gain)*D_(trim)))
Y*=np.interp(tt,[0,.02,62.75,63.],[0,1,1,0]); OUT=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(FS),'-ac','2','-i','-','-c:a','pcm_s24le',OUT],input=Y.T.astype('<f4').tobytes(),check=True); print(OUT,'%.2f LUFS'%integrated(Y),'scene gains',np.round(gain+trim,1).tolist())
if len(sys.argv)>2:
    G=curve_(gain)*D_(trim); DN=np.abs(X*G); print('rounded: %.3f %% of the samples'%((DN>.95).mean()*100)); np.savez(os.path.join(sys.argv[2],'stems.npz'),mus=(MUS_*G).astype('f4'),fx=(FX_*G).astype('f4'),det=(DET_*G).astype('f4'),amb=(AMB_*G).astype('f4'),y=Y.astype('f4'),gr=GR.astype('f4')); json.dump(dict(blows=[{k:v for k,v in q.items() if k!='x'} for q in BLOWS],scenes=SCENE,breaths=BREATH),open(os.path.join(sys.argv[2],'blows.json'),'w'))
