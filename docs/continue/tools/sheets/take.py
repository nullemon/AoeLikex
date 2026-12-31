# python3 -I take.py key... : takes these sheets from /dev/shm/nf/a into the repository
import json,sys,shutil
O='/home/user/AoeLikex/assets/sprites/';t=open(O+'manifest.json').read();o=json.loads(t);n=json.load(open('/dev/shm/nf/a/manifest.json'))
rt=json.dumps(o,indent=1)+'\n';print('same writing before:',rt==t, 'ascii' if rt==t else json.dumps(o,indent=1,ensure_ascii=False)+'\n'==t)
for k in sys.argv[1:]:
    o['units'][k]=n['units'][k]
    for f in o['units'][k].get('files') or [o['units'][k]['file']]: shutil.copy('/dev/shm/nf/a/'+f,O+f)
open(O+'manifest.json','w').write(json.dumps(o,indent=1)+'\n')
