"""runners.py : the others of scene 6b as running men, spear in the hand (bodies of tools/blender/opening_army.py) -> workm/runners.npz"""
import sys,os; W='C:/Users/Admin/AgeOfIndiaWork/order30/'; os.environ['HERO_TMP']=W+'workm'; sys.path[:0]=[W+'src_45/tools/film/drum',W+'src_45/tools/blender']
import numpy as np, host, opening_army as OA
host.T0=__import__('time').time(); v=2.6
for i in range(7):
    f=OA.Foot(180+i,0,0,v,cell=.016); f.T_=.75; f.how=('slant','shoulder','slant')[i%3]; f.lean=(.02,0); at=[]
    for k in range(18): at.append([np.asarray(a)-[v*k/24,0,0] for a in f.at(k)])
    host.keep('run%d'%i,*host.gather(f.static(),at,.013))
np.savez(W+'workm/runners.npz',**host.OUT)
