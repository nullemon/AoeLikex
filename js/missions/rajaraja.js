// The campaign of Emperor Rajaraja Chola. Stories: docs/writing/rajaraja.json (they are spoken: whoever changes one must have it recorded again). Facts and sources: docs/campaigns.md,
// "Rajaraja Chola"; the ground: docs/places/<chapter>.md.
// Boats on the Sand, Kandalur Salai, about 988. Fourteen warships lie on the sand in three places, and their crews sleep in the huts behind them. Whoever comes near wakes the crews of that beach, and the
// noise wakes the next beach soon after. Awake, four men push each ship towards the water; a ship that burns is given up. So: three parties, one before each beach, and all three strike at the same moment.
// The ships are empty hulls and never sail: one that reaches the water is gone, and its men wade ashore a little later to fight. On the right live fishermen, whose boats and huts are not to be touched.
import coast from '../lands/kandalur.js';
import { put, raise, clear, mend, mine, say, soldiers, hero, hunt, leave, alive, over, station, guard, clock } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, near, calm } from './pratap_land.js';
import { lead, glades } from './chola_lead.js';

const at = (s, d) => spot(55 + (s + d) / 2, 55 + (s - d) / 2); // s: steps down the screen from the middle of the land, d: to the right
const shore = (d) => { for (let s = 0; s < 90; s++) if (coast.water(55 + (s + d) / 2, 55 + (s - d) / 2)) return s; return 90; }; // the first water below
const tile = (p) => ({ x: Math.floor(p.x), y: Math.floor(p.y) });
export const BEACHES = [{ name: 'the western beach', ds: [-66, -58, -50, -42, -34] }, { name: 'the middle of the bay', ds: [-12, -6, 0, 6, 12] }, { name: 'the eastern beach', ds: [28, 34, 40, 46] }];
export const BERTHS = BEACHES.flatMap((b, k) => b.ds.map((d) => { const s = shore(d); return { k, d, ...at(s - 5, d), hut: at(s - 16, d + 1), sea: at(s - 2, d) }; })); // where each ship lies, where its crew sleeps
BEACHES.forEach((b, k) => { const all = BERTHS.filter((q) => q.k === k), d = all.reduce((n, q) => n + q.d, 0) / all.length, s = shore(Math.round(d)); Object.assign(b, { at: at(s - 6, d), wait: at(s - 30, d), fire: at(s - 10, d), guard: at(s - 19, d) }); });
export const BOATS = [59, 64, 69, 74].map((d) => at(shore(d) - 3, d)), HUTS = [[57, 13], [63, 16], [69, 13], [74, 17], [60, 22], [66, 24], [72, 23]].map(([d, up]) => at(shore(d) - up, d)), VILLAGE = at(shore(66) - 10, 66);
export const START = at(-74, -8), HILL = at(-40, -22), POSTS = [at(-12, -46), at(-14, -4), at(-12, 40)], GAPS = [at(-13, -70), at(-13, -25), at(-13, 18)]; // watch fires on the last hill, and the dark ground between them
const FLEET = BERTHS.length, WANT = 10, LOST = FLEET - WANT + 1; // so many at sea, and ten can no longer burn
const DAY = { easy: 330, standard: 300, hard: 225 }, SPREAD = { easy: 30, standard: 22, hard: 11 }, PUSH = { easy: 1800, standard: 1500, hard: 375 }, CREW = 4, AGAIN = { easy: 24, standard: 18, hard: 9 }, MOST = { easy: 5, standard: 6, hard: 9 };
// DAY: when the crews get up by themselves. SPREAD: seconds until the noise wakes the next beach. PUSH: seconds of one man's pushing until a ship floats (four men: a quarter of it). AGAIN: until another man comes out of the hut for one who fell. MOST: men a hut holds
const FREE = { easy: 9, standard: 14, hard: 1 }, ALONE = { easy: 45, standard: 40, hard: 25 }; // so much faster the crews push, one ship after another, when no Chola soldier has been at their beach for ALONE seconds
const CATCHES = { easy: 0.78, standard: 0.74, hard: 0.58 }, // a hull catches fire when so much of it is left: below Hard a few blows less are needed, for a hand that gives its orders slowly
   BURNS = { easy: 40, standard: 45, hard: 90 }, DOUSE = { easy: 200, standard: 150, hard: 46 }, BACK = 38, GARRISON = { horseman: 7 }, LINES = [{ at: GAPS[1], men: { swordsman: 6, spearman: 6 } }, { at: HILL, men: { spearman: 7, archer: 7 } }, { at: at(-58, -14), men: { swordsman: 7, archer: 5, spearman: 3 } }], // three lines of the garrison on the way back to the hill, and riders behind
   SEES = 6.5, FAR = 7, LIGHT = { easy: 16, standard: 12, hard: 5 }; // DOUSE: seconds of one man's work until a fire is out. FAR: how far the men at a watch fire see. LIGHT: how long they need to set it burning // below this part of its health a ship is on fire and burns down by itself in so many seconds; so long until the men of a ship that got away wade ashore; how far a watchman sees in the dark
const STAND = [[-1.9, -0.3], [-0.3, -1.9], [-1.8, 1.0], [1.0, -1.8]]; // where four men put their shoulders to a hull, on the side of the land
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };

export const kandalur = {
  places: { BEACHES, BERTHS, BOATS, HUTS, START, HILL, POSTS, GAPS, WANT, LOST }, // for the practice players
  names: ['Cholas', 'Fleet of the southern kings'], flags: ['chola', 'chera'], weather: 'fair', nobuild: true, notrain: true, most: 80,
  land: coast.with({ starts: [[55 + (-74 - 8) / 2, 55 + (-74 + 8) / 2], [55 + 21, 55 + 21]], wells: 0, keep: (x, y) => { const s = x + y - 110, d = x - y; return s > shore(Math.max(-77, Math.min(77, Math.round(d)))) - 26 || Math.hypot(x - (START.x - spot(0, 0).x), y - (START.y - spot(0, 0).y)) < 10; } }),
  story: '<b>Emperor Rajaraja Chola</b> had become king of the Cholas three years before. On the far coast, beyond the mountains, lay Kandalur Salai. The kings of the south kept warships there, and those ships could close the sea to the emperor’s merchants. His own sailors were good, but they were few. On the water he would have lost. So he looked at the beach early in the morning. The boats were lying on the sand, high and dry, and the crews were asleep in their huts.',
  hint: 'Come over land before first light, and burn the boats while the crews are still asleep.',
  truth: '<b>What happened at Kandalur Salai:</b> Emperor Rajaraja Chola’s inscriptions praise this victory in one very short sentence: “who destroyed Kandalur Salai”. They say it again and again, and they do not explain it. A stone found in 2009 says more: that he split a ship of the Chera king in two and destroyed boats there. What a salai was is still argued: a roadstead for ships, a hall, a house where Brahmins were fed, or a place where young men learned to fight. Where it lay is argued too. Most scholars put it in today’s Thiruvananthapuram; the game puts it on the bay of Vizhinjam, a little to the south, which is a second opinion. It was his first great victory, and later kings of his house took over the sentence.',

  setup(g) {
    begin(g, { s: BERTHS.map(() => ({ state: 'beach', id: 0, out: 0, men: 0, next: 0, wet: 0 })), post: POSTS.map(() => ({ seen: 0, lit: 0, id: 0 })), awake: BEACHES.map(() => 0), burnt: 0, lit: 0, out: 0, back: [], said: {}, harm: 0 }); for (const p of g.players) p.popCap = 200;
    clear(g, (e) => BERTHS.some((q) => far(e, q) < 6 || far(e, q.hut) < 3.5) || BEACHES.some((b) => far(e, b.fire) < 4 || far(e, b.guard) < 5) || BOATS.some((q) => far(e, q) < 4) || POSTS.some((q) => far(e, q) < 4) || HUTS.some((q) => far(e, q) < 3.5) || far(e, START) < 9);
    glades(g); // no closed spots in the woods: see chola_lead.js
    BERTHS.forEach((q, i) => { const p = tile(q), b = g.canPlace(1, 'warship', p.x - 1, p.y - 1, true) && g.addBuilding('warship', 1, p.x - 1, p.y - 1, true); if (b) { b.ship = i; g.task.s[i].id = b.id; } else g.task.s[i].state = 'none'; const h = tile(q.hut); if (g.canPlace(1, 'house', h.x - 1, h.y - 1, true)) Object.assign(calm(g.addBuilding('house', 1, h.x - 1, h.y - 1, true)), { style: 1 }); });
    for (const q of BOATS) { const p = tile(q); if (g.canPlace(1, 'fishingboat', p.x, p.y, true)) g.addBuilding('fishingboat', 1, p.x, p.y, true).fish = 1; }
    for (const q of HUTS) { const p = tile(q); if (g.canPlace(1, 'fisherhut', p.x - 1, p.y - 1, true)) Object.assign(g.addBuilding('fisherhut', 1, p.x - 1, p.y - 1, true), { style: 1, fish: 1 }); }
    BEACHES.forEach((b, k) => { for (const u of station(put(g, 'spearman', 1, b.fire.x, b.fire.y, 2, 2))) { u.watch = k; u.beach = k; } });
    POSTS.forEach((q, k) => { const p = tile(q), b = raise(g, 'beacon', 1, p.x, p.y); if (b) { b.fled = true; g.task.post[k].id = b.id; } for (const u of station(put(g, 'spearman', 1, q.x + 1.5, q.y + 1.5, 3, 3))) u.post_ = k; });
    know(g, coast.open); mapped(g);
    const K = put(g, 'rajaraja', 0, START.x, START.y - 2)[0]; K.umbrella = true;
    put(g, 'cholaguard', 0, START.x - 6, START.y + 1, 24, 8); put(g, 'swordsman', 0, START.x + 4, START.y + 1, 18, 6); put(g, 'archer', 0, START.x - 1, START.y + 6, 15, 8);
  },

  wake(g, k, why) { // the crews of one beach get up: the guard at once, the sailors from their huts
    const T = g.task, b = BEACHES[k]; if (T.awake[k]) return; T.awake[k] = g.time; T.first ??= g.time;
    for (const u of [...put(g, 'swordsman', 1, b.guard.x, b.guard.y, many(g, 4), 4), ...put(g, 'archer', 1, b.guard.x, b.guard.y - 2, many(g, 2), 4)]) u.beach = k;
    BERTHS.forEach((q, i) => { if (q.k === k) T.s[i].next = g.time + 1 + (i % 3); });
    if (why === 'seen') say(g, `A watchman has seen your men. The crews of ${b.name} are waking!`, true); else if (why === 'noise') say(g, `The noise has reached ${b.name}. They are waking there too.`, true); ping(g, b.at);
  },

  judge(g) {
    const T = g.task, lvl = g.difficulty, K = hero(g, 'rajaraja', 'Emperor Rajaraja Chola'), done = (end, how) => { T.end = end; g.over = how; }, dt = g.time - (T.at ?? g.time); T.at = g.time; mend(g);
    lead(g, K); // he does not fight alone: see chola_lead.js
    const once = (key, text, p, bad) => { if (T.said[key]) return false; T.said[key] = 1; say(g, text, bad); if (p) ping(g, p); return true; }, us = soldiers(g, 0), foes = mine(g, 1);
    if (!K) return done('king', 'defeat'); if (us.length < 6) return done('few', 'defeat');
    if (g.time > 3) once('hill', 'The last hill. Down there is the sea.', HILL); if (g.time > 14) once('dark', 'The crews sleep while it is dark. Bring your men before all three beaches, and strike at all three together.', BEACHES[1].at); if (g.time > 26) once('look', 'Warships on the left, fishing boats on the right. Look closely!', VILLAGE); if (g.time > 7 && once('fires', 'Watch fires on the hill. Go through the dark between them.', POSTS[1])) { ping(g, POSTS[0]); ping(g, POSTS[2]); } if (!T.first && us.some((u) => u.y + u.x > POSTS[1].x + POSTS[1].y + 12)) once('how', 'To burn a warship, choose men with swords or spears and click on it with the right button. Arrows hardly harm a hull.', BEACHES[1].at);

    // ---- the fishermen
    for (const b of g.ents) if (b.fish && b.hp < b.maxHp) { if (once('huts', 'Leave the huts alone. The people there have done nothing.', b, true)) T.harm = 1; if (b.dead || b.hp < b.maxHp * 0.55) return done('huts', 'defeat'); }
    if (BOATS.concat(HUTS).length > g.ents.filter((b) => b.fish && !b.dead).length + (T.gone || 0)) return done('huts', 'defeat');

    // ---- the watch fires on the hill
    T.post.forEach((W, k) => {
      const here = foes.filter((u) => u.post_ === k); if (W.lit || !here.length) return;
      if (!W.seen && (here.some((u) => near(g, 0, u, FAR).length) || here.some((u) => g.time - (u.lastHit || -99) < 2))) { W.seen = g.time; once('post', 'The men at a watch fire have seen your men. Strike them down before it burns, or all the beach will know!', POSTS[k], true); }
      if (W.seen && g.time > W.seen + LIGHT[lvl]) { W.lit = g.time; const b = g.byId.get(W.id); if (b) b.lit = true; if (!T.first) { say(g, 'A watch fire is burning on the hill. Every crew on the beach is awake!', true); BEACHES.forEach((b, n) => this.wake(g, n)); } }
    });
    hunt(g, foes.filter((u) => u.post_ !== undefined && T.post[u.post_].seen && near(g, 0, u, 12).length)); guard(g, foes.filter((u) => u.post_ !== undefined && !T.post[u.post_].seen), 3);

    // ---- who wakes
    if (g.time > DAY[lvl] && !T.first) { once('day', 'The sun is up. The crews are going to their boats!', BEACHES[1].at, true); BEACHES.forEach((b, k) => this.wake(g, k)); }
    for (const u of foes) if (u.watch !== undefined && !T.awake[u.watch] && (near(g, 0, u, SEES).length || g.time - (u.lastHit || -99) < 2)) this.wake(g, u.watch, 'seen');
    BEACHES.forEach((b, k) => { if (!T.awake[k] && (near(g, 0, b.at, 5).length || BERTHS.some((q, i) => q.k === k && T.s[i].state !== 'beach' && T.s[i].state !== 'none'))) this.wake(g, k, 'seen'); });
    BEACHES.forEach((b, k) => { if (!T.awake[k] && T.awake.some((t, n) => t && g.time > t + SPREAD[lvl] * Math.abs(n - k))) this.wake(g, k, 'noise'); });

    // ---- the ships
    let pushed = 0, soon = 1e9;
    T.s.forEach((S, i) => {
      if (S.state !== 'beach' && S.state !== 'lit') return; const q = BERTHS[i], b = g.byId.get(S.id);
      if (!b || b.dead) { S.state = 'burnt'; T.burnt++; if (T.burnt < WANT) say(g, `A warship has burnt down. That makes ${T.burnt} of ${WANT}.`); return; }
      if (S.state === 'beach' && b.hp < b.maxHp * CATCHES[lvl]) { S.state = 'lit'; T.lit++; if (once('first', T.post.some((W) => W.lit) ? 'The first ship burns.' : 'The first ship burns. Now they are awake.', b)) this.wake(g, q.k); }
      if (S.state === 'lit') { b.hp -= b.maxHp * CATCHES[lvl] / BURNS[lvl] * dt; if (b.hp <= 0) { g.kill(b); return; } }
      if (!T.awake[q.k]) return;
      const crew = foes.filter((u) => u.ship === i); // men come out of the hut, and another for each who falls
      if (crew.length < CREW && S.men < MOST[lvl] && g.time > S.next) { const [u] = put(g, 'sailor', 1, q.hut.x + 1.5, q.hut.y + 1.5); if (u) { u.ship = i; u.beach = q.k; u.at = S.men % CREW; S.men++; } S.next = g.time + (S.men < CREW ? 1.2 : AGAIN[lvl]); }
      let n = 0; for (const u of crew) {
        const p = { x: q.x + STAND[u.at][0], y: q.y + STAND[u.at][1] }, hit = g.time - (u.lastHit || -99) < 3, foe = hit && near(g, 0, u, 2.6).sort((a, c) => far(a, u) - far(c, u))[0];
        if (foe) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], foe); } else if (far(u, p) > 1.1) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], p.x, p.y, false); } else { still(u); if (!hit) n++; }
      }
      if (n && S.state === 'lit') { S.wet += n * dt; once('sand', 'They are throwing wet sand on the fire. Keep them away from the burning ships!', b, true); if (S.wet >= DOUSE[lvl]) { S.state = 'beach'; S.wet = 0; T.lit--; b.hp = b.maxHp * (CATCHES[lvl] + 0.06); say(g, 'A fire is out. Set that ship on fire again.', true); ping(g, b); } return; }
      // left alone, all hands of a beach go to its first ship
      if (n) { if (near(g, 0, BEACHES[q.k].at, 19).length) (T.seenat ??= [-99, -99, -99])[q.k] = g.time; const since = Math.max(T.awake[q.k], T.seenat ? T.seenat[q.k] : -99) + ALONE[lvl], free = g.time > since && !T.s.some((Z, j) => j < i && BERTHS[j].k === q.k && Z.state === 'beach'), rest = (PUSH[lvl] - S.out) / n; S.out += n * dt * (free ? FREE[lvl] : 1); soon = Math.min(soon, free ? rest / FREE[lvl] : Math.min(rest, Math.max(0, since - g.time) + rest / FREE[lvl])); if (free && lvl !== 'hard') once(`free${q.k}`, `Nobody is stopping the crews at ${BEACHES[q.k].name}. Send men there at once!`, b, true); pushed++; if (S.out > PUSH[lvl] * 0.3) once('push', 'They are pushing boats into the water. Stop them!', b, true); }
      if (S.out >= PUSH[lvl]) { // afloat: the hull is gone from the sand, and its men with it
        S.state = 'out'; T.out++; g.stand(b, false); b.dead = true; for (const u of crew) leave(g, u); T.back.push({ t: g.time + BACK, i }); ping(g, q.sea);
        if (T.out === 2) say(g, 'Two ships are in the water. Their men are coming back to fight.', true); else say(g, T.out === 1 ? 'One ship is in the water!' : `${T.out} ships are in the water!`, true);
      }
    });
    g.ents = g.ents.filter((e) => { if (e.dead && e.kind === 'building') g.byId.delete(e.id); return !(e.dead && e.kind === 'building'); }); T.pushed = pushed; T.soon = pushed ? soon : 0;
    // men whose ship burns or has sailed have nothing to push any more: they fight
    for (const u of foes) if (u.ship !== undefined && T.s[u.ship].state !== 'beach' && T.s[u.ship].state !== 'lit') { u.ship = undefined; u.order = null; }

    // ---- those who got away come back over the sand
    T.back = T.back.filter((r) => { if (g.time < r.t) return true; const q = BERTHS[r.i]; for (const u of [...put(g, 'swordsman', 1, q.x, q.y, many(g, 4), 4), ...put(g, 'archer', 1, q.x, q.y - 1, 2, 2)]) u.landed = 1; once('wade', 'Men from the ships that got away are wading ashore.', q, true); return false; });
    const fighters = foes.filter((u) => u.ship === undefined && u.watch === undefined && u.post_ === undefined || (u.watch !== undefined && T.awake[u.watch])); hunt(g, fighters.filter((u) => u.landed), K, 18); hunt(g, fighters.filter((u) => !u.landed && near(g, 0, u, 22).length)); guard(g, foes.filter((u) => u.watch !== undefined && !T.awake[u.watch]), 4);

    if (T.out >= LOST) return done('sea', 'defeat');
    // ---- the way back: the garrison of the town stands on the hill road, and riders come along the shore
    if (T.burnt >= WANT && !T.home) {
      T.home = g.time; say(g, 'The last mast has fallen into the sand.'); say(g, 'Horns from the town! Its garrison is on the hill road. Bring Emperor Rajaraja Chola back up to the hill.', true); ping(g, START);
      LINES.forEach((L, k) => { for (const [type, n] of Object.entries(L.men)) for (const u of station(put(g, type, 1, L.at.x, L.at.y, many(g, n), 7))) u.town = 1; }); for (const u of foes) if (u.post_ !== undefined) { u.post_ = undefined; u.town = 1; station([u]); }
    }
    if (T.home) {
      if (!T.riders && g.time > T.home + 22) { T.riders = 1; const w = at(shore(-70) - 8, -70); for (const u of put(g, 'horseman', 1, w.x, w.y, many(g, GARRISON.horseman), 4)) u.town = 2; say(g, 'Riders from the town are coming along the shore, behind your men.', true); ping(g, w); }
      const town = foes.filter((u) => u.town); hunt(g, town.filter((u) => u.town === 2 || near(g, 0, u, 13).length), K, 40); guard(g, town.filter((u) => u.town === 1 && !near(g, 0, u, 13).length), 6);
      if (far(K, START) < 7 && !foes.some((u) => far(u, K) < 9)) return done('burnt', 'victory');
    }
  },

  rings(g) { const T = g.task, out = []; if (T.home) return [{ ...START, r: 7 }]; T.s.forEach((S, i) => { if (S.state === 'beach' && S.out > 0) out.push({ x: BERTHS[i].x, y: BERTHS[i].y, r: 2.4, bad: true }); }); if (!T.first) { BEACHES.forEach((b) => out.push({ ...b.fire, r: SEES })); T.post.forEach((W, k) => { if (!W.lit && mine(g, 1).some((u) => u.post_ === k)) out.push({ ...POSTS[k], r: FAR, bad: !!W.seen }); }); } return out; },
  tasks(g) {
    const T = g.task, K = mine(g, 0, 'rajaraja')[0], lvl = g.difficulty, out = [{ text: `Burn ten warships on the beach: ${T.burnt}${T.lit > T.burnt ? `, ${T.lit - T.burnt} burning` : ''}`, bar: T.burnt / WANT }];
    if (!T.first) out.push({ text: `The crews get up at first light, in ${clock(Math.max(0, DAY[lvl] - g.time))}`, bad: DAY[lvl] - g.time < 60 }); else out.push({ text: `Ships in the water: ${T.out}, at ${LOST} the day is lost`, bar: T.out / LOST, bad: T.out >= LOST - 2 });
    if (T.pushed) out.push({ text: `Ships being pushed: ${T.pushed}, the first is afloat in ${clock(Math.max(0, T.soon))}`, bad: true });
    if (T.home) out.push({ text: 'Bring Emperor Rajaraja Chola back up to the hill', bad: true });
    out.push({ text: 'Leave the huts of the fishermen alone', bad: !!T.harm }, { text: `Protect Emperor Rajaraja Chola${K ? ` (${Math.round((K.hp / K.maxHp) * 100)}%)` : ''}`, bar: K ? K.hp / K.maxHp : 0 }); return out;
  },
  risks: (g) => { const K = mine(g, 0, 'rajaraja')[0]; return [...(K ? [alive('Emperor Rajaraja Chola', K)] : []), { text: `At sea ${g.task.out} of ${LOST}`, bad: g.task.out >= LOST - 2, more: true }]; },
  night: (g) => 0.12 + 0.5 * over(g, -99, DAY[g.difficulty] - 60, 150),

  ending(g) {
    if (g.over === 'victory') return ['No warship is left', 'The beach was full of smoke, and no warship was left. In the evening the fishermen went out as usual.'];
    if (g.task.end === 'huts') return ['The wrong boats', 'The fishermen had done nothing to the Cholas. Their boats lie on the right and the warships on the left: look closely before the torch is thrown.'];
    if (g.task.end === 'king') return ['Emperor Rajaraja Chola is wounded', 'Emperor Rajaraja Chola was wounded, and his guards carried him from the beach. Keep him behind the spearmen when the crews come back from the sea.'];
    if (g.task.end === 'few') return ['Too few are left', 'Too few of the Cholas were left to carry a torch. Do not fight the crews for longer than the fire needs.'];
    if (g.task.post.some((W) => W.lit)) return ['The watch fires burned', 'A watch fire on the hill woke every crew before the Cholas reached the sand, and too many ships were pushed into the water. Next time go through the dark between the fires, and strike at all three beaches together.'];
    { const out = [0, 0, 0]; g.task.s.forEach((S, i) => { if (S.state === 'out') out[BERTHS[i].k]++; }); const k = out.indexOf(Math.max(...out)); // where most of them got away
      return ['Too many reached the water', `Too many ships reached the water, and there they were stronger than the Cholas. Most of them left from ${BEACHES[k].name}. Next time send men to all three beaches: where nobody comes, the crews push out one ship after another.`]; }
  },
};
export { saktivarman } from './rajaraja_guest.js';
export { satyashraya } from './rajaraja_river.js';
