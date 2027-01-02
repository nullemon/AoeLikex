"""All spoken lines of trailers 8, 9 and 10.   python say8.py <part> <of>     -> say/<who>/<name>.wav (24 kHz) and .json
me: the owner's own voice, made by ZipVoice (Apache 2.0) from the recording the owner gave; general, villager: Kokoro (Apache 2.0).
Several takes; only takes whose words a recogniser (Whisper small) writes exactly count; of those the one that is most like the recording and has life in it."""
from zlex import *; import json,time
ME_=dict(
t8=["How many men does it take to build an empire?","You'll start with a handful.","Give them a home.","Give them a purpose.","Give them something worth defending.","Because sooner or later,","someone will come to take it.","Command the armies of ancient India.","Raise fortresses that withstand centuries.","Or bring them down in a single afternoon.","Every village.","Every soldier.","Every decision.","Yours.","These were the men who shaped India.","But what would you have done differently?","Legends of India.",
"Your enemy has ten thousand soldiers.","You have three thousand.","What's your move?","Before gunpowder, there were elephants.","Before cannons, there were kings.","And for two thousand years, they fought for India.","You've read about their victories.","You've studied their mistakes.","Now let's see if you can do better.","It begins with a villager.","A tree.","A pile of stone.","And an ambition to conquer everything."],
t9=["Did you hear that?","Remember that sound.","Behind these walls stood an empire.","Thousands of soldiers.","A fortress built to last centuries.","According to the records,","the siege would last six months.","Wait.","Where are you sending the cavalry?","And the elephants?","Oh.","That's rather clever.","Although, historically, this was where the defenders","won.","Well.","That changes things.","Over two thousand years of history.","Sixteen legendary rulers.","Sixty-nine battles.","I know how every one of them ends.","But I've never seen you play.","Six months.","That took you about six minutes.","Oh, for heaven's sake."],
t10=["We were baiting you.","Cut their supply.","Close the ring.","Crush their center with elephants.","Break their flanks with steel.","Outthink every king.","Hold fire.","Command every battlefield.","And if they hide behind stone,","Let them bring empires.","Sixteen legends.","Wishlist now on Steam."])
GEN=["They told us India was gold, silk, and divided kings.","One campaign, they said.","March through the storm.","Take the throne.","Then the hills caught fire,","and the ground started breathing.","They weren't hiding behind their walls,"]
VIL=["Just me?","Right."]
slug=lambda t: re.sub('[^a-z0-9]+','_',t.lower().replace("'",'')).strip('_')[:40]
plain=lambda t: re.sub('[^a-z0-9]','',t.lower().replace('sixteen','16').replace('sixty-nine','69').replace('ten thousand','10000').replace('10,000','10000').replace('three thousand','3000').replace('two thousand','2000').replace('six months','6months').replace('six minutes','6minutes').replace('wish list','wishlist').replace('centre','center').replace('steal','steel'))
if __name__=='__main__':
    P,N=map(int,sys.argv[1:3]); allm=list(dict.fromkeys(sum(ME_.values(),[])))
    if P==0: lex([r[2] for r in REF]+allm,fix={})
    else: time.sleep(6)
    for w in('me','general','george','villager'): os.makedirs(f'say/{w}',exist_ok=True)
    R=asr(); ee=spk(); whole=ee(ME,MSR); Z=zip2(guidance_scale=3.); K=None
    jobs=[('me',t) for t in allm]+[('general',t) for t in GEN]+[('george',t) for t in GEN]+[('villager',t) for t in VIL]
    for who,t in jobs[P::N]:
        f=f'say/{who}/{slug(t)}'
        if os.path.exists(f+'.json'): continue
        best=None; heard=[]
        for n in range(9):
            if n>=5 and best: break
            if who=='me':
                a,b,tx=REF[(1,2,1,0,2,1,0,2,1)[n]]; g=so.GenerationConfig(); g.reference_audio=ME[int(a*MSR):int(b*MSR)].astype('f4'); g.reference_sample_rate=MSR; g.reference_text=tx; g.num_steps=(4,8)[n%2]; g.speed=(1.,.95,.9,1.,.9,.85,.95,.8,.8)[n]; o=Z.generate(t,g)
            else:
                if K is None: d=S+'tts/kokoro/kokoro-multi-lang-v1_0/'; K=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',lexicon=d+'lexicon-gb-en.txt'),num_threads=1)))
                o=K.generate(t,sid=dict(general=25,george=26,villager=33)[who],speed=(.92,.88,.96,.84,1.,.8,1.05,.9,.9)[n])
            sr=o.sample_rate; y=np.array(o.samples,float)
            if len(y)<.15*sr or np.abs(y).max()<.01: continue
            y=trim(y,sr); h=hear(R,y,sr); heard.append(h)
            if plain(h)!=plain(t): continue
            m=meas(y,sr); like=float(np.mean([p@q for p,q in zip(ee(y,sr),whole)])) if who=='me' else 0; v=like+.02*min(m['st'],4.5)-.05*max(0,m['st']-6)
            if best is None or v>best[0]: best=(v,y,sr,like,m,n,h)
        if best is None: print('NOT CLEAR',who,t,'|',heard,flush=True); continue
        v,y,sr,like,m,n,h=best; sf.write(f+'.wav',(y/np.abs(y).max()*.8).astype('f4'),sr); json.dump(dict(text=t,heard=h,like=round(like,2),sec=round(len(y)/sr,2),f0=round(float(m['f0'])),st=round(float(m['st']),1),take=n),open(f+'.json','w')); print(who,t,round(like,2),round(len(y)/sr,2),round(float(m['f0'])),'take',n,flush=True)
