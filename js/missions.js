// Battles of the campaign. Each one lays out its own armies and decides when it is won.
// Everything that changes during a battle lives in game.task, as plain data, so that it can be saved.
// The facts and their sources are in docs/eras.md.

import { shape } from './map.js';

const put = (g, type, owner, x, y, n = 1, wide = 4) => {
  const out = [];
  for (let k = 0; k < n; k++) {
    const step = type === 'elephant' || type === 'chariot' ? 1.9 : 1, p = g.map.nearestPassable(Math.floor(x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * step), Math.floor(y + Math.floor(k / wide) * step));
    if (p) out.push(g.addUnit(type, owner, p[0] + 0.5, p[1] + 0.5));
  }
  return out;
};
const raise = (g, type, owner, x, y) => { // a finished building as near as possible to where it is wanted
  for (let r = 0; r < 7; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
    if (Math.max(Math.abs(i), Math.abs(j)) === r && g.canPlace(owner, type, x + i, y + j, true)) return g.addBuilding(type, owner, x + i, y + j, true);
  }
  return null;
};
const clear = (g, away) => { // open ground where the battle needs it
  for (const e of g.ents) if (e.kind === 'node' && away(e)) g.kill(e);
  g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
};
const mend = (g) => { // heroes of the player recover when left alone
  for (const u of g.ents) if (u.def.hero && !u.dead && u.owner === 0 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + 2);
};
const mine = (g, o, type) => g.ents.filter((e) => !e.dead && e.kind === 'unit' && e.owner === o && (!type || e.type === type));
const clock = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

const O = (shape(72, true).N - 72) / 2; // the fields were laid out on a square of 72 tiles, which lies in the middle of the land
const UPSTREAM = { x: O + 14, y: O + 53 }, OPPOSITE = { x: O + 32, y: O + 32 };
// when, where, who, and what the player is told
const LANDINGS = [
  { t: 95, at: UPSTREAM, men: { companion: 4 }, say: 'Horsemen on our bank! Alexander has crossed upstream in the storm. The prince and his chariots are nearest.' },
  { t: 170, at: UPSTREAM, men: { alexander: 1, companion: 4, phalangite: 6 }, say: 'Alexander himself is ashore with his Companions and the long pikes. Draw up the elephants.' },
  { t: 330, at: OPPOSITE, men: { archer: 7, spearman: 9, companion: 2 }, say: 'Ambhi of Taxila has sided with Alexander. His archers and spearmen are at the ford before the camp.' },
  { t: 480, at: UPSTREAM, men: { phalangite: 12, archer: 4 }, say: 'The phalanx is coming along the bank. Do not meet the pikes head on with elephants alone.' },
  { t: 640, at: OPPOSITE, men: { phalangite: 12, companion: 9 }, last: true, say: 'Craterus is crossing with everything they held back. This is their last throw.' },
];
const HARD = { easy: 0.65, standard: 1, hard: 1.2 };

const hydaspes = {
  id: 'hydaspes',
  title: 'The Hydaspes',
  eyebrow: 'Battle · Punjab · May 326 BCE',
  names: ['Paurava', 'Macedon'],
  land: { fords: [-40, 0], inland: true },
  brief: 'Alexander of Macedon has come over the mountains, and most kings on his road have bowed. You are <b>Porus</b>, king of the Pauravas. You hold the east bank of the Hydaspes, today’s Jhelum, with elephants and chariots. The river is high, a storm is breaking, and somewhere in the dark he is looking for a place to cross.',
  hint: 'Hold the camp and keep Porus alive.',

  setup(g) {
    const s = g.map.starts[0];
    g.task = { next: 0, last: false, prince: true, met: false };
    // open ground to fight on: along the bank from the upper ford, and from the ford before the camp
    const off = (e, a, b) => { const dx = b.x - a.x, dy = b.y - a.y, k = Math.max(0, Math.min(1, ((e.x - a.x) * dx + (e.y - a.y) * dy) / (dx * dx + dy * dy))); return Math.hypot(e.x - a.x - dx * k, e.y - a.y - dy * k); };
    const field = { x: s.x - 10, y: s.y - 8 }, bank = { x: O + 26, y: O + 56 };
    clear(g, (e) => (off(e, UPSTREAM, bank) < 5 || off(e, bank, field) < 5.5 || off(e, OPPOSITE, field) < 5 || Math.hypot(e.x - field.x, e.y - field.y) < 7.5) && Math.hypot(e.x - s.x, e.y - s.y) > 5);
    Object.assign(g.players[0].res, { food: 500, wood: 450, stone: 250, iron: 220 });
    g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
    for (const [type, x, y] of [['house', 7, -3], ['house', 7, 0], ['house', 7, 3], ['house', -4, 7], ['house', -1, 7], ['house', 2, 7], ['house', 5, 7], ['house', 8, 6], ['barracks', -8, 1], ['range', 1, -8], ['stable', -8, 6], ['elephantpen', -7, -7], ['storehouse', 4, -5], ['farm', 3, 3]]) raise(g, type, 0, s.x + x, s.y + y);
    put(g, 'villager', 0, s.x + 3, s.y + 2, 7);
    const f = { x: s.x - 10, y: s.y - 9 }; // the line of battle, before the camp
    put(g, 'porus', 0, f.x, f.y);
    put(g, 'elephant', 0, f.x - 2, f.y + 3, 2, 1); put(g, 'elephant', 0, f.x + 3, f.y - 2, 2, 2);
    put(g, 'spearman', 0, f.x + 1, f.y + 2, 8); put(g, 'archer', 0, f.x + 3, f.y + 5, 6);
    put(g, 'horseman', 0, f.x - 6, f.y + 6, 3);
    put(g, 'prince', 0, O + 24, O + 58); put(g, 'chariot', 0, O + 25, O + 60, 2, 1);
    g.map.starts.length = 2;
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
    mend(g);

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

// ---------------------------------------------------------------- Kalinga
// The city lies behind a square rampart with two gates in each side, as at Sisupalgarh. It raises new men while the buildings that train them stand.
const CITY = { lo: O + 3, hi: O + 26, gates: [O + 9, O + 20] };
const MUSTER = { barracks: ['spearman', 'swordsman', 'spearman', 'guardsman'], range: ['archer'], stable: ['horseman', 'chariot'], elephantpen: ['elephant', 'warelephant'] };
const SALLY = 200; // seconds between the sallies of the garrison

// how strong the city is. A siege is hard enough by itself, so Hard adds less here, and its sallies are no bigger than on Standard
const SIEGE = { easy: 0.65, standard: 1, hard: 1.1 };

const kalinga = {
  id: 'kalinga',
  title: 'Kalinga',
  eyebrow: 'Battle · Age II · Odisha · about 261 BCE',
  names: ['Maurya', 'Kalinga'],
  brief: 'The empire of the Mauryas reaches from the Hindu Kush to the Bay of Bengal, but the coast of <b>Kalinga</b> has kept its freedom. You are <b>Ashoka</b>, in the eighth year of your reign, and you have come to take it. The army is camped by the Daya river. Behind the rampart on the far bank, a whole people is waiting for you.',
  hint: 'Cross the river, break into the city and bring down the Royal Hall.',

  setup(g) {
    const s = g.map.starts[0], c = g.map.starts[1], { lo, hi, gates } = CITY;
    g.task = { raised: 0, raiseAt: 45, sallyAt: 230, sallies: 0, met: 0 };
    g.players[0].age = g.players[1].age = 2;
    Object.assign(g.players[0].res, { food: 500, wood: 450, stone: 250, iron: 350 });
    // the city, with fields and people inside it
    clear(g, (e) => (e.x < hi + 4 && e.y < hi + 4 && e.x > lo - 5 && e.y > lo - 5) || (Math.hypot(e.x - s.x + 9, e.y - s.y + 9) < 7));
    for (let k = lo; k <= hi; k++) for (const [x, y] of [[k, lo], [k, hi], [lo, k], [hi, k]]) {
      if (gates.some((q) => k === q || k === q + 1 || k === q + 2)) continue;
      if (g.canPlace(1, 'wall', x, y, true)) g.addBuilding('wall', 1, x, y, true);
    }
    const hall = g.addBuilding('town', 1, c.x - 2, c.y - 2, true); hall.hp = hall.maxHp = 3600;
    for (const q of gates) for (const [x, y] of [[hi - 3, q - 2], [q - 2, hi - 3]]) raise(g, 'tower', 1, x, y); // guard houses behind the gates on the river side
    for (const [type, x, y] of [['barracks', 6, -7], ['range', -7, 6], ['stable', 6, 4], ['elephantpen', 1, 6], ['storehouse', -6, -1], ['house', -7, -7], ['house', -4, -7], ['house', -1, -7], ['house', 2, -7], ['house', -8, -4], ['house', -8, 2], ['house', -3, 5], ['house', 5, -2], ['house', 5, 1], ['farm', -6, -4], ['farm', 0, -5]]) raise(g, type, 1, c.x + x, c.y + y);
    put(g, 'villager', 1, c.x - 4, c.y + 3, 9);
    put(g, 'kalingaking', 1, c.x + 4, c.y + 4);
    const n = (k) => Math.max(1, Math.round(k * (SIEGE[g.difficulty] || 1)));
    for (const [x, y] of [[hi - 2, gates[0] + 1], [hi - 2, gates[1] + 1], [gates[0] + 1, hi - 2], [gates[1] + 1, hi - 2]]) { put(g, 'spearman', 1, x, y, n(4), 3); put(g, 'archer', 1, x - 2, y - 2, n(3), 3); }
    put(g, 'swordsman', 1, O + 21, O + 21, n(6)); put(g, 'guardsman', 1, O + 19, O + 23, n(4)); put(g, 'elephant', 1, O + 18, O + 18, n(3), 3); put(g, 'chariot', 1, O + 17, O + 22, n(2), 2);
    for (const u of mine(g, 1)) if (u.type !== 'villager') u.post = { x: u.x, y: u.y };
    // the camp of the emperor
    g.addBuilding('town', 0, s.x - 2, s.y - 2, true);
    for (const [type, x, y] of [['house', 7, -3], ['house', 7, 0], ['house', 7, 3], ['house', -4, 7], ['house', -1, 7], ['house', 2, 7], ['house', 5, 7], ['house', 8, 6], ['house', 7, -6], ['house', 4, 8], ['barracks', -8, 1], ['range', 1, -8], ['stable', -8, 6], ['elephantpen', -7, -7], ['storehouse', 4, -5], ['farm', 3, 3]]) raise(g, type, 0, s.x + x, s.y + y);
    put(g, 'villager', 0, s.x + 3, s.y + 2, 9);
    const f = { x: s.x - 10, y: s.y - 10 };
    put(g, 'ashoka', 0, f.x, f.y);
    put(g, 'guardsman', 0, f.x - 2, f.y + 2, 6); put(g, 'spearman', 0, f.x + 3, f.y - 3, 6, 3); put(g, 'archer', 0, f.x + 3, f.y + 3, 6);
    put(g, 'horseman', 0, f.x + 1, f.y - 6, 4); put(g, 'warelephant', 0, f.x + 5, f.y - 1); put(g, 'elephant', 0, f.x - 1, f.y + 5);
  },

  judge(g) {
    const T = g.task, hard = SIEGE[g.difficulty] || 1, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    const camp = g.ents.find((e) => !e.dead && e.owner === 0 && e.type === 'town'), hall = g.ents.find((e) => !e.dead && e.owner === 1 && e.type === 'town');
    const garrison = mine(g, 1).filter((u) => u.type !== 'villager' && !u.fled), c = g.map.starts[1];
    if (!T.met && g.time > 4) { T.met = 1; say('Kalinga lies across the river, to the north. Its rampart has two gates in every side.'); }
    if (T.met === 1 && mine(g, 0).some((u) => u.x < CITY.hi + 5 && u.y < CITY.hi + 5)) { T.met = 2; say('The gates are guarded. Go in where the guard is thin, or let elephants and swordsmen break the rampart.'); }
    if (T.met === 2 && mine(g, 0).some((u) => u.x < CITY.hi && u.y < CITY.hi)) { T.met = 3; say('Your men are inside the walls. There are no more lines here, only streets and people.'); }

    // new men for the city, from each building that still stands
    if (g.time > T.raiseAt) {
      T.raiseAt = g.time + 30 / hard;
      if (garrison.length < 42 * hard) for (const b of g.ents.filter((e) => !e.dead && e.owner === 1 && MUSTER[e.type])) {
        const kinds = MUSTER[b.type];
        if (b.type !== 'barracks' && T.raised % 3 !== { range: 0, stable: 1, elephantpen: 2 }[b.type]) continue;
        const u = g.spawn(b, kinds[Math.floor(T.raised / (b.type === 'barracks' ? 1 : 3)) % kinds.length]);
        u.post = { x: O + 15 + g.rnd() * 7, y: O + 15 + g.rnd() * 7 };
      }
      T.raised++;
    }
    // a sally against the camp
    if (g.time > T.sallyAt && camp) {
      T.sallyAt = g.time + SALLY; T.sallies++;
      const go = garrison.filter((u) => u.post && !u.def.hero && (!u.order || u.order.t === 'move')).sort((a, b) => b.id - a.id).slice(0, Math.round((5 + 2 * Math.min(3, T.sallies)) * Math.min(1, hard)));
      if (go.length > 3) { for (const u of go) u.post = null; g.cmdMove(go, camp.x - 7, camp.y - 7, true); say('The men of Kalinga are coming out against your camp!', true); }
    }
    for (const u of garrison) {
      if (u.order) { // do not let the garrison be drawn far from the walls
        if (u.post && u.order.t === 'attack' && (u.x > CITY.hi + 9 || u.y > CITY.hi + 9)) g.cmdMove([u], u.post.x, u.post.y, false);
      } else if (u.post) { if (Math.hypot(u.x - u.post.x, u.y - u.post.y) > 3) g.cmdMove([u], u.post.x, u.post.y, true); } else {
        let best = null, bd = 1e9;
        for (const e of g.ents) if (!e.dead && e.owner === 0 && e.type !== 'farm') { const d = Math.hypot(e.x - u.x, e.y - u.y) + (e.kind === 'unit' ? 0 : 6); if (d < bd) { bd = d; best = e; } }
        if (best) g.cmdMove([u], best.x, best.y, true);
      }
    }
    // the king is not killed here, because nobody recorded what became of him
    for (const k of mine(g, 1, 'kalingaking')) {
      if (!k.fled) continue;
      if (!k.told) { k.told = g.time; g.cmdMove([k], c.x - 8, c.y - 8, false); say('The king of Kalinga is wounded, and his men lead his elephant away through the streets.'); }
      if (Math.hypot(k.x - c.x + 8, k.y - c.y + 8) < 4 || g.time - k.told > 14) { k.dead = true; g.players[1].pop -= k.def.pop; }
    }
    mend(g);
    const king = mine(g, 0, 'ashoka')[0], weak = king && king.hp < king.maxHp * 0.4;
    if (weak && !T.weak) say('Ashoka is badly wounded. Pull him out of the fight!', true);
    T.weak = !!weak;
    if (!king) { T.end = 'king'; g.over = 'defeat'; } else if (!camp) { T.end = 'camp'; g.over = 'defeat'; } else if (!hall) g.over = 'victory';
  },

  tasks(g) {
    const hall = g.ents.find((e) => !e.dead && e.owner === 1 && e.type === 'town'), king = mine(g, 0, 'ashoka')[0];
    return [
      `Bring down the Royal Hall of Kalinga${hall && hall.hp < hall.maxHp ? ` (${Math.ceil((hall.hp / hall.maxHp) * 100)}%)` : ''}`,
      `Keep Ashoka alive${king ? ` (${Math.round((king.hp / king.maxHp) * 100)}%)` : ''}`,
      `The dead on both sides: ${g.stats[0].lost + g.stats[1].lost}`,
    ];
  },

  ending(g) {
    const history = `<b>What happened about 261 BCE:</b> Ashoka conquered Kalinga. In his 13th rock edict he had the cost cut into stone: 150,000 people carried off, 100,000 killed, and many more who died afterwards. Such round figures are disputed. What followed is rarer in a king’s inscription: “Beloved-of-the-Gods”, as he calls himself, “feels deep remorse for having conquered the Kalingas.” After it the empire stopped growing by war, though he kept a large army. The battlefield is presumed, not proven, to lie by the Daya river near Dhauli.`;
    if (g.over === 'victory') return ['Kalinga has fallen', `The hall is burning and the streets are quiet. In your fight ${g.stats[0].lost + g.stats[1].lost} lie dead. The man who won the real one had his regret carved into rock, where it can still be read.`, history];
    return g.task.end === 'camp' ? ['The camp is lost', 'Kalinga’s soldiers stand among your tents, and the army of the Mauryas goes home.', history] : ['Ashoka has fallen', 'The white umbrella goes down, and with it the war.', history];
  },
};

// ---------------------------------------------------------------- First Tarain
// Open country and no camp: nobody trains new men here. The Ghurids first shoot from the saddle, then charge, and at last their ruler comes himself.
const FIELD = { x: O + 47, y: O + 47 }, GHUR = { x: O + 21, y: O + 21 }, GHURIDS = { easy: 0.6, standard: 0.72, hard: 0.82 };
const tarain = {
  id: 'tarain',
  title: 'First Tarain',
  eyebrow: 'Battle · Age III · Haryana · 1191 CE',
  names: ['Chauhans', 'Ghurids'],
  land: { dry: true },
  brief: 'Horsemen from the hills of Ghor have taken the fort of Tabarhind. Their ruler, Muizz ad-Din, asked for submission and was refused. You are <b>Prithviraj</b>, king of the Chauhans, and you have come with elephants and horse to meet him on the plain of Tarain. There is no town here to fall back on.',
  hint: 'Break the Ghurid army and wound its ruler. Keep Prithviraj alive.',

  setup(g) {
    g.task = { stage: 0, said: 0, rai: true };
    g.players[0].age = g.players[1].age = 3; g.players[0].popCap = g.players[1].popCap = 60;
    for (const k in g.players[0].res) g.players[0].res[k] = 0;
    clear(g, (e) => Math.abs(e.x - e.y) < 21 && e.x + e.y > 34 + 2 * O && e.x + e.y < 108 + 2 * O);
    const f = FIELD, k = GHUR, n = (q) => Math.max(1, Math.round(q * (GHURIDS[g.difficulty] || 1)));
    put(g, 'prithviraj', 0, f.x + 1, f.y + 1); put(g, 'govindrai', 0, f.x - 3, f.y - 3);
    put(g, 'elephant', 0, f.x + 1, f.y - 6); put(g, 'elephant', 0, f.x - 6, f.y + 1); put(g, 'warelephant', 0, f.x + 4, f.y + 4);
    put(g, 'spearman', 0, f.x + 2, f.y - 3, 6); put(g, 'spearman', 0, f.x - 3, f.y + 2, 6); put(g, 'swordsman', 0, f.x, f.y, 6, 3);
    put(g, 'archer', 0, f.x + 4, f.y, 6, 3); put(g, 'archer', 0, f.x, f.y + 4, 6, 3);
    put(g, 'rajput', 0, f.x + 9, f.y - 9, 6, 3); put(g, 'rajput', 0, f.x - 9, f.y + 9, 6, 3); // the wings
    const e = (type, x, y, q, wide, line) => { for (const u of put(g, type, 1, k.x + x, k.y + y, n(q), wide)) u.line = line; };
    e('ghuridarcher', 7, 2, 6, 3, 0); e('ghuridarcher', 2, 7, 6, 3, 0);
    e('ghuridlancer', 4, -4, 7, 4, 1); e('ghuridlancer', -4, 4, 7, 4, 2);
    e('ghuridlancer', -3, -3, 8, 4, 3); for (const u of put(g, 'muizz', 1, k.x - 1, k.y - 1)) u.line = 3;
  },

  judge(g) {
    const T = g.task, say = (text, bad) => g.events.push({ type: 'say', text, bad });
    const king = mine(g, 0, 'prithviraj')[0], sultan = mine(g, 1, 'muizz')[0], foes = mine(g, 1).filter((u) => !u.fled), men = mine(g, 0).filter((u) => !u.fled);
    const n = (q) => Math.max(1, Math.round(q * (GHURIDS[g.difficulty] || 1))), reserve = n(10) + n(6);
    if (T.said < 1 && g.time > 4) { T.said = 1; say('There they are, beyond the dry stream bed. Hold your ground with spears and elephants. When their lancers charge, send your wings round them.'); }
    if (!T.total) T.total = foes.length + reserve;
    const left = foes.length + (T.fresh ? 0 : reserve);
    // both sides hold something back: a second line of Ghurid horse, and the clans that come late to the king's side
    if (!T.fresh && !T.broken && (T.rush || T.stage >= 3 || (T.stage && foes.length < (T.total - reserve) * 0.55))) {
      T.fresh = g.time; for (const [type, q] of [['ghuridlancer', 10], ['ghuridarcher', 6]]) for (const u of put(g, type, 1, O + 10, O + 10 + (type === 'ghuridarcher' ? 5 : 0), n(q), 5)) u.line = 0;
      say('A second line of Ghurid horse is coming down from the north!', true); g.events.push({ type: 'land', x: O + 12, y: O + 12 });
    }
    // most of the king's men are over the stream bed before the Ghurids have charged: they do not wait their turn, but close in from all sides
    if (!T.rush && T.stage < 3 && g.time < 110 && men.filter((u) => u.x + u.y < FIELD.x + FIELD.y - 20).length > men.length * 0.4) {
      T.rush = true; T.stage = 4; say('You have left your ground, and your clans are not here yet! Both their wings close in at once.', true);
    }
    if (T.fresh && !T.clans && g.time > Math.max(T.fresh + 20, 150)) {
      T.clans = true; const came = [...put(g, 'rajput', 0, O + 58, O + 58, 7, 4), ...put(g, 'spearman', 0, O + 60, O + 62, 6, 3), ...put(g, 'elephant', 0, O + 62, O + 58)];
      g.cmdMove(came, FIELD.x + 3, FIELD.y + 3, true); say('Horns behind you: the last of the clans have reached the field.');
    }
    const near = (u, list) => { let b = null, bd = 1e9; for (const e of list) { const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < bd) { bd = d; b = e; } } return [b, bd]; };

    // who has been let loose: the archers, the lancers of one wing, then the other, then the ruler with his guard; whoever is attacked fights back
    const met = foes.some((u) => u.lastHit && u.line);
    if (T.stage === 0 && g.time > 14) { T.stage = 1; say('Their horse archers are coming. They will not wait for your swords.', true); }
    if (T.stage === 1 && (g.time > 85 || met)) { T.stage = 2; T.next = g.time + 45; say('Now the lancers of their left wing charge!', true); }
    if (T.stage === 2 && g.time > T.next) { T.stage = 3; T.next = g.time + 60; say('And here comes the other wing.', true); }
    if (T.stage === 3 && (g.time > T.next || left < T.total * 0.45 || (sultan && sultan.lastHit))) { T.stage = 4; say(T.rai ? 'Muizz ad-Din himself rides at Govind Rai. Wound him, and his army will break.' : 'Muizz ad-Din himself is charging. Wound him, and his army will break.', true); }

    // his guard keeps the worst from him until most of his men are down
    const guarded = left > T.total * 0.4;
    if (sultan && guarded && !sultan.fled && sultan.hp < sultan.maxHp * 0.5) { sultan.hp = sultan.maxHp * 0.5; if (!T.shield) { T.shield = true; say('His guard closes around Muizz ad-Din. Thin out his army first.'); } }
    if (T.shield === true && !guarded) { T.shield = 2; say('His guard is spent. Now go for Muizz ad-Din!'); }

    const rai = mine(g, 0, 'govindrai').filter((u) => !u.fled)[0];
    if (!T.broken) for (const u of foes) {
      if (u.line >= T.stage && !u.lastHit) continue;
      const [foe, d] = near(u, men);
      if (!foe) continue;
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
      if (T.rai) { T.rai = false; hurt.gone = g.time + 16; say('Govind Rai is struck in the face by a lance! His driver turns the elephant away.', true); }
      if (g.time > hurt.gone) { hurt.dead = true; g.players[0].pop -= hurt.def.pop; } else g.cmdMove([hurt], O + 66, O + 66, false);
    }
    // the ruler is wounded, a young soldier takes his reins, and the army breaks
    if (sultan && sultan.fled && !T.broken) {
      T.broken = g.time; say('Muizz ad-Din is wounded in the arm! A young soldier leads his horse out of the fight. The Ghurids are breaking!');
      for (const u of mine(g, 1)) { u.line = 9; g.cmdMove([u], O + 7 + g.rnd() * 5, O + 7 + g.rnd() * 5, false); }
    }
    if (T.broken) for (const u of mine(g, 1)) if (!u.order || (u.x < O + 13 && u.y < O + 13)) { u.dead = true; g.players[1].pop -= u.def.pop; }

    mend(g);
    const weak = king && king.hp < king.maxHp * 0.4;
    if (weak && !T.weak) say('Prithviraj is badly wounded. Pull him out of the fight!', true);
    T.weak = !!weak;
    if (!king) g.over = 'defeat';
    else if ((T.broken && g.time > T.broken + 9) || (!foes.length && T.fresh)) g.over = 'victory';
  },

  tasks(g) {
    const king = mine(g, 0, 'prithviraj')[0], sultan = mine(g, 1, 'muizz')[0], foes = mine(g, 1).filter((u) => !u.fled).length;
    return [
      g.task.broken ? 'The Ghurids are fleeing' : `Wound Muizz ad-Din${sultan ? ` (${Math.round((Math.max(0, sultan.hp / sultan.maxHp - 0.25) / 0.75) * 100)}%)` : ''}`,
      `Keep Prithviraj alive${king ? ` (${Math.round((king.hp / king.maxHp) * 100)}%)` : ''}`,
      `Ghurids left on the field: ${foes}`,
    ];
  },

  ending(g) {
    const history = '<b>What happened in 1191:</b> the Ghurid horsemen were driven back on three sides. The chronicler Minhaj writes that their ruler broke two of Govind Rai’s teeth with a lance and was badly wounded in the arm by a javelin in return. A young soldier led his horse away, or he would have been taken. Prithviraj did not pursue. He turned to win back the fort of Tabarhind instead. A year later Muizz ad-Din came again with a larger army and won on the same field, and the Chauhan kingdom fell. No reliable numbers survive from either battle.';
    return g.over === 'victory' ? ['The field is yours', `The Ghurids ride for the hills. ${g.stats[0].lost} of your men and ${g.stats[1].lost} of theirs stay behind on the plain.`, history] : ['Prithviraj has fallen', 'Without its king the Rajput line comes apart, clan by clan.', history];
  },
};

export const MISSIONS = { hydaspes, kalinga, tarain };
