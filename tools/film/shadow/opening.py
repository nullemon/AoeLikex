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
    prop('ground',0,G-.045,.012,3.9)
    if t<CUT['B']:         # the lamp is lit; a tree, a waiting horse
        u=t/CUT['B']; on=kf(t,[(.50,0.),(.62,1.),(.78,.35),(1.1,.8),(2.4,1.)]); lamp(.16,.62,.80+.004*math.sin(t*9),15*on*flick(t)); prop('tree1',-.52,G,.03,.88,tilt=wob(.006,.4)); prop('tree2',1.02,G,.05,.80,tilt=wob(.006,.4,1)); puppet('horse_red',.20,G,.02,False,1.,walk=0,amp=.0,rock=wob(.010,.6))
        camera((.02+.16*u,-1.62+.12*u,.60),(.06+.10*u,0,.62),40)
    elif t<CUT['C']:       # close: feet, bells, painted hide
        a=t-CUT['B']; u=a/2.6; x=-.62+.40*a; lamp(.25,.85,.72,24*flick(t)); ele(x,.02,.1,1.25,am=.20); ele(x-1.35,.05,.45,1.2); man(x+.95,.03,.2,size=1.25); man(x+1.25,.035,.7,size=1.25)
        camera((-.25+.36*u,-1.0,.40+.10*u),(-.18+.40*u,0,.46+.16*u),42)
    elif t<CUT['D']:       # two armies, a fort
        a=t-CUT['C']; u=a/3.4; lamp(kf(a,[(0,-.35),(3.4,.05)]),.80,.80+.06*u,34*flick(t)); prop('fort',1.30,G,.09,1.75); prop('tree1',-1.36,G,.07,.80,tilt=wob(.005,.4))
        ele(-.98+.16*a,.025,0.,.98); ele(-1.80+.16*a,.035,.37,.95)
        for i in range(4): man(-.52+.185*i+.17*a-(i%2)*.02,.020+.004*i,i*.29,size=1.02)
        for i in range(5): hrs(1.80+.42*i-.33*a,.022+.005*i,i*.31,size=.92)
        camera((-.10+.10*u,-2.72+.34*u,.70),(-.10+.10*u,0,.72+.03*u),41)
    elif t<CUT['E']:       # the name
        a=t-CUT['D']; z=kf(a,[(0,2.75),(.42,1.60),(.55,1.635),(.70,1.60)]); lamp(.05*math.sin(a),.95,.95,kf(a,[(0,42),(.42,46),(.62,90),(1.2,62),(2.4,66)])*flick(t)); prop('name',0,z,.02,2.14,tilt=.010*math.sin(a*5)*math.exp(-a*1.2),hang=True)
        camera((0,-2.72+.12*a,.98),(0,0,1.04),40)
    else:                  # he comes
        a=t-CUT['E']; z=1.60+2.2*ease((a-.30)/.6)
        if z<3.4: prop('name',0,z,.02,2.14,hang=True)
        q=kf(a,[(0,0.),(1.0,1.)]); y=.08+.56*q; e=ele(-1.25+1.05*q,y,.0,1.10,am=.24); lamp(.12,.95,.95-.57*q,kf(t,[(CUT['E'],60),(CUT['E']+.45,62),(CUT['RIP'],24),(CUT['RIP']+.12,50),(CUT['END'],40)])*flick(t)); shake=.012*max(0,a-.35)*(a<1.25)
        if rip>0:
            torn(0.,min(1,rip),sw); sc.render.film_transparent=True
            for o in bpy.data.objects:
                if o.type=='MESH' and o.name.split('.')[0] not in ('half','border','Cube'): o.visible_camera=False
            l=bpy.data.lights.new('day','AREA'); l.energy=9; l.size=1.2; l.color=(1,.72,.42); o=link(bpy.data.objects.new('day',l)); o.location=(0,.8,.9); o.rotation_euler=(-math.pi/2,0,0); o.visible_camera=False
        camera((shake*math.sin(t*71),-2.43+1.55*ease((t-CUT['RIP']-.10)/1.0),.98+shake*math.sin(t*57)-.06*ease(rip)),(0,.3,1.02-.10*ease(rip)),40)
    if t<CUT['RIP']: pass
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=path; T=time.time(); bpy.ops.render.render(write_still=True); print('PIC',k,round(time.time()-T,1),flush=True)
if __name__=='__main__':
    a,b,w,spp=map(int,sys.argv[1:5]); out=os.path.abspath(sys.argv[5]); st=int(sys.argv[6]) if len(sys.argv)>6 else 1; os.makedirs(out,exist_ok=True)
    for k in range(a,b+1,st):
        p=os.path.join(out,'%04d.png'%k)
        if not os.path.exists(p): picture(k,w,spp,p)
