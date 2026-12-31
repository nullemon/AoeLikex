"""The opening of the gameplay trailer: the shadow theatre.   FIG=folder python opening.py first last width samples folder [step]
30 pictures a second, 13 seconds: 0-390. From picture 354 the cloth tears: there the pictures have a see-through hole for the game.
A 0.0 a lamp is lit behind a cloth  B 2.4 the feet of an elephant, close  C 5.0 two armies before a fort  D 8.4 the name, cut into leather  E 10.8 the elephant comes, everything goes dark, the cloth tears"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from stage import *
CUT=dict(B=2.4,C=5.0,D=8.4,E=10.8,RIP=11.8,END=13.0)
def flick(t):      # the flame lives: a slow breath, a quick tremble, now and then it ducks
    d=max(0.,math.sin(t*2.1+.7)*math.sin(t*3.7+2.2)-.45); return 1+.045*math.sin(t*23+1.5*math.sin(t*5))+.035*math.sin(t*37.3+1)+.05*math.sin(t*9.1+2)-.30*d
def fl(x,y,z,e,t,r=.028): return lamp(x+.012*math.sin(t*6.1)+.006*math.sin(t*17.3),y,z+.007*math.sin(t*7.7+1)+.004*math.sin(t*21),e*flick(t),r)      # and so all shadows stir a little
def shot(u):       # picture of the archer's movement, u seconds after the string is let go
    return kf(u,[(-1.15,0.),(-.45,1.6),(-.15,2.),(-.001,2.),(.07,3.),(.45,4.),(.80,5.),(1.25,6.)])
def goes(name,x,z,y=.03,x0=0.,ph=0.,move='walk',size=1.,flip=False,**k):
    """a puppet that is on its way: its step follows from where it is, so a foot on the ground stays there"""
    return figure(name,x,z,y,move,ph+(x-x0)*(-1 if flip else 1)/round_(name,move,size),size,flip,**k)
def flies(p,u,far=1.7,T=.95,up=.10):
    """an arrow, u seconds after it left the bow at p (x, z, direction)"""
    q=u/T
    if 0<q<1: x,z,a=p; v=math.tan(a)*far+up; prop('arrow',x+far*q,z+v*q-(v+.30)*q*q,.020,.17,tilt=-math.atan2(v-2*(v+.30)*q,far))
HERE=.40      # seconds after the cut E: here he has reached the cloth
def comes(t,K):
    """the great elephant. As real players do it: first held close to the lamp, a huge, soft, faint shadow; brought to the cloth he is small, dark and sharp; then back to the lamp, and he swallows the light"""
    a=t-CUT['E']; p=ease((a+.10)/(HERE+.10)); q=ease((a-HERE)/(1.-HERE)); y=.74-.68*p+.64*q; sx=-.62-.48*q; X=.12*ease(a/.4)
    xe=X+(sx-X)*(1-y/.95) if q<=0 else -.62*(1-.06/.95)+.12*.06/.95+(-.20+.62*(1-.06/.95)-.12*.06/.95)*q
    goes('elephant_red',xe,K,y,ph=.3,size=1.10,res=554,stick=0,veil=.02+.98*ease((a+.10)/(HERE+.02)))
def picture(k,w,spp,path):
    t=k/FPS; bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); rip=max(0.,(t-CUT['RIP'])/.75); sw=t*1.3; stage(sw,cloth=rip<=0); G=.17
    wob=lambda a,f,p=0.: a*math.sin(2*math.pi*f*t+p); K=G+.004      # K: where soles stand
    prop('ground',0,G-.150,.012,3.9)
    if t<CUT['B']:         # the lamp is lit; two trees; riders gallop past
        u=t/CUT['B']; on=kf(t,[(.20,0.),(.42,.06),(.54,1.05),(.70,.42),(.95,.9),(2.4,1.)]); fl(.16,.62,.80,15*on,t); prop('tree1',-.62,G,.03,.88,tilt=wob(.006,.4)); prop('tree2',1.10,G,.05,.80,tilt=wob(.006,.4,1))
        prop('reeds1',-.20,.33,.27,.26,tilt=wob(.03,.5)); prop('reeds2',.55,.35,.24,.24,tilt=wob(.03,.45,2))
        v=1.12; goes('horse_red',-1.16+v*(t-.45),K,.026,ph=.1); goes('horse_red',-2.10+v*(t-.45),K,.050,ph=.55,size=.94)
        camera((.02+.16*u,-1.62+.12*u,.52),(.06+.10*u,0,.535),40)
    elif t<CUT['C']:       # close: feet, bells, painted hide; spearmen walk before him
        a=t-CUT['B']; u=a/2.6; v=.34; fl(.25,.85,.72,24,t); goes('elephant_red',-.66+v*a,K,.022,ph=.1,size=1.25,res=554); goes('elephant_red',-2.02+v*a,K,.07,ph=.6,size=1.2)
        for i,(x,y) in enumerate(((.17,.030),(.43,.036))): goes('spear_red',x+.33*a,K,y,ph=.35*i,size=1.22,res=560)
        prop('reeds1',.50,.36,.33,.20,tilt=wob(.03,.45,1)); prop('reeds2',.02,.34,.36,.18,tilt=wob(.03,.4))
        up=float(ease((u-.52)/.48)); camera((-.22+.70*u,-1.0,.36+.13*up),(-.16+.72*u,0,.372+.17*up),42)      # beside him, feet first; at the end up to his eye
    elif t<CUT['D']:       # the riders charge at spears and elephants before the fort
        a=t-CUT['C']; u=a/3.4; fl(-.05+.12*u,.80,.86,34,t)
        prop('fort',1.66,G,.12,1.70); prop('tree1',-1.22,G,.10,.92,tilt=wob(.006,.4)); prop('moon',.30,.93,.07,.24,tilt=.12*t); [prop('bird',-.75+.30*i+.12*a+.05*(i%2),1.06+.05*math.sin(i*2.2)-.05*i,.03,.085,tilt=.10*math.sin(t*9+i)) for i in range(3)]
        rel=(.60,2.20); near=lambda q:min(rel,key=lambda r:abs(q-r-.15)); xe=lambda q:-1.10+.065*q; sh=lambda q:shot(q-near(q))
        goes('elephant_red',xe(a),K,.040,ph=.2,size=1.04,shoot=sh(a))
        figure('archer_red',-.44,K,.026,'attack',kf(a,[(0,.6),(.75,2.),(2.5,2.),(3.2,.0)]),1.10)      # he draws, holds, and sinks the bow when the riders turn away
        for i in range(2): figure('spear_red',-.20+.21*i,K,.018+.004*i,'attack',.35*(1-math.cos(5.2*a+i*1.3)),1.10)      # the spears stand levelled
        for r_ in rel:      # the arrows go high over all heads, out of the picture
            u_=a-r_
            if 0<u_<.8: x0,z0,_=bow_at('elephant_red',xe(r_),K,'walk',.2+xe(r_)/round_('elephant_red','walk',1.04),1.04,'a_'); q=u_/.95; prop('arrow',x0+2.6*q,z0+.90*q-.50*q*q,.020,.17,tilt=-math.atan2(.90-q,2.6))
        v=.62; h=.22         # the riders gallop up, turn on their sticks before the spears, as puppets do, and gallop away; nobody is touched
        for y,X0,T,p,g in ((.022,.64,1.42,.0,1.0),(.036,.74,2.52,.42,.96)):
            c=a-T; far=abs(c)-h/2 if abs(c)>h else c*c/(2*h); e=figure('horse_blue',X0+v*far,K,y,'walk',p+math.copysign(v*far,c)/round_('horse_blue','walk',g),g); f=math.sin(math.pi/2*max(-1,min(1,c/h))); e.scale.x=f if abs(f)>.07 else math.copysign(.07,f or 1)
        prop('reeds1',-.74,.36,.30,.28,tilt=wob(.03,.5)); prop('reeds2',.76,.36,.30,.26,tilt=wob(.03,.45,2))
        camera((-.02+.06*u,-2.36-.06*u,.70),(-.02+.06*u,0,.715),41)
    elif t<CUT['E']:       # the name
        a=t-CUT['D']; z=kf(a,[(0,2.75),(.42,1.60),(.55,1.635),(.70,1.60)]); fl(.05*math.sin(a),.95,.95,kf(a,[(0,42),(.42,46),(.62,90),(1.2,62),(2.4,66)]),t); prop('name',0,z,.02,2.14,tilt=.010*math.sin(a*5)*math.exp(-a*1.2),hang=True)
        if k>=322: comes(t,K)
        camera((0,-2.72+.12*a,.98),(0,0,1.04),40)
    else:                  # he comes
        a=t-CUT['E']; z=1.60+2.2*ease((a-.05)/.5)
        if z<3.4: prop('name',0,z,.02,2.14,hang=True)
        q=ease((a-HERE)/(1.-HERE)); comes(t,K); lamp(.12*ease(a/.4),.95,.95-.52*q,kf(t,[(CUT['E'],63),(CUT['E']+.45,62),(CUT['RIP'],17),(CUT['RIP']+.12,30),(CUT['END'],30)])*flick(t),r=.028-.021*ease((a-HERE)/.4)); shake=.012*max(0,a-.35)*(a<1.25)
        if rip>0:
            torn(0.,min(1,rip),sw); sc.render.film_transparent=True
            for o in bpy.data.objects:
                if o.type=='MESH' and o.name.split('.')[0] not in ('half','border','Cube'): o.visible_camera=False
            l=bpy.data.lights.new('day','AREA'); l.energy=6*ease((t-CUT['RIP'])*FPS/19); l.size=1.2; l.color=(1,.72,.42); o=link(bpy.data.objects.new('day',l)); o.location=(0,.8,.9); o.rotation_euler=(-math.pi/2,0,0); o.visible_camera=False      # the daylight swells with the hole (full at picture 373): no flash at the first tear
        camera((shake*math.sin(t*71),-2.43+1.55*ease((t-CUT['RIP']-.10)/1.0),.98+shake*math.sin(t*57)-.06*ease(rip)),(0,.3,1.047-.027*ease(a/.6)-.10*ease(rip)),40)
    if t<CUT['RIP']: pass
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC',k,round(time.time()-T,1),flush=True)
def card(name,k,w,spp,path):
    """a word card, 45 pictures: the panel falls into the light, puppets of the game run past below it"""
    t=k/FPS; n=int(name[4:]); bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); stage(n+t*1.3); d=1 if n%2 else -1; z=kf(t,[(0,2.35),(.20,1.50),(.29,1.53),(.40,1.50)]); G=.28
    fl(.25*d*(t-.7),.95,.88,kf(t,[(0,40),(.2,50),(.3,92),(.8,64)]),t+n); prop(name,0,z,.02,1.78,tilt=.012*d*math.sin(t*6)*math.exp(-t*1.5),hang=True); prop('ground',0,G-.150,.012,3.9); u=['horse_red','elephant_red','spear_red','horse_blue'][n-1]; sp=(.72,.19,.21,.72)[n-1]; gap=(.86,1.12,.40,.86)[n-1]; size=(.62,.44,.80,.62)[n-1]
    for i in range(7): goes(u,(-1.75+gap*i+sp*(t-.4))*d,G+.004,.028+.005*(i%3),ph=i*.37,size=size,flip=d<0,res=300,stick=.07)
    camera((0,-2.62+.10*t,.90),(0,0,.89),40); sc.render.image_settings.file_format='PNG'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC',name,k,round(time.time()-T,1),flush=True)
def end(k,w,spp,path):
    """the end, 240 pictures: the name again, the whole army marches past below it, then the lamp goes out"""
    t=k/FPS; bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); stage(9+t*1.3); G=.27; z=kf(t,[(0,2.40),(.22,1.475),(.31,1.505),(.44,1.475)])
    lamp(.30*math.sin(t*.4-.8),.95,.92,kf(t,[(0,38),(.22,48),(.34,98),(1.2,66),(5.6,60),(6.3,34),(6.6,44),(7.4,0.)])*flick(t)); prop('name',0,z,.02,1.64,tilt=.011*math.sin(t*5)*math.exp(-t*1.1),hang=True); prop('ground',0,G-.150,.012,3.9); prop('tree1',-1.36,G,.08,.62,tilt=.006*math.sin(t*2.5)); prop('tree2',1.40,G,.08,.60,tilt=.006*math.sin(t*2.5+1))
    v=.175; q=-.50+v*t      # the head of the column; horses trot, so that all keep the same pace
    for i,(u,x) in enumerate([('spear_red',0.),('spear_red',-.24),('elephant_red',-.78),('horse_red',-1.42),('horse_red',-1.88),('elephant_red',-2.50),('spear_red',-3.02)]):
        goes(u,q+x+.55,G+.004,.028+.005*(i%3),ph=i*.31,move='trot' if u[0]=='h' else 'walk',size={'s':.66,'e':.44,'h':.58}[u[0]],res=300,stick=.07)
    camera((0,-2.62+.014*t,.92),(0,0,.90),40); sc.render.image_settings.file_format='PNG'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC end',k,round(time.time()-T,1),flush=True)
if __name__=='__main__':
    a,b,w,spp=map(int,sys.argv[1:5]); out=os.path.abspath(sys.argv[5]); st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True)
    for k in range(a,b+1,st):
        p=os.path.join(out,'%04d.png'%k)
        if not os.path.exists(p): (end(k,w,spp,p) if sys.argv[7]=='end' else card(sys.argv[7],k,w,spp,p)) if len(sys.argv)>7 else picture(k,w,spp,p)      # ... 0 44 1920 64 folder 1 card1
