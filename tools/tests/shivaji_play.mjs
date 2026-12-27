// The practice players for the campaign of Shivaji, used by shivaji.mjs and shivaji_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/shivaji.js';
import JAVLI from '../../js/lands/pratapgad.js';
import TABLE from '../../js/lands/panhala.js';
import GORGE from '../../js/lands/pavankhind.js';
import HILL from '../../js/lands/purandar.js';
import { withVillage, waiting, econ } from './village_play.mjs';
export const GOOD = { purandar: ['stones'], kolhapur: ['wings'], panhala: ['two'], pavankhind: ['turns'], chakan: ['ears'], pratapgad: ['sides'], purandar1665: ['once'], pune: ['quiet'], umberkhind: ['trap'], sinhagad: ['gate'], dindori: ['three'], salher: ['lure'], panhala1673: ['sound'], umrani: ['truce', 'sunset', 'whole'], ponda: ['both', 'north'], vellore: ['two'], lastride: ['lure'] }, BAD = { lastride: ['idle', 'fight', 'light', 'road'], vellore: ['idle', 'camp'], ponda: ['idle', 'ladders', 'road'], umrani: ['idle', 'camp', 'mute'], purandar: ['idle', 'down', 'bare'], kolhapur: ['idle', 'front'], panhala: ['idle', 'one'], pavankhind: ['idle', 'out'], chakan: ['idle', 'sally'], pratapgad: ['idle', 'seen', 'alone'], purandar1665: ['idle', 'out'], pune: ['idle', 'cruel', 'rush'], umberkhind: ['idle', 'charge', 'early'], sinhagad: ['idle', 'fort'], dindori: ['idle', 'front', 'guns'], salher: ['idle', 'charge', 'foot'], panhala1673: ['idle', 'fight', 'together'] };
import { O } from '../../js/missions/kit.js';
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = ([x, y]) => ({ x: x + O, y: y + O });
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const free = (u) => !u.order || u.order.t === 'wait';
let plan = null; // where the trumpeters of Sixty Men are going, worked out anew for every call

const steps = (u, line) => { let k = 0, b = 1e9; line.forEach((p, n) => { const d = far(u, S(p)); if (d < b) { b = d; k = n; } }); return k; };
export const PLAY = {
  // lure: Bahirji rides ahead and finds the paths; before each guarded way out the first load is left for the guards, and the column goes on while they pack it; the last load is left when the pursuers are near; fight: never leaves a load; light: leaves all at once and gallops; road: over the known passes, leaving nothing; idle: nothing
  lastride(g, mode, me) {
    const T = g.task, L = file.lastride.places, act = (k) => file.lastride.act(g, k), foes = men(g, 1), P = me.find((u) => u.type === 'shivajiraider'), B = me.find((u) => u.type === 'bahirji'), W = me.filter((u) => u.type === 'jalnaload'), F = me.filter((u) => !W.includes(u) && u !== P && u !== B); if (mode === 'idle' || !P) return;
    if (!T.go || T.barred) { const C = foes.filter((u) => u.charge); for (const u of F) if (!u.rear && (free(u) || u.order.t === 'move')) { const t = nearest(u, C); if (t) g.cmdAttack([u], t); } if (T.barred && far(P, L.Patta) > 4 && free(P)) g.cmdMove([P], L.Patta.x, L.Patta.y, false); return; } // the two fights
    const way = mode === 'road' ? [[L.Pass1], [L.Exit1], [L.Pass2], [L.Exit2], [L.Patta]] : [[L.Rest1], [L.Look1, 0], [L.Exit1], [L.Rest2], [L.Look2, 1], [L.Exit2], [L.Patta]]; T.bot ??= 0; if (mode === 'light') W.forEach(() => act('last'));
    const send = (u, p, r = 3) => { if (far(u, p) > r && (free(u) || u.order.t === 'attack' && mode !== 'fight' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > r)) g.cmdMove([u], p.x + (r > 3 ? u.id % 5 - 2 : 0), p.y + (r > 3 ? (u.id >> 2) % 5 - 2 : 0), false); };
    const [goal, door = -1] = way[T.bot], column = [P, ...W], front = W.reduce((a, v) => (!a || far(v, goal) < far(a, goal) ? v : a), null), guards = foes.filter((v) => !v.hunts && [1, 3, 4].includes(v.post));
    if (mode === 'lure' && W.length) { // a load for the guards of a way out, a load for the pursuers
      if (front && guards.some((v) => !v.busy && far(v, front) < 15) && !(T.threw > g.time)) { act('first'); T.threw = g.time + 6; }
      if (T.gap && T.gap < 16 && !T.held && !(T.cast > g.time)) { act('last'); T.cast = g.time + 8; }
    }
    if (B) { const k = way.findIndex(([, d], n) => n >= T.bot && d >= 0 && T.found[d] < 1); if (k >= 0 && (way[k][1] === 0 || T.bot >= 3)) send(B, way[k][0], 2); else send(B, P, 6); } // he rides ahead to the next hidden path and stands there
    const slow = mode !== 'light' && W.length; for (const u of W) send(u, goal, 5); if (slow) send(P, W.reduce((a, v) => (far(v, goal) > far(a, goal) ? v : a)), 4); else if (mode === 'light' && F.length > 3) send(P, F.reduce((a, v) => (far(v, goal) > far(a, goal) ? v : a)), 3); else send(P, goal, 5); // the king rides with the last load, or behind his riders
    if (column.every((u) => far(u, goal) < 8) && (door < 0 || T.found[door] >= 1)) T.bot = Math.min(way.length - 1, T.bot + 1);
    for (const u of F) { const t = nearest(u, foes.filter((v) => far(v, mode === 'light' ? u : P) < (mode === 'lure' ? 6 : 9))); if (t) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (mode === 'light') send(u, goal, 6); else send(u, P, 5); }
  },
  // two: eight at the fields, the others at stone and wood, the last five build Sajra, then Gojra; two guns to each; the soldiers meet every sortie, the riders catch the grain, Narahari Rudra stays in the camp; camp: works and guards, but never builds; hasty: everybody builds at once, nobody sows; idle: nothing
  vellore(g, mode, me) {
    const T = g.task, L = file.vellore.places, foes = men(g, 1), V = me.filter((u) => u.type === 'villager'), C = me.filter((u) => u.type === 'cannon'), H = me.filter((u) => u.type === 'marathahorse'), N = me.find((u) => u.type === 'narahari'), F = me.filter((u) => !V.includes(u) && !C.includes(u) && !H.includes(u) && u !== N && !u.def.unarmed), R = g.players[0].res; if (mode === 'idle') return; if (N && far(N, L.CAMP) > 4 && free(N)) g.cmdMove([N], L.CAMP.x + 2, L.CAMP.y + 1, false); if (T.asks) { file.vellore.act(g, 'terms'); return; }
    const mine = (type) => g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && e.type === type && !e.dead), towers = (h) => mine('tower').filter((e) => far(e, h) < L.TOP), h = L.HILLS.find((q) => towers(q).filter((e) => e.built).length < 3), farmers = mode === 'hasty' ? 0 : 8;
    const stone = g.ents.filter((e) => e.type === 'stone' && !e.dead), trees = g.ents.filter((e) => e.type === 'tree' && !e.dead);
    V.forEach((u, n) => {
      if (n < farmers) { if (free(u) || u.order.t === 'move') { const f = mine('farm').filter((e) => e.built && !V.some((v) => v !== u && v.order && v.order.id === e.id)), t = nearest(u, f); if (t) g.cmdGather([u], t); else if (!mine('farm').some((e) => !e.built) && R.wood >= 60) { const c = L.CAMP; for (let r = 5; r < 13; r += 2) for (let q = 0; q < 10; q++) { const x = Math.round(c.x + Math.cos(q + 3) * r), y = Math.round(c.y + Math.sin(q + 3) * r); if (g.canPlace(0, 'farm', x, y)) { g.placeBuilding(0, 'farm', x, y, [u]); return; } } } } return; }
      if (n >= V.length - 5 && mode !== 'camp' && h) { const site = towers(h).find((e) => !e.built) || towers(h).find((e) => e.hp < e.maxHp * 0.6); if (site) { if (!u.order || u.order.id !== site.id) g.cmdBuild([u], site); return; } if (R.wood >= 50 && R.stone >= 120 && n === V.length - 1) for (const [x, y] of [[-4, 1], [2, -4], [2, 3], [-3, -4]]) if (g.canPlace(0, 'tower', Math.round(h.x) + x, Math.round(h.y) + y)) { g.placeBuilding(0, 'tower', Math.round(h.x) + x, Math.round(h.y) + y, [u]); return; } if (far(u, h) > 6 && free(u)) g.cmdMove([u], h.x, h.y, false); return; }
      if (free(u)) { const t = nearest(L.CAMP, n % 3 ? stone : trees); if (t) g.cmdGather([u], t); }
    });
    if (mode !== 'camp') C.forEach((u, n) => { const k = n % 2 ? 1 : 0, q = L.HILLS[k]; if (towers(q).filter((e) => e.built).length > 2 && far(u, q) > 4 && free(u)) g.cmdMove([u], q.x + (n > 1 ? 1 : 0), q.y + 1, false); });
    const sacks = g.ents.filter((e) => e.type === 'grainbearer' && !e.dead), bad = foes.filter((v) => far(v, L.GATE) > 12), post = h && towers(h).length && T.night % 3 === 1 ? { x: (L.CAMP.x + L.CAMP.x) / 2 - 3, y: L.CAMP.y - 10 } : { x: L.CAMP.x - 5, y: L.CAMP.y - 6 };
    const s = nearest(L.GATE, sacks); for (const u of H) { if (s) { if (far(s, L.GATE) > 11) g.cmdMove([u], s.x, s.y, false); else if (far(u, L.GATE) < 14) g.cmdMove([u], L.CAMP.x, L.CAMP.y - 12, false); } else if (free(u) && far(u, post) > 6) g.cmdMove([u], post.x, post.y, false); }
    for (const u of F) { const t = nearest(u, bad); if (t) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (far(u, post) > 6 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], post.x, post.y, false); }
  },
  // once: holds Vajragad until its wall is open and few are left, then the great fort; one sortie, after a storm is beaten; back behind the wall when the guns are dumb; never: the same without the sortie; out: everybody at the guns as soon as they stand; idle: nothing
  // quiet: with the wedding, then through the kitchen wall, the servants out first, the Khan, and home; cruel: the same, but nobody lets the servants out; bold: as quiet, but home by the main street; rush: no waiting, straight to the wall behind the house; idle: nothing
  // trap: lets the whole column in, then holds barrier, pool and way back, and takes her terms; early: drums at once; charge: everybody at the nearest enemy; refuse: never answers her; idle: nothing
  umberkhind(g, mode, me) {
    const T = g.task, P = one(g, 'shivaji'), foes = men(g, 1); if (mode === 'idle' || !P) return; const L = file.umberkhind.places;
    if (T.truce) { if (mode !== 'refuse') file.umberkhind.act(g, 'terms'); return; }
    if (!T.sign) { if (mode === 'early' || mode === 'charge' && g.time > 5 || L.inside(T) > 4) file.umberkhind.act(g, 'sign'); return; }
    const spots = [L.BLOCK, L.SPRING, L.TAIL], home = (u) => u === P || u.band === 1 ? 0 : u.band === 4 ? 2 : u.band === 2 ? 1 : u.band === undefined ? u.id % 3 : u.id % 2 ? 1 : 2;
    for (const u of me) {
      if (mode === 'charge') { if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } continue; }
      const p = L.stand(home(u)), t = nearest(u, foes.filter((v) => far(v, p) < 7)); if (u === P && (P.hp < P.maxHp * 0.95 || g.task.village)) { // he stays behind the men: the gorge is narrow, and nobody gets out of the crowd in time
        const q = L.stand(3); if (far(u, q) > 2 && u.order?.t !== 'move') g.cmdMove([u], q.x, q.y, false); continue; }
      if (t) { if (free(u)) g.cmdAttack([u], t); } else if (far(u, p) > 3 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], p.x - 1 + u.id % 3, p.y - 1 + (u.id >> 2) % 3, false);
    }
  },
  // three: a third of the riders beside each part of the train, a few free ones with Shivaji Maharaj help where it is attacked and bring loads back; front: everybody stays at the head of the train; guns: straight at the camp of the guns; idle: nothing
  dindori(g, mode, me) {
    const T = g.task, L = file.dindori.places, P = one(g, 'shivajirides'), foes = men(g, 1), loads = g.ents.filter((e) => e.type === 'packload' && !e.dead); if (mode === 'idle' || !P) return;
    if (mode === 'guns') { for (const u of me) if (free(u)) g.cmdMove([u], L.GUNS.x, L.GUNS.y, true); return; }
    if (mode === 'front') { const k = [0, 1, 2].find((q) => T.moves[q] >= 0), c = L.part(T, k ?? 0); for (const u of me) { if (!free(u)) continue; const t = nearest(u, foes.filter((v) => far(v, c) < 9)); if (t) g.cmdAttack([u], t); else if (far(u, c) > 6) g.cmdMove([u], c.x, c.y, false); } return; }
    const riders = me.filter((u) => u !== P), left = [0, 1, 2].filter((k) => T.moves[k] >= 0), led = loads.filter((v) => v.led);
    riders.forEach((u, n) => {
      const roam = n % 4 === 3 || u.type === 'prataprao' && n % 2, k = left[n % left.length] ?? 0, c = L.part(T, k), thief = led.length && roam ? g.byId.get(nearest(u, led).led) : null, hit = [0, 1, 2].find((q) => T.moves[q] === 2);
      if (thief && far(thief, L.GUNS) > 11) { if (!u.order || u.order.id !== thief.id) g.cmdAttack([u], thief); return; }
      const post = roam && hit !== undefined ? L.part(T, hit) : c, t = nearest(u, foes.filter((v) => !v.gun && far(v, post) < 10)); if (t && free(u)) g.cmdAttack([u], t); else if (!t && far(u, post) > 8 && (free(u) || u.order.t === 'attack' || Math.hypot(u.order.x - post.x, u.order.y - post.y) > 5)) g.cmdMove([u], post.x, post.y, false);
    });
    P.away = P.hp < P.maxHp * (P.away ? 0.8 : 0.55) ? 1 : 0; const c = P.away ? L.along(L.HILLS - 1) : L.part(T, left[Math.floor(left.length / 2)] ?? 0); if (far(P, c) > 6 && (P.away ? !P.order || P.order.t !== 'move' : free(P))) g.cmdMove([P], c.x, c.y, false);
  },
  // sound: the four trumpeters go to four sides, the others hide with Kondaji near the rock; all blow together, then they close in on the gate; fight: swords only; together: all in one body, trumpets too; idle: nothing
  panhala1673(g, mode, me) {
    const T = g.task, L = file.panhala1673.places, up = me.filter((u) => u.up), foes = men(g, 1), A = one(g, 'kondaji'), act = file.panhala1673; if (mode === 'idle' || !A) return; if (T.up < 21 || T.won) return;
    if (T.gate) { // first light: everybody to the gate, and they fight there together
      const back = foes.filter((v) => v.is === 'back'), G = L.INSIDE; for (const u of up) { if (u === A && u.hp < u.maxHp * 0.5) { const q = { x: G.x, y: G.y - 9 }; if (far(u, q) > 3) g.cmdMove([u], q.x, q.y, false); continue; } const f = nearest(u, back); if (f && far(f, G) < 11) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], f); } else if (far(u, G) > 4 && (free(u) || (u.order.t === 'move' && Math.hypot(u.order.x - G.x, u.order.y - G.y) > 5))) g.cmdMove([u], G.x, G.y, false); } return;
    }
    const horn = up.filter((u) => u.horn), rest = up.filter((u) => !u.horn), can = act.acts(g).length;
    if (mode !== 'sound') { if (mode === 'together' && can && T.up > 20) act.act(g, 'trumpets'); for (const u of up) { if (mode === 'together' && u.horn) { if (far(u, A) > 2) g.cmdMove([u], A.x, A.y, false); continue; } if (free(u)) { const t = nearest(u, foes.filter((v) => v.is !== 'out')); if (t) g.cmdAttack([u], t); } } return; }
    // Nothing here is a place learnt by heart. The player sees the six groups of houses, the lamps, the watchmen with their lights, the rings round his trumpeters and the crowd at the gate, and that is all this one uses:
    // before the first call four places from which the houses lie inside the rings, well apart, away from lamps and houses, each reached by a way round the light; after a call new places round the frightened crowd.
    const watch = foes.filter((v) => v.is === 'watch'), lamps = g.ents.filter((e) => e.lit && !e.dead), quiet = !T.alarm, every = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 1), scared = every.filter((v) => v.is === 'gate' || v.is === 'runs'), rest0 = foes.filter((v) => v.is !== 'out' && v.is !== 'house');
    const risk = (x, y) => { const p = { x, y }; if (!quiet) return foes.some((v) => v.is === 'hunts' && far(v, p) < 4) ? 6 : 0; return (L.WARDS.some((w) => far(w, p) < 5.5) ? 40 : 0) + (lamps.some((e) => far(e, p) < 5.5) ? 40 : 0) + (watch.some((v) => far(v, p) < 8) ? 60 : 0); };
    const field = (goal) => { // how far it is to the goal from every open tile round the fort, dearer where one would be seen
      const N = g.map.size, d = new Map(), key = (i, j) => j * N + i, rows = [[[Math.floor(goal.x), Math.floor(goal.y), 0]]]; d.set(key(Math.floor(goal.x), Math.floor(goal.y)), 0);
      for (let c = 0; c < rows.length; c++) for (const [i, j, v] of rows[c] || []) { if (d.get(key(i, j)) !== v) continue; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const x = i + a, y = j + b; if (!g.map.inside(x, y) || !g.map.passable(x, y, 0) || far({ x, y }, L.INSIDE) > 60) continue; const w = v + (a && b ? 3 : 2) + risk(x + 0.5, y + 0.5), k = key(x, y); if (w < (d.get(k) ?? 1e9)) { d.set(k, w); (rows[w] ||= []).push([x, y, w]); } } }
      return (x, y) => d.get(key(Math.floor(x), Math.floor(y))) ?? 1e9;
    };
    const lead = (u, goal) => { const f = field(goal); let i = Math.floor(u.x), j = Math.floor(u.y); for (let n = 0; n < 5; n++) { let best = null; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) if (f(i + a, j + b) < (best ? f(best[0], best[1]) : f(i, j))) best = [i + a, j + b]; if (!best) break; [i, j] = best; } return { x: i + 0.5, y: j + 0.5 }; }; // the next few steps of the cheapest way
    if (!plan || plan.calls !== (T.calls || 0) || plan.time > g.time || (T.calls && can && g.time > plan.time + 12 && L.good(horn).length < 3)) {
      const spots = [];
      if (!T.calls) { // where the houses are heard from
        const from = field(L.TOP), cand = []; for (let x = Math.floor(L.INSIDE.x) - 50; x < L.INSIDE.x + 50; x += 2) for (let y = Math.floor(L.INSIDE.y) - 50; y < L.INSIDE.y + 50; y += 2) if (g.map.inside(x, y) && g.map.passable(x, y, 0) && from(x, y) < 1e9 && !risk(x + 0.5, y + 0.5)) cand.push({ x: x + 0.5, y: y + 0.5, walk: from(x, y) / 2 });
        const hears = (c, w) => far(c, w) < L.SOUND - 2.5; for (const c of cand) c.hears = L.WARDS.map((w) => hears(c, w)); let top = -1e9;
        for (const first of cand) { // every place is tried as the first one; the other three are added by what they bring
          const set = [first], got = new Set(first.hears.map((h, k) => (h ? k : -1)));
          for (let n = 1; n < 4; n++) { let best = null, worth = -1e9; for (const c of cand) { if (set.some((q) => far(q, c) < 12)) continue; const v = c.hears.filter((h, k) => h && !got.has(k)).length * 100 + c.hears.filter(Boolean).length * 10 - c.walk * 0.5; if (v > worth) { worth = v; best = c; } } if (!best) break; set.push(best); best.hears.forEach((h, k) => { if (h) got.add(k); }); }
          got.delete(-1); const all = got.size * 1000 + set.length * 100 - set.reduce((q, c) => q + c.walk, 0) * 0.3; if (all > top) { top = all; spots.length = 0; spots.push(...set); }
        }
      } else { // round those who are afraid, each in a new place, apart
        const at = scared.length ? [L.INSIDE] : rest0.length ? rest0 : [L.INSIDE], G = { x: at.reduce((q, v) => q + v.x, 0) / at.length, y: at.reduce((q, v) => q + v.y, 0) / at.length }, cand = [];
        for (let x = Math.floor(G.x) - 11; x <= G.x + 11; x++) for (let y = Math.floor(G.y) - 11; y <= G.y + 11; y++) { const c = { x: x + 0.5, y: y + 0.5 }, d = far(c, G); if (d > 3 && d < 10.5 && g.map.inside(x, y) && g.map.passable(x, y, 0) && !foes.some((v) => v.is === 'hunts' && far(v, c) < 4)) cand.push(c); }
        const four = horn.slice(0, 4), from = four.map((u) => field(u)), orders = [[0, 1, 2, 3], [1, 2, 3, 0], [2, 3, 0, 1], [3, 0, 1, 2], [3, 2, 1, 0], [2, 1, 0, 3], [1, 0, 3, 2], [0, 3, 2, 1], [0, 2, 1, 3], [1, 3, 0, 2], [2, 0, 3, 1], [3, 1, 2, 0]]; let top = -1e9;
        for (const order of orders) { // who chooses first matters where there is little room: several turns are tried, the one that places most men well is taken
          const set = four.map(() => null); let sum = 0; for (const k of order) { const u = four[k]; if (!u) continue; const ok = cand.filter((c) => (!u.from || far(c, u.from) > 5.8) && !set.some((q) => q && far(q, c) < 9.8) && from[k](c.x, c.y) < 1e9), c = ok.sort((a, b) => from[k](a.x, a.y) - from[k](b.x, b.y))[0] || null; set[k] = c; sum += c ? 1000 - from[k](c.x, c.y) / 2 : 0; }
          if (sum > top) { top = sum; spots.length = 0; spots.push(...set); }
        }
        four.forEach((u, k) => { if (!spots[k]) { let best = null; for (let x = Math.floor(G.x) - 24; x <= G.x + 24; x += 2) for (let y = Math.floor(G.y) - 24; y <= G.y + 24; y += 2) { const c = { x: x + 0.5, y: y + 0.5 }; if (from[k](c.x, c.y) < 1e9 && !spots.some((q) => q && far(q, c) < 9.8) && (!best || from[k](c.x, c.y) < from[k](best.x, best.y))) best = c; } spots[k] = best; } }); // no good place left for him: out of the others' way
      }
      plan = { calls: T.calls || 0, time: g.time, spots, ids: horn.slice(0, 4).map((u) => u.id) };
    }
    const spots = plan.spots, mineOf = new Map(); if (!T.calls) { const left = [...spots]; for (const u of [...horn.slice(0, 4)].sort((a, b) => a.id - b.id)) { const q = left.sort((a, b) => b.walk - a.walk)[0]; if (q) { mineOf.set(u, q); left.shift(); } } } else horn.forEach((u) => { const k = plan.ids.indexOf(u.id); if (k >= 0 && spots[k]) mineOf.set(u, spots[k]); });
    for (const u of horn) { const p = mineOf.get(u); if (!p) continue;
      if (quiet) { const v = nearest(u, watch), d = v ? far(u, v) : 99; if (d < 6.5) { g.cmdMove([u], u.x + (u.x - v.x) / d * 4, u.y + (u.y - v.y) / d * 4, false); continue; } }
      if (T.calls && far(u, p) <= 1.5 && !u.order) { // he has arrived and a ring of his is still red: a step further, as the player would send him
        const near = horn.find((v) => v !== u && far(u, v) < 9.6), back = u.from && far(u, u.from) < 5.6 ? u.from : near; if (back) { const d = far(u, back) || 1, x = u.x + (u.x - back.x) / d * 1.6, y = u.y + (u.y - back.y) / d * 1.6; if (g.map.passable(Math.floor(x), Math.floor(y), 0)) g.cmdMove([u], x, y, false); } continue; }
      if (far(u, p) > 1.5) { const q = far(u, p) < 4 ? p : lead(u, p); if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - q.x, u.order.y - q.y) > 1.5) g.cmdMove([u], q.x, q.y, false); } }
    const there = horn.filter((u) => mineOf.get(u) && far(u, mineOf.get(u)) < 2.5).length, well = L.good(horn).length;
    if (can && well >= 3 && (there >= Math.min(4, horn.length, spots.filter(Boolean).length) || (T.alarm && !T.calls) || (T.calls && there >= 3) || (T.calls && g.time > plan.time + 40))) act.act(g, 'trumpets');
    if (T.alarm) for (const u of rest) if (free(u)) { const t = nearest(u, foes.filter((v) => ['house', 'hunts'].includes(v.is) && (far(v, A) < 13 || v.is === 'hunts' && far(v, A) < 18))); if (t) g.cmdAttack([u], t); else if (u !== A && far(u, A) > 5) g.cmdMove([u], A.x, A.y, false); else if (u === A && T.duel) { const v = nearest(u, foes.filter((q) => q.is === 'hunts')); if (v) g.cmdAttack([u], v); } }
  },
  // lure: the riders show themselves, run to the west and south-west until the enemy's horses are tired, and ride back round them; the foot goes for the camp at the same time; charge: everybody straight at the camp; foot: only Moropant's men, the riders wait; idle: nothing
  // both: one row of trees at each of the three narrow places, then six ladders, the soldiers behind the bank, over the east wall together; north: the same over the north wall; ladders: never a tree on the road; road: trees at all three places and no ladder; idle: nothing
  ponda(g, mode, me) {
    const T = g.task, L = file.ponda.places, foes = men(g, 1), A = me.filter((u) => u.type === 'axeman'), D = me.filter((u) => u.type === 'miner'), F = me.filter((u) => !A.includes(u) && !D.includes(u) && u.def.cls !== 'cav'), H = me.filter((u) => u.def.cls === 'cav'), e = mode === 'north' ? 1 : 0, at = L.SITES[e].foot; if (mode === 'idle') return;
    const spread = (list, p, r) => { for (const u of list) if (far(u, p) > r && (free(u) || u.order.t === 'attack' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 5)) g.cmdMove([u], p.x - 1.5 + u.id % 4, p.y - 1.5 + (u.id >> 2) % 4, false); };
    const k = mode === 'ladders' ? -1 : [0, 1, 2].find((n) => !T.B[n].gone && (T.B[n].level || 0) < 1) ?? -1, ok = k >= 0 && !foes.some((v) => v.relief && far(v, L.SPOTS[k]) < 4);
    if (T.wood < 3) T.fetch = 0; if (ok && (T.wood >= 32 || T.fetch) && T.S[e].step > 1) { T.fetch = 1; const q = L.SPOTS[k]; spread(A, { x: q.x - 2, y: q.y + 2 }, 4); } else spread(A, L.WOOD, 7);
    spread(D, at, 4); spread(H, L.GATE, 9); const sally = foes.filter((v) => v.sally);
    if (sally.length) { for (const u of [...F, ...H]) if (u.type !== 'shivajiraja' && (free(u) || u.order.t === 'move')) { const t = nearest(u, sally); if (far(t, u) < 22) g.cmdAttack([u], t); } return; }
    const up = T.S[e].up; if (mode !== 'road' && T.S[e].step > 2 && !(ok && mode !== 'ladders' && T.wood < 70) && T.ladders + (T.queue || 0) + (T.making ? 1 : 0) + up < 6 && T.wood >= 30) file.ponda.act(g, 'ladder');
    if (T.ladders + up >= 6 || up && T.ladders) file.ponda.act(g, 'climb');
    for (const u of F) { if (L.inYard(u)) { const t = nearest(u, foes.filter((v) => L.inYard(v))); if (t && free(u)) g.cmdAttack([u], t); continue; } if (u.type === 'shivajiraja' && T.S[e].step < 3) continue; spread([u], T.S[e].step > 1 ? at : e ? { x: at.x + 14, y: at.y + 1 } : { x: at.x + 13, y: at.y + 1 }, 4.5); }
  },
  // truce: a third of the riders at each water, help for the one they ride at, drinks by turns, lets him go; then holds the pass round Hambirrao with a few at the western hill, and calls whenever he has breath; sunset: the same, but no truce; camp: everybody at the enemy's tents; mute: as truce, but Hambirrao stays behind and is silent; idle: nothing
  umrani(g, mode, me) {
    const T = g.task, L = file.umrani.places, foes = men(g, 1); if (mode === 'idle') return;
    if (T.part === 2) { if (T.asks && !T.choice) file.umrani.act(g, mode === 'sunset' ? 'fight' : 'truce'); for (const u of me) { const w = L.WATER[1], t = T.choice === 'fight' && nearest(u, foes.filter((v) => far(v, w) < 14)); if (t) { if (free(u)) g.cmdAttack([u], t); } else if (free(u) && far(u, w) > 8) g.cmdMove([u], w.x + 3, w.y + 2, false); } return; }
    if (mode === 'whole' && T.part !== 2) { // whole troops, one place each, and nothing more: a third at every water; later two thirds in the pass and a third at the western road
      if (T.part === 1) { for (const u of me) { const w = L.WATER[u.id % 3], c = L.CAMP, d = far(c, w), at = { x: w.x + (c.x - w.x) / d * (w.r + 2.5), y: w.y + (c.y - w.y) / d * (w.r + 2.5) }; if (free(u) && far(u, w) > w.r + 9) g.cmdMove([u], at.x, at.y, true); } return; }
      if (T.down && me.some((u) => u.heart < 60)) file.umrani.act(g, 'voice'); for (const u of me) if (!u.seven) { const at = u.id % 3 || u.type === 'hambirrao' ? { x: L.PASS.x - 6, y: L.PASS.y - 2 } : { x: L.WEST.x + 4, y: L.WEST.y - 7 }; if (free(u) && far(u, at) > 6) g.cmdMove([u], at.x, at.y, u.type !== 'hambirrao'); } return;
    }
    if (mode === 'chase' && T.part === 1) { const w = L.WATER[[...foes].reverse().find((v) => v.goes !== undefined && !v.full && !v.host)?.goes ?? 1], c = L.CAMP, d = far(c, w), at = { x: w.x + (c.x - w.x) / d * (w.r + 2.5), y: w.y + (c.y - w.y) / d * (w.r + 2.5) }; for (const u of me) if (free(u) && far(u, w) > w.r + 9) g.cmdMove([u], at.x, at.y, true); return; } // the whole army to whichever water was called last
    if (T.part === 1) {
      if (mode === 'camp') { for (const u of me) if (free(u)) g.cmdMove([u], L.CAMP.x, L.CAMP.y, true); return; }
      const goes = [0, 1, 2].map((k) => foes.filter((v) => v.goes === k && !v.full).length), busy = goes.map((n, k) => k).filter((k) => goes[k]); if (!busy.length) file.umrani.act(g, 'drink');
      for (const u of me) {
        const own = u.id % 3, k = busy.length && !goes[own] && u.id % 2 ? busy[u.id % busy.length] : busy.length === 3 || goes[own] ? own : busy.length && u.id % 2 ? busy[0] : own, w = L.WATER[k];
        if (u.def.hero && u.hp < u.maxHp * 0.45) { const q = L.WATER[0]; if (free(u) || u.order.t === 'attack') g.cmdMove([u], q.x - 3, q.y + 2, false); continue; }
        const t = nearest(u, foes.filter((v) => v.goes === k && !v.full && far(v, w) < 14)); if (t) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (far(u, w) > w.r + 4 && (free(u) || u.order.t === 'attack' || k !== own)) { const c = L.CAMP, d = far(c, w), q = w.r + 2.5; g.cmdMove([u], w.x + (c.x - w.x) / d * q - 1 + u.id % 3, w.y + (c.y - w.y) / d * q - 1 + (u.id >> 2) % 3, false); }
      } return;
    }
    if (!T.down) { for (const u of me) if (free(u) && !u.seven && far(u, L.PASS) > 12) g.cmdMove([u], L.PASS.x - 7 + u.id % 4, L.PASS.y - 3 + (u.id >> 2) % 4, false); return; }
    const H = one(g, 'hambirrao'), hold = { x: L.PASS.x - 6, y: L.PASS.y - 2 }; if (!H) return;
    if (mode !== 'mute' && me.some((u) => u.heart < 60)) file.umrani.act(g, 'voice');
    for (const u of me) {
      if (u === H) { if (mode === 'mute') { if (far(u, L.NORTH) > 8) g.cmdMove([u], L.NORTH.x + 3, L.NORTH.y + 1, false); continue; } const run = g.ents.find((v) => v.runs && !v.dead && far(v, H) < 22), t = nearest(u, foes.filter((v) => far(v, u) < 5)); if (u.hp < u.maxHp * 0.4) { if (far(u, L.ARMY) > 3) g.cmdMove([u], L.ARMY.x, L.ARMY.y, false); } else if (run) g.cmdMove([u], run.x, run.y, false); else if (t) { if (free(u)) g.cmdAttack([u], t); } else if (far(u, hold) > 3) g.cmdMove([u], hold.x, hold.y, false); continue; }
      const slip = u.id % 3 === 0 && nearest(L.NORTH, foes.filter((v) => far(v, L.NORTH) < far(L.ARMY, L.NORTH) + 6)); if (slip) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], slip); continue; }
      const west = foes.some((v) => v.way === 2) && u.id % 3 === 0, p = west ? { x: L.WEST.x + 4, y: L.WEST.y - 7 } : hold, t = nearest(u, foes.filter((v) => far(v, p) < 11 || far(v, u) < 4)); if (t) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (far(u, p) > 5 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], p.x - 2 + u.id % 4, p.y - 2 + (u.id >> 2) % 4, false);
    }
  },
  salher(g, mode, me) {
    const T = g.task, L = file.salher.places, foes = men(g, 1), horse = foes.filter((u) => u.horse), ride = me.filter((u) => u.band === 1), foot = me.filter((u) => u.band === 2); if (mode === 'idle') return;
    if (mode === 'lure') { const weak = me.filter((u) => u.def.hero && u.hp < u.maxHp * (u.away ? 0.85 : T.shock ? 0.5 : 0.75)); for (const u of me) if (u.def.hero) u.away = weak.includes(u) ? 1 : 0; for (const u of weak) if (!u.order || u.order.t !== 'move') { const p = T.won ? L.CAMP : u.band === 1 ? L.WEST : L.EAST; if (far(u, p) > 3) g.cmdMove([u], p.x, p.y, false); } for (const list of [ride, foot]) for (const u of weak) if (list.includes(u)) list.splice(list.indexOf(u), 1); me = me.filter((u) => !weak.includes(u)); }
    const storm = (list) => { for (const u of list) if (free(u)) { const t = nearest(u, foes.filter((v) => !v.runs && far(v, L.CAMP) < 20)); if (t && far(u, L.CAMP) < 16) g.cmdAttack([u], t); else g.cmdMove([u], L.CAMP.x - 2 + u.id % 5, L.CAMP.y - 2 + (u.id >> 2) % 5, false); } };
    if (T.won && !T.path) { for (const u of me) if (free(u)) { const t = nearest(u, foes.filter((v) => !v.runs && far(v, L.CAMP) < 14)); if (t) g.cmdAttack([u], t); else if (far(u, L.CAMP) > 7) g.cmdMove([u], L.CAMP.x - 2 + u.id % 5, L.CAMP.y - 2 + (u.id >> 2) % 5, false); } return; }
    if (T.won) { for (const u of me) if (free(u)) { const t = nearest(u, foes.filter((v) => v.below)); if (t && far(u, L.PATH) < 16) g.cmdAttack([u], t); else g.cmdMove([u], L.PATH.x + 6, L.PATH.y + 8, false); } return; }
    if (mode === 'charge') { storm(me); return; } if (mode === 'foot') { storm(foot); return; }
    const lines = [[-8, 7], [8, 8], [-8, -8]], next = T.H.findIndex((h, k) => h.is === 'camp' && horse.some((u) => u.horse === k + 1)), chase = T.H.some((h) => h.is === 'chase');
    if (!T.shock && !T.hit && !T.stormed) {
      const row = [S([46, 74]), L.WEST, L.FAR]; if (chase) { if (!T.running) for (const u of ride) u.step = 0; T.running = 1; for (const u of ride) { if (far(u, row[u.step]) < 5 && u.step < 2) u.step++; const p = row[u.step]; if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 3) g.cmdMove([u], p.x - 1 + u.id % 3, p.y - 1 + (u.id >> 2) % 3, false); } return; }
      if (T.running) { T.running = 0; T.rested = g.time + 6; for (const u of ride) { u.order = null; u.path = null; } } if (g.time < (T.rested || 0)) { for (const u of ride) if (free(u)) g.cmdMove([u], L.WEST.x, L.WEST.y, false); return; }
      if (next >= 0) { for (const u of ride) if (free(u)) g.cmdMove([u], L.CAMP.x + lines[next][0] * 1.3, L.CAMP.y + lines[next][1] * 1.3, false); return; }
    }
    if (!T.stormed) { T.stormed = 1; for (const u of me) { u.order = null; u.path = null; } } storm(me);
  },
  // gate: gathers on top until the rope breaks, goes along the northern edge to the gate, opens it, then both brothers against Uday Bhan; fort: at the nearest enemy as soon as he is up; idle: nothing (the men at the rope climb by themselves)
  sinhagad(g, mode, me) {
    const T = g.task, L = file.sinhagad.places, A = one(g, 'tanaji'), B = one(g, 'suryaji'), foes = men(g, 1), up = me.filter((u) => u.up), out = me.filter((u) => u.band === 2 || u === B); if (mode === 'idle') return;
    if (mode === 'fort') { for (const u of up) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    for (const u of out) if (!T.open && far(u, L.GATE) > 9 && free(u)) g.cmdMove([u], L.GATE.x - 1 + u.id % 3, L.GATE.y - 7 - u.id % 3, false);
    if (!T.open) {
      if (!T.go && (T.up < 16 || (T.up < 30 && T.snap < 0) && !T.loud)) return; T.go = 1; if (T.waver) return;
      const way = [S([50, 56]), S([60, 48.5]), L.INSIDE]; for (const u of up) { u.step ??= 0; const p = way[u.step], t = nearest(u, foes); if (t && far(t, u) < (T.loud ? 6 : u.step === 2 ? 5 : 0)) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); continue; } if (far(u, p) < 3 && u.step < 2) { u.step++; } if (free(u) || Math.hypot(u.order.x - way[u.step].x, u.order.y - way[u.step].y) > 3) g.cmdMove([u], way[u.step].x - 1 + u.id % 3, way[u.step].y + u.id % 3, false); } return;
    }
    if (T.stand && g.time < T.stand + 55 && (T.up < 31 && me.some((u) => u.band === 1 && !u.up) || g.time < T.stand + 45) && !T.waver) { for (const u of me) if ((u.up || u.band !== 1) && far(u, L.INSIDE) > 5) g.cmdMove([u], L.INSIDE.x - 2 + u.id % 5, L.INSIDE.y + u.id % 4, false); return; } // the pause before the hall
    if (T.line && T.line < 3) { const L = foes.filter((u) => u.line), own = me.filter((u) => u.up || u.band !== 1), hurt = own.filter((u) => u.hp < u.maxHp * 0.75).length; if (T.rest !== T.line) { if (hurt > own.length * 0.2 && L.every((v) => own.every((u) => far(u, v) > 9.5))) return; T.rest = T.line; } } // draw breath before each of the last two places
    if (T.waver && B) { const t = nearest(B, up); if (t) g.cmdMove([B], t.x, t.y, false); }
    for (const u of me) { if (u === B && T.waver) continue; if (!u.up && u.band === 1) continue; if ((u === A || u === B) && u.hp < u.maxHp * 0.4) { if (far(u, L.INSIDE) > 3) g.cmdMove([u], L.INSIDE.x, L.INSIDE.y, false); continue; } if (free(u) || (u.order.t === 'move' && far(u, L.INSIDE) < 10)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } }
  },
  pune(g, mode, me) {
    const T = g.task, P = one(g, 'shivaji'); if (mode === 'idle' || !P) return; const at = (x, y) => S([x + 19, y + 19]), first = me.filter((u) => u === P || u.band === 1 || (T.woke && far(u, at(30, 26)) < 16)), to = (us, p, r = 1.6) => { for (const u of us) if (far(u, p) > r && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 2)) g.cmdMove([u], p.x + (u.id % 3 - 1) * 0.7, p.y + (u.id % 2) * 0.7, false); };
    const guest = g.ents.find((u) => u.role === 'wedding' && !u.dead), old = g.ents.some((e) => e.old && !e.dead), K = g.ents.find((u) => u.type === 'shaistakhan' && !u.dead);
    if (T.struck) { // home by the lanes along the river; bold: down the main street
      if (mode === 'bold') { to(me, at(-8, 64), 2); return; } const way = [[30.5, 27], [21.5, 25.5], [10, 34], [1, 46], [-8, 64]]; if (P && mode === 'quiet') { me = me.filter((u) => u === P || far(u, P) > 21); } // those near the Maharaj go with him by themselves
      for (const u of me) { if (u === P && P.hp > P.maxHp / 2 && me.length > 8 && me.filter((v) => far(v, P) < 5).length < 6) { if (u.order && u.order.t === 'move') g.cmdStop([u]); continue; } if (u.band > 1 && far(u, at(32, 33)) > 18) { to([u], at(...(u.band === 3 && u.y < at(0, 46).y ? way[3] : way[4])), 2); continue; } u.stage ??= u.y < at(0, 29).y ? 1 : 0; if (far(u, at(...way[u.stage])) < 3 && u.stage < 4) u.stage++; /* others may stand on the corner itself */ to([u], at(...way[u.stage]), 1); } return;
    }
    const lane = (b, way) => { const us = me.filter((u) => u.band === b), h = us[0]; if (!h || T.loud) return; T.bot ??= {}; const k = T.bot[b] ||= 1, p = at(...way[k - 1]), next = way[k]; if (us.filter((u) => far(u, p) < 4).length > us.length * 0.7 && next) { const r = g.ents.find((u) => u.lamp && u.round === 0 && !u.dead); if (!next[2] || !r || far(r, at(...next)) > 11) T.bot[b]++; } to(us, p, 4); };
    if (mode !== 'rush') { if (old) { lane(2, [[27, 64], [18.5, 54], [19.2, 40, 1], [18.5, 33.5], [21, 24, 1], [29.5, 19]]); lane(3, [[13, 27], [20, 24, 1], [29.5, 21]]); } if (guest) return; } // the first band walks along by itself
    if (old) { const lamp = g.ents.find((u) => u.lamp && u.round === 0 && !u.dead), c = lamp && far(lamp, at(30.5, 27)); if (!T.loud && mode !== 'rush' && lamp && P.x > at(43, 0).x && lamp.x > at(27, 0).x) return; T.loud || mode === 'rush' || !lamp || c > 9 || first.some((u) => u.y > at(0, 25).y && far(u, at(30.5, 28)) < 2 && c > 7) ? to(first, at(30.5, 27.7), 1.4) : to(first, at(29.5, 22), 2); return; }
    if (mode !== 'cruel') file.pune.act(g, 'free');
    const foes = men(g, 1).filter((u) => far(u, at(32, 37)) < 11);
    if (T.hush && !T.son) { // through the house: first the guards who are near, then all together to the next door
      const D = file.pune.doors(g).filter((d) => !d.done).sort((a, b) => far(a, P) - far(b, P))[0], n = foes.filter((f) => first.some((u) => far(u, f) < 9));
      if (D && g.time > T.woke + 9) { for (const u of first) { const f = !(u === P && P.hp < P.maxHp * 0.5) && nearest(u, n); if (f) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], f); } else if (far(u, D) > 2.3 && (free(u) || (u.order.t === 'move' && Math.hypot(u.order.x - D.x, u.order.y - D.y) > 1.5))) g.cmdMove([u], D.x, D.y, false); } return; }
    }
    for (const u of first) { if (u === P && P.hp < P.maxHp * 0.65) { to([u], at(30, 32), 1); continue; } if (K && !K.fled) { if (u.order?.id !== K.id) g.cmdAttack([u], K); } else if (free(u)) { const t = u.x > at(25, 0).x && u.y > at(0, 30).y && nearest(u, foes); if (t) g.cmdAttack([u], t); else g.cmdMove([u], at(34, 33).x, at(34, 33).y, false); } }
  },
  purandar1665(g, mode, me) {
    const cell = ([x, y]) => S([55 + (x - 36) * 1.3, 55 + (y - 36) * 1.3]);
    const T = g.task, B = one(g, 'murarbaji'), foes = men(g, 1).filter((v) => v.type !== 'siegegun'), W = cell([39, 57]), guns = g.ents.filter((e) => e.type === 'siegegun' && !e.dead), live = guns.filter((u) => !(u.nailed > g.time)); if (mode === 'idle') return;
    if (mode === 'out') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const small = me.filter((u) => u.vajra && u.y < O + 47), quit = !T.small || small.length < 5, storm = foes.filter((v) => v.storm), own = me.filter((u) => !small.includes(u) || quit), raid = T.sortie && g.time < T.sortie + 34 && live.length;
    for (const u of small) if (!quit) { const t = nearest(u, foes.filter((v) => v.y > O + 29 && !v.crew)); if (t && far(t, u) < 12 && free(u)) g.cmdAttack([u], t); }
    if (raid) { for (const u of own) if (!u.def.projectile) { if (u.hp < u.maxHp * (u === B ? 0.55 : 0.25)) { g.cmdMove([u], W.x, W.y, false); continue; } const t = nearest(u, foes.filter((v) => v.crew)), gun = g.time < T.sortie + 13 && live.find((v) => v.gun === (u === B ? 2 : u.id % 3 + 1)) || nearest(u, live); if (t && far(t, u) < 5 && g.time > T.sortie + 15) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (gun && far(gun, u) > 1.8) g.cmdMove([u], gun.x, gun.y + 1, false); } return; }
    const ready = mode === 'once' && T.set && !T.sortie && B && B.hp > B.maxHp * 0.6 && !storm.length && g.time > T.fell + 70;
    if (ready) { if (men(g, 0).filter((u) => far(u, B) < 7 && !u.def.projectile).length >= 13) { file.purandar1665.act(g, 'sortie'); return; } for (const u of own) if (!u.def.projectile) g.cmdMove([u], W.x - 2 + u.id % 4, W.y - 1 + u.id % 3, false); return; }
    for (const u of own) {
      const t = nearest(u, foes.filter((v) => (v.storm || v.ride) && v.y > O + 73));
      if (u === B && u.hp < u.maxHp * 0.45) { if (far(u, cell([38, 61])) > 2) g.cmdMove([u], ...Object.values(cell([38, 61])), false); continue; }
      if (t && far(t, u) < 14) { if (free(u) || (u.order.t === 'move' && u.y > O + 77)) g.cmdAttack([u], t); } else if (far(u, W) > 5 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], W.x - 2 + u.id % 5, W.y - 1 + u.id % 3, false);
    }
  },
  // ears: digs against the mine, builds the second wall, meets whoever comes in; sally: out at the guns at once; idle: nothing
  chakan(g, mode, me) {
    const at = ([x, y]) => S([x + 19, y + 19]);
    const T = g.task, F = one(g, 'firangoji'), foes = men(g, 1), W = at([44, 15]), H = at([36, 24]), G = at([41, 24]); if (mode === 'idle' || !F) return;
    if (mode === 'sally') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const ear = me.filter((u) => u.type === 'mavala').slice(0, 7), away = T.dig > 0.85, dig = !T.blown && T.told && !away;
    if (dig && T.foiled >= 1) file.chakan.act(g, 'inner');
    for (const u of me) {
      const t = nearest(u, foes.filter((v) => v.x < H.x + 8.5 && v.y > H.y - 9.5 || far(v, G) < 6 || (T.blown && far(v, W) < 6)));
      if (u === F && u.hp < u.maxHp * 0.5) { if (far(u, at([32, 26])) > 2 && !(u.order && u.order.t === 'move')) g.cmdMove([u], ...Object.values(at([32, 26])), false); continue; }
      if (dig && ear.includes(u) && !(t && far(t, u) < 5)) { const p = at([41 + u.id % 2, 17 + u.id % 3]); if (far(u, p) > 1.5 && !(u.order && u.order.t === 'move')) g.cmdMove([u], p.x, p.y, false); continue; }
      const post = T.blown || away ? at([39, 22]) : G; if (t) { if (free(u)) g.cmdAttack([u], t); } else if (far(u, post) > 5 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], post.x - u.id % 3, post.y + u.id % 5 - 2, false);
    }
  },
  // turns: stands at the eastern mouth of the pass, tired men go back to rest and rested ones come forward; out: runs out to meet them; idle: nothing
  pavankhind(g, mode, me) {
    const M = GORGE.marks, P = S(M.Pass), R = S(M.Rest), foes = men(g, 1); if (mode === 'idle') return;
    if (mode === 'out') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); else g.cmdMove([u], ...Object.values(S(M.East)), true); } return; }
    const line = { x: P.x + 4, y: P.y };
    for (const u of me) {
      const t = nearest(u, foes), rest = far(u, R) < 4.5, h = u.hp / u.maxHp; u.tired = u.tired ? h < 0.9 : h < 0.45;
      if (u.tired && (foes.length < 25 || u.type === 'bajiprabhu')) { if (!rest && !(u.order && u.order.t === 'move')) g.cmdMove([u], R.x + u.id % 4 - 2, R.y + u.id % 3 - 1, false); continue; }
      if (t && t.x < P.x + 11 && far(t, u) < 14) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (far(u, line) > 5 && (free(u) || (u.order.t === 'attack' && t && t.x > P.x + 14))) g.cmdMove([u], line.x - u.id % 4, line.y + u.id % 5 - 2, false);
    }
  },
  // two: Shiva Kashid goes along the ridge first; when the riders have him, Shivaji goes through the valley with the men in front of him; one: Shivaji with everybody along the ridge; idle: nothing
  panhala(g, mode, me) {
    const T = g.task, box = T.litters.map((id) => g.byId.get(id)), king = box[T.king], foes = men(g, 1); if (mode === 'idle' || !king) return;
    if (T.road) { for (const u of me) if (u.litter === undefined && u.order?.t !== 'attack') { const t = nearest(u, foes.filter((v) => v.rider && far(v, king) < 13)); if (t) g.cmdAttack([u], t); } return; } // near the palanquin, and nowhere else
    const way = (u, line, ahead = 1) => { const k = Math.min(line.length - 1, steps(u, line) + ahead), p = S(line[k]); if (!u.order || u.order.t !== 'move' || far(u.order, p) > 2) g.cmdMove([u], p.x, p.y, false); }, valley = TABLE.road('valley'), ridge = TABLE.road('ridge');
    if (mode === 'one') { file.panhala.act(g, T.king ? 'swap' : ''); for (const u of [box[0], ...me.filter((v) => v !== box[1] && v !== box[0])]) if (u && (free(u) || u === box[0])) way(u, ridge, 2); return; }
    if (mode === 'click') { const p = S(TABLE.marks.Exit); if (box[0] && !T.taken && !box[0].order) g.cmdMove([box[0]], p.x, p.y, false); if (T.taken && !king.order && !king.to) g.cmdMove([king], p.x, p.y, false); return; } // one click for each palanquin
    if (box[0] && !T.taken) way(box[0], ridge); const go = T.found === 0 || T.taken; if (!go) return;
    const band = me.filter((u) => u.litter === undefined && far(u, king) < 40), front = steps(king, valley), foe = nearest(king, foes.filter((v) => !v.rider || far(v, king) < 9)), danger = foe && far(foe, king) < 12;
    if (danger) { g.cmdStop([king]); for (const u of band) { const t = nearest(u, foes.filter((v) => far(v, king) < 14)); if (t && (free(u) || u.order.t === 'move' || u.order.t === 'guard')) g.cmdAttack([u], t); } }
    else { way(king, valley); if (mode === 'guard') return; for (const u of band) if (free(u) || far(u, king) > 7 || u.order.t === 'move' || u.order.t === 'guard') { const p = S(valley[Math.min(valley.length - 1, front + 1)]); g.cmdMove([u], (p.x + king.x * 2) / 3 + u.id % 3 - 1, (p.y + king.y * 2) / 3 + u.id % 4 - 1, false); } }
  },
  // wings: everybody rides wide round one wing after the other and strikes it from behind, then the centre; front: at the nearest enemy; idle: nothing
  kolhapur(g, mode, me) {
    const T = g.task, L = T.line, foes = men(g, 1), P = one(g, 'shivajirides'); if (mode === 'idle' || !P) return;
    if (mode === 'front') { for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); } return; }
    const k = [0, 1, 3, 2].find((n) => !T.blocks[n].broken && T.blocks[n].n); if (k === undefined || (k === 2 && !T.blocks[3].broken)) return; const aim = foes.filter((u) => u.block === k), side = k === 2 ? 0 : T.blocks[k].side, ax = Math.cos(L.a), ay = Math.sin(L.a), out = Math.sign(side) * 9;
    const at = (i, j) => ({ x: L.x - i * ay - j * ax, y: L.y + i * ax - j * ay }), wide = at(side + out, 1); T.bot ??= {}; const fell = T.blocks.findIndex((b) => b.away), need = T.bot.rest ? 85 : 22;
    if (fell >= 0 || T.breath < need) { T.bot = { rest: 1 }; const w = at(0, -18), chase = foes.filter((v) => v.block === 3); for (const u of me) { const t = nearest(u, chase); if (t && far(t, u) < 9 && (u !== P || P.hp > P.maxHp * 0.6)) { if (free(u) || u.order.t === 'move') g.cmdAttack([u], t); } else if (!u.order || u.order.t !== 'move' || far(u.order, w) > 6) g.cmdMove([u], w.x + u.id % 7 - 3, w.y + u.id % 5 - 2, false); } if (!T.blocks.some((b) => b.away && g.time < b.away + 20)) { if (T.breath > 84) T.bot = {}; } return; } T.bot.rest = 0;
    if (k !== 2 && !T.bot[k]) { for (const u of me) if (free(u) || u.order.t === 'attack' || far(u.order, wide) > 5) g.cmdMove([u], wide.x + u.id % 4 - 2, wide.y + u.id % 3 - 1, false); if (me.filter((u) => far(u, wide) < 5 + Math.sqrt(me.length) * 0.7).length > me.length * 0.65) T.bot[k] = 1; return; }
    for (const u of me) { if (u === P && u.hp < u.maxHp * 0.6) { g.cmdMove([u], ...Object.values(at(side ? side + out * 2 : 20, 0)), false); continue; } if (free(u) || u.order.t === 'move' || (u.order.t === 'attack' && !aim.some((v) => v.id === u.order.id))) { const t = nearest(u, k === 2 ? aim.filter((v) => v.type !== 'elephant') : aim); if (t) g.cmdAttack([u], t); } }
  },
  // stones: waits above the third bend, rolls each heap when the bend is full, then burns the camp; bare: the same without stones; down: runs down to the camp at once; idle: nothing
  purandar(g, mode, me) {
    const T = g.task, P = one(g, 'shivaji'), M = HILL.marks, foes = men(g, 1), C = S(M.Camp), B = S(M.Bend3); if (mode === 'idle' || !P) return;
    if (mode === 'down') { for (const u of me) if (free(u)) g.cmdMove([u], C.x, C.y, true); return; }
    if (mode === 'stones') file.purandar.HEAPS?.forEach((h, k) => { if (T.heaps[k] && !me.some((u) => far(u, h.at) < 3)) { const u = nearest(h.at, me.filter((v) => v.type === 'mavala')); if (u && g.time < 45) g.cmdMove([u], h.at.x, h.at.y + 1, false); } }); // whoever was led away goes back
    if (mode === 'stones') [1, 2, 3].forEach((k) => { const n = foes.filter((u) => u.wave && far(u, S(M['Bend' + k])) < 5).length; if (T.heaps[k - 1] && n >= 6 && T.wave >= k) file.purandar.act(g, 'heap' + (k - 1)); });
    const last = T.wave === 3 && T.beaten, tent = nearest(P, g.ents.filter((e) => e.type === 'camp' && !e.dead)), guards = foes.filter((u) => u.watch);
    for (const u of me) {
      if (last) { const t = nearest(u, guards.length ? guards : foes.filter((v) => far(v, C) < 8)); if (u === P && guards.length) continue; if (free(u)) { if (t) g.cmdAttack([u], t); else if (tent) g.cmdMove([u], tent.x + 2, tent.y + 2, false); } continue; }
      const t = nearest(u, foes.filter((v) => v.wave)), weak = u === P && u.hp < u.maxHp * 0.6;
      if (weak) { g.cmdMove([u], ...Object.values(S(M.Gate)), false); continue; }
      if (mode === 'stones' && [1, 2, 3].some((k) => T.heaps[k - 1] && far(u, S(M['Stones' + k])) < 2.5) && !(t && far(t, u) < 2)) continue;
      if (t && far(t, B) < 7 && free(u)) g.cmdAttack([u], t); else if (!t && free(u) && far(u, B) > 5) g.cmdMove([u], B.x - 3, B.y + 1, false);
    }
  },
  // sides: two bands on each quarter, from two sides; quick: gun at once, everybody at the nearest enemy; idle: nothing; seen: into the open before the gun; alone: Shivaji and his ten only
  pratapgad(g, mode, me) {
    const T = g.task, C = S(JAVLI.marks.Camp), P = one(g, 'shivaji'); if (mode === 'idle' || !P) return;
    const bands = me.filter((u) => u.band !== undefined || ['kanhoji', 'moropant', 'netaji', 'marathahorse'].includes(u.type)), ten = me.filter((u) => u.band === undefined && ['mavala', 'pattabaz'].includes(u.type)), foes = men(g, 1);
    if (mode === 'seen') { if (g.time < 60) { for (const u of me) if (free(u)) g.cmdMove([u], C.x, C.y, false); return; } }
    else if (!T.gun) { if (g.time > (mode === 'sides' ? 20 : 5)) file.pratapgad.act(g, 'gun'); return; }
    if (mode === 'alone') { const t = nearest(P, foes); if (t) for (const u of [P, ...ten]) if (free(u)) g.cmdAttack([u], t); return; }
    if (mode === 'sides') { // the quarters one after another, everybody at the same one from where he stands
      const k = [2, 0, 1, 3, 5, 6, 7].find((n) => !T.quarters[n].broken), aim = foes.filter((u) => u.quarter === k); if (P.hp < P.maxHp * 0.45 || T.quarters.slice(0, 4).every((q) => q.broken)) { const to = S(T.reserve ? JAVLI.marks.Gate : JAVLI.marks.Meeting); if (far(P, to) > 4) g.cmdMove([P], to.x, to.y, false); }
      if (T.quarters.slice(0, 5).every((q) => q.broken) && (!T.reserve || g.time < T.reserve + 12 || !foes.some((u) => u.quarter > 4))) { for (const u of me) if (u !== P && far(u, C) > 6 && (free(u) || u.order.t === 'attack')) g.cmdMove([u], C.x - 4 + u.id % 6, C.y + 3 + u.id % 4, false); return; } // one crowd at the camp before the horse arrives
      for (const u of me) if (u !== P || (P.hp > P.maxHp * 0.6 && !T.quarters.slice(0, 4).every((q) => q.broken))) { if (free(u) || (u.order.t === 'attack' && u.order.auto)) { const kin = u.type === 'shivaji' || (['mavala', 'pattabaz'].includes(u.type) && u.band === undefined), t = nearest(u, u.band === 0 || kin ? foes.filter((v) => v.quarter === 4).concat(T.quarters[4].broken ? aim : []) : aim.length ? aim : foes) || nearest(u, foes); if (t) g.cmdAttack([u], t); } }
      return;
    }
    for (const u of me) if (free(u)) { const t = nearest(u, foes); if (t) g.cmdAttack([u], t); }
  },
};
// Kolhapur opens with a village: gather, build a stable, raise riders, then the wings as before (tools/tests/village_play.mjs)
PLAY.kolhapur = withVillage(PLAY.kolhapur, { hold: (g) => g.map.starts[0], build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } });
PLAY.purandar = withVillage(PLAY.purandar, { build: ['barracks', 'range'], train: { mavala: 5, pattabaz: 2, archer: 2 }, villagers: 12 }); // opens with a village
PLAY.pratapgad = withVillage(PLAY.pratapgad, { build: ['barracks', 'barracks'], train: { mavala: 9, pattabaz: 1 }, villagers: 12 }); // opens with a village
PLAY.chakan = withVillage(PLAY.chakan, { build: ['barracks', 'range'], train: { mavala: 4, matchlockman: 2, archer: 2 }, villagers: 12 }); // opens with a village
PLAY.umberkhind = withVillage(PLAY.umberkhind, { build: ['barracks', 'range'], train: { mavala: 5, pattabaz: 2, archer: 2 }, villagers: 12 }); // opens with a village
PLAY.purandar1665 = withVillage(PLAY.purandar1665, { build: ['barracks', 'range'], train: { mavala: 4, matchlockman: 2, archer: 2 }, villagers: 12 }); // opens with a village
PLAY.salher = withVillage(PLAY.salher, { build: ['stable', 'barracks', 'range'], train: { marathahorse: 3, mavala: 4, archer: 2 }, villagers: 12 }); // opens with a village
PLAY.umrani = withVillage(PLAY.umrani, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
PLAY.ponda = withVillage(PLAY.ponda, { build: ['barracks', 'range', 'stable'], train: { mavala: 4, archer: 2, marathahorse: 2 }, villagers: 12 }); // opens with a village
PLAY.dindori = withVillage(PLAY.dindori, { build: ['stable', 'stable'], train: { marathahorse: 1 }, villagers: 12, share: { food: 0.8, wood: 0.2, iron: 0, stone: 0 } }); // opens with a village
for (const id of ['panhala', 'pune', 'sinhagad']) PLAY[id] = withVillage(PLAY[id], { build: ['barracks', 'range'], train: { mavala: 5, pattabaz: 2, archer: 2 }, villagers: 14, crew: 1 }); // the raids open with a village, too
PLAY.pavankhind = withVillage(PLAY.pavankhind, { build: ['barracks', 'range'], train: { mavala: 5, pattabaz: 2, archer: 2 }, villagers: 14 });
PLAY.lastride = withVillage(PLAY.lastride, { build: ['barracks', 'stable'], train: { mavala: 3, marathahorse: 2 }, villagers: 14, crew: 1 });
PLAY.panhala1673 = withVillage(PLAY.panhala1673, { build: ['barracks', 'barracks'], train: { mavala: 1 }, villagers: 12 }); // opens with a village
{ // vellore keeps its own villagers beside the camp: until the siege begins the new village gathers, builds and trains; then it only trains, and the old plan has everybody
  const old = PLAY.vellore, plan = { build: ['barracks', 'range'], train: { mavala: 3, archer: 2 }, villagers: 12 };
  PLAY.vellore = (g, mode, me) => { if (mode === 'idle') return; if (waiting(g)) return econ(g, plan); econ(g, { ...plan, folk: false }); const C = file.vellore.places.CAMP; for (const u of me) if (u.type === 'villager') u.sieger ??= Math.hypot(u.x - C.x, u.y - C.y) < 30 ? 1 : 0; const real = g.time; g.time = real - g.task.village.t0; g.inBattle = true; try { old(g, mode, me.filter((u) => u.type !== 'villager' || u.sieger)); } finally { g.time = real; g.inBattle = false; } };
}
