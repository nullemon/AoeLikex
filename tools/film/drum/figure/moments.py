"""Several moments of one picture become one picture with a smooth blur: between two moments more are made by following the movement (ffmpeg), then all are added as light.
python moments.py folder_of_moments out.png"""
import os,sys,glob,shutil,subprocess,tempfile,numpy as np
from PIL import Image
def join(md,out,step=4.):
    f=sorted(glob.glob(os.path.join(md,'[0-9][0-9][0-9].png'))); n=len(f); k=8; T=tempfile.mkdtemp()
    try:
        # the first and the last are doubled: ffmpeg needs neighbours on both sides
        for i,p in enumerate([f[0],f[0]]+f+[f[-1],f[-1]]): shutil.copy(p,os.path.join(T,'a%03d.png'%i))
        subprocess.run(['ffmpeg','-y','-v','error','-framerate','10','-i',os.path.join(T,'a%03d.png'),'-vf','minterpolate=fps=%d:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:search_param=48:scd=none'%(10*k),'-pix_fmt','rgb24','-threads','4',os.path.join(T,'b%04d.png')],check=True)
        g=sorted(glob.glob(os.path.join(T,'b*.png'))); g=g[2*k:2*k+(n-1)*k+1]; S=0
        for p in g: S=S+(np.asarray(Image.open(p).convert('RGB'),float)/255)**2.2/len(g)
        Image.fromarray((np.clip(S,0,1)**(1/2.2)*255+.5).astype('u1')).save(out+'.part.png'); os.replace(out+'.part.png',out)
    finally: shutil.rmtree(T,ignore_errors=True)
if __name__=='__main__': join(sys.argv[1],sys.argv[2])
