import sys,os,time,subprocess,json
R='/home/user/AoeLikex';S='/tmp/claude-0/s/113269537402/scratchpad';J=sys.argv[1];T=sys.argv[2];LOG=sys.argv[3];K=list(dict.fromkeys(l.split(':')[0] for l in open(J)));L=open(LOG,'a')
_u=json.load(open(R+'/assets/sprites/manifest.json'))['units'];TF={l.split(':')[0] for l in open(J) if len(l.split())>2};SIB='claude/modest-sagan-l4ucci';last=0
done={k for k in K if 'wind' in _u[k]['anims']}
def new(k): return k in done
bad=set()
def git(*a): return subprocess.run(['git',*a],cwd=R,capture_output=True,text=True)
def save(k):
    u=json.load(open(R+'/assets/sprites/manifest.json'))['units'][k];f=['assets/sprites/'+x for x in u.get('files',[u['file']])]+['assets/sprites/manifest.json'];git('add','--',*f)
    m=f"Heroes: three moments for the unit {k}; old pictures unchanged\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_012xNpLbLnttoUZWHLiz4Hpc"
    a=git('commit','-qm',m,'--',*f);b=git('push','-q','origin','HEAD:claude/vigilant-bell-0fwbxz');L.write(f"  commit {a.returncode} push {b.returncode} {(a.stderr+b.stderr)[-200:]}\n");L.flush()
for k in sys.argv[4:]: save(k)
def theirs():
    global last
    if time.time()-last<240: return
    last=time.time()
    if git('fetch','-q','origin',f'+refs/heads/{SIB}:refs/remotes/origin/{SIB}').returncode: return
    try: v=json.loads(git('show',f'origin/{SIB}:assets/sprites/manifest.json').stdout)['units']
    except ValueError: return
    x=[k for k in K if k not in done and 'wind' in v[k]['anims']];open(S+'/E/skip','w').write(' '.join(x))
while True:
    theirs()
    left=[k for k in K if not new(k) and k not in bad]
    if not left or os.path.exists(S+'/E/stop'): break
    for k in left:
        f=[f'{S}/E/r/{k}_{d}.npz' for d in range(8)]
        if not all(map(os.path.exists,f)) or time.time()-max(map(os.path.getmtime,f))<5: continue
        while os.path.exists(S+'/E/hold'): time.sleep(2)
        r=subprocess.run(['python3','tools/blender/moment_pics.py',S+'/E/r','pack',k],cwd=S+'/tf' if k in TF else T,capture_output=True,text=True);o=r.stdout.splitlines()
        w=[q.split()[1] for q in o if q.startswith('without')];p=[q for q in o if 'points' in q]
        c=subprocess.run(['python3',S+'/same.py',k],capture_output=True,text=True).stdout.splitlines()[-1:]
        L.write(f"{time.strftime('%H:%M')} {p} without {w} {c} {r.stderr[-300:] if not p else ''}\n");L.flush()
        if p and c and 'changed old pictures 0' in c[0]: save(k)
        done.add(k) if p else bad.add(k)
    time.sleep(15)
L.write('END\n')
