"""Pictures side by side, to look at.   python sheet.py out.jpg height a.jpg b.jpg ...      python sheet.py out.jpg height film.mp4 from step n [columns]"""
import sys,subprocess,io
from PIL import Image
out,h=sys.argv[1],int(sys.argv[2]); a=sys.argv[3:]
if a[0].endswith('.mp4'):
    f,s,st,n=a[0],float(a[1]),float(a[2]),int(a[3]); c=int(a[4]) if len(a)>4 else 6; P=[]
    for k in range(n):
        r=subprocess.run(['ffmpeg','-v','error','-ss',f'{s+k*st:.4f}','-i',f,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
        if r: P.append(Image.open(io.BytesIO(r)).convert('RGB'))
else: P=[Image.open(q).convert('RGB') for q in a]; c=min(6,len(P))
w=P[0].width*h//P[0].height; o=Image.new('RGB',(c*(w+4),-(-len(P)//c)*(h+4)))
for i,p in enumerate(P): o.paste(p.resize((w,h),Image.LANCZOS),(i%c*(w+4),i//c*(h+4)))
o.save(out,quality=88); print(o.size)
