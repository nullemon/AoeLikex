"""Very short words, spoken within a sentence and cut out at the pause.   python short8.py <part> <of>"""
from say8 import *
J=[("oh","Oh. That's rather clever.","Oh.",0),("wait","Wait. Where are you sending the cavalry?","Wait.",0),("well","Well. That changes things.","Well.",0),("won","The defenders of the fortress. Won. Well. That changes things.","Won.",1),("yours","Every village. Every soldier. Every decision. Yours.","Yours.",-1),("thats_rather_clever","Oh. That's rather clever.","That's rather clever.",-1),("a_tree","It begins with a villager. A tree. A pile of stone.","A tree.",1),("give_them_a_home","Give them a home. Give them a purpose.","Give them a home.",0),("right_me","Right. And the elephants?","Right.",0)]
P,N=map(int,sys.argv[1:3]); R=asr(); ee=spk(); whole=ee(ME,MSR)
while not os.path.exists('zl/short'): 
    if P==0: L=lex([r[2] for r in REF]+[t for q in ME_.values() for t in q]+[j[1] for j in J]); open('zl/short','w').write('x')
    time.sleep(1)
Z=zip2(guidance_scale=3.)
W=lambda y,sr:(lambda e:e/e.max())(np.sqrt(np.convolve(y*y,np.ones(int(.02*sr))/int(.02*sr),'same')))
for name,full,word,pos in J[P::N]:
    best=None; H=[]
    for n in range(10):
        if n>=6 and best: break
        a,b,tx=REF[(1,2,1,2,0)[n%5]]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.reference_text=tx; g.num_steps=(4,8)[n%2]; g.speed=(.9,.85,.8)[n%3]; g.silence_scale=1.
        o=Z.generate(full,g); sr=o.sample_rate; y=np.array(o.samples,float); e=W(y,sr); q=e<.05; d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0])); G=[(s,t) for s,t in zip(d[::2],d[1::2]) if t-s>.07*sr and s>.05*sr and t<len(y)-.05*sr]; parts=[]; p0=0
        for s,t in G+[(len(y),len(y))]: parts.append((p0,s)); p0=t
        want=len(re.findall('[.?]',full))
        cand=[parts[pos]] if len(parts)==want else parts
        for s,t in cand:
            z=y[max(0,s-int(.03*sr)):t+int(.05*sr)]
            if len(z)<.18*sr: continue
            z=trim(z,sr); h=hear(R,np.pad(z,int(.3*sr)),sr); H.append(h)
            w=lambda x:plain(x).replace('1','won').replace('one','won')
            if w(h)!=w(word): continue
            like=float(np.mean([p@q for p,q in zip(ee(z,sr),whole)])); v=like+(.3*min(len(z)/sr,.6))
            if best is None or v>best[0]: best=(v,z,sr,like,h)
    if not best: print('NOT CLEAR',name,H,flush=True); continue
    v,z,sr,like,h=best; sf.write(f'say/me/{name}.wav',(z/np.abs(z).max()*.8).astype('f4'),sr); json.dump(dict(text=word,heard=h,like=round(like,2),sec=round(len(z)/sr,2),cut=True),open(f'say/me/{name}.json','w')); print(name,round(like,2),round(len(z)/sr,2),flush=True)
