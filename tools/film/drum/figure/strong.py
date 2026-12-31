"""A strong old drummer for scene 7: thicker arms, fuller shoulders, neck muscles, broader chest, less narrow waist. The face, the head and the hands stay as they are."""
import numpy as np
import mh
_s=lambda a,b,q: (lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1))
def warp(v,arm=1.23):
    v=v.copy(); B,_=mh.rig(v); sh,el,wr=(np.array(B[k+'.L']['head']) for k in ('upperarm01','lowerarm01','wrist')); X=v.copy(); X[:,0]=np.abs(X[:,0]); side=np.where(v[:,0]>=0,1.,-1.); D=np.zeros_like(v)
    # arms: every point moves away from the bone; nothing at the wrist, a swelling at deltoid, biceps and below the elbow
    L1,L2=np.linalg.norm(el-sh),np.linalg.norm(wr-el); a=(el-sh)/L1; b=(wr-el)/L2; s1=(X-sh)@a; s2=(X-el)@b; low=(s2>0)&(s1>L1*.9); ax=np.where(low[:,None],el+np.outer(np.clip(s2,0,L2),b),sh+np.outer(np.clip(s1,-.03,L1),a)); r=X-ax; dist=np.linalg.norm(r,axis=1); q=np.where(low,1+s2/L2,s1/L1)
    k=np.interp(q,[-.25,-.05,.15,.45,.62,.85,1.0,1.15,1.35,1.7,1.93],[0,.55,1.15,.95,1.15,.8,.7,1.12,1.05,.55,0])*(arm-1); inside=_s(.115,.085,dist)*_s(.115,.165,X[:,0])*(X[:,2]>.55); D+=r*(k*inside)[:,None]
    # trapezius between neck and shoulder, chest and back broader, waist fuller; the arms go outward with the chest
    z=X[:,2]; n=sh[2]; top=np.exp(-((X[:,0]-.088)/.040)**2-((z-(n+.045))/.045)**2-((X[:,1]-.015)/.06)**2); D[:,2]+=.021*top; D[:,1]+=.006*top
    dz=np.interp(z,[.90,.98,1.08,1.17,1.27,1.36,1.42,1.47],[.004,.016,.018,.014,.016,.013,.009,0]); w=_s(.17,.24,X[:,0]); D[:,0]+=(dz*np.clip(X[:,0]/.12,0,1)*(1-w)+.013*w)*(z<1.50)*((z>.85)|(X[:,0]>.24))
    lat=np.exp(-((X[:,0]-.13)/.045)**2-((z-1.24)/.09)**2)*(X[:,1]>.0); D[:,0]+=.007*lat; D[:,1]+=.008*lat
    D[:,0]*=side; return v+D
def on():
    if hasattr(mh,'_shape0'): return
    mh._shape0=mh.shape; mh.shape=lambda **k: warp(mh._shape0(**k))
