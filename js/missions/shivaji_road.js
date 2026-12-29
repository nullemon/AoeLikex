// Shivaji Maharaj, The Crown: the Road from Surat, 17 October 1670. A slow train and a quick enemy. Facts and sources: docs/campaigns.md, section 6; the ground: docs/places/dindori.md.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, leave, alive } from './kit.js';
import { far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough, quarter } from './shivaji_land.js';
import plain from '../lands/dindori.js';

// The road, measured from the northern edge: along(s) is the place after s tiles, d tiles to the left of it.
const WAY = plain.road('train'), LEN = [0]; for (let k = 1; k < WAY.length; k++) LEN.push(LEN[k - 1] + Math.hypot(WAY[k][0] - WAY[k - 1][0], WAY[k][1] - WAY[k - 1][1]));
const along = (s, d = 0) => { let k = 1; while (k < WAY.length - 1 && LEN[k] < s) k++; const [a, b] = WAY[k - 1], [x, y] = WAY[k], l = LEN[k] - LEN[k - 1] || 1, t = (s - LEN[k - 1]) / l, ux = (x - a) / l, uy = (y - b) / l; return { x: O + a + (x - a) * t + uy * d, y: O + b + (y - b) * t - ux * d }; };
const reach = (mark) => { let best = 0, bd = 1e9; for (let s = 0; s < LEN[LEN.length - 1]; s++) { const p = along(s), d = Math.hypot(p.x - O - mark[0], p.y - O - mark[1]); if (d < bd) { bd = d; best = s; } } return best; };
const M = plain.marks, HILLS = reach(M.Pass) + 3, GUNS = tiles(M.Guns), EAST = tiles(M.East), NORTH = tiles(M.Northeast);
const LOADS = 30, NEED = 20, PART = 10, LONG = 11.5, PACE = 0.36, BESIDE = 4, CLOSE = 9; // loads in all, to be brought home, in each part; length of a part; how fast it walks; so many riders within so many tiles make it go
const WEARY = 0.68; // they have marched all night
const TURN = { easy: 0.5, standard: 0.4, hard: 0.38 }; // when so little of a band is left, it rides home
const LATER = { easy: 1.35, standard: 1.15, hard: 0.95 }, GRIP = { easy: 8, standard: 5, hard: 3 }; // how much later they come; so many seconds alone with a load, and it is theirs
const NARROW = 0.25; // the second half: in the pass only two loads go side by side, and slowly
const STAND = { mughalhorse: 15, mughalbow: 5, spearman: 5 }, COMING = 13, FRESH = 18; // whom Daud Khan still has at noon; after so many loads are through he comes; so many riders come back from the hills
const EVENING = 1200; // seconds: by then all of Daud Khan's men have come up
const NAME = ['The front of the train', 'The middle of the train', 'The end of the train'];
// Who comes, and when: at which part of the train, from where. The first is the young officer who does not wait.
const BANDS = [
  { t: 34, part: 0, from: EAST, men: { ikhlaskhan: 1, mughalhorse: 9 } }, { t: 88, part: 2, from: NORTH, men: { mughalhorse: 10 } }, { t: 134, part: 1, from: EAST, men: { mughalhorse: 7, mughalbow: 4 } },
  { t: 184, part: 2, from: NORTH, men: { mughalhorse: 8, spearman: 5 } }, { t: 226, part: 0, from: EAST, men: { mughalhorse: 11 } }, { t: 270, part: 1, from: EAST, men: { mughalhorse: 8, mughalbow: 5 } }, { t: 318, part: 2, from: NORTH, men: { mughalhorse: 12 } },
];
const NIGH = 12, AGAIN = 50, FORCE = { easy: 0.58, standard: 0.74, hard: 0.98 }; // after those, one band more every so many seconds
const middle = (T, k) => T.s[k] - LONG * 0.42, place = (T, u) => along(T.s[u.part] - Math.floor(u.slot / 2) * 2.1, u.slot % 2 ? 1 : -1);

export const dindori = {
  places: { along, HILLS, GUNS, middle, part: (T, k) => along(middle(T, k)) }, // for the practice players
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'fair',
  land: plain.with({ woods: 'deccan', starts: [M.North, M.East], keep: (x, y) => Math.hypot(x - M.Guns[0], y - M.Guns[1]) > 7 }),
  story: '<b>Shivaji Maharaj</b> was on his way home from Surat. For three days his men had plundered that rich port, and nearly half the town had burned. The people there did not forget it, and it was nothing to be proud of. But the treasure would pay for his forts. Now it moved slowly through open country. Behind him <b>Daud Khan</b> had marched all night to catch him. Daud Khan had good guns, but his men were tired and scattered. Keep him busy until the last load is in the hills.',
  hint: 'Keep your riders close to the pack train and leave the enemy’s gun camp alone.',
  truth: '<b>What happened near Dindori:</b> the Marathas got home. Their rear guard, under Prataprao Gujar and others, turned on the pursuers. Ikhlas Khan charged before his men were ready and was wounded. Muskets and guns saved the emperor’s men. At noon Daud Khan had fewer than 2,000 with him, against perhaps five times as many. So wrote Bhimsen, who was there. Next day Daud Khan led what was left to Nasik. Later Maratha books speak of 3,000 enemy dead, which nobody has proved. The treasure had been taken from traders and townspeople. The slow train with its thirty loads is our own picture.',

  village: { standard: { war: { tire: 1100 } }, guard: 0.6, keep: ['packload'], most: 100, foe: 'Daud Khan', raises: { town: ['villager'], barracks: ['mavala'], range: ['archer'], stable: ['marathahorse'] } },

  setup(g) {
    begin(g, { s: [LONG * 3 + 1, LONG * 2 + 0.5, LONG], moves: [0, 0, 0], n: 0, next: 0, safe: 0, lost: 0, said: 0 }); know(g, (x, y) => plain.open(x, y) / 2);
    clear(g, (e) => { for (let s = 0; s < HILLS + 6; s += 1.5) if (far(e, along(s)) < 2.8) return true; return far(e, GUNS) < 6; });
    for (let k = 0; k < LOADS; k++) { const part = Math.floor(k / PART), slot = k % PART, p = place(g.task, { part, slot }); for (const u of put(g, 'packload', 0, p.x, p.y)) Object.assign(u, { fled: true, part, slot, load: 1 }); }
    const h = along(g.task.s[0] + 4); put(g, 'shivajirides', 0, h.x, h.y); put(g, 'prataprao', 0, h.x + 2, h.y); put(g, 'marathahorse', 0, along(g.task.s[0] + 8).x, along(g.task.s[0] + 8).y, 48, 8);
    const free = (x, y, d) => { for (let s = 0; s < HILLS + 6; s += 1) { const p = along(s); if (Math.hypot(p.x - O - x, p.y - O - y) < d) return false; } return true; }, [vx, vy] = M.Vani.map(Math.round), [kx, ky] = M.Khed.map(Math.round), [dx, dy] = M.Dindori.map(Math.round); // no house stands on the road
    quarter(g, [[vx - 9, vy - 3, 3, 3], [vx - 1, vy + 5, 2, 2], [kx - 4, ky - 1, 2, 3], [dx - 9, dy - 3, 3, 2], [dx - 9, dy + 3, 3, 2], [dx - 2, dy + 5, 2, 2]].flatMap(([x, y, a, b]) => Array.from({ length: a * b }, (_, k) => [x + (k % a) * 2, y + Math.floor(k / a) * 2, 1, 1])).filter(([x, y]) => free(x + 1, y + 1, 5)), [[dx - 12, dy]].filter(([x, y]) => free(x + 1.5, y + 1.5, 5)));
  },

  judge(g) {
    tough(g, 1.05);
    const T = g.task, S = hero(g, 'shivajirides', 'Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time), loads = mine(g, 0, 'packload'); T.at = g.time; g.players[0].popCap = 60; mend(g);
    if (!S) { T.end = 'fallen'; g.over = 'defeat'; return; }
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    if (g.time > 3) once('dust', 'Dust in the north. Daud Khan Qureshi has not slept, and neither have we.');

    // ---- the train: every part goes on while riders are beside it and nobody attacks it
    for (let k = 0; k < 3; k++) {
      const part = loads.filter((u) => u.part === k && !u.led); if (!part.length) { T.moves[k] = -1; continue; }
      const c = along(middle(T, k)), beside = us.filter((u) => far(u, c) < CLOSE), foe = foes.some((v) => part.some((u) => far(u, v) < 4.5)), late = part.some((u) => far(u, place(T, u)) > 7);
      const room = k === 0 || T.moves[k - 1] < 0 || T.s[k - 1] - T.s[k] > LONG + 0.6, ok = beside.length >= BESIDE;
      if (ok && !foe && room && !late) T.s[k] += PACE * (T.s[k] > HILLS ? NARROW : 1) * dt;
      const was = T.moves[k]; T.moves[k] = !ok ? 0 : foe ? 2 : 1; T.alone ??= [0, 0, 0]; T.alone[k] = ok ? 0 : T.alone[k] + dt;
      if (T.moves[k] === 2 && was !== 2) ping(g, c);
      if (T.alone[k] > 7 && !(g.time < (T.hush || 0))) { T.hush = g.time + 40; ping(g, c); say(g, 'The train has stopped. It will not move without riders beside it.', true); }
      // water and fresh horses are with the train
      for (const u of beside) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (u.def.hero ? 0.008 : 0.02) * dt);
      // riders without an order keep beside the part they are with
      for (const u of beside) if (!u.order && !(k && far(u, along(middle(T, k - 1))) < far(u, c))) { const p = along(middle(T, k) + (u.id % 5) * 2 - 4, (u.id % 2 ? 1 : -1) * (3 + (u.id % 3))); if (far(u, p) > 3.4) g.cmdMove([u], p.x, p.y, true); }
    }
    for (const u of loads) {
      if (u.led) continue; const p = place(T, u);
      if (far(u, p) > 1.3) { if (!u.order || Math.hypot(u.order.x - p.x, u.order.y - p.y) > 1) g.cmdMove([u], p.x, p.y, false); }
      if (T.s[u.part] - Math.floor(u.slot / 2) * 2.1 >= HILLS && far(u, p) < 3) { leave(g, u); T.safe++; if (T.safe === 1) say(g, 'The first loads are in the hills. Keep going.'); if (T.safe === 3) { ping(g, along(HILLS)); say(g, 'The pass is narrow. Hold them off until the last load is through!'); } }
    }

    // ---- a load is led away by whoever stands alone with it, and it comes back when its thieves are beaten or driven off
    for (const u of loads) {
      const foe = foes.filter((v) => !v.gun && far(u, v) < 2.6), men = near(g, 0, u, 3.4).filter((v) => v !== u);
      if (!u.led) {
        u.grip = foe.length && !men.length ? (u.grip || 0) + dt : 0; if (u.grip < GRIP[g.difficulty] || foe.every((v) => v.leads)) continue;
        const v = foe.find((w) => !w.leads); v.leads = u.id; u.led = v.id; u.grip = 0; ping(g, u);
        if (!(g.time < (T.cry || 0))) { T.cry = g.time + 9; say(g, 'One load has been led away. Bring it back!', true, u); } continue;
      }
      const v = g.byId.get(u.led);
      if (!v || v.dead || v.fled || (men.length && !foe.length)) { u.led = 0; if (v) v.leads = 0; u.order = null; ping(g, u); once('back', 'The load is ours again. It goes back to the train.'); continue; }
      const to = far(u, GUNS) < far(u, NORTH) ? GUNS : NORTH; if (far(u, to) < 5) { leave(g, u); v.leads = 0; T.lost++; say(g, `A load is lost. ${T.lost} of ${LOADS} are gone.`, true); continue; }
      go(g, [u], to); if (far(v, u) > 1.6 && !(v.order && v.order.t === 'attack' && men.length)) g.cmdMove([v], u.x, u.y, false);
    }

    // ---- the enemy, one band after another
    if (!T.camp && g.time > 62) { T.camp = 1; ping(g, GUNS); for (const [x, y] of [[-4, -3], [0, -5], [4, -2]]) calm(raise(g, 'camp', 1, Math.round(GUNS.x) + x, Math.round(GUNS.y) + y)); for (const u of [...put(g, 'cannon', 1, GUNS.x, GUNS.y, 2, 2), ...put(g, 'matchlockman', 1, GUNS.x, GUNS.y + 2, 9, 5), ...put(g, 'guardsman', 1, GUNS.x, GUNS.y - 2, 6, 4), ...put(g, 'daudkhan', 1, GUNS.x + 1, GUNS.y - 1)]) { u.gun = 1; u.post = { x: u.x, y: u.y }; } say(g, 'Do not ride at the guns. They cannot follow us.'); }
    if (!T.back && T.safe >= PART) { T.back = 1; const p = along(HILLS + 4); ping(g, p); put(g, 'marathahorse', 0, p.x, p.y, FRESH, 5); say(g, 'The riders who brought the first loads home are coming back to help.'); }
    if (!T.stand && T.safe >= COMING && T.camp) { // noon: he comes himself, with everybody who has kept up with him
      T.stand = T.n + 100; T.since = g.time; T.quiet = g.time + 75; ping(g, GUNS); const list = [...mine(g, 1, 'daudkhan').filter((u) => !u.fled)]; for (const [type, n] of Object.entries(STAND)) list.push(...put(g, type, 1, GUNS.x - 4, GUNS.y + 5, Math.max(2, Math.round(n * FORCE[g.difficulty])), 6));
      for (const u of list) { u.gun = 0; u.order = null; u.aim = 2; u.home = GUNS; u.band = T.stand; if (!u.def.hero) u.hp = Math.round(u.maxHp * WEARY); } (T.sent ??= {})[T.stand] = list.length;
      say(g, 'Daud Khan is coming himself, with everyone who has kept up with him. Turn and meet him!', true);
    }
    const daud = mine(g, 1, 'daudkhan')[0]; if (daud && daud.fled) { once('daud', 'Daud Khan has been wounded. His men bring him back to the guns.'); if (far(daud, GUNS) < 4) leave(g, daud); else go(g, [daud], GUNS); }
    const band = BANDS[T.n] || { t: BANDS[BANDS.length - 1].t + (T.n - BANDS.length + 1) * AGAIN, part: [1, 2, 0, 2][T.n % 4], from: T.n % 2 ? EAST : NORTH, men: { mughalhorse: T.stand ? 7 : 9, mughalbow: T.stand ? 2 : 3 } };
    if (g.time > band.t * LATER[g.difficulty] && foes.length < 70 && !(g.time < T.quiet) && !loads.every((v) => far(v, along(HILLS)) < NIGH)) { // when the last loads are at the pass, whoever set out now would come too late
      T.n++; if (T.stand) T.quiet = g.time + 70; ping(g, band.from); for (const [type, n] of Object.entries(band.men)) for (const u of put(g, type, 1, band.from.x, band.from.y, type === 'ikhlaskhan' ? 1 : Math.max(2, Math.round(n * FORCE[g.difficulty])), 4)) { u.aim = band.part; u.home = band.from; u.band = T.n; u.hp = Math.round(u.maxHp * (u.def.hero ? 1 : WEARY)); }
      if (T.n === 1) say(g, 'Young Ikhlas Khan is charging without waiting for his friends!', true); else if (T.n === 2) say(g, 'Let Prataprao Gujar turn round and hold the rear.', true); else if (T.moves[band.part] >= 0) say(g, `Riders are coming! ${NAME[band.part]} is in danger.`, true, along(middle(T, band.part)));
    }
    const young = mine(g, 1, 'ikhlaskhan')[0]; if (young && young.fled) { once('young', 'Ikhlas Khan is wounded. His friends lead him away.'); if (far(young, EAST) < 5) leave(g, young); else go(g, [young], EAST); }
    const left = {}; for (const u of foes) if (u.band) (left[u.band] ??= []).push(u); (T.sent ??= {})[T.n] ??= left[T.n]?.length || 0;
    for (const [n, list] of Object.entries(left)) if (!list[0].back && !(+n === T.stand && T.since === g.time) && list.length <= T.sent[n] * TURN[g.difficulty]) { for (const u of list) { u.back = 1; u.order = null; if (u.leads) { const v = g.byId.get(u.leads); if (v) v.led = 0; u.leads = 0; } } once('tired', 'They are turning back. Their horses can do no more. Let them go!'); }
    for (const u of foes) {
      if (u.back) { u.scanT = 3; if (far(u, u.home) < 4) leave(g, u); else go(g, [u], u.home); continue; }
      if (u.gun) { if (!u.order && far(u, u.post) > 1.5) g.cmdMove([u], u.post.x, u.post.y, true); else if (u.order && u.order.t === 'attack' && far(u, u.post) > 5) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (u.leads) continue; if (u.order && u.order.t === 'attack') continue;
      let part = loads.filter((v) => v.part === u.aim && !v.led); if (!part.length) { part = loads.filter((v) => !v.led); } if (!part.length) { go(g, [u], u.home); continue; }
      const men = us.filter((v) => far(u, v) < 6), prey = part.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null), man = men.filter((v) => far(v, prey) < 6).sort((a, b) => far(u, a) - far(u, b))[0];
      if (man) g.cmdAttack([u], man); else if (far(u, prey) > 1.7 && (!u.order || Math.hypot(u.order.x - prey.x, u.order.y - prey.y) > 2)) g.cmdMove([u], prey.x, prey.y, false);
    }
    // nobody hunts them across the country by himself
    for (const u of us) if ((u.order?.auto || g.byId.get(u.order?.id)?.back) && far(u, loads.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null) || u) > 10) g.cmdStop([u]);

    if (T.lost > LOADS - NEED) { T.end = 'lost'; g.over = 'defeat'; } else if (!loads.length) g.over = T.safe >= NEED ? 'victory' : 'defeat'; else if (g.time > EVENING) { T.end = 'evening'; g.over = 'defeat'; }
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivajirides')[0], at = (k) => ['waits for riders', 'goes on', 'is attacked'][T.moves[k]], out = [{ text: T.safe < NEED ? `Loads in the hills: ${T.safe} of ${LOADS}, at least ${NEED} are needed` : `Loads in the hills: ${T.safe} of ${LOADS}. Bring the last ones home`, bar: T.safe / LOADS }]; if (!T.safe && g.time < 240) out.push('Riders who are sent to a part of the train then go along with it');
    for (let k = 0; k < 3; k++) if (T.moves[k] >= 0) out.push(`${NAME[k]} ${at(k)}`);
    if (T.stand) out.push(soldiers(g, 1).some((u) => u.band === T.stand && !u.back) ? 'Daud Khan Qureshi attacks in force' : 'Daud Khan Qureshi has turned back'); out.push(`Loads lost: ${T.lost}, at most ${LOADS - NEED}`); const led = mine(g, 0, 'packload').filter((u) => u.led).length; if (led) out.push(`Being led away now: ${led}`);
    out.push({ text: `Shivaji Maharaj${health(S)}`, bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => { const T = g.task; return [T.lost > 0 && { text: `Loads lost ${T.lost} of ${LOADS - NEED}`, bad: T.lost > 6 }, alive('Shivaji Maharaj', mine(g, 0, 'shivajirides')[0]), g.time > EVENING - 180 && { text: `Evening ${clock(Math.max(0, EVENING - g.time))}`, bad: true, more: true }]; },
  rings: (g) => { const T = g.task; return [0, 1, 2].filter((k) => T.moves[k] >= 0).map((k) => ({ ...along(middle(T, k)), r: CLOSE, bad: T.moves[k] === 0, name: NAME[k] })).concat([{ ...along(HILLS), r: 3, name: 'Into the hills' }], T.camp ? [{ x: GUNS.x, y: GUNS.y, r: 9.5, bad: true, name: 'Enemy guns' }] : []); },
  signs: (g) => mine(g, 0, 'packload').filter((u) => u.led).map((u) => ({ x: u.x, y: u.y, art: 'i_cart.png', edge: true, small: true })),

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['The road home', 'The last loads disappeared among the hills, and Daud Khan Qureshi was too tired to follow. The road home was open.'];
    return T.end === 'fallen' ? ['Shivaji Maharaj is wounded and carried away', 'His riders carried him away, and nobody thought of the loads any more.'] : T.end === 'evening' ? ['Night falls on the road', 'By evening the train had not reached the hills, and in the dark nobody could guard it. Next time: keep riders beside every part of the train, so that it never stands still.'] : ['The road is closed', 'The train was broken up and the road was closed. The forts had to wait for their money.'];
  },
};
