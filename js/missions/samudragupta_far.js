// Samrat Samudragupta, chapters 2 and 3: the kings of the forest, and the road to Kanchi. Facts and sources: docs/campaigns.md, "Samudragupta"; the ground: docs/places/khoh.md, docs/places/kanchi.md.
import { UNITS } from '../data.js';
import valleys from '../lands/khoh.js';
import plain from '../lands/kanchi.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, fort, alive, until } from './kit.js';
import { many, far, begin, know, mapped, ping, spot, calm, go, cheer, near } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' || UNITS[type].cls === 'chariot' ? 2.8 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const tough = (us, k) => { for (const u of [us].flat()) { u.maxHp = Math.round(u.maxHp * k); u.hp = u.maxHp; } };
const made = new Map(), called = (u, name, desc) => { const k = u.type + name; if (!made.has(k)) made.set(k, { ...UNITS[u.type], name, desc }); if (u.def !== made.get(k)) u.def = made.get(k); }; // the same figure under his own name
const free = (u) => { u.fled = false; u.order = null; u.path = null; };

// ================================================================ 2. The Kings of the Forest, about 345. The ground: docs/places/khoh.md.
// Each king of the forest stands in his own valley, his men on the road before him and he himself behind them. A second path leads to his back.
// Whoever wounds the king wins all his men, and they fight for you from then on. Whoever cuts down half of his men first loses him: he goes with the rest to the great king in the long valley.
// The army lives on what it carries. Every king who joins brings grain. When the great king is attacked, all who are still their own masters come to his help.
export const KINGS = [
  { name: 'King of the Spring', at: [53.5, 69], men: [60, 61], path: [63.5, 76], folk: { spearman: 9, archer: 7 }, gift: 'His people know the healing plants. The wounded are cared for.', desc: 'Lord of a valley with good water. His name is not written anywhere.' },
  { name: 'King of the Bamboo', at: [35.5, 41.5], men: [38.5, 31], path: [48, 43], folk: { swordsman: 8, archer: 8 }, gift: 'His men cut paths where others see only leaves.', desc: 'Lord of a narrow valley below the high plateau. His name is not written anywhere.' },
  { name: 'King of the Elephants', at: [31, 13], men: [39.5, 7], path: [34.5, 25], folk: { spearman: 7, archer: 5, elephant: 2 }, gift: 'Two elephants from the forest walk with us now.', desc: 'His people catch and tame the elephants of the forest. His name is not written anywhere.' },
  { name: 'King of the Southern Wood', at: [98, 81.5], men: [104, 72], path: [88, 73], folk: { archer: 11, spearman: 6 }, gift: 'His archers do not waste an arrow.', desc: 'Lord of the woods behind the southern ridge. His name is not written anywhere.' },
  { name: 'King of the Long Valley', at: [45, 102], men: [49.5, 94.5], folk: { spearman: 18, archer: 16, swordsman: 16, elephant: 3 }, desc: 'The oldest of the forest kings. The others go to him when they need advice. His name is not written anywhere.' },
].map((q) => ({ ...q, at: spot(...q.at), men: spot(...q.men), path: q.path && spot(...q.path) }));
export const KHOH = spot(86, 27), GREAT = 4;
const GRAIN = { easy: 345, standard: 315, hard: 180 }, BRINGS = 60, SPARE = { easy: 0.4, standard: 0.5, hard: 0.5 }; // seconds the grain lasts; what every king brings; so many of his men must live: on Hard he is lost with fewer, on Easy and Medium he yields then, but brings less grain (the men of the Samrat do not strike them: spared, js/game.js)
const LEFT = { easy: 0.6, standard: 0.5, hard: 0.4 }; // the great king can be wounded when no more of his men are left
const count = (g, k) => mine(g, 1).filter((u) => u.k === k && !u.lord && !u.fled).length;

export const forestkings = {
  names: ['Guptas', 'Kings of the forest'], flags: ['gupta', 'forest'], weather: 'fair', nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.6, hard: { camp: { king: [] } }, most: 85, comes: 'The march into the forest begins', near: 'The scouts know the first path. One minute more.', here: 'The scouts know the first path. The army can go into the forest.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer'], stable: ['horseman'] } },
  land: valleys.with({ starts: [valleys.marks.Khoh, valleys.marks.Rock], sights: [['well', 90.5, 30.5], ['well', 57.5, 66.5], ['cart', 83.5, 22.5], ['haystack', 91.5, 22.5], ['haystack', 101.5, 79.5], ['banana', 33.5, 36.5], ['log1', 36.5, 10.5]] }),
  story: '<b>Samrat Samudragupta</b> ruled the great plain. But south of it the hills begin, and in every valley of the hills ruled another king. The forest kings paid nobody, and no army had ever counted them. He could have fought them one by one until the valleys were empty. But then he would have ruled over trees. He needed these men. They knew the paths to the south, and he wanted to go there. So win them. Every king stands behind his warriors, and a second path leads to every king.',
  hint: 'Gather, build and train soldiers first. Take the back path and go straight for the king. Spare his men, for they will soon be with us.',

  setup(g) {
    begin(g, { k: KINGS.map(() => 0), first: KINGS.map(() => 0), grain: GRAIN[g.difficulty], said: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 240; }
    know(g, valleys.open); clear(g, (e) => far(e, KHOH) < 8 || KINGS.some((q) => far(e, q.at) < 4.5 || far(e, q.men) < 5));
    for (const [x, y] of [[-7, -5], [-3, -8], [3, -8], [7, -4], [6, 4]]) calm(raise(g, 'camp', 0, Math.floor(KHOH.x) + x, Math.floor(KHOH.y) + y));
    KINGS.forEach((q, k) => { for (const [x, y] of k === GREAT ? [[-6, -3], [-5, 3], [2, 5], [-2, -7], [6, 4], [-9, 1]] : [[-5, -2], [3, 4], [-3, 4], [4, -4]]) { const b = calm(raise(g, k === 2 && x === 3 ? 'elephantpen' : 'house', 1, Math.floor(q.at.x) + x, Math.floor(q.at.y) + y)); if (b) b.k = k; } });
    mapped(g);
    const S = put(g, 'samudragupta', 0, KHOH.x, KHOH.y)[0]; S.umbrella = true;
    tough([...ranks(g, 'guardsman', 0, KHOH.x, KHOH.y + 2, 6, 6), ...ranks(g, 'swordsman', 0, KHOH.x, KHOH.y + 4, 10, 5), ...ranks(g, 'spearman', 0, KHOH.x - 7, KHOH.y + 2, 8, 4), ...ranks(g, 'archer', 0, KHOH.x, KHOH.y + 7.5, 8, 4), ...ranks(g, 'horseman', 0, KHOH.x + 7, KHOH.y + 1, 6, 3)], { easy: 1.8, standard: 1.6, hard: 1.35 }[g.difficulty]);
    KINGS.forEach((q, k) => {
      const lord = put(g, k === GREAT ? 'valleyking' : 'forestking', 1, q.at.x, q.at.y)[0]; lord.lord = 1; if (k === GREAT) lord.umbrella = true; lord.prize = 1; const us = [];
      let row = -1.5; for (const [type, n] of Object.entries(q.folk)) { us.push(...ranks(g, type, 1, q.men.x, q.men.y + row, type === 'elephant' ? n : many(g, n), 6)); row += type === 'elephant' ? 3 : 3; }
      if (k === GREAT) tough(lord, { easy: 1.6, standard: 3.4, hard: 4 }[g.difficulty]); tough(us, k === GREAT ? { easy: 1.1, standard: 1.7, hard: 2.4 }[g.difficulty] : 1.7); for (const u of station([lord, ...us])) u.k = k; if (k !== GREAT) for (const u of us) u.spared = lord.id; g.task.first[k] = us.length;
    });
  },

  judge(g) {
    const T = g.task, S = hero(g, 'samudragupta', 'Samrat Samudragupta'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const done = (end, over) => { T.end = end; g.over = over; };
    for (const u of mine(g, 0)) if (u.lord) { called(u, KINGS[u.k].name, 'He has bowed to the Samrat, and now he fights at his side.'); if (u.fled) { T.hurt ||= {}; if (!T.hurt[u.k]) { T.hurt[u.k] = 1; say(g, `The ${KINGS[u.k].name} is wounded and is led away.`); } if (far(u, KHOH) < 6) leave(g, u); else go(g, [u], KHOH); } }
    for (const u of mine(g, 1)) if (u.lord) called(u, KINGS[u.k].name, KINGS[u.k].desc);
    if (T.won) { if (g.time > T.won + 9) done('won', 'victory'); return; }
    if (!S) return done('king', 'defeat');
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'Five valleys, five kings. The rings show the back paths. The one to the King of the Southern Wood is near.', false, KINGS[3].path); ping(g, KINGS[3].path); }
    if (T.said === 1 && g.time > 14) { T.said = 2; say(g, 'The village is too far away: the army has only the grain on its carts. When it is gone, the army must go home. Every king who joins brings more grain, and men.'); }

    T.grain = Math.max(0, T.grain - dt); if (T.grain < 60 && !T.thin) { T.thin = 1; say(g, T.drums ? 'The sacks are nearly empty! Wound the great king now.' : 'The sacks are nearly empty! Win the next king, he brings grain.', true); } if (T.grain > 80) T.thin = 0;
    if (!T.grain) return done('hunger', 'defeat');

    const foes = soldiers(g, 1);
    // the great king: his men stand before him until every king who hurries to him is there and most of them are beaten. When he is first hard pressed, the last men of the valley come down from the hills
    const old = mine(g, 1).find((u) => u.lord && u.k === GREAT); if (old && !T.won) {
      const his = foes.filter((u) => !u.lord && (u.k === GREAT || (T.drums && T.k[u.k] < 2))), way = T.drums && (foes.some((u) => u.k !== GREAT && T.k[u.k] < 2 && far(u, KINGS[GREAT].at) > 16) || (g.time < T.drums + 60 && mine(g, 1).some((u) => u.off))); T.his = Math.max(T.his || 0, his.length);
      T.shield = !T.last || g.time < T.last + 20 || way || his.length > T.his * LEFT[g.difficulty];
      old.behind = T.shield && !!T.last && old.hp <= old.maxHp * 0.51; if (T.shield && (old.fled || old.hp < old.maxHp * 0.5)) { old.fled = false; old.hp = old.maxHp * 0.5; if (!T.last) { T.last = g.time; const from = KINGS[GREAT].at, more = [...ranks(g, 'spearman', 1, from.x - 4, from.y - 6, many(g, g.difficulty === 'hard' ? 9 : 7), 5), ...ranks(g, 'archer', 1, from.x + 4, from.y - 6, many(g, g.difficulty === 'hard' ? 6 : 5), 5)]; tough(more, 1.2); for (const u of station(more)) u.k = GREAT; say(g, 'The guard closes around the great king, and the last men of the valley come down from the hills. Beat them first!', true); ping(g, from); } }
    }
    if (T.said > 1) KINGS.forEach((q, k) => { if (k !== GREAT && T.k[k] === 0 && !T.drums && !(T.stood ||= {})[k] && near(g, 0, q.path, 4.5).length > 5) { T.stood[k] = 1; say(g, `Nobody has seen us yet. Now into the village: right-click on the ${q.name} himself.`, false, q.at); ping(g, q.at); } });
    KINGS.forEach((q, k) => { // 0 at home, 1 fights, 2 yours, 3 has gone to the great king
      const lord = mine(g, 1).find((u) => u.lord && u.k === k), folk = foes.filter((u) => u.k === k && !u.lord); if (!lord) return;
      const few = k !== GREAT && folk.length < T.first[k] * SPARE[g.difficulty], tired = few && g.difficulty !== 'hard';
      if (T.k[k] < 2 && (lord.fled || tired)) { // he is wounded and yields
        if (k === GREAT) { T.won = g.time; for (const u of mine(g, 1)) { u.fled = true; u.order = null; } say(g, 'The old king of the Long Valley lays his bow on the ground before the Samrat. Then he offers him water.'); return; }
        T.k[k] = 2; T.grain += tired ? BRINGS * 0.6 : BRINGS; for (const u of [lord, ...folk]) { delete u.spared; delete u.prize; u.owner = 0; g.players[1].pop -= u.def.pop; g.players[0].pop += u.def.pop; free(u); u.post = null; u.hp = Math.max(u.hp, u.maxHp * (u.lord ? 0.6 : 0.75)); }
        for (const b of g.active) if (b.kind === 'building' && b.k === k) b.owner = 0; for (const u of soldiers(g, 0)) if (u.order && u.order.t === 'attack') u.order = null;
        if (k === 0) cheer(g, 0.5); else cheer(g, 0.15); say(g, tired ? `Many of his men are dead. The ${q.name} bows, but he brings only a little grain. Next time go for him, not for his men.` : `The ${q.name} bows, and ${folk.length} men come over to us. ${q.gift}`); ping(g, lord); return;
      }
      if (T.k[k] < 2 && few) { T.k[k] = 3; say(g, `Too many of his men are dead. The ${q.name} will not serve the Samrat now. He goes to the great king in the Long Valley.`, true); for (const u of [lord, ...folk]) { delete u.spared; u.fled = true; u.off = 1; } }
      if (T.k[k] === 0 && !(T.drums && k !== GREAT)) { const met = [lord, ...folk].some((u) => near(g, 0, u, u.lord ? 8 : k === GREAT ? 7 : 9).length); if (met) { T.k[k] = 1; if (k === GREAT) { say(g, 'Drums in the Long Valley! Every king who is still free will come to his help.', true); T.drums = g.time; } else if (!(T.seen ||= {})[k]) { T.seen[k] = 1; say(g, `The men of the ${q.name} have seen us. The army goes for him, not for them. Right click on him!`, false, lord); } ping(g, lord); } }
      if (T.k[k] === 1) { if (k !== GREAT && ![lord, ...folk].some((u) => near(g, 0, u, 13).length)) T.k[k] = 0; hunt(g, [...folk, lord].filter((u) => near(g, 0, u, 17).length)); }
      else if (T.k[k] === 0 && !T.drums) guard(g, [lord, ...folk], 9);
      if (T.drums && k !== GREAT && T.k[k] < 2) { const G = KINGS[GREAT].at; T.k[k] = 0; for (const u of [lord, ...folk]) if (!u.order) { if (far(u, G) > 12) g.cmdMove([u], G.x, G.y, true); else hunt(g, [u]); } }
    });
    for (const u of mine(g, 1)) if (u.off) { if (far(u, KINGS[GREAT].men) < 7) { u.off = 0; free(u); u.k = GREAT; if (u.lord) { u.fled = true; leave(g, u); } else { station([u]); u.hp = u.maxHp; } } else go(g, [u], KINGS[GREAT].men); }
  },

  rings(g) { // the back paths; and whoever fights: the king himself
    const T = g.task, out = []; KINGS.forEach((q, k) => { if (k !== GREAT && T.k[k] === 0 && !T.drums) out.push({ x: q.path.x, y: q.path.y, r: 2, k, name: q.name.slice(12) }); if (k === GREAT && T.k[k] === 0) out.push({ x: q.at.x, y: q.at.y, r: 4, k, bad: true, name: 'Great king' }); });
    for (const u of mine(g, 1)) if (u.lord && !u.fled && (T.k[u.k] === 1 || (T.drums && T.k[u.k] < 2)) && g.shown(u)) out.push({ x: u.x, y: u.y, r: 1.2, bad: true, small: u.k !== GREAT, name: KINGS[u.k].name }); return out;
  },

  tasks(g) {
    const T = g.task, out = [], won = T.k.filter((s) => s === 2).length;
    out.push({ text: `Grain on the carts: ${clock(T.grain)}`, bad: T.grain < 60 }); if (T.k[GREAT] === 0) out.push(`Win as many forest kings as you can: ${won} of 4${T.k.some((s) => s === 3) ? `, ${T.k.filter((s) => s === 3).length} lost` : ''}. Each brings men and grain`);
    KINGS.forEach((q, k) => { if (T.k[k] !== 1) return; const lord = mine(g, 1).find((u) => u.lord && u.k === k), n = count(g, k); out.push(k === GREAT ? (T.shield ? `Beat the men of the ${q.name}, then wound him: ${n} left` : `Wound the ${q.name}${health(lord)}: he decides the battle`) : `Wound the ${q.name}${health(lord)}: right-click on him. His ${n} men will then join us`); });
    if (T.k[GREAT] === 0) out.push('When the army is strong: beat the great king, the King of the Long Valley');
    out.push(`Keep Samrat Samudragupta safe${health(mine(g, 0, 'samudragupta')[0])}`); return out;
  },

  risks: (g) => (g.task.won ? [] : [alive('Samrat Samudragupta', mine(g, 0, 'samudragupta')[0]), until('Grain', g.task.grain)]),

  truth: '<b>What happened about 345:</b> The poem on the pillar has only a few words about it: he made all the kings of the forest his servants. It does not say how, and it gives no names. The kings in this game, their names and their valleys are ours. The hills are real. A hundred and thirty years later lords who served the Guptas ruled here. They wrote on copper plates that they held Dabhala together with the eighteen kingdoms of the forest. Some of these plates were found at Khoh, where the camp stands. We know the forest kings only from the words of those who conquered them. What they themselves thought about it nobody wrote down.',
  ending(g) {
    const won = g.task.k.filter((s) => s === 2).length;
    if (g.over === 'victory') return won > 3 ? ['Five kings, one army', 'The Samrat had come with a few men and left with a whole forest. Now the Samrat had guides for the way south.'] : ['The forest is won', `${['None', 'One', 'Two', 'Three'][won]} of the kings came over to the Samrat. The others would remember this day differently.`];
    return g.task.end === 'king' ? ['Samrat Samudragupta is wounded and carried away', 'The forest closed behind his men. In the valleys the drums were beaten all night.'] : ['The sacks are empty', 'An army cannot eat leaves. The Samrat marched home, and the kings of the forest watched him from the hills.'];
  },
};

// ================================================================ 3. Kanchi, about 350. The ground: docs/places/kanchi.md.
// Three kings of the south have come to help Vishnugopa of Kanchi. Each is taken alive, and then the player decides. Set free, a king goes home and sends rice and men, and Vishnugopa hears of it.
// Kept, his treasure pays new men at once, but his people come to fetch him, again and again. If every king was set free, Vishnugopa opens his gate and fights one battle in the open; if not, he stays behind his walls.
// When the three are decided, two more of the twelve kings on the pillar come down the coast road and have to be met in the field before Vishnugopa can be taken.
// The great rains are coming: when the rivers rise, the way home is shut.
const AT = plain.marks;
export const CAMP = spot(AT.Camp[0], AT.Camp[1]), CITY = spot(41.5, 49.5), GATE = spot(40, 40), FIELD = spot(36, 31);
export const LORDS = [
  { type: 'ugrasena', name: 'Ugrasena', of: 'Palakka', at: spot(...AT.Ugrasena), out: spot(94, 8), folk: { swordsman: 9, horseman: 7, archer: 6 } },
  { type: 'nilaraja', name: 'Nilaraja', of: 'Avamukta', at: spot(...AT.Nilaraja), out: spot(108, 45), folk: { archer: 13, spearman: 11 } },
  { type: 'hastivarman', name: 'Hastivarman', of: 'Vengi', at: spot(AT.Hastivarman[0] + 1, AT.Hastivarman[1] - 1), out: spot(-6, 45), folk: { spearman: 10, archer: 6, elephant: 2 } },
];
const RAIN = { easy: 560, standard: 540, hard: 540 }, WALL = [33, 41, 51, 58];

const ASK = 45; // seconds to decide about a king who is taken
// Two more of the twelve kings whom the pillar names. They come by the coast road when the first three are decided, and have to be met in the field
const COAST = [
  { name: 'King Kubera of Devarashtra', from: spot(70, 6), folk: { swordsman: 7, archer: 5, horseman: 4 } },
  { name: 'King Dhananjaya of Kusthalapura', from: spot(18, 8), folk: { spearman: 9, archer: 6 } },
];
export const kanchi = {
  names: ['Guptas', 'Kings of the south'], flags: ['gupta', 'pallava'], weather: 'fair', folk: true, nobuild: true, notrain: true,
  village: { hall: 'camp', guard: 0.6, hard: { guard: 0.8 }, most: 95, comes: 'The march begins', near: 'The road to the first king is open. One minute more.', here: 'The road to the first king is open.', raises: { camp: ['villager'], barracks: ['spearman', 'swordsman', 'guardsman'], range: ['archer'], stable: ['horseman'] } },
  land: plain.with({ starts: [AT.Camp, AT.Kanchi], sights: [['well', 43.5, 46.5], ['well', 28.5, 12.5], ['cart', 25.5, 5.5], ['haystack', 60.5, 9.5], ['haystack', 14.5, 57.5], ['cart', 77.5, 21.5], ['banana', 69.5, 72.5]] }),
  story: 'For months <b>Samrat Samudragupta</b> had marched along the eastern coast, and king after king had bowed. Now he stood before Kanchi, more than a thousand kilometres from home. Prince Vishnugopa held the city for his young nephew. Three kings had come to help him, and each had his camp outside the walls. Take them alive. Then decide what to do with them. A prisoner’s treasure pays for many swords. But his people will want him back, and the road home is long.',
  hint: 'Gather, build and train soldiers first. Take the three kings alive, one after another. The whole south is watching what you do with them.',
  storm: (g) => Math.max(0, Math.min(0.9, (g.time - RAIN[g.difficulty] + 90) / 90)),

  setup(g) {
    begin(g, { k: LORDS.map(() => 0), when: LORDS.map(() => 0), wave: LORDS.map(() => 0), said: 0 }); for (const p of g.players) { p.age = 2; p.popCap = 260; }
    know(g, plain.open); clear(g, (e) => [CAMP, FIELD, ...LORDS.map((q) => q.at)].some((p) => far(e, p) < 8));
    fort(g, { x0: O + WALL[0], y0: O + WALL[1], x1: O + WALL[2], y1: O + WALL[3], gates: [['n', 6], ['e', 8]] }); for (const b of g.active) if (b.kind === 'building') { if (b.type.startsWith('gate')) { b.gate = 1; if (b.type === 'gate_x') b.hp = b.maxHp = { easy: 900, standard: 2600, hard: 3200 }[g.difficulty]; else calm(b); } else calm(b); }
    for (const [k, x, y] of [['town', 44, 50], ['market', 36, 50], ['barracks', 45, 43], ['storehouse', 36, 55], ['house', 35, 43], ['house', 35, 46], ['house', 47, 48], ['house', 40, 55]]) calm(raise(g, k, 1, O + x, O + y));
    for (const [at, o, list] of [[CAMP, 0, [[-7, -3], [-4, -7], [2, -7], [6, -4], [7, 2]]], ...LORDS.map((q) => [q.at, 1, [[5, -3], [5, 3], [0, 6], [-5, 4]]])]) for (const [x, y] of list) calm(raise(g, 'camp', o, Math.floor(at.x) + x, Math.floor(at.y) + y)); mapped(g);
    const S = put(g, 'samudragupta', 0, CAMP.x, CAMP.y)[0]; S.umbrella = true;
    tough([...ranks(g, 'guardsman', 0, CAMP.x, CAMP.y + 2, 8, 8), ...ranks(g, 'swordsman', 0, CAMP.x, CAMP.y + 4, 12, 6), ...ranks(g, 'spearman', 0, CAMP.x - 9, CAMP.y + 3, 10, 4), ...ranks(g, 'archer', 0, CAMP.x, CAMP.y + 7.5, 12, 6), ...ranks(g, 'horseman', 0, CAMP.x + 9, CAMP.y + 5, 6, 3), ...ranks(g, 'elephant', 0, CAMP.x + 2, CAMP.y + 11, 2, 2)], { easy: 2.4, standard: 2.4, hard: 2.65 }[g.difficulty]);
    LORDS.forEach((q, k) => { const us = put(g, q.type, 1, q.at.x, q.at.y + 2); let row = -4; for (const [type, n] of Object.entries(q.folk)) { us.push(...ranks(g, type, 1, q.at.x - 1, q.at.y + row, type === 'elephant' ? n : many(g, n), 7)); row += type === 'horseman' ? 3.6 : 3; } for (const u of station(us)) { u.k = k; if (!u.def.hero) tough(u, { easy: 1.5, standard: 1.7, hard: 1.8 }[g.difficulty]); } });
    const V = [...put(g, 'vishnugopa', 1, CITY.x, CITY.y), ...ranks(g, 'swordsman', 1, O + 42, O + 47, many(g, 12), 4), ...ranks(g, 'spearman', 1, O + 40, O + 50, many(g, 12), 3), ...ranks(g, 'archer', 1, O + 41, O + 43.5, many(g, 14), 5), ...ranks(g, 'elephant', 1, O + 39, O + 46.5, 2, 1)]; V[0].umbrella = true; for (const u of station(V)) { u.city = 1; u.fled = true; tough(u, u.def.hero ? { easy: 1, standard: 1.3, hard: 1.4 }[g.difficulty] : { easy: 1.6, standard: 2, hard: 2.15 }[g.difficulty]); }
  },

  judge(g) {
    const T = g.task, S = hero(g, 'samudragupta', 'Samrat Samudragupta'), left = RAIN[g.difficulty] - g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), done = (end, over) => { T.end = end; g.over = over; }, V = mine(g, 1, 'vishnugopa')[0];
    if (T.won) { if (g.time > T.won + 10) done('won', 'victory'); return; }
    if (!S) return done('king', 'defeat');
    if (left <= 0) return done('rain', 'defeat');
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'King Ugrasena camps in the east, by the great tank. King Hastivarman is in the west with his elephants, and King Nilaraja south of the river.'); ping(g, LORDS[0].at); }
    if (left < 90 && !T.dark) { T.dark = 1; say(g, 'Clouds over the sea. When the rivers rise, we cannot go home!', true); }

    // ---- Vishnugopa is taken: the end. Before that most of the men who came out with him must be beaten
    const city = foes.filter((u) => u.city && u !== V).length; if (T.out) T.city = Math.max(T.city || 0, city); if (V && T.out && city > T.city * 0.5 && (V.fled || V.hp < V.maxHp * 0.55)) { V.fled = false; V.hp = V.maxHp * 0.55; }
    if (V && T.out && V.fled && T.k.every((s) => s > 1) && (T.coast || 0) > 1 && T.news && g.time > T.news + 1) { T.won = g.time; for (const u of mine(g, 1)) { u.fled = true; u.order = null; } say(g, 'Prince Vishnugopa gets down and gives the Samrat his sword. The Samrat looks at it, and he gives it back.'); return; }

    // ---- the three kings: 0 in his camp, 1 fights, 2 taken, 3 set free, 4 kept, 5 fetched by his own people
    LORDS.forEach((q, k) => {
      const lord = mine(g, 1, q.type)[0], folk = foes.filter((u) => u.k === k && !u.def.hero && !u.band);
      if (T.k[k] < 2) {
        if (lord.fled) { T.k[k] = 2; T.when[k] = g.time; for (const u of mine(g, 1)) if (u.k === k) { u.fled = true; u.order = null; } for (const u of own) if (u.order && u.order.t === 'attack') u.order = null; say(g, `King ${q.name} of ${q.of} is taken alive, and his men lay down their arms. What is to be done with him?`); ping(g, lord); return; }
        const met = [lord, ...folk].some((u) => near(g, 0, u, 10).length) || lord.hp < lord.maxHp, help = own.some((u) => far(u, GATE) < 9);
        if (!T.k[k] && met) { T.k[k] = 1; T.when[k] = g.time; say(g, `King ${q.name} calls his men together.`); }
        if (T.k[k] === 1 && !near(g, 0, lord, 26).length) T.k[k] = 0;
        if (T.k[k] === 1) hunt(g, [...folk, lord]); else if (help) { if (!T.help) { T.help = 1; say(g, 'The kings in their camps have seen us before the gate. They come, and Prince Vishnugopa’s men come out too. We are between them!', true); T.sally = 1; } for (const u of [lord, ...folk]) if (!u.order) g.cmdMove([u], GATE.x, GATE.y - 4, true); } else guard(g, [lord, ...folk], 10);
      } else if (T.k[k] === 2 && g.time > T.when[k] + ASK) this.act(g, 'keep');
      if (T.k[k] === 3) { for (const u of mine(g, 1)) if (u.k === k && u.fled) { if (far(u, q.out) < 6) leave(g, u); else go(g, [u], q.out); }
        if (T.when[k] && g.time > T.when[k] + 22) { T.when[k] = 0; const c = put(g, 'supplycart', 0, q.out.x, q.out.y)[0]; if (c) c.gift = k + 1; for (const u of put(g, 'spearman', 0, q.out.x, q.out.y + 1, 6, 3)) { tough(u, 1.6); g.cmdMove([u], CAMP.x, CAMP.y + 6, true); } say(g, `A cart full of rice comes from King ${q.name}, and six men walk beside it.`); ping(g, q.out); } }
      if (T.k[k] === 4) { if (lord && far(lord, CAMP) > 4) go(g, [lord], CAMP);
        if (g.time > T.when[k]) { T.when[k] = g.time + 46; const n = many(g, 16 + 5 * T.wave[k]++), us = [...ranks(g, 'swordsman', 1, q.out.x, q.out.y, n - (n >> 1), 6), ...ranks(g, 'archer', 1, q.out.x, q.out.y + 3, n >> 1, 6)]; for (const u of us) { u.k = k; u.band = 1; tough(u, 1.5); } say(g, T.wave[k] > 1 ? `The people of ${q.of} come again for King ${q.name}!` : `The people of ${q.of} have risen. They come to the camp to fetch their king!`, true); ping(g, q.out); }
        if (lord && far(lord, CAMP) < 6 && foes.some((u) => u.band && u.k === k && far(u, lord) < 4) && near(g, 0, lord, 7).length < 3) { T.k[k] = 5; T.when[k] = g.time; free(lord); lord.hp = lord.maxHp; say(g, `King ${q.name} is free, and he will not forget his days in the camp!`, true); } }
    });
    for (const u of mine(g, 0, 'supplycart')) if (u.gift) { if (far(u, CAMP) < 6) { cheer(g, 0.4); say(g, 'Rice for everybody! The wounded eat first.'); leave(g, u); } else go(g, [u], CAMP); }
    for (const u of foes) if (u.band || (u.def.hero && T.k[u.k] === 5)) { if (near(g, 0, u, 9).length) hunt(g, [u]); else if (!u.order) { if (T.k[u.k] === 4) g.cmdMove([u], CAMP.x, CAMP.y, true); else hunt(g, [u]); } }

    // ---- the two from the coast road
    const three = T.k.every((s) => s > 2);
    if (three && !T.coast && g.time > (T.three ||= g.time) + 8) {
      T.coast = 1; T.met = [0, 0]; COAST.forEach((q, k) => { const us = put(g, 'forestking', 1, q.from.x, q.from.y); us[0].umbrella = true; let row = 2; for (const [type, n] of Object.entries(q.folk)) { us.push(...ranks(g, type, 1, q.from.x, q.from.y + row, many(g, g.difficulty === 'hard' ? n * 0.65 : n), 6)); row += 3; } for (const u of us) { u.coast = k + 1; if (!u.def.hero) tough(u, { easy: 1.3, standard: 1.4, hard: 1.4 }[g.difficulty]); } called(us[0], q.name, 'One of the twelve kings of the south whom the pillar names. More is not known of him.'); });
      say(g, 'Two more kings come down the coast road to help Kanchi: King Kubera of Devarashtra and King Dhananjaya of Kusthalapura.', true); for (const q of COAST) ping(g, q.from);
      const friends = T.k.filter((s) => s === 3).length; if (friends) { for (const u of own) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.12 * friends); tough(ranks(g, 'spearman', 0, CAMP.x - 6, CAMP.y + 6, friends * (g.difficulty === 'hard' ? 9 : 2), 6), 1.8); say(g, 'The kings whom the Samrat set free send men and healers to his camp.'); ping(g, CAMP); }
    }
    if (T.coast === 1) {
      COAST.forEach((q, k) => {
        if (T.met[k]) return; const lord = mine(g, 1).find((u) => u.coast === k + 1 && u.def.hero), folk = foes.filter((u) => u.coast === k + 1 && u !== lord); (T.host ||= {})[k] ||= folk.length;
        if (lord && !lord.dead && folk.length > T.host[k] * 0.5 && (lord.fled || lord.hp < lord.maxHp * 0.6)) { lord.fled = false; lord.hp = lord.maxHp * 0.6; }
        if (!lord || lord.fled) { T.met[k] = 1; for (const u of mine(g, 1)) if (u.coast === k + 1) { u.fled = true; u.order = null; u.homeward = k + 1; } for (const u of own) if (u.order && u.order.t === 'attack') u.order = null; say(g, `${q.name} is taken alive. The Samrat gives him back his horse, and he rides home.`); return; }
        for (const u of [lord, ...folk]) if (near(g, 0, u, 10).length) hunt(g, [u]); else if (!u.order) { if (far(u, FIELD) > 5) g.cmdMove([u], FIELD.x + (u.id % 7) - 3, FIELD.y + (u.id % 5) - 2, true); else g.cmdMove([u], CAMP.x, CAMP.y, true); }
      });
      if (T.met.every((m) => m)) { T.coast = 2; cheer(g, 0.25); }
    }
    for (const u of mine(g, 1)) if (u.homeward) { const p = COAST[u.homeward - 1].from; if (far(u, p) < 6) leave(g, u); else go(g, [u], p); }

    // ---- the city
    const kept = T.k.filter((s) => s > 3).length, all = T.k.every((s) => s > 2) && T.coast === 2, men = mine(g, 1).filter((u) => u.city), gate = g.ents.find((b) => b.gate && b.type === 'gate_x' && !b.dead);
    if (all && !T.news) { T.news = g.time; say(g, kept ? 'Prince Vishnugopa has heard that the Samrat keeps kings in chains. He bars his gate, and every man in the city takes a weapon.' : 'Prince Vishnugopa has heard what the Samrat did. “A man like that I will meet in the open,” he says. The gate of Kanchi opens.', kept > 0); ping(g, GATE); if (kept) { const more = [...ranks(g, 'spearman', 1, O + 42, O + 52, many(g, 12 * kept), 6), ...ranks(g, 'archer', 1, O + 44, O + 46, many(g, 8 * kept), 6)]; for (const u of station(more)) { u.city = 1; tough(u, 1.6); } } }
    if (all && !kept && gate && g.time > T.news + 3) gate.fled = true;
    if (!T.out && ((all && !kept && g.time > T.news + 5) || !gate)) { T.out = 1; for (const u of men) free(u); if (!gate) { say(g, 'The gate is down!'); ping(g, GATE); } }
    if (T.sally === 1) { T.sally = 2; for (const u of men) if (u !== V) { free(u); [u.x, u.y] = (([x, y]) => [x + 0.5, y + 0.5])(g.map.nearestPassable(Math.floor(GATE.x) + (u.id % 9) - 4, Math.floor(GATE.y) - 2)); u.out = 1; } }
    if (!T.out) { for (const u of men) if (!u.out) u.fled = true; else if (!u.fled) hunt(g, [u]); return; } // behind a shut gate nobody can reach them, and they wait
    for (const u of men) if (near(g, 0, u, all && !kept ? 11 : 14).length) hunt(g, [u]); else if (kept || !all) guard(g, [u], 8); else if (!u.order && far(u, FIELD) > 6) g.cmdMove([u], FIELD.x, FIELD.y, true);
  },

  acts(g) { const k = g.task.k.indexOf(2); return k < 0 || g.task.won ? [] : [{ key: 'free', label: `Set King ${LORDS[k].name} free` }, { key: 'keep', label: 'Keep him and his treasure' }]; },
  act(g, key) {
    const T = g.task, k = T.k.indexOf(2), q = LORDS[k]; if (!q || T.won) return;
    if (key === 'free') { T.k[k] = 3; T.when[k] = g.time; say(g, `The Samrat gives King ${q.name} his umbrella back. He looks at the Samrat for a long time. Then he rides home with his men.`); }
    if (key === 'keep') { T.k[k] = 4; T.when[k] = g.time + 26; const us = [...ranks(g, 'guardsman', 0, CAMP.x, CAMP.y + 3, 5, 5), ...ranks(g, 'swordsman', 0, CAMP.x, CAMP.y + 5, 6, 6), ...ranks(g, 'archer', 0, CAMP.x, CAMP.y + 7, 5, 5)]; tough(us, 1.5); for (const u of mine(g, 1)) if (u.k === k && !u.def.hero) leave(g, u); say(g, `King ${q.name} is led to the camp in chains. His gold has paid for sixteen men.`); ping(g, CAMP); }
  },

  rings: (g) => mine(g, 1).filter((u) => u.def.hero && !u.fled).filter((u) => (g.task.coast ? u.coast : LORDS.some((q, i) => q.type === u.type && !(g.task.k[i] >= 2)))).map((u) => ({ x: u.x, y: u.y, r: 2.5, bad: true, name: 'Take alive' })), // the kings the tasks name

  tasks(g) {
    const T = g.task, left = RAIN[g.difficulty] - g.time, k = T.k.indexOf(2), out = [{ text: `The rains come in ${clock(Math.max(0, left))}`, bad: left < 90 }];
    if (k >= 0) out.push({ text: `Decide about King ${LORDS[k].name}: ${clock(Math.max(0, T.when[k] + ASK - g.time))}`, bad: true }, 'If nobody decides, he stays a prisoner');
    LORDS.forEach((q, i) => T.k[i] !== 2 && !T.coast && out.push(T.k[i] === 3 ? `King ${q.name}: free, and a friend` : T.k[i] > 3 ? { text: `King ${q.name}: ${T.k[i] === 5 ? 'fetched by his people' : 'a prisoner'}`, bad: true } : `Take King ${q.name} of ${q.of} alive${T.k[i] === 1 ? health(mine(g, 1, q.type)[0]) : ''}`));
    if (T.coast) COAST.forEach((q, k) => out.push(T.met[k] ? { text: `King ${q.name.split(' ')[1]} has gone home`, done: true } : `Take ${q.name} alive${health(mine(g, 1).find((u) => u.coast === k + 1 && u.def.hero))}`));
    if (T.news) out.push(`Beat Prince Vishnugopa ${T.k.some((s) => s > 3) ? 'behind his walls' : 'in the open'}${health(mine(g, 1, 'vishnugopa')[0])}`);
    out.push(`Keep Samrat Samudragupta safe${health(mine(g, 0, 'samudragupta')[0])}`); return out;
  },

  risks: (g) => (g.task.won ? [] : [alive('Samrat Samudragupta', mine(g, 0, 'samudragupta')[0]), until('Rains', RAIN[g.difficulty] - g.time)]),

  truth: '<b>What happened about 350:</b> The poem on the pillar names twelve kings of the south. It says that Samrat Samudragupta captured them and then showed them the favour of setting them free. The kings of this battle are among them: Vishnugopa of Kanchi, Ugrasena of Palakka, Hastivarman of Vengi and Nilaraja of Avamukta. He could not have ruled lands so far away, and most historians think that the kings kept their thrones and sent him gifts. Some think that the southern kings stood together against him, and even that he turned back early and his poet covered it up. For this there is no proof. Nobody wrote down where they fought. That all of them met at Kanchi, on one day, is ours. The Pallavas ruled in Kanchi for more than five hundred years after him.',
  ending(g) {
    const n = g.task.k.filter((s) => s === 3).length;
    if (g.over === 'victory') return n > 2 ? ['Six kings go home', 'Samrat Samudragupta took everything and kept nothing. On the long road back people stood at the wayside and waved.'] : ['Kanchi has bowed', 'The Samrat had won. But on the road home every village shut its doors.'];
    return g.task.end === 'king' ? ['Samrat Samudragupta is wounded and carried away', 'It was more than a thousand kilometres from home. The kings of the south lit lamps on the walls.'] : ['The rains have come', 'The rivers were as wide as lakes. The Samrat turned back while he still could, and Kanchi never opened its gate.'];
  },
};
