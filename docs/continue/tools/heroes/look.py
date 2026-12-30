import json,sys
from PIL import Image,ImageDraw
# look.py <repo> <kind> <dirs> <anim[,anim]> <out> [zoom]
r,kind,dirs,an,out=sys.argv[1:6];z=int(sys.argv[6]) if len(sys.argv)>6 else 2
m=json.load(open(r+'/assets/sprites/manifest.json'))['units'][kind];fs=[Image.open(r+'/assets/sprites/'+f).convert('RGBA') for f in m.get('files',[m['file']])]
n=len(m['frames'])//8;rows=[]
for d in map(int,dirs):
  for a in an.split(','):
    s,c=m['anims'][a];row=[];last=None
    for i in range(c):
      f=m['frames'][d*n+s+i]
      if f==last: continue
      last=f;row.append((f,i))
    rows.append((d,a,row))
W,H,AX,AY=250,240,115,200
im=Image.new('RGBA',(W*max(len(x[2]) for x in rows),H*len(rows)),(120,140,80,255));dr=ImageDraw.Draw(im)
for j,(d,a,row) in enumerate(rows):
  for i,(f,k) in enumerate(row):
    x,y,w,h,ax,ay=f[:6];c=fs[f[6] if len(f)>6 else 0].crop((x,y,x+w,y+h));im.alpha_composite(c,(max(0,i*W+AX-ax),max(0,j*H+AY-ay)));dr.text((i*W+4,j*H+4),f'{a}{k} d{d}')
im=im.resize((im.width*z//2,im.height*z//2),0);im.convert('RGB').save(out);print(im.size)
