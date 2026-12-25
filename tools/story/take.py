"""Takes the texts of writing/endings/*.json into the game: assets/story/<chapter>.json and assets/story/index.json. Run from anywhere.

A page keeps its text. "picture" there is a description for the modeller; here it becomes the name of the scene, <chapter>_<n>, if that scene has been made, else
the last one made before it. A story none of whose scenes exist yet is left out of the index, so that the game goes on without it.
Stories written directly in assets/story stay as they are unless a file of the same name is in writing/endings and TAKE=all is set.
"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DST = os.path.join(ROOT, 'assets', 'story')
made = lambda s: os.path.exists(os.path.join(DST, s, 'scene.json'))
for f in sorted(glob.glob(os.path.join(ROOT, 'writing', 'endings', '*.json'))):
    name = os.path.basename(f)[:-5]; out = os.path.join(DST, name + '.json')
    if os.path.exists(out) and os.environ.get('TAKE') != 'all': print('kept', name); continue
    pages, last = [], None
    for n, p in enumerate(json.load(open(f))['pages'], 1):
        text = ' '.join(p['text'].split()); s = f'{name}_{n}'; last = s if made(s) else last
        if text: pages.append({'picture': last, 'text': text})
    json.dump({'pages': pages}, open(out, 'w'), ensure_ascii=False, indent=1); print('taken', name, len(pages), 'pages')
index = {}
for f in sorted(glob.glob(os.path.join(DST, '*.json'))):
    name = os.path.basename(f)[:-5]
    if name == 'index': continue
    pages = json.load(open(f))['pages']
    if any(made(p.get('picture') or '-') for p in pages): index[name] = len(pages)
    else: print('no scene yet:', name)
index['_scenes'] = sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(DST, '*', 'scene.json')) if os.path.basename(os.path.dirname(f)) != 'box')      # the game asks for no other
json.dump(index, open(os.path.join(DST, 'index.json'), 'w'), indent=1); print('index:', ', '.join(k for k in index if k != '_scenes') or 'empty')
