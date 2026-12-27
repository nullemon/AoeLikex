// Shivaji Maharaj, The Far Roads: The Last Ride, November 1679. What can you leave behind? Every load is slow, and every load left on the ground holds the pursuers up. Facts and sources: docs/campaigns.md, section 18; the ground: docs/places/lastride.md.
// Two chains of hills lie across the way. The known passes are watched; the hidden ones Bahirji Naik has to find. The loads go on pack horses; the horses are never harmed: they are led away.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive } from './kit.js';
import { far, know, ping, go, calm, many } from './pratap_land.js';
import { begin, tiles, tough } from './shivaji_land.js';
import country from '../lands/lastride.js';

const M = country.marks, P = Object.fromEntries(Object.keys(M).map((k) => [k, tiles(M[k])])), DOORS = [P.Door1, P.Door2];
const before = (road, d) => { const R = country.road(road), E = R[R.length - 1]; let k = R.length - 1; while (k > 0 && Math.hypot(R[k][0] - E[0], R[k][1] - E[1]) < d) k--; return tiles(R[k]); }, LOOK = [before('plain', 5), before('middle', 5)];
const back = (road, d) => { const R = country.road(road); let k = R.length - 1, left = d; while (k > 0) { const L = Math.hypot(R[k][0] - R[k - 1][0], R[k][1] - R[k - 1][1]); if (L >= left) return tiles([R[k][0] + (R[k - 1][0] - R[k][0]) * left / L, R[k][1] + (R[k - 1][1] - R[k][1]) * left / L]); left -= L; k--; } return tiles(R[0]); }; // exactly so many tiles back along a road from its end // where Bahirji stands and looks, on this side of the thorns
const on = (road, d) => { const R = country.road(road); let k = 0, left = d; while (k < R.length - 1) { const L = Math.hypot(R[k][0] - R[k + 1][0], R[k][1] - R[k + 1][1]); if (L >= left) return tiles([R[k][0] + (R[k + 1][0] - R[k][0]) * left / L, R[k][1] + (R[k + 1][1] - R[k][1]) * left / L]); left -= L; k++; } return tiles(R[R.length - 1]); }; // so many tiles along a road from its beginning
const LOADS = 8, RIDERS = 26, HOME = 7.5, NEED = 10, NEAR = 5; // how near the fort one is safe; how many must come with him; how near a hidden path Bahirji searches
const FIND = { easy: 34, standard: 42, hard: 45 }, HOLDS = { easy: 230, standard: 210, hard: 160 }, MORE = 45, REAR = 6; // seconds: to find a path, for Sidhoji to hold; what six riders more win for him
const PACE = { easy: 0.6, standard: 0.7, hard: 0.75 }, SEES = 8, SCENT = 16, TAKES = 60, PACKS = 28; // how fast the pursuers follow the track; how far one sees at night; from how far they come for a load; seconds the pursuers need to gather it up, and the guards of a way out to pack it and carry it off
const NIGHTFALL = 170, DAWN = 16;
// The guards: where, how many. They stand a little beside the way out of each hidden path. A load left before them is worth more to them than their post: they pack it and carry it off to the pass they came from (BACK), and are gone. The last ones come only when the ring closes.
const POSTS = [[P.Pass1, 14], [back('east', 6), 18], [on('gap', 21), 14], [back('gap', 6), 18], [{ x: (P.Exit2.x + P.Patta.x) / 2 - 4, y: (P.Exit2.y + P.Patta.y) / 2 - 4 }, 0]], RING = 120, CLOSES = 14, BACK = { 1: 0, 3: 2, 4: 3 };
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const nearest = (u, list) => list.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null), loads = (g) => mine(g, 0, 'jalnaload').filter((u) => !u.left_);
// Trees and thorns across a hidden path, from rock to rock
const hedge = (g, p) => { const out = []; for (let j = -8; j <= 8; j++) for (let i = -8; i <= 8; i++) { const x = Math.floor(p.x) + i, y = Math.floor(p.y) + j, s = i + j; if (Math.abs(s) <= 1 && g.map.inside(x, y) && g.map.areaFree(x, y, 1)) out.push([x, y]); } return out; };

export const lastride = {
  places: { ...P, Look1: LOOK[0], Look2: LOOK[1], NEAR, HOME, POSTS: POSTS.map(([p]) => p) }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  land: country.with({ starts: [M.Start, M.Patta], keep: (x, y) => !DOORS.some((d) => Math.hypot(x + O - d.x, y + O - d.y) < 4) }),
  story: "<b>Chhatrapati Shivaji Maharaj</b> was on his way home from Jalna. He was about fifty, and more than thirty of those years he had spent in the saddle. This time it had gone wrong. His army had plundered Jalna, and its loads were too heavy. <b>Ranmast Khan</b> had caught up with the rear, and Sidhoji Nimbalkar had turned to face him. A much larger force was coming from Aurangabad. <b>Bahirji</b>, the Maharaj’s chief scout, knew a way through the hills. It was no path for heavy loads. Decide what the army can do without.",
  hint: "Follow Bahirji Naik through the dark and leave loads behind when the pursuers come close.",
  truth: "<b>What happened after Jalna:</b> Chhatrapati Shivaji Maharaj’s men had taken the wealth of the town for three or four days, even from people who had fled to the garden of a Muslim saint, Sayyid Jan Muhammad. On the way home Ranmast Khan struck. Sidhoji Nimbalkar held him for three days and was killed. Kesari Singh, an officer of the emperor, is said to have sent the Maharaj a secret warning. Bahirji led the army out by a hidden path. English merchants heard that four or five thousand horsemen were lost. The oldest Maratha chronicle makes it sound better. At Patta the Maharaj rested, and he gave the fort a new name: Vishramgad, the place of rest. It was his last campaign. He died of an illness at Raigad in early April 1680. In 1681 the emperor Aurangzeb came south himself and never went home again.",

  setup(g) {
    begin(g, { found: [0, 0], ids: [[], []], holds: HOLDS[g.difficulty], trail: [], track: 0, dropped: 0, rear: 0 }); know(g, (x, y) => Math.max(country.open(x, y) / 2, Math.hypot(x + O - P.Start.x, y + O - P.Start.y) / 8)); // one knows the country by day; the fort shows itself later
    clear(g, (e) => far(e, P.Start) < 8 || far(e, P.Patta) < 5 || POSTS.some(([p]) => far(e, p) < 4) || DOORS.some((d) => far(e, d) < 7));
    DOORS.forEach((d, k) => { for (const [x, y] of hedge(g, d)) { const e = g.addNode('tree', x, y); if (e) g.task.ids[k].push(e.id); } });
    for (const [x, y] of [[-3, -3], [-4, 1], [0, -5]]) { const b = calm(raise(g, 'house', 0, Math.round(P.Patta.x) + x, Math.round(P.Patta.y) + y)); if (b) b.style = 5; } const lamp = raise(g, 'beacon', 0, Math.round(P.Patta.x) - 1, Math.round(P.Patta.y) - 3); if (lamp) { lamp.fled = true; g.task.lamp = lamp.id; }
    put(g, 'shivajiraider', 0, P.Start.x - 3, P.Start.y + 2); put(g, 'bahirji', 0, P.Start.x - 6, P.Start.y + 5); put(g, 'tiredrider', 0, P.Start.x - 2, P.Start.y + 5, RIDERS + (g.difficulty === 'hard' ? 0 : 8), 7); put(g, 'jalnaload', 0, P.Start.x + 1, P.Start.y - 1, LOADS, 4);
    for (const u of [...put(g, 'sidhoji', 0, P.Start.x + 5, P.Start.y - 4), ...put(g, 'marathahorse', 0, P.Start.x + 6, P.Start.y - 3, 10, 5)]) { u.fled = true; u.rear = 1; }
    POSTS.forEach(([p, n], k) => { if (n) for (const u of put(g, 'mughalhorse', 1, p.x, p.y, many(g, n), 4)) { u.post = k; } });
  },
  night: (g) => { const s = g.time % NIGHTFALL; return 0.85 * Math.min(1, Math.max(0.15, s < DAWN ? 0.15 : (s - DAWN) / 8), Math.max(0.15, (NIGHTFALL - s) / 8)); },
  lights: (g) => (g.task.near ? [{ x: P.Patta.x - 0.5, y: P.Patta.y - 2.5, r: 6 }] : []),

  judge(g) {
    tough(g, 1.05); mend(g); const T = g.task, S = hero(g, 'shivajiraider', 'Chhatrapati Shivaji Maharaj'), us = soldiers(g, 0).filter((u) => !u.def.unarmed), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time;
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    if (!S) { T.end = 'king'; g.over = 'defeat'; return; } if (us.length < NEED + 1) { T.end = 'few'; g.over = 'defeat'; return; }
    if (g.time > 3) once('start', "Sidhoji Nimbalkar holds them. He says: ride on."); if (T.won) { if (g.time > T.won + 5) g.over = 'victory'; return; }
    for (const u of mine(g, 0)) if (u.rear) { u.scanT = 3; if (far(u, P.Start) > 24 || g.time > 40) leave(g, u); else go(g, [u], { x: P.Start.x + 2, y: P.Start.y - 22 }); } // back to the fight, over the edge of the picture

    // ---- Bahirji looks for the hidden paths
    const B = mine(g, 0, 'bahirji').find((u) => !u.fled); LOOK.forEach((d, k) => {
      if (T.found[k] >= 1) return; const there = [B, S].find((u) => u && far(u, d) < NEAR + 1.5 && (!u.order || u.order.t === 'wait')); if (!there) return; T.found[k] += dt / FIND[g.difficulty] * (there === B ? 1 : 0.4); // without him the king has to grope for it himself
      if (T.found[k] >= 1) { T.found[k] = 1; for (const id of T.ids[k]) { const e = g.byId.get(id); if (e && !e.dead) g.kill(e); } g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'node') { g.byId.delete(e.id); return false; } return true; }); ping(g, DOORS[k]); say(g, k ? 'Bahirji Naik has found the second path. It comes out behind their guards.' : "Bahirji Naik has found the path. Stay close to him."); }
    });

    // ---- the loads
    const L = loads(g), packers = mine(g, 1).filter((v) => v.busy); if (g.time > 45 && L.length > 4) once('slow', "The loads are slowing us down. Drop one, and they will stop for it.");
    for (const u of L) if (foes.some((v) => far(v, u) < 2.5) && !us.some((v) => far(v, u) < 5)) { this.drop(g, u); once('lost', 'They have caught one of the loads.', true); }
    for (const u of mine(g, 0, 'jalnaload')) if (u.left_) { u.order = { t: 'wait', left: 1.6 }; u.path = null; const guards = packers.filter((v) => v.busy === u.id && far(v, u) < 4), by = foes.filter((v) => far(v, u) < 4).length + guards.length; if (by >= 2 || guards.length) u.taken = (u.taken || 0) + dt * (guards.some((v) => !v.hunts) ? TAKES / PACKS : 1); if (u.taken > TAKES) { leave(g, u); if (guards.some((v) => !v.hunts)) { ping(g, u); say(g, 'They are carrying the load off to their pass. The way out is free.'); } } }
    const bait = mine(g, 0, 'jalnaload').filter((u) => u.left_);
    // ---- guards who have found a load: the whole post rides to it, packs it and carries it off to the pass it came from. They are out of the fight (fled): nobody strikes them, and they strike nobody
    for (const k of [1, 3, 4]) { const post = foes.filter((v) => v.post === k && !v.hunts); if (!post.length || g.time - (T.alarm?.[k] ?? -99) < 6) continue; const b = bait.find((q) => post.some((v) => far(v, q) < SCENT)); if (b) for (const v of post) { v.busy = b.id; v.fled = true; v.order = null; } }
    { const pack = foes.filter((v) => v.hunts), b = bait.find((q) => pack.some((v) => far(v, q) < 9)); if (b) for (const v of pack) if (!(v.lastHit && g.time - v.lastHit < 3) && far(v, b) < 16) { v.busy = b.id; v.fled = true; v.order = null; packers.push(v); } } // the pursuers stop for a load too, but they come on again when it is packed
    for (const v of packers) { const b = g.byId.get(v.busy), home = v.hunts ? null : POSTS[BACK[v.post]][0]; v.scanT = 3; if (!home && !(b && !b.dead)) { v.busy = 0; v.fled = false; continue; } if (b && !b.dead) { if (far(v, b) > 2.5) go(g, [v], { x: b.x + (v.id % 3) - 1, y: b.y + ((v.id >> 1) % 3) - 1 }); else still(v); } else if (far(v, home) < 5) leave(g, v); else go(g, [v], home); }
    T.packing = packers.filter((v) => !v.hunts && g.byId.get(v.busy) && !g.byId.get(v.busy).dead).length; T.held = packers.filter((v) => v.hunts && v.busy).length;

    // ---- who follows the track
    const rear = [...L, S].reduce((a, u) => (!a || far(u, P.Patta) > far(a, P.Patta) ? u : a), null), last = T.trail[T.trail.length - 1]; if (!last || Math.hypot(last[0] - rear.x, last[1] - rear.y) > 2.5) T.trail.push([Math.round(rear.x * 10) / 10, Math.round(rear.y * 10) / 10]);
    T.holds = Math.max(0, T.holds - dt); if (!T.holds && !T.after) { T.after = 1; T.hunt = 0; say(g, "No more news from the rear guard.", true); }
    const hunters = mine(g, 1).filter((u) => u.hunts); if (T.after && g.time > T.hunt && hunters.length < 4) { T.waves = (T.waves || 0) + 1; T.hunt = g.time + 60; if (T.waves > 1) say(g, 'New riders from Aurangabad are on the track!', true); const [x, y] = T.trail[Math.floor(T.track)] || [P.Start.x, P.Start.y]; for (const u of [...(T.waves === 1 ? put(g, 'ranmastkhan', 1, x, y) : []), ...put(g, 'mughalhorse', 1, x, y, many(g, 15), 4)]) u.hunts = 1; }
    const pack = hunters, busy = pack.some((u) => u.busy || bait.some((b) => far(u, b) < 8)); if (pack.length && !busy) { T.step = (T.step || 0) + PACE[g.difficulty] * dt; while (T.track < T.trail.length - 1) { const [a, b] = [T.trail[T.track], T.trail[T.track + 1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (T.step < d) break; T.step -= d; T.track++; } } T.gap = pack.length ? pack.reduce((a, u) => Math.min(a, far(u, rear)), 999) : 0;
    if (pack.some((u) => us.some((v) => far(u, v) < 12))) once('here', 'Ranmast Khan’s riders are right behind the column!', true);

    T.alarm ??= {}; for (const u of foes) if (!u.hunts && u.post !== undefined && (u.lastHit && g.time - u.lastHit < 4 || us.some((v) => far(v, u) < (u.post === 0 || u.post === 2 ? 6 : SEES)))) T.alarm[u.post] = g.time; // one guard who sees riders calls the whole post
    for (const u of foes) { // whoever sees somebody strikes; whoever hears of a load goes for it; the others keep their post or the track
      u.scanT = 3; const hit = u.lastHit && g.time - u.lastHit < 4, b = u.hunts ? nearest(u, bait.filter((q) => far(q, u) < 8)) : null, called = !u.hunts && g.time - (T.alarm[u.post] ?? -99) < 6, t = nearest(u, us.filter((v) => far(v, u) < (called ? 22 : hit ? 9 : b ? 2 : u.post === 0 || u.post === 2 ? 6 : SEES))); if (t) { if (!u.order || u.order.t !== 'attack' || g.byId.get(u.order.id)?.dead) g.cmdAttack([u], t); continue; } if (u.order && u.order.t === 'attack') u.order = null;
      const at = b ? { x: b.x + (u.id % 3) - 1, y: b.y + ((u.id >> 1) % 3) - 1 } : u.hunts ? { x: (T.trail[Math.floor(T.track)] || [0])[0], y: (T.trail[Math.floor(T.track)] || [0, 0])[1] } : POSTS[u.post][0]; if (far(u, at) > (b ? 2.5 : 3.5)) { if (!u.order || Math.hypot(u.order.x - at.x, u.order.y - at.y) > 2.5) g.cmdMove([u], at.x, at.y, false); } else still(u);
    }

    if (L.length && T.found[0] >= 1) { const w = foes.find((v) => !v.hunts && v.post !== 0 && v.post !== 2 && [...L, S].some((q) => far(q, v) < SCENT + 6)); if (w) { once('watch' + w.post, 'Riders watch the way out. Leave them a load: they will carry it off.'); if (!T['seen' + w.post]) { T['seen' + w.post] = 1; ping(g, POSTS[w.post][0]); } } }

    // ---- the ring closes, and the lights of Patta
    if (!T.ring && (far(S, P.Rest2) < 7 && T.found[0] >= 1 || T.found[1] > 0)) { T.ring = g.time; say(g, "A secret message from Kesari Singh: go now, before they close the ring."); } if (T.ring && !T.shut && g.time > T.ring + RING + ({ easy: 90, standard: 50 }[g.difficulty] || 0)) { T.shut = 1; ping(g, POSTS[4][0]); say(g, 'The ring is closing before Patta!', true); for (const u of put(g, 'mughalhorse', 1, POSTS[4][0].x, POSTS[4][0].y - 3, many(g, CLOSES), 4)) u.post = 4; }
    if (g.time > NIGHTFALL * 2) once('third', "Third night. Nobody sleeps. Keep walking."); if (far(S, P.Patta) < 24 && !T.near) { T.near = 1; const b = g.byId.get(T.lamp); if (b) b.lit = 1; ping(g, P.Patta); say(g, "Lights on the hill. That is Patta!"); }
    const safe = us.filter((u) => u !== S && far(u, P.Patta) < HOME + 3).length; T.safe = safe; if (far(S, P.Patta) < HOME && safe >= NEED && foes.some((v) => far(v, S) < 11)) once('heels', 'The gate stays shut while their riders are at our heels!', true);
    if (far(S, P.Patta) < HOME && safe >= NEED && !foes.some((v) => far(v, S) < 11)) { T.won = g.time; T.saved = L.filter((u) => far(u, P.Patta) < 14).length; ping(g, P.Patta); }
  },
  drop(g, u) { u.left_ = 1; u.left = 1; u.fled = true; u.order = { t: 'wait', left: 1.6 }; u.path = null; g.task.dropped++; ping(g, u); },

  acts(g) { const T = g.task, n = loads(g).length; if (T.won) return []; return [...(n ? [{ key: 'last', label: 'Leave the last load' }] : []), ...(n > 1 ? [{ key: 'first', label: 'Leave the first load' }] : []), ...(T.holds > 0 && T.rear < 2 ? [{ key: 'rear', label: 'Send 6 riders to Sidhoji Nimbalkar' }] : [])]; },
  act(g, key) {
    const T = g.task; if (T.won) return; const L = loads(g);
    if (key === 'last' || key === 'first') { const w = key === 'last' ? 1 : -1, u = L.reduce((a, v) => (!a || w * (this.way(v) - this.way(a)) > 0 ? v : a), null); if (u) this.drop(g, u); }
    if (key === 'rear' && T.holds > 0 && T.rear < 2) { const men = mine(g, 0, 'tiredrider').filter((u) => !u.fled).sort((a, b) => far(a, P.Start) - far(b, P.Start)).slice(0, REAR); if (men.length < REAR) return; T.rear++; T.holds += MORE; for (const u of men) leave(g, u); say(g, 'Six riders go back to Sidhoji Nimbalkar. He can hold a little longer.'); }
  },
  way(u) { // how far still to go: through the points of the road, so that a bend does not count as nearer
    const K = [P.Rest1, LOOK[0], P.Exit1, P.Rest2, LOOK[1], P.Exit2, P.Patta]; let k = 0, b = 1e9; K.forEach((p, n) => { const d = far(u, p); if (d < b) { b = d; k = n; } }); return (K.length - k) * 100 + (k ? -far(u, K[k - 1]) : far(u, K[0]));
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivajiraider')[0], n = loads(g).length, k = T.found[0] < 1 ? 0 : 1, out = []; if (T.won) return ['The riders have reached Patta'];
    if (T.holds > 0) out.push({ text: `Sidhoji Nimbalkar holds them: ${clock(T.holds)}`, bar: Math.min(1, T.holds / HOLDS[g.difficulty]) }); else out.push(T.gap ? { text: `Ranmast Khan: ${Math.round(T.gap)} steps behind`, bar: Math.max(0, 1 - T.gap / 60), bad: true } : 'Nobody is on the track now');
    if (T.found[k] < 1) out.push({ text: `Bahirji Naik looks for the ${k ? 'second' : 'first'} path`, bar: T.found[k] }); else out.push('Both hidden paths are found'); if (T.ring && !T.shut) out.push({ text: `The ring closes in ${clock(T.ring + RING + 60 * (g.difficulty === 'easy') - g.time)}`, bad: true });
    out.push(`Loads: ${n} kept, ${T.dropped} left behind`, `Riders: ${soldiers(g, 0).filter((u) => u.type === 'tiredrider').length}`, { text: 'Chhatrapati Shivaji Maharaj', bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Chhatrapati Shivaji Maharaj', mine(g, 0, 'shivajiraider')[0]), g.task.gap > 0 && g.task.gap < 14 && { text: 'They are right behind', bad: true }],
  rings(g) { const T = g.task; return [...LOOK.filter((d, k) => T.found[k] < 1 && (k === 0 || T.found[0] >= 1)).map((d) => ({ x: d.x, y: d.y, r: NEAR + 1.5 })), { x: P.Patta.x, y: P.Patta.y, r: HOME }]; },
  signs: (g) => mine(g, 0, 'jalnaload').filter((u) => u.left_).map((u) => ({ x: u.x, y: u.y, art: 'i_cart.png', small: true, grey: true })),

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['The gate of Patta', T.saved ? 'The gate of Patta closed behind them. A little of the treasure had come through, and the kingdom was kept.' : "The gate of Patta closed behind Chhatrapati Shivaji Maharaj. Much of the treasure was lost, and the kingdom was kept."];
    return { king: ['Chhatrapati Shivaji Maharaj is wounded and carried away', "The ring had closed, and there was no path left. Bahirji Naik searched the hills until morning."], few: ['Too few', 'There were not ten riders left around Chhatrapati Shivaji Maharaj, and the hills were full of torches.'] }[T.end] || ['The ring has closed', "The ring had closed, and there was no path left. Bahirji Naik searched the hills until morning."];
  },
};
