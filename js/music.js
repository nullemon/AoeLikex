// Chooses the music by what happens in the game and lets one piece melt into the next. Pieces: tools/music/compose.py (the older ones) and tools/sound/install.py (the recorded ones).
// Moods. title: before a match, the first of the OPENINGS every time the menu is reached, then the others in turn for whoever stays; calm: by the age of the realm, in a campaign with the tune of its
// legend first; tension: the enemy is near or has struck; battle: blows are falling; last: a fight in which one side is nearly beaten, or a wonder's count is running out; victory and defeat: once.
// Everything else is called by its own name: story_calm, story_sad, intro, credits and so on.
import { stamped } from './fresh.js';
import { find } from './campaigns.js';
import { Tune, Line, sizeOf, unpack } from './tune.js';
import { NEW } from './weight.js';

const DIR = 'assets/music/';
const OPENINGS = ['banners', 'tuskers', 'court', 'ganga', 'evening', 'ages']; // the owner's favourite first
const CALM = { 1: ['gram_1', 'start', 'gram_2', 'middle'], 2: ['nagar_1', 'middle', 'nagar_2'], 3: ['kila_1', 'middle', 'kila_2'], 4: ['shahi_1', 'middle', 'shahi_2'] };
const FIGHT = ['battle_1', 'battle', 'battle_2'];
// by the campaign or its house (js/campaigns.js), also those still to come
const TUNE = { pratap: 'rajput', prithviraj: 'rajput', mewar: 'rajput', shivaji: 'maratha', maratha: 'maratha', chola: 'south', vijayanagara: 'south' };
const SAD = new Set(['kalinga', 'tarain', 'mahoba', 'tarain2', 'haldighati']); // battles whose true story is a sad one
const ONCE = new Set(['victory', 'defeat', 'intro', 'credits', 'chapter_won', 'chapter_lost']);
const WAR = new Set(['battle', 'last']);
// How loud each mood is (LUFS); a piece is turned up or down to it by its own loudness in pieces.json.
const LOUD = { title: -20.5, calm: -26, tension: -26, battle: -25, last: -24, victory: -18.5, defeat: -20.5, chapter_won: -20, chapter_lost: -21, story_calm: -24, story_sad: -24, intro: -18.5, credits: -20.5, sign: -20, chosen: -22.5 };
const STAY = { calm: 20, tension: 12, battle: 16, last: 20 }; // seconds a mood is kept, so that the music does not jump about
const LONG = { calm: 150, battle: 100 }; // after so many seconds, at the end of the round, another piece of the same mood takes over
// What the player may choose on the page Sound (js/volume.js). '' is the game's own choice by what happens. A chosen piece goes round in the menu and in every match; the short signals, the end of a chapter,
// the stories and the films keep their own.
export const PIECES = [
  ['', 'As the game goes'], ['banners', 'Banners'], ['tuskers', 'Tuskers'], ['court', 'At Court'], ['ganga', 'By the Ganga'], ['evening', 'Evening'], ['ages', 'The Ages'], ['start', 'First Village'], ['middle', 'The Long Day'],
  ['rajput', 'The Rajputs'], ['maratha', 'The Marathas'], ['south', 'The South'], ['gram_1', 'Gram Age, 1'], ['gram_2', 'Gram Age, 2'], ['nagar_1', 'Nagar Age, 1'], ['nagar_2', 'Nagar Age, 2'], ['kila_1', 'Kila Age, 1'], ['kila_2', 'Kila Age, 2'],
  ['shahi_1', 'Shahi Age, 1'], ['shahi_2', 'Shahi Age, 2'], ['tension', 'The Enemy Is Near'], ['battle', 'Battle, 1'], ['battle_1', 'Battle, 2'], ['battle_2', 'Battle, 3'], ['last', 'The Last Stand'], ['story_calm', 'Quiet Tale'], ['story_sad', 'Sad Tale'], ['intro', 'Intro'], ['credits', 'Credits'],
];
const MOODS = new Set(['title', 'calm', 'tension', 'battle', 'last']), PICK = 'aoi-music-piece';
const KEEP = 3; // pieces kept as files (2 MB each); of each only the next seconds are unpacked, see js/tune.js

export class Music {
  constructor(audio) {
    this.audio = audio; (audio.others ||= []).push(() => this.held()); this.lines = new Set(); this.bufs = new Map(); this.now = null; this.want = null; this.heat = 0; this.t = 0; this.alarm = -99; this.peak = [0, 0]; this.muted = false;
    try { this.muted = localStorage.getItem('aoi-music') === '0'; } catch (e) { /* storage may be unavailable */ }
    this.pick = ''; try { const own = localStorage.getItem(PICK); if (PIECES.some(([k]) => k === own)) this.pick = own; } catch (e) { /* the game's own choice */ }
    this.turn = { title: 0, calm: 0, chosen: 0, battle: Math.floor(Math.random() * FIGHT.length) }; this.calm = CALM[1];
    this.facts();
  }
  // What is known of the pieces (pieces.json). If it could not be had, it is asked for again the next time.
  facts() { return this.info ||= fetch(stamped(DIR + 'pieces.json')).then((r) => r.json()).catch(() => { this.info = null; return {}; }); }
  // A piece could not be had, perhaps because the connection was gone for a moment: as long as it is wanted it is asked for again, after 8 seconds, then ever more seldom, once in two minutes at last.
  later(name) {
    clearTimeout(this.again); const n = this.missed = (this.missed || 0) + 1;
    this.again = setTimeout(() => { if (this.want === name && !(this.now && this.now.name === name)) this.play(name); }, Math.min(120, 4 * 2 ** n) * 1000);
  }
  get ctx() { return this.audio.ctx; }
  get silent() { return this.muted || this.audio.muted; }
  setMuted(m) {
    this.muted = m; this.refresh();
    try { localStorage.setItem('aoi-music', m ? '0' : '1'); } catch (e) { /* ignore */ }
  }
  // Called when music or all sound is turned on or off.
  refresh() { if (this.silent) this.stop(0.4); else if (this.want) this.play(this.want); }

  // The piece a mood means just now; on: the one after it.
  list(mood) { return mood === 'title' ? OPENINGS : mood === 'calm' ? this.calm : mood === 'battle' ? FIGHT : mood === 'chosen' ? [this.pick] : null; }
  file(mood, on = 0) { const l = this.list(mood); return l ? l[(this.turn[mood] + on) % l.length] : mood; }
  async load(file) {
    if (!this.bufs.has(file)) {
      for (const k of this.bufs.keys()) if (this.bufs.size >= KEEP && !(this.now && this.now.file === k)) this.bufs.delete(k);
      const q = Promise.all([this.fetch(file), this.facts()]).then(([b, info]) => new Tune(this.ctx, b, info[file], ONCE.has(file)).open()); q.then((t) => { q.tune = t; }, () => {}); this.bufs.set(file, q);
    }
    try { const t = await this.bufs.get(file); if (!t.first) t.first = await t.part(0, false); return t; } catch (e) { this.bufs.delete(file); return null; }
  }
  async fetch(file) { const r = await fetch(stamped(DIR + file + '.mp3')); if (!r.ok) throw new Error(file); const b = await r.arrayBuffer(); return b; }
  held() { let n = 0; for (const l of this.lines) n += l.held; for (const q of this.bufs.values()) if (q.tune) n += sizeOf(q.tune.first) + sizeOf(q.tune.all); return n; } // bytes unpacked at this moment
  line(tune, g, at) {
    const l = new Line(tune, g, at); this.lines.add(l);
    this.timer ||= setInterval(() => { for (const q of this.lines) if (q.done) this.lines.delete(q); else q.feed(); if (!this.lines.size) { clearInterval(this.timer); this.timer = 0; } }, 500); // also while a story is told and the game stands still
    return l;
  }
  // Fetches the piece that will probably be wanted next, a while after the present one has begun.
  ahead() {
    const p = this.now; if (!p || this.silent || this.t - p.since < 8) return;
    const age = this.t - p.since, next = p.name === 'title' ? (age > p.loop - 25 ? this.file('title', 1) : null) : p.name === 'calm' && age > LONG.calm - 30 ? this.file('calm', 1) : p.name === 'calm' || p.name === 'tension' ? this.file('battle') : WAR.has(p.name) ? this.file('calm') : null;
    if (next && next !== p.soon) { p.soon = next; this.load(next); }
  }
  // The player chooses a piece, or '' for the game's own choice; it is heard at once.
  choose(piece) {
    this.pick = piece; try { localStorage.setItem(PICK, piece); } catch (e) { /* storage may be unavailable */ }
    if (this.want !== 'chosen' && !MOODS.has(this.want)) return null; // a film, a story or the end of a chapter goes on
    this.want = null; if (this.now) this.stop(0.5); return this.play(this.asked || 'title');
  }
  // A mood or a piece by its name. then: what follows a piece that is played once. Gives back the moment it begins on the clock of the sound (audio.ctx.currentTime), or null if it is silent.
  async play(name, then = null) {
    if (MOODS.has(name)) this.asked = name; if (this.pick && MOODS.has(name)) name = 'chosen';
    if (name === 'title' && this.want !== 'title') this.turn.title = 0; // the favourite always comes first
    this.want = name; this.then = then;
    if (!this.ctx || this.silent || (this.now && this.now.name === name)) return null;
    const file = this.file(name), [buf, info] = await Promise.all([this.load(file), this.facts()]);
    if (this.want !== name || this.silent || (this.now && this.now.name === name) || (name === 'chosen' && file !== this.pick)) return null; // something else was asked for meanwhile
    if (!buf) { if (then) this.play(then); else if (!ONCE.has(name)) this.later(name); return null; }
    this.missed = 0;
    return this.begun(name, file, buf, info[file] || {});
  }
  begun(name, file, buf, info) {
    const c = this.ctx, g = c.createGain(), t = c.currentTime + 0.05, quick = !this.now || WAR.has(name) || ONCE.has(name), old = this.now;
    this.stop(quick ? 1.2 : 4);
    const vol = Math.min(1.3, 10 ** (((LOUD[name] ?? -24) - (info.lufs ?? -18)) / 20)), rise = quick ? (old ? 0.25 : 0.05) : 4; // the way up and the way down together keep the loudness even
    g.gain.setValueAtTime(0, t); g.gain.setValueCurveAtTime(Float32Array.from({ length: 33 }, (_, k) => vol * Math.sin(k / 32 * Math.PI / 2)), t, rise); g.connect(this.bus());
    const whole = info.whole && !ONCE.has(name);
    this.now = { name, file, g, vol, rise, buf, whole, loop: info.loop || buf.duration - 5, start: t, next: t, src: [], since: this.t };
    this.queue(); return t;
  }
  // A piece either joins its own end to the sample and simply goes round, or each round starts while the one before it rings out.
  queue() {
    const p = this.now; if (!p || !this.ctx) return;
    const c = this.ctx, now = c.currentTime; for (const l of p.src) l.feed();
    if (p.whole) {
      if (!p.src.length) p.src.push(this.line(p.buf, p.g, p.start)); return;
    }
    if (ONCE.has(p.name) && p.src.length) { if (this.then && now > p.start + p.buf.duration - 0.6) this.play(this.then); return; }
    if (p.name === 'title' && p.src.length) { // the opening is over: the next one begins while it rings out
      if (now < p.next - 0.1 || p.over) return;
      p.over = true; this.change('title'); return;
    }
    while (p.next < now + 4) {
      p.src.push(this.line(p.buf, p.g, Math.max(now, p.next))); p.next = Math.max(now, p.next) + p.loop;
      if (ONCE.has(p.name) || p.name === 'title') break;
    }
    if (p.src.length > 3) p.src.splice(0, p.src.length - 3);
  }
  // The next piece of the same mood. The present one plays on until that is there.
  async change(name) {
    const p = this.now, file = this.file(name, 1), [buf, info] = await Promise.all([this.load(file), this.facts()]);
    if (!buf) { setTimeout(() => { p.over = false; }, 8000); return; } // tried again later
    if (this.now !== p || this.want !== name || this.silent) return;
    this.turn[name] = (this.turn[name] + 1) % this.list(name).length;
    if (name === 'title') this.now = null; // rings out by itself
    this.begun(name, file, buf, info[file] || {});
  }
  stop(fade) {
    const p = this.now; if (!p) return;
    const t = this.ctx.currentTime, g = p.g.gain; this.now = null;
    const from = Math.max(0.0001, p.vol * Math.sin(Math.min(1, Math.max(0, (t - p.start) / p.rise)) * Math.PI / 2) * (p.back && t < p.back ? 0.12 : 1)); const down = (q, v) => q.setValueCurveAtTime(Float32Array.from({ length: 33 }, (_, k) => v * Math.cos(k / 32 * Math.PI / 2)), t, fade);
    g.cancelScheduledValues(0);
    try { down(g, from); } catch (e) { const out = this.ctx.createGain(); p.g.disconnect(); p.g.connect(out); out.connect(this.bus()); down(out.gain, 1); } // Firefox lets nothing change a swelling that has begun: it goes on, and a second hand turns it down
    for (const l of p.src) l.stop(t + fade + 0.05);
  }
  // A short signal over the music, which steps back meanwhile: age_nagar, age_kila, age_shahi. False if nothing can be heard of it.
  async sign(file) {
    if (!this.ctx || this.silent) return false;
    const c = this.ctx, [buf, info] = await Promise.all([this.fetch(file).then((b) => unpack(c, b)).catch(() => null), this.facts()]); if (!buf || this.silent) return false;
    const t = c.currentTime + 0.05, s = c.createBufferSource(), g = c.createGain(), p = this.now; s.buffer = buf; g.gain.value = 10 ** ((LOUD.sign - ((info[file] || {}).lufs ?? -18)) / 20); s.connect(g); g.connect((this.audio.parts && this.audio.parts.music) || this.audio.roof || c.destination); s.start(t);
    if (p && t > p.start + 4.2) { p.back = t + buf.duration - 0.3; p.g.gain.setTargetAtTime(p.vol * 0.12, t, 0.12); p.g.gain.setTargetAtTime(p.vol, t + buf.duration - 0.6, 0.7); }
    return true;
  }
  // For the opening film and the credits: app.music.film('intro') or film('credits', 'title'). It waits until the browser allows sound, then plays the piece once from its beginning and gives back the
  // moment it begins on the clock app.audio.ctx.currentTime, so that the pictures can follow the tune; null if sound or music is off. then: what follows; film(null) ends it and goes on with the menu's music.
  async film(name, then = null) { if (!name) { this.play('title'); return null; } this.audio.start(); return this.play(name, then); }

  // All pieces run through one tap, so that they can step back while somebody tells a story: under(0.3, 1) turns them down to 0.3 within a second, under(1) up again.
  bus() { const c = this.ctx; if (!this.tap || this.tap.context !== c) { this.tap = c.createGain(); let to = this.tap; if (NEW) { to = this.breath = c.createGain(); this.tap.connect(to); } to.connect((this.audio.parts && this.audio.parts.music) || this.audio.roof || c.destination); } return this.tap; }
  under(k = 1, s = 1) { if (this.ctx) this.bus().gain.setTargetAtTime(k, this.ctx.currentTime, s / 3); }

  // With the new sounds (js/weight.js) the music breathes with the fight: a little back while blows are few, forward while they are many, and a step aside for the greatest blows.
  breathe() {
    if (!this.breath) return; const c = this.ctx, war = this.now && WAR.has(this.now.name), v = war ? 0.74 + 0.42 * Math.min(1, this.heat / 16) : 1; if (c.currentTime < (this.aside || 0) || Math.abs(v - (this.held2 ?? 1)) < 0.03) return;
    this.held2 = v; this.breath.gain.cancelScheduledValues(c.currentTime); this.breath.gain.setTargetAtTime(v, c.currentTime, 1.1);
    this.audio.shaken ||= (k, late) => { const t = this.ctx.currentTime + late, g = this.breath.gain; if (t < (this.aside || 0) || !this.now) return; this.aside = t + 1.2; g.setTargetAtTime((this.held2 ?? 1) * (0.45 + 0.5 * k), t, 0.02); g.setTargetAtTime(this.held2 ?? 1, t + 0.22, 0.3); };
  }
  // A match begins.
  begin(g) {
    this.heat = 0; this.alarm = -99; this.peak = [0, 0]; this.want = this.then = null; this.look = 0; this.lands = null;
    for (const k of OPENINGS) this.bufs.delete(k);
    const at = g && g.mission && find(g.mission.id); this.tune = (at && (TUNE[at.campaign.id] || TUNE[at.campaign.house.toLowerCase()])) || null; this.age = 0; if (g) this.ageOf(g);
  }
  // Which calm pieces go with the realm: those of its age, the legend's tune before them.
  ageOf(g) {
    const age = g.players[0].age; if (age === this.age) return;
    const first = !this.age; this.age = age; const own = CALM[age] || CALM[4], k = Math.floor(Math.random() * own.length), turned = [...own.slice(k), ...own.slice(0, k)];
    this.calm = this.tune ? turned.flatMap((p, i) => (i % 2 ? [p] : [this.tune, p])) : turned; this.turn.calm = 0;
    if (!first && this.now && this.now.name === 'calm') this.now.since = Math.min(this.now.since, this.t - LONG.calm); // the new age is heard from the next round on
  }
  // The end of a chapter: a short signal, then a quiet tune while the player reads what really happened.
  ending(won, id) { this.play(won ? 'chapter_won' : 'chapter_lost', !won || SAD.has(id) ? 'story_sad' : 'story_calm'); }
  // Something of a fight that the player can see or hear.
  blow(weight = 1) { this.heat = Math.min(30, this.heat + weight); }

  // Several times a second at most; judged once a second.
  update(dt, g, paused) {
    this.t += dt; this.queue(); this.ahead();
    if (!g || g.over || paused) return;
    this.heat *= Math.pow(0.5, dt / 3.5); if (NEW) this.breathe();
    if (this.t < (this.look || 0)) return;
    this.look = this.t + 1; this.ageOf(g);
    const own = this.mood(g), mood = this.pick ? 'chosen' : own, p = this.now; this.asked = own;
    if (mood === this.want) {
      if (p && LONG[mood] && !p.over && this.t - p.since > LONG[mood]) { const at = (this.ctx.currentTime - p.start) % p.loop; if (p.loop - at < 4) { p.over = true; this.change(mood); } }
      return;
    }
    const calmer = p && !(WAR.has(mood) && !WAR.has(p.name)); // into a battle at once, out of it slowly
    if (calmer && this.t - p.since < (STAY[p.name] || 0)) return;
    if (NEW && this.t < (this.still || 0) && !WAR.has(mood)) return; // after a battle some breaths of silence, in which one hears the field
    if (p && p.name !== 'title' && this.list(p.name)) this.turn[p.name]++; // when this mood returns, it is with another piece
    if (NEW && p && WAR.has(p.name) && !WAR.has(mood)) { this.stop(5); this.want = null; this.still = this.t + 11; return; }
    this.play(mood);
  }
  mood(g) {
    const n = [0, 0], mine = [], foes = [];
    for (const e of g.ents) {
      if (e.dead || !(e.owner >= 0)) continue; const o = g.foe(0, e.owner) ? 1 : 0;
      if (e.kind === 'unit' && e.type !== 'villager') { n[o] += 1; (o ? foes : mine).push(e); } else if (e.kind === 'building' && e.built && !e.def.line) { n[o] += 2; if (!o) mine.push(e); }
    }
    for (const o of [0, 1]) this.peak[o] = Math.max(this.peak[o], n[o]);
    const fading = [0, 1].some((o) => this.peak[o] >= 12 && n[o] < this.peak[o] * 0.35), wonder = g.players.some((_, o) => { const w = g.wonderOf(o); return w && w.built && w.count < 120; });
    const hot = this.now && WAR.has(this.now.name) ? this.heat > 1.5 : this.heat > 7;
    if (hot) return fading || wonder ? 'last' : 'battle';
    if (wonder) return 'last';
    const near = () => foes.some((f) => g.shown(f) && mine.some((m) => Math.abs(m.x - f.x) < 13 && Math.abs(m.y - f.y) < 13));
    const V = g.task && g.task.village; // a battle that begins with a village: calm while it is built, the enemy's drums in the last minute, and strong music when the battle begins
    if (V && V.t0 !== null && g.time - V.t0 < 75) return 'battle'; if (V && V.t0 === null && V.grace - g.time < 60) return 'tension';
    if (g.time - this.alarm < 25 || near()) return 'tension';
    return 'calm';
  }
}
