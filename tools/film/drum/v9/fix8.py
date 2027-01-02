from say8 import *
R=asr()
if sys.argv[1]=='gen':
    d=S+'tts/kokoro/kokoro-multi-lang-v1_0/'; K=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',lexicon=d+'lexicon-gb-en.txt'),num_threads=1)))
    for t,mx in (("One campaign, they said.",1.85),("March through the storm.",1.7),("They weren't hiding behind their walls,",2.05),("and the ground started breathing.",2.3)):
        best=None
        for sp in (1.,1.06,1.12,1.18,1.24):
            o=K.generate(t,sid=25,speed=sp); sr=o.sample_rate; y=trim(np.array(o.samples,float),sr); h=hear(R,y,sr); print(t,sp,round(len(y)/sr,2),h,flush=True)
            if len(y)/sr<=mx and plain(h)==plain(t): best=(y,h); break
        if best: y,h=best; f='say/general/'+slug(t); sf.write(f+'.wav',(y/np.abs(y).max()*.8).astype('f4'),sr); json.dump(dict(text=t,heard=h,like=0,sec=round(len(y)/sr,2)),open(f+'.json','w'))
else:
    time.sleep(1); ee=spk(); whole=ee(ME,MSR); Z=zip2(guidance_scale=3.); best=None; W=lambda y,sr:(lambda e:e/e.max())(np.sqrt(np.convolve(y*y,np.ones(int(.02*sr))/int(.02*sr),'same')))
    for n in range(12):
        a,b,tx=REF[(1,2,1,2)[n%4]]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.reference_text=tx; g.num_steps=(4,8)[n%2]; g.speed=(.7,.6)[n//6]; g.silence_scale=1.
        o=Z.generate(("Oh. And the elephants.","Oh. I know. That changes things.","Oh, for heaven's sake.")[n%3],g); sr=o.sample_rate; y=np.array(o.samples,float); q=W(y,sr)<.07; d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0])); G=[s for s,t in zip(d[::2],d[1::2]) if t-s>.05*sr and s>.15*sr]
        if not G: continue
        z=trim(y[:G[0]+int(.05*sr)],sr); L=len(z)/sr
        if L>.8: continue
        like=float(np.mean([p@q for p,q in zip(ee(z,sr),whole)])); h=hear(R,np.pad(z,int(.3*sr)),sr); print(n,round(L,2),round(like,2),h,flush=True)
        if h.lower().strip(' .,!') in('oh','ohh','o') and (best is None or like>best[0]): best=(like,z,sr,h)
    if best and best[0]>.12: like,z,sr,h=best; sf.write('say/me/oh.wav',(z/np.abs(z).max()*.8).astype('f4'),sr); json.dump(dict(text='Oh.',heard=h,like=round(like,2),sec=round(len(z)/sr,2)),open('say/me/oh.json','w')); print('kept',like)
