// What is heard around the things in view: the murmur of a village and a market, fire, rain and thunder, a horse that snorts, an elephant that trumpets, the leaves of a gate.
// The weather is made by js/weather.js; here it is only heard: rain, wind and pool (0 to 1) are read from app.weather, and its onThunder brings the thunder.
// Only for the ear, like js/life.js (wind, river, crickets and the wild animals are there). Nothing here writes to the game. Sounds and how loud they are: js/audio.js.
import { NEW, Tramp } from './weight.js';
const any = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.floor(Math.random() * a.length)];

export class Around {
  constructor(app) { this.app = app; this.begin(); }
  begin() { this.next = 0; this.t = 0; this.voice = any(4, 9); this.gates = new Map(); this.war = 0; this.claps = []; this.croak = 3; this.known = new WeakSet(); this.tramp = NEW ? new Tramp() : null; }
  // Lightning has struck; far: 0 overhead, 1 at the edge of the sky; the thunder comes delay seconds later.
  thunder(far = 0.6, delay = 1 + far * 4) { this.app.audio.want('thunder'); this.app.audio.want('thunder_near'); if (this.claps.length < 3) this.claps.push({ t: this.t + delay, far: Math.min(1, far) }); }
  update(dt, g) {
    this.t += dt; if (this.claps.length) this.claps = this.claps.filter((c) => { if (c.t > this.t) return true; this.app.audio.play(c.far < 0.5 ? 'thunder_near' : 'thunder', undefined, undefined, 1 - 0.5 * c.far); return false; });
    if ((this.next -= dt) > 0) return; const step = 0.4 - this.next; this.next = 0.4;
    const { audio: a, renderer: R, life } = this.app; if (!a.ctx || a.muted || !a.ear) return;
    const near = Math.min(1, 0.35 + 0.65 * R.cam.zoom), seen = (e) => { const [h, v] = a.ear(e.x, e.y); return Math.abs(h) < 1.15 && Math.abs(v) < 1.15 && g.visibleAt(e.x, e.y); };
    if (this.tramp) this.tramp.update(a, g, step, seen, near);
    let houses = 0, folk = 0, market = 0, fire = 0; const horses = [], elephants = [], gates = new Map();
    for (const e of g.ents) {
      if (e.dead || (e.kind !== 'building' && e.kind !== 'unit') || !seen(e)) continue;
      if (e.kind === 'unit') { if (e.type === 'villager') folk++; else if (e.def.cls === 'elephant') elephants.push(e); else if (e.def.cls === 'cav' || e.def.cls === 'chariot') horses.push(e); continue; }
      if (!e.built) continue;
      if (e.def.trades) market = 1; else if (!e.def.line && !e.def.walkable && !e.def.atk) houses++;
      const hurt = e.hp / e.maxHp; if (hurt < 0.55 && !e.def.walkable) fire += e.def.line ? 0.12 : 0.3 + (0.55 - hurt); // as it is drawn in js/render.js, burn()
      if (e.def.door) { const open = R.gateOpen(g, e), was = this.gates.get(e.id); gates.set(e.id, open); if (was !== undefined && was !== open) a.play(open ? 'gate_open' : 'gate_close', e.x, e.y); }
    }
    this.gates = gates; // one that comes into view stands as it stands, without a sound
    for (const r of g.ruins) if (r.t < 12 && seen(r)) fire += 0.5 * (1 - r.t / 12);
    this.war = Math.max(0, this.war - step / 4); if ([...horses, ...elephants].some((u) => u.anim === 'attack')) this.war = 1;
    const loud = life.game === g ? life.heatView(R.vw / R.cam.zoom, R.vh / R.cam.zoom) : 0, quiet = near / (1 + loud * 0.4), M = g.mission || {}, W = this.app.weather, rain = W?.rain || 0, night = M.night ? M.night(g) : 0;
    if (W && !W.onThunder) W.onThunder = (far, delay) => this.thunder(far, delay);
    life.pour = rain; life.gale = Math.max(0, (W?.wind || 0) - 0.25) / 0.75; life.after = rain < 0.05 && W?.pool > 0.3 ? W.pool : 0;
    a.place({ village: houses && folk ? quiet * Math.min(1, houses * 0.12 + folk * 0.06) * (market ? 0.5 : 1) * (1 - rain) * (1 - night) : 0, market: market * quiet * (1 - night), fire: near * Math.min(1, fire), night_forest: night * quiet * (1 - rain) });
    const drip = Math.max(rain > 0.02 ? 0.35 + 0.4 * rain : 0, (W?.run || 0) * 0.8); // the thatch drips on when the rain is over
    a.place({ rain_hush: rain ** 0.8, rain_patter: rain > 0.02 ? 0.3 + 0.7 * rain : 0, rain_drops: drip * Math.min(1, 0.3 + houses * 0.25) * near, rain_gust: Math.min(1, rain * 3) * life.gale }); // drizzle is the same rain, quieter
    if (rain > 0.3) { a.want('thunder'); a.want('thunder_near'); } // fetched before the first flash
    if (life.after && !this.war && (this.croak -= step) < 0) { this.croak = any(3, 9); const at = life.much && life.much.at, s = at && pick(at.river.length ? at.river : at.open.length ? at.open : [null]); if (s) a.play(Math.random() < 0.85 ? 'frog' : 'koel', s[0], s[1]); }
    if ((this.voice -= step) > 0) return;
    this.voice = this.war ? any(3, 7) : any(8, 20);
    const of = Math.random() * (horses.length + elephants.length * 2) < horses.length ? horses : elephants; if (!of.length) return; const u = pick(of), fights = this.war > 0;
    a.play(of === horses ? (Math.random() < (fights ? 0.7 : 0.2) ? 'horse_neigh' : 'horse_snort') : 'elephant_rumble', u.x, u.y, of === elephants && Math.random() < (fights ? 0.75 : 0.12) ? 0.7 : undefined); // where the elephant trumpeted it now growls, a little quieter: the reckoned trumpet was one bare gliding whistle (its files stay)
  }
}
