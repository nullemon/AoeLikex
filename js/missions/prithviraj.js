// The campaign of Prithviraj Chauhan. Facts and sources: docs/eras.md and docs/campaigns.md.
import ground from '../lands/tarain.js';
import { O, put, raise, clear, mend, mine, clock, hero, health, led } from './kit.js';
import { know } from './pratap_land.js';
export { gudapura, mahoba } from './prithviraj_early.js';
export { tarain2 } from './prithviraj_last.js';

// Open country and no camp: nobody trains new men here. The Ghurids first shoot from the saddle, then charge, and at last their ruler comes himself.
const BODIES = [ // what still comes over the stream after the second line, and when fewer than `at` of them are left
  { at: 24, men: [['ghuridlancer', 8], ['ghuridarcher', 3]], say: 'The guard of the baggage has left the camp of Ghor and crosses the stream. More horsemen are coming!' },
  { at: 20, men: [['ghuridlancer', 8], ['ghuridarcher', 4]], say: 'More horsemen come down from the north: the outposts that watched the road have been called in.' },
  { at: 20, men: [['ghuridlancer', 10], ['ghuridarcher', 4]], say: 'The last riders of Ghor come from their camp. Nobody stands behind them now. Hold, and then take their ruler.' },
];
const FIELD = { x: O + 47, y: O + 47 }, GHUR = { x: O + 21, y: O + 21 }, GATHER = 50, GHURIDS = { easy: 0.52, standard: 0.6, hard: 0.72 };
export const tarain = {
  names: ['Chauhans', 'Ghurids'], flags: ['chauhan', 'ghurid'], nobuild: true, notrain: true, weather: 'haze', // winter in the Punjab plain: dry, pale air
  village: { most: 85, foe: 'The army of Ghor', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: ground.with({ woods: 'dry', soil: [1.04, 1, 0.92], starts: [[47, 47], [21, 21]], sights: [['well', 40.5, 3.5], ['cart', 62.5, 58.5], ['cow2', 64.1, 59.6], ['herostone', 33.5, 47.5]] }), // the plain of Taraori: tools/geo/places/tarain.json, docs/places/tarain.md
  story: 'Horsemen from the hills of Ghor had taken the fort of Tabarhind. Their ruler, Muhammad of Ghor, had told <b>Prithviraj Chauhan</b> to bow to him, and he refused. The king of the Chauhans had come with elephants and horsemen to meet him on the plain of Tarain. It was a long way home. Where exactly the field lay is still debated.',
  hint: 'Gather, build and train soldiers first. Break the Ghurid army and wound its ruler. Keep Prithviraj Chauhan safe.',

  setup(g) {
    g.task = { stage: 0, said: 0, rai: true };
    g.players[0].age = g.players[1].age = 3; g.players[0].popCap = g.players[1].popCap = 60;
    for (const k in g.players[0].res) g.players[0].res[k] = 0;
    clear(g, (e) => Math.abs(e.x - e.y) < 21 && e.x + e.y > 34 + 2 * O && e.x + e.y < 108 + 2 * O);
    for (const [k, x, y] of [['house', 37, -3], ['house', 41, -4], ['house', 44, 0], ['house', 36, 2], ['storehouse', 42, 4]]) { const b = raise(g, k, 0, O + x, O + y); if (b) b.fled = true; } // the village of Taraori: nobody attacks it
    const f = FIELD, k = GHUR, n = (q) => Math.max(1, Math.round(q * (GHURIDS[g.difficulty] || 1)));
    { const back = g.difficulty === 'hard' ? 1 : 6; put(g, 'prithviraj', 0, f.x + back, f.y + back); } /* he stands behind his men */ put(g, 'govindrai', 0, f.x + 1, f.y + 2); /* and Govind Rai stands inside the line, not alone before it */
    put(g, 'elephant', 0, f.x + 1, f.y - 6); put(g, 'elephant', 0, f.x - 6, f.y + 1); put(g, 'warelephant', 0, f.x + 4, f.y + 4);
    put(g, 'spearman', 0, f.x + 2, f.y - 3, 6); put(g, 'spearman', 0, f.x - 3, f.y + 2, 6); put(g, 'swordsman', 0, f.x, f.y, 6, 3);
    put(g, 'archer', 0, f.x + 4, f.y, 6, 3); put(g, 'archer', 0, f.x, f.y + 4, 6, 3);
    put(g, 'rajput', 0, f.x + 9, f.y - 9, 6, 3); put(g, 'rajput', 0, f.x - 9, f.y + 9, 6, 3); // the wings
    const e = (type, x, y, q, wide, line) => { for (const u of put(g, type, 1, k.x + x, k.y + y, n(q), wide)) u.line = line; };
    e('ghuridarcher', 7, 2, 6, 3, 0); e('ghuridarcher', 2, 7, 6, 3, 0);
    e('ghuridlancer', 4, -4, 7, 4, 1); e('ghuridlancer', -4, 4, 7, 4, 2);
    e('ghuridlancer', -3, -3, 8, 4, 3); for (const u of put(g, 'muizz', 1, k.x - 1, k.y - 1)) u.line = 3;
    know(g, () => 0); // the open plain of Taraori: everybody sees how the land lies, though not who stands on it
  },

  judge(g) {
    const T = g.task, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    const king = mine(g, 0, 'prithviraj')[0], sultan = mine(g, 1, 'muizz')[0], foes = mine(g, 1).filter((u) => !u.fled), men = mine(g, 0).filter((u) => !u.fled);
    const n = (q) => Math.max(1, Math.round(q * (GHURIDS[g.difficulty] || 1))), reserve = n(10) + n(6), more = BODIES.length - (T.body || 0);
    if (T.said < 1 && g.time > 4) { T.said = 1; say('There they are! Their horse archers come first. Let the whole army hold its ground, with the archers one step behind the spears: they step forward, shoot and come back.'); }
    if (!T.total) T.total = foes.length + reserve;
    const left = foes.length + (T.fresh ? 0 : reserve);
    // both sides hold something back: a second line of Ghurid horse, and the clans that come late to the king's side
    if (!T.fresh && !T.broken && (T.rush || T.stage >= 3 || (T.stage && foes.length < (T.total - reserve) * 0.55))) {
      T.fresh = g.time; for (const [type, q] of [['ghuridlancer', T.rush ? 15 : 10], ['ghuridarcher', T.rush ? 9 : 6]]) for (const u of put(g, type, 1, O + 10, O + 10 + (type === 'ghuridarcher' ? 5 : 0), n(q), 5)) u.line = 0;
      say('A second line of Ghurid horsemen is coming down from the north!', true); g.events.push({ type: 'land', x: O + 12, y: O + 12 });
    }
    // after the second line the rest of the host comes up, one body after another
    if (T.fresh && !T.broken && more && g.time > (T.bodyAt || T.fresh) + 115 && (foes.length < n(BODIES[0].at) || g.time > (T.bodyAt || T.fresh) + 170)) {
      const B = BODIES[T.body || 0]; T.body = (T.body || 0) + 1; T.bodyAt = g.time; for (const [type, q] of B.men) for (const u of put(g, type, 1, O + 10, O + 10 + (type === 'ghuridarcher' ? 5 : 0), n(q * (g.difficulty === 'hard' ? 0.5 : 1)), 6)) { u.line = 0; u.body = 1; }
      T.total += B.men.reduce((a, [, q]) => a + n(q * (g.difficulty === 'hard' ? 0.5 : 1)), 0); say(B.say, true); g.events.push({ type: 'land', x: O + 12, y: O + 12 });
    }
    const line = men.filter((u) => u.type !== 'villager'); if (!T.led && (line.some((u) => u.holds) || led(g))) T.led = 1; // the king's men have had an order
    // most of the king's men are over the stream bed before the Ghurids have charged: they do not wait their turn, but close in from all sides
    const over = (q) => line.filter((u) => u.x + u.y < FIELD.x + FIELD.y - q).length; if (!T.warned && !T.rush && T.stage < 3 && g.time < 110 && T.led && over(11) > line.length * 0.2) { T.warned = g.time; say('Back into the line! Whoever goes over the stream bed now is surrounded from both sides.', true); }
    if (!T.rush && T.stage < 3 && g.time < 110 && T.led && T.warned && g.time > T.warned + 9 && over(20) > line.length * 0.4) {
      T.rush = true; T.stage = 4; say('The line went forward too early! The other clans are not here yet, and the enemy comes from both sides.', true);
    }
    // before the first order the men stand where they are and strike only who comes to them
    if (!T.led && !T.free) for (const u of line) { if (!u.firm) { u.firm = 1; u.minded = 1; } } else if (!T.free) { T.free = 1; for (const u of mine(g, 0)) if (u.minded) { delete u.minded; if (!u.holds) delete u.firm; } }
    if (T.fresh && !T.clans && g.time > Math.max(T.fresh + 20, 150)) {
      T.clans = true; const came = [...put(g, 'rajput', 0, O + 58, O + 58, 7, 4), ...put(g, 'spearman', 0, O + 60, O + 62, 6, 3), ...put(g, 'elephant', 0, O + 62, O + 58)];
      for (const u of came) u.late = 1; g.cmdMove(came, FIELD.x + 3, FIELD.y + 3, true); say('Horns behind us: the last of the clans have reached the field.');
    }
    const near = (u, list) => { let b = null, bd = 1e9; for (const e of list) { const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < bd) { bd = d; b = e; } } return [b, bd]; };

    // who has been let loose: the archers, the lancers of one wing, then the other, then the ruler with his guard; whoever is attacked fights back
    const met = foes.some((u) => u.lastHit && u.line);
    if (T.stage === 0 && g.time > 14) { T.stage = 1; say('Their horse archers are coming. Hold the line here: the other clans are still on the road, and whoever goes forward now fights alone.', true); }
    if (T.stage === 1 && (g.time > 85 || met)) { T.stage = 2; T.next = g.time + 45; say('Now the lancers of their left wing charge! Let them come to the spears, and take them from the side with the horsemen.', true); }
    if (T.stage === 2 && g.time > T.next) { T.stage = 3; T.next = g.time + 60; say('And here comes the other wing.', true); }
    if (T.stage === 3 && (g.time > T.next || left < T.total * 0.45 || (sultan && sultan.lastHit))) { T.stage = 4; say(T.rai ? 'Sultan Muhammad of Ghor himself rides at Govind Rai. Wound him, and his army will break.' : 'Sultan Muhammad of Ghor himself is charging. Wound him, and his army will break.', true); }

    // his guard keeps the worst from him until most of his men are down
    const guarded = BODIES.length > (T.body || 0) || left > T.total * (T.rush ? 0.12 : 0.4); // who charges too early meets them all, and nobody leaves the ruler's side
    if (sultan && (guarded || !T.led || !(T.back || T.rush)) && !T.broken && (sultan.fled || sultan.hp < sultan.maxHp * 0.5)) { sultan.fled = false; sultan.hp = sultan.maxHp * 0.5; if (guarded && !T.shield) { T.shield = true; say('Sultan Muhammad of Ghor is hard pressed, but his army still stands. Beat it too.'); } }
    if (T.shield === true && !guarded) { T.shield = 2; if (sultan && sultan.downed === undefined) say('His guard is beaten. Now go for Sultan Muhammad of Ghor!'); }
    // then he rides back over the stream to gather his men. Whoever only stands and waits gets a new line of riders every time, each larger than the last
    if (sultan && !sultan.fled && !T.broken && (!T.rush || !T.led) && !guarded && !T.body && !T.back && T.stage > 3 && sultan.downed === undefined && sultan.hp <= sultan.maxHp * 0.5) { T.back = g.time; T.turns = (T.turns || 0) + 1; for (const u of foes) { u.order = null; g.cmdMove([u], GHUR.x + (u.id % 5) - 2, GHUR.y + (u.id % 4) - 2, false); } say('Sultan Muhammad of Ghor rides back over the stream to gather his men. After him with your riders, before new ones reach him!', true); g.events.push({ type: 'land', x: GHUR.x, y: GHUR.y }); }
    if (sultan && sultan.downed !== undefined && !guarded && T.led && !T.body && !T.back && T.stage > 3) T.back = g.time; // he has been carried off already: nobody gathers his men again
    if (T.back && sultan && !sultan.fled && !T.broken) {
      if (g.time < T.back + 9) { sultan.hp = Math.max(sultan.hp, sultan.maxHp * 0.42); for (const u of men) if (u.order && u.order.auto) { u.order = null; u.path = null; } } // his men ride between, and nobody follows him unasked
      if (g.time > T.back + GATHER) { T.back = 0; sultan.hp = Math.max(sultan.hp, sultan.maxHp * 0.85); for (const [type, q] of [['ghuridlancer', 14 + 8 * T.turns], ['ghuridarcher', 6 + 4 * T.turns]]) for (const u of put(g, type, 1, O + 10, O + 10 + (type === 'ghuridarcher' ? 5 : 0), n(q), 6)) u.line = 0; T.total = mine(g, 1).filter((u) => !u.fled).length; T.shield = false; say('Nobody has disturbed him, and new riders have come. Now they all charge again!', true); }
    }

    const rai = mine(g, 0, 'govindrai').filter((u) => !u.fled)[0];
    if (!T.broken) for (const u of foes) {
      if (u.line >= T.stage && !u.lastHit) continue;
      // while more of his host is still on the road, the ruler waits on his own side of the stream and comes on with the last of them
      if (u.type === 'muizz' && T.fresh && (T.body || 0) < BODIES.length) { if (Math.hypot(u.x - GHUR.x, u.y - GHUR.y) > 5 && (!u.order || u.order.t === 'attack')) g.cmdMove([u], GHUR.x, GHUR.y, false); continue; }
      const [foe, d] = near(u, u.body && men.length > 6 ? men.filter((m) => m !== king) : men); // the later bodies fight the army, not the one man behind it
      if (!foe) continue;
      if (T.back && (d > 9 || g.time < T.back + 9)) { if (!u.order && Math.hypot(u.x - GHUR.x, u.y - GHUR.y) > 5) g.cmdMove([u], GHUR.x + (u.id % 5) - 2, GHUR.y + (u.id % 4) - 2, false); continue; }
      if (u.type === 'ghuridarcher') { // shoot, and ride off when anyone comes close
        if (u.away && g.time < u.away) continue;
        const [chaser, cd] = near(u, men.filter((m) => m.def.range < 2));
        if (chaser && cd < 2.6 && !(u.rest && g.time < u.rest)) {
          const L = Math.max(0.1, cd), x = Math.max(O + 5, Math.min(O + 66, u.x + ((u.x - chaser.x) / L) * 6)), y = Math.max(O + 5, Math.min(O + 66, u.y + ((u.y - chaser.y) / L) * 6));
          g.cmdMove([u], x, y, false); u.away = g.time + 2; u.rest = g.time + 6.5;
        } else if (!u.order || u.order.t === 'move') g.cmdAttack([u], foe);
      } else if (!u.order) {
        const aim = u.type === 'muizz' && rai ? rai : foe;
        if (d > 13) g.cmdMove([u], aim.x, aim.y, true); else g.cmdAttack([u], u.type === 'muizz' && rai && Math.hypot(rai.x - u.x, rai.y - u.y) < 9 ? rai : foe);
      }
    }

    // Govind Rai was wounded here but lived
    const hurt = mine(g, 0, 'govindrai').find((u) => u.fled);
    if (hurt) {
      if (T.rai) { T.rai = false; hurt.gone = g.time + 16; say(`${/lancer|muizz/.test(hurt.by || '') ? 'Govind Rai is struck in the face by a lance!' : /archer/.test(hurt.by || '') ? 'Govind Rai is hit by an arrow!' : 'Govind Rai is wounded!'} His driver turns the elephant away.`, true); }
      if (g.time > hurt.gone) { hurt.dead = true; g.players[0].pop -= hurt.def.pop; } else g.cmdMove([hurt], O + 66, O + 66, false);
    }
    if (T.body && sultan && !sultan.fled && !T.broken && !guarded && foes.length <= 6) sultan.fled = true; // nobody is left to ride beside him
    // the ruler is wounded, a young soldier takes his reins, and the army breaks
    if (sultan && sultan.fled && !T.broken) {
      T.broken = g.time; say('Sultan Muhammad of Ghor is wounded in the arm! A young soldier leads him away. The Ghurids are running!');
      for (const u of mine(g, 1)) { u.line = 9; g.cmdMove([u], O + 7 + g.rnd() * 5, O + 7 + g.rnd() * 5, false); }
    }
    if (T.broken) for (const u of mine(g, 1)) if (!u.order || (u.x < O + 13 && u.y < O + 13)) { u.dead = true; g.players[1].pop -= u.def.pop; }

    hero(g, 'prithviraj', 'Prithviraj Chauhan');
    mend(g);
    if (!king) g.over = 'defeat';
    else if ((T.broken && g.time > T.broken + 9) || (!foes.length && T.fresh && (T.body || 0) >= BODIES.length)) g.over = 'victory';
  },

  rings: (g) => mine(g, 1, 'muizz').filter((u) => !u.fled && !g.task.broken && (g.task.back || g.shown(u))).map((u) => ({ x: u.x, y: u.y, r: 2, bad: true, name: 'Sultan Muhammad of Ghor' })), // who has to be wounded; also out of sight, when he has ridden back over the stream

  tasks(g) {
    const king = mine(g, 0, 'prithviraj')[0], sultan = mine(g, 1, 'muizz')[0], foes = mine(g, 1).filter((u) => !u.fled).length;
    return [
      g.task.broken ? 'The Ghurids are fleeing' : g.task.stage < 4 ? 'Hold the ground until Sultan Muhammad of Ghor charges himself' : `Wound Sultan Muhammad of Ghor${sultan ? ` (${Math.round((Math.max(0, sultan.hp / sultan.maxHp - 0.25) / 0.75) * 100)}%)` : ''}`,
      ...(g.task.back && !g.task.broken ? [{ text: `Ride after him: new riders in ${clock(Math.max(0, g.task.back + GATHER - g.time))}`, bad: true }] : []),
      `Keep Prithviraj Chauhan safe${health(king)}`,
      `Ghurids left on the field: ${foes}`,
    ];
  },

  truth: '<b>What happened in 1191:</b> the Ghurid horsemen were driven back on three sides. The chronicler Minhaj writes that their ruler broke two of Govind Rai’s teeth with a lance and was badly wounded in the arm by a javelin in return. A young soldier led his horse away, or he would have been taken. Prithviraj Chauhan did not ride after him. He turned to win back the fort of Tabarhind instead. A year later Muhammad of Ghor came again with a larger army and won on the same field, and the Chauhan kingdom fell. No reliable numbers survive from either battle.',
  ending(g) {
    return g.over === 'victory' ? ['The field is won', `The Ghurids rode for the hills. ${g.stats[0].lost} men of Ajmer and ${g.stats[1].lost} of theirs were dead.`] : ['Prithviraj Chauhan is wounded and carried away', 'Without its king the Rajput line came apart, clan by clan.'];
  },
};
