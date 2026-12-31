# q.py <repo folder with tools> <out> <jobs file> <parallel>: runs jobs "kind:dir numbers" whose npz is missing
import sys,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
R,O,J,P=sys.argv[1:5];jobs=[l.split() for l in open(J) if l.strip()]
def skip(k):      # the sibling session renders from the end of the list: what stands on its branch is not made twice, unless it is already begun here
    try: names=open(O+'/../skip').read().split()
    except OSError: return False
    return k in names and not any(os.path.exists(f'{O}/{k}_{d}.npz') or os.path.exists(f'{O}/{k}_{d}.npz.lock') for d in range(8))
def run(j):
    if skip(j[0].split(':')[0]): return
    f=f"{O}/{j[0].replace(':','_')}.npz"
    if os.path.exists(f) or os.path.exists(f+'.lock'): return
    open(f+'.lock','w').close()
    t=time.time();r=subprocess.run(['python3','tools/blender/moment_pics.py',O,*j[:2]],cwd=j[2] if len(j)>2 else R,capture_output=True,text=True)
    open(O+'/qlog','a').write(f"{time.strftime('%H:%M:%S')} {j[0]} {time.time()-t:.0f}s {'ok' if os.path.exists(f) else 'FAILED '+(r.stdout+r.stderr)[-400:]}\n")
def busy(): return int(subprocess.run(['pgrep','-fc','^python3 tools/blender/moment_pics.py .*:[0-7]'],capture_output=True,text=True).stdout or 0)
while busy()>0: time.sleep(5)      # jobs of an earlier queue end first
with ThreadPoolExecutor(int(P)) as x: list(x.map(run,jobs))
open(O+'/qlog','a').write('END '+J+'\n')
