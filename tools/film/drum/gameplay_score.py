"""The music of the gameplay trailer (docs/next-work-31-gameplay.md): one piece, 63 seconds, no voices, no words.   python gameplay_score.py out.wav
First the shadow theatre (lamp, feet, two armies, the name, the cloth tears at 11.8 s), then the drum of The Drum, faster to the end. Beat 0.5 s; b(t) = beat of a second."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(HERE,'score.py')).read()
exec(compile(src[:src.index('T1 = [')].replace("END = 50.0","END = 63.0").replace("100, 30, .40","126, 30, .40"),'score.py','exec'))
exec(compile(src[src.index('T1 = ['):src.index('# --- one tone')],'score.py','exec')); RIDE='0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
b=lambda t:t*2.; R=11.8; g=lambda t:b(R+t+(t>=4))      # g: seconds after the tearing as in the order's table; the first shot is one second longer (the tear itself)
OP=(0,b(.60),b(2.4),b(5.0),b(8.82),b(10.8),b(R))
# --- the theatre: a flame, a small hand drum and little bells, a flute; low strings creep up
bed(.6,14,SA/4,.42,2.5,3); bed(9,24.5,SA/4,.55,3,.7); bed(14,24.2,SA/2,.34,3,.6)
s.put(s.rim(),b(.50),.30,.1); s.put(s.rim(),b(.62),.42,.1); stroke(OP[1],.42)
s.sing([(4,1.5,'shake'),(3,.5),(4,1.6,'glide')],b(.95),.40,.12)
FT=[b(2.4)+k*1.24 for k in range(5)]                              # the elephant's feet, one after the other
for k,q in enumerate(FT): stroke(q,.55 if k%2==0 else .38); s.put(s.tala(False),q+.12,.16,.25,1.)
s.harp('0 . 2 . 3 . 2 . 0 .',b(2.5),.24,dur=2.4)
q=b(5.0); stroke(q,.85,.5); s.beats('G.tTN.tT D.tTN.tT',q,b(8.35),.52,.35); s.sing([(0,.5),(2,.5),(3,1),(4,1),(6,.5),(4,.5),(3,.5),(2,.5),(3,1.6)],q,.40,.12); s.follow([(0,.5),(2,.5),(3,1),(4,1),(6,.5),(4,.5),(3,.5),(2,.5),(3,1.6)],q,.30,busy=False); ost(q,b(8.3),'0 0 2 0 3 0 2 1',.25,.75)
stroke(OP[4],1.30,1.1); s.blow([(0,3.6)],OP[4],.34); s.harp('0+4+7',OP[4],.44,dur=4)      # the name
for k in range(9): s.put(s.war(1.25-.02*k),b(10.8)+k*.21,.20+.07*k,.1*(-1)**k,1.)        # he comes
stroke(b(10.8),.6); stroke(OP[6],1.55,1.0); s.put(s.war(1.3),OP[6],1.,.1,1.4,0)           # the cloth tears
# --- the game
bed(g(0)-.2,g(14),SA/4,.55,.5,3); bed(g(12),g(34),SA/4,.55,2,3); bed(g(18),g(29),SA/2,.32,2,3); bed(g(30),g(50),SA/4,.6,2,4); bed(g(33),g(43),SA/2,.40,2,2)
def ride(a,e,v,x=.0): A,E=g(a),g(e); ost(A,E,RIDE,.72*v,.92*v); (x and ost(A,E,RIDE,.4*x,.5*x,1)); s.beats('X.tTN.tT D.D.NtTt',A,E,.72*v,.12); s.pound(A,E,((0,1.1,1),(.75,.5,0),(1.5,.75,1),(2,.8,1),(2.75,.5,0),(3.5,.7,0)),.64*v)
ride(0,4,1,.8); s.blow(BIG[:5],g(0),.34); s.follow(BIG[:5],g(0),.30,busy=False); stroke(g(0)+8,.8,.4)
stroke(g(4),1.0,.6)                                                                       # card
s.sing(T1[:8],g(5.5),.46,.12); s.follow(T1[:8],g(5.5),.34,busy=True); s.beats('G.tTN.tT D...N.t.',g(5.5),g(9.5),.52,.2); s.harp('0 . 4 . 7 . 4 .',g(5.5),.24,dur=2)
stroke(g(9.5),1.05,.7); ride(9.5,13.5,.88); s.blow([(4,1.5),(3,.5),(2,1),(3,1),(4,3.5)],g(9.5),.34)
stroke(g(13.5),.95,.4); [s.put(s.war(1.1 if k%4 else .9),g(14.25)+k*.25,.25+.08*k,.12*(-1)**k,.9) for k in range(6)]
stroke(g(15),1.2,.3); ost(g(15.3),g(19),'0 . 0 2 0 . 3 2',.85,1.); s.pound(g(15.5),g(18.9),((0,.9,1),(1,.6,0),(2,.9,1),(3,.7,0)),.70); s.blow([(0,3),(1,3)],g(15.5),.26)
stroke(g(19),1.15,.7); ride(19,23,.95,.7); s.blow([(6,1.5),(4,.5),(3,1),(2,1),(1,1),(0,2.6)],g(19),.36); s.follow([(6,1.5),(4,.5),(3,1),(2,1),(1,1),(0,2.6)],g(19),.30,busy=False)
stroke(g(23),1.05,.5); s.sing([(4,1.5,'shake'),(3,1)],g(23.2),.30,.12)
stroke(g(24.5),.9,.4); s.sing(BIG[:7],g(24.5),.42,.12); s.beats('D.t.N.tT G.t.N.tT',g(24.5),g(28.5),.58,.2); ost(g(24.5),g(28.5),'0 . 2 . 4 . 2 .',.5,.75); s.follow(BIG[:7],g(24.5),.30,busy=False)
stroke(g(28.5),.85); s.pound(g(28.5),g(32.9),((0,.9,1),(1.5,.6,0),(2,.75,1),(3.5,.7,0)),.58); ost(g(29.5),g(32.9),'0 0 1 0 0 0 2 1',.30,.92); s.blow([(0,4),(1,4.4)],g(28.7),.20)
stroke(g(33),1.05,.5); [s.put(s.war(1.1 if k%4 else .9),g(33.5)+k*.25,.18+.075*k,.12*(-1)**k,.9) for k in range(8)]
stroke(g(34.5),1.45,1.); stroke(g(36),1.35,.6); ride(36,42,1.05,1.); s.blow(BIG,g(36),.42); s.follow(BIG,g(36),.36,busy=False); stroke(g(38),1.,.7); stroke(g(40),1.05,.7)
stroke(g(42),1.6,1.2); s.put(s.war(1.3),g(42),1.,.1,1.4,0)
for d,v,l in ((0,.36,9.5),(4,.26,8.5),(7,.20,7.5)): s.blow([(d,l)],g(42),v)
s.harp('0+4+7',g(42),.55,dur=6); s.sing([(4,1.5,'kan'),(3,.5),(2,1),(0,4,'meend')],g(43.8),.34,.1); stroke(g(45.2),.5)
tail=src[src.index("m = s.finish()"):]; a=tail.index("lay('wind_1'"); e=tail.index("n = fx.shape[1]")
own='''lay('elephant_trumpet_1',10.75,-15,.1,.92); lay('elephant_trumpet_2',R+.12,-9,-.1)
for k in range(24): lay(f'matchlock_{k%3+1}',R+16.05+.45*k/23+r.normal(0,.01),-15-r.uniform(0,7),k/12-1,r.uniform(.86,1.12))
lay('ballstone_1',R+36.95,-6,-.1,.7); lay('collapse_1',R+37.02,-7,-.2,.8); lay('collapse_2',R+37.4,-9,.3,.75)
n_=int(.55*SR); z=r.normal(0,1,n_)*np.abs(np.interp(np.arange(n_),np.arange(0,n_,90),r.uniform(0,1,len(range(0,n_,90)))**3)); z*=np.exp(-np.arange(n_)/SR*6); i=int((R-.02)*SR); fx[0,i:i+n_]+=z*.20; fx[1,i:i+n_]+=z*.17      # linen tears
'''
exec(compile(tail[:a]+own+tail[e:].replace("[0, .3, 46.5, 49.0, 49.85, 50]","[0, .05, 59., 62., 62.85, 63.]"),'score.py','exec'))
