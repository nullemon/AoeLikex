// Shivaji Maharaj, The Crown: The Lake and the Seven, Umrani in April 1673 and the pass of Nesari in February 1674. Facts and sources: docs/campaigns.md, section 14; the ground: docs/places/umrani.md.
// Two battles on one land that has a closed strip between them. First: three waters in a dry stream; the enemy must drink, and so must your own horses, by turns. Then an army without its general: courage, and one voice.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, lead, station, leave, alive, over } from './kit.js';
import { far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough, march } from './shivaji_land.js';
import country from '../lands/umrani.js';

const M = country.marks, LINE = tiles(M.Line), CAMP = tiles(M.Camp), WATER = [['the west pool', tiles(M.West), 2.2], ['the lake', tiles(M.Tank), 3.6], ['the east pool', tiles(M.East), 2.2]].map(([name, at, r]) => ({ name, ...at, r }));
const ARMY = tiles(M.Army), PASS = tiles(M.Pass), NORTH = tiles(M.North), ENEMY = tiles(M.Enemy), THROUGH = [M.Enemy, [38, 43], M.Pass, [25, 31], M.Army, M.North], ROUND = [[24, 66], [9, 62], [0, 47], [2, 34], M.North]; // through the pass, and round the western end of the ridge
const FORCE = { easy: 0.66, standard: 0.76, hard: 0.94 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const EVENING = 330, DRINKS = { easy: 30, standard: 26, hard: 15 }; // seconds of sun; when so many of theirs have drunk, the sun fights for nobody any more
const FEW = { easy: 15, standard: 15, hard: 7 }; // with fewer men the lake is lost. At 7 the army that got no order at all sometimes held until evening with 8 to 13 left; whoever gives orders keeps 40 and more there
const DRY = 100 / 165, SIP = 13, LOW = 30, AT = 4; // how fast a horse gets thirsty and drinks; below LOW it grows weak; so near the bank it can drink
const RUSH = [[26, 1, 6], [62, 0, 7], [98, 2, 7], [134, -1, 8], [166, -1, 8], [200, 0, 6], [203, 2, 6], [240, -1, 10], [274, 1, 7], [277, -1, 7]]; // second, which water (-1: the one that is watched least), how many
const VOICE = 26, HEARD = 13, NEAR = 7.5, BAD = { easy: 18, standard: 16, hard: 12 }; // seconds of breath between two calls; how far they carry; how near Hambirrao gives heart; so many of theirs on the road to Panhala lose the day
const ADVANCE = [{ t: 6, n: 9 }, { t: 50, n: 12 }, { t: 96, n: 8, west: 6 }, { t: 150, n: 10, west: 6 }, { t: 206, n: 13, khan: 1, west: 5 }];
const EASE = { easy: 0.85, standard: 0.74, hard: 0.6 }, BREATH = { easy: 1.3, standard: 1.3, hard: 1.3 }; // at Nesari, by level: how many come through the pass, and how much more time lies between two bodies
const RESTED = { easy: 9, standard: 9, hard: 2 }; // riders who come back after a body is beaten back, if Hambirrao Mohite has called to the men
const TENTS = [[-4, 3], [1, 5], [5, 2], [6, -3], [2, -6], [-1, 0]];
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const bank = (w, u) => far(u, w) < w.r + AT, shore = (w, u) => { const d = far(u, w) || 1, k = (w.r + 1.6) / d; return { x: w.x + (u.x - w.x) * k, y: w.y + (u.y - w.y) * k }; }; // the nearest bank
const nearest = (u, list) => list.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null);
const mixed = (g, at, n) => [...put(g, 'bijapurhorse', 1, at.x, at.y, Math.ceil(n * 0.6), 4), ...put(g, 'spearman', 1, at.x + 1, at.y + 2, Math.floor(n * 0.25), 4), ...put(g, 'archer', 1, at.x - 1, at.y + 2, n - Math.ceil(n * 0.6) - Math.floor(n * 0.25), 4)];
const drink = (g, u, w) => { const p = shore(w, u); u.sent = { x: u.x, y: u.y, to: p }; g.cmdMove([u], p.x, p.y, false); }; // and back again when he has had enough

export const umrani = {
  places: { LINE, CAMP, WATER, ARMY, PASS, NORTH, ENEMY, WEST: tiles([0, 47]), bank }, // for the practice players
  names: ['Marathas', 'Bijapur'], flags: ['maratha', 'bijapur'], nobuild: true, notrain: true, weather: 'fair',
  village: { gift: 1, guard: 0.6, most: 85, foe: 'Bahlol Khan', grace: 420, tip: 'There are three waters: the lake and two pools. When the enemy comes, leave riders at each of them.', res: { food: 2200, wood: 600, stone: 100, iron: 100 }, raises: { town: ['villager'], stable: ['marathahorse'] } },
  land: country.with({ starts: [M.Line, M.Camp], keep: (x, y) => Math.hypot(x - M.Camp[0], y - M.Camp[1]) > 11 && WATER.every((w) => Math.hypot(x + O - w.x, y + O - w.y) > w.r + 5) }),
  story: '<b>Prataprao Gujar</b> was the first general of Shivaji Maharaj. For two nights he had ridden in secret, and now his horsemen stood all around <b>Bahlol Khan</b> at Umrani. Bahlol Khan was a hard fighter, and his Afghans would not run. But the Marathas held the water, and it was April. The sun would fight for them. By evening Bahlol Khan would send someone to talk. Think well about the answer. The Maharaj wrote sharp letters, and one day Prataprao might have to ride with what was decided.',
  hint: 'Gather, build and train soldiers first. Stand between the enemy and the water, and later keep the army together when its general is gone.',
  truth: '<b>What happened at Umrani and Nesari:</b> after a long, thirsty day Prataprao Gujar let Bahlol Khan go, and Bahlol Khan came back. Shivaji Maharaj wrote to his general in anger: win, or never show me your face again. In February 1674 Prataprao rushed at the enemy in a narrow pass with only six riders, and the seven died. A letter written at Shivaji Maharaj’s court a few weeks later says so. It names Anandrao as the man who rallied the army. Hambirrao became commander only in April; our battle brings him in earlier. Shivaji Maharaj mourned deeply, and Prataprao’s daughter later married his son Rajaram Maharaj. On 6 June 1674 Shivaji Maharaj was crowned at Raigad.',

  setup(g) {
    begin(g, { part: 1, sun: 0, drank: 0, n: 0 }); know(g, (x, y) => (x + y > 112 ? country.open(x, y) / 2 : 9));
    clear(g, (e) => far(e, LINE) < 9 || far(e, CAMP) < 11 || far(e, ARMY) < 8 || far(e, PASS) < 5 || far(e, ENEMY) < 7 || WATER.some((w) => far(e, w) < w.r + 4));
    for (const [x, y] of TENTS) calm(raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    put(g, 'prataprao', 0, LINE.x, LINE.y); put(g, 'anandrao', 0, LINE.x + 1, LINE.y - 1); put(g, 'marathahorse', 0, LINE.x - 1, LINE.y - 1, 38, 7);
    for (const u of mine(g, 0)) { u.wet = 70 + (u.id * 37) % 31; if (u.def.hero) { u.maxHp = Math.round(u.maxHp * 1.5); u.hp = u.maxHp; } }
    for (const u of station([...put(g, 'bahlolkhan', 1, CAMP.x, CAMP.y), ...put(g, 'bijapurhorse', 1, CAMP.x - 5, CAMP.y - 1, lot(g, 14), 4), ...put(g, 'spearman', 1, CAMP.x - 3, CAMP.y - 5, lot(g, 9), 5), ...put(g, 'matchlockman', 1, CAMP.x - 5, CAMP.y + 4, lot(g, 8), 4), ...put(g, 'elephant', 1, CAMP.x + 3, CAMP.y + 2, 2, 2)])) u.host = 1;
  },

  judge(g) {
    tough(g, 1.05); mend(g); const T = g.task, dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 80;
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    if (T.part === 1) this.lake(g, T, dt, once); else if (T.part === 2) this.evening(g, T, dt, once); else this.pass(g, T, dt, once);
  },

  // ---- the day at the water
  thirst(g, T, dt, sun = 1) {
    for (const u of soldiers(g, 0)) {
      const w = WATER.find((q) => bank(q, u)), fights = g.time - (u.lastHit || -99) < 3; u.wet = Math.max(0, Math.min(100, (u.wet ?? 100) + (w && !fights ? SIP : -DRY * sun) * dt));
      if (u.wet < LOW && u.hp > u.maxHp * 0.3) u.hp -= u.maxHp * 0.011 * dt * (u.def.hero ? 0.4 : 1); else if (w && !fights && u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.035 * dt);
      if (u.sent && u.wet > 95) { const b = u.sent; delete u.sent; if (far(u, b) > 2) g.cmdMove([u], b.x, b.y, true); }
    }
  },
  // Orders to whole troops are enough: whoever the player has posted at a water guards all of its shore, and between two rushes the thirsty go to drink by turns and come back (not on Hard: there the player sends them)
  turns(g, us, foes) {
    for (const u of us) if (u.sent && u.order && u.order.t === 'move' && u.sent.to && Math.hypot(u.order.x - u.sent.to.x, u.order.y - u.sent.to.y) > 1.5) delete u.sent; // the player has sent him elsewhere: he does not ride back any more
    for (const u of us) if (u.order && !u.order.auto && !u.sent && (u.order.t === 'move' || u.order.t === 'attack')) u.posted = 1; // nobody does it for a player who gives no orders at all
    if (g.difficulty === 'hard') return; const come = foes.filter((u) => u.goes !== undefined && !u.full && !u.host); let away = us.filter((u) => u.sent).length;
    for (const u of us) {
      if (u.order || u.sent || !u.posted || u.back) continue; const w = nearest(u, WATER), t = far(u, w) < w.r + 9 && nearest(u, come.filter((v) => far(v, w) < w.r + 8));
      if (t) { if (far(u, t) > u.def.range + 1) g.cmdAttack([u], t); continue; }
      if (u.wet < 50 && away < us.length * 0.4 && !come.some((v) => far(v, u) < 12)) { drink(g, u, w); away++; }
    }
  },
  lake(g, T, dt, once) {
    const P = hero(g, 'prataprao', 'Prataprao Gujar'), us = soldiers(g, 0), foes = soldiers(g, 1), limit = DRINKS[g.difficulty]; T.sun = Math.min(1, g.time / EVENING);
    if (!P) { T.end = 'prataprao'; g.over = 'defeat'; return; }
    if (!mine(g, 0, 'anandrao').length) once('anandrao', 'Anandrao is wounded and rides away.', true); for (const u of mine(g, 0, 'anandrao')) if (u.fled) leave(g, u);
    if (g.time > 3) once('m1', 'Morning. Bahlol Khan wakes, and the Marathas stand between him and the water.'); if (g.time > 15) once('m2', 'Their horses can smell it. Hold the line.');
    if (P.back) { if (P.hp > P.maxHp * 0.8) { P.back = 0; P.order = null; } else { const w = [...WATER].sort((a, b) => far(b, CAMP) - far(a, CAMP))[0], q = { x: w.x + (w.x - CAMP.x) / far(w, CAMP) * (w.r + 1.6), y: w.y + (w.y - CAMP.y) / far(w, CAMP) * (w.r + 1.6) }; P.scanT = 3; if (far(P, q) > 3) go(g, [P], q); else still(P); } }
    this.turns(g, us, foes); this.thirst(g, T, dt); if (us.filter((u) => u.wet < LOW + 12).length > 4) once('own', 'Our own horses are thirsty too. Let them drink by turns!', true);
    const next = RUSH[T.n]; if (next && g.time > next[0]) {
      T.n++; const watch = (w) => us.filter((u) => far(u, w) < 13).length, k = next[1] >= 0 ? next[1] : [0, 1, 2].reduce((a, b) => (watch(WATER[b]) < watch(WATER[a]) ? b : a)), w = WATER[k], from = { x: CAMP.x + (k === 2 ? 1 : k ? -6 : -2), y: CAMP.y + (k === 2 ? -9 : k ? -3 : 8) };
      ping(g, w); say(g, `They are riding for ${w.name}!`, true); for (const u of mixed(g, from, lot(g, next[2]))) { u.goes = k; u.hp = Math.round(u.maxHp * (1 - 0.08 - 0.5 * T.sun)); }
    }
    const near_ = us.filter((u) => far(u, CAMP) < 13).length; T.in = near_ > 5 ? (T.in || 0) + dt : 0; // in his camp he is the stronger one: his whole army lies behind these tents
    if (T.in > 2) once('tents', 'His whole army is in the saddle behind the tents. Back to the water!', true);
    if (T.in > 9 && g.time > (T.more || 0) && foes.length < 90) { T.more = g.time + 14; for (const u of station([...put(g, 'bijapurhorse', 1, CAMP.x + 5, CAMP.y - 2, lot(g, 12), 4), ...put(g, 'spearman', 1, CAMP.x + 5, CAMP.y + 3, lot(g, 8), 4)])) u.host = 1; }
    for (const u of foes) {
      if (u.host) { this.keeps(g, u, us, 9); continue; }
      const w = WATER[u.goes ?? 1]; if (u.full) { if (far(u, CAMP) < 8) leave(g, u); else go(g, [u], CAMP); continue; }
      if (far(u, w) < w.r + 2.6) { u.sips = (u.sips || 0) + dt; if (u.sips >= 4) { u.full = 1; T.drank++; u.order = null; if (T.drank === 1 || T.drank === Math.ceil(limit / 2)) { ping(g, w); say(g, T.drank === 1 ? 'Some of them have reached the water!' : 'Half of them have drunk. Drive them from the water!', true); } } else still(u); continue; }
      const t = nearest(u, us.filter((v) => far(u, v) < u.def.range + 2.2 && !v.fled)); if (t && (u.id % 3 || far(t, u) < 1.6)) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], shore(w, u)); // most fight whoever bars the way, the others press on
    }
    if (T.drank >= limit) { T.end = 'water'; g.over = 'defeat'; return; } if (us.length < FEW[g.difficulty]) { T.end = 'few'; g.over = 'defeat'; return; }
    if (g.time > EVENING) {
      T.part = 2; T.since = g.time; for (const u of foes) if (!u.host) { u.goes = undefined; u.home = 1; u.order = null; }
      const [r] = put(g, 'bijapurhorse', 1, CAMP.x - 8, CAMP.y); Object.assign(r, { fled: true, envoy: 1 }); T.tent = { x: LINE.x + 3, y: LINE.y + 1 }; say(g, 'Evening. A rider asks to speak to Prataprao Gujar.'); ping(g, r);
    }
  },
  keeps(g, u, us, r) { // the main army stands at its tents, and beats off whoever comes too near
    const t = nearest(u, us.filter((v) => far(v, u) < Math.max(u.def.range, 2) + 3 && far(v, CAMP) < 15 || far(v, CAMP) < r));
    if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else if (far(u, u.post) > 2.5) go(g, [u], u.post); else still(u);
  },

  // ---- the rider, and what follows
  evening(g, T, dt, once) {
    const us = soldiers(g, 0), foes = soldiers(g, 1), r = mine(g, 1).find((u) => u.envoy), P = hero(g, 'prataprao', 'Prataprao Gujar'); this.thirst(g, T, dt, 0.2);
    if (!P) { T.end = 'prataprao'; g.over = 'defeat'; return; }
    for (const u of foes) { if (u.home) { if (far(u, CAMP) < 7) leave(g, u); else go(g, [u], CAMP); } else if (u.host && T.choice !== 'fight' && !T.goes) this.keeps(g, u, us, 7); }
    if (!T.choice) { if (r) { if (far(r, T.tent) > 2 && g.time < T.since + 60) go(g, [r], T.tent); else { if (!T.asks) { T.asks = g.time; say(g, 'He asks for his life and his army’s, and gives his word: never again against the Maharaj.'); } still(r); } } if (T.asks && g.time > T.asks + 90) this.act(g, 'truce'); return; }
    if (r) { if (far(r, CAMP) < 9) leave(g, r); else go(g, [r], CAMP); }
    if (T.choice === 'truce') { // he rides off to the east
      const out = tiles([128, 62]); T.goes = 1; for (const u of foes) if (u.host) { u.scanT = 3; if (far(u, out) < 7) leave(g, u); else go(g, [u], out); }
      if (g.time > T.chosen + 13) once('letter', 'A letter from the Maharaj to Prataprao Gujar: “Do not show me your face again until you have won.”', true); if (g.time > T.chosen + 24) this.nesari(g, T);
    } else { // sunset: he breaks through to the lake
      const w = WATER[1], K = mine(g, 1, 'bahlolkhan')[0], out = tiles([44, 84]);
      for (const u of foes) if (u.host && !u.home) {
        u.drunk = (u.drunk || 0) + (far(u, w) < w.r + 4 ? dt : 0); if (u.drunk > 14 || g.time > T.chosen + 95) { u.scanT = 3; if (far(u, out) < 6) { T.off = (T.off || 0) + 1; leave(g, u); } else go(g, [u], out); continue; }
        const t = nearest(u, us.filter((v) => far(u, v) < u.def.range + 3)); if (t && far(u, w) > w.r + 2) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], shore(w, u));
      }
      if (K && K.fled) { K.scanT = 3; if (far(K, out) < 6) leave(g, K); else go(g, [K], out); }
      if (us.length < 6) { T.end = 'few'; g.over = 'defeat'; return; }
      if (!foes.some((u) => u.host) || g.time > T.chosen + 125) { T.broke ??= g.time; once('broke', 'Bahlol Khan has cut his way out. The ground is ours.'); if (g.time > T.broke + 8) once('letter', 'A letter from the Maharaj to Prataprao Gujar: “Do not show me your face again until you have won.”', true); if (g.time > T.broke + 18) this.nesari(g, T); }
    }
  },

  // ---- ten months later
  nesari(g, T) {
    const left = soldiers(g, 0).filter((u) => !u.def.hero).length, slain = T.choice === 'fight' ? Math.max(0, T.host - (T.off || 0)) : 0; for (const u of g.active) if (u.kind === 'unit' && !u.dead) leave(g, u); g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
    T.part = 3; T.t0 = g.time; T.wave = 0; T.gone = 0; T.passed = 0; T.k = T.choice === 'truce' ? 1.08 : Math.max(0.72, 1 - slain * 0.012); // let go in peace he comes with all his strength; after the fight at sunset with less
    know(g, (x, y) => (x + y < 104 ? country.open(x, y) / 2 : 9)); 
    put(g, 'hambirrao', 0, ARMY.x, ARMY.y); put(g, 'anandrao', 0, ARMY.x + 2, ARMY.y - 2); put(g, 'marathahorse', 0, ARMY.x + 1, ARMY.y + 1, 16 + Math.min(22, left), 6); put(g, 'mavala', 0, ARMY.x - 3, ARMY.y + 4, g.difficulty === 'hard' ? 17 : 14, 5); put(g, 'archer', 0, ARMY.x + 4, ARMY.y - 5, 8, 4);
    for (const u of mine(g, 0)) { u.heart = 100; if (u.def.hero) { u.maxHp = Math.round(u.maxHp * 1.6); u.hp = u.maxHp; } }
    lead(g, 'prataprao', 'Prataprao Gujar', null).away = 1; const seven = [...put(g, 'prataprao', 0, ARMY.x + 6, ARMY.y + 3), ...put(g, 'marathahorse', 0, ARMY.x + 6, ARMY.y + 4, 6, 3)]; seven.forEach((u) => Object.assign(u, { fled: true, seven: 1 }));
    for (const u of station([...put(g, 'bijapurhorse', 1, ENEMY.x - 2, ENEMY.y - 3, 12, 4), ...put(g, 'spearman', 1, ENEMY.x, ENEMY.y + 1, 6, 6)])) u.van = 1;
    g.events.push({ type: 'tour', places: [ARMY, PASS, ENEMY, ARMY], stay: true }); say(g, `Nesari, in February. Bahlol Khan has come back. Ten months have passed: the village is not needed any more, only the army is here, with ${mine(g, 0, 'marathahorse').filter((u) => !u.seven).length} riders.`);
  },
  pass(g, T, dt, once) {
    const t = g.time - T.t0, H = hero(g, 'hambirrao', 'Hambirrao Mohite'), P = mine(g, 0, 'prataprao')[0], seven = mine(g, 0).filter((u) => u.seven); let us = soldiers(g, 0).filter((u) => !u.seven); const foes = soldiers(g, 1), van = foes.filter((u) => u.van);
    if (!H) { T.end = 'hambirrao'; g.over = 'defeat'; return; }
    if (t > 7) once('ride', 'Prataprao Gujar is riding out. Only six men are with him!', true);
    if (!T.down) { // nobody can call him back
      if (t > 5) for (const u of seven) { const e = nearest(u, van); if (e && far(u, e) < 5) { if (u !== P) u.fled = false; if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], e); T.met ??= g.time; } else this.ride(g, u); }
      for (const u of van) { const e = nearest(u, seven.filter((v) => !v.fled)); if (e && far(u, e) < 9) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], e); } else still(u); }
      if (T.met && (g.time > T.met + 16 || seven.length <= 1)) { for (const u of seven) leave(g, u); T.down = g.time; ping(g, ENEMY); say(g, 'All seven are wounded and carried away. The army is losing courage.', true); for (const u of us) if (u !== H) u.heart = 22 + (u.id * 53) % 40; }
      return;
    }
    const d = g.time - T.down; if (d > 5) once('voice', 'The men need a voice. Bring Hambirrao Mohite to them.');
    // courage: it goes where the enemy is and Hambirrao is not
    const all = mine(g, 0).filter((u) => u !== H && u.heart !== undefined); T.mean = 0;
    for (const u of all) {
      const close = far(u, H) < NEAR, foe = foes.some((v) => far(u, v) < 8); if (u.runs) {
        if (far(u, H) < 5.5) { u.runs = 0; u.fled = false; u.heart = 50; u.order = null; continue; }
        if (far(u, NORTH) < 4) { leave(g, u); T.gone++; continue; } go(g, [u], NORTH); continue;
      }
      u.heart = Math.max(0, Math.min(100, u.heart + (close ? 3.2 : (foe ? -1.7 : -0.45) * (g.difficulty === 'standard' ? 2.2 : 1)) * dt)); T.mean += u.heart;
      if (u.heart <= 0 && u.def.hero) u.heart = 20; else if (u.heart <= 0) { u.runs = 1; u.fled = true; u.order = null; if (!T.told.run) once('run', 'Our men are running! Bring Hambirrao Mohite to them before they are over the hill.', true); }
    }
    us = soldiers(g, 0); T.mean /= Math.max(1, us.length - 1); T.runs = all.filter((u) => u.runs && !u.dead).length;
    // Bahlol Khan's advance
    const w = ADVANCE[T.wave]; if (w && d > w.t * BREATH[g.difficulty] + 6) {
      T.wave++; if (T.wave === 1) for (const u of van) { u.van = 0; u.way = 1; }
      const k = T.k * EASE[g.difficulty], n = Math.round(lot(g, w.n) * k), one = put(g, 'bijapurhorse', 1, ENEMY.x, ENEMY.y + 4, Math.ceil(n * 0.5), 5).concat(put(g, 'spearman', 1, ENEMY.x + 2, ENEMY.y + 7, Math.ceil(n * 0.25), 5), put(g, 'archer', 1, ENEMY.x - 3, ENEMY.y + 6, Math.ceil(n * 0.25), 5)); for (const u of one) u.way = 1;
      if (w.west) { const at = tiles([24, 66]); for (const u of put(g, 'bijapurhorse', 1, at.x, at.y, Math.round(lot(g, w.west) * k), 4)) u.way = 2; ping(g, tiles([9, 62])); say(g, T.wave === 3 ? 'Riders are coming round the western hill!' : 'More riders round the western hill!', true); }
      if (w.khan) { for (const u of put(g, 'bahlolkhan', 1, ENEMY.x, ENEMY.y + 3)) u.way = 1; ping(g, ENEMY); say(g, 'Bahlol Khan himself is in the pass!', true); } else if (!w.west) { ping(g, ENEMY); say(g, T.wave === 1 ? 'Now they are coming through the pass.' : 'The next body is in the pass.', true); }
    }
    for (const u of foes) { if (!u.way || u.fled) continue; if (far(u, NORTH) < 4) { leave(g, u); T.passed++; if (T.passed === 1) once('road', 'Some of them are past us, on the road to Panhala!', true); continue; }
      const e = nearest(u, us.filter((v) => far(u, v) < u.def.range + 4.5)); if (e) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], e); } else { if (u.order && u.order.t === 'attack') u.order = null; march(g, [u], u.way === 2 ? ROUND : THROUGH, false); } }
    // a body beaten back gives heart
    const alive_ = foes.filter((u) => u.way).length; if (T.wave && alive_ <= 3 && T.calm !== T.wave && d > ADVANCE[T.wave - 1].t * BREATH[g.difficulty] + 16) { T.calm = T.wave; for (const u of us) if (u.heart !== undefined) u.heart = Math.min(100, u.heart + 18); if (T.wave < ADVANCE.length) say(g, 'They fall back. The men are breathing again.');
      const n = T.calls && T.wave < ADVANCE.length ? RESTED[g.difficulty] : 0; if (n) { for (const u of put(g, 'marathahorse', 0, ARMY.x, ARMY.y, n, 4)) { u.heart = 75; u.wet = 100; } once('rested', 'Riders who had fallen back tired have heard Hambirrao Mohite, and they come back to the line.'); ping(g, ARMY); } }
    const K = mine(g, 1, 'bahlolkhan')[0];
    const left = soldiers(g, 1).filter((u) => u.way).length; // counted anew: the body that has only just come is not yet among foes
    if (T.wave >= ADVANCE.length && d > ADVANCE.at(-1).t * BREATH[g.difficulty] + 36 && left <= 5 && (!K || K.fled)) { g.over = 'victory'; return; }
    if (us.length < 9) { T.end = 'broken'; g.over = 'defeat'; } else if (T.passed >= BAD[g.difficulty]) { T.end = 'road'; g.over = 'defeat'; }
  },
  ride(g, u) { const way = [M.Army, [25, 31], M.Pass, [38, 43], M.Enemy]; if (u.order && u.order.t === 'attack') return; u.leg ??= 1; while (u.leg < way.length - 1 && far(u, tiles(way[u.leg])) < 3.5) { u.leg++; u.order = null; } if (!u.order) { const p = tiles(way[u.leg]); g.cmdMove([u], p.x, p.y, false); } },

  acts(g) {
    const T = g.task; if (T.part === 1) { const n = soldiers(g, 0).filter((u) => u.wet < 60 && !u.sent).length; return n ? [{ key: 'drink', label: `Let the thirsty drink (${n})` }] : []; }
    if (T.part === 2) return T.asks && !T.choice ? [{ key: 'truce', label: 'Let him go on his word' }, { key: 'fight', label: 'No. Let him fight' }] : [];
    return T.down && !(g.time < T.voice + VOICE) ? [{ key: 'voice', label: 'Let Hambirrao Mohite call out to them' }] : [];
  },
  act(g, key) {
    const T = g.task, us = soldiers(g, 0);
    if (key === 'drink' && T.part === 1) for (const u of us) { if (u.wet < 60 && !u.sent) drink(g, u, nearest(u, WATER)); }
    if ((key === 'truce' || key === 'fight') && T.part === 2 && T.asks && !T.choice) {
      T.choice = key; T.chosen = g.time; T.host = soldiers(g, 1).filter((u) => u.host).length;
      if (key === 'truce') say(g, 'Bahlol Khan gives his word, and his army marches away to the east.'); else { say(g, 'The sun goes down, and he comes with everybody he has!', true); for (const u of soldiers(g, 1)) if (u.host && u.type !== 'bahlolkhan') u.hp = Math.round(u.hp * 0.42); }
    }
    if (key === 'voice' && T.part === 3 && T.down && !(g.time < T.voice + VOICE)) {
      const H = mine(g, 0, 'hambirrao')[0]; if (!H) return; T.voice = g.time; ping(g, H); T.calls = (T.calls || 0) + 1;
      for (const u of mine(g, 0)) if (u.heart !== undefined && far(u, H) < (g.difficulty === 'hard' ? HEARD : HEARD + 5)) { u.heart = Math.min(100, u.heart + (g.difficulty === 'hard' ? 34 : 60)); if (u.runs) { u.runs = 0; u.fled = false; u.order = null; } }
    }
  },

  tasks(g) {
    const T = g.task, us = soldiers(g, 0), P = mine(g, 0, 'prataprao')[0], H = mine(g, 0, 'hambirrao')[0], man = (name, u) => ({ text: `${name}${health(u)}`, bar: u ? u.hp / u.maxHp : 0 });
    if (T.part === 1) return [{ text: `Hold until evening: ${clock(Math.max(0, EVENING - g.time))}`, bar: g.time / EVENING }, { text: `Enemies who drank: ${T.drank} of ${DRINKS[g.difficulty]}`, bar: T.drank / DRINKS[g.difficulty], bad: T.drank > DRINKS[g.difficulty] / 2 }, `Thirsty horses of yours: ${us.filter((u) => u.wet < LOW + 12).length} of ${us.length}`, man('Prataprao Gujar', P)];
    if (T.part === 2) return [!T.choice ? 'Decide on his truce' : T.choice === 'truce' ? 'Bahlol Khan marches away' : 'Hold the lake at sunset', man('Prataprao Gujar', P)];
    if (!T.down) return ['Prataprao Gujar rides out', man('Hambirrao Mohite', H)];
    return [`Bodies still to come: ${ADVANCE.length - T.wave}`, { text: 'Courage of the army', bar: (T.mean || 0) / 100, bad: T.mean < 35 }, ...(T.runs ? [{ text: `Men running away: ${T.runs}`, bad: true, bar: T.runs / us.length }] : []), ...(T.passed ? [`Enemies past our line: ${T.passed} of ${BAD[g.difficulty]}`] : []), ...(g.time < T.voice + VOICE ? [{ text: 'He draws breath', bar: (g.time - T.voice) / VOICE }] : []), man('Hambirrao Mohite', H)];
  },
  risks: (g) => { const T = g.task; return T.part < 3 ? [alive('Prataprao Gujar', mine(g, 0, 'prataprao')[0])] : [alive('Hambirrao Mohite', mine(g, 0, 'hambirrao')[0]), T.gone > 0 && { text: `Men gone ${T.gone}`, bad: true, more: true }]; },
  rings(g) { const T = g.task; if (T.part === 1) return WATER.map((w, k) => ({ x: w.x, y: w.y, r: w.r + AT, name: w.name.replace(/^the ./, (s) => s[4].toUpperCase()), bad: soldiers(g, 1).some((u) => u.goes === k && !u.full) })); const H = mine(g, 0, 'hambirrao')[0]; return T.part === 3 && T.down && H ? [{ x: H.x, y: H.y, r: NEAR }] : []; },
  night: (g) => { const T = g.task; return T.part === 1 ? over(g, EVENING - 50, 1e9, 160) * 0.5 : T.part === 2 ? Math.min(0.6, 0.16 + (g.time - T.since) / 240) : 0; },

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['Bahlol Khan turns back', 'The army stood, and Bahlol Khan turned back. The road to Panhala stayed shut to him.'];
    return { prataprao: ['Prataprao Gujar is wounded and carried away', 'Nobody held the line at the water any more, and Bahlol Khan’s horses drank.'], water: ['They have reached the water', 'Bahlol Khan’s horses had drunk. Now the sun fought for nobody, and his army was the stronger one.'], few: ['Too few', 'There were too few riders left to stand between an army and its water.'] }[T.end] || ['The army breaks up', 'Without its general the army had broken up. The road to Panhala lay open to Bahlol Khan.'];
  },
};
