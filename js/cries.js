// What soldiers shout when they fall upon the enemy, each people in the tongue its battle poems were written in: Sanskrit for the kingdoms
// of the north, Tamil for the Cholas, Persian for the Ghurids, Greek for the Macedonians. Words, meanings and sources: docs/eras.md.
// The voices are made by tools/voice/shout.py. No cry names a god.
// They are only heard, never written on the screen (the owner's wish).
import { woman } from './data.js';

const TONGUES = { north: ['abhidravata', 'tishtha', 'hata', 'grihnita'], tamil: ['edu', 'vidu'], persian: ['gir'], greek: ['alala', 'eleleu'] };
// What they answer, speaking: when they are chosen, when they are sent somewhere, when they are given work.
const ANSWERS = {
  north: { ask: ['kim', 'ajna'], go: ['gacchami', 'tatha'], work: ['karomi', 'tatha'] }, tamil: { ask: ['enna'], go: ['celvom', 'nandru'] },
  persian: { ask: ['farman'], go: ['baram', 'ravim'] }, greek: { ask: ['keleue', 'tidei'], go: ['iomen', 'estai'] },
};
const SPEAKS = { cholaguard: 'tamil', ghuridarcher: 'persian', ghuridlancer: 'persian', muizz: 'persian', mughalhorse: 'persian', mughalbow: 'persian', mujahidbeg: 'persian', hakimkhan: 'persian', phalangite: 'greek', companion: 'greek', alexander: 'greek' };
const QUIET = 14, EACH = 11; // seconds without blows until the next clash opens with a roar; before one man shouts again
const rank = (u) => (u.def.hero ? 1e6 : 0) + u.def.hp * (u.def.atk || 0); // kings first, then the strongest; among equals anyone
const first = (a) => a.map((u) => [rank(u) + Math.random(), u]).reduce((m, q) => (!m || q[0] > m[0] ? q : m), null)?.[1] || null;
const voiceOf = (u) => (woman(u) ? 4 + (u.id >> 1) % 3 : u.def.hero && u.type !== 'prince' ? 0 : 1 + u.id % 3); // kings have a voice of their own
const pick = (a) => a[Math.floor(Math.random() * a.length)];

export class Cries {
  constructor(audio) { this.audio = audio; this.bufs = new Map(); this.begin(); }
  begin() { this.men = new Map(); this.side = {}; this.told = this.turn = 0; this.lastWord = ''; }
  load(name) {
    if (!this.bufs.has(name)) this.bufs.set(name, fetch(`assets/voice/${name}.mp3`).then((r) => { if (!r.ok) throw new Error(name); return r.arrayBuffer(); }).then((b) => new Promise((ok, no) => this.audio.ctx.decodeAudioData(b, ok, no))).catch(() => null));
    return this.bufs.get(name);
  }
  // A blow or a shot by the unit with this id. The first of a fight brings a roar from the whole line, later ones a voice here and there.
  blow(g, id) {
    const u = g.byId.get(id); if (!u || u.kind !== 'unit' || u.type === 'villager' || u.def.cls === 'elephant') return;
    const s = this.side[u.owner] || (this.side[u.owner] = { blow: -99, cry: -99 }), t = g.time, fresh = t - s.blow > QUIET; s.blow = t;
    if (fresh) { this.cry(g, u, g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === u.owner && e.type !== 'villager' && Math.hypot(e.x - u.x, e.y - u.y) < 7).length >= 5); return; }
    if (t - s.cry < s.wait || t - (this.men.get(id) ?? -99) < EACH || Math.random() > 0.3) return;
    this.cry(g, u, false);
  }
  // The player chose a group ('ask') or sent units ('go', 'work', 'fight'): the highest in rank answers for all. One man chosen alone says
  // nothing, and a king asks nobody for orders: his first man does. An order cuts short the answer to a choice.
  answer(g, units, what) {
    const all = units.filter((u) => u.kind === 'unit' && u.owner === 0), ask = what === 'ask', u = first(ask ? all.filter((q) => !q.def.hero) : all), now = performance.now();
    if (!u || (ask && all.length < 2)) return;
    if (what === 'fight' && u.type !== 'villager') { if (g.time - ((this.side[0] || {}).cry ?? -99) > 2.5) { this.hush(); this.cry(g, u, false); } return; }
    if (now - this.told < (ask ? 1300 : this.asked ? 0 : 700)) return; // an order always answers over a click
    const of = ANSWERS[SPEAKS[u.type] || 'north'], a = of[what] || of.go, some = a.filter((w) => w !== this.lastWord), w = this.lastWord = pick(some.length ? some : a);
    this.told = now; this.asked = ask; this.hush(); const turn = this.turn; this.voice(w + voiceOf(u), undefined, 0, 0.5, 0.97 + (u.id * 7 % 10) / 150).then((s) => { if (turn === this.turn) this.talk = s; else if (s) s.stop(); }); // unless something else was said meanwhile
  }
  hush() { this.turn++; if (this.talk) try { this.talk.stop(); } catch (e) { /* it has ended */ } this.talk = null; }
  cry(g, u, all) {
    const s = this.side[u.owner] || (this.side[u.owner] = { blow: -99 }), of = TONGUES[SPEAKS[u.type] || 'north'], some = of.filter((w) => w !== s.word), w = pick(some.length ? some : of);
    s.word = w; s.cry = g.time; s.wait = 1.8 + Math.random() * 2.4; this.men.set(u.id, g.time);
    this.voice(all ? w + '_all' : w + voiceOf(u), u.x, u.y, all ? 0.95 : 0.6, all ? 1 : 0.95 + (u.id * 7 % 10) / 90);
  }
  async voice(name, x, y, vol, rate) {
    const a = this.audio; if (!a.ctx || a.muted) return;
    const asked = performance.now(), b = await this.load(name); if (!b || a.muted || performance.now() - asked > 600) return; // too late to fit the blow
    const [h, v, near] = a.ear && x !== undefined ? a.ear(x, y) : [0, 0, 1]; vol *= Math.exp(-Math.max(0, Math.hypot(h, v) - 0.75) * 1.9) * near; if (vol < 0.03) return;
    const c = a.ctx, s = c.createBufferSource(), k = c.createGain(); s.buffer = b; s.playbackRate.value = rate; k.gain.value = vol; s.connect(k);
    if (c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = Math.max(-0.7, Math.min(0.7, h * 0.6)); k.connect(p); p.connect(a.out); } else k.connect(a.out);
    s.start(); return s;
  }
}
