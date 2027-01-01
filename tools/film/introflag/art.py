import sys,os; sys.argv=['x']
from geo import *; import numpy as np; from PIL import Image; import bake as B
import inspect; src=inspect.getsource(F.sun_flag); a0='for px, py, a, bb in ((L_ * .70'; assert src.count(a0)==1; src=src.replace(a0,'for px, py, a, bb in () and ((L_ * .70'); exec(src,F.__dict__)
F.sun_flag(os.path.abspath('redflag.png'),(B.LONG,B.HIGH),1100,5)
a=np.array(Image.open('redflag_a.png')); h,w=a.shape; a[:,:int(w*.955)]=255; Image.fromarray(a).save('redflag_a.png')
im=np.array(Image.open('redflag.png')).astype(float); rgb=im[...,:3]; g=np.clip((rgb[...,1]-.42*rgb[...,0]-8)/40,0,1)[...,None]
red=rgb*[.80,.52,.50]; gold=np.minimum(rgb*[1.12,1.02,.62],255); im[...,:3]=red*(1-g)+gold*g; Image.fromarray(im.astype('uint8'),'RGBA').save('redflag.png')
