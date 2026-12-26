# python3 S/rudrama_put.py [--check]   run in /home/user/AoeLikex, after `git apply --index S/rudrama.patch`.
# 1. copies the files of S/rudrama-files/files.txt to their places; 2. adds the 18 figures to the WORKING manifest (lock of tools/blender/core.py held; stops on a clash);
# 3. adds the 14 recordings to assets/voice/stories/stories.json and the 14 pages and 43 drawings to assets/story/index.json (nothing else in these two files is changed).
import json, os, sys, fcntl, shutil, filecmp
S = '/tmp/claude-0/s/147468862314/scratchpad/'; O = S + 'rudrama-files/'; CHECK = '--check' in sys.argv
if not os.path.exists('assets/sprites/manifest.json'): sys.exit('run it in the root of the repository')
files = open(O + 'files.txt').read().split(); lost = [f for f in files if not os.path.exists(O + f)]
if lost: sys.exit('missing in rudrama-files: ' + ' '.join(lost))
other = [f for f in files if os.path.exists(f) and not filecmp.cmp(f, O + f, False)]; print(len(files), 'files;', 'there already with other content, will be replaced:', ' '.join(other) or 'none')
f = 'assets/sprites/manifest.json'; new = json.load(open(O + 'mani_entries.json')); k = os.open('assets/sprites', os.O_RDONLY); fcntl.flock(k, fcntl.LOCK_EX); t = open(f).read(); m = json.loads(t)
if json.dumps(m, indent=1, sort_keys=True) != t.rstrip('\n'): sys.exit('the manifest has a layout I do not know: nothing done')
clash = [q for q in new if q.split('/')[1] in m[q.split('/')[0]] and m[q.split('/')[0]][q.split('/')[1]] != new[q]]
if clash: sys.exit('in the manifest already with other content, nothing done: ' + ' '.join(clash))
if CHECK: sys.exit('check only: would copy the files, add %d figures, %d recordings, %d pages' % (len(new), len(json.load(open(O + 'stories_add.json'))), len(json.load(open(O + 'index_add.json'))) - 1))
for q in files: os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(O + q, q)
for q, v in new.items(): m[q.split('/')[0]][q.split('/')[1]] = v
open(f + '.new', 'w').write(json.dumps(m, indent=1, sort_keys=True) + ('\n' if t.endswith('\n') else '')); os.replace(f + '.new', f)
p = 'assets/voice/stories/stories.json'; b = json.load(open(p)); b.update(json.load(open(O + 'stories_add.json'))); json.dump(dict(sorted(b.items())), open(p, 'w'), ensure_ascii=False, indent=1)
p = 'assets/story/index.json'; o = json.load(open(p)); a = json.load(open(O + 'index_add.json')); names = sorted(set(o.pop('_pictures', [])) | set(a.pop('_pictures'))); o.update(a); open(p, 'w').write(json.dumps({**dict(sorted(o.items())), '_pictures': names}) + '\n')
print('done:', len(new), 'figures,', len(a), 'pages,', len(names), 'drawings in the index')
