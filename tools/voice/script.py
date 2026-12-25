"""The reading script for a human narrator: all texts of the battles in the menu, in order, with file names and hard names.
    python3 tools/voice/script.py <the folder that tell.py uses>      writes docs/writing/narration-script.md"""
import os, re, subprocess, json, sys
import tell as t
js = "globalThis.location={search:'?shivaji'};const m=await import(process.argv[1]);console.log(JSON.stringify(m.CAMPAIGNS.map(c=>[c.legend,c.chapters.map(h=>[h.id,h.title,h.place,h.year])])))"
MENU = json.loads(subprocess.run(['node', '--input-type=module', '-e', js, os.path.join(t.ROOT, 'js', 'campaigns.js')], capture_output=True, text=True, check=True).stdout)
SAY = {}
for l in open(os.path.join(t.ROOT, 'docs', 'pronunciation.md'), encoding='utf8'):
    c = [q.strip() for q in l.strip().strip('|').split('|')]
    if l.startswith('| ') and c[0] != 'Name': SAY[c[0]] = c[1]
NAME = re.compile('|'.join(rf"(?<![\w-]){re.escape(n)}(?![\w-])" for n in sorted(SAY, key=len, reverse=True)))
T = t.texts(); body, files, words = [], 0, 0
WHAT = {'story': 'before the battle', 'truth': 'after the battle: what really happened'}
for legend, chapters in MENU:
    body.append(f'\n# {legend}\n')
    for id, title, place, year in chapters:
        body.append(f'\n## {title} ({place}, {year})\n')
        for p in ('story', '1', '2', '3', '4', 'truth'):
            x = T.get(f'{id}_{p}')
            if not x: continue
            x = re.sub(r'\s+', ' ', re.sub('<[^>]*>', '', x)).strip(); n = len(t.spoken(x).split()); files += 1; words += n
            hard = list(dict.fromkeys(m[0] for m in NAME.finditer(x)))
            body.append(f"**{id}_{p}.wav** · {WHAT.get(p, 'picture ' + p)} · {n} words, about {round(n / 140 * 60 / 5) * 5} seconds\n\n> {x}\n" + (f"\nNames: {'; '.join(f'{h} = {SAY[h]}' for h in hard)}\n" if hard else ''))
open(os.path.join(t.ROOT, 'docs', 'writing', 'narration-script.md'), 'w', encoding='utf8').write(f'''# Reading script for the narrator

Every text of the battles in the menu, in playing order: {files} recordings, {words:,} words, about {round(words / 140)} minutes of speech. Made by `tools/voice/script.py` from the game's own texts: run it again after a text has changed, and do not edit it by hand.

**How to read.** Calm, warm, not acted, as if telling it to one person at night. About 140 words a minute. Few pauses, but long ones: a full breath after each sentence. Numbers of years as one says them: 1576 is "fifteen seventy-six", 326 BCE is "three twenty-six B C E".

**How to record.** One file for each text, with the name given above it. Microphone a hand's width from the mouth and a little to the side, a quiet room with curtains or clothes, no fan. WAV, 44.1 or 48 kHz, one channel, no effects and no noise removal. Leave one second of silence before and after. If you slip, pause and say the whole sentence again; the best take is cut out later. Try the first three texts and send them before reading everything.

**Names.** The stressed part is in capitals. *aa* as in "father", *u* as in "but", *oo* short as in "book" unless the stress is on it, *ay* and *oh* as pure long vowels, *bh, dh, gh, jh, kh, th* with a breath after the sound. More in `docs/pronunciation.md`.
''' + '\n'.join(body))
print(files, 'recordings,', words, 'words, no text for:', [i for _, c in MENU for i, *_ in c if f'{i}_story' not in T])
