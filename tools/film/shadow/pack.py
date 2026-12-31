"""The pieces of pieces.py, smaller and as webp, for leather/.   python pack.py <folder> <leather> <kind> ..."""
import sys,os,glob,json
from PIL import Image
a,b=sys.argv[1:3]
for k in sys.argv[3:]:
    q=.66 if k in('elephant','horse') else .6; j=json.load(open(f'{a}/{k}.json')); j['ppu']*=q
    for i in j['pieces'].values(): i['at']=[v*q for v in i['at']]; i['size']=[round(v*q) for v in i['size']]
    json.dump(j,open(f'{b}/{k}.json','w'),separators=(',',':'))
    for p in glob.glob(f'{a}/{k}_*_*.png'): m=Image.open(p); m.resize((max(1,round(m.width*q)),max(1,round(m.height*q))),Image.LANCZOS).save(f'{b}/{os.path.basename(p)[:-4]}.webp',quality=92,method=5)
