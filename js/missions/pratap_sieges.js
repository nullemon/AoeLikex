// Three chapters of Maharana Pratap: Chittor (1), Kumbhalgarh (5) and The Last Hunt (7). Facts and sources: docs/campaigns.md, section 5. The others are in pratap.js.
// In all of them people without arms (masons, families, drivers) are never a target, and oxen run off unharmed.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, inside, hold, retreat } from './kit.js';
import { force, many, far, spot, slant, NAMES, FLAGS, bump, off, hillside, begin, know, mapped, cheer, wounded, ping, near, go } from './pratap_land.js';

// Day and night follow one another: { n: which day, from 0, dark, t: seconds since this day or night began, left: seconds until it ends }
const sun = (g, DAY, NIGHT) => { const c = DAY + NIGHT, n = Math.floor(g.time / c), t = g.time - n * c; return t < DAY ? { n, dark: false, t, left: DAY - t } : { n, dark: true, t: t - DAY, left: c - t }; };
const dusk = (g, DAY, NIGHT) => { const s = sun(g, DAY, NIGHT); return s.dark ? Math.min(1, s.t / 6, s.left / 5) : 0; }; // how dark the sky is
// Siege guns shoot at the wall by day, each at the piece it has chosen until that falls. By night they are silent.
function batter(g, dark) {
  const guns = mine(g, 1, 'siegegun');
  for (const u of guns) {
    if (dark) { u.order = null; u.cooldown = 4; continue; }
    const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id);
    if (t && !t.dead && t.kind === 'building') continue;
    let best = null, bd = u.def.range;
    for (const w of g.ents) if (w.owner === 0 && !w.dead && w.kind === 'building' && w.built && (w.type === 'wall' || w.def.door)) { const d = g.dist(u, w) - (w.hp < w.maxHp ? 1.5 : 0); if (g.dist(u, w) < u.def.range && d < bd) { bd = d; best = w; } }
    if (best) g.cmdAttack([u], best); else g.cmdStop([u]);
  }
  return guns;
}

// ================================================================ Chittor, October 1567 to February 1568
const DAY = 72, NIGHT = 52, NIGHTS = 5, HILL = { x0: 17, y0: 17, x1: 40, y1: 40 }, HALL = spot(27, 27);
// The covered trenches: pieces of two tiles, the first far out, the last at the foot of the wall. mouth: where the storming parties gather
const LONG = 12, TRENCHES = [
  { name: 'eastern', type: 'trench_x', at: (k) => [41 + 2 * (LONG - 1 - k), 25], head: [42, 26], mouth: [62, 30], n: 4 },
  { name: 'southern', type: 'trench_y', at: (k) => [31, 41 + 2 * (LONG - 1 - k)], head: [32, 42], mouth: [27, 62], n: 0 },
];
const GUNS = [[50, 20], [50, 33], [23, 50]], DIG = { easy: 17, standard: 14, hard: 13 }; // seconds of daylight for one piece of trench
const slope = (x, y) => Math.max(8 - x, 8 - y, x - 68, y - 68, x + y - 118, Math.abs(x - y) - 46) + (bump(x, y, 7) - 0.5) * 5; // below 0: open ground
const steep = (x, y) => Math.max(x, y) < 42 && (x < 14.5 || y < 14.5); // behind the fort the hill falls off, and nobody climbs there
const ringOf = (f) => { const out = []; for (let x = f.x0; x <= f.x1; x++) out.push([x, f.y0], [x, f.y1]); for (let y = f.y0 + 1; y < f.y1; y++) out.push([f.x0, y], [f.x1, y]); return out; };

export const chittor = {
  names: NAMES, flags: FLAGS, weather: 'haze', nobuild: true,
  land: {
    woods: 'hills', starts: [[27, 27], [58, 58]], soil: [1.04, 0.98, 0.88],
    grow: (x, y, rnd) => (steep(x, y) ? (rnd() < 0.3 ? 'stone' : rnd() < 0.75 ? 'tree' : null) : hillside(slope(x, y), rnd, 0.12) || (Math.min(...TRENCHES.map((t) => Math.hypot(x - t.mouth[0], y - t.mouth[1]))) > 9 && x + y > 92 && bump(x + 30, y, 5) > 0.8 && rnd() < 0.4 ? 'tree' : null)),
    earth: (x, y) => (x > HILL.x0 && x < HILL.x1 && y > HILL.y0 && y < HILL.y1 && bump(x, y, 4) > 0.3) || (x + y > 70 && bump(x, y + 20, 6) > 0.56), keep: () => true, roads: [[[29, 41], [31, 47], [40, 54], [50, 60], [58, 66]]],
  },
  story: 'It is the winter of 1567. The emperor Akbar has come to Chittor with guns, miners and a very large army. Your prince, Pratap, is not here. His father the Rana has gone to the hills, so that Mewar will still have a king if the fort falls. The fort is left to two captains, Jaimal and Patta. By day the guns open the wall. By night you can close it again. Hold Chittor.',
  hint: 'Hold for five nights. By day stand in the gaps, by night let the masons close them.',

  setup(g) {
    begin(g, { trench: TRENCHES.map((t) => ({ ids: [], dig: 0, mined: -1, fuse: 0 })), wave: 0, phase: '', said: 0, glare: {} });
    clear(g, (e) => slope(e.x - O, e.y - O) < -1 && !steep(e.x - O, e.y - O) && e.x - O + (e.y - O) < 92);
    fort(g, { x0: O + HILL.x0, y0: O + HILL.y0, x1: O + HILL.x1, y1: O + HILL.y1, owner: 0, gates: [['s', 9]] });
    raise(g, 'town', 0, O + 25, O + 25); for (const [k, x, y] of [['house', 20, 20], ['house', 23, 20], ['house', 20, 24], ['storehouse', 32, 21], ['house', 36, 21], ['house', 21, 35], ['barracks', 32, 32], ['tower', 37, 37], ['tower', 37, 19], ['tower', 19, 37]]) raise(g, k, 0, O + x, O + y);
    put(g, 'jaimal', 0, O + 35, O + 28); put(g, 'patta', 0, O + 28, O + 35);
    put(g, 'swordsman', 0, O + 36, O + 26, 7, 2); put(g, 'swordsman', 0, O + 26, O + 36, 7, 4); put(g, 'archer', 0, O + 36, O + 31, 6, 2); put(g, 'archer', 0, O + 31, O + 36, 6, 3); put(g, 'matchlockman', 0, O + 34, O + 35, 5, 3);
    for (const u of put(g, 'villager', 0, O + 29, O + 30, 6, 3)) u.fled = true; // the masons: nobody aims at them
    for (const [x, y] of [[60, 19], [56, 56], [19, 60]]) raise(g, 'camp', 1, O + x, O + y);
    GUNS.forEach((p, k) => gun(g, k));
    TRENCHES.forEach((t, k) => { for (let n = 0; n < t.n; n++) dig(g, k); });
    know(g, (x, y) => (x + y < 104 ? slope(x, y) : 9)); mapped(g); for (const p of g.players) p.popCap = 60;
  },
  night: (g) => dusk(g, DAY, NIGHT),
  lights: (g) => (sun(g, DAY, NIGHT).dark ? g.ents.filter((e) => e.owner === 0 && !e.dead && ((e.type === 'villager' && e.anim === 'build') || e.type === 'town')).concat(g.ents.filter((e) => e.type === 'camp')).map((e) => ({ x: e.x, y: e.y, r: e.type === 'villager' ? 2.6 : 3.4 })) : []),

  judge(g) {
    const T = g.task, S = sun(g, DAY, NIGHT), dt = g.time - (T.now ?? g.time), J = hero(g, 'jaimal', 'Jaimal'), P = hero(g, 'patta', 'Patta'), foes = soldiers(g, 1), masons = mine(g, 0, 'villager'); T.now = g.time; g.players[0].popCap = 60;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Their guns are too far off to reach by day. When a piece of wall falls, stand in the gap. Your masons mend it at night.'); }

    // the trenches grow by day; whoever breaks the head of one by night wins time
    TRENCHES.forEach((def, k) => {
      const t = T.trench[k]; t.ids = t.ids.map((id) => (g.byId.get(id) && !g.byId.get(id).dead ? id : 0)); const has = t.ids.filter(Boolean).length;
      if (t.has !== undefined && has < t.has) { say(g, `You have broken a piece of the ${def.name} trench. They must dig it again.`); t.dig = 0; t.fuse = 0; } t.has = has;
      if (!S.dark && has < LONG) { t.dig += dt; if (t.dig > (DIG[g.difficulty] || 14)) { t.dig = 0; if (dig(g, k)) t.has++; if (t.has === LONG) t.mined = S.n, say(g, `The ${def.name} trench has reached the wall. Tomorrow they can blow it up.`, true); } }
      if (!S.dark && t.has === LONG && t.mined < S.n && S.t > (k ? 38 : 12) && !t.fuse) { t.fuse = g.time + 10; ping(g, spot(...def.head)); say(g, `Smoke at the head of the ${def.name} trench: a mine! Get your men away from the wall there!`, true); }
      if (t.fuse && g.time > t.fuse) { t.fuse = 0; t.mined = S.n; blast(g, spot(def.head[0] - (k ? 0 : 1.5), def.head[1] - (k ? 1.5 : 0))); say(g, 'The mine has torn the wall open. Into the gap!', true); }
    });

    const guns = batter(g, S.dark);
    if (T.phase !== (S.dark ? 'night' : 'day')) { // sunset and sunrise
      const first = !T.phase; T.phase = S.dark ? 'night' : 'day';
      if (S.dark) { say(g, S.n ? 'Night falls. The guns are silent. Let the masons work.' : 'Night falls, and the guns are silent. The masons go to the gaps with torches. Guard them, but keep your captains out of the light!'); T.glare = {}; }
      else if (!first) {
        const n = S.n; if (n < NIGHTS) { put(g, 'swordsman', 0, HALL.x + 3, HALL.y + 5, 4, 3); put(g, 'archer', 0, HALL.x + 5, HALL.y + 3, 2, 2); say(g, `Morning. ${NIGHTS - n} more ${NIGHTS - n > 1 ? 'nights' : 'night'} to hold. Six men of the fort have taken up arms.`); }
        for (const [u, type, name] of [[J, 'jaimal', 'Jaimal'], [P, 'patta', 'Patta']]) if (!u && !T.back?.[type]) { (T.back ||= {})[type] = 1; const [q] = put(g, type, 0, HALL.x + 4, HALL.y + 4); q.hp = q.maxHp * 0.6; T['hero:' + type].weak = false; say(g, `${name} has had his wounds bound and stands among his men again. A second time he will not rise.`); } // once each
        if (guns.length < GUNS.length) { const k = GUNS.findIndex((p) => !guns.some((u) => far(u, spot(...p)) < 5)); if (k >= 0) { gun(g, k); say(g, 'They have brought up another gun in the night.', true); } }
        go(g, masons, { x: HALL.x + 1, y: HALL.y + 4 });
      }
    }
    // the storming parties come twice a day and go back at sunset
    if (!S.dark && T.wave < S.n * 2 + (S.t > 46 ? 2 : S.t > 20 ? 1 : 0)) {
      T.wave++; const k = T.wave % 2, at = spot(...TRENCHES[k].mouth), n = (g.difficulty === 'hard' ? 4.4 : 3.8) + S.n * (g.difficulty === 'hard' ? 2.2 : 1.8) + (T.wave % 2 ? 0 : 1.5);
      for (const [type, share] of [['swordsman', 0.62], ['matchlockman', 0.24], [S.n > 2 ? 'savar' : 'rajput', 0.14 + 0.03 * S.n]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
      ping(g, at); say(g, `A storming party gathers at the ${TRENCHES[k].name} trench.`, true);
    }
    const storm = foes.filter((u) => u.storm);
    if (S.dark) for (const u of storm) { const at = spot(...TRENCHES[u.id % 2].mouth); if (far(u, at) < 7) leave(g, u); else if (!near(g, 0, u, 3).length) go(g, [u], at); } else hunt(g, storm);
    // whoever goes out by day meets the horsemen of the camp
    const bold = soldiers(g, 0).filter((u) => u.x > O + HILL.x1 + 8 || u.y > O + HILL.y1 + 8);
    if (!S.dark && bold.length > 3 && g.time > (T.ride || 0)) {
      T.ride = g.time + 40; const at = spot(...(bold[0].x > bold[0].y ? [63, 27] : [27, 63]));
      for (const [type, n] of [['mughalhorse', 7], ['savar', 4], ['mughalbow', 4]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n), 5)) u.storm = 1;
      ping(g, at); say(g, 'Horsemen ride out of the camp! By day the open ground is theirs. Back behind the wall!', true);
    }
    guard(g, foes.filter((u) => u.post && u.type !== 'siegegun'), 10);

    // the masons: by night every gap is begun again, and those without work go to the nearest
    if (S.dark) {
      for (const [x, y] of ringOf(HILL)) if (!g.map.occ[g.map.idx(O + x, O + y)] && g.canPlace(0, 'wall', O + x, O + y)) g.addBuilding('wall', 0, O + x, O + y, false);
      const open = g.ents.filter((e) => e.type === 'wall' && e.owner === 0 && !e.dead && !e.built), torn = g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead && e.built && e.hp < e.maxHp * 0.7);
      for (const u of masons) if (!u.order || u.order.t !== 'build') { const list = open.length ? open : torn, b = list.reduce((m, e) => (!m || far(e, u) < far(m, u) ? e : m), null); if (b && !(u.order && u.order.t === 'move')) g.cmdBuild([u], b); }
      cheer(g, 0.012);
      // the torches show whoever stands beside the gap to a marksman in the trench
      for (const u of [J, P]) if (u) {
        const lit = open.some((b) => far(b, u) < 5) && S.t > 8; T.glare[u.type] = lit ? (T.glare[u.type] || 0) + dt : 0;
        if (lit && !T.warned) { T.warned = 1; say(g, `The torches light up ${u.def.name}, and a marksman lies in the trench. Take the captains away from the gap!`, true); }
        if (T.glare[u.type] > 7) { T.glare[u.type] = 1; const from = TRENCHES.map((t) => spot(...t.head)).sort((a, b) => far(a, u) - far(b, u))[0]; g.shoot({ kind: 'building', id: 0, owner: 1, x: from.x + 3, y: from.y + 3 }, u, { projectile: 'ball', sound: 'matchlock', atk: 230 }); ping(g, u); say(g, `A shot out of the dark hits ${u.def.name}!`, true); }
      }
    }
    mend(g); wounded(g);
    const H = hold(g, 'heart', { secs: 1e6, spot: HALL, r: 7, grace: 15 }), hall = mine0(g, 'town');
    if (H.lost && !T.end) T.end = 'hall';
    if (!hall) T.end = 'hall';
    if (T.end === 'hall') g.over = 'defeat'; else if (!J && !P) { T.end = 'captains'; g.over = 'defeat'; } else if (S.n >= NIGHTS) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, S = sun(g, DAY, NIGHT), J = mine(g, 0, 'jaimal')[0], P = mine(g, 0, 'patta')[0], gaps = ringOf(HILL).filter(([x, y]) => { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); return !b || b.dead || !b.built; }).length;
    const out = [{ text: S.dark ? `Night ${S.n + 1} of ${NIGHTS}: mend the wall. Morning in ${clock(S.left)}` : `Day ${S.n + 1}: hold the gaps. Night in ${clock(S.left)}`, bar: g.time / ((DAY + NIGHT) * NIGHTS) }];
    out.push(gaps ? `Open in the wall: ${gaps} ${gaps > 1 ? 'pieces' : 'piece'}` : 'The wall is whole');
    TRENCHES.forEach((t, k) => out.push({ text: T.trench[k].has >= LONG ? `The ${t.name} trench is at the wall` : `The ${t.name} trench comes nearer`, bar: (T.trench[k].has || 0) / LONG, bad: true }));
    const up = [J && !J.fled && `Jaimal${health(J)}`, P && !P.fled && `Patta${health(P)}`].filter(Boolean).join(', '); out.push(up ? `Keep a captain alive: ${up}` : 'Both captains have fallen');
    return out;
  },

  truth: '<b>What happened at Chittor:</b> the fort held for four months, from October 1567 to February 1568. The miners opened the wall, and the defenders closed it again. On the evening of 22 February Jaimal was seeing to the repairs by torchlight when Akbar himself, by the account of his own court, shot him from a trench. Some say that he died at once, others that he was carried into the last fight next morning. The women of the fort chose death by fire. Patta died in the last sortie. Then about 30,000 people were killed, most of them not soldiers. Akbar later had statues of Jaimal and Patta set up at Agra; some call this an honour, others an insult. Where Prince Pratap was during the siege, we could not find out. Four years later he became Rana of a Mewar without Chittor.',
  ending(g) {
    if (g.over === 'victory') return ['Chittor holds', 'Five nights, and every morning the wall stood again. The great camp on the plain has eaten the country bare, and it begins to pack.'];
    return g.task.end === 'hall' ? ['The fort is lost', 'They are in the heart of the fort, and there is nobody left to drive them out.'] : ['Both captains have fallen', 'Nobody is left to say where the next gap must be closed. The wall falls silent.'];
  },
};
const mine0 = (g, type) => g.ents.find((e) => e.kind === 'building' && e.owner === 0 && e.type === type && !e.dead);
// the next piece of a trench, or the first one that is missing
function dig(g, k) {
  const def = TRENCHES[k], t = g.task.trench[k]; let n = t.ids.findIndex((id) => !id); if (n < 0) n = t.ids.length; if (n >= LONG) return false;
  const [x, y] = def.at(n); for (const e of g.ents) if (e.kind === 'node' && !e.dead && Math.abs(e.x - O - x - 1) < 1.2 && Math.abs(e.y - O - y - 1) < 1.2) g.kill(e);
  if (!g.canPlace(1, def.type, O + x, O + y, true)) return false;
  const b = g.addBuilding(def.type, 1, O + x, O + y, true); b.seen = true; t.ids[n] = b.id; g.stepAside([b]); return true;
}
function gun(g, k) {
  const [x, y] = GUNS[k], all = [...put(g, 'siegegun', 1, O + x, O + y), ...put(g, 'swordsman', 1, O + x + 2, O + y + 2, many(g, 3), 2), ...put(g, 'matchlockman', 1, O + x + 3, O + y - 1, 1)];
  station(all); all[0].dir = k === 2 ? 6 : 4;
}
function blast(g, at) {
  for (const w of g.ents) if (w.owner === 0 && !w.dead && w.kind === 'building' && (w.type === 'wall' || w.def.door) && g.dist({ kind: 'unit', x: at.x, y: at.y, def: { radius: 0 } }, w) < 2) g.kill(w);
  for (const u of soldiers(g, 0)) if (far(u, at) < 3.2) g.damage({ atk: 90, projectile: 'ball', cls: 'gun' }, 1, null, u);
  g.events.push({ type: 'collapse', x: at.x, y: at.y, owner: 0, size: 3 }, { type: 'land', x: at.x, y: at.y });
}

// ================================================================ Kumbhalgarh, October 1577 to April 1578
const LIGHT = 60, DARK = 46, KUMBHA = { x0: 38, y0: 15, x1: 57, y1: 34 }, REFUGE = [12, 60], NEED = 10;
const LOW = [[37, 26], [30, 29], [24, 38], [19, 48], REFUGE], HIGH = [[36, 25], [31, 19], [22, 17], [13, 26], [7, 40], [8, 52], REFUGE]; // two ways through the western forest
const WATCH = [[27, 33], [22, 17], [20, 46], [7, 40]], EYES = { easy: 7, standard: 9, hard: 10 }; // the pickets, in the order in which they are called to the wall; how many men must be seen on the ramparts
const field = (x, y) => { const s = x + y, d = x - y; return Math.max(x - 78, 14 - y - bump(x, y, 6) * 3, s - 124, 57 - x) + (bump(x, y, 7) - 0.5) * 4; }; // the slope in the east
const south = (x, y) => Math.max(34 - y, 36 - x, x - 70, y - 60 + bump(x, y, 6) * 4, x + y - 122);
const ridge = (x, y) => Math.min(field(x, y), south(x, y), Math.max(KUMBHA.x0 - 3 - x, x - KUMBHA.x1 - 3, KUMBHA.y0 - 2 - y, y - KUMBHA.y1 - 3), ...[LOW, HIGH].map((r) => Math.min(off(x, y, r) - 2.2, off(x - 2.4, y - 2.4, r) - 1.4)), ...WATCH.map(([a, b]) => Math.hypot(x - a, y - b) - 4.5), Math.hypot(x - REFUGE[0], y - REFUGE[1]) - 6);
const CANNONS = [[65, 24], [48, 43]], STORM = [[70, 34], [56, 48]];

export const kumbhalgarh = {
  names: NAMES, flags: FLAGS, weather: 'hot', nobuild: true,
  land: {
    woods: 'hills', starts: [[47, 25], [70, 34]],
    grow: (x, y, rnd) => hillside(ridge(x, y), rnd, 0.22), earth: (x, y) => (x > KUMBHA.x0 && x < KUMBHA.x1 && y > KUMBHA.y0 && y < KUMBHA.y1) || off(x, y, LOW) < 1 || off(x, y, HIGH) < 1 || (x + y > 84 && bump(x, y, 5) > 0.5),
    keep: () => true, roads: [LOW, HIGH, [[58, 26], [66, 34], [72, 42]]],
  },
  story: 'You were born behind these walls. Now Shahbaz Khan lies before them, and he does not go home when the season turns, as others did. The wall is good. The cistern is not. Every man you keep here drinks from it. Mewar can live without Kumbhalgarh; it cannot live without its Rana. Hold the wall long enough to be believed. Then take the forest path in the west by night, and take with you whom you can.',
  hint: 'Show yourself on the eastern and southern walls. Then slip out through the western gate by night.',

  setup(g) {
    begin(g, { water: 100, faith: 0.6, watch: WATCH.map(() => 0), wave: 0, phase: 'day', said: 0 });
    const f = KUMBHA; fort(g, { x0: O + f.x0, y0: O + f.y0, x1: O + f.x1, y1: O + f.y1, owner: 0, gates: [['w', 9]] });
    g.task.tank = raise(g, 'cistern', 0, O + 45, O + 22).id; for (const [k, x, y] of [['house', 41, 18], ['house', 45, 17], ['house', 50, 17], ['storehouse', 41, 29], ['house', 45, 29], ['stable', 49, 21], ['tower', 54, 31], ['tower', 54, 17]]) raise(g, k, 0, O + x, O + y);
    put(g, 'pratap', 0, O + 50, O + 27); put(g, 'swordsman', 0, O + 54, O + 24, 7, 2); put(g, 'archer', 0, O + 54, O + 28, 6, 2); put(g, 'swordsman', 0, O + 48, O + 31, 4, 4); put(g, 'bhil', 0, O + 43, O + 32, 6, 4); put(g, 'rajput', 0, O + 42, O + 25, 6, 2);
    CANNONS.forEach(([x, y], k) => { const all = [...put(g, 'siegegun', 1, O + x, O + y), ...put(g, 'swordsman', 1, O + x + 2, O + y + 2, many(g, 4), 2), ...put(g, 'matchlockman', 1, O + x + 3, O + y - 1, 2, 1)]; station(all); all[0].dir = k ? 6 : 4; });
    WATCH.forEach(([x, y], k) => { for (const u of station([...put(g, 'mughalhorse', 1, O + x, O + y, many(g, 5), 3), ...put(g, 'matchlockman', 1, O + x + 1, O + y + 1, many(g, 4), 2)])) u.eye = k; });
    raise(g, 'camp', 1, O + 71, O + 28); raise(g, 'camp', 1, O + 62, O + 50); know(g, ridge); mapped(g);
  },
  night: (g) => dusk(g, LIGHT, DARK),
  lights: (g) => (sun(g, LIGHT, DARK).dark ? [...g.ents.filter((e) => (e.lit || e.type === 'camp') && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 3.6 }))] : []),

  judge(g) {
    const T = g.task, S = sun(g, LIGHT, DARK), dt = g.time - (T.now ?? g.time), P = hero(g, 'pratap', 'Pratap'), us = soldiers(g, 0), foes = soldiers(g, 1), k = KUMBHA; T.now = g.time; g.players[0].popCap = 60;
    const within = (u) => u.x > O + k.x0 && u.x < O + k.x1 + 1 && u.y > O + k.y0 && u.y < O + k.y1 + 1, home = us.filter(within), away = us.filter((u) => !within(u)), known = !!T.known;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Keep men on the eastern and southern walls. As long as Shahbaz Khan believes that you will fight here, he calls his watchers out of the forest.'); }

    // the cistern
    T.water = Math.max(0, T.water - home.length * dt * 0.0076);
    const tank = g.byId.get(T.tank); if (tank) tank.dry = T.water < 18;
    if (T.said === 1 && T.water < 35) { T.said = 2; say(g, 'The cistern is almost empty. The fewer men stay, the longer it lasts.', true); }
    if (T.water <= 0) { if (T.said < 3) { T.said = 3; say(g, 'The water is gone. Whoever stays grows weaker. Go tonight!', true); } for (const u of home) if (u.hp > u.maxHp * 0.25) u.hp -= u.maxHp * 0.004 * dt; }
    else if (S.dark) for (const u of home) if (g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008 * dt); // rest and water

    // what the enemy believes
    const men = home.filter((u) => u.x > O + k.x1 - 7 || u.y > O + k.y1 - 7).length, want = EYES[g.difficulty] || 9, fires = T.fires && g.time < T.fires; T.men = men;
    if (T.fires && !fires && !T.out) { T.out = 1; for (const e of g.ents) if (e.lit) e.lit = false; say(g, 'The fires on the wall have burnt down.'); }
    if (!known) {
      const seen = away.filter((u) => u.x < O + k.x0 - 1 && (!S.dark || foes.some((f) => far(f, u) < 6))).length; // only those on the western side: the others are fighting
      T.faith += dt * ((men >= want || fires ? 1 / 70 : -(want - men) / want / 75) - (S.dark ? Math.min(0.05, seen * 0.012) : Math.min(0.03, seen * 0.006)));
      T.faith = Math.min(1, T.faith);
      if (T.faith < 0.3 && !T.doubt) { T.doubt = 1; say(g, 'They see few men on the wall, and they begin to wonder. Show yourselves!', true); } else if (T.faith > 0.5) T.doubt = 0;
      if (T.faith <= 0) { T.known = g.time; T.faith = 0; say(g, 'They know! “The Rana is leaving!” Horsemen ride for the forest. Every man for the western path!', true); }
    }
    // sunset and sunrise
    if (T.phase !== (S.dark ? 'night' : 'day')) {
      T.phase = S.dark ? 'night' : 'day'; const left = T.watch.filter((w) => !w).length;
      if (!S.dark && S.n && T.water > 0 && home.length) { put(g, 'bhil', 0, O + 42, O + 26, 4, 2); say(g, 'Four Bhils have climbed up to you in the night. They want to stay at your side.'); }
      if (S.dark) say(g, left === 4 ? 'Night. All the paths are still watched. It is better to wait.' : left === 3 ? 'Night. One of the four pickets has gone. It is still dangerous out there.' : left === 2 ? 'Night. One picket is left on each path. With luck and good men you could break through.' : left ? 'Night. The lower path through the forest is open now.' : 'Night. Nobody watches the forest any more.');
      else if (!known && left && T.faith > 0.45) { const n = T.watch.indexOf(0); T.watch[n] = 1; say(g, `Morning. Shahbaz Khan calls a picket out of the forest, to storm the wall with him. ${left - 1 ? `${left - 1} still ${left > 2 ? 'watch' : 'watches'}.` : 'The forest is free.'}`); ping(g, spot(...WATCH[n])); }
      else if (!known && left) say(g, 'Morning. He does not trust the quiet: his pickets stay in the forest.', true);
    }
    for (const u of foes) if (u.eye !== undefined && T.watch[u.eye]) { u.post = null; const to = spot(...CANNONS[u.eye % 2]); if (far(u, to) < 26) leave(g, u); else { u.fled = true; go(g, [u], spot(30, 26)); if (far(u, spot(30, 26)) < 8) leave(g, u); } }
    for (const u of mine(g, 1)) if (u.fled && u.eye !== undefined && (far(u, spot(30, 26)) < 9 || (u.gone = (u.gone || 0) + dt) > 14)) leave(g, u); // they have gone round the hill

    // guns and storming parties
    batter(g, S.dark); const late = g.time > 6 * (LIGHT + DARK);
    if ((!S.dark && T.wave < S.n + (S.t > 18 ? 1 : 0)) || (late && g.time > (T.next || 0)) || (known && !T.rush)) {
      T.wave = Math.max(T.wave + 1, S.n); T.next = g.time + 45; if (known) T.rush = 1;
      const at = spot(...STORM[T.wave % 2]), n = 5 + Math.min(7, S.n) * 2.3 + (late || known ? 8 : 0);
      for (const [type, share] of [['swordsman', 0.6], ['matchlockman', 0.2], ['savar', 0.2]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
      ping(g, at); say(g, late ? 'Shahbaz Khan sends everything he has against the wall.' : 'A storming party comes up the slope.', true);
    }
    if (known && !T.chase && away.length) { T.chase = 1; for (const u of put(g, 'mughalhorse', 1, O + 33, O + 24, many(g, 9), 3)) u.chase = 1; }
    if (known) for (const u of foes) if (u.eye !== undefined && !T.watch[u.eye]) { u.chase = 1; u.post = null; } // and the pickets join in
    const storm = foes.filter((u) => u.storm);
    if (S.dark && !late && !known) for (const u of storm) { const at = spot(...STORM[u.id % 2]); if (far(u, at) < 7) leave(g, u); else if (!near(g, 0, u, 3).length) go(g, [u], at); } else hunt(g, storm);
    hunt(g, foes.filter((u) => u.chase), P && !within(P) ? P : null, 40);
    guard(g, foes.filter((u) => u.post && u.type !== 'siegegun'), known ? 16 : 9);

    // those who come through
    if (P && !T.gone && far(P, spot(...REFUGE)) < 5) { T.gone = 1; say(g, 'Pratap is in the western hills. Mewar has its Rana. Bring the others after him!'); }
    const R = retreat(g, 'safe', { to: spot(...REFUGE), r: 4.5, need: NEED + 1, who: ['pratap'] }); T.through = R.safe;
    mend(g); wounded(g);
    if (!P && !R.done && !T.gone) { T.end = 'fallen'; g.over = 'defeat'; } else if (R.done) g.over = 'victory'; else if (R.lost) { T.end = T.gone ? 'alone' : 'few'; g.over = 'defeat'; }
  },
  acts(g) { const T = g.task, S = sun(g, LIGHT, DARK); return S.dark && !T.fires && !T.known ? [{ key: 'fires', label: 'Light fires on the wall' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'fires' || T.fires) return;
    T.fires = g.time + 75; for (const [x, y] of [[55, 21], [55, 27], [51, 32], [44, 32]]) { const b = raise(g, 'beacon', 0, O + x, O + y); if (b) { b.fled = true; b.lit = true; } }
    say(g, 'Fires burn along the wall, as if the whole garrison were awake. For a short while nobody will miss you there.');
  },

  tasks(g) {
    const T = g.task, S = sun(g, LIGHT, DARK), left = T.watch.filter((w) => !w).length, P = mine(g, 0, 'pratap')[0], others = Math.max(0, (T.through || 0) - (T.gone ? 1 : 0));
    return [
      { text: S.dark ? `Night: leave by the western gate. Morning in ${clock(S.left)}` : `Day: be seen on the walls. Night in ${clock(S.left)}`, bar: T.faith, bad: T.faith < 0.3 }, // the bar: what the enemy believes
      { text: `Water in the cistern: ${Math.ceil(T.water)}%`, bar: T.water / 100, bad: T.water < 30 },
      T.known ? 'They know that you are leaving' : `${T.faith < 0.3 ? 'They doubt that you will stay' : 'They believe that you will stay'}: ${T.men || 0} men on the wall, ${EYES[g.difficulty] || 9} needed`,
      `Pickets in the forest: ${left} of 4`,
      T.gone ? `Pratap is safe. Others: ${others} of ${NEED}` : `Bring Pratap${health(P)} and ${NEED} men to the western hills. Safe: ${others}`,
    ];
  },

  truth: '<b>What happened at Kumbhalgarh:</b> Shahbaz Khan laid siege to it in October 1577. The fort fell on 3 April 1578, after about six months. A shortage of water is given as one reason. Shahbaz Khan found the fort, but not Pratap: he had already got away. How, no source that we could read tells; the fires on the wall are our invention. Gogunda and Udaipur were taken too, and Shahbaz Khan came back to Mewar more than once in the following years. Pratap was driven from refuge to refuge. Later Mewar told that he lived on bread made of grass seed; that is legend. It is better attested that his minister Bhamashah, a Jain, gave him money at the worst time. Some years later, most say in 1583, Kumbhalgarh was Pratap’s again.',
  ending(g) {
    if (g.over === 'victory') return ['The nest is empty', 'When they break the gate, there is a dry cistern, a cold hearth, and nobody they came for.'];
    return { fallen: ['Pratap is struck down', 'His men carry him back behind the wall. Now there is no way out of the fort.'], alone: ['Pratap is alone', 'He has reached the hills, but too few came with him to begin again.'], few: ['Too few are left', 'The garrison is spent, and nobody is left to go with Pratap into the hills.'] }[g.task.end || 'fallen'];
  },
};

// ================================================================ The Last Hunt, 1584 to 1586
// Six clearings round the forest; the camp goes from one to the next. In between, in the middle, the paths meet.
const GLADES = [['western', 70, -40], ['north-western', 40, -26], ['northern', 36, 12], ['eastern', 62, 38], ['south-eastern', 98, 28], ['southern', 104, -14]].map(([name, s, d]) => ({ name, at: slant(s, d) }));
const MIDST = slant(70, 0), PATHS = GLADES.flatMap((a, k) => { const b = GLADES[(k + 1) % 6]; return [[a.at, [(a.at[0] + b.at[0]) / 2 + (k % 2 ? 1.5 : -1.5), (a.at[1] + b.at[1]) / 2 + 1], b.at], [a.at, [(a.at[0] + MIDST[0]) / 2 + 1, (a.at[1] + MIDST[1]) / 2 - 1.5], MIDST]]; });
const HOLDS = [{ name: 'Mohi', at: slant(26, 40), road: [slant(26, 40), slant(36, 12)] }, { name: 'Gogunda', at: slant(116, 40), road: [slant(116, 40), slant(98, 28)] }]; // the two posts
const FRUIT = [[-4.5, -1.5], [-3.5, -3.5], [-1.5, -4.5], [3.5, -4]], SMOKE = { easy: 120, standard: 100, hard: 88 }, PATIENCE = 560;
const wood = (x, y) => Math.min(...GLADES.map(({ at: [a, b] }) => Math.hypot(x - a, y - b) - 6.4 - (bump(x, y, 3) - 0.5) * 2), Math.hypot(x - MIDST[0], y - MIDST[1]) - 5, ...HOLDS.map((h) => Math.min(Math.hypot(x - h.at[0], y - h.at[1]) - 8, off(x, y, h.road) - 2.8)), ...PATHS.map((r) => Math.min(off(x, y, r) - 2, off(x - 2.2, y - 2.2, r) - 1.3)));
const COLUMN = [['rajput', 3], ['mughalhorse', 3], ['matchlockman', 2]], SWEEP = [2, 4, 5], OUT = spot(...HOLDS[0].at);

export const lasthunt = {
  names: NAMES, flags: FLAGS, weather: 'haze', nobuild: true,
  land: {
    woods: 'hills', starts: [GLADES[0].at, MIDST],
    grow: (x, y, rnd) => (GLADES.some(({ at: [a, b] }) => FRUIT.some(([i, j]) => Math.floor(a + i) + 0.5 === x && Math.floor(b + j) + 0.5 === y)) ? 'berry' : hillside(wood(x, y), rnd, 0.06)),
    earth: (x, y) => PATHS.some((r) => off(x, y, r) < 0.9) || GLADES.some(({ at: [a, b] }) => Math.hypot(x - a, y - b) < 2.6) || HOLDS.some((h) => Math.hypot(x - h.at[0], y - h.at[1]) < 5), keep: () => true, roads: [...PATHS, ...HOLDS.map((h) => h.road)],
  },
  story: 'Once more an army comes for you, and once more a Rajput leads it: Jagannath Kachhwaha of Amber. He has three columns and good guides. You have a camp in the forest, some families who trust you, and the art of not being there. Light your fires, gather your grain, and move before the smoke betrays you. If he goes home without you, nobody else will be sent. Then the plains of Mewar lie open.',
  hint: 'Gather food and raise men, and move the camp before its smoke is seen.',

  setup(g) {
    begin(g, { at: 0, smoke: 0, patience: 1, lost: 0, moves: 0, cols: SWEEP.map((n) => ({ to: n, wait: -40, n: 0 })), said: 0, posts: HOLDS.map(() => ({ n: 0 })) });
    g.players[1].age = 4; g.players[0].res.food = g.difficulty === 'easy' ? 280 : 200; know(g, wood); pitch(g);
    const at = spot(...GLADES[0].at); for (const u of put(g, 'villager', 0, at.x - 1, at.y - 3, 5, 5)) u.fled = true;
    put(g, 'pratap', 0, at.x + 3, at.y + 1); put(g, 'amarsingh', 0, at.x + 3, at.y + 3); put(g, 'mewarhorse', 0, at.x + 1, at.y + 4, 5, 3); put(g, 'bhil', 0, at.x - 3, at.y + 3, 6, 3);
    SWEEP.forEach((n, k) => { const p = spot(...GLADES[n].at); for (const [type, m] of [...(k === 1 ? [['jagannath', 1]] : []), ...COLUMN]) for (const u of put(g, type, 1, p.x, p.y, type === 'jagannath' ? 1 : many(g, m), 3)) { u.col = k; g.task.cols[k].n++; } });
    HOLDS.forEach((h, k) => {
      const [x, y] = h.at.map(Math.round); raise(g, 'tower', 1, O + x - 3, O + y - 3); raise(g, 'house', 1, O + x + 1, O + y - 4); raise(g, 'storehouse', 1, O + x - 4, O + y + 1);
      for (const u of station([...put(g, 'swordsman', 1, O + x + 1, O + y + 1, many(g, 5), 3), ...put(g, 'matchlockman', 1, O + x - 1, O + y, many(g, 4), 2), ...put(g, 'mughalhorse', 1, O + x + 2, O + y + 3, many(g, 3), 3)])) { u.hold = k; g.task.posts[k].n++; }
    });
    mapped(g);
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pratap', 'Pratap'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time), camp = g.byId.get(T.camp), folk = mine(g, 0, 'villager'), at = spot(...GLADES[T.at].at); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Your people gather food at the camp. Tap the camp to raise Bhil archers and riders. When its smoke is seen, a column comes: be gone by then.'); }
    for (const u of folk) { // families: nobody harms them, and they know their work
      u.fled = true;
      if (camp && !u.order) { const n = g.findNode(at.x, at.y, 'food', 9, u); if (n) g.cmdGather([u], n); }
    }

    // on the way, and set up again
    if (T.move) {
      const carts = mine(g, 0, 'supplycart'), slow = g.time > T.move + 75; for (const c of [...carts, ...folk]) if (!c.order && far(c, at) > 4) g.cmdMove([c], at.x + (c.id % 3) - 1, at.y + (c.id % 2), false);
      if (slow || carts.every((c) => far(c, at) < 4.5)) { for (const c of carts) leave(g, c); T.move = 0; pitch(g); say(g, 'The tents stand again, and the hearth is lit.'); }
    } else if (camp) {
      const was = T.smoke; T.smoke = Math.min(1, T.smoke + dt / (SMOKE[g.difficulty] || 100)); camp.smokes = T.home ? 0.3 : 0.25 + T.smoke * 0.75;
      if (was < 0.6 && T.smoke >= 0.6 && !T.home) say(g, 'The smoke of your hearths rises above the trees. Think of moving on.', true);
    }

    // the three columns: they search one clearing after another; when they see smoke, the nearest goes there
    if (!T.home) {
      const live = T.cols.map((c, k) => ({ c, k, men: foes.filter((u) => u.col === k) }));
      if (T.smoke >= 1 && camp && g.time > (T.call || 0)) { // as long as it smokes, one after another comes
        T.call = g.time + 30; const c = live.filter((q) => q.men.length && !q.c.seek).sort((a, b) => far(a.men[0], at) - far(b.men[0], at))[0];
        if (c) { T.after = c.k + 1; c.c.to = T.at; c.c.wait = 0; c.c.seek = 1; say(g, 'They have seen your smoke! A column is on its way to the camp.', true); ping(g, c.men[0]); }
      }
      for (const { c, k, men } of live) {
        if (!men.length) {
          if (c.n) { c.n = 0; c.back = g.time + 40; T.patience -= 0.05; if (T.after === k + 1) T.after = 0; say(g, 'One of his columns is beaten. He will send a stronger one.'); }
          else if (g.time > c.back) { T.fresh = (T.fresh || 0) + 1; const more = 1 + 0.15 * T.fresh; for (const [type, m] of COLUMN) for (const u of put(g, type, 1, OUT.x - 3, OUT.y + 2, many(g, m * more), 4)) { u.col = k; c.n++; } c.wait = c.seek = 0; ping(g, OUT); say(g, 'A fresh column comes down the road from Mohi.', true); }
          continue;
        }
        const to = spot(...GLADES[c.to].at), head = men.reduce((s, u) => s + (far(u, to) < 5.5 ? 1 : 0), 0) >= Math.max(1, men.length * 0.6);
        if (head) {
          c.wait += dt;
          if (c.seek && !(camp && c.to === T.at) && c.wait > 3) { c.seek = 0; T.after = 0; T.patience -= 0.13; T.cold = (T.cold || 0) + 1; say(g, ['Cold ashes. They have come too late.', 'Again an empty clearing. His men begin to grumble.', 'Only ashes again. His guides look at one another.'][Math.min(2, T.cold - 1)]); }
          if (c.wait > (c.seek ? 30 : 16)) { c.wait = 0; c.seek = 0; const next = (c.to + (g.rnd() < 0.5 ? 1 : 5)) % 6, other = (next === (c.to + 1) % 6 ? c.to + 5 : c.to + 1) % 6; c.to = live.some((q) => q.k !== k && q.c.to === next) || (next === T.at && T.smoke < 0.3) ? other : next; if (c.to === T.at && camp) { say(g, 'A column turns towards your clearing!', true); ping(g, men[0]); } }
        }
        for (const u of men) { if (u.order && u.order.t === 'attack') continue; if (far(u, to) > 5 && !u.order) g.cmdMove([u], to.x + (u.id % 5) - 2, to.y + (u.id % 4) - 1, true); }
        if (g.time > (c.ping || 0)) { c.ping = g.time + 14; ping(g, men[0]); } // the Bhils on the hilltops tell where they are
      }
      T.patience -= dt / PATIENCE;
      const J = mine(g, 1, 'jagannath')[0];
      if (J && J.fled && !T.beaten) { T.beaten = 1; T.patience -= 0.15; say(g, 'Jagannath is wounded and is led off the field.'); }
      if (T.patience <= 0) {
        T.home = g.time; T.patience = 0; T.after = 0; for (const u of foes) if (u.col !== undefined) u.fled = true;
        const to = spot(...GLADES[T.at].at); put(g, 'bhamashah', 0, to.x + 2, to.y + 2); put(g, 'mewarhorse', 0, to.x + 3, to.y + 3, 6, 3); put(g, 'swordsman', 0, to.x, to.y + 4, 6, 3); cheer(g, 1);
        say(g, 'Jagannath goes home without you! Bhamashah brings twelve men. Now take back Mohi and Gogunda.'); HOLDS.forEach((h) => ping(g, spot(...h.at)));
      }
    }
    if (T.home) for (const u of mine(g, 1)) if (u.col !== undefined) { if (far(u, OUT) < 14 || g.time > T.home + 25) leave(g, u); else go(g, [u], OUT); }

    // the camp is lost when they stand in it and nobody drives them out
    if (camp) {
      const in_ = near(g, 1, camp, 4.5).length, own = near(g, 0, camp, 7).length; T.fire = in_ && in_ > own ? (T.fire || 0) + dt : Math.max(0, (T.fire || 0) - dt);
      if (T.fire > 6) {
        T.lost++; T.fire = 0; strike(g, camp); T.camp = 0; T.after = 0; T.smoke = 0; const p = g.players[0].res; p.food = Math.floor(p.food / 2); g.events.push({ type: 'collapse', x: camp.x, y: camp.y, owner: 0, size: 3 });
        T.at = GLADES.map((q, n) => n).sort((a, b) => safest(g, b) - safest(g, a))[0]; T.move = g.time; const to = spot(...GLADES[T.at].at);
        for (const c of put(g, 'supplycart', 0, camp.x, camp.y + 3, 2, 2)) { c.fled = true; } for (const u of [...folk, ...mine(g, 0, 'supplycart')]) g.cmdMove([u], to.x, to.y, false);
        say(g, `The camp is lost, and half the grain with it. The families escape to the ${GLADES[T.at].name} clearing.`, true); ping(g, to);
      }
    }

    // the two posts
    T.posts.forEach((p, k) => {
      if (p.taken) return; const men = foes.filter((u) => u.hold === k), h = spot(...HOLDS[k].at); guard(g, men, 10);
      if (men.length > Math.max(1, p.n * 0.25)) return;
      p.taken = g.time; for (const u of men) { u.post = null; u.fled = true; u.away = g.time + 12; }
      for (const b of g.ents) if (b.kind === 'building' && b.owner === 1 && !b.dead && b.def.atk && far(b, h) < 12) g.kill(b);
      if (!T.home) T.patience -= 0.2; cheer(g, 0.5); say(g, `${HOLDS[k].name} is yours again.${men.length ? ' The last of the garrison lay down their arms and go home.' : ''}`);
    });
    for (const u of mine(g, 1)) if (u.away) { if (g.time > u.away) leave(g, u); else if (!u.order) g.cmdMove([u], O + MIDST[0], O + MIDST[1], false); }

    mend(g); wounded(g);
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.lost >= (g.difficulty === 'easy' ? 4 : 3)) { T.end = 'camp'; g.over = 'defeat'; } else if (T.home && T.posts.every((p) => p.taken)) g.over = 'victory';
  },
  acts(g) {
    const T = g.task; if (T.home || T.move || !g.byId.get(T.camp)) return [];
    return [5, 1].map((d) => (T.at + d) % 6).map((n) => ({ key: 'to' + n, label: `Move camp: ${GLADES[n].name}` }));
  },
  act(g, key) {
    const T = g.task, n = +key.slice(2), camp = g.byId.get(T.camp); if (!key.startsWith('to') || !camp || T.move || T.home || !GLADES[n]) return;
    strike(g, camp); T.camp = 0; T.at = n; T.move = g.time; T.smoke = 0; T.call = 0; T.moves++; T.fire = 0; const to = spot(...GLADES[n].at);
    for (const c of put(g, 'supplycart', 0, camp.x, camp.y + 1, 2, 2)) c.fled = true;
    for (const u of [...mine(g, 0, 'supplycart'), ...mine(g, 0, 'villager')]) g.cmdMove([u], to.x + (u.id % 3) - 1, to.y + (u.id % 2), false);
    say(g, `The tents are struck. The families go to the ${GLADES[n].name} clearing. Ride with them.`); ping(g, to);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pratap')[0], camp = g.byId.get(T.camp), foes = soldiers(g, 1).filter((u) => u.col !== undefined), here = spot(...GLADES[T.at].at), d = foes.reduce((m, u) => Math.min(m, far(u, here)), 99), out = [];
    if (T.home) out.push({ text: `Take back the posts: ${T.posts.map((p, k) => `${HOLDS[k].name} ${p.taken ? 'is yours' : 'holds'}`).join(', ')}`, bar: T.posts.filter((p) => p.taken).length / 2 });
    else {
      out.push(camp ? { text: T.after ? 'They have seen your smoke: move!' : `Smoke of the camp${d < 99 ? `. Nearest column: ${Math.round(d)} steps` : ''}`, bar: T.smoke, bad: true } : `On the way to the ${GLADES[T.at].name} clearing`);
      out.push({ text: 'Patience of Jagannath', bar: T.patience, bad: true });
      if (T.posts.some((p) => p.taken)) out.push(`Posts taken: ${T.posts.filter((p) => p.taken).length} of 2`);
    }
    if (T.lost) out.push(`Camps lost: ${T.lost} of ${g.difficulty === 'easy' ? 4 : 3}`);
    out.push(`Keep Pratap alive${health(P)}`);
    return out;
  },

  truth: '<b>What happened from 1584 to 1586:</b> Akbar sent Jagannath Kachhwaha of Amber against Mewar; most books say in 1584, some in 1585. He did not catch Pratap. Later writers of Mewar even speak of a victory, but we found no account from the time of how the search went. From 1585 Akbar lived in Lahore and looked to the north-west, and no other great army came in Pratap’s lifetime. He took back Udaipur, Gogunda, Mohi, Mandal and many smaller posts; one count is thirty-six, another eighty-six. He ruled from Chavand in the southern hills, and painters worked there, one of them called Nasiruddin. Chittor and Mandalgarh he never regained. He died on 19 January 1597, as is reported after an injury while hunting. His son Amar Singh fought on until 1615 and then made peace, on terms that spared the Ranas from standing at court. So in the end Mewar did yield, but not in Pratap’s time.',
  ending(g) {
    if (g.over === 'victory') return ['Mewar is yours', `He searched the whole forest and found ashes. ${g.task.moves ? `You moved your capital ${g.task.moves === 1 ? 'once' : `${g.task.moves} times`}. ` : ''}Now it can stay where it is.`];
    return g.task.end === 'camp' ? ['No fire is left', 'The families have lost too many camps. They scatter into the villages, and without them you cannot stay in the forest.'] : ['Pratap is struck down', 'His men bring him away under the trees. The long hunt is over.'];
  },
};
// the camp is set up in the clearing where the people are now
function pitch(g) { const [x, y] = GLADES[g.task.at].at.map(Math.round), b = raise(g, 'camp', 0, O + x - 1, O + y - 1); g.stepAside([b]); g.task.camp = b.id; g.task.smoke = 0; b.rally = null; g.players[0].popCap = 45; }
// the tents are taken down: no ruin stays, and what was being paid for is given back
function strike(g, b) { for (let n = b.queue.length - 1; n >= 0; n--) g.cmdCancel(b, n); g.stand(b, false); b.dead = true; }
const safest = (g, n) => soldiers(g, 1).reduce((m, u) => Math.min(m, far(u, spot(...GLADES[n].at))), 99);
