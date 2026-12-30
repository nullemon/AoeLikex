// The Uncle, about 610: the first chapter of Pulakeshin the Second. Facts and sources: docs/campaigns.md, "Pulakeshin II"; the ground: docs/places/uncle.md. The other chapters: pulakeshin.js.
// The country round Peddavaduguru. The seven villages have no names, because we know none. What is new here: men are won with grain. Carts bring it from the store to the villages; a fed village sends men.
// The uncle's riders fetch grain from the same villages; without it his great army melts away. Nobody without arms is ever a target, and the oxen are never harmed.
import { UNITS } from '../data.js';
import plain from '../lands/uncle.js';
import { put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, leave, alive, until } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm } from './pratap_land.js';

const U = plain.marks, place = (name, dx = 0, dy = 0) => spot(U[name][0] + dx, U[name][1] + dy);
export const VILLAGES = [['South', 'the southern village'], ['SouthEast', 'the village in the south-east'], ['Middle', 'the middle village'], ['Stone', 'the eastern village'], ['West', 'the western village'], ['North', 'the village in the north-west'], ['NorthEast', 'the village in the north-east']].map(([mark, name]) => ({ mark, name, ...place(mark) }));
export const STORE = place('Store'), TENTS = place('Uncle');
const HOME = 20, MARCH = 330, EATS = { easy: 0.42, standard: 0.37, hard: 0.34 }, LOADS = { easy: 12, standard: 10, hard: 9 }; // when he comes at the latest; hundredths of his store eaten in a second; loads in yours; HOME: so many of his men go home at most, the others march with him
const HOUSES = [['house', -5, -2], ['house', -2, -5], ['house', 2, -5], ['house', -5, 2], ['house', 4, 2], ['storehouse', 5, -2]]; // each village: round an open place, close together
const cart = { ...UNITS.supplycart, unarmed: false, /* the player gives them orders: js/input.js passes over whoever is unarmed and untouchable */ name: 'Grain Cart', speed: 1.35, los: 5, desc: 'Send it to a village. It unloads and comes back for more. Nobody harms the oxen, but the grain can be lost.' };
const thin = {}, hungry = (type) => (thin[type] ||= { ...UNITS[type], name: UNITS[type].hero ? UNITS[type].name : `${UNITS[type].name}, hungry`, atk: UNITS[type].atk * 0.75 });
const cap = (s) => s[0].toUpperCase() + s.slice(1), home = (g, c) => g.cmdMove([c], STORE.x, STORE.y + 3, false);

export const uncle = {
  names: ['Pulakeshin II', 'King Mangalesha'], flags: ['chalukya', 'chalukya'], weather: 'haze', nobuild: true, notrain: true,
  village: { standard: { war: { tire: 700 } }, guard: 0.6, keep: ['supplycart'], most: 80, foe: 'King Mangalesha', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: plain.with({ woods: 'dry', starts: [U.Store, U.Uncle], soil: [1.04, 0.94, 0.86], sights: [['well', U.Middle[0] + 0.5, U.Middle[1] - 1.5], ['well', U.Stone[0] + 0.5, U.Stone[1] - 1.5], ['well', U.South[0] + 0.5, U.South[1] - 1.5], ['haystack', U.West[0] - 6.5, U.West[1] + 0.5], ['haystack', U.South[0] - 6.5, U.South[1] + 0.5], ['haystack', U.Stone[0] - 6.5, U.Stone[1] + 0.5]] }),
  story: '<b>Pulakeshin II</b> was a child when his father died, and his father’s brother Mangalesha took the throne. Only until the boy is grown, people said. Now he was grown, and Mangalesha wanted to give the throne to his own son. So Pulakeshin II left Vatapi with a few friends. His uncle had the great army, and it carried Pulakeshin II’s own flag. But an army must eat, and the uncle’s men took their grain from the villages. Pulakeshin II had a store of grain and a few carts. The villages would follow the one who fed them.',
  hint: 'Gather, build and train soldiers first. Send carts to the villages with a grey sheaf. Fed villages send men. Keep his riders away from them.',

  setup(g) {
    begin(g, { fed: VILLAGES.map(() => 0), was: VILLAGES.map(() => 0), more: VILLAGES.map(() => 0), loads: LOADS[g.difficulty], his: 100, ride: 0, next: 48, said: 0, lost: 0, gone: 0 });
    clear(g, (e) => [STORE, TENTS, ...VILLAGES].some((v) => far(e, v) < 7));
    calm(raise(g, 'storehouse', 0, Math.floor(STORE.x) - 1, Math.floor(STORE.y) - 1)); for (const [dx, dy] of [[4, -3], [4, 2]]) calm(raise(g, 'camp', 0, Math.floor(STORE.x) + dx, Math.floor(STORE.y) + dy));
    VILLAGES.forEach((v, k) => { for (const [type, dx, dy] of HOUSES) { const b = calm(raise(g, type, 1, Math.floor(v.x) + dx, Math.floor(v.y) + dy)); if (b) b.village = k; } });
    for (const [dx, dy] of [[-5, -2], [-2, -6], [3, -6], [-6, 3], [8, -3]]) calm(raise(g, 'camp', 1, Math.floor(TENTS.x) + dx, Math.floor(TENTS.y) + dy));
    const P = put(g, 'pulakeshin', 0, STORE.x - 2, STORE.y - 4)[0]; P.umbrella = true;
    put(g, 'horseman', 0, STORE.x - 5, STORE.y - 4, 6, 3); put(g, 'spearman', 0, STORE.x - 5, STORE.y, 8, 4); put(g, 'archer', 0, STORE.x - 5, STORE.y + 3, 6, 3);
    for (const c of put(g, 'supplycart', 0, STORE.x + 1, STORE.y - 5, 3, 3)) { c.fled = true; c.load = 1; c.def = cart; }
    const n = (k) => many(g, k); // his army
    for (const u of [...put(g, 'mangalesha', 1, TENTS.x, TENTS.y), ...put(g, 'guardsman', 1, TENTS.x, TENTS.y + 2, n(6), 6), ...put(g, 'swordsman', 1, TENTS.x + 4, TENTS.y, n(9), 5), ...put(g, 'spearman', 1, TENTS.x, TENTS.y + 4, n(10), 6), ...put(g, 'archer', 1, TENTS.x - 4, TENTS.y + 1, n(10), 4), ...put(g, 'elephant', 1, TENTS.x + 4, TENTS.y + 5, 2, 2)]) u.host = 1;
    know(g, plain.open); mapped(g); for (const p of g.players) p.popCap = 120;
  },

  judge(g) {
    const T = g.task, P = hero(g, 'pulakeshin', 'Pulakeshin II'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), carts = mine(g, 0, 'supplycart'); // carts are fled, so they are not among the soldiers
    if (T.said < 1 && g.time > 3) { T.said = 1; say(g, 'Three carts are loaded. Send each one to a village with a grey sheaf over it.'); VILLAGES.slice(0, 3).forEach((v) => ping(g, v)); }

    // the carts: out with a load, back by themselves for the next
    for (const c of carts) {
      if (c.def !== cart) c.def = cart;
      if (!c.load) { if (far(c, STORE) > 6) { if (!c.order) home(g, c); } else if (T.loads > 0) { T.loads--; c.load = 1; c.order = null; if (!T.loads) say(g, 'That was the last grain of the store.', true); } continue; }
      const k = VILLAGES.findIndex((v) => far(c, v) < 5), v = VILLAGES[k];
      if (foes.some((u) => far(u, c) < 3.2) && !own.some((u) => far(u, c) < 5)) { c.load = 0; T.his = Math.min(100, T.his + 10); say(g, 'His riders have taken the grain from a cart. The driver brings it back empty.', true); ping(g, c); home(g, c); }
      else if (v && !T.fed[k]) {
        const first = !T.was[k]; c.load = 0; T.fed[k] = T.was[k] = 1; T.more[k] = g.time + 70; for (const b of g.ents) if (b.village === k) b.owner = 0; // their houses carry your colour now
        const men = [...put(g, 'spearman', 0, v.x, v.y + 1, first ? 3 : 1, 4), ...(first ? put(g, 'archer', 0, v.x, v.y + 2, 1 + (k % 2)) : [])];
        say(g, `${cap(v.name)} has grain again, and ${men.length > 1 ? men.length + ' men come' : 'one more man comes'} over to us.`); ping(g, v); home(g, c);
      } else if (v && !c.order && c.told !== k) { c.told = k; say(g, 'This village has enough. Send the cart to another.'); }
    }
    VILLAGES.forEach((v, k) => { if (T.fed[k] && g.time > T.more[k]) { T.more[k] = g.time + 70; put(g, 'spearman', 0, v.x, v.y + 1, 1); } }); // as long as there is grain, now and then one more comes

    // his riders fetch grain
    T.his = Math.max(0, T.his - dt * EATS[g.difficulty]);
    if (!T.march && g.time > T.next) {
      const n = T.ride++; T.next = g.time + (g.difficulty === 'hard' ? 32 : 36);
      for (let band = 0; band < (n > 2 && n % 2 ? 2 : 1); band++) {
        const full = VILLAGES.map((v, k) => k).filter((k) => T.fed[k]).sort((a, b) => far(VILLAGES[a], TENTS) - far(VILLAGES[b], TENTS)), k = full.length ? full[(Math.floor(g.rnd() * 2) + band * 2) % full.length] : [5, 6, 2][(n + band) % 3];
        for (const u of put(g, 'horseman', 1, TENTS.x + 3, TENTS.y + 7, many(g, Math.min(8, 4 + n * 0.7)), 4)) { u.to = k; u.leg = 0; }
        say(g, `His riders set out for ${VILLAGES[k].name}.`, true); ping(g, VILLAGES[k]);
      }
    }
    for (const u of foes) if (u.to !== undefined) {
      const v = VILLAGES[u.to];
      if (u.leg) { if (far(u, TENTS) < 8) { if (u.sack) { T.his = Math.min(100, T.his + u.sack); T.home = (T.home || 0) + (u.sack > 12); } leave(g, u); } else if (!u.order || u.order.t !== 'move') g.cmdMove([u], TENTS.x, TENTS.y + 4, false); continue; }
      if (far(u, v) > 4.5) { if (!u.order) g.cmdMove([u], v.x, v.y, true); continue; }
      if (own.some((o) => far(o, u) < 6)) { u.wait = 0; hunt(g, [u]); continue; }
      if ((u.wait = (u.wait || 0) + dt) > 4) {
        for (const o of foes) if (o.to === u.to && !o.leg) { o.leg = 1; o.order = null; }
        u.sack = T.fed[u.to] ? 20 : 12; ping(g, v); if (T.fed[u.to]) { T.fed[u.to] = 0; say(g, `They have carried off the grain of ${v.name}!`, true); }
      }
    }
    const sacks = foes.filter((u) => u.sack > 12).length, gone = (T.sacks || 0) - sacks - ((T.home || 0) - (T.homeWas || 0)); if (gone > 0) { T.loads += gone; say(g, 'The grain is back. It goes to the store.'); } T.sacks = sacks; T.homeWas = T.home || 0;

    // his army at the tents; hungry men go home; at last he must march
    const host = foes.filter((u) => u.host), close = own.some((u) => far(u, TENTS) < 13); if (close && !T.march) { if (!T.close) { T.close = g.time; say(g, 'His whole camp can see your men. Back at once, or his army stands up!', true); ping(g, TENTS); } } else T.close = 0;
    const near = T.close && (g.time > T.close + 9 || own.some((u) => far(u, TENTS) < 9)); // a few seconds to turn round
    if (T.his < 75 && g.time > T.gone && (T.left || 0) < Math.min(HOME, 8 + 4 * T.was.reduce((a, b) => a + b, 0))) { T.gone = g.time + (T.his < 25 ? 4 : T.his < 60 ? 6 : 9); const u = host.filter((o) => !o.def.hero && o.type !== 'elephant' && !own.some((q) => far(q, o) < 9)).pop(); if (u) { leave(g, u); if (!T.left) say(g, 'His camp is hungry. The first of his men are going home.'); T.left = (T.left || 0) + 1; } }
    for (const u of foes) { const def = T.his < 25 ? hungry(u.type) : UNITS[u.type]; if (u.def !== def) u.def = def; }
    if (!T.march && (g.time > MARCH || near)) { T.march = 1; say(g, near ? 'That was too near. His whole army stands up!' : 'King Mangalesha leaves his camp. He is coming for the store with all he has left!', true); ping(g, TENTS); }
    if (T.march && !T.joined && T.village) { // with a village behind him the nephew could sit at the store and win by numbers alone: the villages that never had grain from him go with the uncle
      T.joined = 1; const bare = VILLAGES.filter((v, k) => !T.was[k]).length, n = near ? 0 : bare * bare; if (n) { for (const [type, part] of [['spearman', 0.4], ['swordsman', 0.35], ['archer', 0.25]]) for (const u of put(g, type, 1, TENTS.x, TENTS.y + 4, Math.max(1, Math.round(n * part)), 6)) u.host = 1; if (bare > 1) say(g, `${bare} villages have had no grain from us. Their men march with King Mangalesha now!`, true); }
    }
    if (T.march) for (const u of host) if (!u.order) { if (own.some((o) => far(o, u) < 10)) hunt(g, [u]); else if (far(u, STORE) > 4) g.cmdMove([u], STORE.x, STORE.y, true); }
    T.lost = foes.some((u) => far(u, STORE) < 6) && !own.some((u) => far(u, STORE) < 9) ? T.lost + dt : 0;

    // nobody ends it with one blow at the uncle: his guard stands round him until half of the army that he had on the march is beaten
    if (T.march) T.all ||= host.length; const M = mine(g, 1, 'mangalesha')[0];
    if (M && host.filter((u) => u !== M).length > (T.all || 0) * 0.5 && (M.fled || M.hp < M.maxHp * 0.55)) { M.fled = false; M.hp = M.maxHp * 0.55; if (!T.shield) { T.shield = 1; say(g, 'King Mangalesha is hard pressed, but his army still stands. Beat it too.'); } }
    const done = (end, over) => { T.end = end; g.over = over; };
    if (!P) return done('king', 'defeat');
    if (!M || M.fled) return done('won', 'victory');
    if (T.lost > 14) return done('store', 'defeat');
  },

  // js/render.js: a golden sheaf over a village that has grain, a grey one where there is none; a small one over a loaded cart. edge: at first the three nearest also show at that side of the picture where they lie
  signs: (g) => VILLAGES.map((v, k) => ({ x: v.x, y: v.y, art: 'g_food_l.webp', grey: !g.task.fed[k], edge: k < 3 && !g.task.was[k] && g.time < 90 })).concat(mine(g, 0, 'supplycart').filter((c) => c.load).map((c) => ({ x: c.x, y: c.y, art: 'g_food_l.webp', small: true }))),

  rings(g) { return VILLAGES.flatMap((v, k) => (g.task.fed[k] ? [] : [{ x: v.x, y: v.y, r: 3, name: 'Village' }])); }, // the villages that have no grain yet
  tasks(g) {
    const T = g.task, P = mine(g, 0, 'pulakeshin')[0], M = mine(g, 1, 'mangalesha')[0], n = T.fed.reduce((s, q) => s + q, 0), out = [];
    if (T.lost > 0) out.push({ text: 'They are at the store!', bad: true });
    if (T.march) out.push(`Beat King Mangalesha${health(M)}`);
    out.push({ text: `Carts to the villages: ${n} of ${VILLAGES.length}`, bar: n / VILLAGES.length }, `Loads in the store: ${T.loads}`, { text: `Grain in his camp: ${Math.ceil(T.his)}%`, bar: T.his / 100, bad: true });
    if (!T.march) out.push(`He marches in ${clock(Math.max(0, MARCH - g.time))}`);
    out.push(`Keep Pulakeshin II safe${health(P)}`); return out;
  },
  risks: (g) => [g.task.lost > 0 && { text: `Store lost in ${Math.ceil(14 - g.task.lost)}`, bad: true, more: true }, alive('Pulakeshin II', mine(g, 0, 'pulakeshin')[0]), !g.task.march && until('He marches', MARCH - g.time)],

  truth: '<b>What happened about 610:</b> Pulakeshin II came back from exile, and Mangalesha lost, as the poem at Aihole says, his kingdom and his life. The poem was written by Pulakeshin II’s own poet, so we hear only one side. Kings of a later house wrote that the uncle had only kept the throne for him and gave it back in peace. Most historians believe the older poem. Mangalesha had been a strong king, and he had the great third cave of Badami made when he was still a prince. Where they fought is not certain: a stone at Peddavaduguru tells of a victory over a “Ranavikrama”, and that was a title of Mangalesha, but some think another king was meant. When it was over, two more lords, Appayika and Govinda, came against the young king from beyond the river Bhima. He won one of them as a friend and beat the other. The grain and the villages in this game are ours.',
  ending(g) {
    if (g.over === 'victory') return ['The king is grown', 'His uncle’s army was broken. The villages walked with him on the road home to Vatapi.'];
    return g.task.end === 'king' ? ['Pulakeshin II is wounded and carried away', 'The throne stayed with the uncle’s son, and nobody dared to ask for it any more.'] : ['The store is taken', 'Without grain there were no carts, and without carts nobody came. The great army ate well that night.'];
  },
};
