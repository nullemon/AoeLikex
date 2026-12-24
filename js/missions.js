// Battles of the campaign. Each one lays out its own armies and decides when it is won.
// Everything that changes during a battle lives in game.task, as plain data, so that it can be saved.
// The facts and their sources are in docs/eras.md.

const put = (g, type, owner, x, y, n = 1, wide = 4) => {
  const out = [];
  for (let k = 0; k < n; k++) {
    const step = type === 'elephant' || type === 'chariot' ? 1.9 : 1, p = g.map.nearestPassable(Math.floor(x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * step), Math.floor(y + Math.floor(k / wide) * step));
    if (p) out.push(g.addUnit(type, owner, p[0] + 0.5, p[1] + 0.5));
  }
  return out;
};
const mine = (g, o, type) => g.ents.filter((e) => !e.dead && e.kind === 'unit' && e.owner === o && (!type || e.type === type));
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

const UPSTREAM = { x: 14, y: 53 }, OPPOSITE = { x: 32, y: 32 };
// when, where, who, and what the player is told
const LANDINGS = [
  { t: 95, at: UPSTREAM, men: { companion: 4 }, say: 'Horsemen on our bank! Alexander has crossed upstream in the storm. The prince and his chariots are nearest.' },
  { t: 170, at: UPSTREAM, men: { alexander: 1, companion: 4, phalangite: 6 }, say: 'Alexander himself is ashore with his Companions and the long pikes. Draw up the elephants.' },
  { t: 330, at: OPPOSITE, men: { archer: 7, spearman: 9, companion: 2 }, say: 'Ambhi of Taxila has sided with Alexander. His archers and spearmen are at the ford before the camp.' },
  { t: 480, at: UPSTREAM, men: { phalangite: 12, archer: 4 }, say: 'The phalanx is coming along the bank. Do not meet the pikes head on with elephants alone.' },
  { t: 640, at: OPPOSITE, men: { phalangite: 12, companion: 9 }, last: true, say: 'Craterus is crossing with everything they held back. This is their last throw.' },
];
const HARD = { easy: 0.65, standard: 1, hard: 1.35 };

const hydaspes = {
  id: 'hydaspes',
  title: 'The Hydaspes',
  eyebrow: 'Battle · Punjab · May 326 BCE',
  names: ['Paurava', 'Macedon'],
  land: { fords: [-40, 0] },
  brief: 'Alexander of Macedon has come over the mountains, and most kings on his road have bowed. You are <b>Porus</b>, king of the Pauravas. You hold the east bank of the Hydaspes, today’s Jhelum, with elephants and chariots. The river is high, a storm is breaking, and somewhere in the dark he is looking for a place to cross.',
  hint: 'Hold the camp and keep Porus alive.',

  setup(g) {
    const s = g.map.starts[0];
    g.task = { next: 0, last: false, prince: true, met: false };
    // open ground to fight on: along the bank from the upper ford, and from the ford before the camp
    const off = (e, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, k = Math.max(0, Math.min(1, ((e.x - a.x) * dx + (e.y - a.y) * dy) / (dx * dx + dy * dy))); return Math.hypot(e.x - a.x - dx * k, e.y - a.y - dy * k); };
    const field = { x: s.x - 10, y: s.y - 8 }, bank = { x: 26, y: 56 };
    for (const e of g.ents) if (e.kind === 'node' && (off(e, UPSTREAM, bank) < 5 || off(e, bank, field) < 5.5 || off(e, OPPOSITE, field) < 5 || Math.hypot(e.x - field.x, e.y - field.y) < 7.5) && Math.hypot(e.x - s.x, e.y - s.y) > 5) g.kill(e);
    g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
    Object.assign(g.players[0].res, { food: 500, wood: 450, stone: 250, iron: 220 });
    g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
    for (const [type, x, y] of [['house', 7, -3], ['house', 7, 0], ['house', 7, 3], ['house', -4, 7], ['house', -1, 7], ['house', 2, 7], ['house', 5, 7], ['house', 8, 6], ['barracks', -8, 1], ['range', 1, -8], ['stable', -8, 6], ['elephantpen', -7, -7], ['storehouse', 4, -5], ['farm', 3, 3]]) this.build(g, type, s.x + x, s.y + y);
    put(g, 'villager', 0, s.x + 3, s.y + 2, 7);
    const f = { x: s.x - 10, y: s.y - 9 }; // the line of battle, before the camp
    put(g, 'porus', 0, f.x, f.y);
    put(g, 'elephant', 0, f.x - 2, f.y + 3, 2, 1); put(g, 'elephant', 0, f.x + 3, f.y - 2, 2, 2);
    put(g, 'spearman', 0, f.x + 1, f.y + 2, 8); put(g, 'archer', 0, f.x + 3, f.y + 5, 6);
    put(g, 'horseman', 0, f.x - 6, f.y + 6, 3);
    put(g, 'prince', 0, 24, 58); put(g, 'chariot', 0, 25, 60, 2, 1);
    g.map.starts.length = 2;
  },
  build(g, type, x, y) { // as near as possible to where it is wanted
    for (let r = 0; r < 7; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
      if (Math.max(Math.abs(i), Math.abs(j)) === r && g.canPlace(0, type, x + i, y + j, true)) return g.addBuilding(type, 0, x + i, y + j, true);
    }
    return null;
  },

  // Called once a second.
  judge(g) {
    const T = g.task, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    if (!T.met && g.time > 4) { T.met = true; say('Rain and thunder hide every sound from the river. Your son watches the upper ford with the chariots.'); }

    const w = LANDINGS[T.next];
    if (w && g.time >= w.t) {
      T.next++; T.last = !!w.last;
      for (const type in w.men) {
        let n = type === 'alexander' ? 1 : Math.max(1, Math.round(w.men[type] * (HARD[g.difficulty] || 1)));
        put(g, type, 1, w.at.x, w.at.y + (type === 'phalangite' ? 2 : 0), n, 5);
      }
      if (T.away) { put(g, 'alexander', 1, w.at.x, w.at.y - 1); T.away = false; }
      say(w.say, true);
      g.events.push({ type: 'land', x: w.at.x + 3, y: w.at.y + 3 });
    }

    // Alexander does not die here: when badly pressed he rides back over the ford, and comes again with the next landing.
    for (const a of mine(g, 1, 'alexander')) {
      if (!a.fled) continue;
      if (!a.told) { a.told = g.time; say('Alexander is wounded! His Companions close around him and pull him back to the ford.'); }
      if (Math.hypot(a.x - UPSTREAM.x, a.y - UPSTREAM.y) < 4 || g.time - a.told > 25) {
        a.dead = true; g.players[1].pop -= a.def.pop; T.away = true;
        say(LANDINGS[T.next] ? 'Alexander is back across the river. He will come again with the next crossing.' : 'Alexander has been carried back across the river.');
      } else if (!a.order || a.order.t !== 'move' || a.order.am) g.cmdMove([a], UPSTREAM.x, UPSTREAM.y, false);
    }
    for (const u of g.ents) if (u.def.hero && !u.dead && u.owner === 0 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + 2);

    // everyone without an order goes for whatever of yours is nearest
    const idle = mine(g, 1).filter((u) => !u.order && !u.fled), foes = g.ents.filter((e) => !e.dead && e.owner === 0 && e.type !== 'farm');
    for (const u of idle) {
      let best = null, bd = 1e9;
      for (const e of foes) { const d = Math.hypot(e.x - u.x, e.y - u.y) + (e.kind === 'unit' ? (e.type === 'villager' ? 5 : 0) : 7); if (d < bd) { bd = d; best = e; } }
      if (best) { if (bd > 14) g.cmdMove([u], best.x, best.y, true); else g.cmdAttack([u], best); }
    }

    const king = mine(g, 0, 'porus')[0], weak = king && king.hp < king.maxHp * 0.4;
    if (weak && !T.weak) say('Porus is badly wounded. Pull him out of the fight!', true);
    T.weak = !!weak;
    if (T.prince && !mine(g, 0, 'prince').length) { T.prince = false; say('The prince has fallen beside his chariot.', true); }
    if (!mine(g, 0, 'porus').length) { T.end = 'porus'; g.over = 'defeat'; }
    else if (!g.ents.some((e) => !e.dead && e.owner === 0 && e.type === 'town')) { T.end = 'camp'; g.over = 'defeat'; }
    else if (T.last && mine(g, 1).filter((u) => !u.fled).length <= 2) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, w = LANDINGS[T.next], porus = mine(g, 0, 'porus')[0], left = mine(g, 1).filter((u) => !u.fled).length;
    return [
      `Keep Porus alive${porus ? ` (${Math.round((porus.hp / porus.maxHp) * 100)}%)` : ''}`,
      'Hold the Royal Hall',
      w ? `Next crossing in ${clock(Math.max(0, w.t - g.time))}` : `Break the last attack: ${left} left`,
    ];
  },
  // How dark and wet it is, 0 to 1: the storm of the crossing blows over in the first minutes.
  storm(g) { return Math.max(0, Math.min(1, (260 - g.time) / 120)); },

  ending(g) {
    const history = '<b>What happened in 326 BCE:</b> Porus lost the battle, but not his kingdom. His son was among the dead, his chariots bogged down in the wet clay. He himself fought on from his elephant until he was wounded in the shoulder. Asked how he wished to be treated, he answered: in a kingly way. Alexander gave him back his realm and added a larger country to it. The Greek writers who tell us this wrote centuries later, and their numbers disagree.';
    if (g.over === 'victory') return ['The bank is held', 'Alexander’s last crossing has failed, and he sends to ask for terms, one king to another.', history];
    return g.task.end === 'camp' ? ['The camp is lost', 'Macedonian pikes stand around the Royal Hall.', history] : ['Porus has fallen', 'The great elephant sinks to its knees, and the line breaks.', history];
  },
};

export const MISSIONS = { hydaspes };
