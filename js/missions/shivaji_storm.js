// Shivaji, the second part: The Storm. Purandar once more (1665). Facts and sources: docs/campaigns.md, section 6.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, inside, alive, atLeast, manned, unmanned } from './kit.js';
import { many, far, know, mapped, ping, calm, go, near } from './pratap_land.js';
import { begin, tiles, ramparts, hillstone, homes, tough } from './shivaji_land.js';
import hill from '../lands/purandar1665.js';

// ================================================================ Purandar again, 31 March to 11 June 1665
// The measured hill of chapter 1, now with the ridge that joins the two forts: Vajragad on its peak in the north-east, and the way along the crest from there to the wall of Purandar. docs/places/purandar1665.md
const Z = (v) => 55 + (v - 36) * 1.3, cell = ([x, y]) => tiles([Z(x), Z(y)]); // the land is larger than it was first drawn: places written in the old tiles
const M = hill.marks, FORT = tiles(M.Fort), GATE = cell([39, 54]), TENTS = cell([50, 3]), SADDLE = tiles(M.Saddle), END = 540, DAYS = 73; // the siege, and its days from 31 March to 11 June
const SMALL = { x0: O + 71, y0: O + 33, x1: O + 82, y1: O + 43 }, HEART = { x: O + 77, y: O + 38.5 };
const FIRST = [[50, 10.5], [53, 9.5], [56, 10.5]], THEN = [[35, 47.5], [41, 47], [46, 47.8]], NEAR = [[33, 54], [42, 54], [44.5, 54]]; // where the guns stand before the small fort and before the great one; the pieces of wall they aim at then
const DUMB = 110, NAILING = 4, DAZED = 15; // seconds for which a nailed gun is silent; that it takes to nail one; and for which the guards run about after the great sortie
const least = (g) => Math.ceil(g.task.n / (g.difficulty === 'easy' ? 3.3 : 5)); // so many must be left to hold the wall
const day = (g) => Math.min(DAYS, 1 + Math.floor(g.time / END * DAYS));

export const purandar1665 = {
  names: ['Marathas', 'Mughals'], flags: ['maratha', 'mughal'], nobuild: true, notrain: true, weather: 'hot',
  village: { standard: { war: { tire: 400, camp: 0.13, least: 5, most: 16, more: 0.24 } }, hall: 'own', folk: [], guard: 0.6, most: 85, foe: 'Diler Khan', raises: { town: ['villager'], barracks: ['mavala', 'matchlockman'], range: ['archer'] } },
  land: hill.with({ sights: [['well', 60.5, 89.4], ['haystack', 66.4, 86.5], ['neem_1', 66.5, 89.5], ['mango_2', 47.4, 85.5], ['tuft1', 50.4, 85.4], ['tuft2', 63.5, 86.5], ['shrub', 55.5, 89.6]], woods: 'hills', starts: [M.Fort, M.Camp], soil: [1.1, 0.9, 0.76], keep: () => true }),
  story: 'This was the hill where it had begun. Then a few heaps of stones had been enough. Now <b>Mirza Raja Jai Singh</b> of Amber had come for the emperor: a Rajput prince of more than fifty, who had led armies since his youth and did not lose his patience. With him were the Afghan <b>Diler Khan</b> and heavy guns. The fort was in the hands of <b>Murarbaji Deshpande</b>. The enemy would take the small fort, Vajragad, first. From there they could bring the guns to the wall of Purandar. Shivaji Maharaj was writing to the Mirza Raja. Every day that the fort held gave his words more weight.',
  hint: 'Gather, build and train soldiers first. Hold Vajragad as long as you can. When their guns are near the wall, attack them once with Murarbaji Deshpande.',
  truth: '<b>What happened at Purandar in 1665:</b> Mirza Raja Jai Singh began the siege on 31 March with an army of 12,000 to 14,000 men. Vajragad fell in the middle of April. Then the guns were turned on the walls of Purandar. Every attempt to help the fort was beaten off. Murarbaji Deshpande led 700 men out against Diler Khan and was killed; one account gives the day as 16 May, and says that it was an arrow of Diler Khan himself. The men in the fort did not give up, but many had died, and no help could reach them. To save them, Shivaji Maharaj went to the Mirza Raja’s camp. By the treaty of 11 June 1665 he gave up 23 forts, Purandar among them, and kept twelve; he promised to serve the emperor and to send his son Sambhaji Maharaj to the Mughal army. Then the siege was lifted, and 7,000 people walked out of the fort, 4,000 of them soldiers. The historian Jadunath Sarkar writes that the Mirza Raja spared his prisoners and rewarded those who had fought bravely. It was a defeat, and a hard peace. It was not a war of one faith against another: a Rajput prince commanded the emperor’s army, an Afghan led its attack, and Marathas had joined them. That Murarbaji Deshpande’s men ran out to the guns, and where the guns stood, is our idea.',

  setup(g) {
    begin(g, { wave: 0, next: 34, said: 0, small: 1, gone: 0, lost: 0, sortie: 0, n: 0 }); know(g, (x, y) => hill.open(x, y) / 3);
    clear(g, (e) => far(e, FORT) < 11 || far(e, HEART) < 11 || far(e, TENTS) < 6 || [...FIRST, ...THEN].some((p) => far(e, cell(p)) < 4) || (e.x > O + 47 && e.x < O + 73 && e.y > O + 61 && e.y < O + 78) || hill.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2));
    fort(g, { ...SMALL, owner: 0, gates: [['s', 4]] }); ramparts(g, hill); calm(raise(g, 'town', 0, Math.round(FORT.x) - 4, Math.round(FORT.y) - 1)).style = 2; calm(raise(g, 'storehouse', 0, Math.round(FORT.x) + 8, Math.round(FORT.y))); calm(raise(g, 'house', 0, O + 78, O + 35));
    for (const [x, y] of [[-3, -2], [1, -4], [0, 0]]) calm(raise(g, 'camp', 1, Math.round(TENTS.x) + x, Math.round(TENTS.y) + y));
    FIRST.forEach(([x, y], k) => {
      const at = cell([x, y]), [gun] = put(g, 'siegegun', 1, at.x, at.y); Object.assign(gun, { fled: true, gun: k + 1, post: { x: gun.x, y: gun.y }, dir: 0 }); // fled: it cannot be broken, only nailed up
      for (const u of station([...put(g, 'swordsman', 1, at.x, at.y - 1, many(g, 3), 3), ...put(g, 'matchlockman', 1, at.x + 1, at.y - 2, many(g, 1), 2)])) u.crew = k + 1;
    });
    put(g, 'murarbaji', 0, GATE.x, GATE.y + 2); put(g, 'mavala', 0, GATE.x, GATE.y + 3, 22, 6); put(g, 'archer', 0, GATE.x - 5, GATE.y + 2, 6, 3); put(g, 'matchlockman', 0, GATE.x + 3, GATE.y + 2, 6, 3);
    for (const u of [...put(g, 'mavala', 0, HEART.x - 1, HEART.y - 1, 10, 5), ...put(g, 'archer', 0, HEART.x - 1, HEART.y + 1, 4, 4)]) u.vajra = 1;
    g.task.n = soldiers(g, 0).length; g.task.wall = g.active.filter((e) => e.type === 'wall' && e.y > O + 73).length; mapped(g);
    hillstone(g); homes(g, [['cistern', 47, 87], ['house', 47, 81], ['house', 62, 88], ['house', 65, 87]]);
  },

  judge(g) {
    tough(g, 1.15);
    const T = g.task, B = hero(g, 'murarbaji', 'Murarbaji Deshpande', true), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60;
    const guns = mine(g, 1, 'siegegun'), dazed = T.sortie && g.time < T.sortie + DAZED;
    if (!T.said && g.time > 11) { T.said = 1; say(g, 'They begin with Vajragad, the small fort. Whoever has it has a road for his guns to our wall.'); }

    // Vajragad: lost when only the enemy stands in it, or when nobody of yours is left there
    if (T.small) {
      const own = us.filter((u) => far(u, HEART) < 11).length, other = foes.filter((u) => inside(SMALL, u)).length; T.gone = !own || (other && own < 2) ? T.gone + dt : 0;
      if (T.gone > 5) {
        T.small = 0; T.fell = g.time; T.next = Math.max(T.next, g.time + 48); ping(g, HEART);
        for (const w of g.ents) if (!w.dead && w.owner === 0 && w.kind === 'building' && w.x > SMALL.x0 - 1 && w.y < SMALL.y1 + 2 && w.type !== 'house') w.fled = true;
        guns.forEach((u, k) => { const at = cell(THEN[k]); u.order = null; u.post = at; }); for (const u of foes) if (u.crew) { const at = cell(THEN[u.crew - 1]); u.post = { x: at.x - 1.5 + u.id % 4, y: at.y - 1.5 - u.id % 2 }; u.order = null; }
        say(g, `Vajragad is lost on day ${day(g)}. They are bringing the guns to our wall. Everybody into the great fort!`, true);
      }
    }

    // the guns
    const crew = (u) => near(g, 1, u, 3.2).filter((v) => v.type !== 'dilerkhan').length;
    let fresh = 0; for (const u of guns) {
      if (far(u, u.post) > (T.set && near(g, 0, u, 2.6).length ? 4 : 1.8)) { if (!u.order || u.order.t !== 'move') g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (!T.small && !T.set) { T.set = 1; ping(g, u); say(g, 'The first gun stands at our wall, and its men sleep beside it. We can surprise them, but only once.', true); }
      const by = near(g, 0, u, 2.6).length, nailed = u.nailed && g.time < u.nailed;
      u.nail = by >= 2 && !nailed && (dazed || crew(u) < 2) ? (u.nail || 0) + dt : 0;
      if (u.nail > NAILING) { u.nailed = g.time + DUMB; u.nail = 0; T.nails = (T.nails || 0) + 1; if (T.nails === 2) { T.next = Math.max(T.next, g.time + 85); } ping(g, u); fresh++; }
      if (nailed || by) { u.order = null; u.cooldown = Math.max(u.cooldown, 1.5); continue; }
      const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id); if (t && !t.dead && t.kind === 'building') continue;
      let best = null, bd = u.def.range; for (const w of g.active) if (w.owner === 0 && !w.dead && !(w.fled && T.small === 0 && w.y < SMALL.y1 + 2) && w.kind === 'building' && (w.type === 'wall' || w.def.door) && (T.small ? w.y < SMALL.y0 + 1.5 : NEAR.some((p) => far(w, cell(p)) < 3.5))) { const d = g.dist(u, w); if (d < bd) { bd = d; best = w; } }
      if (best) g.cmdAttack([u], best); else g.cmdStop([u]);
    }
    if (fresh) { const n = guns.filter((v) => v.nailed > g.time).length; say(g, n > 2 ? 'No gun can fire now! For a while nobody will attack. Back behind the wall!' : n > 1 ? 'The second gun cannot fire now! For a while they will not dare to attack.' : 'A nail in the small hole where it is lit, and the gun cannot fire!'); }

    // Diler Khan comes with the guns
    if (T.set && !T.khan) { T.khan = 1; const at = cell([47, 41]); for (const u of station([...put(g, 'dilerkhan', 1, at.x, at.y), ...put(g, 'mughalhorse', 1, at.x, at.y + 1, many(g, 3), 3)])) u.guard = 1; }
    if (dazed) for (const u of foes) if (u.crew || u.guard) { u.order = null; u.cooldown = Math.max(u.cooldown, 1); }
    if (T.sortie && !T.rode && g.time > T.sortie + 26) { // Jai Singh's son answers
      T.rode = 1; const at = SADDLE; for (const u of put(g, 'rajput', 1, at.x, at.y, many(g, 9), 5)) u.ride = 1; ping(g, at); say(g, 'Kirat Singh, the son of Mirza Raja Jai Singh, comes down with his Rajputs. Back through the gate!', true);
    }
    const out = us.filter((u) => u.y < O + 73 && u.y > O + 55 && !(u.vajra && g.time < (T.fell || 1e9) + 50)); // those before the wall
    if (!T.sortie) { T.bold = out.length > 7 ? (T.bold || 0) + dt : 0; if (T.bold > 6 && g.time > (T.again || 0)) { T.again = g.time + 40; const at = SADDLE; for (const u of put(g, 'rajput', 1, at.x, at.y, many(g, 12), 5)) u.ride = 1; ping(g, at); say(g, 'Kirat Singh was waiting for that. His Rajputs are upon us! Back behind the wall!', true); } }
    const riders = foes.filter((u) => u.ride); if (out.length) hunt(g, riders, B && out.includes(B) ? B : out[0], 14); else for (const u of riders) { if (far(u, SADDLE) < 5) leave(g, u); else go(g, [u], SADDLE); }
    if (!dazed) { const K = foes.find((u) => u.type === 'dilerkhan'); if (K && B && far(K, B) < 11 && out.includes(B)) hunt(g, [K], B, 12); }

    for (const K of mine(g, 1, 'dilerkhan')) if (K.fled) { if (!K.gone) { K.gone = 1; say(g, 'Diler Khan is hit, and his men lead him away.'); } if (far(K, SADDLE) < 4) leave(g, K); else go(g, [K], SADDLE); }

    // the storms
    if (g.time > T.next && g.time < END - 28) {
      const gaps = Math.max(0, T.wall - g.active.filter((e) => e.type === 'wall' && !e.dead && e.owner === 0 && e.y > O + 73).length); // the more of the wall lies in the ditch, the more men can come at once
      const help = !T.small && !T.help && g.time > END * 0.6, n = T.small ? 6 + T.wave * 2.4 : (g.difficulty === 'hard' ? 4.6 : 5.1) + (T.sortie || g.time < END * 0.5 ? 0 : 3) + gaps * ({ easy: 2.8, hard: 1.3 }[g.difficulty] || 1.35), at = T.small ? cell([53, 6]) : SADDLE; T.next = g.time + (T.small ? 34 : 58); // nobody has troubled their guns: more men are free for the storm
      if (help) { T.help = 1; say(g, 'The Maharaj’s riders came in the night but could not reach us. The enemy is tired, and nobody attacks today.'); }
      else {
        T.wave++; for (const [type, share] of [['swordsman', 0.6], ['spearman', 0.2], ['matchlockman', 0.2]]) for (const u of put(g, type, 1, at.x, at.y, many(g, n * share), 4)) u.storm = 1;
        if (T.sortie) for (const u of guns) if (crew(u) < 2) for (const v of put(g, 'swordsman', 1, at.x, at.y, many(g, 2), 2)) { v.crew = u.gun; v.post = { x: u.post.x - 1 + v.id % 3, y: u.post.y - 1.5 }; }
        ping(g, at); say(g, T.small ? 'They climb towards Vajragad!' : g.active.some((e) => e.type === 'wall' && !e.dead && e.owner === 0 && NEAR.some((p) => far(e, cell(p)) < 1)) ? 'Their soldiers come along the ridge to the wall.' : 'They come into the gap!', true);
      }
    }
    const small = T.small && us.find((u) => inside(SMALL, u)); hunt(g, foes.filter((u) => u.storm), small || null, 14); guard(g, foes.filter((u) => (u.crew || u.guard) && !dazed), 8);
    for (const u of us) if (T.small && u.vajra && u.order?.auto && !u.def.projectile && !inside(SMALL, u)) g.cmdMove([u], HEART.x - 2 + u.id % 4, HEART.y - 1 + u.id % 3, false);
    for (const u of us) if (u.order?.auto && !u.def.projectile && u.y < O + 75 && u.y > O + 50 && !(T.sortie && g.time < T.sortie + 40)) g.cmdMove([u], GATE.x - 1 + u.id % 4, GATE.y + 3 + u.id % 3, false); // nobody runs after them of his own accord
    for (const u of us) if (far(u, FORT) < 8 && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // water, and a roof

    if (!B && !T.alone) { T.alone = g.time; say(g, 'Murarbaji Deshpande is wounded and carried away. Nobody opens the gate. The soldiers of the fort fight on without him.', true); }
    const theirs = near(g, 1, FORT, 5).length > 2 && !near(g, 0, FORT, 7).length; T.lost = theirs ? T.lost + dt : 0; mend(g);
    if (T.lost > 12) { T.end = 'heart'; g.over = 'defeat'; } else if (us.length < least(g)) { T.end = 'spent'; g.over = 'defeat'; } else if (manned(g, foes.filter((u) => u.storm)) && g.time > END) { T.end = T.alone ? 'without' : 'terms'; g.over = 'victory'; } else if (g.time > END) unmanned(g, 'the fort');
  },

  acts(g) { const T = g.task, B = mine(g, 0, 'murarbaji')[0]; return !T.sortie && T.set && B && near(g, 0, B, 8).length >= 13 ? [{ key: 'sortie', label: 'The great attack' }] : []; },
  act(g, key) {
    const T = g.task; if (key !== 'sortie' || !purandar1665.acts(g).length) return; T.sortie = g.time; const B = mine(g, 0, 'murarbaji')[0];
    say(g, 'The gate flies open. For a few breaths nobody in their trenches knows what is happening. To the guns!'); g.events.push({ type: 'collapse', x: GATE.x, y: GATE.y - 1, owner: 0, size: 1 });
    for (const u of near(g, 0, B, 8)) if (!u.def.projectile) { const at = cell(THEN[u.def.hero ? 1 : u.id % 3]); g.cmdMove([u], at.x, at.y + 1, false); }
  },

  tasks(g) {
    const T = g.task, B = mine(g, 0, 'murarbaji')[0], us = soldiers(g, 0).length, guns = mine(g, 1, 'siegegun'), dumb = guns.filter((u) => u.nailed > g.time), out = [{ text: `Hold Purandar until there is peace: day ${day(g)} of ${DAYS}`, bar: Math.min(1, g.time / END) }];
    if (T.small) out.push('Vajragad stands: hold it as long as you can'); else out.push(T.set ? (dumb.length ? `${dumb.length} of 3 guns silenced. They fire again in ${clock(Math.max(0, Math.min(...dumb.map((u) => u.nailed)) - g.time))}` : 'The guns fire at the wall') : 'Vajragad is lost. The guns are on their way');
    const nail = guns.find((u) => u.nail > 0); if (nail) out.push({ text: 'Silencing the gun', bar: nail.nail / NAILING });
    if (!T.sortie && T.set && B) out.push('The great attack: only once, with 12 men round Murarbaji Deshpande');
    out.push(`Your men: ${us}. You need at least ${least(g)}`, B ? { text: `Murarbaji Deshpande${health(B)}`, bar: B.hp / B.maxHp } : 'Murarbaji Deshpande is wounded'); return out;
  },
  risks: (g) => [g.task.lost > 0 && { text: `They hold the fort ${Math.floor(g.task.lost)} of 12`, bad: true, more: true }, atLeast(soldiers(g, 0).length, least(g)), alive('Murarbaji Deshpande', mine(g, 0, 'murarbaji')[0])],

  ending(g) {
    const n = soldiers(g, 0).length;
    if (g.over === 'victory') return ['There is peace', g.task.alone ? `Shivaji Maharaj and Mirza Raja Jai Singh had made peace. ${n} men still stood at the wall, and Murarbaji Deshpande had been carried in wounded.` : `Shivaji Maharaj and Mirza Raja Jai Singh had made peace. Murarbaji Deshpande and ${n - 1} men still stood at the wall.`];
    return { heart: ['Purandar has fallen', 'The fort fell before Shivaji Maharaj could make peace. Now the enemy would ask for much more.'] }[g.task.end] || ['The wall is empty', 'Too few were left to hold the wall, and the gate was opened. Now peace would cost Shivaji Maharaj more.'];
  },
};
