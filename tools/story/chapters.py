#!/usr/bin/env python3
"""Writes the story files of a chapter: which drawing stands beside which words, and which recording speaks them.

    python3 tools/story/chapters.py <chapter> [more chapters] [--out assets/story]

before_<chapter>.json    the story before the battle: the paragraphs of docs/writing/drawings.json, one drawing each, read by <chapter>_story.mp3
<chapter>.json           after the battle: the longer telling where there is one (LONG: its words and recordings stay as they are, it only gets drawings), else the paragraphs of the truth, read by <chapter>_truth.mp3
A side is written only when all its drawings are there (tools/story/still.py) and all its recordings; then its number of recordings goes into index.json, and the game shows it."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); cut = re.compile(r'[^.!?]+[.!?]+["\u2019\u201d)]*\s*|[^.!?]+$')
# the longer tellings: for every recording the drawings in turn, and how many sentences each stands for
LONG = {
    'haldighati': [[('story_1', 2), ('story_4', 2), ('story_3', 1), ('story_2', 1)], [('amber_truth_1', 2), ('truth_1', 4)], [('truth_2', 2), ('truth_5', 3)], [('truth_4', 2), ('truth_3', 4), ('story_4', 1)]],
    'chittor': [[('story_1', 2), ('story_2', 1), ('story_3', 2)], [('truth_1', 6)], [('truth_2', 6)], [('truth_3', 3), ('truth_4', 2), ('truth_5', 2)]],
    'dewair': [[('truth_1', 4), ('story_1', 1)], [('story_3', 2), ('truth_2', 3)], [('truth_1', 6)], [('truth_3', 5)]],
    'kumbhalgarh': [[('story_1', 4)], [('story_2', 3), ('truth_1', 2)], [('story_3', 4), ('truth_2', 3)], [('truth_3', 4), ('truth_4', 3)]],
}


def main(ids, out):
    at = lambda *p: os.path.join(ROOT, *p); draw = {c['id']: c for l in json.load(open(at('docs/writing/drawings.json')))['legends'] for c in l['chapters']}; told = json.load(open(at('assets/voice/stories/stories.json'))); p = os.path.join(out, 'index.json'); index = json.load(open(p)); made = set(index.get('_pictures', []))
    for c in ids:
        parts = lambda q: [{'picture': x['picture'], 'text': x['text']} for x in q]; sides = {'before_' + c: [{'voice': c + '_story', 'parts': parts(draw[c]['story'])}]}
        if c in LONG:
            pages = json.load(open(at('assets/story', c + '.json')))['pages']; assert len(pages) == len(LONG[c]), c; sides[c] = []
            for n, (page, want) in enumerate(zip(pages, LONG[c])):
                text = ' '.join(x['text'] for x in page.get('parts', [page])); s = [x.strip() for x in cut.findall(text)]; assert sum(k for _, k in want) == len(s), (c, n + 1, len(s)); q, i = [], 0
                for name, k in want: q.append({'picture': c + '_' + name, 'text': ' '.join(s[i:i + k])}); i += k
                assert ' '.join(x['text'] for x in q) == text, (c, n + 1); sides[c].append({'voice': '%s_%d' % (c, n + 1), 'parts': q})
        else: sides[c] = [{'voice': c + '_truth', 'parts': parts(draw[c]['truth'])}]
        for name, pages in sides.items():
            gone = sorted({x['picture'] for q in pages for x in q['parts']} - made); dumb = [q['voice'] for q in pages if q['voice'] not in told]
            if gone or dumb: print(name, 'waits for', gone, dumb); continue
            json.dump({'pages': pages}, open(os.path.join(out, name + '.json'), 'w'), ensure_ascii=False, indent=1); open(os.path.join(out, name + '.json'), 'a').write('\n'); index[name] = len(pages); print(name, len(pages), 'recordings,', sum(len(q['parts']) for q in pages), 'paragraphs')
    names = index.pop('_pictures', []); open(p, 'w').write(json.dumps({**dict(sorted(index.items())), '_pictures': names}) + '\n')


a = sys.argv[1:]; out = os.path.join(ROOT, 'assets', 'story')
if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
main(a, out) if a else sys.exit(__doc__)
