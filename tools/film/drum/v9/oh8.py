from say8 import *
L=lex([r[2] for r in REF]+["Oh, that's rather clever.","Oh. That's rather clever."]); Z=zip2(guidance_scale=3.); R=asr(); ee=spk(); whole=ee(ME,MSR); best=None
for n in range(7):
    a,b,tx=REF[(1,2,1,0,2,1,0)[n]]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.reference_text=tx; g.num_steps=(4,8)[n%2]; g.speed=(.9,.85,.95,.9,.8,.8,.85)[n]; o=Z.generate("Oh. That's rather clever.",g); sr=o.sample_rate; y=trim(np.array(o.samples,float),sr); h=hear(R,y,sr); like=float(np.mean([p@q for p,q in zip(ee(y,sr),whole)])); print(h,round(like,2),round(len(y)/sr,2),flush=True)
    if plain(h)==plain("Oh. That's rather clever.") and len(y)/sr<1.95 and (best is None or like>best[0]): best=(like,y,sr,h)
if best: like,y,sr,h=best; sf.write('say/me/oh_thats_rather_clever.wav',(y/np.abs(y).max()*.8).astype('f4'),sr); json.dump(dict(text="Oh. That's rather clever.",heard=h,like=round(like,2),sec=round(len(y)/sr,2)),open('say/me/oh_thats_rather_clever.json','w')); print('kept')
