// The living land: cattle, goats, hens, dogs, langurs, blackbuck, peafowl, egrets, crows, parakeets and kites, what they do and when they call.
// Only for the eye and the ear. The rules never hear of it: nothing here writes to the game, is saved, or draws from the game's random numbers,
// so a match runs the same with or without it. Pictures and the names of the movements: tools/blender/life.py. Sounds: js/audio.js.
import { TILE_W, TILE_H } from './data.js';
import { T_WATER, T_FORD, T_GRASS } from './map.js';
import { flora } from './flora.js';
import { BEASTS } from './herds.js';
import { freshJson, later, owe, spare } from './fresh.js';
import { LEAN } from './sheets.js';

const HW = TILE_W / 2, HH = TILE_H / 2, BASE = 'assets/sprites/', TALL = 39.2; // map pixels for one tile of height
const any = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.floor(Math.random() * a.length)];

// pace: tiles a second, walking and in flight from danger. roam: how far from the middle of its group. shy: how near soldiers may come. call: its sounds,
// how often it is picked against the others, and how long it is then silent (seconds). fly: takes to the air when frightened. herd: how far apart they stand.
const KINDS = {
  cow: { sheets: ['cow_a', 'cow_b', 'cow_c'], pace: 0.32, flee: 1.05, roam: 2.2, shy: 1.6, herd: 1.5, call: ['cow'], often: 1, still: 14, girth: 0.52, doing: { graze: 5, stand: 2, lie: 4, walk: 1.2 } },
  buffalo: { sheets: ['buffalo'], pace: 0, roam: 0, shy: 0, herd: 1.6, call: ['buffalo'], often: 1, still: 16, doing: { lie: 1 } },
  goat: { sheets: ['goat_a', 'goat_b', 'goat_c'], pace: 0.45, flee: 1.75, roam: 2.4, shy: 2.2, herd: 0.62, call: ['goat'], often: 2, still: 7, doing: { graze: 6, stand: 2, walk: 2.4 } },
  hen: { sheets: ['hen'], pace: 0.38, flee: 1.5, roam: 1.5, shy: 1.3, herd: 0.4, call: ['hen'], often: 1, still: 8, doing: { peck: 5, stand: 2, walk: 4 } },
  cock: { sheets: ['cock'], pace: 0.38, flee: 1.5, roam: 1.6, shy: 1.3, herd: 0.45, call: ['cock'], often: 0.7, still: 45, doing: { peck: 3, stand: 3, walk: 4 } },
  dog: { sheets: ['dog'], pace: 0.8, flee: 2.0, roam: 3.4, shy: 1.5, herd: 1, call: ['bark'], often: 0.5, still: 22, doing: { lie: 5, sit: 2, stand: 2, scratch: 1.2, walk: 3 } },
  langur: { sheets: ['langur'], pace: 0.55, flee: 2.1, roam: 2, shy: 2.6, herd: 0.8, call: ['langur'], often: 1, still: 28, doing: { sit: 7, stand: 1.4, walk: 2.4 } },
  buck: { sheets: ['buck'], pace: 0.5, flee: 2.8, roam: 3, shy: 5.5, herd: 1, doing: { graze: 5, stand: 4, walk: 2 } },
  doe: { sheets: ['doe'], pace: 0.5, flee: 2.8, roam: 3, shy: 5.5, herd: 0.9, doing: { graze: 7, stand: 2.4, walk: 2 } },
  peacock: { sheets: ['peacock'], pace: 0.45, flee: 1.8, roam: 2, shy: 3, herd: 1.1, call: ['peacock'], often: 1.3, still: 24, doing: { stand: 3, peck: 3, walk: 4, fan: 2.4 } },
  peahen: { sheets: ['peahen'], pace: 0.45, flee: 1.8, roam: 2, shy: 3, herd: 0.8, doing: { stand: 2, peck: 5, walk: 3 } },
  egret: { sheets: ['egret'], pace: 0.35, flee: 2.6, roam: 1.6, shy: 2.4, herd: 0.8, call: ['egret'], often: 0.6, still: 25, fly: 1, wet: 1, doing: { stand: 5, peck: 1.6, walk: 3 } },
  crow: { sheets: ['crow'], pace: 0.4, flee: 2.9, roam: 1.8, shy: 1.5, herd: 0.6, call: ['crow'], often: 1.2, still: 13, fly: 1, doing: { stand: 4, peck: 3, walk: 2.4 } },
};
const FLIERS = { parakeet: { pace: 5.2, high: 2.7, call: 'parakeet' }, kite: { pace: 1.7, high: 5.2, call: 'kite' }, egret: { pace: 2.7, high: 2.6, call: 'egret' }, crow: { pace: 2.9, high: 2.2, call: 'crow' } };
const TAKES = { cow: 'cow', cow2: 'cow', cow3: 'cow', buffalo: 'buffalo', peafan: 'peafowl', peacocks: 'peafowl' }; // the sights of js/flora.js that come alive here
export const WILD = { langur: ['langur', 'langur', 'langur'], buck: ['buck', 'doe', 'doe'], goat: ['goat', 'goat', 'goat', 'goat'] };
const GIRTH = { well: 0.80, cart: 0.86, haystack: 0.78, herostone: 0.42, pillar: 0.5, pavilion: 0.72, pavilion_g: 0.72, lamp: 0.36 }; // what people walk round, as far as the eye can tell
const NOTICE = 8, OVER = 60, STEP = 0.6; // tiles from which a fight is noticed; seconds of quiet before they come home; how far from a building they keep, so that nobody stands on its steps
const TARRY = new Set(['cow_a', 'cow_b', 'cow_c', 'ox', 'goat_a', 'goat_b', 'goat_c', 'buck', 'doe', 'peacock']); // large sheets only for the eye, 7 MB: no match waits for them. Until they have come their animals are not there, and the sights of js/flora.js stand in their places
const FEW = 34, FEWER = 16; // most of them alive near the view, on a wide screen and on a phone

export class Life {
  constructor(renderer, audio) {
    this.R = renderer; this.audio = audio; this.man = null; this.coming = new Set(); this.raw = {}; this.dark = new WeakMap(); this.groups = []; this.air = []; this.off = new WeakMap();
    owe(later(1, (more) => freshJson(BASE + 'life.json', more)).then((m) => { const bring = (n, more) => renderer.sprites.open('life_' + n + '.png', !LEAN, more).then((q) => { if (q) this.raw[n] = true; }), names = Object.keys(m); for (const n of names) if (TARRY.has(n)) { this.coming.add(n); spare(renderer.sprites, (more) => bring(n, more)).finally(() => this.coming.delete(n)); } return Promise.all(names.filter((n) => !TARRY.has(n)).map((n) => later(4, (more) => bring(n, more)))).then(() => { this.man = m; renderer.sprites.wild = (game) => this.sheets(game); renderer.sprites.beast = (type) => { const s = BEASTS[type] && BEASTS[type].sheet; return s && this.man[s] && this.raw[s] ? this.cell(s, 'stand', 0, 0) : null; }; }); }).catch(() => { /* the land stays still without them */ }));
  }
  get ready() { return !!this.man; }
  // The sheets of all animals there are in this match.
  sheets(game) { const all = new Set(game.ents.filter((e) => e.kind === 'beast').map((e) => e.def.sheet)); if (this.game === game) for (const g of this.groups) for (const c of g.all) all.add(c.sheet); for (const k in FLIERS) all.add(k); return [...all].filter((k) => this.raw[k]).map((k) => 'life_' + k + '.png'); }
  // Deer and sheep are things of the match (js/herds.js); here they are only drawn. A new match has them as soon as all their sheets are there.
  get herds() { return Object.values(BEASTS).every((b) => this.man && this.man[b.sheet] && this.raw[b.sheet]); }
  // The bark of alarm when deer run, a bleat when a sheep is found or grazes in view.
  voice(ev) { this.hear(ev.type === 'fell' ? (ev.family === 'deer' ? 'deer' : 'sheep') : 'sheep', ev.x, ev.y); }
  picture(e, alpha = 1) {
    const s = e.def.sheet, m = this.man && this.man[s]; if (!m || !this.raw[s]) return null;
    const t = this.game ? this.game.time : 0, dir = (8 - e.dir) % 8, own = e.id * 1.7, A = m.anims, wild = (k) => Math.abs(Math.floor(Math.sin(k * 12.9898 + own) * 997));
    if (e.body) { const n = A.die ? A.die[1] : 1; return A.dead && !(e.t < 0.28) ? this.cell(s, 'dead', 0, dir) : this.cell(s, 'die', Math.min(n - 1, Math.floor(e.t / 0.11)), dir); }
    // so many tiles to a stride, so that no hoof slides; `on` is the way since the last picture of the rules, as render.js moves the body itself
    if (e.an === 'walk' || e.an === 'run') { const run = e.an === 'run' && A.run, w = e.walked - (1 - alpha) * Math.hypot(e.x - e.px, e.y - e.py) + own; return this.cell(s, run ? 'run' : 'walk', Math.floor(w / (run ? m.run : m.stride) * A[run ? 'run' : 'walk'][1]), dir); }
    const an = e.an === 'stand' && A.alert && e.calm > t ? 'alert' : e.an, play = m.play && m.play[an], step = Math.floor(e.t * 8); // eighths of a second
    if (!play) { const n = (A[an] || A.stand)[1]; return this.cell(s, an, wild(Math.floor(t / (an === 'graze' ? 1.1 : 2.3) + own)) % n, dir); }
    if (an === 'alert') return this.cell(s, an, play[step % play.length], dir);
    return this.cell(s, an, this.clip(m, an, e.t, e.left, wild), dir);
  }
  // Which picture of a clip: 16 steps of an eighth of a second, chosen anew each time. The last two pictures of feeding, drinking and lying are the way down; it also comes up by them.
  clip(m, an, t, left, wild) {
    const play = m.play[an], pace = { graze: 1, drink: 1, lie: 4 }[an] || 0, step = Math.floor(t * 8), end = Math.floor((left - t) * 8), from = pace * 2;
    if (step < from || end < from) return m.anims[an][1] - 2 + Math.max(0, Math.min(1, Math.floor((step < from ? step : end) / pace)));
    const k = Math.floor((step - from) / 16), whole = (k + 1) * 16 + from <= Math.floor(left * 8) - from; // a clip begins only if there is time for all of it
    return whole ? play[wild(k + 1) % (play.length / 16) * 16 + (step - from) % 16] : play[0];
  }
  takes(name) { const w = this.man && TAKES[name]; return w && !(this.coming.size && [...KINDS[w === 'peafowl' ? 'peacock' : w].sheets, 'ox'].some((n) => this.coming.has(n))) && this.has(w === 'peafowl' ? 'peacock' : w); } // without its sheet the still picture stays
  has(k) { return KINDS[k].sheets.some((n) => this.raw[n]); }
  // Animals whose sheet is not there stay away; peahens also while the old still peafowl are shown.
  only(g) { for (const c of g.all) if (!this.raw[c.sheet]) c.sheet = KINDS[c.kind].sheets.find((n) => this.raw[n]); g.all = g.all.filter((c) => c.sheet && (c.kind !== 'peahen' || this.has('peacock'))); g.sure = true; }

  // ---------------------------------------------------------------- where they live
  begin(game) {
    this.game = game; this.map = game.map; this.groups = []; this.air = []; this.off = new WeakMap(); this.t = 0; this.fights = []; this.hot = new Map(); this.tick = 0; this.flock = any(8, 25); this.nextCall = any(3, 7); this.nextPlace = 0; this.spoke = {}; this.homes = new Map(); this.lookHomes = 0;
    const map = this.map, N = map.size, marks = flora(map).marks, k = (N / 141) ** 2, T = map.terrain; let seat = 0;
    this.solid = marks.filter((m) => GIRTH[m.name] || m.holy).map((m) => ({ x: m.x, y: m.y, r: GIRTH[m.name] || 0.7, m }));
    for (const m of marks) {
      const what = TAKES[m.name]; if (!what) continue;
      if (what === 'peafowl') this.group(m.x, m.y, m.name === 'peafan' ? ['peacock', 'peahen'] : ['peacock', 'peahen', 'peahen']);
      else if (what === 'buffalo') { const g = this.group(m.x, m.y, ['buffalo']); if (g && seat++ % 2 === 0) { const c = g.all[0]; g.all.push(this.creature('egret', c.x + 0.02, c.y - 0.02, g, { rider: c })); } }
      else { const g = this.group(m.x, m.y, m.name === 'cow2' ? ['cow'] : ['cow', 'cow'], m.name === 'cow2' ? 0.8 : undefined); if (g && m.name === 'cow2') { g.all[0].lazy = true; g.all[0].sheet = this.raw.ox || this.coming.has('ox') ? 'ox' : 'cow_b'; } }
    }
    for (const [name, x, y] of map.land.wild || []) this.group(x, y, WILD[name]); // set out by hand on an own map (js/ownmap.js)
    const wood = new Uint8Array(N * N); for (const o of map.nodes) if (o.type === 'tree') wood[o.j * N + o.i] = 1; this.wood = wood;
    const near = (x, y, r, f) => { let n = 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const i = Math.floor(x) + a, j = Math.floor(y) + b; if (map.inside(i, j) && f(j * N + i)) n++; } return n; };
    const home = (x, y) => Math.min(...map.starts.map((s) => Math.hypot(s.x - x, s.y - y))), wet = (q) => T[q] === T_WATER || T[q] === T_FORD;
    const spread = (n, kinds, from, to, apart, fit) => {
      for (let t = 0; t < 500 && n > 0; t++) {
        const x = any(2, N - 2), y = any(2, N - 2), d = home(x, y);
        if (d < from || d > to || !this.free(x, y) || !fit(x, y) || this.groups.some((g) => Math.hypot(g.x - x, g.y - y) < apart)) continue;
        this.group(x, y, kinds()); n--;
      }
    };
    const many = (what, lo, hi) => Array.from({ length: Math.round(any(lo, hi)) }, () => what), size = (n) => Math.max(1, Math.round(n * k));
    for (const s of map.starts) this.village(s.x, s.y, 4.4, ['hen', 'hen', 'cock', 'hen'], ['dog']);
    spread(size(6), () => many('goat', 3, 6), 6, 24, 6, (x, y) => near(x, y, 2, (q) => map.block[q]) < 5);
    spread(size(4), () => ['buck', ...many('doe', 2, 4)], 15, 99, 8, (x, y) => near(x, y, 3, (q) => map.block[q] || wet(q)) < 2);
    spread(size(5), () => many('langur', 2, 4), 9, 99, 7, (x, y) => { const n = near(x, y, 2, (q) => wood[q]); return n > 3 && n < 13; });
    spread(size(6), () => many('egret', 1, 3), 6, 99, 6, (x, y) => near(x, y, 1, wet) > 0 && near(x, y, 2, (q) => T[q] === T_WATER) > 2);
    spread(size(6), () => many('crow', 1, 3), 4, 40, 6, (x, y) => near(x, y, 1, (q) => map.block[q]) < 2);
    for (let n = 0; n < Math.max(1, Math.round(1.6 * k)); n++) this.air.push(this.kite(any(N * 0.3, N * 0.7), any(N * 0.3, N * 0.7)));
  }
  kite(x, y) { return { kind: 'kite', x, y, cx: x, cy: y, r: any(3, 5), a: any(0, 6.28), dir: 0, way: Math.random() < 0.5 ? 1 : -1, h: FLIERS.kite.high, t: any(0, 9), flap: 0 }; }
  // The fowl and the dog that live by a hall or a house.
  village(x, y, r, ...sets) { const made = []; for (const kinds of sets) for (let t = 0; t < 30; t++) { const a = any(0, 6.28), d = r + any(0, 1.6), gx = x + Math.cos(a) * d, gy = y + Math.sin(a) * d; if (!this.free(gx, gy, 0.3)) continue; made.push(this.group(gx, gy, kinds)); break; } return made; }
  group(x, y, kinds, roam) {
    const g = { x, y, all: [], roam, calm: 0, near: false, passed: 0 };
    for (const kind of kinds) { let p = null; for (let t = 0; t < 24 && !p; t++) { const a = any(0, 6.28), d = g.all.length ? any(0.5, 1) * (KINDS[kind].herd + 0.35 * t / 6 + 0.3 * g.all.length) : 0, q = [x + Math.cos(a) * d, y + Math.sin(a) * d]; if ((kind === 'buffalo' || this.free(...q)) && g.all.every((c) => Math.hypot(c.x - q[0], c.y - q[1]) > KINDS[kind].herd * 0.8)) p = q; } if (p) g.all.push(this.creature(kind, ...p, g)); }
    if (!g.all.length) return null;
    this.groups.push(g); return g;
  }
  creature(kind, x, y, g, more) { const c = { kind, x, y, g, sheet: pick(KINDS[kind].sheets), dir: Math.floor(any(0, 8)), an: 'stand', f: 0, t: any(0, 4), left: any(0, 5), walked: 0, goal: null, h: 0, ...more }; this.rest(c); return c; }

  // Free ground: dry, on the land, nothing built, growing or lying there.
  free(x, y, edge = 0.22) {
    const map = this.map, N = map.size;
    for (const [a, b] of [[0, 0], [edge, 0], [-edge, 0], [0, edge], [0, -edge]]) { const i = Math.floor(x + a), j = Math.floor(y + b); if (!map.inside(i, j)) return false; const k = j * N + i; if (map.block[k] || map.occ[k] || map.terrain[k] === T_WATER || map.terrain[k] === T_FORD) return false; }
    if (edge >= 0.22 && this.stoep(x, y, STEP)) return false;
    return !this.solid.some((s) => Math.abs(s.x - x) < s.r && Math.abs(s.y - y) < s.r);
  }
  // On the foot of a building: its plinth and steps reach to the edge of its tiles, and an animal is as long as half a tile.
  stoep(x, y, r) {
    const map = this.map;
    for (let j = Math.floor(y - r); j <= Math.floor(y + r); j++) for (let i = Math.floor(x - r); i <= Math.floor(x + r); i++) {
      const id = map.inside(i, j) && map.occ[j * map.size + i]; if (!id) continue;
      const e = this.game.byId.get(id); if (e && e.kind === 'building' && !e.def.walkable && Math.hypot(Math.max(i - x, 0, x - i - 1), Math.max(j - y, 0, y - j - 1)) < r) return true;
    }
    return false;
  }
  clear(x0, y0, x1, y1) { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.3), out = !this.stoep(x0, y0, 0.35); for (let k = 1; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, y = y0 + (y1 - y0) * k / n; if (!this.free(x, y, 0.15) || (out && this.stoep(x, y, 0.35))) return false; } return true; }

  // ---------------------------------------------------------------- what they do
  // The weather in their bones: peacocks dance when the clouds gather, the sign of the monsoon; in the rain fowl, goats and dogs stand about.
  mood(kind, doing) {
    const W = this.weather; if (!W) return 1;
    if (kind === 'peacock' && W.cloud > 0.65 && W.rain < 0.55) return doing === 'fan' ? 9 : 1;
    return W.rain > 0.35 && ['hen', 'cock', 'goat', 'dog', 'peahen', 'peacock', 'langur'].includes(kind) ? (doing === 'stand' || doing === 'sit' || doing === 'lie' ? 3 : doing === 'fan' ? 0.3 : 0.4) : 1;
  }
  rest(c) { // chooses the next thing to do on the spot; a few steps only every two to four minutes (the owner, 27 December), unless somebody comes near: alarm()
    const K = KINDS[c.kind], man = this.man && this.man[c.sheet], roams = this.t > (c.stay ??= this.t + any(5, 150)), list = Object.entries(K.doing).filter(([k]) => !c.rider ? k !== 'walk' || (roams && !c.lazy) : k === 'stand').map(([k, w]) => [k, w * this.mood(c.kind, k)]); let r = Math.random() * list.reduce((n, [, w]) => n + w, 0), what = list[0][0];
    for (const [k, w] of list) { r -= w; if (r <= 0) { what = k; break; } }
    if (what === c.an && (what === 'lie' || what === 'fan')) what = 'stand' in K.doing ? 'stand' : what;
    if (what === 'walk') { const g = c.g, roam = g.roam || K.roam; for (let t = 0; t < 8; t++) { const a = any(0, 6.28), d = any(0.2, 1) * roam, x = g.x + Math.cos(a) * d, y = g.y + Math.sin(a) * d; if (Math.hypot(x - c.x, y - c.y) > 0.5 && this.clear(c.x, c.y, x, y) && !this.stoep(x, y, 0.5) && g.all.every((o) => o === c || Math.hypot(o.x - x, o.y - y) > K.herd)) { c.stay = this.t + any(90, 240); this.go(c, x, y, false); return; } } what = 'stand' in K.doing ? 'stand' : what; }
    if (man && !man.anims[what]) what = 'stand';
    if (what === 'graze' && man && man.anims.drink && Math.random() < 0.6) { // by the water it drinks
      for (let d = 0; d < 8; d++) { const a = d * Math.PI / 4, x = Math.floor(c.x + Math.cos(a) * 0.7), y = Math.floor(c.y + Math.sin(a) * 0.7); if (this.map.inside(x, y) && this.map.terrain[y * this.map.size + x] === T_WATER) { this.face(c, Math.cos(a), Math.sin(a)); what = 'drink'; break; } }
    }
    c.an = what; c.goal = null; c.t = 0; c.turn = 0; c.f = 0; c.left = what === 'lie' ? any(14, 40) : what === 'fan' ? any(9, 18) : what === 'sit' || what === 'graze' || what === 'drink' ? any(6, 14) : what === 'scratch' ? any(2, 4) : what === 'peck' ? any(4, 9) : any(2, 6);
  }
  go(c, x, y, fast) { c.goal = [x, y]; c.way = null; c.brisk = false; this.gait(c, fast); c.v = 0; c.t = 0; c.f = 0; c.walked = any(0, 0.3); }
  gait(c, fast) { c.fast = fast; c.an = fast && c.kind === 'hen' ? 'scare' : fast && this.man && this.man[c.sheet] && this.man[c.sheet].anims.trot ? 'trot' : fast && this.man && this.man[c.sheet] && this.man[c.sheet].anims.run ? 'run' : 'walk'; }
  face(c, dx, dy) { const d = ((Math.round(-Math.atan2(dy, dx) / (Math.PI / 4)) % 8) + 8) % 8; c.dir = d >= 0 ? d : c.dir || 0; } // no way to go: it keeps looking where it looked
  // Away from (x, y): birds of the air rise and are gone for a while, the others run to where it is quiet.
  scare(c, x, y, hard) {
    if (c.gone || c.h || c.kind === 'buffalo' || (c.fast && c.goal)) return;
    const K = KINDS[c.kind];
    if (K.fly) { const a = Math.atan2(c.y - y, c.x - x) + any(-0.6, 0.6); c.gone = any(35, 70); this.air.push({ kind: c.kind, x: c.x, y: c.y, vx: Math.cos(a), vy: Math.sin(a), h: c.rider ? 0.5 : 0.05, up: FLIERS[c.kind].high, t: any(0, 1), life: 14, sheet: c.sheet }); return; }
    const a0 = Math.atan2(c.y - y, c.x - x), long = hard ? any(5, 8) : c.kind === 'buck' || c.kind === 'doe' ? any(6, 9) : any(1.6, 3.2), in_ = !this.free(c.x, c.y, 0.1);
    for (let t = 0; t < 16; t++) { const a = a0 + (t % 2 ? 1 : -1) * t * 0.19 + any(-0.15, 0.15), d = long * (1 - t * 0.045), gx = c.x + Math.cos(a) * d, gy = c.y + Math.sin(a) * d; if (t < 12 && this.crowd(gx, gy, 1.2)) continue; if (this.free(gx, gy) && (in_ || this.clear(c.x, c.y, gx, gy))) { this.go(c, gx, gy, true); c.g.calm = this.t + any(14, 26); return; } }
  }
  // The yoke of a gun is cut when it is lost on the road: its two oxen run off unharmed and stay on the land with the other cattle.
  unhitch(x, y, dir) {
    if (!this.map || !this.raw.cow_a) return;
    const a = dir * Math.PI / 4, cx = Math.cos(a), cy = Math.sin(a), g = { x: x + cx * 4, y: y + cy * 4, all: [], calm: this.t + 12, near: true, passed: this.t };
    for (const s of [0.26, -0.26]) { const c = this.creature('cow', x + cx * 0.5 - cy * s, y + cy * 0.5 + cx * s, g, { sheet: this.raw.ox ? 'ox' : 'cow_a', dir: (8 - dir) % 8 }); g.all.push(c); c.an = 'stand'; }
    this.groups.push(g); if (this.live) this.live.push(g); g.sure = true;
    this.noise(x, y); if (!this.leave(g)) for (const c of g.all) this.scare(c, x, y, true);
  }
  // A blow, a shot or something falling down there (js/main.js tells of them).
  noise(x, y, weight = 1) { this.fights.push([x, y, this.t, weight]); if (this.fights.length > 40) this.fights.shift(); const k = Math.floor(x / 2) * 1000 + Math.floor(y / 2); this.hot.set(k, [x, y, this.t]); }
  // How far it is from here to the nearest place where there was fighting in the last so many seconds; 99: nowhere near.
  war(x, y, age, r = 12) { let d = r; for (const [a, b, t] of this.hot.values()) if (this.t - t < age && Math.abs(a - x) < d && Math.abs(b - y) < d) d = Math.min(d, Math.hypot(a - x, b - y)); return d < r ? d : 99; }
  crowd(x, y, r) { let n = 0; this.game.forUnitsNear(x, y, r, (u) => { if (!u.dead && u.type !== 'villager' && Math.hypot(u.x - x, u.y - y) < r) n++; }); return n; }

  // A fight near by: the whole group walks off to quiet ground, round the soldiers and not through them, and stays there until it has long been over.
  // The land around is laid out as a net of tiles; places near blows and soldiers are dear, so that the cheapest way leads out and round.
  net(x, y) {
    const R = 24, W = 2 * R + 1, map = this.map, i0 = Math.floor(x) - R, j0 = Math.floor(y) - R, cost = new Float32Array(W * W), far = new Float32Array(W * W).fill(99), hot = [...this.hot.values()].filter((h) => this.t - h[2] < OVER / 2 && Math.abs(h[0] - x) < R + 13 && Math.abs(h[1] - y) < R + 13);
    const N = map.size, T = map.terrain, shut = [];
    for (let b = 0; b < W; b++) for (let a = 0; a < W; a++) {
      const k = b * W + a, i = i0 + a, j = j0 + b, q = j * N + i; if (!map.inside(i, j)) continue; if (map.occ[q]) shut.push([a, b, map.occ[q]]); if (map.block[q] || map.occ[q] || T[q] === T_WATER || T[q] === T_FORD) continue;
      let d = 99 * 99; for (const h of hot) { const x = h[0] - i - 0.5, y = h[1] - j - 0.5; d = Math.min(d, x * x + y * y); } far[k] = d = Math.sqrt(d);
      cost[k] = 1 + (d < 2.5 ? 9 : d < 5 ? 4 : d < 7 ? 1.5 : 0);
    }
    for (const s of this.solid) { const a = Math.floor(s.x) - i0, b = Math.floor(s.y) - j0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) if (a + p >= 0 && b + q >= 0 && a + p < W && b + q < W && Math.abs(i0 + a + p + 0.5 - s.x) < s.r + 0.1 && Math.abs(j0 + b + q + 0.5 - s.y) < s.r + 0.1) cost[(b + q) * W + a + p] = 0; }
    for (const [a, b, id] of shut) { const e = this.game.byId.get(id); if (!e || e.kind !== 'building' || e.def.walkable) continue; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const k = (b + q) * W + a + p; if (a + p >= 0 && b + q >= 0 && a + p < W && b + q < W && cost[k]) cost[k] += 0.4; } } // not close along the walls
    for (const u of this.game.ents) { if (u.kind !== 'unit' || u.dead || u.type === 'villager') continue; const a = Math.floor(u.x) - i0, b = Math.floor(u.y) - j0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const k = (b + q) * W + a + p; if (a + p >= 0 && b + q >= 0 && a + p < W && b + q < W && cost[k]) cost[k] += p || q ? 4 : 12; } }
    return { W, i0, j0, cost, far, at: (px, py) => { const a = Math.floor(px) - i0, b = Math.floor(py) - j0; return a >= 0 && b >= 0 && a < W && b < W ? b * W + a : -1; } };
  }
  spreadOut(net, x, y) { // the price of the way from (x, y) to every tile, and from which tile one comes there
    const { W, cost } = net, n = W * W, d = new Float32Array(n).fill(1e9), from = new Int32Array(n).fill(-1), rings = [[]]; let s = net.at(x, y); if (s < 0) return null;
    d[s] = 0; rings[0].push(s);
    for (let r = 0; r < rings.length; r++) for (const k of rings[r] || []) { // the tiles in the order of their price, by tenths
      if (Math.round(d[k] * 10) !== r) continue; const a = k % W, b = (k - a) / W;
      for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) {
        if ((!p && !q) || a + p < 0 || b + q < 0 || a + p >= W || b + q >= W) continue; const m = k + q * W + p; if (!cost[m] || (p && q && (!cost[k + p] || !cost[k + q * W]))) continue;
        const v = d[k] + cost[m] * (p && q ? 1.414 : 1); if (v < d[m] - 0.01) { d[m] = v; from[m] = k; const t = Math.max(r + 1, Math.round(v * 10)); (rings[t] || (rings[t] = [])).push(m); }
      }
    }
    return { d, from };
  }
  leave(g, back) {
    const all = g.all.filter((c) => !c.gone && !c.rider && c.kind !== 'buffalo'); g.planned = this.t; if (!all.length) return false;
    const x = all.reduce((n, c) => n + c.x, 0) / all.length, y = all.reduce((n, c) => n + c.y, 0) / all.length, net = this.net(x, y), { W, i0, j0, far, cost } = net; let to = back || null;
    const k0 = net.at(all[0].x, all[0].y); if (Math.min(...all.map((c) => far[net.at(c.x, c.y)] ?? 99)) > 4) for (let k = 0; k < cost.length; k++) if (far[k] < 3.5) cost[k] = 0; // whoever stands outside it does not go through it; rather he stays
    for (let k = 0; k < cost.length; k++) if (cost[k] && far[k] < Math.min(far[k0], 7) - 0.7) cost[k] += 25; // nor nearer to it than he is, if there is another way
    if (!to) { // the nearest good place, twelve tiles from any blow if there is one, with some free ground about it
      const s = this.spreadOut(net, all[0].x, all[0].y); if (!s) return false; let best = 1e9;
      for (let b = 2; b < W - 2; b++) for (let a = 2; a < W - 2; a++) {
        const k = b * W + a; if (s.d[k] > 1e8 || far[k] < Math.max(6, Math.min(far[k0], 90) + 1)) continue; const v = s.d[k] + Math.max(0, 8 - far[k]) * 9 + Math.max(0, 12 - far[k]) * 1.5; if (v >= best) continue;
        let room = 0; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) if (cost[k + q * W + p] && cost[k + q * W + p] < 4) room++; if (room < 7 || !this.free(i0 + a + 0.5, j0 + b + 0.5)) continue;
        best = v; to = [i0 + a + 0.5, j0 + b + 0.5];
      }
      if (!to) return false;
    }
    if (!g.home && !back) g.home = [g.x, g.y];
    const s = this.spreadOut(net, ...to); if (!s) return false; const taken = []; g.x = to[0]; g.y = to[1]; g.calm = this.t + 12; let went = 0;
    for (const c of all) {
      let k = net.at(c.x, c.y); if (k < 0) continue;
      if (s.d[k] > 1e8) { let b = -1; for (let q = -1; q <= 1; q++) for (let p = -1; p <= 1; p++) { const m = k + q * W + p; if (s.d[m] < 1e8 && (b < 0 || s.d[m] < s.d[b])) b = m; } if (b < 0) continue; k = b; } // it stands at the edge of something
      const pts = []; for (let m = this.free(c.x, c.y, 0.2) ? s.from[k] : k; m >= 0; m = s.from[m]) pts.push([i0 + m % W + 0.5, j0 + Math.floor(m / W) + 0.5, cost[m]]);
      let end = to; for (let t = 0; t < 20; t++) { const a = any(0, 6.28), r = any(0, 0.6 + 0.09 * t + all.length * 0.14), q = [to[0] + Math.cos(a) * r, to[1] + Math.sin(a) * r]; if (this.free(...q) && taken.every((o) => Math.hypot(o[0] - q[0], o[1] - q[1]) > KINDS[c.kind].herd * 0.75)) { end = q; break; } }
      taken.push(end); if (pts.length) pts[pts.length - 1] = [...end, 1]; else pts.push([...end, 1]);
      if (pts[0] && !this.clear(c.x, c.y, pts[0][0], pts[0][1]) && cost[k]) pts.unshift([i0 + k % W + 0.5, j0 + Math.floor(k / W) + 0.5, 99]); // first to the middle of its own tile
      const way = []; let px = c.x, py = c.y; // straight on wherever nothing stands in the way and no dear ground is crossed
      for (let n = 0; n < pts.length;) { let m = n; while (m + 1 < pts.length && m - n < 9 && pts[m + 1][2] <= pts[n][2] + 0.5 && this.clear(px, py, pts[m + 1][0], pts[m + 1][1])) m++; way.push([pts[m][0], pts[m][1]]); [px, py] = pts[m]; n = m + 1; }
      const walked = c.goal ? c.walked : any(0, 0.3); this.go(c, ...way[0], this.war(c.x, c.y, 5, 4.5) < 99); c.walked = walked; c.way = way.slice(1); c.brisk = true; went++;
    }
    return went > 0;
  }
  // Nobody sees them there: they have gone in time.
  vanish(g) { if (!this.leave(g)) return; for (const c of g.all) { const e = c.way && c.way.length ? c.way[c.way.length - 1] : c.goal; if (e) { [c.x, c.y] = e; c.goal = c.way = null; c.fast = c.brisk = false; this.rest(c); } } }
  heat(x, y, r) { let n = 0; for (const [a, b, t, w] of this.fights) if (this.t - t < 7 && Math.abs(a - x) < r && Math.abs(b - y) < r) n += w; return n; }

  // Once for each picture while the game runs. Only the groups near the view live; the others wait.
  update(dt, game) {
    if (!this.man || game !== this.game) return;
    this.t += dt; this.tick -= dt;
    const R = this.R, z = R.cam.zoom, w = R.vw / 2 / z, h = R.vh / 2 / z, most = R.vw < 900 || R.vh < 480 ? FEWER : FEW; let alive = 0;
    const seen = (x, y, more) => Math.abs((x - y) * HW - R.cam.x) < w + more && Math.abs((x + y) * HH - R.cam.y) < h + more; this.inView = seen;
    if (this.tick <= 0) {
      this.tick = 0.3; this.fights = this.fights.filter((f) => this.t - f[2] < 8); this.live = []; for (const [k, h] of this.hot) if (this.t - h[2] > OVER) this.hot.delete(k);
      if (this.hot.size) for (const g of this.groups) if (g.sure && !g.near && this.t - (g.planned || -9) > 6 && this.war(g.x, g.y, OVER / 2, NOTICE) < 99) { this.vanish(g); break; } // one group at a time
      if (this.air.length) this.air = this.air.filter((b) => this.raw[b.sheet || b.kind]);
      const cost = []; for (const g of this.groups) { if (!g.sure) { if (g.all.some((c) => this.coming.has(c.sheet))) continue; this.only(g); } const near = g.all.length && seen(g.x, g.y, 170); if (near && !g.near) this.arrive(g); g.near = near; if (near) cost.push([Math.hypot((g.x - g.y) * HW - R.cam.x, (g.x + g.y) * HH - R.cam.y), g]); }
      let men = 0; if (cost.length) for (const e of game.ents) if (e.kind === 'unit' && !e.dead && seen(e.x, e.y, 0)) men++; const room = men > 120 ? 0 : men > 60 ? most * 0.4 : most; // where many people are to be seen, most of the animals stand still
      cost.sort((a, b) => a[0] - b[0]); for (const [, g] of cost) { if (alive + g.all.length > room && !g.all.some((c) => c.goal)) continue; alive += g.all.length; this.live.push(g); }
      for (const g of this.live) this.alarm(g, game);
      if (this.t > this.lookHomes) { this.lookHomes = this.t + 5; this.houses(game); }
    }
    for (const g of this.live || []) for (const c of g.all) this.move(c, dt, seen);
    this.fly(dt, seen, w, h); this.speak(dt, game, w, h);
  }
  // Coming into view again: they have gone about their day meanwhile.
  arrive(g) { for (const c of g.all) { if (c.way) { c.goal = c.way = null; c.brisk = false; } if (c.gone && c.gone < 25) c.gone = 0; if (!c.rider && c.kind !== 'buffalo') { if (c.fast || Math.hypot(c.x - g.x, c.y - g.y) > 4 || !this.free(c.x, c.y, 0.1)) for (let t = 0; t < 20; t++) { const a = any(0, 6.28), d = any(0, 1) * (g.roam || KINDS[c.kind].roam), x = g.x + Math.cos(a) * d, y = g.y + Math.sin(a) * d; if (this.free(x, y)) { c.x = x; c.y = y; break; } } this.rest(c); c.left *= Math.random(); } } }
  houses(game) {
    const alive = new Set();
    for (const e of game.ents) { if (e.kind !== 'building' || !e.built || e.dead || !e.def.pop || e.type === 'town') continue; alive.add(e.id); if (this.homes.has(e.id)) continue; this.homes.set(e.id, e.id % 3 === 0 ? this.village(e.x, e.y, 1.9, ['hen', 'hen']) : e.id % 5 === 1 ? this.village(e.x, e.y, 2.1, ['dog']) : []); }
    for (const [id, made] of this.homes) if (!alive.has(id)) { for (const g of made) for (const c of g.all) { this.scare(c, g.x, g.y, true); } this.homes.set(id, made); if (made.every((g) => !g.near)) { this.groups = this.groups.filter((g) => !made.includes(g)); this.homes.delete(id); } }
  }
  alarm(g, game) {
    const first = g.all[0], K = KINDS[first.kind], near = (c) => !c.gone && c.kind !== 'buffalo' && this.war(c.x, c.y, 6, NOTICE) < 99, war = !!this.hot.size && g.all.some(near); if (war) g.calm = Math.max(g.calm, this.t + 12);
    if (this.hot.size || g.home) {
      if (war) for (const c of g.all) if (KINDS[c.kind].fly) { const f = this.fights[this.fights.length - 1] || [c.x + 1, c.y]; this.scare(c, f[0], f[1], true); }
      const going = g.all.some((c) => c.way), old = this.t - (g.planned || -9), there = this.war(g.x, g.y, 6, NOTICE) < 99; // the place they are going to has become a bad one, or there are men in the way
      const stuck = () => g.all.some((c) => c.way && !c.fast && c.goal && old > 2.5 && this.crowd(c.x + (c.goal[0] - c.x) / 2 / (Math.hypot(c.goal[0] - c.x, c.goal[1] - c.y) || 1), c.y + (c.goal[1] - c.y) / 2 / (Math.hypot(c.goal[0] - c.x, c.goal[1] - c.y) || 1), 0.8));
      const into = () => g.all.some((c) => c.way && !c.fast && c.goal && this.war(...c.goal, 6, 3) < 99); // the fight has moved into their way
      if (war && !K.fly && old > 1.5 && (there || !going || into())) this.leave(g); else if (going && stuck()) this.leave(g, [g.x, g.y]);
      else if (g.home && !going && old > OVER / 2 && this.war(g.home[0], g.home[1], OVER, 10) === 99 && !this.crowd(g.home[0], g.home[1], 3)) { const h = g.home; g.home = null; if (Math.hypot(h[0] - g.x, h[1] - g.y) < 20 && this.free(...h)) this.leave(g, h); }
      for (const c of g.all) if (c.way) { const f = this.war(c.x, c.y, 5, 4.5) < 99; if (f !== c.fast) { this.gait(c, f); c.t = 0; } }
    }
    if (first.kind === 'crow' && this.weather && this.weather.rain > 0.3) { g.calm = this.t + 20; for (const c of g.all) this.scare(c, c.x + any(-1, 1), c.y + any(-1, 1), false); return; } // crows go to the trees until it is over
    let worst = null;
    for (const c of g.all) {
      if (c.gone || c.kind === 'buffalo') continue; const shy = KINDS[c.kind].shy; let foe = null, fd = 99, own = false;
      if (c.way || (war && !c.rider && !c.goal && !near(c))) continue; // already on its way, or there
      game.forUnitsNear(c.x, c.y, shy, (u) => { if (u.dead) return; const d = Math.hypot(u.x - c.x, u.y - c.y), moving = Math.abs(u.x - u.px) + Math.abs(u.y - u.py) > 1e-4, soft = u.type === 'villager'; if (d < (soft ? Math.min(shy * 0.45, 1.3) : moving ? shy : shy * 0.6) && d < fd) { fd = d; foe = u; own = soft; } });
      if (foe) { worst = c; if (c.kind === 'cow') { if (!own && fd < 1.1 && c.an !== 'lie') this.scare(c, foe.x, foe.y, false); } else if (c.kind === 'dog' && c.an === 'lie' && own) { /* he knows them */ } else this.scare(c, foe.x, foe.y, false); }
      else if (!c.rider && !this.free(c.x, c.y, 0.05) && !c.goal) this.scare(c, c.x + any(-1, 1), c.y + any(-1, 1), true); // something was built here
      else if (!c.rider && !c.goal && this.stoep(c.x, c.y, STEP - 0.1)) { for (let t = 0; t < 12; t++) { const a = any(0, 6.28), d = any(0.6, 2.2), x = c.x + Math.cos(a) * d, y = c.y + Math.sin(a) * d; if (this.free(x, y) && this.clear(c.x, c.y, x, y)) { this.go(c, x, y, false); break; } } } // off the steps
      else if (!c.goal && !c.rider && this.t > g.calm && Math.hypot(c.x - g.x, c.y - g.y) > (g.roam || K.roam) + 1.2) { for (let t = 0; t < 6; t++) { const x = g.x + any(-1, 1), y = g.y + any(-1, 1); if (this.clear(c.x, c.y, x, y)) { this.go(c, x, y, false); break; } } }
    }
    if (worst && this.t - g.passed > 9) { g.passed = this.t; if (Math.random() < 0.55) this.say(worst, true); } // someone passes by
  }
  move(c, dt, seen) {
    if (c.gone) { c.gone -= dt; if (c.gone <= 0) { c.gone = 0; const f = FLIERS[c.kind]; if (seen(c.x, c.y, 60) && !c.rider) { const a = any(0, 6.28), d = 13; if (this.t < c.g.calm || !this.free(c.g.x, c.g.y)) { c.gone = 15; return; } c.x = c.g.x + any(-0.6, 0.6); c.y = c.g.y + any(-0.6, 0.6); c.gone = 99; this.air.push({ kind: c.kind, x: c.x + Math.cos(a) * d, y: c.y + Math.sin(a) * d, vx: -Math.cos(a), vy: -Math.sin(a), h: f.high, up: f.high, t: 0, life: 20, sheet: c.sheet, land: c }); } } return; }
    c.t += dt;
    const K = KINDS[c.kind], m = this.man[c.sheet], an = m.anims[c.an] || m.anims.stand || m.anims.lie, n = an[1];
    if (c.rider) { c.x = c.rider.x; c.y = c.rider.y; }
    if (c.goal) {
      const dx = c.goal[0] - c.x, dy = c.goal[1] - c.y, d = Math.hypot(dx, dy), most = c.fast ? K.flee : c.brisk ? Math.min(K.pace * 2.1, K.flee) : K.pace, near = c.way && c.way.length ? most : Math.sqrt(6 * d) + 0.2, v = (c.v = Math.min(most, near, Math.max(c.v || 0, 0.25) + 3.2 * dt)) * dt; // it gathers speed and slows down again
      if (d <= v && c.way && c.way.length) { c.x = c.goal[0]; c.y = c.goal[1]; c.goal = c.way.shift(); return; }
      if (d <= v || (!c.fast && !c.way && c.t > 14)) { c.way = null; c.brisk = false; c.x += d <= v ? dx : 0; c.y += d <= v ? dy : 0; if (c.fast && c.kind === 'hen') { c.fast = false; } c.goal = null; c.fast = false; this.rest(c); if (c.an === 'lie') { c.an = 'stand'; c.left = 3; } return; }
      const nx = c.x + dx / d * v, ny = c.y + dy / d * v; if (!c.way && !this.free(nx, ny, 0.02) && this.free(c.x, c.y, 0.02)) { c.goal = c.way = null; c.fast = c.brisk = false; this.rest(c); return; }
      this.face(c, dx, dy); c.x = nx; c.y = ny; c.walked += v; if (c.an === 'scare' && c.t > 0.9) c.an = 'walk';
      c.f = c.an === 'scare' ? Math.floor(c.t * (n > 2 ? 26 : 11)) % n : Math.floor(c.walked / (m[c.an] || m.stride) * n) % n; return;
    }
    if (c.t > c.left) { this.rest(c); return; }
    if (m.play && m.play[c.an]) { c.f = this.clip(m, c.an, c.t, c.left, (k) => Math.abs(Math.floor(Math.sin(k * 12.9898 + c.left * 31) * 997))); return; }
    if (c.an === 'fan') { // four pictures to open and to close; between them he turns a little to each side, then stands and makes it tremble
      const e = c.left - c.t, u = c.t - 0.64, p = u % 7.2;
      c.f = n < 12 ? (Math.min(c.t, e) < 0.35 ? 0 : Math.min(c.t, e) < 0.7 ? 1 : 2 + Math.floor(c.t * 1.2) % 3) : u < 0 ? Math.floor(c.t / 0.16) : e < 0.64 ? Math.max(0, Math.floor(e / 0.16)) : p < 4.8 ? [4, 5, 6, 6, 7, 4, 10, 11, 11, 10, 4, 4][Math.floor(p / 0.4)] : 8 + Math.floor(u * 10) % 2;
    }
    else if (c.an === 'scratch') c.f = Math.floor(c.t * 9) % 2;
    else if (c.an === 'crow') c.f = 0;
    else if (c.t > c.turn) { c.turn = c.t + (c.an === 'peck' ? any(0.3, 1.2) : c.an === 'graze' ? any(1.5, 5) : any(3, 9)); c.f = Math.floor(Math.random() * n); if (c.an === 'stand' && Math.random() < 0.12) c.dir = (c.dir + (Math.random() < 0.5 ? 1 : 7)) % 8; }
  }
  fly(dt, seen, w, h) {
    const N = this.map.size, R = this.R; this.flock -= dt;
    const rains = this.weather && this.weather.rain > 0.25; if (this.flock < 0 && rains) this.flock = any(8, 25); // no bird sets out in the rain
    if (this.flock < 0) { // a flight of parakeets, or two or three egrets or crows on their way somewhere
      this.flock = any(70, 160); const kind = Math.random() < 0.6 ? 'parakeet' : pick(['egret', 'crow']), n = kind === 'parakeet' ? Math.round(any(4, 8)) : Math.round(any(1, 3)), side = Math.random() < 0.5 ? 1 : -1, slope = any(-0.45, 0.45), sx = R.cam.x - side * (w + 90), sy = R.cam.y - slope * w * side + any(-0.4, 0.4) * h + FLIERS[kind].high * TALL, x = (sx / HW + sy / HH) / 2, y = (sy / HH - sx / HW) / 2, dx = side / HW, dy = side * slope / HH, vx = (dx + dy) / 2, vy = (dy - dx) / 2, l = Math.hypot(vx, vy);
      const flock = []; for (let k = 0; k < n; k++) { const b = { kind, x: x - vx / l * any(0, 1) * n * 0.32 - vy / l * any(-1, 1) * 0.9, y: y - vy / l * any(0, 1) * n * 0.32 + vx / l * any(-1, 1) * 0.9, vx: vx / l, vy: vy / l, h: FLIERS[kind].high + any(-0.4, 0.4), up: FLIERS[kind].high, t: any(0, 1), life: 40, sheet: kind, lead: k === 0 }; flock.push(b); this.air.push(b); }
      flock.at(0).cry = any(1, 2.4);
    }
    for (const b of this.air) {
      b.t += dt; const F = FLIERS[b.kind];
      if (b.kind === 'kite') b.away = Math.max(0, Math.min(1, (b.away || 0) + (rains ? dt : -dt) / 6));
      if (b.kind === 'kite') { // round and round on spread wings, drifting slowly; a few beats now and then
        b.a += b.way * F.pace / b.r * dt; b.cx += Math.sin(b.t * 0.05) * 0.12 * dt * 3; b.cy += Math.cos(b.t * 0.043) * 0.12 * dt * 3; if (b.cx < N * 0.2 || b.cx > N * 0.8) b.cx += (N / 2 - b.cx) * 0.02 * dt; if (b.cy < N * 0.2 || b.cy > N * 0.8) b.cy += (N / 2 - b.cy) * 0.02 * dt;
        b.x = b.cx + Math.cos(b.a) * b.r; b.y = b.cy + Math.sin(b.a) * b.r; this.face(b, -Math.sin(b.a) * b.way, Math.cos(b.a) * b.way); b.flap = b.flap > 0 ? b.flap - dt : Math.random() < dt * 0.09 ? 1.2 : 0; continue;
      }
      b.life -= dt; let v = F.pace * (b.h < 0.6 ? 0.6 : 1);
      if (b.land) { const dx = b.land.x - b.x, dy = b.land.y - b.y, d = Math.hypot(dx, dy); b.vx = dx / (d || 1); b.vy = dy / (d || 1); if (d < 4) { b.h = Math.max(0.05, b.up * d / 4); v *= 0.45 + 0.55 * d / 4; } if (d < 0.12) { b.life = 0; b.land.gone = 0; b.land.h = 0; this.rest(b.land); } } else if (b.h < b.up) b.h = Math.min(b.up, b.h + dt * 1.25);
      b.x += b.vx * v * dt; b.y += b.vy * v * dt + (b.kind === 'parakeet' ? Math.sin(b.t * 2 + b.up) * 0.12 * dt : 0); this.face(b, b.vx, b.vy); if (b.cry !== undefined && (b.cry -= dt) < 0) { b.cry = any(1.2, 3); if (this.game.exploredAt(b.x, b.y)) this.hear(F.call, b.x, b.y, b.h); }
      if (b.life < 34 && !b.land && !seen(b.x, b.y, 260)) b.life = 0; if (b.life <= 0 && b.land && b.land.gone) b.land.gone = 5;
    }
    this.air = this.air.filter((b) => b.kind === 'kite' || b.life > 0);
  }

  // ---------------------------------------------------------------- what is heard
  hear(name, x, y, h = 0) { if (this.pour > 0.35 && name !== 'deer' && name !== 'sheep') return false; /* birds and cattle are quiet while it pours; pour, gale and after come from js/around.js */ if (this.audio.ctx && !this.audio.muted && this.heat(x, y, 11) < 3) { this.audio.play(name, x - h * TALL / TILE_H, y - h * TALL / TILE_H); this.spoke[name] = this.t; return true; } return false; }
  say(c, close) {
    const K = KINDS[c.kind]; if (!K.call || c.gone || !this.game.visibleAt(c.x, c.y) || this.t - (this.spoke[K.call[0]] ?? -99) < K.still * (close ? 0.35 : 1)) return false;
    if (c.kind === 'cock' && !c.goal) { c.an = 'crow'; c.t = 0; c.left = 2.2; }
    return this.hear(K.call[0], c.x, c.y);
  }
  // Every few seconds one voice, somewhere in view or just outside it; now and then a bird that is only heard.
  speak(dt, game, w, h) {
    const R = this.R; if ((this.nextPlace -= dt) < 0) { this.nextPlace = 0.6; this.place(game, w, h); }
    if ((this.nextCall -= dt) > 0) return; this.nextCall = any(2.4, 7.5) * (R.vw < 900 ? 1.25 : 1);
    if (!this.audio.ctx || this.audio.muted || this.heatView(w, h) > 5) return;
    const list = [], add = (often, f) => { if (often > 0) list.push([often, f]); };
    for (const g of this.live || []) for (const c of g.all) { const K = KINDS[c.kind]; if (K.call && !c.gone && this.inView(c.x, c.y, 110)) add(K.often / Math.sqrt(g.all.length), () => this.say(c)); }
    for (const e of game.ents) if (e.kind === 'beast' && !e.body && this.inView(e.x, e.y, 60) && game.visibleAt(e.x, e.y)) { const n = e.def.family; if (n === 'sheep' ? this.t - (this.spoke.sheep ?? -99) > 8 : e.fast && this.t - (this.spoke.deer ?? -99) > 12) add(n === 'sheep' ? 0.5 : 3, () => this.hear(n, e.x, e.y)); }
    for (const b of this.air) if (this.inView(b.x, b.y, 60) && game.exploredAt(b.x, b.y) && this.t - (this.spoke[b.kind] ?? -99) > 25) add(b.kind === 'kite' ? 1 : 0.3, () => this.hear(FLIERS[b.kind].call, b.x, b.y, b.h));
    const m = this.much || {}, spot = (what) => { const s = (m.at || {})[what]; return s && s.length ? pick(s) : null; }, unseen = (name, what, often, still) => { const s = spot(what); if (s && game.exploredAt(s[0], s[1]) && this.t - (this.spoke[name] ?? -99) > still) add(often, () => this.hear(name, s[0] + any(-1, 1), s[1] + any(-1, 1))); };
    unseen('koel', 'wood', 0.8 * m.wood, 38); unseen('bulbul', 'wood', 2.2 * m.wood, 9); unseen('dove', 'wood', 1.4 * m.wood, 16); unseen('dove', 'open', 0.4, 22); unseen('frog', 'river', 2.4 * Math.min(1, (m.river || 0) * 3), 10);
    for (let t = 0; t < 5 && list.length; t++) { let r = Math.random() * list.reduce((n, q) => n + q[0], 0), k = 0; while (k < list.length - 1 && (r -= list[k][0]) > 0) k++; if (list.splice(k, 1)[0][1]()) break; } // one that has just called lets another go first
  }
  heatView(w, h) { const c = this.R.cam, x = (c.x / HW + c.y / HH) / 2, y = (c.y / HH - c.x / HW) / 2; return this.heat(x, y, (w / HW + h / HH) / 3); }
  // Looks at the land in view: how much of it is wood, river and open country.
  place(game, w, h) {
    const map = this.map, N = map.size, at = { wood: [], river: [], open: [] }, c = this.R.cam; let n = 0;
    for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) { const sx = c.x + a * w / 3, sy = c.y + b * h / 3, x = (sx / HW + sy / HH) / 2, y = (sy / HH - sx / HW) / 2, i = Math.floor(x), j = Math.floor(y); if (!map.inside(i, j) || !game.exploredAt(x, y)) continue; n++; const k = j * N + i, T = map.terrain[k]; if (T === T_WATER || T === T_FORD) at.river.push([x, y]); else if (this.tree(i, j)) at.wood.push([x, y]); else if (T === T_GRASS) at.open.push([x, y]); }
    const z = Math.min(1, 0.35 + 0.65 * c.zoom), all = 49, quiet = 1 / (1 + this.heatView(w, h) * 0.25), m = this.much = { wood: Math.min(1, at.wood.length * 2.5 / all), river: Math.min(1, at.river.length * 3 / all), open: at.open.length / all, at };
    this.audio.place({ wind: z * quiet * Math.min(1, 0.15 + m.open) * (n ? 1 : 0) + 1.5 * (this.gale || 0), river: z * quiet * m.river, crickets: z * quiet * Math.min(1, m.river * 0.8 + m.wood * 0.35 + (this.after || 0)) * (1 - (this.pour || 0)) });
  }
  tree(i, j) { const N = this.map.size; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) if (this.map.inside(i + a, j + b) && this.wood[(j + b) * N + i + a] && this.map.occ[(j + b) * N + i + a]) return true; return false; }

  // ---------------------------------------------------------------- pictures
  cell(sheet, an, f, dir) { const m = this.man[sheet], a = m.anims[an] || m.anims.stand || m.anims.lie, n = m.frames.length / 8, q = m.frames[dir * n + a[0] + f % a[1]]; return this.R.sprites.plain({ file: 'life_' + sheet + '.png', pixel: m.pixel, frames: [q] }, 0); }
  // Those that stand on the ground, to be drawn among the people and trees. Nobody sees them where the land lies in the dark.
  sights(game, left, right, top, bottom, out) {
    if (!this.man || game !== this.game) return;
    for (const g of this.live || []) for (const c of g.all) {
      if (c.gone || !this.raw[c.sheet]) continue;
      const sx = (c.x - c.y) * HW, sy = (c.x + c.y) * HH; if (sx < left || sx > right || sy < top || sy > bottom || !game.visibleAt(c.x, c.y)) continue;
      out.push({ sx, sy: c.rider ? sy + 0.5 : sy, f: this.cell(c.sheet, c.an, c.f, c.dir), up: c.rider ? (this.man[c.rider.sheet].anims.stand ? 17 : 9) : 0 });
    }
  }
  black(i) { let c = this.dark.get(i); if (!c) { this.dark.set(i, (c = document.createElement('canvas'))); const x = c.getContext('2d'); c.width = i.width; c.height = i.height; x.drawImage(i, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = '#0c100a'; x.fillRect(0, 0, c.width, c.height); } return c; }
  wing(b) { // beats a second, however many pictures a beat has
    const n = (k) => { const m = this.man && this.man[b.sheet || b.kind]; return m && m.anims[k] ? m.anims[k][1] : 6; };
    if (b.kind === 'kite' && !(b.flap > 0)) return ['glide', [0, 1, 0, 2, 0, 3][Math.floor(b.t / 1.1) % 6] % n('glide')];
    return ['fly', Math.floor(b.t * { parakeet: 3.4, crow: 2.1, egret: 1.7, kite: 1.6 }[b.kind] * n('fly'))];
  }
  // The shadows of the birds pass over the ground far below them.
  shadows(ctx, game) {
    if (!this.man || game !== this.game) return;
    for (const b of this.air) {
      const s = b.sheet || b.kind; if (!this.raw[s] || !this.inView || !this.inView(b.x, b.y, 200) || !game.visibleAt(b.x, b.y)) continue;
      const [an, f] = this.wing(b), q = this.cell(s, an, f, b.dir); if (!q) continue; const sx = (b.x - b.y) * HW + b.h * 28, sy = (b.x + b.y) * HH - b.h * 5; // to the right, as all shadows here
     
      ctx.globalAlpha = Math.max(0.12, 0.34 - b.h * 0.03) * (1 - (b.away || 0)); ctx.drawImage(this.black(q.img), q.sx, q.sy, q.sw, q.sh, sx - q.ax / q.pixel, sy - q.ay / q.pixel * 0.7, q.sw / q.pixel, q.sh / q.pixel * 0.7); ctx.globalAlpha = 1;
    }
  }
  flying(ctx, game) {
    if (!this.man || game !== this.game) return;
    for (const b of this.air) { const s = b.sheet || b.kind; if (!this.raw[s] || !this.inView || !this.inView(b.x, b.y, 300) || !game.visibleAt(b.x, b.y)) continue; if (b.away >= 1) continue; const [an, f] = this.wing(b); ctx.globalAlpha = 1 - (b.away || 0); this.R.blit(ctx, this.cell(s, an, f, b.dir), (b.x - b.y) * HW, (b.x + b.y) * HH - (b.h + (b.away || 0) * 3) * TALL); ctx.globalAlpha = 1; } // kites rise out of sight before the rain
  }

  // People, as they are drawn, step round wells, carts and cattle: how far beside its true place this one is shown, in tiles. The rules still think he walks straight.
  aside(e, x, y, dt) {
    let o = this.off.get(e); const mx = e.x - e.px, my = e.y - e.py, l = Math.hypot(mx, my), big = Math.min(0.3, (e.def.radius || 0.3) * 0.5); let tx = 0, ty = 0;
    const by = (cx, cy, r) => {
      const dx = x - cx, dy = y - cy, R = r + big, far = R + 0.9; if (Math.abs(dx) > far || Math.abs(dy) > far) return;
      if (l > 1e-4) { // on the way: a smooth bow to the side he is already on
        const ux = mx / l, uy = my / l, along_ = dx * ux + dy * uy, side = -dx * uy + dy * ux, u = along_ / far; if (Math.abs(u) >= 1) return;
        const need = R * (1 - u * u) ** 0.8; if (Math.abs(side) >= need) { if (o) o.s = 0; return; }
        if (!o) this.off.set(e, (o = { x: 0, y: 0, s: 0 })); if (!o.s) o.s = side >= 0 ? 1 : -1; const k = o.s * need - side; tx += -uy * k; ty += ux * k;
      } else { const d = Math.hypot(dx, dy); if (d >= R * 0.8) return; const a = d > 0.02 ? Math.atan2(dy, dx) : e.id; tx += Math.cos(a) * (R * 0.8 - d); ty += Math.sin(a) * (R * 0.8 - d); }
    };
    for (const s of this.solid || []) if (!this.map.occ[Math.floor(s.y) * this.map.size + Math.floor(s.x)]) by(s.x, s.y, s.r);
    if (this.man) for (const g of this.live || []) if (Math.abs(g.x - x) < 7 && Math.abs(g.y - y) < 7) for (const c of g.all) if (KINDS[c.kind].girth && !c.goal) by(c.x, c.y, KINDS[c.kind].girth);
    if (!o && !tx && !ty) return null;
    if (!o) this.off.set(e, (o = { x: 0, y: 0, s: 0 }));
    if ((tx || ty) && !this.map.passableAt(x + tx, y + ty, e.owner)) tx = ty = 0;
    const k = Math.min(1, dt * 7); o.x += (tx - o.x) * k; o.y += (ty - o.y) * k; if (!tx && !ty && Math.abs(o.x) + Math.abs(o.y) < 0.005) { this.off.delete(e); return null; }
    return o;
  }
}
