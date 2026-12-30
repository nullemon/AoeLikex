# Windows has no fcntl: the same as core.manifest with a lock file. packwin.py <script> <outdir> <what>
import sys, os, json, time, runpy
script = sys.argv[1]; sys.argv = sys.argv[1:]; sys.path.insert(0, os.path.dirname(script)); import core
def manifest(edit):
    p = os.path.join(core.SPR, 'manifest.json'); L = p + '.lock'
    for _ in range(600):
        try: k = os.open(L, os.O_CREAT | os.O_EXCL); break
        except (FileExistsError, PermissionError): time.sleep(.1)
    else: raise SystemExit('manifest is locked')
    try:
        m = json.load(open(p, encoding='utf8')); edit(m); t = '%s.%d' % (p, os.getpid()); json.dump(m, open(t, 'w', encoding='utf8', newline='\n'), indent=1, sort_keys=True); os.replace(t, p)
    finally: os.close(k); os.remove(L)
core.manifest = manifest; runpy.run_path(script, run_name='__main__')
