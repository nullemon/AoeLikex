"""The narrator: reads the stories of the campaigns aloud.

    python3 tools/voice/tell.py <folder with kokoro-v1.0.onnx, voices-v1.0.bin, config.json, gb_gold.json, gb_silver.json> [chapter, or one text as gogunda_truth ...]
    ... <folder> check            what would be made anew, and every word that no dictionary knows
    needs numpy, scipy, onnxruntime, ffmpeg, node, espeak-ng (only for words that are in no list)

Model: Kokoro-82M (Apache 2.0). English word list: misaki (Apache 2.0), files misaki/data/gb_*.json of the package of that name. Names: docs/pronunciation.md.

Reads story and truth of every chapter in js/missions, those of coming chapters in docs/writing/<legend>.json (entries with an "id" and a "nr"), and the pages of the picture stories, if there are any: assets/story/<chapter>.json,
{ "pages": [{ "text": "..." }] }. Writes assets/voice/stories/<chapter>_<n>.mp3 for page n, counted from 1, <chapter>_story.mp3 and <chapter>_truth.mp3, and
assets/voice/stories/stories.json: name -> { s: length in seconds, at: [second at which each sentence begins], say: [the sentences], key: fingerprint }.
Only what has changed is made again: the text, a name in it, the voice or the way of reading. `... <folder> accept <text> ...` keeps a recording although the sounds of a name in it were changed since.
Files whose text is gone are kept and named; `... <folder> clean` removes them (only with all texts in place).
"""
import glob, hashlib, json, os, re, subprocess, sys
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR, HERE = 24000, os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..')); OUT = os.path.join(ROOT, 'assets', 'voice', 'stories')

# A voice: tone (whose throat) | way (whose melody and timing), each one voice or a mix with weights; speed; size of the throat (below 1: larger and lower); accent 0 to 2
VOICES = {  # accent: 0 none, plain English; names are always said as in India. land: gb or us, whose English
    'plain': dict(tone='hm_psi*2+am_onyx', way='hm_psi+bm_lewis*2', speed=.85, throat=.96, accent=0, land='gb'),  # A: the narrator of December 2026, without his accent
    'british': dict(tone='bm_george*2+bm_lewis', way='bm_george', speed=.82, throat=.97, accent=0, land='gb'),  # B: a deep, mature man
    'american': dict(tone='am_michael*2+am_onyx', way='am_michael', speed=.82, throat=.96, accent=0, land='us'),  # C: a calm, warm man
    'woman': dict(tone='bf_emma*3+bf_isabella', way='bf_emma', speed=.82, throat=.95, accent=0, land='gb'),  # D: a mature woman
    'elder': dict(tone='hm_psi*2+am_onyx', way='hm_psi+bm_lewis*2', speed=.85, throat=.96, accent=1, land='gb'),  # as before, with the light Indian accent
}
WAY = 4  # raise it after a change that is to be heard in every text; changed names and words are noticed without it
NARRATOR = 'plain'  # another voice for the whole game: change this word and run the file again
PAUSE = {',': .2, ';': .42, ':': .5, '—': .4, '.': 1.0, '?': 1.0, '!': 1.0}  # seconds of silence
SOLEMN = re.compile(r'\b(died|dead|killed|fell|fire\.|remorse|wounded|lost|refused|legend|never|not caught|kingdom|scarcely|fallen|death)\b')

# ---------------------------------------------------------------- from the written text to sounds
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
ODD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}
MONTH = 'January|February|March|April|May|June|July|August|September|October|November|December'


def number(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')
    if n < 1000: return ONES[n // 100] + ' hundred' + (' and ' + number(n % 100) if n % 100 else '')
    k, r = divmod(n, 1000) if n < 10 ** 6 else divmod(n, 10 ** 6)
    return number(k) + (' thousand' if n < 10 ** 6 else ' million') + ((' and ' if r < 100 else ' ') + number(r) if r else '')


def nth(n):
    w = number(n); a, b = (w.rsplit('-', 1)[0] + '-', w.rsplit('-', 1)[1]) if '-' in w else ('', w)
    return a + ODD.get(b, b[:-1] + 'ieth' if b.endswith('y') else b + 'th')


def year(n):
    a, b = divmod(n, 100)
    if n < 100 or n % 1000 < 10: return number(n)
    return number(a) + (' hundred' if not b else ' oh ' + ONES[b] if b < 10 else ' ' + number(b))


def spoken(t):
    """What is said for what is written: no marks, numbers in words."""
    t = re.sub(r'<[^>]*>', '', t).replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '—')
    t = re.sub(r'\bc\. ?(?=\d)', 'about ', t)
    t = re.sub(rf'\b(the )?(\d\d?) ({MONTH})\b', lambda m: f'the {nth(int(m[2]))} of {m[3]}', t)
    t = re.sub(r'(?<=[a-z]) II\b', ' the Second', t)
    t = re.sub(r'\b(\d+) (BCE|CE)\b', lambda m: year(int(m[1])) + (' B C E' if m[2] == 'BCE' else ' C E'), t)
    t = re.sub(r'\b(\d+)(st|nd|rd|th)\b', lambda m: nth(int(m[1])), t)
    t = re.sub(r'\b\d{1,3}(,\d{3})+\b', lambda m: number(int(m[0].replace(',', ''))), t)
    t = re.sub(r'\b1[0-9]\d\d\b', lambda m: year(int(m[0])), t)
    return re.sub(r'\s+', ' ', re.sub(r'\d+', lambda m: number(int(m[0])), t)).strip()


def names():
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in open(os.path.join(ROOT, 'docs', 'pronunciation.md'), encoding='utf8') if l.startswith('| ')]
    return {r[0].replace('’', "'"): r[2] for r in rows[1:]}


# words that lean on their neighbours, and words the list has in the wrong one of two ways for these texts
SMALL = dict(a='ɐ', an='an', the='ðə', to='tə', of='əv', his='hɪz', her='hɜː', have='hav', has='haz', been='biːn', that='ðət', by='bI', there='ðɛː', them='ðɛm', him='hɪm',
    but='bʌt', who='huː', would='wʊd', could='kʊd', will='wɪl', their='ðɛː', for_='fɔː', and_='ənd', whom='hˈuːm', us='ʌs', B='bˌiː', C='sˌiː', E='ˈiː', live='lˈɪv', read='ɹˈiːd', close='klˈQz',
    lay='lˈA', miners='mˈInəz', bowed='bˈWd', envoys='ˈɛnvˌYz', faster='fˈɑːstə', oldest='ˈQldɪst', war='wˈɔːɾ', source='sˈɔːɾs', today='ʈʊdˈA', bow='bˈW', bows='bˈWz', eighteenth='AtˈiːnT'.replace('T', 'θ'))
US = dict(her='hɜɹ', there='ðɛɹ', their='ðɛɹ', war='wˈɔɹ', source='sˈɔɹs', today='tədˈA', faster='fˈæstəɹ', oldest='ˈOldəst', miners='mˈInəɹz', envoys='ˈɑnvˌYz', but='bʌt', an='ən', have='hæv', has='hæz', that='ðæt', been='bɪn'); US['for'] = 'fɔɹ'
SMALL['for'] = SMALL.pop('for_'); SMALL['and'] = SMALL.pop('and_')
# single places that the recogniser misheard: sentence with these words, sounds in it, better sounds
MEND = [('master to safety', 'ʈə sˈeːfti', 'tuː sˈeːfti'), ('At Khamnor', 'at kʰ', 'ˈat, kʰ'),
    ('tells of tens', 'ʈˈɛlz', 'tˈɛlz'), ('tells of tens', 'ʈˈɛnz', 'tˈɛnz'),
    ('only tired his horse', 'ʈˈIəd', 'tˈIəd'), ('Beside their town', 'ʈˈWn', 'tˈWn'), ('you hold forts', 'fˈɔːts', 'fˈɔːɾts'),
    ('Govind Rai threw', 'ɾˈI θɾˈuː', 'ɾˈI, θɾˈuː'), ('In truth Muizz', 'ʈɾˈuːθ', 'tɾˈuːθ,'), ('Pulakeshin then tried', 'ʈ', 't'), ('later Marathi tales', 'ʈ', 't'),
    ('done by treachery', 'ʈ', 't'), ('form again once', 'fˈɔːm', 'fˈɔːɾm'), ('late August', 'lˈeːt', 'lˈeːtʰ'), ('told as three', 'ʈ', 't'), ('You told him to go', 'ʈ', 't'),
    ('Taker of Vatapi', 'ʈ', 't'), ('Later tales', 'ʈ', 't'), ('at Peddavaduguru tells', 'ʈ', 't'), ('to Jai Singh', 'ʈə ʤ', 'tuː ʤ'),
    ('carts tied together', 'ʈ', 't'), ('it is told, set free', 'ʈ', 't'), ('In local tales', 'ʈ', 't'), ('the trick worked', 'ʈ', 't'), ("ten days' road in two", 'ʈ', 't'), ('Two months later her son', 'ʈ', 't'),
    ('called it treason', 'ʈ', 't'), ('burned the stores', 'stˈɔːz', 'stˈɔːɾz'), ('the powder store', 'stˈɔː', 'stˈɔːɾ'),
    ('deserted at Kanyakumari', 'at k', 'ˈat k'), ('at Doraha', 'at d', 'ˈat d'), ('temple at Trivandrum', 'at t', 'ˈat t'), ('fell at Chauragarh', 'at ʧ', 'ˈat ʧ'), ('The treaty of sixteen sixty-five', 'ʈ', 't')]
VOICED = 'bdɡvðzʒʤmnŋlɹwjəɪʊaeiouɑɔɛʌɒɜːAIOQWYᵊ'


class Reader:
    def __init__(self, folder, land='gb'):
        self.gold = {**json.load(open(os.path.join(folder, land + '_silver.json'))), **json.load(open(os.path.join(folder, land + '_gold.json')))}; self.us = land == 'us'
        self.names = names(); self.unknown = set(); self.name = re.compile('|'.join(rf"(?<![\w-]){re.escape(n)}(?![\w-])(?!'s\b)|(?<![\w-]){re.escape(n)}(?='s\b)" for n in sorted(self.names, key=len, reverse=True)))

    def look(self, w):
        for k in (w, w.lower(), w.capitalize()):
            if k in self.gold: v = self.gold[k]; return v if isinstance(v, str) else v['DEFAULT']

    def word(self, w):
        if self.us and w.lower() in US: return US[w.lower()]
        if w in SMALL or w.lower() in SMALL: return SMALL.get(w) or SMALL[w.lower()]
        p = self.look(w)
        if p: return p
        if '-' in w: return ' '.join(self.word(x) for x in w.split('-'))
        if w.endswith("'s") or w.endswith("s'"): b = self.word(w[:-2]); return self.s(b) if w.endswith("'s") else self.word(w[:-1])
        for end, back in (('ies', 'y'), ('es', ''), ('s', ''), ('es', 'e')):
            if w.endswith(end) and self.look(w[:-len(end)] + back): return self.s(self.look(w[:-len(end)] + back))
        for end, back in (('ed', ''), ('ed', 'e'), ('ied', 'y'), ('ing', ''), ('ing', 'e')):
            stem = w[:-len(end)] + back
            for st in (stem, stem[:-1] if len(stem) > 3 and stem[-1:] == stem[-2:-1] else stem):
                if w.endswith(end) and self.look(st):
                    b = self.look(st); b = b + 'ɹ' if st.endswith('r') and b[-1] in 'əːɛ' else b
                    return b + ('ɪŋ' if end == 'ing' else 'ɪd' if b[-1] in 'td' else 'd' if b[-1] in VOICED else 't')
        self.unknown.add(w)
        x = subprocess.run(['espeak-ng', '-q', '--ipa=3', '-v', 'en-gb', w], capture_output=True, text=True).stdout.strip().replace('_', '').replace('\u200d', '').replace('͡', '')
        for a, b in (('eɪ', 'A'), ('aɪ', 'I'), ('aʊ', 'W'), ('əʊ', 'Q'), ('ɔɪ', 'Y'), ('tʃ', 'ʧ'), ('dʒ', 'ʤ'), ('eə', 'ɛː'), ('e', 'ɛ'), ('r', 'ɹ'), ('g', 'ɡ')): x = x.replace(a, b)
        return x

    @staticmethod
    def s(b): return b + ('ɪz' if b[-1] in 'szʃʒʧʤ' else 'z' if b[-1] in VOICED else 's')

    def sounds(self, sentence, accent):
        """Names keep the sounds of the table; the English around them gets the accent of an educated Indian speaker."""
        out, last = [], 0
        for m in [*self.name.finditer(sentence), None]:
            for tok in re.findall(r"[\w][\w'-]*|[.,;:!?—\"()]", sentence[last:m.start() if m else None]):
                if re.match(r'\w', tok): out.append(indian(self.word(tok), accent)) if tok != 's' else out.append('\bz')
                elif tok not in '"()': out.append('\b' + tok)
            if not m: break
            out.append(self.names[m[0]]); last = m.end()
        t = ' '.join(out).replace(' \b', '')
        t = re.sub(r'(?<!\w)ðə (?=[ˈˌ]?[aeiouɑɒɔɛɜɪʊʌæAIOQWYə])', 'ðiː ', t); t = re.sub(r'(?<!\w)də (?=[ˈˌ]?[aeiouɑɒɔɛɜɪʊʌæAIOQWYə])', 'diː ', t)
        if not accent: t = re.sub(r'ɾ(?![\w ]|ʰ)|ɾ(?= [^ˈˌaeiouɑɒɔɛɜɪʊʌæAIOQWYə])', 'ɹ', t)  # a tapped r at the end of a name was heard as d ("Ambed")
        for words, a, b in MEND: t = t.replace(a, b) if words in sentence and (accent or words.startswith('At ')) else t
        return t


def indian(p, k):
    """An Indian way of saying English. 1: light, as on the radio; 2: strong."""
    if k == 0: return p.replace('ʈ', 't').replace('ɾ', '')
    p = re.sub(r'[wv]', 'ʋ', p) if k == 2 else p  # light: w stays, or "waits" is heard as "vets"
    p = p.replace('Q', 'oː').replace('A', 'eː').replace('ɹ', 'ɾ').replace('ᵊ', 'ə')  # pure long vowels, r tapped with the tip of the tongue
    p = re.sub(r'^([ˈˌ]?)t(?!s)' if k == 1 else 't', r'\1ʈ' if k == 1 else 'ʈ', p); p = re.sub('d', 'ɖ', p) if k == 2 else p  # light: only where a word begins; elsewhere it blurs ("twenty", "little", "not")
    if k == 2: p = p.replace('θ', 'tʰ').replace('ð', 'd').replace('ɒ', 'ɔ')
    return p


def sentences(t):
    t = spoken(t); head = re.match(r'(What happened[^:]*):\s*', t)  # the heading of a true story stands by itself
    row = [head[1] + '.'] if head else []; t = t[head.end():] if head else t
    return row + [s for s in re.split(r'(?<=[.!?])\s+(?=["A-Z])|(?<=[.!?]")\s+(?=[A-Z])', t) if s]


# ---------------------------------------------------------------- the voice
class Teller:
    def __init__(self, folder, voice):
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1
        self.net = ort.InferenceSession(os.path.join(folder, 'kokoro-v1.0.onnx'), o); self.vocab = json.load(open(os.path.join(folder, 'config.json')))['vocab']
        self.v = v = VOICES[voice] if isinstance(voice, str) else voice; self.reader = Reader(folder, v['land']); b = np.load(os.path.join(folder, 'voices-v1.0.bin'))
        mix = lambda s: sum(float((x.split('*') + ['1'])[1]) * b[x.split('*')[0]] for x in s.split('+')) / sum(float((x.split('*') + ['1'])[1]) for x in s.split('+'))
        self.style = np.concatenate([mix(v['tone'])[..., :128], mix(v['way'])[..., 128:]], -1).astype(np.float32)  # the first half carries the throat, the second the melody

    def line(self, text, speed):  # one sentence, said in one breath
        ph = self.reader.sounds(text, self.v['accent']); t = [self.vocab[c] for c in ph if c in self.vocab]
        if len(t) > 505: raise ValueError('too long for one breath: ' + text)
        a = self.net.run(None, {'tokens': np.array([[0, *t, 0]], np.int64), 'style': self.style[min(509, max(45, len(t)))].reshape(1, -1), 'speed': np.array([speed], np.float32)})[0].ravel().astype(float)
        return self.breathe(a, [c for c in ph[:-1] if c in PAUSE])

    @staticmethod
    def breathe(a, marks):
        """Every comma gets its rest: the longest silences in the line belong to the marks in it, in their order."""
        loud = np.sqrt(np.convolve(a * a, np.ones(360) / 360, 'same')); on = loud > loud.max() * .022; k = np.flatnonzero(on)
        a, on = a[max(0, k[0] - 480):k[-1] + 1900], on[max(0, k[0] - 480):k[-1] + 1900]; k = np.flatnonzero(on); on[:k[0]] = True; on[k[-1]:] = True
        e = np.flatnonzero(np.diff(np.concatenate([[0], ~on, [0]]).astype(int))).reshape(-1, 2); e = e[e[:, 1] - e[:, 0] > .05 * SR]
        pick = sorted(sorted(e.tolist(), key=lambda r: r[0] - r[1])[:len(marks)]); out, last = [], 0
        for (x, y), m in zip(pick, marks if len(pick) == len(marks) else [','] * len(pick)):
            c = (x + y) // 2; out += [a[last:c], np.zeros(max(0, int(PAUSE[m] * SR) - (y - x)))]; last = c
        y = np.concatenate([*out, a[last:]]); y[:240] *= np.linspace(0, 1, 240); y[-900:] *= np.linspace(1, 0, 900); return y

    def tell(self, text):
        rows, at, out, now = sentences(text), [], [np.zeros(int(.04 * SR))], .04
        for i, s in enumerate(rows):
            slow = .93 if SOLEMN.search(s) else 1; head = i == 0 and s.startswith('What happened')
            y = self.line(s, self.v['speed'] * slow); rms = np.sqrt((y[np.abs(y) > .01] ** 2).mean()); y = y / rms * .1
            rest = 0 if i == len(rows) - 1 else .9 if head else PAUSE[s.strip('"')[-1]] * (1.3 if slow < 1 else 1) * (.8 if len(s) < 25 else 1)
            at.append(round(now, 2)); y = np.concatenate([y, np.zeros(int(rest * SR))]); out.append(y); now += len(y) / SR
        return finish(np.concatenate([*out, np.zeros(int(.25 * SR))]), self.v['throat']), [round(a / self.v['throat'], 2) for a in at], rows


def finish(y, throat):
    """A larger chest, a warm and even tone, a small quiet room. Level and peaks are set when the file is written."""
    y = np.interp(np.arange(0, len(y) - 1, throat), np.arange(len(y)), y) if throat != 1 else y
    f = lambda n, hz, kind: butter(n, hz, kind, fs=SR, output='sos')
    y = sosfilt(f(2, 65, 'high'), y); y = y + .22 * sosfilt(f(1, [110, 320], 'band'), y) - .12 * sosfilt(f(1, [500, 1000], 'band'), y) + .1 * sosfilt(f(1, [2500, 4500], 'band'), y)
    hiss = sosfilt(f(2, [5500, 10500], 'band'), y); e = np.sqrt(np.maximum(1e-9, sosfilt(f(1, 25, 'low'), hiss * hiss))); lim = .018; y = y - hiss * (1 - np.minimum(1, lim / e) ** .6)  # sharp s softened
    e = np.sqrt(np.maximum(1e-8, sosfilt(f(1, 6, 'low'), y * y))); g = np.minimum(1.35, (np.maximum(e, .012) / .09) ** -.28); y = y * lfilter([.002], [1, -.998], g)  # loud and soft words nearer together
    r = np.random.default_rng(3); n = int(.34 * SR); h = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 20); h[:int(.011 * SR)] = 0; h = sosfilt(f(1, [200, 3200], 'band'), h); h /= np.sqrt((h ** 2).sum())
    air = sosfilt(f(1, 700, 'low'), r.standard_normal(len(y))); air *= .00035 / air.std()  # the still air of a room, about 70 dB down: no dead holes between the words
    return y + .085 * fftconvolve(y, h)[:len(y)] + air


def loudness(y, sr=48000):
    """Loudness after ITU-R BS.1770, one channel, in LUFS."""
    z = resample_poly(y, sr // SR, 1); z = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], z); z = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], z)
    p = np.array([(z[i:i + 19200] ** 2).mean() for i in range(0, len(z) - 19200, 4800)]) + 1e-12; L = -.691 + 10 * np.log10(p); p = p[L > -70]; L = L[L > -70]; q = p[L > -.691 + 10 * np.log10(p.mean()) - 10]
    return -.691 + 10 * np.log10(q.mean())


def level(y, lufs=-18, peak=.78):
    for _ in range(3):
        y = y * 10 ** ((lufs - loudness(y)) / 20); over = np.abs(resample_poly(y, 4, 1)).reshape(-1, 4).max(1)  # peaks between the samples count too
        need = np.minimum(1, peak / np.maximum(over, 1e-9)); w = 240; m = np.lib.stride_tricks.sliding_window_view(np.pad(need, w, constant_values=1), 2 * w + 1).min(1); y = y * np.convolve(np.pad(m, w // 2, mode='edge'), np.ones(w + 1) / (w + 1), 'valid')
    return y


def write(path, y, rate='56k', ch=1):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-b:a', rate, path], input=np.asarray(y, '<f4').tobytes(), check=True)


# ---------------------------------------------------------------- the texts
def texts():
    js = "const o={};for(const f of process.argv.slice(1)){const m=await import(f);for(const[k,c]of Object.entries(m))if(c&&typeof c==='object')for(const p of['story','truth'])if(typeof c[p]==='string')o[k+'_'+p]=c[p]}console.log(JSON.stringify(o))"
    out = json.loads(subprocess.run(['node', '--input-type=module', '-e', js, *sorted(glob.glob(os.path.join(ROOT, 'js', 'missions', '*.js')))], capture_output=True, text=True, check=True).stdout)
    for f in sorted(glob.glob(os.path.join(ROOT, 'docs', 'writing', '*.json'))):  # chapters that are written but not built yet; once a chapter is in js/missions, its text there counts
        J = json.load(open(f, encoding='utf8'))
        for c in J if isinstance(J, list) else []:
            for p in ('story', 'truth'):
                if c.get('id') and c.get('nr') and isinstance(c.get(p), str): out.setdefault(f"{c['id']}_{p}", c[p])
    for f in sorted(glob.glob(os.path.join(ROOT, 'assets', 'story', '*.json'))):
        for n, p in enumerate(json.load(open(f, encoding='utf8')).get('pages', []), 1): out[f'{os.path.basename(f)[:-5]}_{n}'] = p['text']
    return out


if __name__ == '__main__':
    folder, want = sys.argv[1], sys.argv[2:]; check = want == ['check']; clean = want == ['clean']; accept = want[:1] == ['accept']; book = os.path.join(OUT, 'stories.json'); T = texts(); R = Reader(folder, VOICES[NARRATOR]['land'])
    old = json.load(open(book)) if os.path.exists(book) else {}
    key = lambda t: hashlib.sha1((f'{WAY} {VOICES[NARRATOR]}\n' + '\n'.join(R.sounds(s, VOICES[NARRATOR]['accent']) for s in sentences(t))).encode()).hexdigest()[:12]
    todo = [k for k in T if not clean and (old.get(k, {}).get('key') != key(T[k]) or not os.path.exists(os.path.join(OUT, k + '.mp3'))) and (check or not want or k in want or k.rsplit('_', 1)[0] in want)]
    for k in [k for k in T if old.get(k, {}).get('own')]:  # read by a human (own.py): never spoken over
        if old[k]['say'] != sentences(T[k]): print('READ AGAIN by the human narrator, the words have changed:', k)
    todo = [k for k in todo if not old.get(k, {}).get('own')]
    print('to be made:', ' '.join(todo) or 'nothing'); print('not in any list, guessed:', ' '.join(sorted(R.unknown)) or 'none')
    if check: sys.exit()
    if accept:  # same words, a name written a little better: the recording stays good
        for k in want[1:]:
            if k in T and k in old and old[k]['say'] == sentences(T[k]): old[k]['key'] = key(T[k]); print('kept as it is:', k)
            else: print('NOT accepted, other words or no recording:', k)
        json.dump(dict(sorted(old.items())), open(book, 'w'), ensure_ascii=False, indent=1); sys.exit()
    os.makedirs(OUT, exist_ok=True); teller = Teller(folder, NARRATOR) if todo else None
    for k in [k for k in old if k not in T]:
        if not clean: print('no text for', k, '(kept)'); continue
        old.pop(k); json.dump(dict(sorted(old.items())), open(book, 'w'), ensure_ascii=False, indent=1)
        if os.path.exists(os.path.join(OUT, k + '.mp3')): os.remove(os.path.join(OUT, k + '.mp3'))
    for k in todo:
        y, at, say = teller.tell(T[k]); y = level(y); write(os.path.join(OUT, k + '.mp3'), y); old = json.load(open(book)) if os.path.exists(book) else {}  # read afresh: others may have written
        old[k] = {'s': round(len(y) / SR, 2), 'at': at, 'say': say, 'key': key(T[k])}
        json.dump(dict(sorted(old.items())), open(book, 'w'), ensure_ascii=False, indent=1); print(k, old[k]['s'], flush=True)
