// Chooses the music by what happens in the game and lets one piece melt into the next. Pieces: tools/music/compose.py (the older ones) and tools/sound/install.py (the recorded ones).
// Moods. title: before a match, the first of the OPENINGS every time the menu is reached, then the others in turn for whoever stays; calm: by the age of the realm, in a campaign with the tune of its
// legend first; tension: the enemy is near or has struck; battle: blows are falling; last: a fight in which one side is nearly beaten, or a wonder's count is running out; victory and defeat: once.
// Everything else is called by its own name: story_calm, story_sad, intro, credits and so on.
import { find } from './campaigns.js';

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
const LOUD = { title: -20.5, calm: -26, tension: -26, battle: -25, last: -24, victory: -18.5, defeat: -20.5, chapter_won: -20, chapter_lost: -21, story_calm: -24, story_sad: -24, intro: -18.5, credits: -20.5, sign: -20 };
const STAY = { calm: 20, tension: 12, battle: 16, last: 20 }; // seconds a mood is kept, so that the music does not jump about
const LONG = { calm: 150, battle: 100 }; // after so many seconds, at the end of the round, another piece of the same mood takes over
const KEEP = 3; // pieces kept unpacked: a minute and a half of sound is 35 MB, and phones have little room

export class Music {
  constructor(audio) {
    this.audio = audio; this.bufs = new Map(); this.now = null; this.want = null; this.heat = 0; this.t = 0; this.alarm = -99; this.peak = [0, 0]; this.muted = false;
    try { this.muted = localStorage.getItem('aoi-music') === '0'; } catch (e) { /* storage may be unavailable */ }
    this.turn = { title: 0, calm: 0, battle: Math.floor(Math.random() * FIGHT.length) }; this.calm = CALM[1];
    this.info = fetch(DIR + 'pieces.json').then((r) => r.json()).catch(() => ({}));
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
  list(mood) { return mood === 'title' ? OPENINGS : mood === 'calm' ? this.calm : mood === 'battle' ? FIGHT : null; }
  file(mood, on = 0) { const l = this.list(mood); return l ? l[(this.turn[mood] + on) % l.length] : mood; }
  async load(file) {
    if (!this.bufs.has(file)) {
      for (const k of this.bufs.keys()) if (this.bufs.size >= KEEP && !(this.now && this.now.file === k)) this.bufs.delete(k);
      this.bufs.set(file, fetch(DIR + file + '.mp3').then((r) => { if (!r.ok) throw new Error(file); return r.arrayBuffer(); }).then((b) => new Promise((ok, no) => this.ctx.decodeAudioData(b, ok, no))));
    }
    try { return await this.bufs.get(file); } catch (e) { this.bufs.delete(file); return null; }
  }
  // Fetches the piece that will probably be wanted next, a while after the present one has begun.
  ahead() {
    const p = this.now; if (!p || this.silent || this.t - p.since < 8) return;
    const age = this.t - p.since, next = p.name === 'title' ? (age > p.loop - 25 ? this.file('title', 1) : null) : p.name === 'calm' && age > LONG.calm - 30 ? this.file('calm', 1) : p.name === 'calm' || p.name === 'tension' ? this.file('battle') : WAR.has(p.name) ? this.file('calm') : null;
    if (next && next !== p.soon) { p.soon = next; this.load(next); }
  }
  // A mood or a piece by its name. then: what follows a piece that is played once. Gives back the moment it begins on the clock of the sound (audio.ctx.currentTime), or null if it is silent.
  async play(name, then = null) {
    if (name === 'title' && this.want !== 'title') this.turn.title = 0; // the favourite always comes first
    this.want = name; this.then = then;
    if (!this.ctx || this.silent || (this.now && this.now.name === name)) return null;
    const file = this.file(name), [buf, info] = await Promise.all([this.load(file), this.info]);
    if (this.want !== name || this.silent || (this.now && this.now.name === name)) return null; // something else was asked for meanwhile
    if (!buf) { if (then) this.play(then); return null; }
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
    const c = this.ctx, now = c.currentTime;
    if (p.whole) {
      if (p.src.length) return;
      const s = c.createBufferSource(), skip = p.buf.duration > p.loop + 0.01 ? 1105 / 44100 : 0; // some browsers leave the silence in that an MP3 has at its ends
      s.buffer = p.buf; s.loop = true; if (skip) { s.loopStart = skip; s.loopEnd = skip + p.loop; } s.connect(p.g); s.start(p.start, skip); p.src.push(s); return;
    }
    if (ONCE.has(p.name) && p.src.length) { if (this.then && now > p.start + p.buf.duration - 0.6) this.play(this.then); return; }
    if (p.name === 'title' && p.src.length) { // the opening is over: the next one begins while it rings out
      if (now < p.next - 0.1 || p.over) return;
      p.over = true; this.change('title'); return;
    }
    while (p.next < now + 4) {
      const s = c.createBufferSource(); s.buffer = p.buf; s.connect(p.g); s.start(Math.max(now, p.next)); p.src.push(s); p.next = Math.max(now, p.next) + p.loop;
      if (ONCE.has(p.name) || p.name === 'title') break;
    }
    if (p.src.length > 3) p.src.splice(0, p.src.length - 3);
  }
  // The next piece of the same mood. The present one plays on until that is there.
  async change(name) {
    const p = this.now, file = this.file(name, 1), [buf, info] = await Promise.all([this.load(file), this.info]);
    if (!buf) { setTimeout(() => { p.over = false; }, 8000); return; } // tried again later
    if (this.now !== p || this.want !== name || this.silent) return;
    this.turn[name] = (this.turn[name] + 1) % this.list(name).length;
    if (name === 'title') this.now = null; // rings out by itself
    this.begun(name, file, buf, info[file] || {});
  }
  stop(fade) {
    const p = this.now; if (!p) return;
    const t = this.ctx.currentTime, g = p.g.gain; this.now = null;
    const from = Math.max(0.0001, p.vol * Math.sin(Math.min(1, Math.max(0, (t - p.start) / p.rise)) * Math.PI / 2) * (p.back && t < p.back ? 0.12 : 1)); g.cancelScheduledValues(0); g.setValueCurveAtTime(Float32Array.from({ length: 33 }, (_, k) => from * Math.cos(k / 32 * Math.PI / 2)), t, fade);
    for (const s of p.src) try { s.stop(t + fade + 0.05); } catch (e) { /* has ended by itself */ }
    const last = p.src[p.src.length - 1]; if (last) last.onended = () => p.g.disconnect();
  }
  // A short signal over the music, which steps back meanwhile: age_nagar, age_kila, age_shahi. False if nothing can be heard of it.
  async sign(file) {
    if (!this.ctx || this.silent) return false;
    const c = this.ctx, [buf, info] = await Promise.all([this.load(file), this.info]); this.bufs.delete(file); if (!buf || this.silent) return false;
    const t = c.currentTime + 0.05, s = c.createBufferSource(), g = c.createGain(), p = this.now; s.buffer = buf; g.gain.value = 10 ** ((LOUD.sign - ((info[file] || {}).lufs ?? -18)) / 20); s.connect(g); g.connect(this.audio.roof || c.destination); s.start(t);
    if (p && t > p.start + 4.2) { p.back = t + buf.duration - 0.3; p.g.gain.setTargetAtTime(p.vol * 0.12, t, 0.12); p.g.gain.setTargetAtTime(p.vol, t + buf.duration - 0.6, 0.7); }
    return true;
  }
  // For the opening film and the credits: app.music.film('intro') or film('credits', 'title'). It waits until the browser allows sound, then plays the piece once from its beginning and gives back the
  // moment it begins on the clock app.audio.ctx.currentTime, so that the pictures can follow the tune; null if sound or music is off. then: what follows; film(null) ends it and goes on with the menu's music.
  async film(name, then = null) { if (!name) { this.play('title'); return null; } this.audio.start(); return this.play(name, then); }

  // All pieces run through one tap, so that they can step back while somebody tells a story: under(0.3, 1) turns them down to 0.3 within a second, under(1) up again.
  bus() { const c = this.ctx; if (!this.tap || this.tap.context !== c) { this.tap = c.createGain(); this.tap.connect(this.audio.roof || c.destination); } return this.tap; }
  under(k = 1, s = 1) { if (this.ctx) this.bus().gain.setTargetAtTime(k, this.ctx.currentTime, s / 3); }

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
    this.heat *= Math.pow(0.5, dt / 3.5);
    if (this.t < (this.look || 0)) return;
    this.look = this.t + 1; this.ageOf(g);
    const mood = this.mood(g), p = this.now;
    if (mood === this.want) {
      if (p && LONG[mood] && !p.over && this.t - p.since > LONG[mood]) { const at = (this.ctx.currentTime - p.start) % p.loop; if (p.loop - at < 4) { p.over = true; this.change(mood); } }
      return;
    }
    const calmer = p && !(WAR.has(mood) && !WAR.has(p.name)); // into a battle at once, out of it slowly
    if (calmer && this.t - p.since < (STAY[p.name] || 0)) return;
    if (p && p.name !== 'title' && this.list(p.name)) this.turn[p.name]++; // when this mood returns, it is with another piece
    this.play(mood);
  }
  mood(g) {
    const n = [0, 0], mine = [], foes = [];
    for (const e of g.ents) {
      if (e.dead || (e.owner !== 0 && e.owner !== 1)) continue;
      if (e.kind === 'unit' && e.type !== 'villager') { n[e.owner] += 1; (e.owner ? foes : mine).push(e); } else if (e.kind === 'building' && e.built && !e.def.line) { n[e.owner] += 2; if (!e.owner) mine.push(e); }
    }
    for (const o of [0, 1]) this.peak[o] = Math.max(this.peak[o], n[o]);
    const fading = [0, 1].some((o) => this.peak[o] >= 12 && n[o] < this.peak[o] * 0.35), wonder = [0, 1].some((o) => { const w = g.wonderOf(o); return w && w.built && w.count < 120; });
    const hot = this.now && WAR.has(this.now.name) ? this.heat > 1.5 : this.heat > 7;
    if (hot) return fading || wonder ? 'last' : 'battle';
    if (wonder) return 'last';
    const near = () => foes.some((f) => g.shown(f) && mine.some((m) => Math.abs(m.x - f.x) < 13 && Math.abs(m.y - f.y) < 13));
    if (g.time - this.alarm < 25 || near()) return 'tension';
    return 'calm';
  }
}
