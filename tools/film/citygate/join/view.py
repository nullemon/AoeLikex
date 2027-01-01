"""The way from scene light to picture colour and back, as the gate was drawn: AgX - High Contrast, exposure and white balance of each picture."""
import numpy as np,os,math,json
S='/tmp/claude-0/s/687238595250/scratchpad/'; CFG=S+'v/lib/python3.13/site-packages/bpy/5.3/datafiles/colormanagement/config.ocio'
ease=lambda t,a,b: (lambda q: q*q*q*(q*(6*q-15)+10))(min(1,max(0,(t-a)/(b-a))))
def expo(t): return .05-.75*(1-ease(t,1.2,2.9))+.50*ease(t,1.9,4.2)*(1-ease(t,4.2,6.2))+.05*ease(t,4.4,6.)+.05*ease(t,6.3,7.)
def warm(t): return 8000-2100*(1-ease(t,1.2,2.9))-500*ease(t,4.4,6.)+600*ease(t,6.3,7.)
def measure():
    """the white balance as a matrix, for every picture, asked of Blender"""
    import bpy
    s=bpy.context.scene; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.use_white_balance=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'; im=bpy.data.images.new('q',4,1,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; b=.35; C=np.array([(b,b,b),(b+.2,b,b),(b,b+.2,b),(b,b,b+.2)],np.float32); im.pixels.foreach_set(np.c_[C,np.ones(4,np.float32)].ravel()); import cv2; R={}
    for k in range(204): s.view_settings.white_balance_temperature=warm(k/24); im.save_render(S+'w/q.png',scene=s); x=cv2.imread(S+'w/q.png',-1)[0,:,::-1].astype(float)/65535; M=np.array([(x[i+1]-x[0])/.2 for i in range(3)]).T; R[k]=M.tolist(); 
    json.dump(R,open(S+'w/wb.json','w')); print(np.round(M,3),'offset',x[0]-M@C[0])
_c={}
def procs():
    import PyOpenColorIO as o
    if not _c:
        c=o.Config.CreateFromFile(CFG); d='sRGB'; v='AgX'; L='AgX - High Contrast'; g=o.GroupTransform()
        for inv in (0,1):
            t=o.DisplayViewTransform(src='Linear Rec.709',display=d,view=v) ; lv=o.LegacyViewingPipeline(); lv.setDisplayViewTransform(t); lv.setLooksOverrideEnabled(True); lv.setLooksOverride(L); p=lv.getProcessor(c); _c[inv]=p.getOptimizedCPUProcessor(o.OPTIMIZATION_LOSSLESS)
            break
    return _c
def fwd(lin,k,WB):
    """linear light -> 0..1"""
    if not lin.size: return lin
    x=(lin.reshape(-1,3)@np.array(WB[k]).T*2**expo(k/24)).astype(np.float32).copy(order='C'); procs()[0].applyRGB(x); return x.reshape(lin.shape)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='measure': measure()
    else:          # against Blender
        import bpy,cv2
        WB={int(a):b for a,b in json.load(open(S+'w/wb.json')).items()}; g=np.random.RandomState(1); X=np.exp(g.uniform(-5,1.2,(64,64,3))).astype(np.float32); s=bpy.context.scene; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - High Contrast'; s.view_settings.use_white_balance=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'; s.render.image_settings.color_mode='RGB'; im=bpy.data.images.new('q',64,64,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(np.concatenate([X[::-1],np.ones((64,64,1),np.float32)],-1).astype(np.float32).ravel())
        for k in (60,108,180): s.view_settings.white_balance_temperature=warm(k/24); s.view_settings.exposure=expo(k/24); im.save_render(S+'w/q.png',scene=s); y=cv2.imread(S+'w/q.png',-1)[...,::-1].astype(float)/65535; d=abs(fwd(X,k,WB)-y); print(k,'largest difference from Blender (of 255)',d.max()*255,d.mean()*255)
