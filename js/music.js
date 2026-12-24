// Chooses the music by what happens in the game and lets one piece melt into the next. The pieces are made by tools/music/compose.py.
// title: before a match, the next of the OPENINGS each time the game is opened; start: the first minutes; middle: once the kingdom stands; tension: the enemy is near or has struck;
// battle: blows are falling; last: a fight in which one side is nearly beaten, or a wonder's count is running out; victory and defeat: once.
const DIR = 'assets/music/', ONCE = new Set(['victory', 'defeat']);
const OPENINGS = ['banners', 'ganga', 'tuskers', 'evening', 'court', 'ages']; // a strong one, a gentle one, and so on
const VOL = { title: 0.62, start: 0.42, middle: 0.42, tension: 0.46, battle: 0.44, last: 0.46, victory: 0.7, defeat: 0.66 };
const STAY = { start: 20, middle: 20, tension: 12, battle: 16, last: 20 }; // seconds a piece is kept, so that the music does not jump about
const WAR = new Set(['battle', 'last']);

export class Music {
  constructor(audio) {
    this.audio = audio; this.bufs = new Map(); this.now = null; this.want = null; this.heat = 0; this.t = 0; this.alarm = -99; this.peak = [0, 0]; this.muted = false;
    try { this.muted = localStorage.getItem('aoi-music') === '0'; } catch (e) { /* storage may be unavailable */ }
    let turn = 0;
    try { turn = (+localStorage.getItem('aoi-opening') || 0) % OPENINGS.length; } catch (e) { /* storage may be unavailable */ }
    this.opening = OPENINGS[turn];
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

  file(name) { return name === 'title' ? this.opening : name; }
  // The turn passes on only when the opening has really been heard: browsers keep silent until the first touch.
  heard() { try { localStorage.setItem('aoi-opening', (OPENINGS.indexOf(this.opening) + 1) % OPENINGS.length); } catch (e) { /* ignore */ } }

  // Only the last three pieces are kept unpacked: a minute of sound is large, and phones have little room.
  async load(name) {
    if (!this.bufs.has(name)) {
      this.bufs.set(name, fetch(DIR + this.file(name) + '.mp3').then((r) => r.arrayBuffer()).then((b) => new Promise((ok, no) => this.ctx.decodeAudioData(b, ok, no))));
      for (const k of this.bufs.keys()) if (this.bufs.size > 3 && k !== name && !(this.now && this.now.name === k)) this.bufs.delete(k);
    }
    try { return await this.bufs.get(name); } catch (e) { this.bufs.delete(name); return null; }
  }
  async play(name) {
    this.want = name;
    if (!this.ctx || this.silent || (this.now && this.now.name === name)) return;
    const [buf, info] = await Promise.all([this.load(name), this.info]);
    if (!buf || this.want !== name || this.silent || (this.now && this.now.name === name)) return; // something else was asked for meanwhile
    const c = this.ctx, g = c.createGain(), t = c.currentTime + 0.05, first = !this.now;
    this.stop(WAR.has(name) || ONCE.has(name) ? 1.2 : 3.5);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(VOL[name] ?? 0.4, t + (first || WAR.has(name) || ONCE.has(name) ? 0.25 : 3)); g.connect(c.destination);
    this.now = { name, g, buf, loop: (info[this.file(name)] && info[this.file(name)].loop) || buf.duration - 5, next: t, src: [], since: this.t };
    if (name === 'title') this.heard();
    this.queue();
  }
  // Each round starts while the one before it rings out.
  queue() {
    const p = this.now; if (!p || !this.ctx) return;
    const c = this.ctx;
    while (p.next < c.currentTime + 4 && !(ONCE.has(p.name) && p.src.length)) {
      const s = c.createBufferSource(); s.buffer = p.buf; s.connect(p.g); s.start(Math.max(c.currentTime, p.next)); p.src.push(s); p.next = Math.max(c.currentTime, p.next) + p.loop;
    }
    if (p.src.length > 3) p.src.splice(0, p.src.length - 3);
  }
  stop(fade) {
    const p = this.now; if (!p) return;
    const t = this.ctx.currentTime; this.now = null;
    p.g.gain.cancelScheduledValues(t); p.g.gain.setValueAtTime(p.g.gain.value, t); p.g.gain.linearRampToValueAtTime(0.0001, t + fade);
    for (const s of p.src) try { s.stop(t + fade + 0.05); } catch (e) { /* has ended by itself */ }
    setTimeout(() => p.g.disconnect(), (fade + 0.3) * 1000);
  }

  begin() { this.heat = 0; this.alarm = -99; this.peak = [0, 0]; this.want = null; this.bufs.delete('title'); }
  // Something of a fight that the player can see or hear.
  blow(weight = 1) { this.heat = Math.min(30, this.heat + weight); }

  // Several times a second at most; judged once a second.
  update(dt, g, paused) {
    this.t += dt; this.queue();
    if (!g || g.over || paused) return;
    this.heat *= Math.pow(0.5, dt / 3.5);
    if (this.t < (this.look || 0)) return;
    this.look = this.t + 1;
    const mood = this.mood(g), p = this.now;
    if (mood === this.want) return;
    const calmer = p && !(WAR.has(mood) && !WAR.has(p.name)); // into a battle at once, out of it slowly
    if (calmer && this.t - p.since < (STAY[p.name] || 0)) return;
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
    return g.time < 300 && !g.mission && g.players[0].age < 2 ? 'start' : 'middle';
  }
}
