// What soldiers shout when they fall upon the enemy and what people answer when they are sent, each in the tongue its poems were written in:
// Sanskrit for the kingdoms of the north, Tamil for the Cholas, Persian for the Ghurids, Greek for the Macedonians; in the Shahi Age the
// north speaks Hindavi and its horsemen of the court Persian. Words, meanings and sources: docs/eras.md. The voices are made by tools/voice/shout.py. No cry names a god.
// They are only heard, never written on the screen (the owner's wish).
import { strength } from './volume.js';
import { stamped } from './fresh.js';
import { woman } from './data.js';
import { ROOM } from './audio.js';
import { sizeOf, unpack } from './tune.js';
import { said } from './access.js';

// cry: in battle; ask: when a group is chosen; go: when sent; gather, build: when given work.
const TONGUES = {
  north: { cry: ['abhidravata', 'tishtha', 'praharata', 'grihnita', 'jahi'], ask: ['kim', 'ajna', 'karyam'], go: ['gacchami', 'astu', 'yathajna'], gather: ['karomi', 'anayami', 'astu'], build: ['racayami', 'karishyami', 'yathajna'] },
  hindavi: { cry: ['maro', 'aagebadho', 'hamla'], ask: ['hukm', 'kyahukm', 'hazirhun'], go: ['johukm', 'chaltehain', 'abhichale'] },
  // the village: a man says 'jaata hoon', a woman 'jaati hoon'
  gaonman: { ask: ['hukm', 'kahiye', 'kyakarna'], go: ['jatahun', 'thikhai', 'chaltehain', 'johukm'], gather: ['latahun', 'kartahun', 'jiabhi', 'thikhai'], build: ['banate', 'kartahun', 'banjaega', 'jiabhi'] },
  gaonwoman: { ask: ['hukm', 'kahiye', 'kyakarna'], go: ['jatihun', 'thikhai', 'chaltehain', 'johukm'], gather: ['latihun', 'kartihun', 'jiabhi', 'thikhai'], build: ['banate', 'kartihun', 'banjaega', 'jiabhi'] },
  tamil: { cry: ['edu', 'vidu'], ask: ['enna', 'anai'], go: ['celvom', 'nandru', 'avvare'] },
  persian: { cry: ['gir', 'bikoshid'], ask: ['farman', 'amade'], go: ['baram', 'ravim', 'kunam'] },
  ruler: { cry: ['maro', 'aagebadho', 'hamla'], go: ['chalo', 'aagebadho', 'taiyar', 'meresath'] }, // the same Hindavi, but a king does not say 'as you order': he speaks to his men
  lord: { go: ['chaltehain', 'thikhai'] }, // lords and ladies whose voice is that of an elder or a wife of the village: they too do not say 'as you order'
  lady: { go: ['jatihun', 'banjaega'] },
  greek: { cry: ['alala', 'eleleu'], ask: ['keleue', 'tidei'], go: ['iomen', 'estai', 'poiesomen'] },
};
// Words that the voice of one person does not say clearly are left to the others (checked by two speech recognisers); and a king asks for no orders and says 'as you command' to nobody.
const UNSAID = { yathajna: ['king'], ajna: ['king'], astu: ['elder', 'girl'], hukm: ['mahout', 'gunner', 'girl'], johukm: ['granny'], thikhai: ['wife', 'granny'], chaltehain: ['wife'], banate: ['wife', 'granny'] };
const wordsOf = (tongue, kind, p) => (TONGUES[tongue][kind] || []).filter((w) => !UNSAID[w]?.includes(p));
// Who lends each kind of unit its voice, and what that person speaks if not the tongue of the north. Kings have a voice of their own.
const PERSON = {
  spearman: 'spear', ownmavala: 'sword', ownmaratha: 'rider', ownafghan: 'lancer', ownmalwa: 'lancer', owngujarat: 'savar', ownmewati: 'rider', owncamelgun: 'gunner', longbowman: 'archer', javelin: 'archer', vaidya: 'elder', khandait: 'sword', pattabaz: 'guard', rocketman: 'gunner', surjanhada: 'guard', swordsman: 'sword', guardsman: 'guard', archer: 'archer', scout: 'rider', horseman: 'rider', rajput: 'rider', chariot: 'rider', prince: 'rider', elephant: 'mahout', warelephant: 'mahout',
  muizz: 'ghor', pulakeshin: 'king', naiki: 'wife', kelhana: 'rider', kirtipala: 'rider', dharavarsha: 'archer', ghuridlancer: 'lancer', ghuridarcher: 'bowman', alexander: 'alexander', companion: 'companion', phalangite: 'phalanx', savar: 'savar', matchlockman: 'matchlock', cannon: 'gunner',
  ram: 'man', thrower: 'man', mahashila: 'man', rathamusala: 'rider', siegegun: 'gunner', mughalhorse: 'savar', mughalbow: 'savar', hakimkhan: 'savar', mujahidbeg: 'savar', mewarhorse: 'rider', bhil: 'archer', ranapunja: 'archer', amarsingh: 'rider', jhala: 'guard', jaimal: 'sword', patta: 'rider',
  jagannath: 'sword', mansingh: 'guard', bhamashah: 'elder', shivaji: 'king', kanhoji: 'guard', moropant: 'sword', netaji: 'rider', fazlkhan: 'savar', shivajirides: 'king', shaistakhan: 'elder', kartalabkhan: 'savar', tanaji: 'guard', suryaji: 'sword', udaybhan: 'guard', rustamzaman: 'savar', bajiprabhu: 'guard', firangoji: 'guard', murarbaji: 'guard', dilerkhan: 'savar', litter: 'man', stonethrower: 'man', hammira: 'king', virama: 'rider', muhammadshah: 'bowman', mongolguest: 'bowman', delhihorse: 'lancer', delhibow: 'bowman', ulughkhan: 'lancer', nusratkhan: 'lancer', jaja: 'guard', ratipala: 'guard', ranamalla: 'guard', alauddin: 'elder', sanga: 'king', lodihorse: 'lancer', ibrahimlodi: 'king', makhan: 'savar', farmuli: 'savar', maruf: 'savar', husain: 'elder', medini: 'rider', mahmudkhalji: 'king', malwaguard: 'savar', malwahorse: 'lancer', gujarathorse: 'savar', asafkhan: 'savar', hasankhan: 'savar', mewatihorse: 'lancer', abdulaziz: 'savar', chandbibi: 'wife', murad: 'savar', suhail: 'savar', rahim: 'elder', ajja: 'rider', babur: 'king', humayun: 'savar', mahdi: 'savar', mavala: 'sword', marathahorse: 'rider', bijapurhorse: 'savar', carter: 'man', supplycart: 'man',
};
const SPEAKS = { chola: 'tamil', cholab: 'tamil', ghor: 'persian', lancer: 'persian', bowman: 'persian', alexander: 'greek', companion: 'greek', phalanx: 'greek', savar: 'persian', matchlock: 'hindavi', gunner: 'hindavi' };
const MEN = ['boy', 'man', 'elder'], WOMEN = ['girl', 'wife', 'granny'], VILLAGE = [...MEN, ...WOMEN];
export const personOf = (u) => (u.type === 'villager' ? (woman(u) ? WOMEN : MEN)[(u.id >> 1) % 3] : u.type === 'cholaguard' ? (u.id % 2 ? 'chola' : 'cholab') : PERSON[u.type] || (u.def.hero ? 'king' : 'spear'));
// A battle of the campaigns is told with the buildings of the Kila Age and yet belongs to the time of guns when any of these stands in it.
const LATE = new Set(['matchlockman', 'savar', 'cannon', 'siegegun', 'mughalhorse', 'mughalbow', 'mewarhorse', 'pratap', 'shivaji', 'mavala', 'marathahorse', 'bijapurhorse']), known = new WeakSet();
const late = (g) => known.has(g) || Boolean(g.mission && g.ents.some((e) => LATE.has(e.type)) && known.add(g));
const tongueOf = (g, u, p) => SPEAKS[p] || (g.players[u.owner].age > 3 || late(g) ? (p === 'king' ? 'ruler' : !VILLAGE.includes(p) ? 'hindavi' : u.def.hero ? (MEN.includes(p) ? 'lord' : 'lady') : MEN.includes(p) ? 'gaonman' : 'gaonwoman') : 'north');
const takesOf = (p, tongue) => (VILLAGE.includes(p) || (tongue === 'hindavi' && !SPEAKS[p]) ? 1 : 2); // how many recordings there are of each word
const pitchOf = (u) => (u.def.hero ? 1 : 0.965 + (u.id * 7 % 10) / 130); // no two spearmen quite alike, and each always the same

const QUIET = 14, EACH = 11; // seconds without blows until the next clash opens with a roar; before one man shouts again
const AGAIN = 7; // seconds before one person says the same word again
const MANY = 3; // cries of single men sounding at once: more would be a wall of noise
const LOUD = { answer: 0.85, cry: 1.02, roar: 1.1, far: 0.35 };
const rank = (u) => (u.def.hero ? 1e6 : 0) + u.def.hp * (u.def.atk || 0); // kings first, then the strongest; among equals anyone
const first = (a) => a.map((u) => [rank(u) + Math.random(), u]).reduce((m, q) => (!m || q[0] > m[0] ? q : m), null)?.[1] || null;
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const now = () => performance.now() / 1000;

export class Cries {
  constructor(audio) { this.audio = audio; this.bufs = new Map(); this.files = new Map(); this.weight = 0; (audio.others ||= []).push(() => this.weight); this.begin(); }
  begin() { this.men = new Map(); this.full = 300; this.side = {}; this.said = new Map(); this.fresh = new Map(); this.sounding = []; this.told = -9; this.turn = 0; this.lastWord = ''; }
  // The words heard last stay unpacked, as many as there is room for; of the others only the file is kept (15 KB), from which a word is back within some thousandths of a second.
  load(name) {
    let q = this.bufs.get(name); if (q) { this.bufs.delete(name); this.bufs.set(name, q); return q; }
    if (!this.files.has(name)) { const f = fetch(stamped(`assets/voice/${name}.mp3`)).then((r) => { if (!r.ok) throw new Error(name); return r.arrayBuffer(); }); f.catch(() => this.files.delete(name)); this.files.set(name, f); }
    q = this.files.get(name).then((b) => unpack(this.audio.ctx, b.slice(0))).then((b) => { q.size = sizeOf(b); this.weight += q.size; this.trim(); return b; }).catch(() => null); this.bufs.set(name, q);
    return q;
  }
  trim() { for (const [k, q] of this.bufs) { if (this.weight <= ROOM.voices * 2 ** 20) return; if (q.size) { this.weight -= q.size; this.bufs.delete(k); } } }
  // Whoever is chosen will be sent in a moment: have those words ready, one after another, so that the answer comes with the click.
  async ready(p, tongue, kinds) {
    if (!this.audio.ctx || this.audio.muted) return;
    for (const k of kinds) for (const w of wordsOf(tongue, k, p)) for (let n = 0; n < takesOf(p, tongue); n++) await this.load(`${w}_${p}${n}`);
  }
  // A word this person has not said just now, and another than the last one heard; nothing if everything was said a moment ago.
  word(u, of, last) {
    const mind = this.said.get(u.id) || {}, t = now(), free = of.filter((w) => t - (mind[w] ?? -99) > AGAIN), other = free.filter((w) => w !== last), w = pick(other.length ? other : free);
    if (w) { mind[w] = t; this.said.set(u.id, mind); } return w;
  }
  // Of the recordings of a word the one not heard last.
  take(w, p, many) { const k = `${w}_${p}`, n = many < 2 ? 0 : this.fresh.has(k) ? 1 - this.fresh.get(k) : Math.floor(Math.random() * 2); this.fresh.set(k, n); return k + n; }
  // A blow or a shot by the unit with this id. The first of a fight brings a roar from the whole line, later ones a voice here and there;
  // in a great battle also voices from further back, two or three at a time and softer.
  blow(g, id) {
    const u = g.byId.get(id); if (!u || u.kind !== 'unit' || VILLAGE.includes(personOf(u))) return;
    this.forget(g); const s = this.sideOf(u), t = g.time, fresh = t - s.blow > QUIET; s.blow = t; s.fighters.set(id, t);
    const near = () => g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === u.owner && e.type !== 'villager' && Math.hypot(e.x - u.x, e.y - u.y) < 7).length >= 5;
    if (fresh) { this.cry(g, u, near()); return; }
    if (t - s.cry < s.wait) return;
    for (const [k, at] of s.fighters) if (t - at > 5) s.fighters.delete(k);
    const many = s.fighters.size;
    if (many >= 8 && t - s.roar > 26 && Math.random() < 0.25 && near()) { this.cry(g, u, true); return; }
    if (t - (this.men.get(id) ?? -99) < EACH || Math.random() > 0.3) return;
    this.cry(g, u, false); if (many >= 8 && Math.random() < 0.55) this.further(g, u, s, many);
  }
  sideOf(u) { return this.side[u.owner] || (this.side[u.owner] = { blow: -99, cry: -99, roar: -99, wait: 0, fighters: new Map() }); }
  // In a long match thousands fall: nothing is kept of them. Looked through only when the list has grown to twice what was left of it.
  forget(g) { if (this.men.size < this.full) return; for (const k of this.men.keys()) if (!g.byId.has(k)) { this.men.delete(k); this.said.delete(k); } this.full = Math.max(300, this.men.size * 2); }
  further(g, u, s, many) {
    const others = [...s.fighters.keys()].map((k) => g.byId.get(k)).filter((e) => e && !e.dead && e !== u && g.time - (this.men.get(e.id) ?? -99) >= EACH).sort(() => Math.random() - 0.5).slice(0, many >= 16 ? 2 : 1);
    others.forEach((e, k) => { this.men.set(e.id, g.time); setTimeout(() => { if (!e.dead && !g.over && this.side[e.owner] === s) this.cry(g, e, false, true); }, 260 + k * 330 + Math.random() * 240); });
  }
  // The player chose a group ('ask') or sent units ('go', 'work', 'fight'): the highest in rank answers for all. One man chosen alone says
  // nothing, and a king asks nobody for orders: his first man does. An order cuts short the answer to a choice.
  answer(g, units, what) {
    const all = units.filter((u) => u.kind === 'unit' && u.owner === 0), ask = what === 'ask', u = first(ask ? all.filter((q) => !q.def.hero) : all), t = now();
    if (!u) return;
    const p = personOf(u), tongue = tongueOf(g, u, p), of = TONGUES[tongue], say = (k) => wordsOf(tongue, k, p);
    if (ask) { const boss = first(all), q = personOf(boss), l = tongueOf(g, boss, q); this.ready(q, l, boss.type === 'villager' ? ['go', 'gather', 'build'] : VILLAGE.includes(q) ? ['go'] : ['go', 'cry']); if (all.length < 2) return; }
    if (what === 'fight' && this.audio.vol.cries && !VILLAGE.includes(p)) { if (g.time - this.sideOf(u).cry > 2.5) { this.hush(); this.cry(g, u, false); } return; }
    if (t - this.told < (ask ? 1.3 : this.asked ? 0 : 0.7)) return; // an order always answers over a click
    if (what === 'work') what = !VILLAGE.includes(p) ? 'go' : u.order && u.order.t === 'build' ? 'build' : 'gather';
    const w = this.word(u, say(of[what] ? what : 'go'), this.lastWord); if (!w) return;
    said(w, u.type === 'villager' ? 'Villager' : u.def.name); this.lastWord = w; this.told = t; this.asked = ask; this.hush(); const turn = this.turn;
    this.voice(this.take(w, p, takesOf(p, tongue)), undefined, 0, LOUD.answer, pitchOf(u)).then((s) => { if (turn === this.turn) this.talk = s; else if (s) s.stop(); }); // unless something else was said meanwhile
  }
  hush() { this.turn++; if (this.talk) try { this.talk.stop(); } catch (e) { /* it has ended */ } this.talk = null; }
  cry(g, u, all, far = false) {
    if (!this.audio.vol.cries) return; // the player wants no shouting (js/volume.js)
    const s = this.sideOf(u), p = personOf(u), tongue = tongueOf(g, u, p); this.sounding = this.sounding.filter((end) => end > now());
    if (!all && this.sounding.length >= MANY) return;
    const w = this.word(u, all ? TONGUES[tongue].cry : wordsOf(tongue, 'cry', p), s.word); if (!w) return;
    s.word = w; if (!far) { s.cry = g.time; s.wait = 2.2 + Math.random() * 2.8; } if (all) s.roar = g.time; this.men.set(u.id, g.time); this.sounding.push(now() + (all ? 1.8 : 1.1));
    this.voice(all ? this.take(w, 'all', 2) : this.take(w, p, takesOf(p, tongue)), u.x, u.y, all ? LOUD.roar : far ? LOUD.far : LOUD.cry, all ? 1 : pitchOf(u), far);
  }
  async voice(name, x, y, vol, rate, far = false, part = x === undefined ? 'answer' : 'cries') {
    const a = this.audio; vol *= strength(a.vol[part]); if (!a.ctx || a.muted || !vol) return;
    const asked = performance.now(), b = await this.load(name); if (!b || a.muted || performance.now() - asked > (x === undefined ? 1200 : 600)) return; // too late to fit the click or the blow
    const [h, v, near] = a.ear && x !== undefined ? a.ear(x, y) : [0, 0, 1], off = Math.max(0, Math.hypot(h, v) - 0.75); vol *= Math.exp(-off * 1.9) * near; if (vol < 0.03) return;
    const c = a.ctx, s = c.createBufferSource(), k = c.createGain(); s.buffer = b; s.playbackRate.value = rate; k.gain.value = vol; let end = k;
    if (far || off > 0.1) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = far ? 2300 : Math.max(1400, 7000 * Math.exp(-off * 2)); s.connect(f); f.connect(k); } else s.connect(k); // air takes the sharpness from a far voice
    if (c.createStereoPanner && x !== undefined) { const p = c.createStereoPanner(); p.pan.value = Math.max(-0.7, Math.min(0.7, h * 0.6)); k.connect(p); end = p; }
    end.connect(a.out); s.start(); return s;
  }
}
