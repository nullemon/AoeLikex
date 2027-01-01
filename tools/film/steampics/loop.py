#!/usr/bin/env python3
# python3 loop.py <folder of pictures> <scene> [wide] : the pictures of shoot.cjs --loop become one without a seam (the seconds of `fold` melt into the beginning),
# 616 points wide, as GIF (under 5 MB), WebM and MP4 in docs/steam/moving, and a sheet of all pictures beside the folder, to look through.
import sys, os, re, glob, subprocess, json, numpy as np; from PIL import Image
folder, name = sys.argv[1:3]; WIDE = len(sys.argv) > 3 and sys.argv[3] == 'wide'; W0, H = (1170, 658) if WIDE else (616, 346); here = os.path.dirname(os.path.abspath(__file__))
t = open(f'{here}/{name}.js').read(); g = lambda k: float(re.search(rf'\b{k}: ([\d.]+)', t).group(1)); fps, L, F = g('fps'), round(g('loop') * g('fps')), round(g('fold') * g('fps'))
def load(f):
    p = Image.open(f).convert('RGB'); w, h = p.size; h2 = round(w * H / W0); y = (h - h2) // 2; return np.asarray(p.crop((0, y, w, y + h2)).resize((W0, H), Image.LANCZOS), np.float32)
P = [load(f) for f in sorted(glob.glob(folder + '/*.png'))]; assert len(P) >= L + F, (len(P), L, F)
ease = lambda u: u * u * (3 - 2 * u); Q = [P[k] * ease((k + 1) / (F + 1)) + P[k + L] * (1 - ease((k + 1) / (F + 1))) if k < F else P[k] for k in range(L)]; Q = [np.clip(q + 0.5, 0, 255).astype(np.uint8) for q in Q]; Q = Q[F:] + Q[:F] # it opens with a clean picture, the melting comes at the end
out = os.path.normpath(f'{here}/../../../docs/steam/moving' + ('/sharp' if WIDE else '')); os.makedirs(out, exist_ok=True); name = {'m_charge': '1_elephants_charge', 'm_wall': '2_wall_breaks', 'm_rain': '3_rain_comes', 'm_ages': '4_village_grows', 'm_grass': '5_tall_grass'}[name]
raw = b''.join(q.tobytes() for q in Q); inp = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W0}x{H}', '-r', str(fps), '-i', '-']; col = ['-vf', 'scale=out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
subprocess.run(inp + col + ['-c:v', 'libx264', '-preset', 'slow', '-crf', '21' if WIDE else '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}.mp4'], input=raw, check=True)
subprocess.run(inp + col + ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '33' if WIDE and 'clash' in t else '27', '-row-mt', '1', '-pix_fmt', 'yuv420p', f'{out}/{name}.webm'], input=raw, check=True)
if WIDE: print({e: round(os.path.getsize(f'{out}/{name}.{e}') / 1e6, 2) for e in ('webm', 'mp4')}, len(Q), 'pictures'); sys.exit() # 1170 wide, as Steam likes them for sharp screens: no GIF
# GIF: one palette; a point that hardly changes keeps the colour it has, so that the still parts of the picture cost nothing
def gif(step, colours, still):
    S = Q[::step]; pts = np.concatenate([S[k][::2, ::2].reshape(-1, 3) for k in range(0, len(S), max(1, len(S) // 12))]); i = pts.astype(int)
    cold = pts[i[:, 2] > i[:, 0] + 22]; lively = pts[i.max(1) - i.min(1) > 120]; more = [np.resize(p, (len(pts) // n, 3)) for p, n in ((cold, 7), (lively, 7)) if len(p)] # few points, but the cloth of a side: they get their own share of the colours
    pts = np.concatenate([pts] + more); pts = np.resize(pts, (len(pts) // 600 * 600, 3)).reshape(-1, 600, 3); pal = Image.fromarray(pts).quantize(colours, Image.MEDIANCUT); A = np.array(pal.getpalette()[:colours * 3], np.uint8).reshape(-1, 3); frames = []; held = None; shown = None
    for q in S:
        i = np.asarray(Image.fromarray(q).quantize(palette=pal, dither=Image.Dither.NONE), np.uint8)
        if held is None: held = q.astype(np.int16); show = i.copy(); shown = i.copy()
        else:
            move = (np.abs(q.astype(np.int16) - held).max(2) > still) & (i != shown); show = np.where(move, i, colours).astype(np.uint8); held = np.where(move[..., None], q, held); shown = np.where(move, i, shown)
        f = Image.fromarray(show, 'P'); f.putpalette(np.concatenate([A, np.zeros((256 - len(A), 3), np.uint8)]).tobytes()); frames.append(f)
    f = f'{out}/{name}.gif'; frames[0].save(f, save_all=True, append_images=frames[1:], duration=round(1000 * step / fps), loop=0, transparency=colours, disposal=1, optimize=False); return os.path.getsize(f)
for a in [(1, 255, 10), (1, 200, 18), (2, 255, 10), (1, 128, 26), (2, 200, 18), (2, 160, 26), (2, 96, 34), (2, 64, 44)]:
    n = gif(*a); print('gif', a, round(n / 1e6, 2), 'MB'); 
    if n < 4.9e6: break
print({e: round(os.path.getsize(f'{out}/{name}.{e}') / 1e6, 2) for e in ('gif', 'webm', 'mp4')}, len(Q), 'pictures', L / fps, 's'); W = 10; s = [Image.fromarray(q).resize((308, H // 2)) for q in Q[::2]]; R = -(-len(s) // 6); sh = Image.new('RGB', (308 * 6, H // 2 * R))
for k, q in enumerate(s): sh.paste(q, (308 * (k % 6), H // 2 * (k // 6)))
sh.save(folder.rstrip('/') + '_sheet.jpg', quality=88)
d = [float(np.abs(Q[k].astype(np.int16) - Q[k - 1]).mean()) for k in range(len(Q))]; print('step from picture to picture: seam', round(d[0], 2), 'middle', round(float(np.median(d)), 2), 'largest', round(max(d), 2))
