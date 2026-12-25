// The campaign of Pulakeshin the Second of the Chalukyas. Facts and sources: docs/campaigns.md, "Pulakeshin II"; the ground: docs/places/.
// The Narmada (winter 618 to 619). What is new here: three passes and more roads than men. Dust rises behind the hills before anybody comes down; only whoever stands near the pass sees what is under it.
// Elephants on a steep path are clumsy: in the passes they strike weakly and can be brought down.
import { UNITS } from '../data.js';
import country from '../lands/narmada.js';
import { O, put, raise, mend, mine, clock, say, soldiers, lives, health, hero, hunt, leave } from './kit.js';
import { many, far, begin, know, mapped, ping, near, go, spot, calm, cheer, groves } from './pratap_land.js';

const M = country.marks, at = (name, dx = 0, dy = 0) => spot(M[name][0] + dx, M[name][1] + dy);
export const PASSES = [
  { name: 'the western pass', top: at('TopW'), pass: at('West'), low: at('West', 7, 7), ford: at('FordW') },
  { name: 'the middle pass', top: at('TopM'), pass: at('Jam'), low: at('Jam', 5, 5), ford: at('FordM') },
  { name: 'the eastern pass', top: at('TopE'), pass: at('East'), low: at('East', 7, 7), ford: at('FordE') },
];
const STEEP = 10, SEES = 15, WARN = 34; // how far the steep path reaches from the middle of a pass; from how far a picket sees who comes; seconds of dust before they are in the pass
// What Harsha sends. Each: which of the three passes of the day (the order is drawn by lot), and who is under the dust.
const DAYS = [
  { t: 30, send: [[0, { horseman: 4 }], [1, { spearman: 9, archer: 4 }, 14]] },
  { t: 118, send: [[0, { elephant: 3, spearman: 7 }], [1, { horseman: 4 }, 12]] },
  { t: 214, send: [[1, { horseman: 4 }], [2, { elephant: 2, swordsman: 6 }, 7], [0, { horseman: 9, archer: 3 }, 26]] },
  { t: 335, send: [[0, { horseman: 4 }], [2, { horseman: 4 }, 24], [1, { harsha: 1, elephant: 3, guardsman: 4, horseman: 3 }, 8]] },
];
const ALLOWED = { easy: 16, standard: 9, hard: 8 };

// Elephants in the pass
const steep = {}, clumsy = (type) => (steep[type] ||= { ...UNITS[type], name: UNITS[type].hero ? UNITS[type].name : `${UNITS[type].name}, on the steep path`, atk: UNITS[type].atk * 0.5, armor: -4, cooldown: UNITS[type].cooldown * 1.4, speed: UNITS[type].speed * 0.7 });
const listed = (men) => { const n = Object.entries(men).filter(([k]) => k !== 'harsha').reduce((s, [, m]) => s + m, 0); return men.harsha ? 'Harsha himself, with elephants and his guard' : men.elephant ? 'elephants, and men on foot around them' : n < 6 ? 'only a few riders, dragging branches behind them. It is a trick' : men.horseman ? 'many riders' : 'a column of spears and bows'; };

export const narmada = {
  names: ['Chalukyas', 'Harsha'], flags: ['chalukya', 'harsha'], weather: 'fair', nobuild: true, notrain: true,
  land: country.with({
    woods: 'hills', starts: [M.Camp, M.TopM], soil: [0.98, 0.94, 0.88], grow: groves(country),
    sights: [['cart', M.Camp[0] + 3.5, M.Camp[1] - 5.5], ['cow2', M.Camp[0] + 5.1, M.Camp[1] - 4.4], ['well', 44.5, 66.5], ['haystack', 43.5, 69.5], ['peafan', 56.5, 47.5]],
  }),
  story: 'You are <b>Pulakeshin</b>, king of the Chalukyas and lord of the Deccan. North of you rules Harsha. Many kings have bowed to him, and now he comes for the south. Between his army and yours stand the Vindhya hills, and three passes lead through them down to the river Narmada. He has more men than you, and he can choose his road. But whoever comes down from the hills comes in a thin line, and elephants do not like steep paths. Leave a few men at every pass, and keep the rest together where they can reach all three. And do not believe every cloud of dust.',
  hint: 'Pickets at the passes see what is under the dust. Meet the real columns while they are still on the steep path. If too many cross the river, the south lies open.',

  setup(g) {
    const draw = () => { const a = [0, 1, 2]; for (let k = 2; k > 0; k--) { const n = Math.floor(g.rnd() * (k + 1)); [a[k], a[n]] = [a[n], a[k]]; } return a; };
    let lot, main; do { lot = DAYS.map(draw); main = [lot[0][1], lot[1][0], lot[2][2], lot[3][1]]; } while (new Set(main.slice(0, 3)).size < 3 || main[3] === main[2]); // the first three real blows fall on three different passes
    begin(g, { lot, dust: [], day: 0, over: 0, felled: 0, said: 0, seen: 0 });
    for (const [k, x, y] of [['house', 45, 65], ['house', 48, 66], ['house', 42, 69], ['house', 45, 70], ['storehouse', 49, 63]]) calm(raise(g, k, 0, O + x, O + y)); // the town on the river
    for (const [dx, dy] of [[-2, 2], [2, -2], [1, 2]]) calm(raise(g, 'camp', 0, Math.floor(at('Camp').x + dx), Math.floor(at('Camp').y + dy)));
    PASSES.forEach((p, k) => { for (const u of [...put(g, 'spearman', 0, p.low.x, p.low.y, 5, 5), ...put(g, 'archer', 0, p.low.x + 2, p.low.y + 2, 3, 3)]) u.picket = k; });
    const P = at('Plain'), Q = put(g, 'pulakeshin', 0, P.x, P.y)[0]; Q.umbrella = true;
    put(g, 'horseman', 0, P.x - 4, P.y + 1, 11, 5); put(g, 'spearman', 0, P.x + 3, P.y - 3, 10, 5); put(g, 'archer', 0, P.x + 4, P.y, 7, 4); put(g, 'elephant', 0, at('FordM', -4, -4).x, at('FordM', -4, -4).y, 3, 2);
    know(g, country.open); mapped(g); for (const p of g.players) p.popCap = 90;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pulakeshin', 'Pulakeshin'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'Your elephants stay by the river. The hills are for men who can climb.'); }

    // dust, and those who come out of it
    const d = DAYS[T.day];
    if (d && g.time > d.t) { for (const [k, men, wait = 0] of d.send) T.dust.push({ pass: T.lot[T.day][k], men, at: g.time + WARN + wait, from: g.time + wait, told: 0, seen: 0 }); T.day++; T.calm = 0; }
    if (T.day && T.day < DAYS.length && !T.calm && g.time > DAYS[T.day - 1].t + WARN + 25 && !soldiers(g, 1).some((u) => !u.trick) && !T.dust.some((q) => !q.out)) { T.calm = 1; cheer(g, 0.35); say(g, 'The hills are quiet. Wounds are bound, and there is time to eat.'); }
    for (const q of T.dust) {
      const p = PASSES[q.pass]; if (g.time < q.from) continue;
      if (!q.told) { q.told = 1; say(g, `Dust behind ${p.name}!`, true); }
      if (g.time > (q.next || 0)) { q.next = g.time + 4; ping(g, p.pass); }
      if (!q.seen && g.time > q.from + 7 && near(g, 0, p.pass, SEES).length) { q.seen = 1; say(g, `Your picket at ${p.name} sees ${listed(q.men)}.`, !listed(q.men).includes('trick')); }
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
      if (u.leg === 2 && !country.water(u.x - O, u.y - O) && far(u, at('Plain')) > 16 && u.x + u.y > 2 * O + 121) { if (u.type === 'elephant') T.beasts--; T.over += u.def.cls === 'elephant' ? 3 : 1; leave(g, u); if (g.time > (T.loud || 0)) { T.loud = g.time + 15; say(g, 'They are over the river and ride on into the south!', true); ping(g, u); } continue; }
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

  tasks(g) {
    const worth = (q) => (!q.seen ? 1 : listed(q.men).includes('trick') ? 0 : 2), T = g.task, P = mine(g, 0, 'pulakeshin')[0], H = mine(g, 1, 'harsha')[0], out = [], d = DAYS[T.day];
    for (const q of T.dust.filter((k) => k.told && !k.out).sort((a, b) => worth(b) - worth(a))) out.push({ text: q.seen ? `${PASSES[q.pass].name[0].toUpperCase() + PASSES[q.pass].name.slice(1)}: ${listed(q.men).split(',')[0]}` : `Dust behind ${PASSES[q.pass].name}`, bad: true });
    if (!out.length) out.push(d ? `Watch the passes: ${clock(Math.max(0, d.t - g.time))}` : 'Drive Harsha’s last men back');
    out.push({ text: `Over the river: ${T.over} of ${ALLOWED[g.difficulty]}`, bar: T.over / ALLOWED[g.difficulty], bad: true });
    if (H) out.push(`Turn Harsha back${health(H)}`); out.push(`Keep Pulakeshin alive${health(P)}`);
    return out;
  },

  truth: '<b>What happened on the Narmada:</b> Harsha, the most powerful king of the north, came as far as the river and had to turn back. Pulakeshin’s own poet Ravikirti wrote it on a wall at Aihole: Harsha’s elephants fell, and his joy melted away in fear. It is a play on words, for the name Harsha means joy. That is the poem of a winner. But the pilgrim Xuanzang, who was Harsha’s guest and admired him, also writes that he could not subdue the people of Maharashtra. Harsha’s own poet says nothing of it. Where on the river it happened nobody knows, and the year is disputed: some say the winter of 618, others about 612. The poem can also be read to say that Pulakeshin then tried to cross the hills himself, and could not. One reading of the pilgrim’s words even has Harsha win a second battle. In the end the river stayed the border between them. The place at Maheshwar and the three passes are ours.',
  ending(g) {
    const e = g.task.end;
    if (g.over === 'victory') return ['Harsha turns back', 'His elephants lie on the steep paths, and the greatest king of the north goes home. This river is the border.'];
    return e === 'over' ? ['They are in the south', 'Too many have crossed the river. The villages of the Deccan have nobody left to protect them.'] : e === 'king' ? ['Pulakeshin has fallen', 'Without him every lord of the Deccan makes his own peace with Harsha.'] : ['The passes are open', 'There is nobody left to guard them.'];
  },
};
