from say8 import *
L=lex([r[2] for r in REF]+['Sixty nine battles.','Sixty nine historical battles.','Sixteen legends. Sixty nine battles.'])
Z=zip2(guidance_scale=3.); R=asr(); ee=spk(); whole=ee(ME,MSR); best=None
for n in range(8):
    a,b,tx=REF[(1,2,1,0,2,1,0,2)[n]]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.reference_text=tx; g.num_steps=(4,8)[n%2]; g.speed=(1.,.95,.9,1.,.9,.85,.95,.8)[n]; o=Z.generate('Sixty nine battles.',g); sr=o.sample_rate; y=trim(np.array(o.samples,float),sr); h=hear(R,y,sr); like=float(np.mean([p@q for p,q in zip(ee(y,sr),whole)])); print(h,round(like,2),round(len(y)/sr,2))
    if plain(h)=='69battles' and (best is None or like>best[0]): best=(like,y,sr,h)
like,y,sr,h=best; sf.write('say/me/sixty_nine_battles.wav',(y/np.abs(y).max()*.8).astype('f4'),sr); json.dump(dict(text='Sixty-nine battles.',heard=h,like=round(like,2),sec=round(len(y)/sr,2)),open('say/me/sixty_nine_battles.json','w'))
