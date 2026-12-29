// The campaign of Pulakeshin the Second of the Chalukyas. Facts and sources: docs/campaigns.md, "Pulakeshin II"; the ground: docs/places/.
// The Narmada (winter 618 to 619). What is new here: three passes and more roads than men. Dust rises behind the hills before anybody comes down; only whoever stands near the pass sees what is under it.
// Elephants on a steep path are clumsy: in the passes they strike weakly and can be brought down.
import { UNITS } from '../data.js';
import country from '../lands/narmada.js';
import ravine from '../lands/vatapi.js';
export { puri } from './pulakeshin_puri.js';
export { uncle, VILLAGES, STORE, TENTS } from './pulakeshin_early.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, lives, health, hero, hunt, leave, alive, atLeast, until } from './kit.js';
import { many, far, begin, know, mapped, ping, near, go, spot, calm, cheer, groves } from './pratap_land.js';

const M = country.marks, at = (name, dx = 0, dy = 0) => spot(M[name][0] + dx, M[name][1] + dy);
export const PASSES = [
  { name: 'the western pass', top: at('TopW'), pass: at('West'), low: at('West', 7, 7), ford: at('FordW') },
  { name: 'the middle pass', top: at('TopM'), pass: at('Jam'), low: at('Jam', 5, 5), ford: at('FordM') },
  { name: 'the eastern pass', top: at('TopE'), pass: at('East'), low: at('East', 7, 7), ford: at('FordE') },
];
const STEEP = 10, SEES = 15, WARN = 42; // how far the steep path reaches from the middle of a pass; from how far a picket sees who comes; seconds of dust before they are in the pass
// What Harsha sends. Each: which of the three passes of the day (the order is drawn by lot), and who is under the dust.
const DAYS = [
  { t: 30, send: [[0, { horseman: 4 }], [1, { spearman: 9, archer: 4 }, 14]] },
  { t: 118, send: [[0, { elephant: 3, spearman: 7 }], [1, { horseman: 4 }, 12]] },
  { t: 214, send: [[1, { horseman: 4 }], [2, { elephant: 2, swordsman: 6 }, 7], [0, { horseman: 9, archer: 3 }, 26]] },
  { t: 335, send: [[0, { horseman: 4 }], [2, { horseman: 4 }, 24], [1, { harsha: 1, elephant: 3, guardsman: 4, horseman: 3 }, 8]] },
];
const fewer = (g, n) => many(g, g.difficulty === 'hard' ? n * 0.91 : n); // at Vatapi the hard level is hard enough
const ALLOWED = { easy: 18, standard: 15, hard: 12 };

// The town on the river: rows of houses along a street, a second one that crosses it and goes down to the bank, and the market at the corner
const MAHISHMATI = [['house', 35, 65], ['house', 38, 65], ['house', 41, 65], ['house', 45, 65], ['house', 48, 65], ['house', 38, 61], ['house', 41, 61], ['house', 45, 61], ['house', 49, 61], ['house', 38, 69], ['house', 41, 69], ['market', 45, 69], ['storehouse', 49, 70], ['house', 38, 73], ['house', 41, 73]];

// Elephants in the pass
const steep = {}, clumsy = (type) => (steep[type] ||= { ...UNITS[type], name: UNITS[type].hero ? UNITS[type].name : `${UNITS[type].name}, on the steep path`, atk: UNITS[type].atk * 0.5, armor: -4, cooldown: UNITS[type].cooldown * 1.4, speed: UNITS[type].speed * 0.7 });
const listed = (men) => { const n = Object.entries(men).filter(([k]) => k !== 'harsha').reduce((s, [, m]) => s + m, 0); return men.harsha ? 'Samrat Harsha himself, with elephants and his guard' : men.elephant ? 'elephants, and men on foot around them' : n < 6 ? 'only a few riders, dragging branches behind them. It is a trick' : men.horseman ? 'many riders' : 'a column of spears and bows'; };

export const narmada = {
  names: ['Chalukyas', 'Samrat Harsha'], flags: ['chalukya', 'harsha'], weather: 'fair', nobuild: true, notrain: true, folk: true,
  // The battle opens with the camp south of the river (js/missions/village.js): thin pickets at the passes and a small reserve stand, the army is trained.
  village: { standard: { war: { tire: 1300 } }, at: [M.Camp[0] + 6, M.Camp[1] + 5], guard: 0.55, easy: { guard: 0.33 }, most: 85, foe: 'Samrat Harsha', folk: [[43, 63, 3], [50, 72, 2]],
    raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman'] } },
  land: country.with({
    woods: 'hills', starts: [M.Camp, M.TopM], soil: [0.98, 0.94, 0.88], grow: groves(country),
    sights: [['cart', M.Camp[0] + 3.5, M.Camp[1] - 5.5], ['cow2', M.Camp[0] + 5.1, M.Camp[1] - 4.4], ['well', 43.9, 67.9], ['haystack', 35.4, 70.6], ['peafan', 56.5, 47.5]],
  }),
  story: '<b>Pulakeshin II</b> was king of the Chalukyas and lord of the Deccan. North of him ruled Samrat Harsha. Many kings had bowed to Harsha, and now he came for the south. Between the two armies stood the Vindhya hills, and three passes led through them down to the river Narmada. Harsha had more men, and he could choose his road. But whoever comes down from the hills comes in a thin line, and elephants do not like steep paths. Leave a few men at every pass, and keep the rest together where they can reach all three. And do not believe every cloud of dust.',
  hint: 'Gather, build and train soldiers in the camp before Samrat Harsha comes. Keep a few men at each pass to see who is coming. Meet the real attacks on the steep path.',

  setup(g) {
    const draw = () => { const a = [0, 1, 2]; for (let k = 2; k > 0; k--) { const n = Math.floor(g.rnd() * (k + 1)); [a[k], a[n]] = [a[n], a[k]]; } return a; };
    let lot, main; do { lot = DAYS.map(draw); main = [lot[0][1], lot[1][0], lot[2][2], lot[3][1]]; } while (new Set(main.slice(0, 3)).size < 3 || main[3] === main[2]); // the first three real blows fall on three different passes
    begin(g, { lot, dust: [], day: 0, over: 0, felled: 0, said: 0, seen: 0 });
    for (const [k, x, y] of MAHISHMATI) calm(raise(g, k, 0, O + x, O + y));
    for (const [dx, dy] of [[-2, 2], [2, -2], [1, 2]]) calm(raise(g, 'camp', 0, Math.floor(at('Camp').x + dx), Math.floor(at('Camp').y + dy)));
    PASSES.forEach((p, k) => { for (const u of [...put(g, 'spearman', 0, p.low.x, p.low.y, 5, 5), ...put(g, 'archer', 0, p.low.x + 2, p.low.y + 2, 3, 3)]) u.picket = k; });
    const P = at('Plain'), Q = put(g, 'pulakeshin', 0, P.x, P.y)[0]; Q.umbrella = true;
    put(g, 'horseman', 0, P.x - 4, P.y + 1, 11, 5); put(g, 'spearman', 0, P.x + 3, P.y - 3, 10, 5); put(g, 'archer', 0, P.x + 4, P.y, 7, 4); put(g, 'elephant', 0, at('FordM', -4, -4).x, at('FordM', -4, -4).y, 3, 2);
    know(g, country.open); mapped(g); for (const p of g.players) p.popCap = 90;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pulakeshin', 'Pulakeshin II'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'Your elephants stay by the river. The hills are for men who can climb.'); }

    // dust, and those who come out of it
    const d = DAYS[T.day];
    if (d && g.time > d.t) { for (const [k, men, wait = 0] of d.send) T.dust.push({ pass: T.lot[T.day][k], men, at: g.time + WARN + wait, from: g.time + wait, told: 0, seen: 0 }); T.day++; T.calm = 0; }
    if (T.day && T.day < DAYS.length && !T.calm && g.time > DAYS[T.day - 1].t + WARN + 25 && !soldiers(g, 1).some((u) => !u.trick) && !T.dust.some((q) => !q.out)) { T.calm = 1; cheer(g, 0.35); say(g, 'The hills are quiet. Wounds are bound, and there is time to eat.'); }
    for (const q of T.dust) {
      const p = PASSES[q.pass]; if (g.time < q.from) continue;
      if (!q.told) { q.told = 1; say(g, `Dust behind ${p.name}!`, true); }
      if (g.time > (q.next || 0)) { q.next = g.time + 4; ping(g, p.pass); }
      if (!q.seen && g.time > q.from + 7 && near(g, 0, p.pass, SEES).length) { q.seen = 1; say(g, `Your men at ${p.name} see ${listed(q.men)}.`, !listed(q.men).includes('trick')); }
      if (g.time > q.at - 12 && !q.out) { q.out = 1; const n = Object.values(q.men).reduce((s, m) => s + m, 0); for (const [type, m] of Object.entries(q.men)) for (const u of put(g, type, 1, p.top.x, p.top.y, type === 'harsha' ? 1 : n < 6 ? m : many(g, m), 3)) { u.pass = q.pass; u.leg = 0; if (n < 6) u.trick = 1; } }
    }
    T.dust = T.dust.filter((q) => !q.out || g.time < q.at + 6);

    // they come down the road, look for the ford with the fewest men, and go over; the tricksters show themselves and ride back
    const foes = soldiers(g, 1), H = foes.find((u) => u.type === 'harsha');
    const free = PASSES.map((p) => near(g, 0, p.ford, 9).length), cost = PASSES.map((_, k) => free.map((n, f) => n + 4 * Math.abs(f - k))), way = cost.map((c) => PASSES[c.indexOf(Math.min(...c))].ford); // the ford below their pass, unless it is much better guarded than the next
    for (const u of foes) {
      const p = PASSES[u.pass], ford = way[u.pass], own = near(g, 0, u, 6).length;
      if (u.trick) { if (!u.leg && (far(u, p.pass) < 5 || own)) { u.leg = 1; u.order = null; g.cmdMove([u], p.top.x, p.top.y, false); } else if (u.leg && far(u, p.top) < 5) { leave(g, u); continue; } else if (!u.order) g.cmdMove([u], ...(u.leg ? [p.top.x, p.top.y] : [p.pass.x, p.pass.y]), false); continue; }
      if (u.leg < 1 && far(u, p.low) < 5) { u.leg = 1; u.order = null; }
      if (u.leg === 1 && country.water(u.x - O, u.y - O) === 2) u.leg = 2;
      if (u.leg === 2 && !country.water(u.x - O, u.y - O) && far(u, at('Plain')) > 16 && u.x + u.y > 2 * O + 121) { if (u.type === 'elephant') T.beasts--; T.over = u.type === 'harsha' ? ALLOWED[g.difficulty] : T.over + (u.def.cls === 'elephant' ? 3 : 1); /* when he himself is over, the river is lost */ leave(g, u); if (g.time > (T.loud || 0)) { T.loud = g.time + 15; say(g, 'They are over the river and ride on into the south!', true); ping(g, u); } continue; }
      if (!u.order) { const to = u.leg < 1 ? p.low : u.leg < 2 ? ford : { x: ford.x + 5, y: ford.y + 5 }; if (far(u, to) < 3) hunt(g, [u]); else g.cmdMove([u], to.x, to.y, u.leg < 2); }
    }
    for (const u of g.ents) if ((u.type === 'elephant' || u.type === 'harsha') && !u.dead) { const hill = PASSES.some((p) => far(u, p.pass) < STEEP), def = hill ? clumsy(u.type) : UNITS[u.type]; if (u.def !== def) u.def = def; }
    const beasts = foes.filter((u) => u.type === 'elephant').length; if (beasts < (T.beasts || 0)) { T.felled += T.beasts - beasts; if (T.felled === 1) say(g, 'The first of his elephants is down on the steep path.'); } T.beasts = beasts;

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('king', 'defeat');
    if (T.over >= ALLOWED[g.difficulty]) return done('over', 'defeat');
    if (soldiers(g, 0).length < 6) return done('army', 'defeat');
    if (T.day === DAYS.length && !T.dust.some((q) => !q.out) && (!H || H.fled) && T.beasts === 0) return done('turned', 'victory');
  },

  dust: (g) => g.task.dust.filter((q) => q.told && g.time < q.at + 2).map((q) => ({ x: PASSES[q.pass].pass.x - 5, y: PASSES[q.pass].pass.y - 5, big: Math.min(1, (g.time - q.from) / 8, (q.at + 2 - g.time) / 4) })), // js/render.js draws it, also at the edge of the picture when the pass is out of sight

  // The three passes are marked from the start; a pass with dust behind it shows red.
  rings(g) { return PASSES.map((p, k) => ({ x: p.pass.x, y: p.pass.y, r: 4, name: ['West pass', 'Middle pass', 'East pass'][k], bad: g.task.dust.some((q) => q.pass === k && q.told && !q.out) })); },

  tasks(g) {
    const worth = (q) => (!q.seen ? 1 : listed(q.men).includes('trick') ? 0 : 2), T = g.task, P = mine(g, 0, 'pulakeshin')[0], H = mine(g, 1, 'harsha')[0], out = [], d = DAYS[T.day];
    for (const q of T.dust.filter((k) => k.told && !k.out).sort((a, b) => worth(b) - worth(a))) out.push({ text: q.seen ? `${PASSES[q.pass].name[0].toUpperCase() + PASSES[q.pass].name.slice(1)}: ${listed(q.men).split(',')[0]}` : `Dust behind ${PASSES[q.pass].name}`, bad: true });
    if (!out.length) out.push(d ? `Watch the passes: ${clock(Math.max(0, d.t - g.time))}` : 'Drive Samrat Harsha’s last men back');
    out.push({ text: `Over the river: ${T.over} of ${ALLOWED[g.difficulty]}`, bar: T.over / ALLOWED[g.difficulty], bad: true });
    if (H) out.push(`Turn Samrat Harsha back${health(H)}`); out.push(`Keep Pulakeshin II safe${health(P)}`);
    return out;
  },
  risks: (g) => { const T = g.task, most = ALLOWED[g.difficulty]; return [{ text: `Over the river ${T.over} of ${most}`, bad: T.over > most * 0.6 }, alive('Pulakeshin II', mine(g, 0, 'pulakeshin')[0]), atLeast(soldiers(g, 0).length, 6, true)]; },

  truth: '<b>What happened on the Narmada:</b> Samrat Harsha, the most powerful king of the north, came as far as the river and had to turn back. Pulakeshin II’s own poet Ravikirti wrote it on a wall at Aihole: Harsha’s elephants fell, and his joy melted away in fear. It is a play on words, for the name Harsha means joy. That is the poem of a winner. But the pilgrim Xuanzang, who was Harsha’s guest and admired him, also writes that he could not subdue the people of Maharashtra. Harsha’s own poet says nothing of it. Where on the river it happened nobody knows, and the year is disputed: some say the winter of 618, others about 612. The poem can also be read to say that Pulakeshin II then tried to cross the hills himself, and could not. One reading of the pilgrim’s words even has Harsha win a second battle. In the end the river stayed the border between them. The place at Maheshwar and the three passes are ours.',
  ending(g) {
    const e = g.task.end;
    if (g.over === 'victory') return ['Samrat Harsha turns back', 'His elephants lay on the steep paths, and the greatest king of the north went home. This river was the border.'];
    return e === 'over' ? ['They are in the south', 'Too many had crossed the river. The villages of the Deccan had nobody left to protect them.'] : e === 'king' ? ['Pulakeshin II is wounded and carried away', 'Without him every lord of the Deccan made his own peace with Samrat Harsha.'] : ['The passes are open', 'There was nobody left to guard them.'];
  },
};

// ================================================================ Vatapi, 642
// The real ground, docs/places/vatapi.md: the town at the mouth of a narrow valley between two rocky hills, the lake behind it. What is new here: whoever stands on a hill shoots further, down into the streets;
// each hill has a way up from the town and another from behind. By day they come, by night you go: a fire on the road sees far, but none burns below the southern hill.
const V = ravine.marks, here = (name, dx = 0, dy = 0) => spot(V[name][0] + dx, V[name][1] + dy);
export const HILLS = [{ name: 'the northern hill', top: spot(30.5, 27), back: spot(32, 22.5), foot: here('NorthBack'), r: 6 }, { name: 'the southern hill', top: spot(50, 33.5), back: spot(52, 39), foot: here('SouthFoot'), r: 6 }];
export const TOWN = spot(32.5, 40), CAMP = here('Camp'), FIRES = [spot(29, 55), spot(33, 64)];
// The capital, after what is known of the place: it fills the mouth of the ravine from the plain up to the dam of the lake. One street from the gate to the market place, one from there to the dam, narrow lanes between the houses.
const VATAPI = [
  ['tower', 29, 48], ['tower', 35, 48], // on both sides of the way in from the plain
  ['house', 28, 43], ['house', 28, 46], ['house', 25, 43], ['house', 25, 46], ['house', 22, 43], ['barracks', 21, 46], // south-west
  ['house', 35, 45], ['house', 38, 44], ['house', 38, 47], ['house', 41, 44], ['storehouse', 41, 47], // south-east
  ['house', 38, 40], ['house', 38, 37], // under the southern hill
  ['market', 25, 37], ['house', 29, 36], ['house', 32, 36], ['house', 26, 34], ['house', 22, 38], ['house', 22, 35], ['storehouse', 19, 37], // under the northern hill
  ['tower', 28, 27], ['tower', 48, 36], ['tower', 52, 30], // the fort on the hills
];
const WALLS = [[22, 49, 28, 49], [37, 49, 43, 49], [29, 22, 30, 22], [33, 22, 34, 22], [26, 28, 26, 31], [27, 31, 31, 31], [49, 39, 50, 39], [53, 39, 54, 39], [46, 29, 53, 29]]; // the town wall towards the plain; on each hill a run of wall along the edge, and one with a gap across the way up from behind
const ROCKS = [[24, 22, 28, 22], [35, 22, 39, 22], [23, 31, 28, 31], [44, 29, 58, 29], [43, 39, 58, 39]]; // from there the walls run on over the bare rock, where nobody can walk
export const DUSK = 420, NIGHT = { easy: 230, standard: 210, hard: 150 }, GRACE = 16, STREETS = 26, FIRESEES = { easy: 7, standard: 7, hard: 6 }, GUARDS = { easy: 8, standard: 10, hard: 26 }; // GUARDS: how many come when the men at a fire have seen somebody
// By day. to: 0 the northern hill, 1 the southern hill, 2 the town
const BLOWS = [
  { t: 46, send: [[2, { spearman: 10, archer: 5 }]], say: 'The first Pallavas come up the road to the town.' },
  { t: 134, send: [[1, { swordsman: 9, archer: 4 }], [2, { horseman: 4 }]], say: 'They are going round! Men climb the southern hill from behind.' },
  { t: 226, send: [[0, { swordsman: 9, archer: 5 }], [2, { horseman: 5 }]], say: 'They marched round by the north, and are climbing the northern hill from behind.' },
  { t: 318, send: [[2, { elephant: 2, spearman: 6 }], [1, { swordsman: 7, archer: 3 }], [0, { swordsman: 5, archer: 3 }]], say: 'Now they come from all sides at once!' },
];
const high = {}, lofty = (type) => (high[type] ||= { ...UNITS[type], name: `${UNITS[type].name}, on the hill`, range: UNITS[type].range * 1.7, los: UNITS[type].los + 4, atk: UNITS[type].atk * 1.4 });
const sleep = {}, drowsy = (type) => (sleep[type] ||= { ...UNITS[type], name: UNITS[type].hero ? UNITS[type].name : `${UNITS[type].name}, asleep`, los: 1.5, atk: UNITS[type].atk * 0.3, armor: -2 });
const swift = { ...UNITS.paranjothi, speed: 4.4 }; // warned in time, he is brought behind his army
const night = (g) => g.time > DUSK;

export const vatapi = {
  names: ['Chalukyas', 'Pallavas'], flags: ['chalukya', 'pallava'], weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { standard: { war: { tire: 1300 } }, most: 90, foe: 'The Pallava army', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: ravine.with({ woods: 'hills', wells: 0, starts: [V.Town, V.Camp], soil: [1.05, 0.93, 0.84], grow: groves(ravine), sights: [['well', 29.5, 40.5], ['cart', 36.5, 41.5], ['cow2', 19.5, 41.5], ['haystack', 18.5, 43.5], ['haystack', 17.5, 40.5], ['peafan', 41.5, 34.5]] }),
  story: '<b>Pulakeshin II</b> had been king for more than thirty years. He had once driven the Pallavas back to the walls of Kanchi. Then he marched there again, and three times they threw him back. Now they had followed him home. Their general Paranjothi stood on the plain before Vatapi, the king’s capital, with more men than the king had left. The town lay at the mouth of a narrow valley between two rocky hills, and behind it was the lake. Whoever holds the hills looks down into the streets. Hold both hills and the town until dark. At night the men of Vatapi know the paths, and his do not.',
  hint: 'Gather, build and train soldiers first. Archers shoot further from the hills. Hold both. After dark, go down from the southern hill to his camp.',

  setup(g) {
    begin(g, { blow: 0, lost: [0, 0, 0], held: [0, 0], woke: 0, said: 0 });
    clear(g, (e) => HILLS.some((h) => far(e, h.top) < 4 || far(e, h.back) < 2.5) || (far(e, TOWN) < 12 && e.x > O + 18) || far(e, CAMP) < 6 || FIRES.some((f) => far(e, f) < 3));
    for (const [k, x, y] of VATAPI) calm(raise(g, k, 0, O + x, O + y));
    for (const [x, y, x1, y1] of WALLS) for (let j = y; j <= y1; j++) for (let i = x; i <= x1; i++) if (g.canPlace(0, 'wall', O + i, O + j, true)) calm(g.addBuilding('wall', 0, O + i, O + j, true));
    const rocks = ROCKS.flatMap(([x, y, x1]) => Array.from({ length: x1 - x + 1 }, (_, i) => [O + x + i, O + y])).filter(([x, y]) => { const e = g.byId.get(g.map.occ[g.map.idx(x, y)]); return g.map.block[g.map.idx(x, y)] && (!e || e.kind === 'node'); });
    clear(g, (e) => rocks.some(([x, y]) => Math.abs(e.x - x - 0.5) < 1.2 && Math.abs(e.y - y - 0.5) < 1.2)); for (const [x, y] of rocks) calm(g.addBuilding('wall', 0, x, y, true));
    for (const [dx, dy] of [[-3, 1], [2, -3], [3, 2], [-1, 5], [-5, -3]]) { const b = calm(raise(g, 'camp', 1, Math.floor(CAMP.x + dx), Math.floor(CAMP.y + dy))); if (b) b.seen = true; }
    for (const h of HILLS) { put(g, 'spearman', 0, h.top.x, h.top.y - 2, 7, 4); put(g, 'archer', 0, h.top.x, h.top.y + 1, 7, 4); }
    const P = put(g, 'pulakeshin', 0, TOWN.x, TOWN.y)[0]; P.umbrella = true;
    put(g, 'swordsman', 0, TOWN.x - 1, TOWN.y + 3, 12, 6); put(g, 'spearman', 0, TOWN.x - 4, TOWN.y, 6, 3); put(g, 'horseman', 0, TOWN.x + 3, TOWN.y, 6, 3); put(g, 'elephant', 0, TOWN.x - 1, TOWN.y - 3, 2, 2);
    for (const u of [...put(g, 'guardsman', 1, CAMP.x, CAMP.y - 2, fewer(g, 6), 3), ...put(g, 'spearman', 1, CAMP.x - 3, CAMP.y + 3, fewer(g, 8), 4), ...put(g, 'archer', 1, CAMP.x + 2, CAMP.y + 2, fewer(g, 6), 3)]) { u.camp = 1; u.post = { x: u.x, y: u.y }; }
    know(g, ravine.open); mapped(g); for (const p of g.players) p.popCap = 90;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pulakeshin', 'Pulakeshin II'), dt = g.time - (T.now ?? g.time), dark = night(g); T.now = g.time; mend(g);
    const foes = soldiers(g, 1), own = soldiers(g, 0), G = foes.find((u) => u.type === 'paranjothi');
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'From the hills your archers reach far. Do not go down to the plain by day.'); }

    // whoever is on a hill shoots further; a hill is lost when they have had it alone for a while, and yours again when they are gone from it
    const spots = [...HILLS, { top: TOWN, r: 7 }];
    spots.forEach((h, k) => {
      const we = own.some((u) => far(u, h.top) < h.r), they = foes.some((u) => far(u, h.top) < h.r);
      T.lost[k] = they && !we ? T.lost[k] + dt : we && !they ? 0 : T.lost[k];
      if (k < 2) { const h2 = T.lost[k] >= GRACE ? 1 : 0; if (h2 !== T.held[k]) { T.held[k] = h2; say(g, h2 ? `They hold ${h.name}, and shoot down into the streets!` : `${h.name[0].toUpperCase() + h.name.slice(1)} is ours again.`, !!h2); ping(g, h.top); } }
    });
    for (const u of g.ents) if (u.type === 'archer' && !u.dead) { const def = HILLS.some((h) => far(u, h.top) < h.r) ? lofty('archer') : UNITS.archer; if (u.def !== def && !(u.def === sleep.archer)) u.def = def; }

    // by day: one blow after another
    const d = BLOWS[T.blow];
    if (d && g.time > d.t) {
      T.blow++; say(g, d.say, true);
      for (const [to, men] of d.send) { const from = to === 0 ? here('NorthRoad', -4, 0) : to === 1 ? here('SouthFoot', 6, 10) : here('Plain', 0, 6); ping(g, to < 2 ? HILLS[to].foot : from); for (const [type, n] of Object.entries(men)) for (const u of put(g, type, 1, from.x, from.y, fewer(g, n), 4)) { u.to = to; u.leg = 0; } }
    }
    // the camp by day: the whole army lies behind it, and Paranjothi with it. He comes to the tents after dark
    const more = (n) => { for (const u of [...put(g, 'swordsman', 1, CAMP.x, CAMP.y + 7, fewer(g, n), 6), ...put(g, 'archer', 1, CAMP.x, CAMP.y + 10, fewer(g, 7), 7)]) { u.camp = 1; u.post = { x: u.x, y: u.y }; } };
    const close = !dark && own.some((u) => far(u, CAMP) < 13);
    if (close && !T.roused) { T.roused = 1; more(20); say(g, 'By day the whole army stands behind these tents. Back to the hills!', true); }
    if (close) hunt(g, foes.filter((u) => u.camp));
    for (const u of foes) {
      if (u.camp && close) continue;
      if (u.camp) { if (!dark && far(u, u.post) > 9) g.cmdMove([u], u.post.x, u.post.y, false); else if (!dark && !u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, true); continue; }
      if (dark) continue;
      const h = HILLS[u.to]; if (h && !u.leg && far(u, h.foot) < 5) { u.leg = 1; u.order = null; }
      if (u.order) continue;
      const to = !h ? TOWN : u.leg ? h.top : h.foot; if (far(u, to) > 3) g.cmdMove([u], to.x, to.y, true); else if (!h) hunt(g, [u]);
    }

    // night: they go back to their fires, and sleep
    if (dark && T.said < 2) {
      T.said = 2; T.stay = own.filter((u) => far(u, CAMP) < 13).length > 4; cheer(g, 0.35); for (const u of own) if (far(u, TOWN) > 9 && !HILLS.some((h) => far(u, h.top) < h.r + 2)) u.back = DUSK + 26; /* whoever still stands on the plain when it gets dark has time to come back */ if (!T.came) { T.came = 1; for (const u of put(g, 'paranjothi', 1, CAMP.x, CAMP.y)) { u.camp = 1; u.post = { x: u.x, y: u.y }; } } say(g, 'It is dark. The Pallavas go back to their camp. Your men drink from the lake.');
      for (const f of FIRES) for (const u of [...put(g, 'spearman', 1, f.x, f.y, fewer(g, 4), 2), ...put(g, 'archer', 1, f.x + 1, f.y + 1, 2, 2)]) { u.watch = 1; u.post = { x: u.x, y: u.y }; }
      foes.filter((u) => !u.camp).forEach((u, k) => { u.camp = 1; u.post = { x: CAMP.x - 4 + (k % 7) * 1.4, y: CAMP.y - 5 + Math.floor(k / 7) * 1.4 }; u.order = null; g.cmdMove([u], u.post.x, u.post.y, false); });
    }
    if (dark && T.said < 3 && g.time > DUSK + 9) { T.said = 3; say(g, 'Two fires watch the road. None burns below the southern hill. Go that way, before it gets light!'); ping(g, HILLS[1].foot); }
    if (dark && !T.woke) {
      for (const u of foes) if (u.camp && far(u, u.post) < 3) { if (u.def !== drowsy(u.type)) u.def = drowsy(u.type); } else if (u.camp && !u.order) g.cmdMove([u], u.post.x, u.post.y, false);
      const seen = (T.stay && G) /* an army that has stayed at the tents surprises nobody */ || g.time > DUSK + 7 && own.some((u) => !(u.back > g.time) && FIRES.some((f) => far(u, f) < FIRESEES[g.difficulty])), hit = own.some((u) => far(u, CAMP) < 9);
      if (seen) { T.woke = g.time; T.seen = 1; say(g, 'The men at the fire have seen us! Horns wake the whole army, and it closes round General Paranjothi.', true); more(GUARDS[g.difficulty]); if (G) { G.def = swift; G.post = { x: CAMP.x - 5, y: CAMP.y + 17 }; g.cmdMove([G], G.post.x, G.post.y, false); } } else if (hit) T.woke = g.time + 32;
      if (hit && !seen) say(g, 'We are among the tents, and nobody is awake!');
    }
    if (T.woke && g.time >= T.woke && !T.up) { T.up = 1; if (!T.seen) say(g, 'The camp wakes.', true); for (const u of foes) if (u.def === sleep[u.type]) u.def = UNITS[u.type]; }
    if (G && G.def === swift && far(G, G.post) < 3) G.def = UNITS.paranjothi;
    if (T.up) hunt(g, foes.filter((u) => u !== G || !T.seen || (u.def === swift ? far(u, u.post) < 3 : own.some((o) => far(o, u) < 7))));

    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('king', 'defeat');
    if (T.came && T.said > 1 && g.time > DUSK + 2 && (!G || G.fled)) return done('night', 'victory');
    if (T.lost[2] >= STREETS) return done('town', 'defeat');
    if (T.held[0] && T.held[1]) return done('hills', 'defeat');
    if (g.time > DUSK + NIGHT[g.difficulty]) return done('dawn', 'defeat');
  },

  night: (g) => Math.max(0, Math.min(1, (g.time - DUSK + 25) / 30, (DUSK + NIGHT[g.difficulty] + 12 - g.time) / 30)),
  lights: (g) => (g.time > DUSK - 20 ? [...FIRES.map((f) => ({ x: f.x, y: f.y, r: 4 })), ...g.ents.filter((e) => e.type === 'camp' && !e.dead).map((e) => ({ x: e.x, y: e.y, r: 2.6 })), { x: TOWN.x, y: TOWN.y, r: 4 }] : []),
  rings: (g) => (night(g) ? (g.task.up ? [] : FIRES.map((f) => ({ x: f.x, y: f.y, r: FIRESEES[g.difficulty], name: 'Watch fire', bad: true }))) : [...HILLS, { top: TOWN, r: 7 }].map((h, k) => ({ x: h.top.x, y: h.top.y, r: h.r, name: h.name ? h.name[4].toUpperCase() + h.name.slice(5) : 'The town', bad: g.task.lost[k] > 0 }))),

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pulakeshin')[0], G = mine(g, 1, 'paranjothi')[0], out = [], left = (k) => clock(Math.max(0, (k > 1 ? STREETS : GRACE) - T.lost[k]));
    if (T.lost[2] > 0) out.push({ text: `They are in the town: ${left(2)}`, bad: true });
    if (!night(g)) out.push(`Hold out until dark: ${clock(DUSK - g.time)}`); else out.push(`Drive General Paranjothi from his camp${health(G)}`, { text: `Until it gets light: ${clock(DUSK + NIGHT[g.difficulty] - g.time)}`, bad: true });
    HILLS.forEach((h, k) => { const name = h.name[0].toUpperCase() + h.name.slice(1); if (T.held[k]) out.push({ text: `${name} is lost. Take it back`, bad: true }); else if (T.lost[k] > 0) out.push({ text: `${name}: nobody of ours is there. ${left(k)}`, bad: true }); else if (!night(g)) out.push(`${name} is ours`); });
    out.push(`Keep Pulakeshin II safe${health(P)}`); return out;
  },
  risks: (g) => { const T = g.task; return [alive('Pulakeshin II', mine(g, 0, 'pulakeshin')[0]), { text: `Hills lost ${T.held[0] + T.held[1]} of 2`, bad: T.held[0] + T.held[1] > 0 }, night(g) && until('Light', DUSK + NIGHT[g.difficulty] - g.time)]; },

  truth: '<b>What happened in 642:</b> Vatapi fell. The Pallava king Narasimha took the name “Taker of Vatapi”, and an inscription of his is still to be seen in the town. Pulakeshin II is not heard of again. He is presumed to have died in the battle, but no record of the time that we know tells how. Later tales say that the town was burnt to the ground; we do not know. The Pallavas held it for about twelve years. Then Pulakeshin II’s son Vikramaditya won it back, and the house of the Chalukyas ruled for about a century more, until 753. Both houses fought each other for generations, and both were great builders: the caves of Badami are the work of the Chalukyas, and the stone monuments of Mamallapuram that of the Pallavas. In his first war before Kanchi both sides claimed the victory. The night attack in this game is ours.',
  ending(g) {
    const e = g.task.end;
    if (g.over === 'victory') return ['One more night', 'The hills were held until dark, and in the night General Paranjothi was driven from his camp. Vatapi had won one more night.'];
    return e === 'king' ? ['Pulakeshin II is wounded and carried away', 'He had been king for more than thirty years. Without him the town could not hold.'] : e === 'town' ? ['They are in the town', 'The hills still stood, but there was nothing left to guard between them.'] : e === 'hills' ? ['Both hills are lost', 'Their arrows fell into every street. Vatapi could not be held.'] : ['It gets light', 'In the night new men had come up from the south. The plain was full of them, and the town was shut in.'];
  },
};
