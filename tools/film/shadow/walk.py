"""How a jointed puppet stands at any moment: the ways that pieces.py took from the game, played smoothly.   python walk.py <folder> <kind_side,..> out.jpg [move]     strip of 24 pictures of one round, with a mark under every standing foot"""
import json,os,math,numpy as np
_K={}
def kind(folder,k):
    f=os.path.join(folder,k+'.json')
    if f not in _K:
        j=json.load(open(f)); j['moves']={a:{q:np.array(r) for q,r in m.items()} for a,m in j['moves'].items()}; _K[f]=j
    return _K[f]
def way(r,t,loop):
    """row of a table at time t (in pictures), by a smooth curve through the neighbours"""
    n=len(r)
    if n==1: return r[0]
    i=int(math.floor(t)); u=t-i
    def at(k):
        if loop: q=r[k%n].copy(); turn=round((r[0][2]-r[-1][2])/(2*math.pi)); q[2]+=0*turn; return q
        return r[min(n-1,max(0,k))]
    a,b,c,d=(at(i+k) for k in(-1,0,1,2)); q=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3); return q
def stand(j,move,phase,loop=True):
    """{piece: (x, z, turned by, stretched)}; phase in rounds (loop) or 0..1 along a movement that ends"""
    m=j['moves'][move]; n=len(next(iter(m.values()))); t=phase*n if loop else phase*(n-1); o={}
    for q in j['order']: x,z,a,s=way(m[q],t,loop); o[q]=(float(x),float(z),float(a-j['pieces'][q]['ang']),float(s))
    return o
FAR=lambda q: (q[:2] in('ff','rf')) or q.endswith(('anf','knf','hipf','armf','elf','handf'))
def axis(q,ang,s):
    """2x2 (x right, z up): stretched along the limb, only as far as leather is believed"""
    s=min(1.06,max(.55,s)) if q[-1].isdigit() or any(k in q for k in('hip','kn','arm','el')) else 1.; c,d=math.cos(ang),math.sin(ang); return s,np.array([[c,-d],[d,c]])
if __name__=='__main__':
    import sys; from PIL import Image,ImageDraw
    F,names,out=sys.argv[1:4]; mv=sys.argv[4] if len(sys.argv)>4 else 'walk'; sheets=[]
    for name in names.split(','):
        k,side=name.split('_'); j=kind(F,k); im={q:Image.open(f'{F}/{name}_{q}.webp' if os.path.exists(f'{F}/{name}_{q}.webp') else f'{F}/{name}_{q}.png').convert('RGBA') for q in j['order']}; Z={'horse':175,'elephant':150}.get(k,235); cw,ch=(480,440) if k in('horse','elephant') else (300,440); n=24; cols=1920//cw; sh=Image.new('RGB',(cols*cw,-(-n//cols)*ch),(240,205,140)); go=j['go'].get(mv,0)
        base=ch-40
        for i in range(n):
            c=Image.new('RGBA',(cw*2,ch*2),(240,205,140,255)); d=ImageDraw.Draw(c); X=go*i/n; ox=cw*(.42 if k!='elephant' else .5); sx=lambda x:2*(ox+x*Z)
            for g in np.arange(-6,8,.25): d.line([sx(g-X),2*base,sx(g-X),2*base+(14 if abs(g-round(g))<.01 else 7)],fill=(120,70,30),width=2)
            d.line([0,2*base,cw*2,2*base],fill=(120,70,30),width=3)
            for q,(x,z,a,s) in stand(j,mv,i/n).items():
                P=j['pieces'][q]; f=Z*2/j['ppu']; s,R=axis(q,a,s); r0=P['ang']; U=np.array([[math.cos(r0),-math.sin(r0)],[math.sin(r0),math.cos(r0)]]); M=R@U@np.diag([s,1])@U.T*f; Mi=np.linalg.inv(M); fl=np.diag([1,-1.]); A=fl@Mi@fl; px,py=sx(x),2*(base-z*Z); off=np.array(P['at'])-A@np.array([px,py]); g=im[q]
                if FAR(q): v=np.array(g).astype(float); v[...,:3]*=.62; g=Image.fromarray(v.astype('u1'),'RGBA')
                c.alpha_composite(g.transform(c.size,Image.AFFINE,(A[0,0],A[0,1],off[0],A[1,0],A[1,1],off[1]),Image.BICUBIC))
            for q,r in j['feet'].get(mv,{}).items():
                if r[i][0]<.014:
                    t=i      # where this foot came down: follow it back to its first standing picture
                    while r[(t-1)%n][0]<.014 and i-t<n: t-=1
                    p=go*t/n+r[t%n][1]; d.polygon([(sx(p-X),2*base+4),(sx(p-X)-11,2*base+26),(sx(p-X)+11,2*base+26)],fill=(200,30,20) if q.endswith('n') or q[1]=='n' else (40,70,160))
            c=c.resize((cw,ch),Image.LANCZOS); ImageDraw.Draw(c).text((6,4),f'{name} {i}/24',fill=(90,40,10)); sh.paste(c.convert('RGB'),(i%cols*cw,i//cols*ch))
        sheets.append(sh)
    W=max(s.width for s in sheets); o=Image.new('RGB',(W,sum(s.height for s in sheets)),(240,205,140)); y=0
    for s in sheets: o.paste(s,(0,y)); y+=s.height
    o.save(out,quality=90)
