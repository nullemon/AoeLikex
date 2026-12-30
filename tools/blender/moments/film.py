"""Joins the recordings of a moment to one film: today, new, new slowly (docs/next-work-13.md). Recordings: tools/film/teaser2/rec2.cjs, 1920x1080, 60 pictures a second.

    python3 tools/blender/moments/film.py <out.mp4> <recording>:<label>:<from>:<seconds>[:<slowness>[:<zoom>:<x>:<y>]] ...
"""
import os, subprocess, sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); out, *parts = sys.argv[1:]; tmp = out + '.parts'; os.makedirs(tmp, exist_ok=True)
f = TTFont(os.path.join(HERE, '../../../assets/fonts/bharat-title.woff2')); f.flavor = None; f.save(tmp + '/t.ttf'); font = ImageFont.truetype(tmp + '/t.ttf', 52); made = []
for n, part in enumerate(parts):
    src, label, a, t, slow, zoom, x, y = (part.split(':') + ['1', '1', '0', '0'][len(part.split(':')) - 4:])[:8]; im = Image.new('RGBA', (1920, 1080)); d = ImageDraw.Draw(im)
    for q in ((3, 3), (0, 0)): d.text((56 + q[0], 40 + q[1]), label, font=font, fill=(20, 12, 6, 255) if q[0] else (244, 214, 140, 255))
    im.save(f'{tmp}/{n}.png'); z = float(zoom); cut = f'crop={int(1920 / z) // 2 * 2}:{int(1080 / z) // 2 * 2}:{x}:{y},scale=1920:1080:flags=neighbor,' if z != 1 else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', a, '-t', t, '-i', src, '-i', f'{tmp}/{n}.png', '-filter_complex', f'[0:v]{cut}setpts={slow}*(PTS-STARTPTS),fps=60[v];[v][1:v]overlay,format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-threads', '2', f'{tmp}/{n}.mp4'], check=True); made.append(f"file '{os.path.abspath(tmp)}/{n}.mp4'")
open(tmp + '/list', 'w').write('\n'.join(made)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', tmp + '/list', '-c', 'copy', '-movflags', '+faststart', out], check=True)
for q in os.listdir(tmp): os.remove(os.path.join(tmp, q))
os.rmdir(tmp); print(out, os.path.getsize(out) >> 20, 'MB')
