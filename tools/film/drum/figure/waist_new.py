"""python waist_new.py out.npz : the sash measured on the strong man while his arms are up (else his hand is measured with it)"""
import sys,os; _h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[_h,os.path.join(_h,'..','..','men','scripts')]
import copy, numpy as np, common, men, scene1, strong, day, drummer, swing
out=os.path.abspath(sys.argv[1]); common.reset(); strong.on(); day.flanks(); C=copy.deepcopy(men.MEN['drummer']); day.beard(C); C['hair']={k:{**v,'n':20} if isinstance(v,dict) and 'n' in v else v for k,v in C['hair'].items()}; t=32/24; p=swing.stance(t); C['waist']=out
if os.path.exists(out): raise SystemExit('exists')
drummer.build(C,p); z=dict(np.load(out)); s=np.array(p['sway']); print('sway',s,'h',z['h'].shape,z['h'].min(0),z['h'].max(0),'zw',z['zw']); np.savez(out,h=z['h']-s[:2],zw=float(z['zw'])-s[2])
