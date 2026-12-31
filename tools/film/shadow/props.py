"""Third step: what is cut from leather without a model: trees, a fort, the hanging panel with the name.   python props.py <folder>
Light shines through the holes; everything else is painted leather. Letters: our own (assets/fonts/bharat-title.woff2)."""
import sys,os,math,io,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
out=sys.argv[1]; R0=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'); rng=np.random.default_rng(7)
INK=(16,11,9,255); RED=(200,48,32,255); GRN=(70,122,48,255); OCH=(236,170,58,255); BRN=(128,62,28,255); DG=(36,78,36,255); SK=(214,150,92,255); HOLE=(0,0,0,0)
def font(px):
    f=TTFont(os.path.join(R0,'assets/fonts/bharat-title.woff2')); f.flavor=None; b=io.BytesIO(); f.save(b); b.seek(0); return ImageFont.truetype(b,px)
class Cut:
    def __init__(s,w,h): s.k=2; s.w,s.h=w,h; s.i=Image.new('RGBA',(w*2,h*2),(0,0,0,0)); s.d=ImageDraw.Draw(s.i)
    def p(s,q): return [(x*2,y*2) for x,y in q]
    def poly(s,q,c,l=5): s.d.polygon(s.p(q),fill=c); (l and s.d.line(s.p(list(q)+[q[0],q[1]]),fill=INK,width=l*2,joint='curve'))
    def dot(s,x,y,r,c=HOLE,l=0): s.d.ellipse([(x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2],fill=c,outline=INK if l else None,width=l*2)
    def flower(s,x,y,r,n=8): s.dot(x,y,r*.26); [s.d.polygon(s.p([(x+r*q*math.cos(a+da),y+r*q*math.sin(a+da)) for q,da in ((.40,0),(.72,.22),(1,0),(.72,-.22))]),fill=HOLE) for a in np.arange(n)*2*math.pi/n]
    def row(s,a,b,step,r): n=max(1,int(math.dist(a,b)/step)); [s.dot(a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n,r) for i in range(n)]
    def save(s,name): s.i.resize((s.w,s.h),Image.LANCZOS).save(os.path.join(out,name+'.png')); print(name,s.w,s.h)
def leaf(c,x,y,a,L,w,col):
    f=lambda u,v:(x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v); T=np.linspace(0,1,12); W=w*np.sin(np.pi*T**.75); c.poly([f(L*t,v) for t,v in zip(T,W)]+[f(L*t,-v) for t,v in list(zip(T,W))[::-1]],col,3); c.row(f(L*.2,0),f(L*.82,0),11,2.6)
def tree(name,seed):
    """a tree as the leather workers cut it: a bent trunk and fans of single leaves"""
    r=np.random.default_rng(seed); c=Cut(1000,1260); T=np.linspace(0,1,24); ax=lambda t:500+60*math.sin(t*3.2+seed)*t; c.poly([(ax(t)-46*(1-.62*t)-60*max(0,.12-t)/.12,1200-720*t) for t in T]+[(ax(t)+46*(1-.62*t)+60*max(0,.12-t)/.12,1200-720*t) for t in T[::-1]],BRN,6)
    for t in np.linspace(.08,.9,12): c.row((ax(t)-26*(1-.5*t),1200-720*t),(ax(t)+26*(1-.5*t),1192-720*t),17,3.2)
    tips=[]
    for i in range(9):
        a=-math.pi/2+(i-4)*.40; t=.52+.05*(4-abs(i-4))*2; x0,y0=ax(t),1200-720*t; L=300+70*math.cos((i-4)*.7)+r.uniform(-20,20); e=(x0+L*math.cos(a),y0+L*.92*math.sin(a)); m=((x0+e[0])/2+20*math.sin(i),(y0+e[1])/2+24); q=[((1-u)**2*x0+2*u*(1-u)*m[0]+u*u*e[0],(1-u)**2*y0+2*u*(1-u)*m[1]+u*u*e[1]) for u in np.linspace(0,1,14)]; c.d.line(c.p(q),fill=INK,width=30,joint='curve'); c.d.line(c.p(q),fill=BRN,width=16,joint='curve'); tips.append((e,a)); tips.append((q[8],a+.5)); tips.append((q[8],a-.5))
    for (x,y),a in sorted(tips,key=lambda q:-q[0][1]):
        for j in range(9): b=a+(j-4)*.52; leaf(c,x,y,b,92+r.uniform(-8,12)-abs(j-4)*3,19,GRN if (j+int(x))%3 else DG)
        c.dot(x,y,15,RED,4); c.dot(x,y,5)
    c.save(name)
def fort():
    """a hill fort wall with round bastions, rounded merlons, a gate with a pointed arch"""
    c=Cut(2300,1260); base=1200
    def merlons(x0,x1,y,n):
        w=(x1-x0)/n
        for i in range(n): x=x0+w*(i+.5); c.poly([(x-w*.38,y+4),(x-w*.38,y-w*.55),(x-w*.2,y-w*.95),(x,y-w*1.18),(x+w*.2,y-w*.95),(x+w*.38,y-w*.55),(x+w*.38,y+4)],SK,4); c.dot(x,y-w*.42,w*.12)
    def wall(x0,x1,top,b=0): c.poly([(x0-b,base),(x0,top),(x1,top),(x1+b,base)],SK,6); [ (c.d.line(c.p([(x0-b*(y-top)/(base-top),y),(x1+b*(y-top)/(base-top),y)]),fill=INK,width=6)) for y in range(top+70,base-20,88)]; [c.row((x0+16,y+44),(x1-16,y+44),34,4) for y in range(top+70,base-60,88)]
    wall(60,2240,640); merlons(60,2240,640,38)
    for x in (260,760,1540,2040): wall(x-120,x+120,470,40); c.poly([(x-140,470),(x-140,430),(x+140,430),(x+140,470)],RED,5); c.row((x-128,450),(x+128,450),24,6); merlons(x-140,x+140,430,6); [c.poly([(x+d-16,640),(x+d-16,590),(x+d,562),(x+d+16,590),(x+d+16,640)],INK,0) for d in (-60,0,60)]
    x=1150; wall(x-250,x+250,330,10); c.poly([(x-275,330),(x-275,282),(x+275,282),(x+275,330)],RED,5); c.row((x-262,306),(x+262,306),26,7); merlons(x-275,x+275,282,11)
    arch=lambda w,h:[(x-w,base)]+[(x-w*math.cos(t)**.8,base-h*.60-h*.4*math.sin(t)) for t in np.linspace(0,math.pi/2,14)]+[(x+w*math.cos(t)**.8,base-h*.60-h*.4*math.sin(t)) for t in np.linspace(0,math.pi/2,14)[::-1]]+[(x+w,base)]
    c.poly(arch(190,640),RED,7); [c.dot(x+s_*168,base-60-i*44,6) for s_ in (-1,1) for i in range(8)]; c.poly(arch(145,560),BRN,7); [c.dot(x+i*36,base-40-j*46,7,OCH,3) for i in range(-3,4) for j in range(10) if j*46<380-abs(i)*24]; c.d.line(c.p([(x,base),(x,base-555)]),fill=INK,width=12); c.flower(x-205,430,38); c.flower(x+205,430,38); c.flower(x,440,58,12); [c.poly([(x+d-34,640),(x+d-34,560),(x+d,510),(x+d+34,560),(x+d+34,640)],OCH,5) for d in (-215,215)]; c.save('fort')
def name(lines=(('LEGENDS',780,415,26),('OF INDIA',620,820,30)),file='name',bar=628):
    """the hanging panel: black and red leather; light comes through the letters alone"""
    W,H=2300,1130; c=Cut(W,H); c.poly([(20,20),(W-20,20),(W-20,H-20),(20,H-20)],INK,0); c.poly([(52,52),(W-52,52),(W-52,H-52),(52,H-52)],(150,26,18,255),6); c.poly([(118,118),(W-118,118),(W-118,H-118),(118,H-118)],(22,14,11,255),6)
    n=23; [ (c.flower(85+(W-170)*i/n,85,24),c.flower(85+(W-170)*i/n,H-85,24)) for i in range(n+1)]; [(c.flower(85,85+(H-170)*i/11,24),c.flower(W-85,85+(H-170)*i/11,24)) for i in range(1,11)]
    m=Image.new('L',c.i.size,0); d=ImageDraw.Draw(m)
    for t,px,y,tr in lines:
        f=font(px); w=sum(f.getlength(q)+tr for q in t)-tr
        if w>3850: f=font(int(px*3850/w)); w=sum(f.getlength(q)+tr for q in t)-tr
        X=W-w/2
        for q in t: d.text((X,y*2),q,font=f,fill=255,anchor='lm'); X+=f.getlength(q)+tr
    c.i.putalpha(Image.fromarray((np.array(c.i)[...,3]*(1-np.array(m)/255.)).astype('u1'))); d2=c
    big=np.array(m.filter(ImageFilter.MaxFilter(9)))>0; a=np.array(c.i); edge=big&(np.array(m)<128); a[edge]=(232,150,48,255); c.i=Image.fromarray(a); c.d=ImageDraw.Draw(c.i)
    [c.row((W/2-(-1)**i*160,bar),(W/2-(-1)**i*820,bar),26,5) for i in range(2)]; c.flower(W/2,bar,50,12); c.flower(W/2-105,bar,28); c.flower(W/2+105,bar,28); c.save(file)
tree('tree1',1); tree('tree2',4); fort(); name()
def ground():
    c=Cut(4200,190); c.poly([(0,14),(4200,14),(4200,190),(0,190)],BRN,6); c.poly([(0,60),(4200,60),(4200,190),(0,190)],(150,26,18,255),5)
    for i in range(42): c.flower(50+i*100,112,30); c.poly([(100*i+80,58),(100*i+100,28),(100*i+120,58)],OCH,3)
    for i in range(130): x=rng.uniform(0,4200); [leaf(c,x,18,-math.pi/2+(j-1)*.45,34,5,DG) for j in range(0)]
    c.save('ground')
ground()
def arrow(): c=Cut(330,40); c.poly([(20,17),(290,17),(290,23),(20,23)],BRN,3); c.poly([(286,8),(326,20),(286,32)],INK,0); c.poly([(6,6),(60,8),(72,20),(60,32),(6,34),(18,20)],RED,3); c.save('arrow')
def moon():
    c=Cut(700,700); c.dot(350,350,335,OCH,8); c.dot(350,350,268,(248,206,120,255),6); [c.dot(350+300*math.cos(a),350+300*math.sin(a),9) for a in np.arange(36)*math.pi/18]; [leaf(c,350+90*math.cos(a),350+90*math.sin(a),a,160,34,OCH) for a in np.arange(12)*math.pi/6]; c.dot(350,350,74,RED,6); c.flower(350,350,58,12); c.save('moon')
def bird(): c=Cut(300,190); c.poly([(10,96),(90,84),(150,70),(118,14),(196,66),(240,60),(292,74),(246,92),(200,116),(130,122),(88,112),(20,124)],DG,4); c.poly([(150,72),(96,22),(82,2),(140,26),(192,68)],RED,4); c.dot(252,72,4); c.row((104,98),(214,92),14,3); c.save('bird')
arrow(); moon(); bird()
def reeds(name,seed):
    """river grass with plumes; stands near the lamp, so its shadow is great and soft"""
    r=np.random.default_rng(seed); c=Cut(900,1000)
    for i in range(26): x=450+r.normal(0,150); a=-math.pi/2+(x-450)/520+r.normal(0,.10); L=r.uniform(420,900); f=lambda t:(x+L*t*math.cos(a+.5*(a+math.pi/2)*t),990+L*t*math.sin(a+.5*(a+math.pi/2)*t)); T=np.linspace(0,1,14); w=r.uniform(7,13); c.poly([(f(t)[0]-w*(1-t)**.7,f(t)[1]) for t in T]+[(f(t)[0]+w*(1-t)**.7,f(t)[1]) for t in T[::-1]],(DG,GRN,BRN)[i%3],3); (i%4==0) and [leaf(c,*f(.70+.03*j),a+(-1)**j*.55,70-j*4,8,OCH) for j in range(10)]
    c.save(name)
reeds('reeds1',3); reeds('reeds2',8)
def card(file,a,b): name(((a,470,395,24),(b,700,810,26)),file,600)
for q in sys.argv[2:]: f,a,b=q.split('|'); card(f,a,b)      # python props.py <folder> 'card1|BUILD|YOUR KINGDOM'
