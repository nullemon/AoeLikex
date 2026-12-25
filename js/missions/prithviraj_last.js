// The last chapter of Prithviraj Chauhan: Second Tarain (1192). Facts and sources: docs/campaigns.md, "Prithviraj".
// What is new here: every man of yours has breath. Riding and fighting use it up, rest and food bring it back; whoever is out of breath is slow and strikes weakly.
import { UNITS } from '../data.js';
import { O, put, raise, mend, mine, clock, say, soldiers, health, hero, hunt, leave } from './kit.js';
import { many, far, slant, bump, off, begin, know, mapped, ping, near, go, spot, beacon } from './pratap_land.js';

const TENTS = [ // where they sleep, who comes out, and their words when they do
  { at: [89, -11], men: { spearman: 9 }, name: 'the spearmen' }, { at: [89, 11], men: { swordsman: 8 }, name: 'the swordsmen' },
  { at: [103, -21], men: { archer: 8 }, name: 'the archers' }, { at: [103, 21], men: { archer: 8 }, name: 'the archers' },
  { at: [97, -40], men: { rajput: 8 }, name: 'the left wing', wing: true }, { at: [97, 40], men: { rajput: 8 }, name: 'the right wing', wing: true },
  { at: [121, -3], men: { govindrai: 1, elephant: 2, warelephant: 1 }, name: 'Govind Rai with the elephants' },
];
const HEARTH = spot(...slant(105, 0)), CIRCLE = 13, BODIES = [[54, 0], [90, -57], [90, 57], [136, 6]]; // four bodies of mounted archers, from four sides
const TIMES = [ // the day. hit: the archers come on; rest: they ride off to change horses
  { t: 12, hit: true, say: 'Arrows out of the dark! Your camp is asleep. Ride from tent to tent and wake your men!' },
  { t: 98, say: 'It grows light. The riders draw off to change horses. Now there is a moment to eat.' },
  { t: 128, hit: true, say: 'They are back, from all sides. Stand close together round Prithviraj, and let your archers answer.' },
  { t: 212, say: 'They ride off again. Your men have not left their places, and that is how it must be.' },
  { t: 242, hit: true, say: 'Again the arrows. It is hot, and there is dust in every throat.' },
  { t: 322, say: 'All at once it is quiet. Rest and eat. This was not everything.' },
];
const CHARGE = 356, SECOND = 430, EVENING = 560, UNEASY = { easy: 11, standard: 8, hard: 6 };
const stream = (x, y) => { const d = x - y; return Math.abs(x + y - 71 - 2.2 * Math.sin(d * 0.13) - 1.2 * Math.sin(d * 0.31 + 1)); }; // the same dry bed as a year ago
const ROAD = [slant(141, -10), slant(122, 6), slant(106, 4), slant(88, 0), slant(71, -3), slant(48, 4), slant(30, -2), slant(3, 8)];

// How fresh a man is: 0 fresh, 1 out of breath, 2 worn out. His numbers follow (js/data.js); after loading they are put right within a second.
// Who stands close to the king closes his shield to his neighbour's: two points of armour more.
const worn = {}, state = (u) => (u.breath < 28 ? 2 : u.breath < 55 ? 1 : 0);
const numbers = (type, n, shut) => {
  if (!n && !shut) return UNITS[type]; const d = UNITS[type], words = [...(shut ? ['shields closed'] : []), ...(n ? [n > 1 ? 'worn out' : 'out of breath'] : [])];
  return (worn[type + n + shut] ||= { ...d, name: d.hero ? d.name : `${d.name}, ${words.join(', ')}`, speed: d.speed * [1, 0.82, 0.62][n], atk: d.atk * [1, 0.84, 0.62][n], cooldown: d.cooldown * [1, 1.12, 1.35][n], armor: (d.armor || 0) + (shut ? 2 : 0) });
};

export const tarain2 = {
  names: ['Chauhans', 'Ghurids'], flags: ['chauhan', 'ghurid'], weather: 'haze', nobuild: true, notrain: true,
  land: {
    woods: 'dry', starts: [slant(105, 0), slant(32, 0)], soil: [1.04, 1, 0.92], inland: true,
    grow: (x, y, rnd) => { const s = x + y, d = x - y, camp = Math.hypot((s - 104) / 30, d / 50); if (camp < 1 || off(x, y, ROAD) < 4 || stream(x, y) < 5 || Math.hypot((s - 34) / 16, d / 30) < 1) return null; const b = bump(x + 13, y, 5.5); return b > 0.76 && rnd() < 0.36 ? 'tree' : b < 0.1 && rnd() < 0.12 ? 'stone' : null; },
    earth: (x, y) => stream(x, y) <= 3.2 || off(x, y, ROAD) < 1.3 || bump(x, y + 30, 7) > 0.66 || TENTS.some((t) => Math.hypot(x - slant(...t.at)[0], y - slant(...t.at)[1]) < 3.4),
    keep: () => true, roads: [ROAD],
    sights: [['well', ...slant(110, 11).map((v) => Math.floor(v) + 0.5)], ['cart', 65.5, 57.5], ['cow2', 67.1, 58.6], ['cart', 62.5, 64.5], ['haystack', 60.5, 66.5], ['haystack', 47.5, 65.5], ['herostone', ...slant(80, -14).map((v) => Math.floor(v) + 0.5)], ['log1', 52.5, 57.5], ['herostone', ...slant(77, 17).map((v) => Math.floor(v) + 0.5)]],
  },
  story: 'Last year you broke him on this field, and he was carried away wounded. Now Muizz ad-Din, whom many books call Muhammad of Ghor, is back. You wrote to him that he might go home in peace. He answered politely that he must first ask his brother. So your camp went to sleep. Across the dry stream his fires are burning, row beside row. It is still dark. The first arrows are falling among the tents. His riders shoot and turn away, and shoot again. They want you to follow. Every horse that runs after them is a horse less at noon.',
  hint: 'Wake the camp. Do not chase the archers: a tired army is a beaten army. Close to Prithviraj, inside the ring, the shields are closed. Hold until evening, or wound Muizz ad-Din.',

  setup(g) {
    begin(g, { phase: -1, woke: TENTS.map(() => 0), itch: TENTS.map(() => 0), meal: 40, eaten: 0, all: 0, said: 0 });
    TENTS.forEach((t, k) => { const [x, y] = slant(...t.at), b = raise(g, 'camp', 0, O + Math.floor(x) - 1, O + Math.floor(y) - 1); b.tent = k; });
    const b = raise(g, 'camp', 0, Math.floor(HEARTH.x) - 1, Math.floor(HEARTH.y) - 1); b.fled = true;
    put(g, 'prithviraj', 0, HEARTH.x + 2, HEARTH.y + 2); put(g, 'rajput', 0, HEARTH.x + 3, HEARTH.y - 2, 4, 2); put(g, 'spearman', 0, HEARTH.x - 3, HEARTH.y - 3, 4, 2);
    for (const u of mine(g, 0)) { u.breath = 92; u.group = -1; } g.task.all = mine(g, 0).length + TENTS.reduce((s, t) => s + Object.values(t.men).reduce((a, n) => a + n, 0), 0);
    for (const [s, d] of [[34, -22], [30, -12], [38, -7], [32, 2], [38, 10], [31, 17], [36, 25]]) { const f = beacon(g, ...slant(s, d)); f.lit = true; }
    for (const [s, d] of [[27, -18], [25, -4], [26, 9], [28, 24]]) { const c = raise(g, 'camp', 1, O + Math.floor(slant(s, d)[0]), O + Math.floor(slant(s, d)[1])); c.fled = true; }
    know(g, () => 0); mapped(g);
  },
  night: (g) => Math.max(0, Math.min(1, (118 - g.time) / 75)) * 0.95 + Math.max(0, Math.min(0.35, (g.time - EVENING + 45) / 130)),
  lights: (g) => [{ x: HEARTH.x + 1, y: HEARTH.y + 1, r: 4.6 }, ...g.ents.filter((b) => b.type === 'beacon' && b.lit).map((b) => ({ x: b.x, y: b.y, r: 3 })), ...g.ents.filter((b) => b.tent !== undefined && !b.dead).map((b) => ({ x: b.x, y: b.y + 1, r: g.task.woke[b.tent] ? 3.4 : 1.7 }))],
  rings: (g) => { const P = mine(g, 0, 'prithviraj')[0]; return P && !g.task.broken ? [{ x: P.x, y: P.y, r: CIRCLE }] : []; },

  judge(g) {
    const T = g.task, P = hero(g, 'prithviraj', 'Prithviraj'), foes = soldiers(g, 1), own = soldiers(g, 0), dt = g.time - (T.now ?? g.time), M = mine(g, 1, 'muizz')[0]; T.now = g.time;

    // the camp wakes up: when the king rides by, when a tent is hit, or late, by itself
    TENTS.forEach((t, k) => {
      if (T.woke[k]) return; const b = g.ents.find((e) => e.tent === k && !e.dead), at = b || spot(...slant(...t.at)), called = P && far(P, at) < 5.5 && g.time > 12, hit = !b || b.hp < b.maxHp * 0.6;
      if (!called && !hit && g.time < 62 + k * 7) return;
      T.woke[k] = 1; const out = Object.entries(t.men).flatMap(([type, n]) => put(g, type, 0, at.x + (k === 6 ? -3 : 1), at.y + 2, n, type === 'elephant' ? 2 : 4));
      for (const u of out) { u.group = k; u.breath = called ? 90 : 72; if (!b) u.hp = Math.round(u.maxHp * 0.6); g.cmdMove([u], u.x, u.y, false); }
      if (T.woke.every((q) => q)) say(g, 'The whole camp is awake. Draw them together round Prithviraj: inside the ring they close their shields.'); else if (called && !T.told) { T.told = 1; say(g, `Your voice wakes ${t.name}. They come out with their belts still open. On to the next tent!`); } else if (!called) say(g, `The noise has woken ${t.name}, late and in disorder.`, true);
    });
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'It is the hour before dawn. The fires over there burn quietly.'); }
    if (T.said === 1 && g.time > 104) { T.said = 2; for (const b of g.ents) if (b.type === 'beacon') b.lit = false; say(g, 'Now you can see it: the fires across the stream were burning before empty tents. He left them there for you to look at.'); }

    // the archers come, shoot, give way, and draw off
    const p = TIMES[T.phase + 1], hit = T.phase >= 0 && !!TIMES[T.phase].hit && g.time < CHARGE - 20;
    if (p && g.time > p.t) {
      T.phase++; say(g, p.say, !!p.hit);
      if (p.hit) BODIES.forEach((at, k) => { const left = foes.filter((u) => u.body === k).length, want = many(g, 3.6 + T.phase * 0.2), to = spot(...slant(...at)); for (const u of want > left ? put(g, 'ghuridarcher', 1, to.x, to.y, want - left, 3) : []) u.body = k; if (T.phase < 1) ping(g, to); });
    }
    const wild = hit || g.time > CHARGE, melee = own.filter((u) => u.def.range < 2);
    if (!T.broken) for (const u of foes.filter((q) => q.body !== undefined)) {
      const home = spot(...slant(...BODIES[u.body]));
      if (!wild) { if (far(u, home) > 5) go(g, [u], home); else if (u.order && u.order.t === 'attack') u.order = null; continue; }
      if (u.away && g.time < u.away) continue;
      let c = null, cd = 1e9, t = null, td = 1e9; for (const m of melee) { const d = far(m, u); if (d < cd) { cd = d; c = m; } } for (const m of own) { const d = far(m, u); if (d < td) { td = d; t = m; } }
      if (c && cd < 3.1 && !(u.rest && g.time < u.rest)) { const L = Math.max(0.1, cd); g.cmdMove([u], u.x + ((u.x - c.x) / L) * 9, u.y + ((u.y - c.y) / L) * 9, false); u.away = g.time + 2.6; u.rest = g.time + 6; }
      else if (t && (!u.order || u.order.t === 'move')) g.cmdAttack([u], t);
      else if (!t) go(g, [u], HEARTH);
    }

    // the king holds them together. Near him nobody runs after the archers of his own accord; far from him the chiefs soon do
    for (const u of own) {
      const led = P && far(u, P) < CIRCLE, o = u.order, foe = o && o.t === 'attack' && g.byId.get(o.id);
      if (!o) { if (!u.back) u.stand = { x: u.x, y: u.y }; u.back = 0; if (led && u.def.range < 2 && !near(g, 1, u, 3).length) u.scanT = Math.max(u.scanT || 0, 1.1); }
      else if (led && u !== P && o.auto && foe && foe.type === 'ghuridarcher' && far(foe, u) > (u.def.range < 2 ? 2.6 : 7.5)) {
        const s = u.stand; u.scanT = 1.1; if (s && far(s, u) > 1.6 && far(s, u) < 9) { g.cmdMove([u], s.x, s.y, false); u.back = 1; } else { u.order = null; u.path = null; }
      } else if (!o.auto && !u.back) u.stand = null;
    }
    TENTS.forEach((t, k) => {
      if (k === 6 || k === 2 || k === 3 || !T.woke[k] || T.broken) return; const men = own.filter((u) => u.group === k); if (men.length < 2 || !P) return;
      const x = men.reduce((s, u) => s + u.x, 0) / men.length, y = men.reduce((s, u) => s + u.y, 0) / men.length, bow = foes.filter((u) => u.type === 'ghuridarcher').sort((a, b) => far(a, { x, y }) - far(b, { x, y }))[0];
      if (!wild || far(P, { x, y }) < CIRCLE || !bow || far(bow, { x, y }) > 17) { T.itch[k] = Math.max(0, T.itch[k] - dt); return; }
      T.itch[k] += dt * (t.wing ? 1 : 0.6);
      if (T.itch[k] > (UNEASY[g.difficulty] || 8)) { T.itch[k] = -9; g.cmdMove(men, bow.x, bow.y, true); if (g.time > (T.loud || 0)) { T.loud = g.time + 16; say(g, `${t.name[0].toUpperCase() + t.name.slice(1)} cannot bear the arrows any longer and ride out after them! Only Prithviraj can hold them.`, true); } }
    });

    // breath
    const most = Math.max(48, 100 - Math.max(0, g.time - T.meal - 45) * 0.24), eating = T.eat && g.time < T.eat;
    for (const u of own) {
      if (u.breath === undefined) u.breath = 90;
      const horse = u.def.cls === 'cav', busy = u.anim === 'walk' ? (horse ? 1.15 : 0.9) : u.anim === 'attack' || u.anim === 'guard' ? 0.25 : 0, rest = busy ? 0 : eating && far(u, HEARTH) < 13 ? 5 : far(u, HEARTH) < 13 ? 1.1 : 0.6;
      const b = u.breath - busy * (u === P ? 0.4 : !T.charge && P && far(u, P) > CIRCLE ? 1.8 : 1) * dt; u.breath = Math.max(0, b < most ? Math.min(most, b + rest * dt) : b - 0.1 * dt);
      const def = numbers(u.type, state(u), !!P && far(u, P) < CIRCLE && u.anim !== 'walk' && u.breath > 28); if (u.def !== def) u.def = def;
    }
    const mean = own.reduce((s, u) => s + u.breath, 0) / Math.max(1, own.length); T.mean = Math.round(mean) / 100;
    if (mean < 45 && !T.tired) { T.tired = 1; say(g, 'Your men are out of breath. Their arms are heavy. Let them stand still, and let them eat!', true); } if (mean > 62) T.tired = 0;

    // the afternoon: twelve thousand fresh riders
    const line = foes.filter((u) => u.fresh);
    if (!T.charge && g.time > CHARGE) {
      T.charge = g.time; const at = spot(...slant(33, 0)), [m] = put(g, 'muizz', 1, at.x, at.y); m.fresh = 1;
      for (const u of put(g, 'ghuridlancer', 1, at.x + 2, at.y + 2, many(g, 9), 6)) u.fresh = 1;
      BODIES.forEach((q, k) => { if (k === 3) return; const to = spot(...slant(...q)); for (const u of put(g, 'ghuridarcher', 1, to.x, to.y, Math.max(0, many(g, 2.4) - foes.filter((f) => f.body === k).length), 3)) u.body = k; });
      ping(g, at); say(g, 'The ground shakes. Muizz ad-Din has kept his best riders back all day, on fresh horses. Spears and elephants to the front!', true);
    }
    if (T.charge && !T.second && g.time > SECOND) {
      T.second = 1; for (const d of [-44, 44]) { const at = spot(...slant(66, d)); for (const u of put(g, 'ghuridlancer', 1, at.x, at.y, many(g, 3), 3)) u.fresh = 1; ping(g, at); }
      say(g, 'More of them, on both sides! This is the last he has.', true);
    }
    if (!T.broken) hunt(g, line, null, 7);
    T.most = Math.max(T.most || 0, line.length);
    const guarded = !T.second || line.length > T.most * 0.4;
    if (M && !M.fled && guarded && M.hp < M.maxHp * 0.5) { M.hp = M.maxHp * 0.5; if (!T.shield) { T.shield = 1; say(g, 'His guard closes around Muizz ad-Din. Thin out his riders first.'); } }
    if (T.shield === 1 && !guarded) { T.shield = 2; say(g, 'His guard is spent. Now go for Muizz ad-Din!'); }
    if (M && M.fled && !T.broken) { T.broken = g.time; say(g, 'Muizz ad-Din is wounded again, on the same field! His riders turn their horses to the north.'); for (const u of mine(g, 1)) { u.fled = true; } }
    if (!T.broken && g.time > EVENING) { T.broken = g.time; T.dusk = 1; say(g, 'The sun is down, and your line still stands. Muizz ad-Din has nobody fresh left. He gives the sign to turn back.'); for (const u of mine(g, 1)) u.fled = true; }
    if (T.broken) for (const u of mine(g, 1)) { const out = spot(...slant(8, 0)); if (far(u, out) < 9) leave(g, u); else go(g, [u], out); }

    mend(g); for (const u of mine(g, 0)) if (u.fled && u.def.hero) { if (!u.gone) { u.gone = g.time + 9; say(g, 'Govind Rai is badly hurt. His driver leads the elephant out of the fight.', true); g.cmdMove([u], HEARTH.x + 9, HEARTH.y + 9, false); } else if (g.time > u.gone) leave(g, u); }
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (T.woke.every((q) => q) && !T.broken && own.length < T.all * 0.15) { T.end = 'spent'; g.over = 'defeat'; }
    else if (T.broken && g.time > T.broken + 9) g.over = 'victory';
  },
  acts(g) {
    const T = g.task; return !T.broken && g.time > 90 && !(T.eat && g.time < T.eat + 60) && T.eaten < 3 && !near(g, 1, HEARTH, 15).length ? [{ key: 'eat', label: 'Let them eat now' }] : [];
  },
  act(g, key) {
    const T = g.task; if (key !== 'eat' || !tarain2.acts(g).length) return;
    T.eat = g.time + 15; T.meal = g.time + 15; T.eaten++; for (const u of soldiers(g, 0)) if (far(u, HEARTH) < 13) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (g.difficulty === 'hard' ? 0.35 : 0.45));
    say(g, 'Bread and water go round, and wounds are bound. Leave the men standing near the king’s tent for a moment, and their breath comes back.'); ping(g, HEARTH);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], M = mine(g, 1, 'muizz')[0], men = soldiers(g, 0).length, asleep = T.woke.filter((q) => !q).length;
    if (T.broken) return ['The Ghurids are leaving the field'];
    const out = [{ text: `Hold until evening: ${clock(Math.max(0, EVENING - g.time))}`, bar: Math.min(1, g.time / EVENING) }];
    if (asleep) out.push(`Wake the camp: ${asleep} ${asleep > 1 ? 'tents' : 'tent'} still asleep`);
    if (M) out.push({ text: 'Or wound Muizz ad-Din', bar: Math.max(0, (M.hp / M.maxHp - 0.25) / 0.75), bad: true });
    out.push({ text: `Breath of your army${T.eat && g.time < T.eat ? ': they are eating' : ''}`, bar: T.mean ?? 0.9, bad: (T.mean ?? 1) < 0.45 }, asleep ? `Your men: ${men}` : `Your men: ${men}. Lost below ${Math.ceil(T.all * 0.15)}`, `Keep Prithviraj alive${health(P)}`);
    return out;
  },

  truth: '<b>What happened in 1192:</b> this battle was lost. Muizz ad-Din let fires burn in an empty camp and attacked before sunrise. His mounted archers shot and gave way until Prithviraj’s army was worn out, and in the afternoon fresh armoured horsemen broke it. Govind Rai of Delhi was killed. Prithviraj was caught as he tried to get away, and was put to death, most writers say at Ajmer some time later, after a plot. He was about twenty-six. That he shot Muizz ad-Din with an arrow, blind and guided by a poet’s voice, is a legend; Muizz ad-Din lived until 1206. The numbers in the old books, 300,000 men and 120,000, are not to be believed. Many chiefs fought beside him, but he had been at war with the great kings around him, and few of them were his friends. Delhi was soon in the hands of the general Aibak, and the Delhi Sultanate grew from that.',
  ending(g) {
    if (g.over === 'victory') return g.task.dusk ? ['The line still stands', `Evening comes, and nobody has run. ${g.stats[0].lost} of yours lie on the plain, and the riders of Ghor go back the way they came.`] : ['He is wounded again', `A second time a lance has found him on the field of Tarain. ${g.stats[1].lost} of his riders stay behind, and ${g.stats[0].lost} of your men.`];
    return g.task.end === 'spent' ? ['The line is broken', 'They were not weaker than his riders. They were tired. By evening nobody stands beside the king any more.'] : ['Prithviraj has fallen', 'His horse stands alone beside the dry stream. The road to Delhi and Ajmer is open.'];
  },
};
