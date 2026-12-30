"""Looks a finished film over for faults, before anybody else sees it.    python3 tools/film/check_film.py film.mp4 <folder for the sheets>

Prints: size, length, loudness; every quarter second that is nearly silent; every jump of loudness; pictures that stand still or are black; how wide the sound is.
Writes sheets of the whole film, four pictures a second (sheet_01.jpg ...): look at ALL of them. The list of questions to answer stands at the end."""
import os, re, subprocess, sys
import numpy as np
film, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
run = lambda *a: subprocess.run([str(x) for x in a], capture_output=True)
info = run('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,channels:format=duration,size', '-of', 'default=nw=1', film).stdout.decode(); print(info.replace('\n', '  '))
long = float(re.search(r'duration=([\d.]+)', info)[1]); picture = 'width=' in info
x = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', film, '-ac', 2, '-ar', 16000, '-f', 'f32le', '-').stdout, np.float32).reshape(-1, 2); m = x.mean(1); n = 4000
if not len(m): print('NO SOUND')
else:
    L = [20 * np.log10(np.sqrt((m[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(m) - n, n)]; low = [i / 4 for i, v in enumerate(L) if v < -34 and 1 <= i / 4 < long - 4]
    print('nearly silent at (s):', low or 'nowhere'); print('jumps of more than 14 dB at (s):', [(i / 4, round(L[i] - L[i - 1])) for i in range(1, len(L)) if abs(L[i] - L[i - 1]) > 14 and i / 4 < long - 3] or 'none')
    side = (x[:, 0] - x[:, 1]) / 2; print('sides against middle: %.0f dB' % (10 * np.log10((side ** 2).mean() / (m ** 2).mean() + 1e-9)))
    e = run('ffmpeg', '-hide_banner', '-i', film, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); print('loudness', re.findall(r'I:\s+(-?[\d.]+ LUFS)', e)[-1], 'peak', re.findall(r'Peak:\s+(-?[\d.]+ dBFS)', e)[-1])
if picture:
    e = run('ffmpeg', '-hide_banner', '-i', film, '-an', '-vf', 'scale=480:-1,freezedetect=n=0.0006:d=1.2,blackdetect=d=0.3', '-f', 'null', '-').stderr.decode()
    print('stands still:', re.findall(r'freeze_start: ([\d.]+)', e) or 'nowhere', ' black:', re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e) or 'nowhere')
    run('ffmpeg', '-v', 'error', '-y', '-i', film, '-vf', "fps=4,scale=480:-1,drawtext=text='%{pts\\:hms}':x=4:y=4:fontsize=18:fontcolor=white:box=1:boxcolor=black,tile=4x5", '-q:v', 4, out + '/sheet_%02d.jpg')
    print('sheets:', len([f for f in os.listdir(out) if f.startswith('sheet_')]))
print("""Look at every sheet and answer in the report, with the second in the film:
 1 Does somebody fall where somebody is hit?   2 Oxen or caravans near a battle? (never)   3 Flags on heroes or boats, rings, pointer, panel, birds in front?
 4 Flames on stone?   5 Near enough (a man 1/7, an elephant 1/3 of the height in battle)?   6 Men in a heap, walking on the spot, through each other or through walls?
 7 Is a sound, a shout or the conch cut off at a cut?   8 One piece of music from beginning to end?   9 Names and titles right, no god, no sacred thing as a target, no harm to cow or horse?
10 From the newest version of the game?   11 Which is the weakest shot, and why is it still in?   12 Without sound and small as on a telephone: does one still want to play?""")
