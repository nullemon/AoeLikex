#!/usr/bin/env python3
"""Writes the story files of a battle: which drawing stands beside which words, and which recording speaks them.

    python3 tools/story/chapters.py <battle, its name in the game> [more battles] [--out assets/story]
    python3 tools/story/chapters.py --check        compares every chapter of docs/writing/drawings.json with the recording of its battle; writes nothing

before_<battle>.json    the story before the battle: its paragraphs in docs/writing/drawings.json, one drawing each, read by <battle>_story.mp3
<battle>.json           after the battle: the longer telling where there is one (LONG: its words and recordings stay as they are, it only gets drawings; "text" stays in it for tools/voice/tell.py and may be newer than the recording), else the paragraphs of the truth, read by <battle>_truth.mp3
The words are always those of the recording in assets/voice/stories (assets/story/voice/<voice>.json): a text that was changed later comes in when it has been recorded again and this has run again.
A side is written only when all its drawings are there (tools/story/still.py) and all its recordings; then its number of recordings goes into index.json, and the game shows it."""
import difflib, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); at = lambda *p: os.path.join(ROOT, *p); read = lambda *p: json.load(open(at(*p))); cut = re.compile(r'[^.!?]+[.!?]+["\u2019\u201d)]*\s*|[^.!?]+$')
# battle: the chapter in drawings.json, where that has another name. Chapter nr17 (Khanderi) is not in the game yet and has no recording: it gets its battle's name here when it has one.
NAMES = {'purandar': 'nr1', 'pratapgad': 'nr2', 'kolhapur': 'nr3', 'panhala': 'nr4', 'pavankhind': 'nr5', 'chakan': 'nr6', 'umberkhind': 'nr7', 'pune': 'nr8', 'purandar1665': 'nr9', 'sinhagad': 'nr10', 'dindori': 'nr11', 'salher': 'nr12', 'panhala1673': 'nr13', 'umrani': 'nr14', 'ponda': 'nr15', 'vellore': 'nr16', 'lastride': 'nr18'}
# the longer tellings: for every recording the drawings in turn, and the words with which the first sentence of each paragraph begins
LONG = {
    'haldighati': [[('story_1', 'Four times'), ('story_4', 'On the eighteenth of'), ('story_3', 'With him rode Rajputs'), ('story_2', 'On the plain stood')], [('amber_truth_1', 'The first charge'), ('truth_1', 'Then kettledrums were heard')], [('truth_2', 'The Maharana was wounded,'), ('truth_5', 'Maharana Pratap came away')], [('truth_4', 'The field belonged to'), ('truth_3', 'A writer who fought'), ('story_4', 'But Maharana Pratap lived,')]],
    'chittor': [[('story_1', 'In October 1567'), ('story_2', 'Maharana Udai Singh had'), ('story_3', 'He left the fort')], [('truth_1', 'No charge could take')], [('truth_2', 'On the night of')], [('truth_3', 'That night the women'), ('truth_4', 'Later it was told'), ('truth_5', 'Where Prince Pratap was')]],
    'dewair': [[('truth_1', 'By 1582'), ('story_1', 'Maharana Pratap had an')], [('story_3', 'The men of Mewar'), ('truth_2', 'The favourite story is')], [('truth_1', 'After Dewair,')], [('truth_3', 'In the years that')]],
    'kumbhalgarh': [[('story_1', 'In October 1577')], [('story_2', 'A wall does not'), ('truth_1', 'own chronicle tells of')], [('story_3', 'Before the end,'), ('truth_2', 'On the third of')], [('truth_3', 'Then came the hard'), ('truth_4', 'Later they told that')]],
    'kalinga': [[('story_1', 'More than two thousand'), ('story_2', 'But on the eastern')], [('truth_1', 'Of the battle itself')], [('story_3', 'Such numbers may be'), ('truth_2', 'He writes that the')], [('long_1', 'These words stand on'), ('truth_3', 'There Samrat Ashoka had')]],
    'hydaspes': [[('story_1', 'In the spring of')], [('story_2', 'Then came a night'), ('truth_1', 'King Porus sent his')], [('long_1', 'King Porus drew up')], [('truth_2', 'Alexander sent messengers after'), ('truth_3', 'Alexander gave him back')]],
    'gudapura': [[('story_1', 'Prithviraj Chauhan became king'), ('story_3', 'A few years later')], [('story_2', 'His cousin Nagarjuna rose'), ('story_4', 'The young king came'), ('truth_2', 'We know this from')], [('truth_1', 'Nagarjuna fled, and nobody'), ('truth_4', 'Then the gate was')], [('truth_2', 'The poem ends in'), ('truth_3', 'It is the first')]],
    'mahoba': [[('truth_4', 'South-east of the kingdom'), ('story_1', 'Their king was called'), ('story_2', 'In 1182, or a')], [('truth_1', 'It was a raid.'), ('story_4', 'Behind these words are'), ('truth_2', 'When he went home,')], [('story_3', 'In Mahoba they do'), ('truth_3', 'But in the rains,')], [('truth_2', 'King Paramardi stayed on'), ('truth_5', 'The kings of the')]],
    'tarain': [[('story_1', 'In the winter of'), ('story_2', 'Then he heard that')], [('truth_1', 'They met on the')], [('truth_2', 'Muhammad of Ghor could')], [('truth_3', 'Prithviraj Chauhan did not')]],
    'tarain2': [[('story_1', 'In 1192 Muhammad of'), ('story_2', 'Letters went between the'), ('truth_1', 'One writer tells that')], [('story_3', 'They came before sunrise,'), ('story_4', 'Four bodies of mounted'), ('truth_2', 'Then, when men, horses')], [('truth_3', 'Govind Rai of Delhi')], [('truth_4', 'Songs could not bear'), ('truth_5', 'In truth Muhammad of')]],
}
bare = lambda t: re.sub(r'\W+', ' ', re.sub(r'<[^>]*>', '', t)).lower().split(); same = lambda a, b: difflib.SequenceMatcher(None, bare(a), bare(b), False).ratio()


def spoken(voice, paragraphs):
    """The paragraphs in the words of the recording: its sentences are dealt out so that every paragraph gets those most like it. Gives back [(text, likeness)]."""
    t = read('assets/story/voice', voice + '.json')['t']; n, m = len(t), len(paragraphs); assert n >= m, voice; best = {(0, 0): (0., [])}
    for j in range(1, m + 1):
        for e in range(j, n - m + j + 1):
            best[j, e] = max(((best[j - 1, b][0] + same(' '.join(t[b:e]), paragraphs[j - 1]) * len(paragraphs[j - 1]), best[j - 1, b][1] + [(b, e)]) for b in range(j - 1, e) if (j - 1, b) in best), key=lambda q: q[0])
    out = []
    for (b, e), p in zip(best[m, n][1], paragraphs):
        q = ' '.join(t[b:e])
        for x in re.findall(r'<b>(.*?)</b>', p): q = q.replace(x, '<b>%s</b>' % x, 1)          # what stands out in the text stands out here
        out.append((q, same(q, p)))
    return out


def main(ids, out, check=False):
    books = [read('docs/writing/drawings.json')]; old = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:docs/writing/drawings.json'], capture_output=True); old.returncode or books.append(json.loads(old.stdout)); draw, draw0 = ({c['id']: c for l in b['legends'] for c in l['chapters']} for b in (books[0], books[-1])); told = read('assets/voice/stories/stories.json'); p = os.path.join(out, 'index.json'); index = json.load(open(p)); made = set(index.get('_pictures', []))
    if check: back = {b: a for a, b in NAMES.items()}; ids = [back.get(c, c) for c in draw]
    for c in ids:
        d = draw[NAMES.get(c, c)]; sides = {}
        for name, part, voice in (('before_' + c, 'story', c + '_story'), (c, 'truth', c + '_truth')):
            if voice not in told or not os.path.exists(at('assets/story/voice', voice + '.json')): print(name, 'has no recording', voice, '(%s)' % d['title']); continue
            q = max((spoken(voice, [x['text'] for x in b[NAMES.get(c, c)][part]]) for b in (draw, draw0) if NAMES.get(c, c) in b), key=lambda q: min(r for _, r in q));          # the text now, or as it was committed: the one that the recording follows
            low = min(r for _, r in q); (check or low < .999) and print('%-26s %-24s likeness %.2f%s' % (name, d['title'], low, '' if low > .999 else '   the recording has other words: they are used' if low > .6 else '   IS THIS THE RIGHT CHAPTER?')); assert check or low > .4, name; sides[name] = [{'voice': voice, 'parts': [{'picture': x['picture'], 'text': t} for x, (t, _) in zip(d[part], q)]}]
        if check: continue
        if c in LONG:
            pages = read('assets/story', c + '.json')['pages']; assert len(pages) == len(LONG[c]), c; sides[c] = []
            for n, (page, want) in enumerate(zip(pages, LONG[c]), 1):
                voice = '%s_%d' % (c, n); t = read('assets/story/voice', voice + '.json')['t']; first = [max(range(len(t)), key=lambda i: (len(set(bare(o)) & set(bare(t[i])[:len(bare(o)) + 2])) / len(bare(o)), -i)) for _, o in want]; assert first == sorted(set(first)) and first[0] == 0, (voice, first)
                if page.get('text') and bare(page['text']) != bare(' '.join(t)): print(voice, 'its text was changed after the recording: the recorded words are shown until it is spoken again')
                sides[c].append({'voice': voice, **({'text': page['text']} if 'text' in page else {}), 'parts': [{'picture': c + '_' + name, 'text': ' '.join(t[i:e])} for (name, _), i, e in zip(want, first, first[1:] + [len(t)])]})
        elif os.path.exists(at('assets/story', c + '.json')) and c + '_1' in told: print(c, 'has a longer telling (%s_1 ...) that is not in LONG: only before_%s is written' % (c, c)); sides.pop(c, None)
        for name, pages in sides.items():
            gone = sorted({x['picture'] for q in pages for x in q['parts']} - made); dumb = [q['voice'] for q in pages if q['voice'] not in told]
            if gone or dumb: print(name, 'waits for', gone, dumb); continue
            f = os.path.join(out, name + '.json'); open(f, 'w').write(json.dumps({'pages': pages}, ensure_ascii=False, indent=1) + '\n'); index[name] = len(pages); print(name, len(pages), 'recordings,', sum(len(q['parts']) for q in pages), 'paragraphs')
    if check: return
    names = json.load(open(p)).get('_pictures', []); index.pop('_pictures', None); open(p, 'w').write(json.dumps({**dict(sorted(index.items())), '_pictures': names}) + '\n')


a = sys.argv[1:]; out = at('assets', 'story')
if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
main([x for x in a if x != '--check'], out, '--check' in a) if a else sys.exit(__doc__)
