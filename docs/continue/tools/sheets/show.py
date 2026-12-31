import json,sys
from PIL import Image,ImageDraw
O='/home/user/AoeLikex/assets/sprites/';o=json.load(open(O+'manifest.json'))['units'];n=json.load(open('a/manifest.json'))['units']
def pic(m,root,im,d,i):
    N=len(m['frames'])//len(m['dirs']);f=m['frames'][d*N+i];s=im.setdefault(f[6],Image.open(root+m['files'][f[6]]).convert('RGBA'));return s.crop((f[0],f[1],f[0]+f[2],f[1]+f[3])),f
for k in sys.argv[1:]:
    A=n[k]['anims'];print(k,A,len(o[k]['frames']),len(n[k]['frames']))
    W=300;rows=[]
    im1,im2={},{}
    names=[x for x in ('idle','walk','wind','attack','attack2','hurt','die') if x in A]
    sh=Image.new('RGB',(W*8,W*(len(names)+2)),(110,130,80));y=0
    def row(m,root,im,a,fr):
        global y
        for d in range(8):
            p,f=pic(m,root,im,d,fr);sh.paste(p,(d*W+150-f[4],y*W+265-f[5]),p)
        ImageDraw.Draw(sh).text((4,y*W+4),a,fill=(255,255,255));y+=1
    row(o[k],O,im1,'OLD idle',o[k]['anims']['idle'][0]);row(o[k],O,im1,'OLD attack',o[k]['anims']['attack'][0]+3)
    for a in names:
        s,c=A[a][:2];row(n[k],'a/',im2,'NEW '+a,s+(c//2 if a!='die' else c-1))
    sh.save(k+'.jpg',quality=88)
