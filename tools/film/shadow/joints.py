"""Fourth step: cuts the legs loose and gives them a riveted top, as the leather workers do.   python joints.py <folder> elephant_red horse_blue ..
-> <name>_body.png, <name>_<leg>.png and joints.json (turning points in picture points)"""
import sys,os,json,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
O=sys.argv[1]
K={'elephant':(2,60,3000,840,30,dict(ha=([(395,1470),(388,1300),(470,1130),(600,1178),(560,1260),(545,1470)],(535,1118),70),hb=([(603,1180),(640,1140),(716,1128),(724,1270),(805,1400),(640,1455),(598,1300)],(668,1105),52),ff=([(830,1200),(1000,1200),(1000,1285),(950,1290),(960,1365),(985,1375),(950,1465),(830,1420)],(1010,1150),50),fn=([(985,1165),(1097,1150),(1135,1465),(965,1465),(985,1370),(950,1370),(950,1290),(1000,1285),(1000,1230)],(1042,1125),58))),
 'horse':(2,60,2000,840,30,dict(h=([(640,655),(662,690),(545,750),(535,970),(385,970),(420,740),(438,690),(446,655)],(545,628),66),f=([(785,655),(890,640),(985,740),(985,915),(840,915),(880,765)],(850,640),40))),
 'spear':(3,120,2700,1260,30,dict(h=([(312,640),(378,640),(388,700),(352,790),(328,880),(235,880)],(348,628),26),f=([(380,640),(440,625),(470,700),(505,880),(394,880),(400,700)],(405,618),26)))}
J=json.load(open(O+'/joints.json')) if os.path.exists(O+'/joints.json') else {}
for name in sys.argv[2:]:
    k,off,H,ppu,_,P=K[name.split('_')[0]]; im=np.array(Image.open(f'{O}/{name}.png').convert('RGBA')).astype('f4'); h,w=im.shape[:2]; t=lambda q:(q[0]*k,q[1]*k+off); rest=np.ones((h,w),bool); J[name]=dict(ppu=ppu,size=[w,h],legs={}); solid=nd.binary_fill_holes(im[...,3]>90); yy,xx=np.mgrid[:h,:w]; lw=max(3,int(4*k**.7))
    def whole(m): l,n=nd.label(m,np.ones((3,3))); z=np.bincount(l.ravel()); z[0]=0; return z[l]>.02*z.max()      # no loose scraps
    def ink(a,m):      # a black line along every edge of the piece
        e=m&~nd.binary_erosion(m,iterations=lw); f=nd.gaussian_filter(e.astype(float),.9)[...,None]; a[...,:3]=a[...,:3]*(1-f)+np.array([16,11,9])*f; a[...,3]=np.where(e,255,a[...,3]); a[...,3]*=nd.gaussian_filter(m.astype(float),.7); return a
    for leg,(poly,piv,r) in P.items():
        q=Image.new('L',(w,h)); ImageDraw.Draw(q).polygon([t(p) for p in poly],fill=1); m=(np.array(q)>0)&rest&solid; rest&=~(np.array(q)>0); px,py=t(piv); r*=k; hide=np.median(im[m&(im[...,3]>200)&(im[...,:3].sum(-1)>150)][:,:3],0); top=np.hypot(xx-px,yy-py)<r
        ys,xs=np.where(m); y0=ys.min(); near=ys<y0+(ys.max()-y0)*.16; a0,a1=xs[near].min(),xs[near].max(); Q=Image.new('L',(w,h)); cy=y0+(ys.max()-y0)*.10; ImageDraw.Draw(Q).polygon([(a0+lw,cy),(px-r*.96,py),(px+r*.96,py),(a1-lw,cy)],fill=1); join=(top|(np.array(Q)>0))&~m; b=im.copy(); b[join]=(*hide,255); mm=m|join; mm=nd.binary_opening(mm,iterations=2); rr=int(13*k); D=nd.distance_transform_edt(mm); rnd=nd.distance_transform_edt(D<rr)<rr+.5; mm&=rnd|(yy>y0+(ys.max()-y0)*.24); mm=whole(mm); b[~mm,3]=0; b=ink(b,mm)
        for a in np.arange(10)*np.pi/5: b[np.hypot(xx-px-r*.62*np.cos(a),yy-py-r*.62*np.sin(a))<3.2*k**.6,3]=0
        ys,xs=np.where(mm); x0,x1,y0,y1=xs.min()-3,xs.max()+4,ys.min()-3,min(h,ys.max()+4); Image.fromarray(b[y0:y1,x0:x1].clip(0,255).astype('u1'),'RGBA').save(f'{O}/{name}_{leg}.png'); J[name]['legs'][leg]=dict(piv=[px,py],box=[int(x0),int(y0),int(x1),int(y1)])
    m=nd.binary_opening(solid&rest,iterations=2)|(solid&rest&(yy<min(t(p)[1] for P_ in P.values() for p in P_[0])-20)); m=whole(m); b=im.copy(); b[~m,3]=0; cut=m&nd.binary_dilation(~rest,iterations=lw); b[cut]=(16,11,9,255)
    for leg,(poly,piv,r) in P.items(): px,py=t(piv); d=np.hypot(xx-px,yy-py); q=m&(d<8*k**.6); b[q]=(16,11,9,255); b[m&(d<3.4*k**.6),3]=0
    Image.fromarray(b.clip(0,255).astype('u1'),'RGBA').save(f'{O}/{name}_body.png'); print(name,list(P))
json.dump(J,open(O+'/joints.json','w'))
