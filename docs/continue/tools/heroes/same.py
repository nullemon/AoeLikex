import json,sys
from PIL import Image
P='/home/user/AoeLikex/assets/sprites/';O='/tmp/claude-0/s/113269537402/scratchpad/before/assets/sprites/'
a=json.load(open(O+'manifest.json'))['units'];b=json.load(open(P+'manifest.json'))['units']
print('units that differ:',[k for k in b if a.get(k)!=b[k]])
for k in sys.argv[1:]:
  A,B=a[k],b[k];ia=[Image.open(O+f).convert('RGBA') for f in A.get('files',[A['file']])];ib=[Image.open(P+f).convert('RGBA') for f in B['files']];na=len(A['frames'])//8;nb=len(B['frames'])//8;bad=0
  for d in range(8):
    for f in range(na):
      x=A['frames'][d*na+f];y=B['frames'][d*nb+f]
      g=lambda q,i:i[q[6] if len(q)>6 else 0].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])).tobytes()
      if x[2:6]!=y[2:6] or g(x,ia)!=g(y,ib):bad+=1
  print(k,na,nb,'rush' in B['anims'],'changed old pictures',bad)
