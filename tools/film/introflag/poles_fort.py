import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender')); sys.dont_write_bytecode=True; os.environ['CAST']=os.environ['WORK']+'/hcast'; sys.argv=['x','draw',os.environ['WORK']+'/w','0']
import numpy as np, opening_fort as FO, opening_army as OA, opening_land as LA
K=FO.unpack('fort'); (sd,x,y,t0,what),i=FO.RIDERS[3],3
r=OA.Rider(sd,x,y,*((lambda T:(T,5.95*T))(.52*(1+.022*((i*5)%4)))),t0=-t0,cache=os.environ['CAST'],n=144,wind=FO.OC.Wind((-2.2,-2.2,-.4),.4,63),flag=LA.FLAGS[1][0]-.5,lance=False,kept=K['hair3'].astype(float))
A=np.array([r.places(k)[2]['spear'] for k in range(-60,150)]); np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pfort.npz'),m=A,p=r.pole); print(r.pole,(A[1:,:3,3]-A[:-1,:3,3]).mean(0)*24)
