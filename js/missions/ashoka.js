// The campaign of Ashoka. Facts and sources: docs/eras.md and docs/campaigns.md.
import { O, put, raise, clear, mend, mine } from './kit.js';

// The city lies behind a square rampart with two gates in each side, as at Sisupalgarh. It raises new men while the buildings that train them stand.
const CITY = { lo: O + 3, hi: O + 26, gates: [O + 9, O + 20] };
const MUSTER = { barracks: ['spearman', 'swordsman', 'spearman', 'guardsman'], range: ['archer'], stable: ['horseman', 'chariot'], elephantpen: ['elephant', 'warelephant'] };
const SALLY = 200; // seconds between the sallies of the garrison

// how strong the city is. A siege is hard enough by itself, so Hard adds less here, and its sallies are no bigger than on Standard
const SIEGE = { easy: 0.65, standard: 1, hard: 1.1 };

export const kalinga = {
  names: ['Maurya', 'Kalinga'], flags: ['maurya', 'kalinga'], weather: 'fair', // the season is not known; armies marched after the rains
  story: 'The empire of the Mauryas reaches from the Hindu Kush to the Bay of Bengal, but the coast of <b>Kalinga</b> has kept its freedom. You are <b>Ashoka</b>, in the eighth year of your reign, and you have come to take it. The army is camped by the Daya river. Behind the rampart on the far bank, a whole people is waiting for you.',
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

  truth: `<b>What happened about 261 BCE:</b> Ashoka conquered Kalinga. In his 13th rock edict he had the cost cut into stone: 150,000 people carried off, 100,000 killed, and many more who died afterwards. Such round figures are disputed. What followed is rarer in a king’s inscription: “Beloved-of-the-Gods”, as he calls himself, “feels deep remorse for having conquered the Kalingas.” After it the empire stopped growing by war, though he kept a large army. The battlefield is presumed, not proven, to lie by the Daya river near Dhauli.`,
  ending(g) {
    if (g.over === 'victory') return ['Kalinga has fallen', `The hall is burning and the streets are quiet. In your fight ${g.stats[0].lost + g.stats[1].lost} lie dead. The man who won the real one had his regret carved into rock, where it can still be read.`];
    return g.task.end === 'camp' ? ['The camp is lost', 'Kalinga’s soldiers stand among your tents, and the army of the Mauryas goes home.'] : ['Ashoka has fallen', 'The white umbrella goes down, and with it the war.'];
  },
};
