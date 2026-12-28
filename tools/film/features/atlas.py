import json,sys
from PIL import Image,ImageDraw
A='assets/sprites/';m=json.load(open(A+'manifest.json'));S=sys.argv[1]
print(m['grows']['house_a3'],m['buildings']['house_a3'])
def b(k):
    q=m['buildings'][k];im=Image.open(A+q['file']).convert('RGBA')
    if 'frames' in q: f=q['frames'][0];return im.crop((f[0],f[1],f[0]+f[2],f[1]+f[3])),f[4],f[5]
    x,y=q.get('x',0),q.get('y',0);return im.crop((x,y,x+q['w'],y+q['h'])),q['ax'],q['ay']
def gr(k,n):
    q=m['grows'][k];im=Image.open(A+q['file']).convert('RGBA');f=q['frames'][n];return im.crop((f[0],f[1],f[0]+f[2],f[1]+f[3])),f[4],f[5]
ks=[k for k in m['grows'] if not k.startswith(('wall','gate'))]
W=Image.new('RGB',(8*320,-(-len(ks)//8)*280),(70,90,50));d=ImageDraw.Draw(W)
for i,k in enumerate(ks):
    try:
        x,y=i%8*320,i//8*280;p,ax,ay=b(k);p=p.copy();g,gx,gy=gr(k,3)
        c=Image.new('RGBA',p.size);c.alpha_composite(p);t=Image.new('RGBA',p.size);t.paste(g,(int(ax-gx),int(ay-gy)));c.alpha_composite(t)
        s=min(1,310/c.width,250/c.height);c=c.resize((int(c.width*s),int(c.height*s)));W.paste(c,(x,y+20),c)
    except Exception as e: d.text((x,y+40),str(e)[:40],fill='red')
    d.text((x+4,y+2),k,fill='white')
W.save(S+'/look/moss_atlas.jpg',quality=85)
