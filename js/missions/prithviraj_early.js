// The first two chapters of Prithviraj Chauhan: The Cousin (about 1180) and Mahoba (about 1182). Facts and sources: docs/campaigns.md, "Prithviraj".
import { O, put, raise, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort } from './kit.js';
import { many, far, slant, bump, off, hillside, begin, know, mapped, ping, near, go, spot, beacon } from './pratap_land.js';

const names = (list) => (list.length > 1 ? `${list.slice(0, -1).join(', ')} and ${list[list.length - 1]}` : list[0] || '');
const calm = (b) => { if (b) { b.fled = true; b.cooldown = 1e9; } return b; }; // a house of people who do not fight: nobody attacks it, and nobody shoots from it
const by = (_, g, list) => list[g.difficulty] ?? list.standard;

// ================================================================ The Cousin, about 1180
const FT = { x0: 20, y0: 20, x1: 43, y1: 43 }, HALL = spot(32, 32), CIRCLE = 12, OBEY = 7; // how far the king's voice carries; seconds a chief goes on with an order after the king has left him
const GATES = { south: spot(32, 44.5), east: spot(44.5, 32) }, AWAY = spot(...slant(12, 9));
const CHIEFS = [
  { type: 'kadambavasa', name: 'Kadambavasa', at: [33, 60], men: [['spearman', 9, 5], ['archer', 7, 5]], gate: 'south', more: { spearman: 4, archer: 3 }, camp: [35, 66] },
  { type: 'skanda', name: 'Skanda', at: [60, 33], men: [['horseman', 9, 3]], gate: 'east', more: { horseman: 4 }, camp: [66, 36] },
  { type: 'bhuvanaika', name: 'Bhuvanaikamalla', at: [58, 58], men: [['elephant', 2, 2], ['spearman', 4, 4]], gate: 'south', more: { elephant: 1 }, camp: [63, 65] },
];
const WORKS = [ // what the cousin holds outside the walls
  { name: 'the granary', at: [12, 49], raise: [['storehouse', 9, 45], ['tower', 14, 46], ['house', 8, 50]], men: { spearman: 7, archer: 4 }, won: 'The granary is yours. Your men eat their fill.' },
  { name: 'the horse yard', at: [49, 12], raise: [['stable', 45, 8], ['tower', 46, 14], ['house', 51, 7]], men: { horseman: 5, swordsman: 5 }, won: 'The horse yard is yours, and four riders take fresh horses.' },
];
const DAY = { easy: 660, standard: 600, hard: 570 }, START = { easy: 45, standard: 34, hard: 28 };
const LAND1 = { roads: [[slant(140, -6), slant(118, -3), [52, 54], [46, 50], [36, 50], [33, 45]], [[52, 54], [50, 46], [50, 36], [45, 33]], [[33, 45], [24, 52], [12, 49]], [[45, 33], [52, 24], [49, 12]], [slant(12, 9), [22, 10], [30, 17], [31, 20]]], pond: slant(122, 34) };
const walls1 = (x, y) => Math.max(FT.x0 - x, x - FT.x1, FT.y0 - y, y - FT.y1); // below 0: inside the fort
const plain1 = (x, y) => { const s = x + y, d = x - y; return (Math.hypot((s - 88) / 50, d / 55) - 1) * 26 + (bump(x, y, 7) - 0.5) * 6; };
const open1 = (x, y) => Math.min(plain1(x, y), walls1(x, y) - 3.5 + (bump(x, y, 3) - 0.5) * 2, off(x, y, LAND1.roads[4]) - 2.4, Math.hypot(x - 11, y - 48) - 8, Math.hypot(x - 48, y - 11) - 8);
const pond1 = (x, y) => { const [a, b] = LAND1.pond, s = x + y - a - b, d = x - y - a + b; return Math.hypot(s / 11, d / 9) - 1 + (bump(x, y, 3) - 0.5) * 0.35; };

export const gudapura = {
  names: ['Prithviraj', 'Nagarjuna'], flags: ['chauhan', null], weather: 'fair', nobuild: true, notrain: true, aged: 60, // both sides are Chauhans; the flag of the house flies over its king
  land: {
    woods: 'dry', starts: [slant(116, 0), [32, 32]], soil: [1.05, 0.98, 0.9], inland: true, water: (x, y) => (pond1(x, y) < 0 ? 1 : 0),
    grow: (x, y, rnd) => (pond1(x, y) < 0.45 ? null : hillside(open1(x, y), rnd, 0.3) || (walls1(x, y) > 9 && LAND1.roads.every((r) => off(x, y, r) > 3) && bump(x + 40, y, 5) > 0.82 && rnd() < 0.35 ? 'tree' : null)),
    earth: (x, y) => (walls1(x, y) < 1.5 && bump(x, y, 4) > 0.25) || LAND1.roads.some((r) => off(x, y, r) < 1.2) || pond1(x, y) < 0.35 || bump(x, y + 60, 7) > 0.62,
    keep: () => true, roads: LAND1.roads,
    sights: [['well', 40.5, 62.5], ['cart', 44.5, 65.5], ['cow2', 46.1, 66.6], ['haystack', 6.5, 48.5], ['haystack', 7.6, 53.5], ['cow', 14.5, 56.5], ['cow3', 17.5, 58.5], ['well', 55.5, 12.5], ['haystack', 53.5, 10.5], ['herostone', 28.5, 53.5], ['peafan', 66.5, 60.5], ['cow', 71.5, 40.5]],
  },
  story: 'You are <b>Prithviraj</b>, about fourteen years old. You have been king since you were eleven, but your mother and her ministers ruled for you. Now you rule alone, and your cousin Nagarjuna wants to see whether you can. He has taken the fort of Gudapura and calls himself lord there. Three commanders have come with their men. They look at you more than at the fort. Stay near them, and they will fight. Win their trust, and they will follow you anywhere.',
  hint: 'A commander obeys only when Prithviraj is near him. Win their trust, break a gate and beat Devabhata.',

  setup(g) {
    begin(g, { g: CHIEFS.map((c) => ({ trust: START[g.difficulty] || START.standard, led: -99, n: 0 })), works: [0, 0], next: 34, wave: 0, said: 0 });
    fort(g, { x0: O + FT.x0, y0: O + FT.y0, x1: O + FT.x1, y1: O + FT.y1, gates: [['s', 10], ['e', 10], ['n', 9]] });
    calm(raise(g, 'town', 1, O + 28, O + 28)); for (const [k, x, y] of [['tower', 37, 40], ['tower', 40, 37], ['tower', 24, 40], ['tower', 40, 24], ['barracks', 34, 34]]) raise(g, k, 1, O + x, O + y);
    for (const [k, x, y] of [['house', 22, 22], ['house', 26, 22], ['house', 22, 27], ['house', 35, 23], ['house', 22, 33], ['storehouse', 38, 29], ['house', 28, 38]]) calm(raise(g, k, 1, O + x, O + y));
    WORKS.forEach((w, k) => {
      for (const [type, x, y] of w.raise) { const b = raise(g, type, 1, O + x, O + y); if (type === 'tower') b.work = k; else calm(b); }
      for (const [type, n] of Object.entries(w.men)) for (const u of station(put(g, type, 1, O + w.at[0], O + w.at[1], many(g, n), 3))) u.work = k;
    });
    for (const [x, y] of [[13, 52], [17, 50]]) calm(raise(g, 'farm', 1, O + x, O + y));
    for (const [type, x, y, n, w] of [['swordsman', 32, 40, 7, 4], ['swordsman', 40, 32, 7, 2], ['spearman', 36, 38, 9, 3], ['horseman', 37, 35, 8, 3], ['archer', 32, 41, 6, 6], ['archer', 41, 32, 6, 2]]) station(put(g, type, 1, O + x, O + y, many(g, n), w));
    station([...put(g, 'devabhata', 1, O + 33, O + 36), ...put(g, 'nagarjuna', 1, O + 32, O + 35)]);
    CHIEFS.forEach((c, k) => {
      const own = put(g, c.type, 0, O + c.at[0], O + c.at[1] - 1); let row = 1;
      for (const [type, n, wide] of c.men) { own.push(...put(g, type, 0, O + c.at[0], O + c.at[1] + row, n, wide)); row += 2; }
      for (const u of station(own)) u.chief = k; g.task.g[k].n = own.length;
    });
    for (const { camp: [x, y] } of CHIEFS) calm(raise(g, 'camp', 0, O + x, O + y));
    put(g, 'prithviraj', 0, O + 50, O + 50); put(g, 'rajput', 0, O + 52, O + 52, 5, 3);
    know(g, (x, y) => open1(x, y)); mapped(g); for (const p of g.players) p.popCap = 60;
  },
  rings(g) { const P = mine(g, 0, 'prithviraj')[0]; return P && !g.task.won && g.task.g.some((q) => !q.loyal && !q.gone) ? [{ x: P.x, y: P.y, r: CIRCLE }] : []; },

  judge(g) {
    const T = g.task, P = hero(g, 'prithviraj', 'Prithviraj'), foes = soldiers(g, 1), dt = g.time - (T.now ?? g.time); T.now = g.time;
    if (!T.said && g.time > 4) { T.said = 1; say(g, 'Three commanders, three camps. Each obeys only inside the circle of flowers round Prithviraj. Fight beside a commander, and he will learn to trust you. The wounded recover at the tents.'); }

    // the three commanders and their trust
    CHIEFS.forEach((c, k) => {
      const G = T.g[k]; if (G.gone) return;
      const men = mine(g, 0).filter((u) => u.chief === k && !u.fled), lead = men.find((u) => u.type === c.type) || men[0];
      if (!men.length) { G.gone = 1; say(g, `Nobody is left of the men of ${c.name}.`, true); return; }
      const led = P && far(P, lead) < CIRCLE, fight = men.some((u) => g.time - (u.lastHit || -99) < 3 || (u.order && u.order.t === 'attack' && u.anim === 'attack'));
      G.x = lead.x; G.y = lead.y; G.near = !!led;
      if (led) G.led = g.time;
      if (!G.loyal && !T.won) {
        const lost = (G.was ?? men.length) - men.length; G.was = men.length;
        G.trust += dt * (led ? (fight ? 1.55 : 0.1) : fight ? -0.45 : -0.05) - lost * (led ? 1 : 4);
        if (G.trust >= 100) {
          G.loyal = 1; G.trust = 100; for (const u of men) { u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.4); u.post = null; }
          for (const [type, n] of Object.entries(c.more)) for (const u of put(g, type, 0, O + c.camp[0], O + c.camp[1] + 3, n, 4)) { u.chief = k; g.cmdMove([u], lead.x, lead.y, true); }
          say(g, `${c.name} raises his hand to you, and sends for the men he had kept back. From now on he follows wherever you send him.`); ping(g, lead);
        } else if (G.trust <= 0) {
          G.gone = 1; for (const u of men) { u.fled = true; u.home = 1; } say(g, `${c.name} turns his men round. “This is a boy’s war,” he says, and goes home.`, true); ping(g, lead);
        } else if (G.trust < 16 && !G.warned) { G.warned = 1; say(g, `${c.name} is losing patience with you. Go to him, and fight beside him!`, true); }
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
      if (told && g.time > (G.told || 0)) { G.told = g.time + 22; say(g, `The men of ${c.name} look round for you, and stay where they are. Ride to them first.`, true); }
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
        const k = target(); if (k !== undefined) { T.aim = k; T.go = g.time + by(0, g, { easy: 11, standard: 9, hard: 8 }); const gate = CHIEFS[k].gate; ping(g, GATES[gate]); say(g, `The ${gate} gate is opening. They have seen that you are not with ${CHIEFS[k].name}!`, true); }
      }
      if (T.aim !== undefined && g.time > T.go) {
        const k = T.aim, from = GATES[CHIEFS[k].gate], pick = yard.filter((u) => u.def.cls !== 'archer').sort((a, b) => far(a, from) - far(b, from)).slice(0, many(g, 6 + T.wave * 0.6)); T.wave++; T.aim = undefined; T.next = g.time + by(0, g, { easy: 58, standard: 50, hard: 46 });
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
      T.relief = 1; const at = spot(...slant(34, -40)), more = [...put(g, 'horseman', 1, at.x, at.y, many(g, 14), 5), ...put(g, 'rajput', 1, at.x, at.y + 3, many(g, 7), 4)]; for (const u of more) u.ride = 1;
      ping(g, at); say(g, 'Dust in the north! Nagarjuna’s hired riders have come after all.', true);
    }
    hunt(g, foes.filter((u) => u.ride));

    // the gate is down: the cousin rides away, Devabhata stays
    if ((broken || yard.length < 6) && !T.gone && N) { T.gone = g.time; N.fled = true; say(g, 'Nagarjuna mounts his horse. He rides out by the north gate and leaves his men behind!'); }
    if (broken && !T.fallen) { T.fallen = 1; CHIEFS.forEach((c, k) => { const G = T.g[k]; if (G.near && !G.loyal && !G.gone) G.trust = Math.min(99, G.trust + 25); }); say(g, 'The gate is down! Devabhata gathers the garrison before the hall. He will not run.'); }
    if (N && N.fled) { if (far(N, AWAY) < 6) leave(g, N); else go(g, [N], AWAY); }
    if (Dev && !Dev.fled && yard.length > 4 && Dev.hp < Dev.maxHp * 0.5) { Dev.hp = Dev.maxHp * 0.5; if (!T.shield) { T.shield = 1; say(g, 'His men crowd round Devabhata. Thin them out first.'); } }
    if (!T.won && (!Dev || Dev.fled)) {
      T.won = g.time; for (const u of mine(g, 1)) if (u !== N) { u.fled = true; g.cmdStop([u]); }
      say(g, 'Devabhata lays down his sword, and the garrison does the same. Gudapura is yours. Nobody touches the families in the hall.');
    }
    mend(g); for (const u of mine(g, 0)) if (u.fled && u.def.hero && !u.home) { if (!u.gone) { u.gone = g.time + 4; say(g, `${u.def.name} is wounded and is led away.`); } else if (g.time > u.gone) leave(g, u); }
    if (!P) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.g.every((q) => q.gone) && !T.won) { T.end = 'alone'; g.over = 'defeat'; } else if (T.won && g.time > T.won + 8) g.over = 'victory';
  },

  tasks(g) {
    const T = g.task, P = mine(g, 0, 'prithviraj')[0], D = mine(g, 1, 'devabhata')[0], late = (DAY[g.difficulty] || DAY.standard) - g.time;
    if (T.won) return ['Gudapura is yours'];
    const out = [T.fallen ? { text: 'Beat Devabhata before the hall', bar: D ? Math.max(0, (D.hp / D.maxHp - 0.25) / 0.75) : 0, bad: true } : 'Break a gate of Gudapura with the elephants'];
    CHIEFS.forEach((c, k) => { const G = T.g[k]; out.push(G.gone ? `${c.name} is gone` : G.loyal ? `${c.name} follows you anywhere` : { text: `${c.name} ${G.near ? 'listens to you' : 'waits for you'}`, bar: G.trust / 100, bad: G.trust < 20 }); });
    if (!T.relief) out.push(`Riders for Nagarjuna in ${clock(Math.max(0, late))}`);
    out.push(`Keep Prithviraj alive${health(P)}`);
    return out;
  },

  truth: '<b>What happened about 1180:</b> Prithviraj took the fort. His cousin Nagarjuna escaped and is not heard of again; his wife, his mother and his followers were captured. Devabhata, who held on, lost. The only account is a poem written at Prithviraj’s own court. It is proud of cruel things: it tells of the heads of the defeated hung over the gate of Ajmer. Kadambavasa, Bhuvanaikamalla and Skanda are real names from his reign. That they were here, and had to be won over, is our idea. Nobody knows for certain where Gudapura lay; some think of Gurgaon. So the first deed we know of him was a war inside his own family.',
  ending(g) {
    if (g.over === 'victory') { const n = CHIEFS.filter((c, k) => g.task.g[k].loyal).map((c) => c.name); return ['Gudapura is yours', n.length ? `${names(n)} ${n.length > 1 ? 'ride' : 'rides'} home beside you, and not in front of you any more. Of the cousin there is only dust on the northern road.` : 'The fort has fallen, but the commanders ride home in silence. They have obeyed you. They do not yet trust you.']; }
    return g.task.end === 'alone' ? ['You are alone', 'One after another they have gone home. A king whom nobody follows is only a boy on a horse.'] : ['Prithviraj has fallen', 'Your cousin has the throne that he wanted, and the three commanders bow to the new king.'];
  },
};
