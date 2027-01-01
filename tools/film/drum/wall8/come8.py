"""the two soldiers who follow him: which stones touch them? python come8.py stones dx dy"""
import sys
fn,dx0,dy0=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); sys.argv=['hits8.py',fn]; src=open('hits8.py',encoding='utf8').read(); exec(src[:src.index("for w in ('w1'")])
OD=set(json.load(open('odd8n.json')))
for w in ('a2','a4'):
    a=watch.MEN[w]['act']; x,y,phi=a['place'][:3]; x+=-a['v']*57/24+dx0; y+=.48+dy0; P=np.array(move((x,y,.012))@rot('z',phi+90)); D=np.load(tmp+w+'.npz'); f0=int(D['f'][0]); B=D['body'][:,::20].astype(float); who={}
    for f in range(53,108):
        if f-f0>=len(B): break
        X=B[f-f0]@P[:3,:3].T+P[:3,3]; k,d=gap(f,X,np.full(len(X),.015))
        for i,q in zip(k[d<0],d[d<0]):
            if T[f,i,2]>.25 and big[i]>.05 and i not in OD: who.setdefault(int(i),[]).append(f+12)
    print(w,'ends at',X.mean(0).round(2),{i:(v[0],v[-1],'%.2f'%(2*big[i]),'big' if i<nf else 'core' if i<nf+nc else 'spl') for i,v in who.items()})
