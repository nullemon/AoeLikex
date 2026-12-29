// The campaign of Porus. Facts and sources: docs/eras.md and docs/campaigns.md.
import { O, put, raise, mend, mine, clock, alive, hero, health } from './kit.js';
import { rich } from './riches.js';
import country from '../lands/hydaspes.js';

// The real ground from Haranpur to Jalalpur, north at the top: what is known, disputed and guessed stands in docs/places/hydaspes.md.
const at = (name) => ({ x: O + Math.round(country.marks[name][0]), y: O + Math.round(country.marks[name][1]) });
const UPSTREAM = at('Upper'), MIDDLE = at('Middle'), OPPOSITE = at('Lower'), LINE = { x: O + 44, y: O + 55 }; // LINE: where the king's army is drawn up
const [HX, HY] = country.marks.Hall.map(Math.round), [FX, FY] = country.marks.Field;
const LAND = rich(country, {
  spots: [['berry', HX + 8, HY - 8, 6], ['berry', HX - 9, HY + 7, 5], ['stone', HX + 11, HY - 2, 4], ['iron', HX + 1, HY + 12, 4], ['tree', HX + 12, HY + 6, 28], ['tree', HX - 8, HY + 13, 22],
    ['stone', 66, 48, 5], ['iron', 72, 40, 5], ['berry', 58, 40, 5], ['stone', 30, 84, 5], ['iron', 22, 80, 4], ['berry', 70, 22, 5], ['stone', 4, 20, 5], ['iron', -6, 36, 5], ['berry', 2, 48, 5]],
  bare: [[HX, HY, 9], [44, 55, 8], [FX, FY, 9], [...country.marks.Upper, 6], [...country.marks.Middle, 6], [...country.marks.Lower, 6], [...country.marks.Prince, 5], [12, 54, 7]],
  also: {
    starts: [[HX, HY], [12, 53]], inland: true,
    woods: 'plains', earth: (x, y) => country.earth(x, y) || Math.hypot(x - FX, y - FY) < 6 + 3 * Math.sin(Math.atan2(y - FY, x - FX) * 3), // Porus chose sand, where his horses and elephants stood firm
  },
});
// when, where, who, and what the player is told
const LANDINGS = [
  { t: 95, at: UPSTREAM, men: { companion: 4 }, say: 'Horsemen on our bank! King Alexander has crossed upstream in the storm. The prince and his chariots are nearest.' },
  { t: 170, at: UPSTREAM, men: { alexander: 1, companion: 4, phalangite: 6 }, say: 'King Alexander himself is ashore with his Companions and the long pikes. Draw up the elephants.' },
  { t: 330, at: MIDDLE, men: { phalangite: 7, companion: 3, archer: 4 }, say: 'General Meleager is crossing in the middle, between the island and the camp, with the hired Greeks.' },
  { t: 480, at: UPSTREAM, men: { phalangite: 8, archer: 4 }, say: 'The rest of the phalanx is coming down along the bank. Do not send elephants alone against the front of the pikes.' },
  { t: 640, at: OPPOSITE, men: { phalangite: 5, companion: 6, spearman: 5, archer: 4 }, last: true, say: 'General Craterus and King Ambhi of Taxila are crossing in front of the camp. This is their last attack.' },
];
// Craterus had his orders: if Porus takes all his elephants away from the bank, cross at once. Then these come early, and are missing from the last landing.
const EARLY = { phalangite: 4, companion: 3 };
// what the scouts see before the first landing
const SCOUTS = [
  { t: 4, say: 'Rain and thunder hide every sound from the river. The king’s son watches the upper ford with only two chariots. Send him spearmen and archers now!', look: UPSTREAM },
  { t: 32, say: 'Fires and trumpets across from the camp: General Craterus makes a great show of crossing. He has done so every night.' },
  { t: 62, say: 'Hold the camp, keep King Porus safe, and leave some elephants at the ford, or General Craterus will cross.', look: UPSTREAM },
];
const HARD = { easy: 0.6, standard: 0.8, hard: 1 };

export const hydaspes = {
  names: ['Paurava', 'Macedon'], flags: ['paurava', 'macedon'],
  land: LAND,
  story: 'Alexander of Macedon had come over the mountains, and most kings on his road had bowed. <b>King Porus</b> of the Pauravas did not. He held the east bank of the Hydaspes, today’s Jhelum, with elephants and chariots. The river was high and a storm was breaking. Alexander’s camp fires burned on the other bank, but a night’s march upstream the river bends round a wooded headland, with an island before it. Nobody knows today exactly where this was: the land here is the one around Jalalpur and Haranpur, which many hold to be the place and others doubt.',
  lastAge: 2, // 326 and 261 BCE: no granite forts, no Rajputs, no matchlocks
  // The camp was a village from the first day: now only a guard stands before it, and the army is trained while the storm hides the river (js/missions/village.js).
  village: { at: [HX, HY], hall: false, yards: [], nodes: [], villagers: 3, res: { food: 600, wood: 450, stone: 250, iron: 250 }, guard: 0.4, keep: ['chariot'], grace: 180, most: 75, camp: { weakens: 1 }, foe: 'King Alexander' },
  hint: 'Set the villagers to work and train spearmen and archers while the storm hides the river. Hold the camp and leave some elephants at the ford. General Craterus crosses as soon as they are gone.',

  setup(g) {
    const s = g.map.starts[0];
    g.task = { next: 0, last: false, prince: true, told: 0 };
    Object.assign(g.players[0].res, { food: 500, wood: 450, stone: 250, iron: 220 });
    g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
    for (const [type, x, y] of [['house', 7, -3], ['house', 7, 0], ['house', 7, 3], ['house', -4, 7], ['house', -1, 7], ['house', 2, 7], ['house', 5, 7], ['house', 8, 6], ['barracks', -8, 1], ['range', 1, -8], ['stable', -8, 6], ['elephantpen', -7, -7], ['storehouse', 4, -5], ['farm', 3, 3]]) raise(g, type, 0, s.x + x, s.y + y);
    put(g, 'villager', 0, s.x + 3, s.y + 2, 7);
    const f = LINE, son = at('Prince');
    put(g, 'porus', 0, f.x + 7, f.y + 4); // behind his elephants, so that a box round them does not take him too
    put(g, 'elephant', 0, f.x - 2, f.y + 3, 2, 1); put(g, 'elephant', 0, f.x + 3, f.y - 2, 2, 2);
    put(g, 'spearman', 0, f.x + 1, f.y + 2, 14); put(g, 'archer', 0, f.x + 3, f.y + 5, 12);
    put(g, 'horseman', 0, f.x - 6, f.y + 6, 3);
    put(g, 'prince', 0, son.x, son.y); put(g, 'chariot', 0, son.x + 1, son.y + 2, 2, 1);
    for (const [x, y] of [[12, 53], [16, 49], [8, 57]]) { const b = raise(g, 'camp', 1, O + x, O + y); if (b) b.fled = true; } // the camp of Craterus, out of reach
    for (const f of [UPSTREAM, MIDDLE, OPPOSITE]) for (let j = -9; j <= 9; j++) for (let i = -9; i <= 9; i++) if (i * i + j * j < 84 && g.map.inside(Math.floor(f.x) + i, Math.floor(f.y) + j)) g.players[0].explored[(Math.floor(f.y) + j) * g.map.size + Math.floor(f.x) + i] = 1; // King Porus knows the fords of his own river: whoever is told to guard them sees the water
    g.map.starts.length = 2;
  },
  // Called once a second.
  judge(g) {
    const T = g.task, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    const s = SCOUTS[T.told];
    if (s && g.time > s.t) { T.told++; say(s.say); if (s.look) g.events.push({ type: 'land', x: s.look.x, y: s.look.y }); }
    const hall = g.map.starts[0], near = (e, p) => Math.hypot(e.x - p.x, e.y - p.y) < 30;
    if (!T.early && g.time > 200 && g.time < 560 && !g.active.some((e) => !e.dead && e.owner === 0 && (e.type === 'elephant' || e.type === 'porus') && (near(e, OPPOSITE) || near(e, hall)))) {
      T.early = true;
      for (const type in EARLY) put(g, type, 1, OPPOSITE.x, OPPOSITE.y, Math.max(1, Math.round(EARLY[type] * (HARD[g.difficulty] || 1))), 5);
      say('No elephant is left near the camp, and General Craterus has seen it. His first men are in the water!', true);
      g.events.push({ type: 'land', x: OPPOSITE.x, y: OPPOSITE.y });
    }

    if (!T.boats && g.time > 604) { T.boats = 1; say('General Craterus is putting his boats into the water, straight across from the camp! Bring the whole army home to King Porus.', true); g.events.push({ type: 'land', x: OPPOSITE.x, y: OPPOSITE.y }); }
    const w = LANDINGS[T.next];
    if (w && g.time >= w.t) {
      T.next++; T.last = !!w.last;
      for (const type in w.men) {
        let n = type === 'alexander' ? 1 : Math.max(1, Math.round((w.men[type] - (w.last && T.early ? EARLY[type] || 0 : 0)) * (HARD[g.difficulty] || 1)));
        put(g, type, 1, w.at.x, w.at.y + (type === 'phalangite' ? 2 : 0), n, 5);
      }
      if (T.away) { put(g, 'alexander', 1, w.at.x, w.at.y - 1); T.away = false; }
      say(w.say, true);
      g.events.push({ type: 'land', x: w.at.x + 3, y: w.at.y + 3 });
    }

    // Alexander does not die here: when badly pressed he rides back over the ford, and comes again with the next landing.
    for (const a of mine(g, 1, 'alexander')) {
      if (!a.fled) continue;
      if (!a.told) { a.told = g.time; T.hurt = (T.hurt || 0) + 1; say(['King Alexander is wounded! His Companions close around him and pull him back to the ford.', 'King Alexander’s horse has gone down. His Companions bring him away to the ford.', 'Once more King Alexander must leave the fight, and the pikes close behind him.'][Math.min(2, T.hurt - 1)]); }
      if (Math.hypot(a.x - UPSTREAM.x, a.y - UPSTREAM.y) < 4 || g.time - a.told > 25) {
        a.dead = true; g.players[1].pop -= a.def.pop; T.away = true;
        say(LANDINGS[T.next] ? 'King Alexander is back across the river. He will come again with the next crossing.' : 'King Alexander has been carried back across the river.');
      } else if (!a.order || a.order.t !== 'move' || a.order.am) g.cmdMove([a], UPSTREAM.x, UPSTREAM.y, false);
    }
    mend(g);

    // everyone without an order goes for whatever of yours is nearest
    const idle = mine(g, 1).filter((u) => !u.order && !u.fled), foes = g.active.filter((e) => !e.dead && e.owner === 0 && e.type !== 'farm');
    for (const u of idle) {
      let best = null, bd = 1e9;
      for (const e of foes) { const d = Math.hypot(e.x - u.x, e.y - u.y) + (e.kind === 'unit' ? (e.type === 'villager' ? 5 : 0) : 7); if (d < bd) { bd = d; best = e; } }
      if (best) { if (bd > 14) g.cmdMove([u], best.x, best.y, true); else g.cmdAttack([u], best); }
    }

    const king = hero(g, 'porus', 'King Porus');
    if (T.prince && !mine(g, 0, 'prince').length) { T.prince = false; say('The prince is wounded beside his chariot, and his men carry him back.', true); }
    if (!king) { T.end = 'porus'; g.over = 'defeat'; }
    else if (!g.active.some((e) => !e.dead && e.owner === 0 && e.type === 'town')) { T.end = 'camp'; g.over = 'defeat'; }
    else if (T.last && mine(g, 1).filter((u) => !u.fled).length <= 2) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, w = LANDINGS[T.next], porus = mine(g, 0, 'porus')[0], left = mine(g, 1).filter((u) => !u.fled).length;
    return [
      `Keep King Porus safe${health(porus)}`,
      'Hold the Royal Hall',
      w ? { text: `Next crossing in ${clock(Math.max(0, w.t - g.time))}${w.last && T.boats ? ', in front of the camp' : ''}`, bad: !!(w.last && T.boats) } : `Break the last attack: ${left} left`,
    ];
  },
  risks: (g) => { const w = LANDINGS[g.task.next]; return [alive('Royal Hall', g.active.find((e) => !e.dead && e.owner === 0 && e.type === 'town')), w && { text: `Next crossing ${clock(Math.max(0, w.t - g.time))}` }]; },
  rings(g) { const T = g.task, w = LANDINGS[Math.max(0, T.next - 1)], at = T.next && mine(g, 1).some((u) => !u.fled) ? w.at : null; return [[UPSTREAM, 'Upper ford'], [MIDDLE, 'Middle ford'], [OPPOSITE, 'Ford at the camp']].map(([p, name]) => ({ x: p.x, y: p.y, r: 3, name, bad: p === at || (!!T.boats && p === OPPOSITE) })); },
  // How dark and wet it is, 0 to 1: the storm of the crossing blows over in the first minutes.
  storm(g) { return Math.max(0, Math.min(1, (260 - g.time) / 120)); },

  truth: '<b>What happened in 326 BCE:</b> King Porus lost the battle, but not his kingdom. His son was among the dead, and his chariots had stuck fast in the wet mud. He himself fought on from his elephant until he was wounded in the shoulder. Asked how he wished to be treated, he answered: in a kingly way. Alexander gave him back his realm and added a larger country to it. The Greek writers who tell us this wrote centuries later, and their numbers disagree. Where it was is disputed too: the headland at Jalalpur and the crossing at Haranpur, a night’s march apart, fit the story well, but the river has moved since, and some look for the place nearer to the town of Jhelum.',
  ending(g) {
    if (g.over === 'victory') return ['King Porus still stands', 'The last attack was spent, and King Porus still sat on his elephant before the Royal Hall. King Alexander sent a man to speak with him, one king to another.'];
    return g.task.end === 'camp' ? ['The camp is lost', 'Macedonian pikes stood around the Royal Hall.'] : ['King Porus is wounded and carried away', 'The great elephant sank to its knees. King Porus was led from the field, and the line broke.'];
  },
};
