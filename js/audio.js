// Tiny synthesised sound effects (no audio files yet). Starts on the first click, as browsers require.
export class Audio {
  constructor() {
    this.ctx = null;
    this.muted = false;
    this.last = {};
    try { this.muted = localStorage.getItem('aoi-muted') === '1'; } catch (e) { /* storage may be unavailable */ }
  }
  start() {
    if (this.ctx) return;
    try {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      this.out = this.ctx.createGain();
      this.out.gain.value = 0.35;
      this.out.connect(this.ctx.destination);
    } catch (e) { this.ctx = null; }
  }
  setMuted(m) {
    this.muted = m;
    try { localStorage.setItem('aoi-muted', m ? '1' : '0'); } catch (e) { /* ignore */ }
  }
  tone(freq, dur, type = 'sine', vol = 0.5, slide = 0, delay = 0) {
    const c = this.ctx, t = c.currentTime + delay;
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(this.out);
    o.start(t); o.stop(t + dur + 0.02);
  }
  noise(dur, vol = 0.4, freq = 900) {
    const c = this.ctx, n = Math.floor(c.sampleRate * dur);
    const buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = buf; f.type = 'bandpass'; f.frequency.value = freq; g.gain.value = vol;
    s.connect(f); f.connect(g); g.connect(this.out);
    s.start();
  }
  play(name) {
    if (!this.ctx || this.muted) return;
    const now = performance.now(), gap = { hit: 70, shoot: 80, death: 120, select: 40 }[name] || 0;
    if (gap && now - (this.last[name] || 0) < gap) return;
    this.last[name] = now;
    switch (name) {
      case 'select': this.tone(520, 0.07, 'triangle', 0.25); break;
      case 'click': this.tone(440, 0.06, 'square', 0.12); break;
      case 'order': this.tone(330, 0.08, 'triangle', 0.3); this.tone(440, 0.1, 'triangle', 0.3, 0, 0.07); break;
      case 'place': this.noise(0.12, 0.5, 300); this.tone(160, 0.12, 'sine', 0.4, -60); break;
      case 'error': this.tone(180, 0.16, 'sawtooth', 0.18, -50); break;
      case 'hit': this.noise(0.06, 0.3, 1800); break;
      case 'heavy': this.noise(0.16, 0.5, 200); this.tone(70, 0.2, 'sine', 0.5, -20); break;
      case 'shoot': this.noise(0.09, 0.16, 3200); break;
      case 'death': this.tone(200, 0.22, 'sawtooth', 0.12, -110); break;
      case 'collapse': this.noise(0.6, 0.6, 180); this.tone(60, 0.5, 'sine', 0.5, -25); break;
      case 'built': [392, 494, 587].forEach((f, n) => this.tone(f, 0.22, 'triangle', 0.3, 0, n * 0.1)); break;
      case 'trained': this.tone(587, 0.1, 'triangle', 0.22); this.tone(784, 0.14, 'triangle', 0.22, 0, 0.09); break;
      case 'alarm': [0, 0.28].forEach((d) => { this.tone(196, 0.24, 'sawtooth', 0.22, 0, d); this.tone(294, 0.24, 'sawtooth', 0.16, 0, d); }); break;
      case 'victory': [392, 523, 659, 784].forEach((f, n) => this.tone(f, 0.4, 'triangle', 0.3, 0, n * 0.16)); break;
      case 'defeat': [392, 330, 262, 196].forEach((f, n) => this.tone(f, 0.5, 'triangle', 0.3, 0, n * 0.22)); break;
    }
  }
}
