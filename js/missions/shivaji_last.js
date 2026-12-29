// Shivaji Maharaj, The Far Roads: The Last Ride, November 1679. What can you leave behind? Every load is slow, and every load left on the ground holds the pursuers up. Facts and sources: docs/campaigns.md, section 18; the ground: docs/places/lastride.md.
// Two chains of hills lie across the way. The known passes are watched; the hidden ones Bahirji Naik has to find. The loads go on pack horses; the horses are never harmed: they are led away.
import { O, put, raise, clear, mend, hunt, mine, clock, say, soldiers, hero, leave, alive } from './kit.js';
import { far, know, ping, go, calm, many } from './pratap_land.js';
import { begin, tiles, tough } from './shivaji_land.js';
import country from '../lands/lastride.js';

const M = country.marks, P = Object.fromEntries(Object.keys(M).map((k) => [k, tiles(M[k])])), DOORS = [P.Door1, P.Door2];
const before = (road, d) => { const R = country.road(road), E = R[R.length - 1]; let k = R.length - 1; while (k > 0 && Math.hypot(R[k][0] - E[0], R[k][1] - E[1]) < d) k--; return tiles(R[k]); }, LOOK = [before('plain', 5), before('middle', 5)];
const back = (road, d) => { const R = country.road(road); let k = R.length - 1, left = d; while (k > 0) { const L = Math.hypot(R[k][0] - R[k - 1][0], R[k][1] - R[k - 1][1]); if (L >= left) return tiles([R[k][0] + (R[k - 1][0] - R[k][0]) * left / L, R[k][1] + (R[k - 1][1] - R[k][1]) * left / L]); left -= L; k--; } return tiles(R[0]); }; // exactly so many tiles back along a road from its end // where Bahirji stands and looks, on this side of the thorns
const on = (road, d) => { const R = country.road(road); let k = 0, left = d; while (k < R.length - 1) { const L = Math.hypot(R[k][0] - R[k + 1][0], R[k][1] - R[k + 1][1]); if (L >= left) return tiles([R[k][0] + (R[k + 1][0] - R[k][0]) * left / L, R[k][1] + (R[k + 1][1] - R[k][1]) * left / L]); left -= L; k++; } return tiles(R[R.length - 1]); }; // so many tiles along a road from its beginning
const LOADS = 8, RIDERS = 26, HOME = 7.5, NEED = 10, NEAR = 5; // how near the fort one is safe; how many must come with him; how near a hidden path Bahirji searches
const FIND = { easy: 34, standard: 42, hard: 45 }, HOLDS = { easy: 250, standard: 230, hard: 165 }, MORE = 45, REAR = 6; // seconds: to find a path, for Sidhoji to hold; what six riders more win for him
const PACE = { easy: 0.6, standard: 0.7, hard: 0.75 }, SEES = 8, SCENT = 16, TAKES = 60, PACKS = 28; // how fast the pursuers follow the track; how far one sees at night; from how far they come for a load; seconds the pursuers need to gather it up, and the guards of a way out to pack it and carry it off
// Two fights. That Ranmast Khan fell on the rear and that Sidhoji Nimbalkar turned to face him is told; that the others struck once beside him, and that riders came round the hill before the gate of Patta, is ours.
const CHARGE = [[10, 'Ranmast Khan’s riders fall on the rear of the column! Turn round and stand beside Sidhoji Nimbalkar.'], [10, 'They come a second time, from the side. Keep them away from the loads!']], CHARGES = { easy: 0.8, standard: 0.9, hard: 0.75 }, ROUND = { easy: 8, standard: 10, hard: 8 }, HELP = 14; // ROUND: who comes round the hill at the end; HELP: riders of the fort
const NIGHTFALL = 170, DAWN = 16, BESIDE = 26, ALONE = 240; // BESIDE: who rides with him; ALONE: seconds with fewer than NEED beside him, until the ride is given up
// The guards: where, how many. They stand a little beside the way out of each hidden path. A load left before them is worth more to them than their post: they pack it and carry it off to the pass they came from (BACK), and are gone. The last ones come only when the ring closes.
const POSTS = [[P.Pass1, 14], [back('east', 6), 18], [on('gap', 21), 14], [back('gap', 6), 18], [{ x: (P.Exit2.x + P.Patta.x) / 2 - 4, y: (P.Exit2.y + P.Patta.y) / 2 - 4 }, 0]], RING = 120, CLOSES = 14, BACK = { 1: 0, 3: 2, 4: 3 };
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const nearest = (u, list) => list.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null), loads = (g) => mine(g, 0, 'jalnaload').filter((u) => !u.left_);
// Trees and thorns across a hidden path, from rock to rock
const hedge = (g, p) => { const out = []; for (let j = -8; j <= 8; j++) for (let i = -8; i <= 8; i++) { const x = Math.floor(p.x) + i, y = Math.floor(p.y) + j, s = i + j; if (Math.abs(s) <= 1 && g.map.inside(x, y) && g.map.areaFree(x, y, 1)) out.push([x, y]); } return out; };

export const lastride = {
  places: { ...P, Look1: LOOK[0], Look2: LOOK[1], NEAR, HOME, POSTS: POSTS.map(([p]) => p) }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], weather: 'fair',
  village: { guard: 1, gift: 1, hard: { foes: 1 }, most: 95, camp: { king: [] }, foe: 'Ranmast Khan', after: (g) => { for (const u of mine(g, 0, 'jalnaload')) leave(g, u); }, raises: { town: ['villager'], barracks: ['mavala'], range: ['archer'], stable: ['marathahorse'] } },
  land: country.with({ starts: [M.Start, M.Patta], keep: (x, y) => !DOORS.some((d) => Math.hypot(x + O - d.x, y + O - d.y) < 4) }),
  story: "<b>Chhatrapati Shivaji Maharaj</b> was on his way home from Jalna. He was about fifty, and more than thirty of those years he had spent in the saddle. This time it had gone wrong. His army had plundered Jalna, and its loads were too heavy. <b>Ranmast Khan</b> had caught up with the rear, and Sidhoji Nimbalkar had turned to face him. A much larger force was coming from Aurangabad. <b>Bahirji</b>, the Maharaj’s chief scout, knew a way through the hills. It was no path for heavy loads. Decide what the army can do without.",
  hint: "Follow Bahirji Naik through the dark and leave loads behind when the pursuers come close.",
  truth: "<b>What happened after Jalna:</b> Chhatrapati Shivaji Maharaj’s men had taken the wealth of the town for three or four days, even from people who had fled to the garden of a Muslim saint, Sayyid Jan Muhammad. On the way home Ranmast Khan struck. Sidhoji Nimbalkar held him for three days and was killed. Kesari Singh, an officer of the emperor, is said to have sent the Maharaj a secret warning. Bahirji led the army out by a hidden path. English merchants heard that four or five thousand horsemen were lost. The oldest Maratha chronicle makes it sound better. At Patta he rested, and he gave the fort a new name: Vishramgad, the place of rest. It was his last campaign. He died of an illness at Raigad in early April 1680. In 1681 the emperor Aurangzeb came south himself and never went home again.",

  setup(g) {
    begin(g, { found: [0, 0], ids: [[], []], holds: HOLDS[g.difficulty], trail: [], track: 0, dropped: 0, rear: 0 }); know(g, (x, y) => Math.max(country.open(x, y) / 2, Math.hypot(x + O - P.Start.x, y + O - P.Start.y) / 8)); // one knows the country by day; the fort shows itself later
    clear(g, (e) => far(e, P.Start) < 8 || far(e, P.Patta) < 5 || POSTS.some(([p]) => far(e, p) < 4) || DOORS.some((d) => far(e, d) < 7));
    DOORS.forEach((d, k) => { for (const [x, y] of hedge(g, d)) { const e = g.addNode('tree', x, y); if (e) g.task.ids[k].push(e.id); } });
    for (const [x, y] of [[-3, -3], [-4, 1], [0, -5]]) { const b = calm(raise(g, 'house', 0, Math.round(P.Patta.x) + x, Math.round(P.Patta.y) + y)); if (b) b.style = 5; } const lamp = raise(g, 'beacon', 0, Math.round(P.Patta.x) - 1, Math.round(P.Patta.y) - 3); if (lamp) { lamp.fled = true; g.task.lamp = lamp.id; }
    put(g, 'shivajiraider', 0, P.Start.x - 3, P.Start.y + 2); put(g, 'bahirji', 0, P.Start.x - 6, P.Start.y + 5); put(g, 'tiredrider', 0, P.Start.x - 2, P.Start.y + 5, RIDERS + (g.difficulty === 'hard' ? 0 : 8), 7); put(g, 'jalnaload', 0, P.Start.x + 1, P.Start.y - 1, LOADS, 4);
    for (const u of [...put(g, 'sidhoji', 0, P.Start.x + 5, P.Start.y - 4), ...put(g, 'marathahorse', 0, P.Start.x + 6, P.Start.y - 3, 16, 8)]) { u.rear = 1; if (u.type !== 'sidhoji') u.hp = u.maxHp = Math.round(u.maxHp * 1.5); } // his men are fresh: they bear the brunt
    POSTS.forEach(([p, n], k) => { if (n) for (const u of put(g, 'mughalhorse', 1, p.x, p.y, many(g, n), 4)) { u.post = k; } });
  },
  night: (g) => { const s = g.time % NIGHTFALL; return 0.85 * Math.min(1, Math.max(0.15, s < DAWN ? 0.15 : (s - DAWN) / 8), Math.max(0.15, (NIGHTFALL - s) / 8)); },
  lights: (g) => (g.task.near ? [{ x: P.Patta.x - 0.5, y: P.Patta.y - 2.5, r: 6 }] : []),

  judge(g) {
    tough(g, 1.05); mend(g); const T = g.task, S = hero(g, 'shivajiraider', 'Chhatrapati Shivaji Maharaj'), us = soldiers(g, 0).filter((u) => !u.def.unarmed && !u.rear), all = soldiers(g, 1), foes = all.filter((u) => !u.charge), dt = g.time - (T.at ?? g.time); T.at = g.time;
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    if (!S) { T.end = 'king'; g.over = 'defeat'; return; } if (us.length < NEED + 1) { T.end = 'few'; g.over = 'defeat'; return; }
    // ---- first the attack on the rear: whoever rides beside Sidhoji Nimbalkar beats it off with him
    const chargers = all.filter((u) => u.charge); hunt(g, chargers);
    if (!T.go) {
      T.charge ||= 0; const few = chargers.length <= (T.chargers || 0) * 0.25, Q = CHARGE[T.charge]; for (const u of mine(g, 0)) if (u.rear) { u.hp = Math.max(u.hp, u.maxHp * (u.type === 'sidhoji' ? 0.5 : 0)); if (!u.order && chargers.length) { g.cmdAttack([u], nearest(u, chargers)); if (u.order) u.order.own = 1; } }
      if (Q && g.time > 7 && (!T.charge || few && (T.calm ||= g.time) + 9 < g.time || g.time > T.chargeAt + 60)) { const [n, words] = Q, x = P.Start.x + (T.charge ? 15 : 5), y = P.Start.y - (T.charge ? 5 : 16); for (const u of put(g, 'mughalhorse', 1, x, y, many(g, n * CHARGES[g.difficulty]), 5)) u.charge = 1; T.charge++; T.chargeAt = g.time; T.calm = 0; T.chargers = mine(g, 1).filter((u) => u.charge && !u.fled).length; say(g, words, true, { x, y }); ping(g, { x, y }); }
      else if (!Q && (few || g.time > T.chargeAt + 80)) { T.go = g.time; for (const u of chargers) { u.fled = true; u.charge = 0; u.flown = g.time; g.cmdMove([u], P.Start.x + 2, P.Start.y - 22, false); } const own = us.length, spare = mine(g, 0, 'marathahorse').filter((u) => u.rear).slice(0, Math.max(0, Math.min(10, RIDERS + (g.difficulty === 'hard' ? 2 : 9) - own))); for (const u of spare) { u.rear = 0; u.order = null; } for (const u of mine(g, 0)) if (u.rear) u.fled = true; if (spare.length > 1) say(g, `${spare.length} of his fresh riders come with you.`); }
    }
    if (T.go && !foes.some((v) => far(v, S) < 14)) for (const u of us) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // on the way they bind their wounds
    for (const u of mine(g, 1)) if (u.flown && g.time > u.flown + 14) leave(g, u);
    if (T.go) once('start', "Sidhoji Nimbalkar holds them. He says: ride on."); if (T.won) { if (g.time > T.won + 5) g.over = 'victory'; return; }
    if (T.go) for (const u of mine(g, 0)) if (u.rear) { u.scanT = 3; if (far(u, P.Start) > 24 || g.time > T.go + 36) leave(g, u); else go(g, [u], { x: P.Start.x + 2, y: P.Start.y - 22 }); } // back to the fight, over the edge of the picture

    // ---- the men of the village are soldiers of his, too, but far away. Only those beside him ride with him; without them the gate never opens, and the ride would have no end
    T.beside = us.filter((u) => u !== S && far(u, S) < BESIDE).length; if (T.go && !T.won) { T.alone = T.beside < NEED ? (T.alone || 0) + dt : 0; if (T.alone > 6) once('alone', `There are not ${NEED} riders left around the Maharaj. Send soldiers from the village to him, or he has to turn back.`, true); if (T.alone > ALONE) { T.end = 'few'; g.over = 'defeat'; return; } }

    // ---- Bahirji looks for the hidden paths
    const B = mine(g, 0, 'bahirji').find((u) => !u.fled); LOOK.forEach((d, k) => {
      if (T.found[k] >= 1) return; const there = [B, S].find((u) => u && far(u, d) < NEAR + 1.5 && (!u.order || u.order.t === 'wait')); if (!there) return; T.found[k] += dt / FIND[g.difficulty] * (there === B ? 1 : 0.4); // without him the king has to grope for it himself
      if (T.found[k] >= 1) { T.found[k] = 1; for (const id of T.ids[k]) { const e = g.byId.get(id); if (e && !e.dead) g.kill(e); } g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'node') { g.byId.delete(e.id); return false; } return true; }); ping(g, DOORS[k]); say(g, k ? 'Bahirji Naik has found the second path. There are guards where it comes out: keep a load ready for them.' : "Bahirji Naik has found the path. Stay close to him."); }
    });

    // ---- the loads
    const L = loads(g), packers = mine(g, 1).filter((v) => v.busy); if (T.go && g.time > T.go + 42 && L.length > 4) once('slow', "The loads are slowing us down. When the pursuers are close, leave the last one, and they will stop for it. Keep some in front: guards ahead can be bought off too.");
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
    if (T.go) T.holds = Math.max(0, T.holds - dt); if (!T.holds && !T.after) { T.after = 1; T.hunt = 0; say(g, "No more news from the rear guard.", true); }
    const hunters = mine(g, 1).filter((u) => u.hunts); if (T.after && g.time > T.hunt && hunters.length < 4 && !(T.near && T.waves)) { T.waves = (T.waves || 0) + 1; T.hunt = g.time + 60; if (T.waves > 1) say(g, 'New riders from Aurangabad are on the track!', true); const [x, y] = T.trail[Math.floor(T.track)] || [P.Start.x, P.Start.y]; for (const u of [...(T.waves === 1 ? put(g, 'ranmastkhan', 1, x, y) : []), ...put(g, 'mughalhorse', 1, x, y, many(g, 15), 4)]) u.hunts = 1; }
    const pack = hunters, busy = pack.some((u) => u.busy || bait.some((b) => far(u, b) < 8)); if (pack.length && !busy) { T.step = (T.step || 0) + PACE[g.difficulty] * dt; while (T.track < T.trail.length - 1) { const [a, b] = [T.trail[T.track], T.trail[T.track + 1]], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (T.step < d) break; T.step -= d; T.track++; } } T.gap = pack.length ? pack.reduce((a, u) => Math.min(a, far(u, rear)), 999) : 0;
    if (pack.some((u) => us.some((v) => far(u, v) < 12))) once('here', 'Ranmast Khan’s riders are right behind the column!', true);

    T.alarm ??= {}; for (const u of foes) if (!u.hunts && u.post !== undefined && (u.lastHit && g.time - u.lastHit < 4 || us.some((v) => far(v, u) < (u.post === 0 || u.post === 2 ? 6 : SEES)))) T.alarm[u.post] = g.time; // one guard who sees riders calls the whole post
    for (const u of foes) { // whoever sees somebody strikes; whoever hears of a load goes for it; the others keep their post or the track
      u.scanT = 3; const hit = u.lastHit && g.time - u.lastHit < 4, b = u.hunts ? nearest(u, bait.filter((q) => far(q, u) < 8)) : null, called = !u.hunts && g.time - (T.alarm[u.post] ?? -99) < 6, t = nearest(u, us.filter((v) => far(v, u) < (called ? 22 : hit ? 9 : b ? 2 : u.post === 0 || u.post === 2 ? 6 : SEES))); if (t) { if (!u.order || u.order.t !== 'attack' || g.byId.get(u.order.id)?.dead) g.cmdAttack([u], t); continue; } if (u.order && u.order.t === 'attack') u.order = null;
      const at = b ? { x: b.x + (u.id % 3) - 1, y: b.y + ((u.id >> 1) % 3) - 1 } : u.hunts ? { x: (T.trail[Math.floor(T.track)] || [0])[0], y: (T.trail[Math.floor(T.track)] || [0, 0])[1] } : POSTS[u.post][0]; if (far(u, at) > (b ? 2.5 : 3.5)) { if (!u.order || Math.hypot(u.order.x - at.x, u.order.y - at.y) > 2.5) g.cmdMove([u], at.x, at.y, false); } else still(u);
    }

    if (L.length && T.found[0] >= 1) { const w = foes.find((v) => !v.hunts && v.post !== 0 && v.post !== 2 && [...L, S, ...us].some((q) => far(q, v) < SCENT + 6)); T.guarded = w && !w.busy && !bait.some((q) => far(q, w) < SCENT) ? w.post : 0; if (w) { once('watch' + w.post, 'Riders watch the way out. Halt the riders, bring a load near to them, and leave it: they will carry it off, and the way is free.'); if (!T['seen' + w.post]) { T['seen' + w.post] = 1; ping(g, POSTS[w.post][0]); } } }

    // ---- the ring closes, and the lights of Patta
    if (!T.ring && (far(S, P.Rest2) < 7 && T.found[0] >= 1 || T.found[1] > 0)) { T.ring = g.time; say(g, "A secret message from Kesari Singh: go now, before they close the ring."); } if (T.ring && !T.shut && g.time > T.ring + RING + ({ easy: 90, standard: 50 }[g.difficulty] || 0)) { T.shut = 1; ping(g, POSTS[4][0]); say(g, 'The ring is closing before Patta!', true); for (const u of put(g, 'mughalhorse', 1, POSTS[4][0].x, POSTS[4][0].y - 3, many(g, CLOSES), 4)) u.post = 4; }
    if (g.time > NIGHTFALL * 2) once('third', "Third night. Nobody sleeps. Keep walking."); if (far(S, P.Patta) < 24 && !T.near) { T.near = 1; const b = g.byId.get(T.lamp); if (b) b.lit = 1; ping(g, P.Patta); say(g, "Lights on the hill. That is Patta!"); }
    // ---- before the gate: riders have come round the hill, and those of the fort come down to help
    if (T.near && !T.round && far(S, P.Patta) < 22) {
      T.round = g.time; const n = Math.max(5, many(g, ROUND[g.difficulty]) - foes.filter((u) => u.post === 4).length); T.shut = T.shut || 1; const at = { x: P.Patta.x + 10, y: P.Patta.y + 3 }; for (const u of put(g, 'mughalhorse', 1, at.x, at.y, n, 5)) u.charge = 1; T.rounds = mine(g, 1).filter((u) => u.charge && !u.fled).length; put(g, 'marathahorse', 0, P.Patta.x, P.Patta.y + 2, HELP, 4);
      ping(g, at); say(g, 'Riders have come round the hill! The gate cannot open while they are here. The horsemen of Patta come down to help you. Now fight!', true, at);
    }
    T.barred = T.round ? mine(g, 1).filter((u) => u.charge && !u.fled).length : 0; const open = T.round && T.barred <= T.rounds * 0.25 && g.time > T.round + 5; if (open) for (const u of chargers) { u.fled = true; u.charge = 0; u.flown = g.time; g.cmdMove([u], u.x + 14, u.y + 8, false); }
    const safe = us.filter((u) => u !== S && far(u, P.Patta) < HOME + 3).length; T.safe = safe; if (far(S, P.Patta) < HOME && safe >= NEED && foes.some((v) => far(v, S) < 11)) once('heels', 'The gate stays shut while their riders are at our heels!', true);
    if (T.round && (open || T.barred === 0) && g.time > T.round + 5 && far(S, P.Patta) < HOME && safe >= NEED && !all.some((v) => !v.fled && far(v, S) < 11)) { T.won = g.time; T.saved = L.filter((u) => far(u, P.Patta) < 14).length; ping(g, P.Patta); }
  },
  drop(g, u) { u.left_ = 1; u.left = 1; u.fled = true; u.order = { t: 'wait', left: 1.6 }; u.path = null; g.task.dropped++; ping(g, u); },

  acts(g) { const T = g.task, n = loads(g).length; if (T.won || !T.go) return []; return [...(n ? [{ key: 'last', label: 'Leave the last load' }] : []), ...(n > 1 ? [{ key: 'first', label: 'Leave the first load' }] : []), ...(T.holds > 0 && T.rear < 2 ? [{ key: 'rear', label: 'Send 6 riders to Sidhoji Nimbalkar' }] : [])]; },
  act(g, key) {
    const T = g.task; if (T.won) return; const L = loads(g);
    if (key === 'last' || key === 'first') { const w = key === 'last' ? 1 : -1, u = L.reduce((a, v) => (!a || w * (this.way(v) - this.way(a)) > 0 ? v : a), null);
      if (u && w < 0 && T.guarded && !this.seen(g, u)) { ping(g, POSTS[T.guarded][0]); say(g, 'From so far away the guards do not see a load. Bring the first load nearer to them.', true); return; } if (u) this.drop(g, u); }
    if (key === 'rear' && T.holds > 0 && T.rear < 2) { const men = mine(g, 0, 'tiredrider').filter((u) => !u.fled).sort((a, b) => far(a, P.Start) - far(b, P.Start)).slice(0, REAR); if (men.length < REAR) return; T.rear++; T.holds += MORE; for (const u of men) leave(g, u); say(g, 'Six riders go back to Sidhoji Nimbalkar. He can hold a little longer.'); }
  },
  seen: (g, u) => mine(g, 1).some((v) => v.post === g.task.guarded && !v.hunts && far(v, u) < SCENT - 1), // do the guards who bar the way see a load from there?
  way(u) { // how far still to go: through the points of the road, so that a bend does not count as nearer
    const K = [P.Rest1, LOOK[0], P.Exit1, P.Rest2, LOOK[1], P.Exit2, P.Patta]; let k = 0, b = 1e9; K.forEach((p, n) => { const d = far(u, p); if (d < b) { b = d; k = n; } }); return (K.length - k) * 100 + (k ? -far(u, K[k - 1]) : far(u, K[0]));
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivajiraider')[0], n = loads(g).length, k = T.found[0] < 1 ? 0 : 1, men = T.beside ?? soldiers(g, 0).filter((u) => u.type === 'tiredrider').length, out = []; if (T.won) return ['The riders have reached Patta'];
    if (!T.go) { const m = soldiers(g, 1).filter((u) => u.charge).length; return [T.charge ? { text: `Beat Ranmast Khan’s riders: ${m} still fight`, bar: 1 - m / Math.max(1, T.chargers) } : 'Stand by Sidhoji Nimbalkar. They are coming', `Loads: ${loads(g).length}`, { text: 'Chhatrapati Shivaji Maharaj', bar: S ? S.hp / S.maxHp : 0 }]; }
    if (T.barred) out.push({ text: `Fight before the gate: ${T.barred} riders are left`, bar: 1 - T.barred / Math.max(1, T.rounds), bad: true });
    out.push({ text: `Bring the Maharaj and at least ${NEED} riders to Patta. Beside him: ${men}`, bad: men < NEED + 6 }); if (T.alone > 6) out.push({ text: `Send soldiers to him from the village: he turns back in ${clock(Math.max(0, ALONE - T.alone))}`, bad: true }); const L1 = loads(g).reduce((a, v) => (!a || this.way(v) < this.way(a) ? v : a), null); if (T.packing) out.push('The guards are packing the load. Wait until they ride off with it'); else if (T.guarded && L1) out.push({ text: this.seen(g, L1) ? 'The guards see the first load: press “Leave the first load”' : 'Riders watch the way out. Halt the riders, and bring a load near the guards', bad: true });
    if (T.holds > 0) out.push({ text: `Sidhoji Nimbalkar holds them: ${clock(T.holds)}`, bar: Math.min(1, T.holds / HOLDS[g.difficulty]) }); else out.push(T.gap ? { text: `Ranmast Khan: ${Math.round(T.gap)} steps behind`, bar: Math.max(0, 1 - T.gap / 60), bad: true } : 'Nobody is on the track now');
    if (T.found[k] < 1) out.push({ text: T.found[k] || mine(g, 0, 'bahirji').some((u) => far(u, LOOK[k]) < NEAR + 1.5) ? `Bahirji Naik looks for the ${k ? 'second' : 'first'} path` : `Send Bahirji Naik to the ring: he finds the ${k ? 'second' : 'first'} path there`, bar: T.found[k] }); else out.push('Both hidden paths are found'); if (T.ring && !T.shut) out.push({ text: `The ring closes in ${clock(T.ring + RING + ({ easy: 90, standard: 50 }[g.difficulty] || 0) - g.time)}`, bad: true });
    out.push(`Loads: ${n} kept, ${T.dropped} left behind`, { text: 'Chhatrapati Shivaji Maharaj', bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Chhatrapati Shivaji Maharaj', mine(g, 0, 'shivajiraider')[0]), g.task.gap > 0 && g.task.gap < 14 && { text: 'They are right behind', bad: true }],
  rings(g) { const T = g.task; return [...LOOK.filter((d, k) => T.found[k] < 1 && (k === 0 || T.found[0] >= 1)).map((d) => ({ x: d.x, y: d.y, r: NEAR + 1.5, name: 'A hidden path' })), ...(T.guarded ? [{ x: POSTS[T.guarded][0].x, y: POSTS[T.guarded][0].y, r: SEES, bad: true, name: 'Guards' }] : []), { x: P.Patta.x, y: P.Patta.y, r: HOME, name: 'Patta' }]; },
  signs: (g) => mine(g, 0, 'jalnaload').filter((u) => u.left_).map((u) => ({ x: u.x, y: u.y, art: 'i_cart.png', small: true, grey: true })),

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['The gate of Patta', T.saved ? 'The gate of Patta closed behind them. A little of the treasure had come through, and the kingdom was kept.' : "The gate of Patta closed behind Chhatrapati Shivaji Maharaj. Much of the treasure was lost, and the kingdom was kept."];
    return { king: ['Chhatrapati Shivaji Maharaj is wounded and carried away', "The ring had closed, and there was no path left. Bahirji Naik searched the hills until morning."], few: ['Too few', 'There were not ten riders left around Chhatrapati Shivaji Maharaj, and the hills were full of torches.'] }[T.end] || ['The ring has closed', "The ring had closed, and there was no path left. Bahirji Naik searched the hills until morning."];
  },
};
