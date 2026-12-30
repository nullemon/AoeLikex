// The last chapter of Prithviraj Chauhan: Second Tarain (1192). Facts and sources: docs/campaigns.md, "Prithviraj".
// What is new here: every man of yours has breath. Riding and fighting use it up, rest and food bring it back; whoever is out of breath is slow and strikes weakly.
import { UNITS } from '../data.js';
import ground from '../lands/tarain.js';
import { O, put, raise, mend, mine, clock, say, soldiers, health, hero, hunt, leave, alive, atLeast, outside } from './kit.js';
import { many, far, slant, begin, know, mapped, ping, near, go, spot, beacon } from './pratap_land.js';

const TENTS = [ // where they sleep, who comes out, and their words when they do
  { at: [89, -11], men: { spearman: 14 }, name: 'the spearmen' }, { at: [89, 11], men: { swordsman: 10 }, name: 'the swordsmen' },
  { at: [103, -21], men: { archer: 8 }, name: 'the archers' }, { at: [103, 21], men: { archer: 8 }, name: 'the archers' },
  { at: [97, -40], men: { rajput: 8 }, name: 'the left wing', wing: true }, { at: [97, 40], men: { rajput: 8 }, name: 'the right wing', wing: true },
  { at: [121, -3], men: { govindrai: 1, elephant: 2, warelephant: 1 }, name: 'Govind Rai with the elephants' },
];
const HEARTH = spot(...slant(105, 0)), CIRCLE = 13, BODIES = [[54, 0], [90, -57], [90, 57], [136, 6]]; // four bodies of mounted archers, from four sides
const TIMES = [ // the day. hit: the archers come on; rest: they ride off to change horses
  { t: 12, hit: true, say: 'Arrows out of the dark! The camp is asleep. Ride from tent to tent and wake the men!' },
  { t: 98, say: 'It grows light. The riders draw off to change horses. Now there is a moment to eat.' },
  { t: 128, hit: true, say: 'They are back, from all sides. Stand close together round Prithviraj Chauhan, and let the archers answer.' },
  { t: 212, say: 'They ride off again. The men have not left their places, and that is how it must be.' },
  { t: 242, hit: true, say: 'Again the arrows. It is hot, and there is dust in every throat.' },
  { t: 322, say: 'All at once it is quiet. Rest and eat. This was not everything.' },
];
const CHARGE = 356, SECOND = 430, EVENING = 560, UNEASY = { easy: 11, standard: 8, hard: 7 };

// How fresh a man is: 0 fresh, 1 out of breath, 2 worn out. His numbers follow (js/data.js); after loading they are put right within a second.
// Who stands close to the king closes his shield to his neighbour's: two points of armour more.
const worn = {}, state = (u) => (u.breath < 28 ? 2 : u.breath < 55 ? 1 : 0);
const numbers = (type, n, shut) => {
  if (!n && !shut) return UNITS[type]; const d = UNITS[type], words = [...(shut ? ['shields closed'] : []), ...(n ? [n > 1 ? 'worn out' : 'out of breath'] : [])];
  return (worn[type + n + shut] ||= { ...d, name: d.hero ? d.name : `${d.name}, ${words.join(', ')}`, speed: d.speed * [1, 0.82, 0.62][n], atk: d.atk * [1, 0.84, 0.62][n], cooldown: d.cooldown * [1, 1.12, 1.35][n], armor: (d.armor || 0) + (shut ? 2 : 0) });
};

// An order of the battle itself, not of the player (own: see led in kit.js)
const bid = (g, us, x, y, attack) => { g.cmdMove(us, x, y, attack); for (const u of us) if (u.order) u.order.own = 1; };
// Has the player led the army in this battle? Two tents woken by the king, or one meal, or three orders. Without that nobody stands until the evening, and nobody gets to Muhammad of Ghor.
// What was ordered while the village was built does not count, nor the first way of a man who has just been trained.
const ledBy = (T) => (T.calls || 0) > 1 || T.eaten > 0 || (T.words || 0) > 2;

// The three meals. A meal takes 15 seconds, then it carries the men for 45 more, and after that their breath sinks slowly. The button is there only when a meal helps: no enemy near, and the men tired or hurt.
const cap = (s) => s[0].toUpperCase() + s.slice(1), MEALS = 3, mealsLeft = (T) => (T.eaten < MEALS ? `bread for ${MEALS - T.eaten === 1 ? 'one more meal' : `${MEALS - T.eaten} meals`}` : 'the bread is used up');
const hungry = (g, T) => (T.mean ?? 1) < 0.8 || soldiers(g, 0).filter((u) => u.hp < u.maxHp * 0.6).length > T.all * 0.2;
const breathing = (g, T) => { const s = Math.ceil((T.eat || 0) - g.time), m = Math.ceil(T.meal + 45 - g.time); return T.eat && s > 0 ? `they eat for ${s} seconds more` : T.eat && m > 0 ? `the meal helps for ${m} seconds more` : mealsLeft(T); };

export const tarain2 = {
  names: ['Chauhans', 'Ghurids'], flags: ['chauhan', 'ghurid'], weather: 'haze', nobuild: true, notrain: true,
  village: { standard: { war: { tire: 1100 } }, guard: 0.6, most: 85, foe: 'The army of Ghor', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: ground.with({ // the same plain as a year ago, a little south of it the camp
    woods: 'dry', starts: [slant(105, 0), slant(32, 0)], soil: [1.04, 1, 0.92],
    sights: [['well', ...slant(110, 11).map((v) => Math.floor(v) + 0.5)], ['cart', 65.5, 57.5], ['cow2', 67.1, 58.6], ['cart', 62.5, 64.5], ['haystack', 60.5, 66.5], ['haystack', 47.5, 65.5], ['herostone', ...slant(80, -14).map((v) => Math.floor(v) + 0.5)], ['log1', 52.5, 57.5], ['herostone', ...slant(77, 17).map((v) => Math.floor(v) + 0.5)]],
  }),
  story: 'The year before, Prithviraj Chauhan had beaten Muhammad of Ghor on this field, and Muhammad was carried away wounded. Now he was back. The king wrote to him that he might go home in peace. Muhammad answered politely that he must first ask his brother. So the king’s camp went to sleep. Across the dry stream the fires of Ghor were burning, row beside row. It was still dark. The first arrows were falling among the tents. The riders of Ghor shot and turned away, and shot again. They want to be followed. Every horse that runs after them is a horse less at noon.',
  hint: 'Gather, build and train soldiers first. Stay close to Prithviraj Chauhan and do not chase archers. Hold until evening, or wound Sultan Muhammad of Ghor.',

  setup(g) {
    begin(g, { phase: -1, woke: TENTS.map(() => 0), itch: TENTS.map(() => 0), meal: 40, eaten: 0, all: 0, said: 0 });
    TENTS.forEach((t, k) => { const [x, y] = slant(...t.at), b = raise(g, 'camp', 0, O + Math.floor(x) - 1, O + Math.floor(y) - 1); b.tent = k; });
    for (const [k, x, y] of [['house', 37, -3], ['house', 41, -4], ['house', 44, 0], ['house', 36, 2], ['storehouse', 42, 4]]) { const b = raise(g, k, 0, O + x, O + y); if (b) b.fled = true; } // the village of Taraori: nobody attacks it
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
    const T = g.task, P = hero(g, 'prithviraj', 'Prithviraj Chauhan'), foes = soldiers(g, 1), own = soldiers(g, 0), dt = g.time - (T.now ?? g.time), M = mine(g, 1, 'muizz')[0]; T.now = g.time;

    const fresh = own.filter((u) => u.order && u.order.t !== 'enter' && !u.order.auto && !u.order.own && !u.order.seen && !u.order.resume); if (fresh.some((u) => u.met)) T.words = (T.words || 0) + 1; for (const u of fresh) u.order.seen = 1; for (const u of own) u.met = 1; // one click is one order, however many men it goes to
    if (!ledBy(T) && !T.broken && g.time > (T.mute || 0) + 140 && P) { T.mute = g.time; say(g, 'The men look to Prithviraj Chauhan and hear no word. Give them orders: without his word they will not stand until evening.', true, P); }

    // the camp wakes up: when the king rides by, when a tent is hit, or late, by itself
    TENTS.forEach((t, k) => {
      if (T.woke[k]) return; const b = g.ents.find((e) => e.tent === k && !e.dead), at = b || spot(...slant(...t.at)), called = P && far(P, at) < 5.5 && g.time > 12, hit = !b || b.hp < b.maxHp * 0.6;
      if (!called && !hit && g.time < 62 + k * 7) return;
      T.woke[k] = 1; if (called && P.order && !P.order.auto) T.calls = (T.calls || 0) + 1; const out = Object.entries(t.men).flatMap(([type, n]) => put(g, type, 0, at.x + (k === 6 ? -3 : 1), at.y + 2, n, type === 'elephant' ? 2 : 4));
      for (const u of out) { u.group = k; u.breath = called ? 90 : 60; if (!called) u.hp = Math.round(u.maxHp * (b ? 0.75 : 0.6)); bid(g, [u], u.x, u.y, false); }
      if (T.woke.every((q) => q)) say(g, 'The whole camp is awake. Draw them together round Prithviraj Chauhan: inside the ring they close their shields.'); else if (called && !T.told) { T.told = 1; say(g, `The king’s voice wakes ${t.name}. They come out with their belts still open. On to the next tent!`); } else if (!called) say(g, `The noise has woken ${t.name}, late and in disorder.`, true);
    });
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'It is the hour before dawn. The fires over there burn quietly.'); }
    if (T.said === 1 && g.time > 104) { T.said = 2; for (const b of g.ents) if (b.type === 'beacon') b.lit = false; say(g, 'Now it is light enough to see: the tents across the stream are empty. He left the fires burning as a trick.'); }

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
        const s = u.stand; u.scanT = 1.1; if (s && far(s, u) > 1.6 && far(s, u) < 9) { bid(g, [u], s.x, s.y, false); u.back = 1; } else { u.order = null; u.path = null; }
      } else if (!o.auto && !u.back) u.stand = null;
    }
    TENTS.forEach((t, k) => {
      if (k === 6 || k === 2 || k === 3 || !T.woke[k] || T.broken) return; const men = own.filter((u) => u.group === k); if (men.length < 2 || !P) return;
      const x = men.reduce((s, u) => s + u.x, 0) / men.length, y = men.reduce((s, u) => s + u.y, 0) / men.length, bow = foes.filter((u) => u.type === 'ghuridarcher').sort((a, b) => far(a, { x, y }) - far(b, { x, y }))[0];
      if (!wild || far(P, { x, y }) < CIRCLE || !bow || far(bow, { x, y }) > 17) { T.itch[k] = Math.max(0, T.itch[k] - dt); return; }
      T.itch[k] += dt * (t.wing ? 1 : 0.6);
      if (T.itch[k] > (UNEASY[g.difficulty] || 8)) { T.itch[k] = -9; bid(g, men, bow.x, bow.y, true); if (g.time > (T.loud || 0)) { T.loud = g.time + 16; say(g, `${t.name[0].toUpperCase() + t.name.slice(1)} have had enough of the arrows and ride out! Bring Prithviraj Chauhan to them to stop them.`, true); } }
    });

    // breath
    const most = Math.max(48, 100 - Math.max(0, g.time - T.meal - 45) * 0.2), eating = T.eat && g.time < T.eat;
    for (const u of own) {
      if (u.breath === undefined) u.breath = 90;
      const horse = u.def.cls === 'cav', busy = u.anim === 'walk' ? (horse ? 0.95 : 0.72) : u.anim === 'attack' || u.anim === 'guard' ? 0.25 : 0, rest = busy ? 0 : eating && far(u, HEARTH) < 13 ? 5 : far(u, HEARTH) < 13 ? 1.1 : 0.6;
      const b = u.breath - busy * (u === P ? 0.4 : !T.charge && P && far(u, P) > CIRCLE ? 1.8 : 1) * dt; u.breath = Math.max(0, b < most ? Math.min(most, b + rest * dt) : b - 0.1 * dt);
      const def = numbers(u.type, state(u), !!P && far(u, P) < CIRCLE && u.anim !== 'walk' && u.breath > 28); if (u.def !== def) u.def = def;
    }
    const mean = own.reduce((s, u) => s + u.breath, 0) / Math.max(1, own.length); T.mean = Math.round(mean) / 100;
    if (mean < 45 && !T.tired) { T.tired = 1; say(g, `The men are out of breath. Their arms are heavy. Let them stand still${T.eaten < MEALS ? ', and let them eat as soon as no enemy is near the king’s tent' : ' near the king’s tent'}.`, true); } if (mean > 62) T.tired = 0;

    // the afternoon: twelve thousand fresh riders
    const line = foes.filter((u) => u.fresh);
    if (!T.charge && g.time > CHARGE) {
      T.charge = g.time; const at = spot(...slant(33, 0)), [m] = put(g, 'muizz', 1, at.x, at.y); m.fresh = 1;
      for (const u of put(g, 'ghuridlancer', 1, at.x + 2, at.y + 2, g.difficulty === 'hard' ? 7 : many(g, 7), 6)) u.fresh = 1;
      BODIES.forEach((q, k) => { if (k === 3) return; const to = spot(...slant(...q)); for (const u of put(g, 'ghuridarcher', 1, to.x, to.y, Math.max(0, (g.difficulty === 'hard' ? 2 : many(g, 2.4)) - foes.filter((f) => f.body === k).length), 3)) u.body = k; });
      ping(g, at); say(g, 'Sultan Muhammad of Ghor sends his best riders now, on fresh horses. Spears and elephants to the front!', true);
    }
    if (T.charge && !T.second && g.time > SECOND) {
      T.second = 1; for (const d of [-44, 44]) { const at = spot(...slant(66, d)); for (const u of put(g, 'ghuridlancer', 1, at.x, at.y, g.difficulty === 'hard' ? 2 : many(g, 2), 3)) u.fresh = 1; ping(g, at); }
      say(g, 'More of them, on both sides! This is the last he has.', true);
    }
    if (!T.broken) hunt(g, line, null, 7);
    T.most = Math.max(T.most || 0, line.length);
    const guarded = !T.second || !ledBy(T) || line.length > T.most * 0.4;
    if (M && !T.broken && guarded && (M.fled || M.hp < M.maxHp * 0.5)) { M.fled = false; M.hp = M.maxHp * 0.5; if (!T.shield) { T.shield = 1; say(g, 'Sultan Muhammad of Ghor is hard pressed, but his riders still stand. Beat them too.'); } }
    if (T.shield === 1 && !guarded) { T.shield = 2; if (M && M.downed === undefined) say(g, 'His guard is beaten. Now go for Sultan Muhammad of Ghor!'); }
    if (M && M.fled && !T.broken) { T.broken = g.time; say(g, 'Sultan Muhammad of Ghor is wounded again, on the same field! His riders close round him.'); for (const u of mine(g, 1)) { u.fled = true; } }
    if (!T.broken && g.time > EVENING && !ledBy(T)) { T.end = 'word'; g.over = 'defeat'; return; }
    if (!T.broken && g.time > EVENING && own.filter(outside).length < own.length / 2) { if (!T.indoors) { T.indoors = 1; say(g, 'The sun is down, but the men sit in the houses, and nobody holds the field. Bring them out!', true); } } // it is not won from a house
    else if (!T.broken && g.time > EVENING) { T.broken = g.time; T.dusk = 1; say(g, 'The sun is down, and the army still stands. Sultan Muhammad of Ghor has no fresh men left, and he turns back.'); for (const u of mine(g, 1)) u.fled = true; }
    if (T.broken) for (const u of mine(g, 1)) { const out = spot(...slant(8, 0)); if (far(u, out) < 9) leave(g, u); else go(g, [u], out); }

    mend(g); for (const u of mine(g, 0)) if (u.fled && u.def.hero) { if (!u.gone) { u.gone = g.time + 9; say(g, 'Govind Rai is badly hurt. His driver leads the elephant out of the fight.', true); bid(g, [u], HEARTH.x + 9, HEARTH.y + 9, false); } else if (g.time > u.gone) leave(g, u); }
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (T.woke.every((q) => q) && !T.broken && own.length < T.all * 0.15) { T.end = 'spent'; g.over = 'defeat'; }
    else if (T.broken && g.time > T.broken + 9) g.over = 'victory';
  },
  acts(g) {
    const T = g.task; return !T.broken && g.time > 90 && !(T.eat && g.time < T.eat + 60) && T.eaten < MEALS && hungry(g, T) && !near(g, 1, HEARTH, 15).length ? [{ key: 'eat', label: 'Let them eat now' }] : [];
  },
  act(g, key) {
    const T = g.task; if (key !== 'eat' || !tarain2.acts(g).length) return;
    T.eat = g.time + 15; T.meal = g.time + 15; T.eaten++; for (const u of soldiers(g, 0)) if (far(u, HEARTH) < 13) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (g.difficulty === 'hard' ? 0.42 : 0.45));
    say(g, `The men get bread and water. Leave them near the king’s tent for 15 seconds. The meal carries them for a minute, then they slowly tire again. ${cap(mealsLeft(T))}.`); ping(g, HEARTH);
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], M = mine(g, 1, 'muizz')[0], men = soldiers(g, 0).length, asleep = T.woke.filter((q) => !q).length;
    if (T.broken) return ['The Ghurids are leaving the field'];
    const out = [{ text: `Hold until evening: ${clock(Math.max(0, EVENING - g.time))}`, bar: Math.min(1, g.time / EVENING) }];
    if (asleep) out.push(`Wake the camp: ${asleep} ${asleep > 1 ? 'tents' : 'tent'} still asleep`);
    if (M) out.push({ text: 'Or wound Sultan Muhammad of Ghor', bar: Math.max(0, (M.hp / M.maxHp - 0.25) / 0.75), bad: true });
    out.push({ text: `Breath of the army: ${breathing(g, T)}`, bar: T.mean ?? 0.9, bad: (T.mean ?? 1) < 0.45 }, asleep ? `Men: ${men}` : `Men: ${men}. With fewer than ${Math.ceil(T.all * 0.15)} the line breaks`, `Keep Prithviraj Chauhan safe${health(P)}`);
    return out;
  },
  risks: (g) => { const T = g.task, asleep = T.woke.some((q) => !q); return T.broken ? [] : [alive('Prithviraj Chauhan', mine(g, 0, 'prithviraj')[0]), asleep ? { text: `Men ${soldiers(g, 0).length}` } : atLeast(soldiers(g, 0).length, Math.ceil(T.all * 0.15)), { text: `Breath ${Math.round((T.mean ?? 0.9) * 100)}%`, bad: (T.mean ?? 1) < 0.45 }]; },

  truth: '<b>What happened in 1192:</b> this battle was lost. Muhammad of Ghor let fires burn in an empty camp and attacked before sunrise. His mounted archers shot and gave way until Prithviraj Chauhan’s army was worn out, and in the afternoon fresh armoured horsemen broke it. Govind Rai of Delhi was killed. Prithviraj Chauhan was caught as he tried to get away, and was put to death, most writers say at Ajmer some time later, after a plot. He was about twenty-six. That he shot Muhammad of Ghor with an arrow, blind and guided by a poet’s voice, is a legend; Muhammad of Ghor lived until 1206. The numbers in the old books, 300,000 men and 120,000, are not to be believed. Many chiefs fought beside him, but he had been at war with the great kings around him, and few of them were his friends. Delhi was soon in the hands of the general Aibak, and the Delhi Sultanate grew from that.',
  ending(g) {
    if (g.over === 'victory') return g.task.dusk ? ['The line still stands', `It was evening, and nobody had run. The king’s men did not ride after the archers, and so they could not be broken. ${g.stats[0].lost} of them were dead, and the line still stood.`] : ['He is led out of the fight', `Sultan Muhammad of Ghor was struck and led out of the fight, and the line of Prithviraj Chauhan still stood. ${g.stats[1].lost} of his men and ${g.stats[0].lost} of the king’s were dead.`];
    if (g.task.end === 'word') return ['No word from the king', 'The whole day the men had waited for an order, and none came. When the sun went down, they left the field one after another. Next time: ride from tent to tent, let the men eat, and draw them together.'];
    return g.task.end === 'spent' ? ['The line is broken', 'They were not weaker than his riders. They were tired. By evening nobody stood beside the king any more.'] : ['Prithviraj Chauhan is wounded and carried away', 'His men led his horse away from the dry stream. The road to Delhi and Ajmer was open.'];
  },
};
