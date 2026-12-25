#!/usr/bin/env python3
"""Give every file the game loads a version mark. To be run before each release (each push):   python3 tools/stamp.py
A mark is made from what is in the files, so it changes when they change and only then: whoever has the old game gets the whole new one, and
nothing that stayed the same is sent again. Written are: the marks of the folders in assets/, and of each file in assets/sprites/ (window.MARK in index.html, used by js/fresh.js),
the pictures and fonts named in css/ and index.html, the style sheets, and one line in index.html that gives each script its own mark.
Running it twice changes nothing.   python3 tools/stamp.py --check   only says whether it has to be run."""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
changed = []


def mark(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p)
    return h.hexdigest()[:8]


def files(top, ends=''):
    for at, dirs, names in os.walk(os.path.join(HERE, top)):
        dirs.sort()
        for n in sorted(names):
            if n.endswith(ends) and not n.startswith('.'):
                yield os.path.relpath(os.path.join(at, n), HERE).replace(os.sep, '/')


def read(f):
    with open(os.path.join(HERE, f), 'rb') as q:
        return q.read()


def write(f, was, now):
    if was == now:
        return
    changed.append(f)
    if not CHECK:
        with open(os.path.join(HERE, f), 'wb') as q:
            q.write(now.encode())


folders = {d: mark(*[x for f in files('assets/' + d) for x in (f.encode(), read(f))]) for d in sorted(os.listdir(os.path.join(HERE, 'assets'))) if os.path.isdir(os.path.join(HERE, 'assets', d))}


def stamp(text):  # assets/<folder>/<file> with an ending, with or without an old mark
    return re.sub(r'(assets/(\w+)/[\w./-]+\.\w+)(\?v=\w+)?(?=["\')\s,])', lambda m: m.group(1) + ('?v=' + folders[m.group(2)] if m.group(2) in folders else ''), text)


css = {}
for f in files('css', '.css'):
    was = read(f).decode()
    css[f] = stamp(was)
    write(f, was, css[f])
single = {f.split('/', 2)[2]: mark(read(f))[:6] for f in files('assets/sprites')}  # the great folder that nearly every release touches
folders['css'] = mark(*[css[f].encode() for f in css])
scripts = {'./' + f: './' + f + '?v=' + mark(read(f)) for f in files('js', '.js')}
was = page = read('index.html').decode()
page = stamp(page)
page = re.sub(r'(css/[\w-]+\.css)(\?v=\w+)?(?=")', lambda m: m.group(1) + '?v=' + mark(css[m.group(1)].encode()), page)
page, a = re.subn(r'window\.MARK = \{.*?\};', lambda m: 'window.MARK = ' + json.dumps({**folders, 'sprites': single}, separators=(',', ':')) + ';', page)
page, b = re.subn(r'(<script type="importmap">).*?(</script>)', lambda m: m.group(1) + json.dumps({'imports': scripts}, separators=(',', ':')) + m.group(2), page)
if a != 1 or b != 1:
    sys.exit('index.html has lost the line for the marks (window.MARK, importmap)')
write('index.html', was, page)
print(('to be stamped: ' if CHECK else 'stamped: ') + ', '.join(changed) if changed else 'every file has its mark')
sys.exit(1 if CHECK and changed else 0)
