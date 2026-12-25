"""The voices: what people answer when they are sent, and what they shout when they fight. A speech model says the words, this file turns
speech into a person (size of the body, age, roughness), and shouting into shouting; many men become one roar.

    python3 tools/voice/shout.py <folder with kokoro-v1.0.onnx, voices-v1.0.bin and config.json> [word or word_person ...]
    needs numpy, onnxruntime, pyworld, scipy, ffmpeg. Model: Kokoro-82M (Apache licence), as packed by kokoro-onnx (MIT).

Writes assets/voice/<word>_<person><take>.mp3 and <word>_all<take>.mp3 (a line of men). WORDS holds the words, PERSONS the people, SPEAK
who says what. takes.json holds which attempt was kept for each file: the model says a word differently each time it is asked in another
way, and only attempts that a speech recogniser understood best were kept. Words, meanings, sources: docs/eras.md. Player: js/cries.js.
"""
import json, os, subprocess, sys, unicodedata, zlib
import numpy as np, onnxruntime as ort, pyworld as pw
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

SR, HERE = 24000, os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'assets', 'voice')
# as they sound (IPA); several ways of asking for the same sounds, the takes choose among them. Long vowels long, h after a stop is breath, dots below are the curled tongue.
ANSWERS = {
    # Sanskrit
    'kim': ['kˈɪ̃ kəɾəʋˈaːɳɪ?', 'kˈɪŋ kˌʌɾəʋˈaːɳiː?'], 'ajna': ['aːɡjˈaːpajˌa!', 'aːɡjˈaːpʌjˌa!| kˈoː.', 'ˈaːɡjˈaːpʌjˌaː!'], 'karyam': ['kˈɪ̃ kˈaːɾjəm?', 'kˈɪ̃ kˈaːɾjʌm?'],
    'gacchami': ['ɡətʧʰˈaːmi!', 'ɡɐʧʰˈaːmɪ.', 'ɡəʧʧʰˈaːmɪ.'], 'tatha': ['tətʰˈaː!| kˈoː.', 'hˈoːk| tətʰˈaː!| kˈoː.', 'hˈoːk, | tətʰˈaː!| kˈoː.', 'hˈoːp| tˈʌtʰaː!| kˈoː.'], 'badham': ['bˈaːɖʰʌm.', 'bˈaːɖʰəm!', 'bˈɑːɖʰɐm!'],
    'karomi': ['kɐɾˈoːmɪ.', 'kəɾˈoːmɪ!', 'kʌɾˈoːmi.'], 'anayami': ['ˌaːnəjˈaːmɪ.', 'ˈaːnʌjˈaːmi!', 'ˌaːnɐjˈaːmi.'], 'racayami': ['ɾˌəʧəjˈaːmɪ.', 'ɾˈʌʧʌjˈaːmi!', 'ɾɐʧɐjˈaːmi.'],
    'karishyami': ['kəɾɪʂjˈaːmɪ.', 'kʌɾɪʃjˈaːmi!', 'kɐɾiʂjˈaːmi.'],
    # Tamil
    'enna': ['ˈɛnnə pˈɐɳɪ?', 'ˈennʌ pˈʌɳi?', 'ʲˈennɐ pˈɐɳi?'], 'anai': ['ˈaːɳɐi ˈennɐ?', 'ˈaːɳɐi ˈɛnnʌ!| kˈoː.', 'ˈaːɳaɪ ˈɛnnə?'], 'celvom': ['sˈɛlʋoːm!', 'sˈelvoːm.'], 'nandru': ['nˈʌnrɯ.', 'nˈɐndrʊ!', 'nˈʌndɾu.'], 'avvare': ['ɐʋʋˈaːreː!', 'ˈʌvvaːrˌeː.'],
    # Persian as it was spoken in the east: the old e and o kept
    'farman': ['fɐɾmˈɑːn?', 'faɾmˈɑːn?'], 'amade': ['ˌɑːmɑːdˈa ˈam.', 'ɑːmɑːdˈaam!'], 'baram': ['fɐɾmˈɑːn bˈɐɾɐm.', 'faɾmˈɑːn bˈaɾam.'], 'ravim': ['ɾɐʋˈeːm!', 'ɾawˈiːm!', 'ɾavˈiːm.'], 'kunam': ['ʧʊnˈiːn kˈʊnɐm.', 'ʧunˈin kˈunam!'],
    # Greek of Alexander's century
    'keleue': ['kˈɛlɛue!', 'kˈelewe!'], 'tidei': ['tˈi dˈeːi?', 'tˈi dˈeː?'], 'iomen': ['ˈiːomɛn!', 'ˈiɔːmen!', 'ˈiːomen.'], 'estai': ['ˈɛstaɪ tˈauta.', 'ˈestai tˈauta!'], 'poiesomen': ['pojˈɛːsomɛn.', 'poiˈeːsomen!']}
CRIES = {
    'tishtha': ['tˈɪʂʈʰə tˈɪʂʈʰə!', 'tˈiʂʈʰʌ tˈiʂʈʰʌ!| kˈoː.'], 'abhidravata': ['ɐbʰɪdɾˈʌʋətə!', 'ˈʌbʰɪdɾˌʌʋʌtʌ!', 'ˌʌbʰɪdɾˈʌʋətə!| kˈoː.'], 'grihnita': ['ɡɾɪhɳˈiːtə!', 'ɡɾˈɪhɳˈiːtʌ!', 'ɡɾɪhɳˈiːtʌ!| kˈoː.'], 'hata': ['hˈʌtə hˈʌtə!| kˈoː.', 'hˈʌtʌ hˈʌtʌ!| kˈoː.', 'hˈʌtˌʌ, hˈʌtˌʌ!| kˈoː.'], 'jahi': ['ʤəhˈi ʤəhˈi!', 'ʤˈʌhi ʤˈʌhi!'],
    'edu': ['ˈeɖu ˈeɖu!', 'ˈɛɖu ˈɛɖu!', 'ˈeɖɯ, ˈeɖɯ!'], 'vidu': ['ʋˈɪɖu ʋˈɪɖu!', 'vˈiɖɯ vˈiɖɯ!'],
    'gir': ['dˈɪh dˈɑːr ɡˈiːr!', 'dˈeh, dˈɑːɾ, ɡˈiːɾ!'], 'bikoshid': ['bɪkoːʃˈeːd!', 'bekuːʃˈiːd!'], 'alala': ['ɑlɑlˈɑː!', 'alalˈaːː!', 'alalˈaːː!| kˈoː.', 'ˈalalˈaː!| kˈoː.', 'ˌɑlɑlˈɑːː!| kˈoː.'], 'eleleu': ['ɛlɛlˈɛuː!', 'elelˈeuː!', 'ˈɛlɛlˌɛu!']}
# Hindavi of the last age, as people who speak Hindi today still say and understand it, and four Sanskrit lines that their ears know. The first way of asking is written as
# the model learned Hindi (espeak-ng: c for ch, ɟ for j, r. for the flapped r), the others by hand. The script and the meaning of each word: docs/eras.md. -hun: 'taa' is said by a man, 'tee' by a woman.
HINDI = {
    'hukm': ['hˈʊkʊm?| pˈoː.', 'hˈʊkəm?| pˈaː.', 'hˈoːp| hˈʊkʊm?| pˈoː.', 'hˈoːp| hˈʊkəm?| pˈaː.'],
    'kyahukm': ['kːjaː hˈʊkʊm hɛː?', 'kjˌaː hˈʊkəm hɛː?'],
    'hazirhun': ['hˈaːzɪɾ hũ.', 'hˈaːzɪɾ hũː!', 'hˈaːzɪɾ hˈũː.', 'hˈaːzɪɾ hˈuːŋ.', 'hˈaːzɪɾ hˈuːŋ!'],
    'johukm': ['ɟˈoː hˈʊkʊm.', 'ʤˈoː hˈʊkəm.', 'ɟˈoː hˈʊkʊm.| pˈoː.', 'ʤˈoː hˈʊkəm.| pˈaː.', 'hˈoːp| ʤˈoː hˈʊkəm.| pˈaː.', 'hˈoːp| ɟˈoː hˈʊkʊm.| pˈoː.'],
    'chaltehain': ['cˈʌltˌeː hɛ̃.', 'ʧˈʌlteː hɛ̃ː.', 'hˈoːp| cˈʌlteː hɛ̃.', 'hˈoːp| ʧˈʌlteː hɛ̃ː.'],
    'abhichale': ['ˈʌbʰi cˈʌleː!', 'əbʰˈiː ʧˈʌleː!'],
    'thikhai': ['ʈʰˈiːk hɛː.', 'ʈʰˈiːk hˈɛː!', 'hˈoːp| ʈʰˈiːk hɛː.', 'hˈoːp| ʈʰˈiːk hˈɛː!'],
    'jiabhi': ['ɟˈi, ˈʌbʰi.', 'ʤˈiː əbʰˈiː!'],
    'kahiye': ['kˈʌhɪˌeː.', 'kˈʌhɪˌeː?', 'kəhˈɪeː?'],
    'kyakarna': ['kːjaː kˈʌɾnˌaː hɛː?', 'kjˌaː kˈʌɾnaː hɛː?'],
    'jatahun': ['əbʰˈiː ʤˈaːtaː hˈuːŋ.', 'əbʰˈiː ʤˈaːtaː hˈũː.', 'ˈʌbʰi ɟˈaːtaː hˈuːŋ.', 'ˈʌbʰi ɟˈaːtaː hˈũː.'],
    'jatihun': ['əbʰˈiː ʤˈaːtiː hˈuːŋ.', 'əbʰˈiː ʤˈaːtiː hˈũː.', 'ˈʌbʰi ɟˈaːti hˈuːŋ.', 'ˈʌbʰi ɟˈaːti hˈũː.'],
    'latahun': ['əbʰˈiː lˈaːtaː hˈuːŋ.', 'əbʰˈiː lˈaːtaː hˈũː.', 'ˈʌbʰi lˈaːtaː hˈuːŋ.', 'ˈʌbʰi lˈaːtaː hˈũː.'],
    'latihun': ['əbʰˈiː lˈaːtiː hˈuːŋ.', 'əbʰˈiː lˈaːtiː hˈũː.', 'ˈʌbʰi lˈaːti hˈuːŋ.', 'ˈʌbʰi lˈaːti hˈũː.'],
    'kartahun': ['əbʰˈiː kˈʌɾtaː hˈuːŋ.', 'əbʰˈiː kˈʌɾtaː hˈũː.', 'ˈʌbʰi kˈʌɾtˌaː hˈuːŋ.', 'ˈʌbʰi kˈʌɾtˌaː hˈũː.'],
    'kartihun': ['əbʰˈiː kˈʌɾtiː hˈuːŋ.', 'əbʰˈiː kˈʌɾtiː hˈũː.', 'ˈʌbʰi kˈʌɾtˌi hˈuːŋ.', 'ˈʌbʰi kˈʌɾtˌi hˈũː.'],
    'banate': ['ˈʌbʰi bənˈaːteː hɛ̃.', 'əbʰˈiː bənˈaːteː hɛ̃ː.'],
    'banjaega': ['bˈʌn ɟaːˈeːɡaː.', 'bˈʌn ʤˈaːeːɡaː.'],
    'chalo': ['cˈʌloː!', 'ʧˈʌloː!', 'ʧəlˈoː!'],
    'taiyar': ['tɛːjˈaːɾ ɾˈʌhoː!', 'tˌɛːjˈaːɾ ɾəhˈoː!', 'tɛjˈaːɾ ɾˈʌhoː!', 'hˈoːp| tɛːjˈaːɾ ɾˈʌhoː!'],
    'meresath': ['mˌeːɾeː sˈaːtʰ cˈʌloː!', 'mˈeːɾeː sˈaːtʰ ʧˈʌloː!'],
    'astu': ['ˈʌstu.', 'ˈəstʊ.', 'ˈʌstuː.', 'ˈʌstu!'],
    'yathajna': ['jətʰˈaːɡjaːpˌəjsˌɪ.', 'jətʰˈaːɡjˈaːpəjəsˌɪ.', 'jətʰˌaːɡjˈaːpʌjˌʌsi!']}
HINDI_CRIES = {
    'maro': ['mˈaːɾoː! mˈaːɾoː!', 'mˈaːɾˈɔ mˈaːɾˈo!', 'mˈaːɾo mˈaːɾo!', 'mˈaːɾˈɔ! mˈaːɾˈoː!', 'mˈaːːɾoː! mˈaːːɾoː!', 'mˈaːːɾo mˈaːːɾo!', 'mˈɑːɾoː! mˈɑːɾoː!'],
    'aagebadho': ['ˈaːɡeː bˈʌr.hoː!', 'ˈaːɡeː bˈʌɽʰoː!', 'ˈaːɡeː bˈʌɖʰoː!'],
    'hamla': ['hˈʌmlaː kˈʌɾoː!', 'hˈʌmlaː kˈʌɾˈɔ!', 'hˈʌmlaː kəɾˈoː!'],
    'praharata': ['pɾˈʌhəɾˌʌtə!', 'pɾˈʌhʌɾˌʌtʌ!', 'pɾəhˈʌɾətə!']}
CRIES.update(HINDI_CRIES); WORDS = {**ANSWERS, **HINDI, **CRIES}
HELD = {'alala': .72, 'eleleu': .75, 'hata': .92, 'badham': .86, 'hukm': .88, 'chalo': .92}  # long calls, and words so short that they would be gone before they are heard
LONGER = {'tatha': 1.22}  # spoken slowly the model puts a vowel before these; so they are spoken quickly and drawn out afterwards
# the people. mix: voices of the model blended; body: size of the throat and chest (above 1: smaller); pace; lift: how far the shout climbs above speech; rough; breath; old: the slow shake of an old voice
P = lambda mix, body=1, pace=1, lift=1.65, rough=.1, breath=.02, old=0, grave=0: dict(mix=mix, body=body, pace=pace, lift=lift, rough=rough, breath=breath, old=old, grave=grave)
PERSONS = {
    'king': P({'hm_omega': .55, 'am_onyx': .45}, .90, .90, 1.63, .06, .01, grave=.5), 'guard': P({'hm_omega': .7, 'am_onyx': .3}, .84, .98, 1.65, .12, grave=.3),
    'spear': P({'hm_psi': .65, 'am_fenrir': .35}, .97, 1.08, 1.71, .3, .05), 'sword': P({'hm_omega': .6, 'am_michael': .4}, .95, 1.05, 1.68, .36, .04),
    'archer': P({'hm_psi': .75, 'am_puck': .25}, 1.07, 1.08, 1.65, .06), 'rider': P({'hm_psi': .6, 'pm_alex': .4}, 1.02, 1.2, 1.71, .12),
    'mahout': P({'hm_omega': .6, 'bm_lewis': .4}, 1.05, .98, 1.77, .2, .05, .4),
    'boy': P({'hm_psi': .6, 'am_liam': .4}, 1.12, 1.1), 'man': P({'hm_omega': .8, 'am_eric': .2}, 1.0, 1.05), 'elder': P({'hm_omega': .5, 'bm_george': .5}, .97, .9, breath=.045, rough=.15, old=1),
    'girl': P({'hf_alpha': .7, 'af_heart': .3}, 1.09, 1.08), 'wife': P({'hf_beta': .8, 'af_bella': .2}, 1.0, 1.05), 'granny': P({'hf_beta': .5, 'bf_emma': .5}, .90, .9, breath=.045, rough=.12, old=1),
    'chola': P({'hm_psi': .6, 'am_onyx': .4}, .92, 1.0, 1.68, .15, grave=.2), 'cholab': P({'hm_psi': .7, 'am_michael': .3}, 1.04, 1.08, 1.71, .15),
    'ghor': P({'bm_george': .55, 'hm_omega': .45}, .89, .92, 1.63, .06, .01, grave=.5), 'lancer': P({'im_nicola': .5, 'hm_omega': .5}, .96, 1.1, 1.68, .22), 'bowman': P({'bm_fable': .5, 'hm_psi': .5}, 1.06, 1.14, 1.68, .1),
    'alexander': P({'em_alex': .6, 'am_michael': .4}, .97, .97, 1.65, .06, .01, grave=.2), 'companion': P({'em_alex': .8, 'am_fenrir': .2}, 1.03, 1.12, 1.71, .15), 'phalanx': P({'em_alex': .5, 'am_onyx': .5}, .90, 1.02, 1.68, .28, .04),
    'savar': P({'hm_psi': .5, 'bm_george': .5}, .98, 1.12, 1.71, .14), 'matchlock': P({'hm_psi': .5, 'am_adam': .5}, 1.0, 1.02, 1.68, .32, .05), 'gunner': P({'hm_omega': .6, 'bm_daniel': .4}, .91, .95, 1.71, .22, .04, .3)}
NORTH, VILLAGE = ['guard', 'spear', 'sword', 'archer', 'rider', 'mahout'], ['boy', 'man', 'elder', 'girl', 'wife', 'granny']
SOLDIER = ['hukm', 'kyahukm', 'hazirhun', 'johukm', 'chaltehain', 'abhichale', 'maro', 'aagebadho', 'hamla']
SPEAK = [  # who, says what, how many takes of each
    (NORTH, ['kim', 'ajna', 'karyam', 'gacchami', 'tishtha', 'abhidravata', 'grihnita', 'jahi'], 2), (['king'], ['gacchami', 'tishtha', 'abhidravata', 'grihnita', 'jahi'], 2),
    (VILLAGE, ['kim', 'ajna', 'karyam', 'gacchami', 'karomi', 'anayami', 'racayami', 'karishyami'], 1),
    (['chola', 'cholab'], ['enna', 'anai', 'celvom', 'nandru', 'avvare', 'edu', 'vidu'], 2),
    (['lancer', 'bowman', 'savar'], ['farman', 'amade', 'baram', 'ravim', 'kunam', 'gir', 'bikoshid'], 2), (['ghor'], ['baram', 'ravim', 'kunam', 'gir', 'bikoshid'], 2),
    (['companion', 'phalanx'], ['keleue', 'tidei', 'iomen', 'estai', 'poiesomen', 'alala', 'eleleu'], 2), (['alexander'], ['iomen', 'estai', 'poiesomen', 'alala', 'eleleu'], 2),
    (NORTH, ['astu', 'yathajna', 'praharata'], 2), (['king'], ['astu', 'yathajna', 'praharata'], 2), (VILLAGE, ['astu', 'yathajna'], 1),
    (NORTH, SOLDIER, 1), (['matchlock', 'gunner'], SOLDIER, 2), (['king'], ['chalo', 'taiyar', 'meresath', 'maro', 'aagebadho', 'hamla'], 2),
    (VILLAGE, ['hukm', 'kahiye', 'kyakarna', 'johukm', 'thikhai', 'chaltehain', 'jiabhi', 'banate', 'banjaega'], 1), (['boy', 'man', 'elder'], ['jatahun', 'latahun', 'kartahun'], 1), (['girl', 'wife', 'granny'], ['jatihun', 'latihun', 'kartihun'], 1)]
CROWD = {w: NORTH for w in ('tishtha', 'abhidravata', 'grihnita', 'praharata', 'jahi')} | {w: ['matchlock', 'gunner', 'spear', 'sword', 'guard', 'archer'] for w in ('maro', 'aagebadho', 'hamla')} \
    | {w: ['chola', 'cholab'] for w in ('edu', 'vidu')} | {w: ['lancer', 'bowman', 'ghor', 'savar'] for w in ('gir', 'bikoshid')} | {w: ['companion', 'phalanx', 'alexander'] for w in ('alala', 'eleleu')}
SHAPES = [0, 14, 28, 45]  # the model keeps one manner of speaking for each length of text; asking for a longer one gives another melody
low = lambda f, k=2: butter(k, f, fs=SR, output='sos')
high = lambda f, k=2: butter(k, f, 'high', fs=SR, output='sos')
band = lambda a, b, k=1: butter(k, [a, b], 'band', fs=SR, output='sos')


class Mouth:
    """The speech model."""
    def __init__(self, src):
        self.vocab = json.load(open(os.path.join(src, 'config.json')))['vocab']; self.voices = np.load(os.path.join(src, 'voices-v1.0.bin'))
        o = ort.SessionOptions(); o.intra_op_num_threads = 1; self.net = ort.InferenceSession(os.path.join(src, 'kokoro-v1.0.onnx'), o)

    def say(self, ipa, mix, pace, shape=0, native=False):
        """native: the throat stays that of the mixed voice (first half of the style), but melody and timing (second half) come from its Hindi speaker alone, so that no foreign accent is left."""
        ipa = unicodedata.normalize('NFD', ipa)  # the model knows a nasal vowel as the vowel and a tilde
        bars = ipa.count('|'); t = [self.vocab[c] for c in ipa.replace('|', '')]; style = sum(k * self.voices[v][min(len(t) + shape, 500)] for v, k in mix.items()).astype(np.float32).reshape(1, -1)
        if native: h = {v: k for v, k in mix.items() if v[0] == 'h'} or {'hm_psi': 1}; style[0, 128:] = sum(k * self.voices[v][min(len(t) + shape, 500)].ravel()[128:] for v, k in h.items()) / sum(h.values())
        a = self.net.run(None, {'tokens': np.array([[0, *t, 0]], np.int64), 'style': style, 'speed': np.array([pace], np.float32)})[0].ravel().astype(float)
        first = ipa.split('|')[bars > 1].strip('ˈˌ ')[0]  # the model hums a little before a t or k
        return trim(alone(a, bars > 1, not ipa.endswith('|')) if bars else a, start=.035 if first in 'tdkɡbpʧʤʈcɟ' else .02 if first in 'hʋvɾmns' else .012)


def alone(a, lead, tail):
    """Said alone, some words come out with a false sound: a or long a at the end drifts into i (tathai for tatha), and a vowel grows before a
    short first syllable (intatha). In company they are said rightly, so short helping words are spoken before and after, and cut off here
    where the mouth is shut. In WORDS the bars mark the cuts: 'before| word| after', or 'word| after'."""
    e = np.sqrt(np.convolve(a * a, np.ones(240) / 240, 'same')); v = np.concatenate([[0], (e > .13 * e.max()).astype(int), [0]]); on, off = np.flatnonzero(np.diff(v) == 1), np.flatnonzero(np.diff(v) == -1)
    runs = [q for q in zip(on, off) if q[1] - q[0] > .045 * SR]
    if len(runs) < 2 + lead: return a
    b = a.copy(); k = max(runs[-2][1] - 200, 4000) if tail else len(a); b = b[:k]
    if tail: b[-3000:] *= np.cos(np.linspace(0, np.pi / 2, 3000)) ** 1.5
    if lead: q = (runs[0][1] + 2 * runs[1][0]) // 3; b = b[q:]; b[:200] *= np.linspace(0, 1, 200)
    return b


def trim(a, start=.008, floor=.008, before=.018, after=.09):
    """Cut the silence, never the word: breathy beginnings (h, bh) are soft, so the threshold is low and some air is left before them."""
    loud = np.sqrt(np.convolve(a * a, np.ones(240) / 240, 'same')); first = np.flatnonzero(loud > loud.max() * start); on = np.flatnonzero(loud > loud.max() * floor)
    return a[max(0, first[0] - int(before * SR)):on[-1] + int(after * SR)]


def slow_noise(n, r, per_second):
    """A wandering value, as hands and throats wander: never steady, never jumping."""
    k = max(4, int(n / SR * per_second) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.standard_normal(k))


def person(a, p, r, sway=.010):
    """Give the voice its body: run it faster or slower (smaller or larger throat), let the pitch sway a little, shake it with age."""
    n = int(len(a) / p['body']); t = np.arange(n) / SR
    speed = p['body'] * (1 + sway * slow_noise(n, r, 5) + p['old'] * .016 * np.sin(2 * np.pi * 5.3 * t + r.uniform(0, 6)))
    if p['grave']: speed *= np.interp(np.linspace(0, 1, n), [0, .35, 1], [1 + .02 * p['grave'], 1, 1 - .10 * p['grave']])  # the word sinks to its end: a decision, no question
    where = np.cumsum(speed) - speed[0]; y = np.interp(where[where < len(a) - 1], np.arange(len(a)), a); t = np.arange(len(y)) / SR
    return y * (1 - p['old'] * .16 * (.5 + .5 * np.sin(2 * np.pi * 5.3 * t)))


def rasp(y, r, much, breath):
    """A worn throat: some beats of the voice weaker than others, irregularly, and air that rides on the voice."""
    hold = np.sqrt(np.maximum(1e-9, sosfiltfilt(low(25, 1), y * y).clip(0))); body = sosfilt(band(900, 5500), y)
    y = y + much * .40 * (np.tanh(3.2 * body / np.abs(body).max()) * np.abs(body).max() * .55 - body * .3)
    y = y * (1 - much * .25 * np.clip(slow_noise(len(y), r, 75), -1.2, 1.2) * .6)
    return y + breath * sosfilt(band(1400, 7000), r.standard_normal(len(y))) * hold * 1.6


def level(y, squeeze=.3):
    """Soft ends stay clear among blows: quiet parts are lifted a little, slowly enough to leave the word its own shape."""
    env = np.sqrt(np.maximum(1e-9, sosfiltfilt(low(14, 1), y * y).clip(0))); return y * (np.maximum(env / env.max(), .1)) ** -squeeze


def speak(a, p, r):
    y = sosfilt(high(75), person(a, p, r)); y /= np.abs(y).max()
    y = y + .10 * sosfilt(low(260, 1), y) + (.12 + .4 * p['grave']) * sosfilt(band(90, 220), y) + .30 * sosfilt(band(1800, 4500), y)
    return level(rasp(y, r, p['rough'] * .7, p['breath']), .28)


def steady(f0, power, gap=10, crumb=8):
    """A held vowel must not break into clicks: short holes in the voice are bridged (not the closure of a t or p, where the mouth is shut), crumbs of voice after the end are dropped."""
    f = f0.copy(); v = np.concatenate([[0], (f > 0).astype(int), [0]]); on, off = np.flatnonzero(np.diff(v) == 1), np.flatnonzero(np.diff(v) == -1)
    for a, b in zip(off[:-1], on[1:]):
        if b - a <= gap and power[a:b].min() > .3 * min(power[a - 1], power[b]): f[a:b] = np.interp(np.arange(a, b), [a - 1, b], [f[a - 1], f[b]])
    v = np.concatenate([[0], (f > 0).astype(int), [0]]); on, off = np.flatnonzero(np.diff(v) == 1), np.flatnonzero(np.diff(v) == -1)
    for a, b in zip(on, off):
        if b - a < crumb: f[a:b] = 0
    return f


def beats(a, f0, hop=.005):
    """Where each beat of the voice lies (the strongest point of every period); in the soundless and hissing parts simply every 5 ms."""
    out, t, y = [], 0, sosfiltfilt(low(900, 1), a); before = 0
    while t < len(a) - 1:
        f = f0[min(len(f0) - 1, int(t / SR / hop))]
        if f <= 0: out.append((t, int(hop * SR), 0)); t += int(hop * SR); before = 0; continue
        n = int(SR / f)
        if not before: q = t + int(np.argmax(y[t:t + n]))  # the first beat: the highest peak within one period
        else:
            last = out[-1][0]; w = int(n * .18); best = None; ref = a[max(0, last - n // 2):last + n // 2]
            for q0 in range(last + n - w, last + n + w + 1, 2):
                c = a[max(0, q0 - n // 2):q0 + n // 2]; k = min(len(ref), len(c))
                if k < n // 2: break
                v = (ref[:k] * c[:k]).sum() / (np.sqrt((c[:k] ** 2).sum()) + 1e-9)
                if best is None or v > best[0]: best = (v, q0)
            q = best[1] if best else last + n
        out.append((q, n, 1)); before = 1; t = q + int(n * .82)
    return out


def sing(a, f0, new_f, stretch):
    """Another melody for the same voice: its beats are laid down closer together, each one untouched, so that throat, tongue and consonants stay
    as they were spoken (the method is called PSOLA). new_f: pitch wanted at each frame; stretch: (moments of the new sound, moments of the old), 0 to 1."""
    b = beats(a, f0); at = np.array([q[0] for q in b]); total = int(len(a) * stretch[2]); out, u = np.zeros(total + SR // 5), 0.
    while u < total - 1:
        x = np.interp(u / total, stretch[0], stretch[1]) * len(a); k = int(np.argmin(np.abs(at - x))); q, n, voiced = b[k]
        step = SR / max(60, new_f[min(len(new_f) - 1, int(q / SR / .005))]) if voiced else n
        h = int(n if voiced else n); w = np.hanning(2 * h + 1) * (min(1.25, (step / n) ** .5) if voiced else 1); l, m = max(0, q - h), min(len(a), q + h + 1); o = int(u) - (q - l)
        g = a[l:m] * w[h - (q - l):h - (q - l) + m - l]; s0 = max(0, -o); e = min(len(g), len(out) - o); out[o + s0:o + e] += g[s0:e]; u += step
    return out[:total]


def shout(a, p, r):
    """A shout is not loud speech. It is higher, the melody swings wider, the mouth is open (more strength from 1 to 3.5 kHz, less below), the
    consonants are thrown out hard, the last vowel is held and falls away as the breath ends. A fifth of the climb is done by tape speed, the rest by new melody."""
    tape = min(1.10, p['lift'] ** .2); f0, t = pw.harvest(a, SR, f0_floor=60, f0_ceil=420); f0 = steady(pw.stonemask(a, f0, t, SR), np.interp(t * SR, np.arange(len(a)), np.convolve(a * a, np.ones(240) / 240, 'same')))
    n = min(len(f0), np.flatnonzero(f0 > 0)[-1] + 13); a = a[:int(n * .005 * SR)]; f0 = f0[:n]; a[-1200:] *= np.linspace(1, 0, 1200) ** 1.5  # every cry ends in a voiced sound: what creaks after it is cut
    n = len(f0); mid = np.median(f0[f0 > 0]); k = np.linspace(0, 1, n); bend = np.interp(k, [0, .3, .62, .85, 1], [.95, 1.09, 1.08, 1.0, .80])
    f = mid * (np.maximum(f0, 1) / mid) ** .85 * p['lift'] / tape * bend * np.exp(.018 * slow_noise(n, r, 30))
    last = np.flatnonzero(f0 > 0)[-1] / n; y = sing(a, f0, f, ([0, .62, .9, 1], [0, .70, last * .97, 1], 1.14))
    y = sosfilt(high(140), person(y, dict(p, body=p['body'] * tape, grave=0), r, .008)); y /= np.abs(y).max()
    y = y + 1.1 * sosfilt(band(900, 3600), y) + .5 * sosfilt(band(2200, 5000), y) - .25 * sosfilt(low(350, 1), y)
    if p.get('open'): y = y + p['open'] * sosfilt(band(480, 900), y) - .3 * sosfilt(low(330, 1), y)  # who shouts opens the mouth; without this 'maaro' was heard as 'maaru'
    y = level(rasp(y, r, .08 + p['rough'], .01 + p['breath'] * .6), .22)
    return np.tanh(1.5 * y / np.abs(y).max())


def ground(y, r, wet, far=0):
    """Out of doors: no hall. The earth throws the voice back at once, a wall or a line of trees a little later and softer, and that is all."""
    n = int(SR * (.16 + .2 * far)); h = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 30 / (1 + 1.5 * far)); h[:int(.012 * SR)] = 0; h = sosfilt(band(300, 3200, 2), h); h /= np.sqrt((h ** 2).sum())
    out = np.concatenate([y, np.zeros(n)]); d = int(.0042 * SR); out[d:d + len(y)] += .12 * sosfilt(low(2500, 1), y); out[:len(y) + n - 1] += wet * fftconvolve(y, h)
    if far: out = sosfilt(low(5200 - 1800 * far, 1), out)
    return out


def crowd(men, r, count=13):
    """A line of men: they begin together but not at once, nobody exactly like another, the near ones clear and the far ones dull and late, a few
    of the last still shouting when the first have ended."""
    out = np.zeros(int(max(map(len, men)) * 1.2 + SR * 1.5))
    for q in range(count):
        y = men[q % len(men)]; y = np.interp(np.arange(0, len(y) - 1, r.uniform(.90, 1.10)), np.arange(len(y)), y); far = q / count; y = ground(y, r, .05 + .4 * far, far)
        at = int((0 if q == 0 else r.uniform(.02, .16 + .55 * far)) * SR); m = min(len(y), len(out) - at); out[at:at + m] += y[:m] * (1 - .62 * far)
    return out


def loudness(y):
    """How loud it is to the ear (weighted as in ITU-R BS.1770), over the parts where the voice sounds."""
    w = sosfilt(high(60), y); w = w + .58 * sosfilt(high(1700, 1), w); e = np.convolve(w * w, np.ones(2400) / 2400, 'same'); return 10 * np.log10(e[e > e.max() * .1].mean())


def finish(y, want=-13.3):
    y = y - y.mean(); on = np.abs(y); end = np.flatnonzero(np.sqrt(np.convolve(y * y, np.ones(480) / 480, 'same')) > 10 ** (-40 / 20) * on.max())[-1]; y = y[:end + 1]; k = min(len(y) // 4, int(.07 * SR)); y[-k:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, k)); y[:96] *= np.linspace(0, 1, 96)
    for _ in range(3):
        y = y * 10 ** ((want - loudness(y)) / 20); top = .5; y = np.where(np.abs(y) > top, np.sign(y) * (top + .3 * np.tanh((np.abs(y) - top) / .3)), y)
    return y


def save(name, y, out=OUT):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '40k', '-cutoff', '9000', '-map_metadata', '-1', '-id3v2_version', '0', os.path.join(out, name + '.mp3')], input=y.astype('<f4').tobytes(), check=True)


def make(mouth, word, who, take, dry=False):
    """take: [which spelling, which manner, pace]"""
    p, (ipa, shape, pace) = PERSONS[who], take; r = np.random.default_rng(zlib.crc32(f'{word}{who}{ipa}{shape}{pace}'.encode()))
    a = mouth.say(WORDS[word][ipa % len(WORDS[word])], p['mix'], p['pace'] * pace * HELD.get(word, 1) / p['body'] ** .8, SHAPES[shape], word in HINDI or word in HINDI_CRIES)
    if word in LONGER: f0, _ = pw.harvest(a, SR, f0_floor=60, f0_ceil=420); a = sing(a, f0, f0, ([0, 1], [0, 1], LONGER[word]))
    if word in HINDI_CRIES: p = dict(p, lift=p['lift'] * .84, open=.8)  # a little lower, or the o turns into u
    y = (shout if word in CRIES else speak)(a, p, r)
    return y if dry else finish(ground(y, r, .045 if word in CRIES else .02))


if __name__ == '__main__':
    mouth, want, takes = Mouth(sys.argv[1]), sys.argv[2:], json.load(open(os.path.join(HERE, 'takes.json'))); os.makedirs(OUT, exist_ok=True)
    for key, chosen in takes.items():
        word, who = key.split('_')
        if want and word not in want and key not in want: continue
        for n, take in enumerate(chosen): save(f'{key}{n}', make(mouth, word, who, take))
        print(key, flush=True)
    for word, men in CROWD.items():
        if want and word not in want: continue
        pool = [make(mouth, word, m, t, True) for m in men for t in takes[f'{word}_{m}']]
        for n in (0, 1): r = np.random.default_rng(n + len(word)); save(f'{word}_all{n}', finish(crowd([pool[i] for i in r.permutation(len(pool))], r), -14))
        print(word, 'all', flush=True)
