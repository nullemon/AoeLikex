# gate picture 63: for one picture the grazing sun lit the whole right door leaf; it is brought back to the dark of its neighbours
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
a=np.asarray(Image.open('k63.png').convert('RGB')).astype(float)
e=[(332,0),(338,45),(362,85),(374,130),(380,180),(380,250),(372,310),(355,370),(333,425),(305,480),(270,530),(228,575),(180,610),(150,628),(185,648),(250,682),(620,682),(620,0)]
m=Image.new('L',(1920,1080),0); ImageDraw.Draw(m).polygon([(x+1300,y) for x,y in e],fill=255)
m=gaussian_filter(np.asarray(m).astype(float)/255,2.5)[...,None]
y=np.arange(1080)[:,None,None]; x=np.arange(1920)[None,:,None]
k=np.clip((y-120)/170,0,1); k=np.maximum(k,np.clip((1740-x)/60,0,1))
t=np.array([.62,.55,.5])*(1-k)+np.array([.27,.155,.11])*k
b=a*(1-m)+(a*t+np.array([5.,2.,1.]))*m
Image.fromarray(np.clip(b,0,255).astype(np.uint8)).save('k63n.png')
