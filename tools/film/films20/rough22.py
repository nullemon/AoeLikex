"""The rough cut of the new trailer (order 22): clips of the opening film, and stills where the game is still to be filmed, under the whole score. 960x540.

    python3 rough22.py WORK STILLS OUT.mp4       WORK/sound.wav from score22.py; needs pillow, fonttools, ffmpeg
A still stands with a very slow push, and says small at the lower edge what will be filmed there."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + '/../../..'); sys.path.insert(0, H); from cut22 import CUT, END
WORK, ST, OUT = sys.argv[1:4]; W_, H_, FPS = 960, 540, 30; SEG = WORK + '/seg'; os.makedirs(SEG, exist_ok=True)
# still (or several with the second at which each comes), piece of the 1920 picture shown (x, y, width)
PIC = {'village': [(0, 'vil_0', 380, 40, 1440), (1.5, 'vil_1', 160, 60, 1500), (3, 'vil_2', 100, 40, 1640), (4, 'vil_3', 0, 0, 1920)], 'market': [(0, 'life_1', 60, 300, 1000)], 'smith': [(0, 'life_0', 260, 60, 1000)], 'riders': [(0, 'mlan_0', 60, 200, 1000)], 'tuskers': [(0, 'mtus_0', 330, 330, 1150)],
       'line': [(0, 'mline_0', 0, 0, 1920)], 'charge': [(0, 'mcha_0', 0, 100, 1500), (1.5, 'mcha_1', 200, 60, 1600)], 'tusks': [(0, 'mtus_1', 200, 0, 1500)], 'lances': [(0, 'mlan_2', 300, 60, 1400)], 'volley': [(0, 'ranks_0', 0, 0, 1920), (1, 'ranks_1', 0, 0, 1920), (2.3, 'ranks_2', 0, 0, 1920), (3, 'ranks_3', 0, 0, 1920), (3.6, 'ranks_4', 0, 0, 1920)],
       'gun': [(0, 'gun_1', 260, 380, 1100), (1.55, 'gun_1', 860, 0, 1060)], 'fall': [(0, 'gap_0', 960, 0, 960)], 'gap': [(0, 'gap_1', 60, 60, 1500), (1.2, 'gap_2', 60, 0, 1700)], 'storm': [(0, 'br_2', 500, 0, 1300)],
       'six': [(0, 'boa_1', 200, 0, 1700)], 'six2': [(0, 'nig_0', 300, 0, 1600)], 'six3': [(0, 'her_1', 150, 40, 1300)], 'six4': [(0, 'monsoon', 200, 100, 1500)], 'six5': [(0, 'life_2', 500, 0, 1300)], 'six6': [(0, 'cam_1', 0, 0, 1200)]}
NOTE = {'village': 'one unbroken shot, no grey dust', 'market': 'market street, near', 'smith': 'a smith, near', 'riders': 'our horsemen, as large as in the picture before', 'tuskers': 'our war elephants, as large as in the picture before', 'line': 'both armies, low sun', 'charge': 'the camera rides beside the first rider, then rises', 'tusks': 'men are thrown down, a gap opens', 'lances': 'the first row falls',
        'volley': 'two volleys, the whole line falls, the smoke drifts away', 'gun': 'the camera follows the shot to the wall', 'fall': 'the new fall of the wall comes here', 'gap': 'the same wall: riders at full gallop, no rings, no fire on the stones', 'storm': 'the same wall: the elephant towards us, people run', 'six': 'boats in battle, without flags', 'six2': 'a fort at night', 'six3': 'a hero before his men', 'six4': 'monsoon', 'six5': 'the Royal Hall', 'six6': 'camel guns'}
WORDS = [('RAISE A KINGDOM', 7.0, 10.4), ('LEAD THE CHARGE', 30.4, 31.9), ('69 BATTLES.  16 LEGENDS', 60.0, 63.9)]
def font():
    from fontTools.ttLib import TTFont; t = SEG + '/title.ttf'
    if not os.path.exists(t): f = TTFont(R + '/assets/fonts/bharat-title.woff2'); f.flavor = None; f.save(t)
    return t
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
def word(w, k):
    m = Image.new('L', (W_, H_), 0); ImageDraw.Draw(m).text((W_ // 2, H_ - 64), w, font=ImageFont.truetype(font(), 46), fill=255, anchor='ms'); s = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 2.2))); im = Image.new('RGBA', (W_, H_), (14, 8, 4, 0)); im.putalpha(s.point(lambda v: int(v * .75))); im.paste(Image.new('RGBA', (W_, H_), (255, 230, 176, 255)), (0, 0), m); p = f'{SEG}/word{k}.png'; im.save(p); return p
def still(name, a, z):
    n = round(z * FPS) - round(a * FPS); parts = PIC[name]; pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f'{SEG}/{name}.mp4'], stdin=subprocess.PIPE); im = {}
    for f in range(n):
        t = f / FPS; q = [p for p in parts if p[0] <= t + 1e-6][-1]; e = ([p[0] for p in parts if p[0] > t + 1e-6] or [z - a])[0]; u = (t - q[0]) / max(.1, e - q[0]); _, src, x, y, w = q
        if src not in im: im[src] = Image.open(next(p for p in (f'{ST}/{src}.jpg', f'{ST}/{src}.png') if os.path.exists(p))).convert('RGB')
        w2 = w * (1 - .035 * u); h2 = w2 * 9 / 16; x2, y2 = x + (w - w2) / 2, y + (w * 9 / 16 - h2) / 2; g = im[src].resize((W_, H_), Image.BICUBIC, box=(x2, max(0, min(y2, 1080 - h2)), x2 + w2, max(0, min(y2, 1080 - h2)) + h2)); d = ImageDraw.Draw(g, 'RGBA'); s = 'still, to be filmed: ' + NOTE[name]; F = ImageFont.load_default(13); L = d.textlength(s, font=F); d.rectangle((8, 8, 20 + L, 29), fill=(0, 0, 0, 120)); d.text((14, 11), s, font=F, fill=(255, 255, 255, 210)); pipe.stdin.write(g.tobytes())
    pipe.stdin.close(); assert pipe.wait() == 0
def clip(name, a, z, ss):
    n = round(z * FPS) - round(a * FPS); last = ',tpad=stop_mode=clone:stop_duration=9' ; cut = f'trim=0:{37.9 - ss},setpts=PTS-STARTPTS,' if name == 'title' else ''      # the name stands on, before the opening film grows dark
    ff('-ss', ss, '-i', R + '/assets/film/intro.mp4', '-an', '-vf', cut + f'fps={FPS},scale={W_}:{H_}:force_original_aspect_ratio=increase,crop={W_}:{H_}{last}' + (f',fade=t=out:st={z - a - 1.4}:d=1.4' if name == 'title' else ''), '-frames:v', n, '-c:v', 'libx264', '-crf', 16, '-pix_fmt', 'yuv420p', f'{SEG}/{name}.mp4')
from concurrent.futures import ThreadPoolExecutor
E = [c[1] for c in CUT[1:]] + [END]
with ThreadPoolExecutor(4) as P: list(P.map(lambda q: clip(q[0][0], q[0][1], q[1], q[0][3]) if q[0][2] == 'open' else still(q[0][0], q[0][1], q[1]), zip(CUT, E)))
open(SEG + '/list.txt', 'w').write(''.join(f"file '{c[0]}.mp4'\n" for c in CUT)); ins, chain, v = [], '', '0:v'
for k, (w, a, z) in enumerate(WORDS): ins += ['-loop', 1, '-t', END, '-i', word(w, k)]; chain += f"[{k + 2}:v]format=rgba,fade=t=in:st={a}:d=0.35:alpha=1,fade=t=out:st={round(z - .35, 3)}:d=0.35:alpha=1[w{k}];[{v}][w{k}]overlay=shortest=0:enable='between(t,{a},{z})'[v{k}];"; v = f'v{k}'
ff('-f', 'concat', '-safe', 0, '-i', SEG + '/list.txt', '-i', WORK + '/sound.wav', *ins, '-filter_complex', chain + f'[{v}]fps={FPS},format=yuv420p[out]', '-map', '[out]', '-map', '1:a', '-c:v', 'libx264', '-crf', 25, '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-ar', 48000, '-t', END, '-movflags', '+faststart', OUT)
