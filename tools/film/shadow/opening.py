"""The opening of the gameplay trailer: the shadow theatre.   FIG=folder python opening.py first last width samples folder [step]
30 pictures a second, 13 seconds: 0-390. From picture 354 the cloth tears: there the pictures have a see-through hole for the game.
A 0.0 a lamp is lit behind a cloth  B 2.4 the feet of an elephant, close  C 5.0 two armies before a fort  D 8.4 the name, cut into leather  E 10.8 the elephant comes, everything goes dark, the cloth tears"""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from stage import *
CUT=dict(B=2.4,C=5.0,D=8.4,E=10.8,RIP=11.8,END=13.0)
def flick(t): return 1+.05*math.sin(t*23)+.04*math.sin(t*37.3+1)+.05*math.sin(t*9.1+2)
def picture(k,w,spp,path):
    t=k/FPS; bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); rip=max(0.,(t-CUT['RIP'])/.75); sw=t*1.3; stage(sw,cloth=rip<=0); G=.17
    wob=lambda a,f,p=0.: a*math.sin(2*math.pi*f*t+p)
    ele=lambda x,y,ph,size=1.,flip=False,am=.17: puppet('elephant_red',x,G,y,flip,size,walk=t*.62+ph,amp=am,rock=.020*math.sin(4*math.pi*(t*.62+ph)),bob=.008*abs(math.sin(2*math.pi*(t*.62+ph))))
    man=lambda x,y,ph,c='red',flip=False,size=1.: puppet('spear_'+c,x,G,y,flip,size,walk=t*1.25+ph,amp=.30,rock=.035*math.sin(2*math.pi*(t*1.25+ph)),bob=.010*abs(math.sin(2*math.pi*(t*1.25+ph))))
    hrs=lambda x,y,ph,c='blue',flip=True,size=1.: puppet('horse_'+c,x,G+.018,y,flip,size,walk=t*1.7+ph,amp=.26,rock=.085*math.sin(2*math.pi*(t*1.7+ph)),bob=.028*math.sin(2*math.pi*(t*1.7+ph)+1.2))
    prop('ground',0,G-.150,.012,3.9)
    if t<CUT['B']:         # the lamp is lit; a tree, a waiting horse
        u=t/CUT['B']; on=kf(t,[(.20,0.),(.50,.05),(.62,1.),(.80,.30),(1.1,.8),(2.4,1.)]); lamp(.16,.62,.80+.004*math.sin(t*9),15*on*flick(t)); prop('tree1',-.52,G,.03,.88,tilt=wob(.006,.4)); prop('tree2',1.02,G,.05,.80,tilt=wob(.006,.4,1)); [hrs(-.62-.80*i+.62*t,.02+.006*i,.3*i,'red',False,1.) for i in range(3)]
        camera((.02+.16*u,-1.62+.12*u,.50),(.06+.10*u,0,.515),40)
    elif t<CUT['C']:       # close: feet, bells, painted hide
        a=t-CUT['B']; u=a/2.6; x=-.62+.40*a; lamp(.25,.85,.72,24*flick(t)); ele(x,.02,.1,1.25,am=.20); ele(x-1.35,.05,.45,1.2); man(x+.95,.03,.2,size=1.25); man(x+1.25,.035,.7,size=1.25)
        camera((-.25+.36*u,-1.0,.40+.10*u),(-.18+.40*u,0,.46+.16*u),42)
    elif t<CUT['D']:       # two armies, a fort
        a=t-CUT['C']; u=a/3.4; m=2.3*(1-math.exp(-a/1.9))/(1-math.exp(-2.3/1.9))*.84; st=ease((a-1.9)/.5); lamp(-.05+.12*u,.80,.86,34*flick(t))      # m: they run at each other and hold where they meet
        prop('fort',1.44,G,.09,1.75); prop('tree1',-1.12,G,.08,.92,tilt=wob(.006,.4)); prop('moon',.30,.90,.06,.24,tilt=.12*t); [prop('bird',-.75+.30*i+.12*a+.05*(i%2),1.03+.05*math.sin(i*2.2)-.05*i,.03,.085,tilt=.10*math.sin(t*9+i)) for i in range(3)]
        ele(-.66+.10*a,.025,0.,1.06); ele(-1.52+.10*a,.035,.37,1.02)
        for i in range(3): x=-.24+.255*i+.08*m; puppet('spear_red',x+st*.012*math.sin(t*15+i*2),G,.018+.004*i,False,1.12,walk=t*1.25*(1-.75*st)+i*.29,amp=.30,rock=.045*math.sin(2*math.pi*t*1.25+i*1.8)+.05*st*math.sin(t*15+i*2),bob=.010*abs(math.sin(2*math.pi*(t*1.25+i*.29))))
        for i in range(5): x=1.04+.36*i-.17*m; e=puppet('horse_blue',x,G+.018,.020+.005*i,True,1.0,walk=t*1.7+i*.31,amp=.26,rock=.085*math.sin(2*math.pi*(t*1.7+i*.31))-(.42*st*(.75+.25*math.sin(t*6)) if i==0 else 0),bob=.028*math.sin(2*math.pi*(t*1.7+i*.31)+1.2)+(.05*st if i==0 else 0))
        for i in range(22):      # two volleys of arrows
            q=(a-.35-(i%11)*.035-(1.25 if i>10 else 0))/1.05
            if 0<q<1: X=-.62-.03*(i%4)+(1.62+.10*(i%5))*q; h=.62+.035*(i%6); prop('arrow',X,.66+4*h*q*(1-q)*.62-.12*q,.022+.002*(i%5),.13,tilt=-math.atan2(4*h*.62*(1-2*q)-.12,1.62+.10*(i%5)))
        camera((-.06+.10*u,-2.16-.10*u,.65),(-.06+.10*u,0,.655),41)
    elif t<CUT['E']:       # the name
        a=t-CUT['D']; z=kf(a,[(0,2.75),(.42,1.60),(.55,1.635),(.70,1.60)]); lamp(.05*math.sin(a),.95,.95,kf(a,[(0,42),(.42,46),(.62,90),(1.2,62),(2.4,66)])*flick(t)); prop('name',0,z,.02,2.14,tilt=.010*math.sin(a*5)*math.exp(-a*1.2),hang=True)
        camera((0,-2.72+.12*a,.98),(0,0,1.04),40)
    else:                  # he comes
        a=t-CUT['E']; z=1.60+2.2*ease((a-.05)/.5)
        if z<3.4: prop('name',0,z,.02,2.14,hang=True)
        q=kf(a,[(-.25,0.),(1.0,1.)]); y=.08+.62*q; e=ele(-1.44+1.24*q,y,.0,1.10,am=.24); lamp(.12,.95,.95-.52*q,kf(t,[(CUT['E'],60),(CUT['E']+.45,62),(CUT['RIP'],17),(CUT['RIP']+.12,30),(CUT['END'],30)])*flick(t),r=.007); shake=.012*max(0,a-.35)*(a<1.25)
        if rip>0:
            torn(0.,min(1,rip),sw); sc.render.film_transparent=True
            for o in bpy.data.objects:
                if o.type=='MESH' and o.name.split('.')[0] not in ('half','border','Cube'): o.visible_camera=False
            l=bpy.data.lights.new('day','AREA'); l.energy=6*ease((t-CUT['RIP'])*FPS/19); l.size=1.2; l.color=(1,.72,.42); o=link(bpy.data.objects.new('day',l)); o.location=(0,.8,.9); o.rotation_euler=(-math.pi/2,0,0); o.visible_camera=False      # the daylight swells with the hole (full at picture 373): no flash at the first tear
        camera((shake*math.sin(t*71),-2.43+1.55*ease((t-CUT['RIP']-.10)/1.0),.98+shake*math.sin(t*57)-.06*ease(rip)),(0,.3,1.02-.10*ease(rip)),40)
    if t<CUT['RIP']: pass
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC',k,round(time.time()-T,1),flush=True)
def card(name,k,w,spp,path):
    """a word card, 45 pictures: the panel falls into the light, puppets of the game run past below it"""
    t=k/FPS; n=int(name[4:]); bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); stage(n+t*1.3); d=1 if n%2 else -1; z=kf(t,[(0,2.35),(.20,1.50),(.29,1.53),(.40,1.50)]); G=.28
    lamp(.25*d*(t-.7),.95,.88,kf(t,[(0,40),(.2,50),(.3,92),(.8,64)])*flick(t+n)); prop(name,0,z,.02,1.78,tilt=.012*d*math.sin(t*6)*math.exp(-t*1.5),hang=True); prop('ground',0,G-.150,.012,3.9); u=['horse_red','elephant_red','spear_red','horse_blue'][n-1]; sp=(.75,.20,.42,.75)[n-1]; gap=(.62,.98,.30,.62)[n-1]
    for i in range(9): x=-1.75+gap*i+sp*(t-.4); ph=t*(1.7,.62,1.25,1.7)[n-1]+i*.31; puppet(u,x*d,G+(.018 if 'horse' in u else 0),.03+.004*(i%3),d<0,(.62,.50,.80,.62)[n-1],walk=ph,amp=.26,rock=.06*math.sin(2*math.pi*ph),bob=.012*math.sin(2*math.pi*ph+1.2))
    camera((0,-2.62+.10*t,.90),(0,0,.89),40); sc.render.image_settings.file_format='PNG'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC',name,k,round(time.time()-T,1),flush=True)
def end(k,w,spp,path):
    """the end, 240 pictures: the name again, the whole army marches past below it, then the lamp goes out"""
    t=k/FPS; bpy.ops.wm.read_factory_settings(use_empty=True); import stage as S; S._mats.clear(); sc=setup(w,spp,k); stage(9+t*1.3); G=.27; z=kf(t,[(0,2.40),(.22,1.475),(.31,1.505),(.44,1.475)])
    lamp(.30*math.sin(t*.4-.8),.95,.92,kf(t,[(0,38),(.22,48),(.34,98),(1.2,66),(5.6,60),(6.3,34),(6.6,44),(7.4,0.)])*flick(t)); prop('name',0,z,.02,1.64,tilt=.011*math.sin(t*5)*math.exp(-t*1.1),hang=True); prop('ground',0,G-.150,.012,3.9); prop('tree1',-1.36,G,.08,.62,tilt=.006*math.sin(t*2.5)); prop('tree2',1.40,G,.08,.60,tilt=.006*math.sin(t*2.5+1))
    q=-.95+.27*t      # the head of the column
    for i,(u,x) in enumerate([('spear_red',0.),('spear_red',-.17),('spear_red',-.34),('elephant_red',-.76),('horse_red',-1.30),('horse_red',-1.66),('elephant_red',-2.20),('spear_red',-2.62),('spear_red',-2.79),('horse_red',-3.12)]):
        f={'s':1.0,'e':.55,'h':1.1}[u[0]]; ph=t*f+i*.31; puppet(u,q+x+.55,G+(.012 if u[0]=='h' else 0),.028+.004*(i%4),False,{'s':.66,'e':.475,'h':.58}[u[0]],walk=ph,amp={'s':.28,'e':.17,'h':.20}[u[0]],rock=.030*math.sin(2*math.pi*ph),bob=.008*abs(math.sin(2*math.pi*ph)))
    camera((0,-2.62+.014*t,.92),(0,0,.90),40); sc.render.image_settings.file_format='PNG'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC end',k,round(time.time()-T,1),flush=True)
if __name__=='__main__':
    a,b,w,spp=map(int,sys.argv[1:5]); out=os.path.abspath(sys.argv[5]); st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True)
    for k in range(a,b+1,st):
        p=os.path.join(out,'%04d.png'%k)
        if not os.path.exists(p): (end(k,w,spp,p) if sys.argv[7]=='end' else card(sys.argv[7],k,w,spp,p)) if len(sys.argv)>7 else picture(k,w,spp,p)      # ... 0 44 1920 64 folder 1 card1
