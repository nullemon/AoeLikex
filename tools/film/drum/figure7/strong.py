"""A strong old drummer for scene 7: thicker arms, fuller shoulders, neck muscles, broader chest, less narrow waist. The face, the head and the hands stay as they are."""
import os, numpy as np
import mh
_s=lambda a,b,q: (lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1))
ARM=1.30; UPPER=0.; BULK=1.9      # the owner, 1 January 2027: 'very thin, maybe make him a bit bulky'
def warp(v,arm=None):
    arm=arm or ARM
    v=v.copy(); B,_=mh.rig(v); sh,el,wr=(np.array(B[k+'.L']['head']) for k in ('upperarm01','lowerarm01','wrist')); X=v.copy(); X[:,0]=np.abs(X[:,0]); side=np.where(v[:,0]>=0,1.,-1.); D=np.zeros_like(v)
    # arms: every point moves away from the bone; nothing at the wrist, a swelling at deltoid, biceps and below the elbow
    L1,L2=np.linalg.norm(el-sh),np.linalg.norm(wr-el); a=(el-sh)/L1; b=(wr-el)/L2; s1=(X-sh)@a; s2=(X-el)@b; low=(s2>0)&(s1>L1*.9); ax=np.where(low[:,None],el+np.outer(np.clip(s2,0,L2),b),sh+np.outer(np.clip(s1,-.03,L1),a)); r=X-ax; dist=np.linalg.norm(r,axis=1); q=np.where(low,1+s2/L2,s1/L1)
    th=np.arctan2(r@np.array([0,-1.,0]),r@np.array([1.,0,0])); fb=np.abs(np.sin(th))      # 1 in front (biceps) and behind (triceps), 0 on the two sides: a furrow between them
    k=np.interp(q,[-.25,-.05,.13,.36,.60,.82,.95,1.04,1.17,1.34,1.55,1.75],[0,.60,1.25,.62,1.10,.40,.12,.30,.95,.72,.22,0])*(arm-1)*np.where(low,np.interp(q,[1.0,1.14],[0,1]),UPPER); k=k*np.where(low,1.,1+.55*(fb-.62)*np.interp(q,[.15,.4,.6,.85],[0,1,1,0]))      # shoulder cap, biceps, slim elbow, widest just below it, bony wrist
    D+=np.where(np.abs(q-1.0)[:,None]<.10,1,0)*np.array([0,1.,0])*(.009*np.exp(-((q-1.0)/.035)**2)*np.exp(-((r[:,0])/.016)**2)*(r[:,1]>.012))[:,None]*(X[:,0]>.15)[:,None]      # the point of the elbow
    inside=_s(.115,.085,dist)*_s(.115,.165,X[:,0])*(X[:,2]>.55); k=np.where(low,(1+k*.8)*(1+(FORE-1)*np.interp(q,[1.02,1.2,1.6,1.85,2.],[0,1,1,.5,0]))-1,k); D+=r*(k*inside)[:,None]
    if SINEW: D+=(r/np.maximum(dist,1e-4)[:,None])*(.0021*SINEW*np.cos(th*7+q*1.5)*np.interp(q,[1.25,1.5,1.85,1.97],[0,.8,1,0])*low*inside)[:,None]
    # trapezius between neck and shoulder, chest and back broader, waist fuller; the arms go outward with the chest
    z=X[:,2]; n=sh[2]; top=np.exp(-((X[:,0]-.088)/.040)**2-((z-(n+.045))/.045)**2-((X[:,1]-.015)/.06)**2); D[:,2]+=.021*1.35*top; D[:,1]+=.006*1.6*top
    dz=np.interp(z,[.90,.98,1.08,1.17,1.27,1.36,1.42,1.47],[.012,.042,.0455,.0380,.0285,.0195,.011,0])*BULK*.92; w=_s(.17,.24,X[:,0]); D[:,0]+=(dz*np.clip(X[:,0]/.12,0,1)*(1-w)+.013*1.7*w)*(z<1.50)*((z>.85)|(X[:,0]>.24))
    lat=np.exp(-((X[:,0]-.13)/.045)**2-((z-1.24)/.09)**2)*(X[:,1]>.0); D[:,0]+=.007*1.8*lat; D[:,1]+=.008*1.8*lat
    ax=np.clip(X[:,0]/.15,0,1); mid=(1-ax**2); D[:,1]-=.070*np.exp(-((z-1.055)/.105)**2)*mid*(X[:,1]<.02)+.017*np.exp(-((X[:,0]-.075)/.055)**2-((z-1.30)/.06)**2)*(X[:,1]<.0)      # a full belly, a deep chest
    D[:,1]+=.026*np.exp(-((z-1.26)/.17)**2)*mid*(X[:,1]>.03); nk=np.exp(-((z-1.505)/.040)**2)*(X[:,0]<.10); D[:,0]+=X[:,0]*.20*nk; D[:,1]+=(X[:,1]-.01)*.14*nk      # a wrestler's neck
    if FLESH: b=np.exp(-((z-1.06)/.10)**2)*mid*(X[:,1]<.03)*(X[:,0]<.20); p=np.exp(-((X[:,0]-.085)/.06)**2-((z-1.295)/.055)**2)*(X[:,1]<.0); D[:,2]+=FLESH*(.017*b+.011*p); D[:,1]+=FLESH*.007*b
    D[:,0]*=side; return v+D
FORE=1.; SINEW=0.      # version B: thicker forearms, sinews that stand out at the blow
FLESH=0.      # belly and chest after a blow (swing.flesh)
def on():
    if hasattr(mh,'_shape0'): return
    import body, bpy
    mh._shape0=mh.shape; mh.shape=lambda **k: warp(mh._shape0(**k)); body._bind0=body.bind
    def bind(o,arm,W,index=None):
        """the raised shoulder: muscle glides under the skin, no folds and no sack; only round the shoulder joint and the armpit"""
        body._bind0(o,arm,W,index)
        if index is not None: return
        n=len(o.data.vertices); q=np.empty(n*3); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); vg=o.vertex_groups.new(name='shoulder_soft'); b=arm.data.bones
        for S in 'LR':
            c=np.array(b['upperarm01.'+S].head_local); d=np.linalg.norm((q-c-[0,0,-.03])*[1.,1.,.8],axis=1); w=1-_s(.095,.185,d); [vg.add([int(i)],float(w[i]),'REPLACE') for i in np.nonzero(w>.01)[0]]
        m=o.modifiers.new('soft','CORRECTIVE_SMOOTH'); m.factor=.8; m.iterations=int(os.environ.get('SOFT',26)); m.smooth_type='LENGTH_WEIGHTED'; m.vertex_group='shoulder_soft'; m.rest_source='ORCO'; m.use_pin_boundary=False
    body.bind=bind
