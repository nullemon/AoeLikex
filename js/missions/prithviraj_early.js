// The first two chapters of Prithviraj Chauhan: The Cousin (about 1180) and Mahoba (about 1182). Facts and sources: docs/campaigns.md, "Prithviraj".
import plain from '../lands/gudapura.js';
import ground from '../lands/mahoba.js';
import { O, put, raise, mend, mine, clock, say, soldiers, led, health, hero, hunt, guard, station, leave, fort, alive, atLeast } from './kit.js';
import { many, far, slant, off, begin, know, mapped, ping, near, go, spot, beacon } from './pratap_land.js';

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list[list.length - 1]}` : list[0] || '');
const calm = (b) => { if (b) { b.fled = true; b.cooldown = 1e9; } return b; }; // a house of people who do not fight: nobody attacks it, and nobody shoots from it
const by = (_, g, list) => list[g.difficulty] ?? list.standard;

// ================================================================ The Cousin, about 1180
const FT = { x0: 20, y0: 20, x1: 43, y1: 43 }, HALL = spot(32, 32), CIRCLE = 12, OBEY = 7; // how far the king's voice carries; seconds a chief goes on with an order after the king has left him
const GATES = { south: spot(32, 44.5), east: spot(44.5, 32) }, AWAY = spot(...slant(12, 9));
const CHIEFS = [
  { type: 'kadambavasa', name: 'Minister Kadambavasa', at: [33, 60], men: [['spearman', 9, 5], ['archer', 7, 5]], gate: 'south', more: { spearman: 4, archer: 3 }, camp: [35, 66] },
  { type: 'skanda', name: 'General Skanda', at: [60, 33], men: [['horseman', 9, 3]], gate: 'east', more: { horseman: 4 }, camp: [66, 36] },
  { type: 'bhuvanaika', name: 'Bhuvanaikamalla', at: [58, 58], men: [['elephant', 2, 2], ['spearman', 4, 4]], gate: 'south', more: { elephant: 1 }, camp: [63, 65] },
];
const WORKS = [ // what the cousin holds outside the walls
  { name: 'the granary', at: [12, 49], raise: [['storehouse', 9, 45], ['tower', 14, 46], ['house', 8, 50]], men: { spearman: 7, archer: 4 }, won: 'The granary is ours. The men eat their fill.' },
  { name: 'the horse yard', at: [49, 12], raise: [['stable', 45, 8], ['tower', 46, 14], ['house', 51, 7]], men: { horseman: 5, swordsman: 5 }, won: 'The horse yard is ours, and four riders take fresh horses.' },
];
const DAY = { easy: 720, standard: 660, hard: 570 }, START = { easy: 50, standard: 42, hard: 28 };
export const gudapura = {
  names: ['Prithviraj Chauhan', 'Nagarjuna Chauhan'], flags: ['chauhan', null], weather: 'fair', nobuild: true, notrain: true, aged: 60, // both sides are Chauhans; the flag of the house flies over its king
  village: { standard: { war: { tire: 1100 } }, most: 85, foe: 'Nagarjuna Chauhan', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['horseman', 'rajput'], elephantpen: ['elephant'] } },
  land: plain.with({ // the real ground of Gurugram (tools/geo/places/gudapura.json); that this was Gudapura is likely, not certain, and the plan of the fort is ours
    woods: 'dry', starts: [slant(116, 0), [32, 32]], soil: [1.05, 0.98, 0.9],
    sights: [['well', 40.5, 62.5], ['cart', 44.5, 65.5], ['cow2', 46.1, 66.6], ['haystack', 6.5, 48.5], ['haystack', 7.6, 53.5], ['cow', 14.5, 56.5], ['cow3', 17.5, 58.5], ['well', 55.5, 12.5], ['haystack', 53.5, 10.5], ['herostone', 28.5, 53.5], ['peafan', 66.5, 60.5], ['cow', 71.5, 40.5]],
  }),
  story: '<b>Prithviraj Chauhan</b> was about fourteen years old. He had been king since he was eleven, but his mother and her ministers ruled for him. Now he ruled alone, and his cousin Nagarjuna wanted to see whether he could. Nagarjuna had taken the fort of Gudapura and called himself lord there. Three commanders had come with their men. They looked at the young king more than at the fort. Keep him near them, and they will fight. Win their trust, and they will follow him anywhere.',
  hint: 'Gather, build and train soldiers first. A commander obeys only when Prithviraj Chauhan is near him. Win their trust, break a gate and beat Devabhata.',

  setup(g) {
    begin(g, { g: CHIEFS.map((c) => ({ trust: START[g.difficulty] || START.standard, led: -99, n: 0 })), works: [0, 0], next: 34, wave: 0, said: 0 });
    fort(g, { x0: O + FT.x0, y0: O + FT.y0, x1: O + FT.x1, y1: O + FT.y1, gates: [['s', 10], ['e', 10], ['n', 9]] });
    calm(raise(g, 'town', 1, O + 28, O + 28)); for (const [k, x, y] of [['tower', 37, 40], ['tower', 40, 37], ['barracks', 34, 34]]) raise(g, k, 1, O + x, O + y);
    for (const [x, y] of [[24, 40], [40, 24]]) { const b = raise(g, 'tower', 1, O + x, O + y); if (g.difficulty !== 'hard') calm(b); } // he has not men enough for all his towers
    for (const [k, x, y] of [['house', 22, 22], ['house', 26, 22], ['house', 22, 27], ['house', 35, 23], ['house', 22, 33], ['storehouse', 38, 29], ['house', 28, 38], ['house', 38, 22], ['house', 25, 27], ['house', 22, 30], ['house', 25, 32], ['house', 22, 37]]) calm(raise(g, k, 1, O + x, O + y));
    WORKS.forEach((w, k) => {
      for (const [type, x, y] of w.raise) { const b = raise(g, type, 1, O + x, O + y); if (type === 'tower') b.work = k; else calm(b); }
      for (const [type, n] of Object.entries(w.men)) for (const u of station(put(g, type, 1, O + w.at[0], O + w.at[1], many(g, g.difficulty === 'easy' ? n : n * 0.8), 3))) u.work = k;
    });
    for (const [x, y] of [[13, 52], [17, 50]]) calm(raise(g, 'farm', 1, O + x, O + y));
    for (const [type, x, y, n, w] of [['swordsman', 32, 40, 7, 4], ['swordsman', 40, 32, 7, 2], ['spearman', 36, 38, 9, 3], ['horseman', 37, 35, 8, 3], ['archer', 32, 41, 6, 6], ['archer', 41, 32, 6, 2]]) station(put(g, type, 1, O + x, O + y, many(g, n * ({ standard: 0.8, hard: 0.8 }[g.difficulty] || 1)), w));
    station([...put(g, 'devabhata', 1, O + 33, O + 36), ...put(g, 'nagarjuna', 1, O + 32, O + 35)]);
    CHIEFS.forEach((c, k) => {
      const own = put(g, c.type, 0, O + c.at[0], O + c.at[1] - 1); let row = 1;
      for (const [type, n, wide] of c.men) { own.push(...put(g, type, 0, O + c.at[0], O + c.at[1] + row, n, wide)); row += 2; }
      for (const u of station(own)) u.chief = k; g.task.g[k].n = own.length;
    });
    for (const { camp: [x, y] } of CHIEFS) calm(raise(g, 'camp', 0, O + x, O + y));
    const P = put(g, 'prithviraj', 0, O + 50, O + 50)[0]; if (g.difficulty === 'hard') P.hp = P.maxHp = Math.round(P.maxHp * 1.8); /* he must stand before the hall himself, and nobody can take his place */ put(g, 'rajput', 0, O + 52, O + 52, 5, 3);
    know(g, (x, y) => (Math.hypot((x + y - 88) / 50, (x - y) / 50) < 1 ? plain.open(x, y) : 9)); mapped(g); for (const p of g.players) p.popCap = 60;
  },
  rings(g) { const P = mine(g, 0, 'prithviraj')[0]; return P && !g.task.won && g.task.g.some((q) => !q.loyal && !q.gone) ? [{ x: P.x, y: P.y, r: CIRCLE }] : []; },

  judge(g) {
    const T = g.task, P = hero(g, 'prithviraj', 'Prithviraj Chauhan'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'A commander obeys only inside Prithviraj Chauhan’s ring of flowers. Where the king fights, the commander beside him trusts him more.'); }

    // the three commanders and their trust
    CHIEFS.forEach((c, k) => {
      const G = T.g[k]; if (G.gone) return;
      const men = mine(g, 0).filter((u) => u.chief === k && !u.fled), lead = men.find((u) => u.type === c.type) || men[0];
      if (!men.length) { G.gone = 1; say(g, `Nobody is left of the men of ${c.name}.`, true); return; }
      const led = P && !P.housed && far(P, lead) < CIRCLE, fight = men.some((u) => g.time - (u.lastHit || -99) < 3 || (u.order && u.order.t === 'attack' && u.anim === 'attack'));
      G.x = lead.x; G.y = lead.y; G.near = !!led;
      if (led) G.led = g.time;
      if (!G.loyal && !T.won) {
        const lost = (G.was ?? men.length) - men.length; G.was = men.length;
        G.trust += dt * (led ? (fight ? 1.55 : 0.1) : fight ? -0.45 : -0.05) - lost * (led ? 1 : 4);
        if (G.trust >= 100) {
          G.loyal = 1; G.trust = 100; for (const u of men) { u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.4); u.post = null; }
          for (const [type, n] of Object.entries(c.more)) for (const u of put(g, type, 0, O + c.camp[0], O + c.camp[1] + 3, n, 4)) { u.chief = k; g.cmdMove([u], lead.x, lead.y, true); }
          say(g, `${c.name} trusts the king now and brings more men. From now on he goes wherever you send him.`); ping(g, lead);
        } else if (G.trust <= 0) {
          G.gone = 1; for (const u of men) { u.fled = true; u.home = 1; } say(g, `${c.name} turns his men round. “This is a boy’s war,” he says, and goes home.`, true); ping(g, lead);
        } else if (G.trust < 16 && !G.warned) { G.warned = 1; say(g, `${c.name} is losing patience. Bring the king to him, and fight beside him!`, true); }
        else if (G.trust > 25) G.warned = 0;
      }
      if (G.loyal || G.gone) return;
      if (g.time - G.led < OBEY) { G.free = 1; return; }
      if (G.free) { G.free = 0; for (const u of men) u.post = { x: u.x, y: u.y }; } // he halts where the king has left him
      let told = 0;
      for (const u of men) {
        const o = u.order; if (!u.post) u.post = { x: u.x, y: u.y };
        if (o && o.home) { if (far(u, u.post) < 1.5) u.order = null; continue; }
        const aim = o && (o.t === 'attack' ? g.byId.get(o.id) : o), astray = aim && far(aim, u.post) > (o.t === 'attack' ? 9 : 4);
        if (astray && !o.auto) told++;
        if (astray || (!o && far(u, u.post) > 2.5)) { g.cmdMove([u], u.post.x, u.post.y, false); if (u.order) u.order.home = 1; }
      }
      if (told && g.time > (G.told || 0)) { G.told = g.time + 22; say(g, `The men of ${c.name} look round for the king, and stay where they are. Bring him to them first.`, true); }
    });
    for (const u of mine(g, 0)) if (u.home) { const out = { x: O + slant(134, u.x - u.y)[0], y: O + slant(134, u.x - u.y)[1] }; if (far(u, out) < 5) leave(g, u); else go(g, [u], out); }

    for (const u of soldiers(g, 0)) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 7 && CHIEFS.some((c) => far(u, spot(...c.camp)) < 7)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.02); // wounds are bound at the tents

    // the works outside the walls
    WORKS.forEach((w, k) => {
      if (T.works[k]) return; const at = spot(...w.at), own = near(g, 0, at, 8), left = foes.filter((u) => u.work === k), tower = g.ents.find((b) => b.work === k && b.kind === 'building');
      if (!left.length && tower && !tower.dead) { tower.fled = true; tower.cooldown = 1e9; } // nobody is left on it
      if (!own.length || left.length) return;
      T.works[k] = 1; ping(g, at); say(g, w.won);
      for (const u of own) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.5);
      CHIEFS.forEach((c, n) => { const G = T.g[n]; if (!G.gone && !G.loyal && own.some((u) => u.chief === n)) G.trust = Math.min(99, G.trust + 22); });
      if (k === 1) for (const u of put(g, 'rajput', 0, at.x, at.y, 4, 2)) u.free = 1;
    });

    // the cousin watches the king, and strikes at the commander who is farthest from him
    const gates = g.ents.filter((b) => b.def.door && b.owner === 1 && !b.dead), broken = gates.length < 3, yard = foes.filter((u) => u.post && !u.sortie && u.work === undefined && !u.def.hero), Dev = mine(g, 1, 'devabhata')[0], N = mine(g, 1, 'nagarjuna')[0];
    const target = () => CHIEFS.map((c, k) => k).filter((k) => !T.g[k].gone).sort((a, b) => far(T.g[b], P) - far(T.g[a], P))[0];
    if (P && !broken && !T.won && yard.filter((u) => u.def.cls !== 'archer').length > 5) {
      if (T.aim === undefined && g.time > T.next) {
        const k = target(); if (k !== undefined) { T.aim = k; T.go = g.time + by(0, g, { easy: 11, standard: 9, hard: 8 }); const gate = CHIEFS[k].gate; ping(g, GATES[gate]); say(g, `The ${gate} gate is opening. They have seen that the king is not with ${CHIEFS[k].name}!`, true); }
      }
      if (T.aim !== undefined && g.time > T.go) {
        const k = T.aim, from = GATES[CHIEFS[k].gate], pick = yard.filter((u) => u.def.cls !== 'archer').sort((a, b) => far(a, from) - far(b, from)).slice(0, many(g, 5 + T.wave * 0.6)); T.wave++; T.aim = undefined; T.next = g.time + by(0, g, { easy: 58, standard: 50, hard: 46 });
        for (const u of pick) { u.sortie = 1 + k; g.cmdMove([u], T.g[k].x, T.g[k].y, true); }
      }
    }
    const out = foes.filter((u) => u.sortie);
    for (const u of out) {
      const own = out.filter((q) => q.sortie === u.sortie).length, G = T.g[u.sortie - 1];
      if (own < 3 || u.back) { u.back = 1; if (far(u, u.post) < 5) u.sortie = u.back = 0; else if (!u.order || u.order.t === 'attack') g.cmdMove([u], u.post.x, u.post.y, false); }
      else if (!u.order) { if (G.gone) u.back = 1; else if (far(u, G) > 5) g.cmdMove([u], G.x, G.y, true); else hunt(g, [u]); }
    }
    guard(g, foes.filter((u) => !u.sortie && !u.ride), 9);

    // riders whom he has called from the north: whoever is slow meets them
    const late = DAY[g.difficulty] || DAY.standard;
    if (!T.relief && !T.won && g.time > late) {
      T.relief = 1; const at = AWAY, part = T.fallen ? 0.4 : 1, more = [...put(g, 'horseman', 1, at.x, at.y, many(g, 14 * part), 5), ...put(g, 'rajput', 1, at.x, at.y + 3, many(g, 7 * part), 4)]; for (const u of more) u.ride = 1;
      ping(g, at); say(g, T.fallen ? 'Dust in the north! Some of the hired riders have come after all. The others heard that Nagarjuna Chauhan has fled, and turned round.' : 'Dust in the north! Nagarjuna Chauhan’s hired riders have come after all.', true);
    }
    if (T.relief && !T.won && !broken && g.time > late + 80 * T.relief) { // and they are not the last
      T.relief++; for (const u of [...put(g, 'horseman', 1, AWAY.x, AWAY.y, many(g, 7 + T.relief * 2), 5), ...put(g, 'rajput', 1, AWAY.x, AWAY.y + 3, many(g, 2 + T.relief), 4)]) u.ride = 1; ping(g, AWAY); say(g, 'Another band of hired riders! They have heard that Nagarjuna Chauhan pays well.', true);
    }
    hunt(g, foes.filter((u) => u.ride));

    // the gate is down: the cousin rides away, Devabhata stays
    if ((broken || yard.length < 6) && !T.gone && N) { T.gone = g.time; N.fled = true; say(g, 'Nagarjuna Chauhan mounts his horse. He rides out by the north gate and leaves his men behind!'); }
    if (broken && !T.fallen) { T.fallen = 1; CHIEFS.forEach((c, k) => { const G = T.g[k]; if (G.near && !G.loyal && !G.gone) G.trust = Math.min(99, G.trust + 25); }); say(g, 'The gate is down! Devabhata gathers his soldiers in front of the hall. He will not run.'); }
    if (N && N.fled) { if (far(N, AWAY) < 6) leave(g, N); else go(g, [N], AWAY); }
    if (Dev && !T.won && (g.difficulty === 'hard' ? yard.filter((u) => u.def.cls !== 'archer').length : yard.length) > 4 && (Dev.fled || Dev.hp < Dev.maxHp * 0.5)) { Dev.fled = false; Dev.hp = Dev.maxHp * 0.5; if (!T.shield) { T.shield = 1; say(g, 'His men crowd round Devabhata. Thin them out first.'); } }
    if (!T.won && (!Dev || Dev.fled)) {
      T.won = g.time; for (const u of mine(g, 1)) if (u !== N) { u.fled = true; g.cmdStop([u]); }
      say(g, 'Devabhata and his men lay down their swords. Gudapura is won. Nobody harms the families in the hall.');
    }
    mend(g); for (const u of mine(g, 0)) if (u.fled && u.def.hero && !u.home) { if (!u.gone) { u.gone = g.time + 4; say(g, `${u.def.name} is wounded and is led away.`); } else if (g.time > u.gone) leave(g, u); }
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.g.every((q) => q.gone) && !T.won) { T.end = 'alone'; g.over = 'defeat'; } else if (T.won && g.time > T.won + 8) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], D = mine(g, 1, 'devabhata')[0], late = (DAY[g.difficulty] || DAY.standard) - g.time;
    if (T.won) return ['Gudapura is won'];
    const out = [T.fallen ? { text: 'Beat Devabhata before the hall', bar: D ? Math.max(0, (D.hp / D.maxHp - 0.25) / 0.75) : 0, bad: true } : 'Break a gate of Gudapura with the elephants'];
    CHIEFS.forEach((c, k) => { const G = T.g[k]; out.push(G.gone ? `${c.name} is gone` : G.loyal ? `${c.name} follows the king anywhere` : { text: `${c.name} ${G.near ? 'listens to the king' : 'waits for the king'}`, bar: G.trust / 100, bad: G.trust < 20 }); });
    if (!T.relief) out.push(`Riders for Nagarjuna Chauhan in ${clock(Math.max(0, late))}`);
    out.push(`Keep Prithviraj Chauhan safe${health(P)}`);
    return out;
  },
  risks: (g) => { const T = g.task; return T.won ? [] : [alive('Prithviraj Chauhan', mine(g, 0, 'prithviraj')[0]), { text: `Chiefs gone ${T.g.filter((q) => q.gone).length} of ${T.g.length}`, bad: T.g.some((q) => q.gone) }, ...CHIEFS.map((c, k) => !T.g[k].gone && !T.g[k].loyal && T.g[k].trust < 25 && { text: `${c.name} loses trust`, bad: true })]; },

  truth: '<b>What happened about 1180:</b> Prithviraj Chauhan took the fort. His cousin Nagarjuna escaped and is not heard of again; his wife, his mother and his followers were captured. Devabhata, who held on, lost. The only account is a poem written at the king’s own court. It is proud of cruel things: it tells of the heads of the defeated hung over the gate of Ajmer. Kadambavasa, Bhuvanaikamalla and Skanda are real names from his reign. That they were here, and had to be won over, is our idea. Nobody knows for certain where Gudapura lay; some think of Gurgaon. So the first deed we know of him was a war inside his own family.',
  ending(g) {
    if (g.over === 'victory') { const n = CHIEFS.filter((c, k) => g.task.g[k].loyal).map((c) => c.name); return ['Gudapura is won', n.length ? `${names(n)} trusted the king now. His cousin had fled to the north.` : 'The fort had fallen, but the commanders rode home in silence. They had obeyed the king. They did not yet trust him.']; }
    return g.task.end === 'alone' ? ['The king is alone', 'One after another they had gone home, and the young king stood alone before the fort.'] : ['Prithviraj Chauhan is wounded and carried away', 'His cousin had the throne that he had wanted, and the three commanders bowed to the new king.'];
  },
};

// ================================================================ Mahoba, about 1182
// The real ground (tools/geo/places/mahoba.json, docs/places/mahoba.md): the lakes of the Chandelas, the ridge with the wall, Gokhar hill. North lies up and to the right.
// Home is the west. Two roads go round the wood and the hill, each through two villages; the wood, the fields and the villages are ours.
const VILLAGES = [ // names from the king's own inscriptions of the years before; where they lay is our guess. post: where the road is closed on the way back
  { name: 'Semra', at: ground.marks.Semra, road: 0, post: [22, 23] }, { name: 'Ichhawar', at: ground.marks.Ichhawar, road: 1, post: [18, 63] },
  { name: 'Pachar', at: ground.marks.Pachar, road: 0, post: [36, 16], picket: 8 }, { name: 'Charkhari', at: ground.marks.Charkhari, road: 1, post: [46, 63], picket: 5 },
];
const MH = { x0: 47, y0: 36, x1: 61, y1: 43 }, GATE2 = spot(54, 33.5), FIELD2 = ground.marks.Field, LAKE = spot(...ground.marks['Kirat Sagar']), SHORE = 13, START2 = ground.marks.Home, WAYS = ground.roads.map((r) => r.line || r);
const MADAN = spot(...ground.marks['Madan Sagar']), FOOD = 0.4, SILVER = { easy: 2, standard: 1, hard: 1 }, TRIBUTE = { easy: 2, standard: 1, hard: 1 }, REST = 290;
const vspot = (k) => spot(...VILLAGES[k].at), homeward = (u) => far(u, spot(...START2));

const IDLE = 720; // so many seconds may pass without one order to the army
export const mahoba = {
  names: ['Chauhans', 'Chandelas'], flags: ['chauhan', 'chandela'], weather: 'fair', nobuild: true, notrain: true, aged: 90,
  village: { hall: 'camp', guard: 0.6, most: 85, heed: true, comes: 'The army breaks camp', near: 'The scouts are back from the lakes. One minute more.', here: 'The scouts are back, and the army is ready to march on Mahoba.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['rajput'] } },
  land: ground.with({
    woods: 'hills', starts: [START2, [53, 31]], soil: [1.02, 0.94, 0.84], trees: { forest: 0.8 },
    sights: VILLAGES.flatMap((v) => { const [x, y] = v.at; return [['well', Math.floor(x) + 1.5, Math.floor(y) - 1.5], ['haystack', Math.floor(x) - 5.5, Math.floor(y) + 1.5], ['cow', x + 3.2, y + 4.6], ['cow3', x - 2.8, y + 5.6]]; })
      .concat([['cart', 19.5, 30.5], ['cow2', 21.1, 31.6], ['cart', 45.5, 66.5], ['cow2', 47.1, 67.6], ['peacocks', 50, 14], ['peafan', 41, 24], ['herostone', 49.5, 23.5], ['well', 46.5, 30.5], ['buffalo', 36, 31.5], ['buffalo', 38, 35], ['buffalo', 44, 48], ['buffalo', 82, 34], ['buffalo', 84, 36]]),
  }),
  story: 'To the south-east lay the land of the Chandela kings, rich and old. Its king was Paramardi. Prithviraj Chauhan wanted him to know his name. This was not a war to keep land. It was a raid, and a raid is won only when the men are home again. Before them lay Mahoba, between its great lakes. The singers would remember two brothers, Alha and Udal, who stood in his way. The men were tired and hungry from the march. There are two roads round the hill and the wood, with two villages on each. What the army does to them on the way in, they will remember on the way back.',
  hint: 'Gather, build and train soldiers first. Drink at Kirat Sagar, beat Alha and Udal of Mahoba, and bring a third of the men home. Robbed villages close the road.',

  setup(g) {
    begin(g, { v: VILLAGES.map(() => 0), silver: SILVER[g.difficulty] ?? 1, tribute: 0, safe: 0, said: 0, wave: 0, stage: 0, rest: 0 }); // v: 0 passed by, 1 robbed, 2 paid, 3 given back. stage: 0 on the way, 1 Udal, 2 at the lake, 3 Alha
    fort(g, { x0: O + MH.x0, y0: O + MH.y0, x1: O + MH.x1, y1: O + MH.y1, gates: [['n', 5], ['e', 2]] });
    calm(raise(g, 'town', 1, O + 51, O + 38)); for (const [x, y] of [[49, 38], [58, 38]]) raise(g, 'tower', 1, O + x, O + y);
    for (const [k, x, y] of [['house', 56, 38], ['storehouse', 56, 41], ['house', 44, 31], ['house', 48, 31], ['house', 47, 27], ['market', 51, 28], ['house', 58, 31], ['house', 61, 29], ['house', 57, 27], ['house', 62, 33]]) calm(raise(g, k, 1, O + x, O + y));
    VILLAGES.forEach((v, k) => {
      const [x, y] = v.at.map(Math.floor);
      for (const [type, i, j] of [['house', -4, -4], ['house', 0, -5], ['house', -5, 0], ['house', 3, -4], ['storehouse', -4, 3], ['farm', 4, 0], ['farm', 0, 4]]) calm(raise(g, type, 1, O + x + i, O + y + j));
      const b = beacon(g, v.post[0] - 2, v.post[1] - 2); b.village = k;
      for (const u of put(g, 'villager', 1, O + x + 2, O + y + 2, 4, 2)) { u.fled = true; u.village = k; work(g, u); }
    });
    const [a, b] = START2; put(g, 'prithviraj', 0, O + a, O + b);
    put(g, 'skanda', 0, O + a + 3, O + b - 3); put(g, 'rajput', 0, O + a + 4, O + b - 4, 10, 4);
    put(g, 'kadambavasa', 0, O + a + 1, O + b + 3); put(g, 'spearman', 0, O + a, O + b + 5, 9, 4); put(g, 'swordsman', 0, O + a + 3, O + b + 3, 6, 3); put(g, 'archer', 0, O + a - 2, O + b + 1, 8, 2);
    put(g, 'elephant', 0, O + a + 2, O + b + 1);
    for (const u of mine(g, 0)) { u.dir = 7; u.hp = Math.round(u.maxHp * (u.type === 'prithviraj' ? 0.8 : 0.58)); } g.task.all = mine(g, 0).length;
    const at = (type, x, y, n, w, line) => { for (const u of station(put(g, type, 1, O + x, O + y, n > 1 ? many(g, n) : 1, w))) u.line = line; };
    for (const v of VILLAGES) if (v.picket) { at('spearman', v.post[0], v.post[1], v.picket, 3, 9); at('archer', v.post[0] + 2, v.post[1] - 2, v.picket - 2, 3, 9); }
    at('udal', 60, 13, 1, 1, 0); at('horseman', 57, 10, 10, 3, 0); at('rajput', 61, 16, 4, 2, 0);
    at('alha', 70, 34, 1, 1, 2); at('spearman', 66, 34, 11, 4, 1); at('swordsman', 66, 29, 9, 3, 1); at('archer', 72, 30, 10, 3, 2); at('elephant', 70, 38, 2, 2, 2); // he gathers east of the town, behind the wall
    know(g, (x, y) => (WAYS.some((w) => off(x, y, w) < 4) || Math.hypot(x + O - LAKE.x, y + O - LAKE.y) < 7 ? ground.open(x, y) : 9)); mapped(g);
  },
  night: (g) => { const t = g.task && g.task.won; return t ? Math.max(0, Math.min(0.85, (g.time - t - 12) / 110)) : 0; },
  lights: (g) => [...g.ents.filter((b) => b.type === 'beacon' && b.lit).map((b) => ({ x: b.x, y: b.y, r: 4.5 })), ...VILLAGES.flatMap((v, k) => (g.task.v[k] === 1 ? [] : [{ x: vspot(k).x - 3, y: vspot(k).y - 2, r: 3.2 }])), { ...GATE2, r: 4 }, { ...spot(...START2), r: 4 }],
  rings: (g) => (g.task.won ? [{ ...spot(...START2), r: 7, name: 'Home' }] : g.task.stage === 2 ? [{ x: LAKE.x, y: LAKE.y, r: SHORE, name: 'Kirat Sagar' }] : []),

  judge(g) {
    led(g); for (const u of mine(g, 0)) if (homeward(u) > 24) u.over = 1; // whoever has never been away has not come home either
    const T = g.task, P = T.king ? null : hero(g, 'prithviraj', 'Prithviraj Chauhan'), foes = soldiers(g, 1), own = soldiers(g, 0), U = mine(g, 1, 'udal')[0], A = mine(g, 1, 'alha')[0], town = spot(53.5, 34), dt = g.time - (T.now ?? g.time); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Your men are worn out and hungry. The villages have grain. There is silver for only a little of it.'); }
    VILLAGES.forEach((v, k) => { // what can be done there is told once, at the first village
      if (T.said === 1 && !T.won && P && far(P, vspot(k)) < 9) { T.said = 2; say(g, `This is ${v.name}. Buy its grain, take it, or ride on. A robbed village will close this road later.`); }
      if (T.won && !T.water?.[k] && T.v[k] !== 1 && own.some((u) => far(u, vspot(k)) < 7)) {
        (T.water ||= {})[k] = 1; const paid = T.v[k] === 2; for (const u of own) if (far(u, vspot(k)) < 16) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * (paid ? 0.25 : 0.12));
        T.next += paid ? 22 : 8; say(g, paid ? `${v.name} remembers that it was paid. There is water, and the riders from Mahoba are sent the wrong way.` : `The people of ${v.name} stand at their doors and let the army pass. There is water in the well.`);
      }
    });
    for (const u of mine(g, 1, 'villager')) if (u.run) { if (g.time > u.run) leave(g, u); } else if (!u.order && T.v[u.village] !== 1) work(g, u);

    // Udal rides out as soon as he sees somebody, is beaten, and comes back with fresh horses while your men drink
    const line = (n) => foes.filter((u) => u.line === n);
    if (T.stage < 1 && (own.some((u) => far(u, spot(...FIELD2)) < 13 || far(u, LAKE) < 11) || g.time > 480 || line(0).some((u) => u.lastHit))) { T.stage = 1; say(g, 'Udal of Mahoba has seen the flags. He does not wait for his brother: here he comes!', true); if (U) ping(g, U); }
    if (T.stage >= 1 && !T.won) hunt(g, line(0));
    if (U && U.fled && !U.gone) { U.gone = g.time + 60; T.u = (T.u || 0) + 1; say(g, T.u > 1 ? 'Udal is wounded a second time, and his riders bring him back into the town.' : 'Udal is wounded, and his horse carries him off. He shouts that he will be back.'); }
    if (T.stage === 1 && T.u && !line(0).length) T.quiet ||= g.time;
    if (T.stage === 1 && T.u && (T.quiet || g.time > (T.wait1 ||= g.time + 40))) { T.stage = 2; T.lake = g.time; ping(g, LAKE); say(g, 'Now lead Prithviraj Chauhan to Kirat Sagar and hold the shore, so that your men can drink. Stay on the side away from the town: too near the wall, all Mahoba comes out.'); }
    if (T.stage === 2) {
      if (P && !P.housed && far(P, LAKE) < SHORE) { T.rest += dt; for (const u of own) if (far(u, LAKE) < SHORE && !(g.time - (u.lastHit || -9) < 4)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.006 * dt); }
      if (T.rest > 60 && !T.more) {
        T.more = 1; const [a, b] = START2, fresh = [...put(g, 'bhuvanaika', 0, O + a + 2, O + b), ...put(g, 'elephant', 0, O + a, O + b + 2), ...put(g, 'spearman', 0, O + a + 2, O + b + 4, 8, 4), ...put(g, 'swordsman', 0, O + a + 3, O + b - 3, 6, 3), ...put(g, 'archer', 0, O + a, O + b - 2, 7, 3)]; T.all += fresh.length;
        g.cmdMove(fresh, LAKE.x + 1, LAKE.y - 9, false); ping(g, spot(a, b)); say(g, 'Bhuvanaikamalla is here with the elephants and more foot soldiers. They are going to the lake.');
      }
      if (T.rest > 120 && !T.foray) { // riders from the town try the shore
        T.foray = 1; for (const u of [...put(g, 'horseman', 1, GATE2.x, GATE2.y, many(g, 6), 3), ...put(g, 'archer', 1, GATE2.x, GATE2.y - 2, many(g, 5), 3)]) u.line = 0; ping(g, GATE2); say(g, 'The north gate opens. A small band comes out to drive the men from the water.', true);
      }
      if (T.rest > 200 && !T.back) { T.back = 1; const at = spot(34, 6), more = [...put(g, 'udal', 1, at.x, at.y), ...put(g, 'horseman', 1, at.x, at.y + 2, many(g, 9), 4), ...put(g, 'rajput', 1, at.x + 3, at.y, many(g, 5), 3)]; for (const u of more) u.line = 0; ping(g, at); say(g, 'Udal again! He has ridden round to the north, and comes at the men who are drinking!', true); }
      if ((T.rest > REST && T.u > 1) || g.time > T.lake + 560 || line(1).filter((u) => u.lastHit > T.lake).length > 2) { T.stage = 3; T.alha = g.time; const u = line(1)[0]; if (u) ping(g, u); say(g, 'The army of Mahoba comes round the wall. Alha sends his foot soldiers first, spears and swords in close order.', true); }
    }
    // Alha with the main army before the town, and when it grows thin the guard from behind the wall
    if (T.stage < 2 && [...line(1), ...line(2)].some((u) => u.lastHit)) { T.stage = 3; T.alha = g.time; say(g, 'This is the whole army of Mahoba!', true); }
    if (T.stage === 3 && !T.won) {
      if (!T.back && g.time > T.alha + 50) { T.back = 1; T.u = 1; const at = spot(34, 6); for (const u of [...put(g, 'udal', 1, at.x, at.y), ...put(g, 'horseman', 1, at.x, at.y + 2, many(g, 9), 4)]) u.line = 0; ping(g, at); say(g, 'Udal is back, from the north!', true); }
      hunt(g, line(1));
      if (!T.second && line(1).length < 4) { T.second = g.time + by(0, g, { easy: 70, standard: 55, hard: 45 }); say(g, 'Alha’s foot soldiers fall back. More will come. Gather your men at the water and let them rest!'); }
      if (T.second && g.time < T.second) for (const u of own) if (far(u, LAKE) < SHORE && !(g.time - (u.lastHit || -9) < 4)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.008 * dt);
      if (T.second && g.time > T.second) {
        if (!T.guard) { T.guard = 1; for (const [type, q] of [['swordsman', 7], ['spearman', 7]]) for (const u of put(g, type, 1, GATE2.x, GATE2.y, many(g, q), 5)) u.line = 2; if (A) ping(g, A); say(g, 'Now Alha of Mahoba comes himself, on his elephant, and the guard of the town with him!', true); }
        hunt(g, line(2));
      } else if (line(2).some((u) => u.lastHit > T.alha)) T.second = g.time;
    }
    if (A && !T.a && (A.fled || A.hp < A.maxHp * 0.5) && (!T.guard || line(2).length > 9)) { A.fled = false; A.hp = A.maxHp * 0.5; if (!T.shield) { T.shield = 1; say(g, 'Alha’s men stand like a wall round his elephant. Thin them out first.'); } }
    if (A && A.fled && !A.gone) { A.gone = g.time + 60; T.a = 1; say(g, 'Alha turns his elephant, slowly, and leads it off the field.'); }
    for (const u of [U, A]) if (u && u.fled) { if (far(u, town) < 4 || g.time > u.gone) leave(g, u); else go(g, [u], town); }
    if (!T.won && T.stage === 3 && T.a && T.back && T.guard && !mine(g, 1, 'udal').some((u) => !u.fled)) {
      T.won = g.time; T.next = g.time + by(0, g, { easy: 40, standard: 36, hard: 8 }); T.tribute = TRIBUTE[g.difficulty] ?? 1; T.need = Math.ceil(T.all / 3);
      say(g, 'The field is won! King Paramardi pays silver, so that the army leaves. Now bring Prithviraj Chauhan and a third of your men home.');
      const few = T.need + (g.difficulty === 'hard' ? 6 : 10) - own.length; if (few > 0) { for (const u of put(g, 'spearman', 0, LAKE.x + 1, LAKE.y - 7, few, 4)) { u.over = 1; u.hp = Math.round(u.maxHp * 0.6); } say(g, 'The wounded who lay at the water of Kirat Sagar stand up again. They too want to go home.'); }
      for (const u of foes) { u.fled = true; u.home = 1; }
      const shut = []; VILLAGES.forEach((v, k) => { if (T.v[k] === 1) { shut.push(v.name); block(g, k); } });
      if (shut.length) say(g, `The army robbed ${names(shut)}. The people have closed the road and lit ${shut.length > 1 ? 'alarm fires' : 'an alarm fire'}.`, true);
      const way = openWay(T); if (way >= 0) for (const [k, v] of VILLAGES.entries()) if (v.road === way) ping(g, vspot(k)); ping(g, spot(...START2));
    }
    for (const u of mine(g, 1)) if (u.home) { if (far(u, town) < 5 || g.time > T.won + 40) leave(g, u); else go(g, [u], town); }
    guard(g, foes.filter((u) => u.village !== undefined || u.line === 9), 12);
    for (const u of mine(g, 1)) if (u.away && g.time > u.away) leave(g, u);

    if (T.won) {
      if (g.time > T.next) { // the pursuit
        T.wave++; T.next = g.time + by(0, g, { easy: 52, standard: 52, hard: 24 }); const more = put(g, 'horseman', 1, GATE2.x, GATE2.y, many(g, 5 + T.wave * 1.2), 4); if (T.wave > 1) more.push(...put(g, 'rajput', 1, GATE2.x + 2, GATE2.y - 2, many(g, T.wave * 0.9), 3));
        for (const u of more) u.line = 3; if (T.wave < 5) say(g, T.wave === 1 ? 'The gate of Mahoba opens again. Riders are coming after us!' : 'More riders from Mahoba. They ride faster than our elephants walk.', true); ping(g, GATE2);
      }
      [0, 1].forEach((k) => { // the last village before home: if its road is an enemy's road, riders wait there
        const at = vspot(k); if (T['wait' + k + 'r'] || !VILLAGES.some((v, n) => v.road === k && T.v[n] === 1) || own.filter((u) => far(u, at) < 13).length < 3) return;
        T['wait' + k + 'r'] = 1; const from = k ? spot(6, 67) : spot(14, 13); for (const u of [...put(g, 'horseman', 1, from.x, from.y, many(g, 6), 3), ...put(g, 'archer', 1, from.x + 2, from.y + 1, many(g, 4), 4)]) u.line = 3; say(g, 'The beacon has called more riders. They come out of the wood beside the road!', true); ping(g, from);
      });
      if (P && !T.near && g.time > T.won + 8 && foes.some((u) => u.line === 3 && far(u, P) < 13)) { T.near = 1; say(g, 'Their riders are close behind Prithviraj Chauhan. Let him ride ahead towards home, and turn some of your men to stop them!', true); ping(g, P); }
      hunt(g, foes.filter((u) => u.line === 3));
      for (const u of own) if (u.over && homeward(u) < 7) { if (u.type === 'prithviraj') T.king = g.time; T.safe++; leave(g, u); }
    }
    mend(g); for (const u of mine(g, 0)) if (u.fled && u.def.hero) { if (!u.gone) { u.gone = g.time + 4; say(g, `${u.def.name} is wounded. Two riders lead him home.`); if (T.won) T.safe++; } else if (g.time > u.gone) leave(g, u); }
    const left = marching(g).length;
    if (g.time > IDLE - 150 && !T.still && !led(g)) { T.still = 1; say(g, 'The army has not moved, and the scouts of Mahoba have counted every man. Lead it out in the next two minutes, or the raid is over!', true); }
    if (g.time > IDLE && !led(g)) { T.end = 'still'; g.over = 'defeat'; return; }
    if (!P && !T.king) { T.end = 'fallen'; g.over = 'defeat'; }
    else if (T.won ? T.safe + left < T.need : left < 5) { T.end = 'few'; g.over = 'defeat'; }
    else if (T.king && T.safe >= T.need && (!left || g.time > (T.wait ||= g.time + 25))) g.over = 'victory';
  },
  acts(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], out = []; if (!P) return out;
    VILLAGES.forEach((v, k) => {
      const d = far(P, vspot(k));
      if (!T.won && T.v[k] === 0 && d < 9) { if (T.silver) out.push({ key: 'buy' + k, label: `Buy grain in ${v.name} (silver: ${T.silver})` }); out.push({ key: 'take' + k, label: `Take the grain of ${v.name}` }); }
      if (T.won && T.v[k] === 1 && d < 18 && T.tribute) out.push({ key: 'back' + k, label: `Pay ${v.name} for its grain (silver: ${T.tribute})` });
    });
    return out;
  },
  act(g, key) {
    const T = g.task, k = +key.slice(-1), what = key.slice(0, -1), v = VILLAGES[k]; if (!v || !mahoba.acts(g).some((a) => a.key === key)) return;
    if (what === 'back') {
      T.tribute--; T.v[k] = 3; for (const u of mine(g, 1)) if (u.village === k && u.type !== 'villager') { u.fled = true; u.away = g.time + 14; g.cmdMove([u], vspot(k).x - 3, vspot(k).y - 3, false); }
      for (const b of g.ents) if (b.type === 'beacon' && b.village === k) b.lit = false; say(g, `The headman of ${v.name} counts the silver twice. Then he has the road opened.`); return;
    }
    T.v[k] = what === 'buy' ? 2 : 1; if (what === 'buy') T.silver--;
    for (const u of soldiers(g, 0)) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * FOOD);
    if (what === 'take') for (const u of mine(g, 1, 'villager')) if (u.village === k) { u.run = g.time + 11; u.order = null; g.cmdMove([u], u.x * 2 - vspot(k).x + (u.id % 5) - 2, u.y * 2 - vspot(k).y - 7, false); }
    say(g, what === 'buy' ? `${v.name} is paid what the grain is worth. The men cook and eat, and the people wave when the army rides on.` : `Your men take the grain of ${v.name} and eat well. Nobody is hurt, but the people will remember it.`, what === 'take');
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], U = mine(g, 1, 'udal')[0], A = mine(g, 1, 'alha')[0], men = soldiers(g, 0), part = (u) => (u && !u.fled ? Math.max(0, (u.hp / u.maxHp - 0.25) / 0.75) : 0);
    const shut = VILLAGES.filter((v, k) => T.v[k] === 1).map((v) => v.name);
    if (!T.won) return [
      ...(T.stage < 1 ? ['Ride round the wood to the lake Kirat Sagar, with Prithviraj Chauhan'] : T.stage === 2 ? [{ text: far(P || LAKE, LAKE) < SHORE ? 'Let your men drink at Kirat Sagar' : 'Bring Prithviraj Chauhan to the shore of Kirat Sagar', bar: Math.min(1, T.rest / REST) }] : []),
      ...(U && !U.fled && T.stage ? [{ text: 'Drive Udal of Mahoba from the field', bar: part(U), bad: true }] : []), ...(T.stage === 3 && !T.a ? [{ text: 'Drive Alha of Mahoba from the field', bar: part(A), bad: true }] : []),
      { text: 'The strength of your men', bar: men.reduce((s, u) => s + u.hp, 0) / Math.max(1, men.reduce((s, u) => s + u.maxHp, 0)) },
      ...(shut.length ? [`Robbed: ${names(shut)}`] : []), `Keep Prithviraj Chauhan safe${health(P)}`];
    return [{ text: T.safe < T.need ? `Home to the west: ${T.safe} of ${T.need} men` : `Home to the west: ${T.safe} men`, bar: Math.min(1, T.safe / T.need) }, T.king ? 'Prithviraj Chauhan is safe' : `Bring Prithviraj Chauhan home${health(P)}`, ...(shut.length ? [`Closed: ${names(shut)}`, ...(openWay(T) >= 0 ? [`Open road: past ${names(VILLAGES.filter((v) => v.road === openWay(T)).map((v) => v.name).reverse())}`] : [])] : ['Every village lets the army pass']), `Riders behind you: ${mine(g, 1).filter((u) => u.line === 3).length}. Still out: ${men.length}`];
  },
  risks: (g) => { const T = g.task, n = marching(g).length; return [T.king ? { text: 'Prithviraj Chauhan is safe' } : alive('Prithviraj Chauhan', mine(g, 0, 'prithviraj')[0]), T.won ? atLeast(T.safe + n, T.need, true) : atLeast(n, 5, true)]; },

  truth: '<b>What happened in 1182 or 1183:</b> Prithviraj Chauhan’s inscriptions at Madanpur say that he laid the Chandela land waste. That means villages, not only armies, and it was worse than in our game. As far as we know, he did not keep the land. Paramardi was still king ten years after Prithviraj Chauhan was dead. Alha and Udal are loved to this day in the songs of Bundelkhand, but no paper of their own time names them. In the ballad Udal dies in this war. The lakes, the ridge and the hill lie here as they do today, and the lakes are older than this war. The villages carry names from Paramardi’s inscriptions, but how the raid went, road by road, nobody knows. What it certainly did was to make one more neighbour an enemy. When the army of Ghor came a few years later, the great kings of the north did not all stand together.',
  ending(g) {
    const T = g.task, robbed = T.v.filter((q) => q === 1 || q === 3).length;
    if (g.over === 'victory') return ['Home again', `${T.safe} of the ${T.all} men came back. ${robbed ? 'The villages would not forget that they had been robbed.' : 'The villages would not forget that they had been paid.'}`];
    return T.end === 'still' ? ['The army never set out', 'The army waited until all of Mahoba knew where it lay. Then it went home without a battle.'] : T.end === 'few' ? ['Too few came home', 'A raid is won only when the men are home again. Most of them stayed behind in Bundelkhand.'] : ['Prithviraj Chauhan is wounded and carried away', 'He had wanted the Chandela king to know his name. Now the singers of Mahoba had it.'];
  },
};
const marching = (g) => mine(g, 0).filter((u) => u.type !== 'villager' && u.type !== 'countryfolk'); // the village stays where it is: only who marches is counted
const openWay = (T) => [0, 1].find((k) => VILLAGES.every((v, n) => v.road !== k || T.v[n] !== 1)) ?? -1; // the road on which no village was robbed
function work(g, u) { const f = g.findNode(u.x, u.y, 'food', 9, u); if (f) g.cmdGather([u], f); }
function block(g, k) { // the road through a robbed village is closed: its men stand across it, and a beacon burns
  const v = VILLAGES[k], at = spot(...v.post);
  for (const u of station([...put(g, 'spearman', 1, at.x, at.y, many(g, 8), 4), ...put(g, 'archer', 1, at.x - 2, at.y + 2, many(g, 8), 4)])) u.village = k;
  for (const b of g.ents) if (b.type === 'beacon' && b.village === k) b.lit = true; ping(g, at);
}
