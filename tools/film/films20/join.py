"""Shots joined with soft dissolves, quickly: the body of every shot and every dissolve is made for itself, three at a time, and then all are set in a row without a new encoding.
    soft(parts, x, out, work): parts = [(input arguments of ffmpeg, first second, seconds, picture filter whose time is the time of the recording)], x = seconds of a dissolve"""
import subprocess, os
from concurrent.futures import ThreadPoolExecutor
COL = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
def ff(*a, **k): return subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], check=True, capture_output=True, **k)
def soft(parts, x, out, work, crf=11, ways=3):
    os.makedirs(work, exist_ok=True); X = round(x * 60); N = [round(p[2] * 60) for p in parts]; last = len(parts) - 1; jobs, names, total = [], [], 0
    def source(p, a): return ['-ss', f'{p[1] + a / 60:.4f}', *p[0]]
    def chain(k, p, a, n): return f"[{k}:v]setpts=PTS-STARTPTS+{p[1] + a / 60:.4f}/TB,fps=60:start_time={p[1] + a / 60:.4f}," + (p[3] + ',' if p[3] else '') + f"tpad=stop_mode=clone:stop=6,trim=end_frame={n},setpts=N/60/TB,settb=1/60,scale=1920:1080,setsar=1,format=yuv420p"
    for k, p in enumerate(parts):
        a, b = X if k else 0, N[k] - (X if k < last else 0); f = f'{work}/s{k:02d}a.mkv'; names.append((f, b - a)); jobs.append((f, b - a, source(p, a), chain(0, p, a, b - a) + '[o]'))
        if k < last:
            q = parts[k + 1]; f = f'{work}/s{k:02d}b.mkv'; names.append((f, X)); i = sum(1 for w in p[0] if w == '-i')
            jobs.append((f, X, source(p, b) + source(q, 0), chain(0, p, b, X) + '[a];' + chain(i, q, 0, X) + f"[b];[a][b]xfade=transition=fade:duration={X / 60:.4f}:offset=0,format=yuv420p[o]"))
    def run(j): ff(*j[2], '-filter_complex', j[3], '-map', '[o]', '-an', '-frames:v', j[1], '-r', 60, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf, *COL, j[0])
    with ThreadPoolExecutor(ways) as e: list(e.map(run, jobs))
    for f, n in names:
        g = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
        assert g == n, f'{f}: {g} pictures, wanted {n}'
        total += n
    l = work + '/list.txt'; open(l, 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f, _ in names)); ff('-f', 'concat', '-safe', 0, '-i', l, '-c', 'copy', out); return total / 60
def final(mid, wav, out, seconds, vf, work, most=9000, size=85e6, preset='medium', more=(), net=None):
    """the last encoding, in two passes, under the size asked for. more: further inputs; net: a filter net from [0:v] (and those inputs) to [o] in place of vf"""
    rate = min(most, int(size * 8 / seconds / 1000) - 200); V = ['-r', 60, '-c:v', 'libx264', '-profile:v', 'high', '-preset', preset, '-b:v', f'{rate}k', '-maxrate', f'{rate * 2}k', '-bufsize', f'{rate * 3}k', '-g', 120, *COL, '-passlogfile', work + '/pass', '-t', seconds]
    net = ['-filter_complex', net or f'[0:v]{vf},format=yuv420p[o]', '-map', '[o]']; ff('-i', mid, *more, *net, '-an', *V, '-pass', 1, '-f', 'null', '-'); ff('-i', mid, *more, '-i', wav, *net, '-map', f'{1 + sum(1 for m in more if m == "-i")}:a', *V, '-pass', 2, '-c:a', 'aac', '-b:a', '192k', '-ar', 48000, '-movflags', '+faststart', out); print(out, os.path.getsize(out) / 1e6, 'MB', rate, 'kbit')
