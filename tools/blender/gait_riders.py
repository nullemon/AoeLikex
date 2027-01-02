"""Checks for new sheets of riders (run from the top folder of the game).

    python3 tools/blender/gait_riders.py same                      every old picture, movement and place must be as in the last commit
    python3 tools/blender/gait_riders.py <picture.png> <kind>...   one row per rider: idle, old walk, gallop, trot, other sides
"""
import sys
if len(sys.argv) < 2: sys.exit(__doc__)
if sys.argv[1] == 'same':
    # every old picture, movement and place of the load must be as it was in HEAD; only *_gait additions allowed
    import json,subprocess
    new=json.load(open('assets/sprites/manifest.json')); old=json.loads(subprocess.run(['git','show','HEAD:assets/sprites/manifest.json'],capture_output=True).stdout)
    bad=0; ch=[]
    for top in old:
        if top!='units' and old[top]!=new[top]: print('CHANGED',top); bad=1
    for k,o in old['units'].items():
        n=new['units'][k]
        if n==o: continue
        ch.append(k); a,b=len(o['frames'])//8,len(n['frames'])//8
        ok=all(o['frames'][d*a:d*a+a]==n['frames'][d*b:d*b+a] for d in range(8)) and all(n['anims'][q]==v for q,v in o['anims'].items()) and all(n['heads'][q]==v for q,v in o.get('heads',{}).items()) and all(o[q]==n[q] for q in o if q not in('frames','anims','heads','files','file','pace')) and all(n['pace'].get(q)==v for q,v in o.get('pace',{}).items())      # a pace may be added (a walk), none may change
        if not ok: print('OLD PICTURES CHANGED',k); bad=1
    print('changed kinds:',ch,'BAD' if bad else 'old pictures all the same')
    sys.exit(bad)
else:
    import json; from PIL import Image
    P='assets/sprites/';m=json.load(open(P+'manifest.json'))['units'];K=sys.argv[2:];T=[(7,'idle',0),(7,'walk',2),(7,'run',4),(7,'run',10),(7,'march',2),(7,'march',9),(3,'march',5),(5,'run',4),(0,'run',8),(1,'march',5)]
    W=Image.new('RGB',(200*len(T),215*len(K)),(112,128,72))
    for r,k in enumerate(K):
      u=m[k];n=len(u['frames'])//8;I=[Image.open(P+f).convert('RGBA') for f in u['files']]
      for c,(d,a,i) in enumerate(T):
        f=u['frames'][d*n+u['anims'][a][0]+i];g=I[f[6]].crop((f[0],f[1],f[0]+f[2],f[1]+f[3]));W.paste(g,(c*200+90-f[4],r*215+190-f[5]),g)
    W.save(sys.argv[1])
