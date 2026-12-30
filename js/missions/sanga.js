// The campaign of Maharana Sanga of Mewar. Stories: docs/writing/sanga.json (they are spoken: whoever changes one must have it recorded again). The ground: docs/places/<chapter>.md.
// Khatoli, 1517. Open field, horse against horse. The Maharana does not fall when he is badly hurt: he loses something for good, and for a minute his men fight harder. Twice he can pay this price, not three times.
// Where he is seen the line holds; if he stays far away, the men lose heart. So he has to be near, but not in front.
import { UNITS } from '../data.js';
import plain from '../lands/khatoli.js';
import ravines from '../lands/dholpur.js';
import rivers from '../lands/gagron.js';
import rock from '../lands/bayana.js';
import field from '../lands/khanwa.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, lead, signs, hunt, leave, led } from './kit.js';
import { cheer, many, far, begin, know, mapped, ping, spot, calm } from './pratap_land.js';

const ranks = (g, type, o, x, y, n, wide, gap = UNITS[type].cls === 'cav' ? 1.9 : UNITS[type].cls === 'elephant' ? 2.6 : 1.5) => Array.from({ length: n }, (_, k) => put(g, type, o, x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * gap, y + Math.floor(k / wide) * gap)).flat(); // rows with room between the men
const count = (g, n) => many(g, g.difficulty === 'hard' ? n * 0.8 : n); // where the hard level is hard enough
const made = new Map(), like = (type, key, change) => { const k = type + ':' + key; if (!made.has(k)) made.set(k, { ...UNITS[type], ...change(UNITS[type]) }); return made.get(k); }; // the same man, stronger or weaker for a while
const wear = (u, d) => { if (u.def !== d) u.def = d; };
const tents = (g, o, list) => { for (const [x, y] of list) calm(raise(g, 'camp', o, Math.floor(O + x), Math.floor(O + y))); };
const homes = (g, o, list) => { for (const [type, x, y] of list) calm(raise(g, type, o, Math.floor(O + x), Math.floor(O + y))); };
const post = (list, mark) => { for (const u of list) { Object.assign(u, mark); u.post = { x: u.x, y: u.y }; } return list; };
// Where men without an order go; at most so many new ways in a second, because each has to be found
const walker = (g, ways = 10) => (u, p, slack, attack) => { if (far(u, p) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - p.x, u.order.y - p.y) > 4)) && --ways >= 0) g.cmdMove([u], p.x, p.y, attack); };

// What the Maharana has lost stays lost in every later battle.
const SCARS = [{}, { atk: 0.72 }, { atk: 0.62, armor: 1 }], sangaNow = (n) => (n ? like('sanga', n, (d) => ({ atk: d.atk * SCARS[n].atk, armor: d.armor + (SCARS[n].armor || 0), face: 'sangascars', name: 'Maharana Sanga', desc: n > 1 ? 'Maharana of Mewar. He has one eye, one arm and one good leg, and he sits upright in the saddle.' : 'Maharana of Mewar. His left arm is lost. He will not leave the field.' })) : UNITS.sanga);

// ================================================================ 1. Khatoli
export const BANNER = spot(48, 84), IBRAHIM = spot(58.7, 17), AFGHANS = spot(58, 32), PRINCE = spot(57, 40);
const RAGE = 60, SEEN = 15, NOSES = [[], [[0, { lodihorse: 10 }]], [[-1, { lodihorse: 6 }], [1, { lodihorse: 6 }]], [[0, { spearman: 10, swordsman: 8, archer: 6 }]], [[0, { spearman: 9, archer: 7, elephant: 1 }]]], // seconds in which the men are furious; how near the Maharana must be for them to see him; the four attacks, by side
  BEHIND = [[], [[[0, { lodihorse: 9 }]]], [[[0, { swordsman: 10, archer: 4 }]]], [[[-1, { lodihorse: 5 }], [1, { lodihorse: 5 }]], [[0, { spearman: 8, swordsman: 6 }]]], [[[0, { lodihorse: 7, swordsman: 6 }]], [[-1, { lodihorse: 6 }], [1, { lodihorse: 6 }]]]], // the lines behind the first of each attack
  WORDS = [[], ['A second line of riders is right behind them!'], ['Now their swordsmen come, straight at the middle.'], ['Riders on both wings, behind their foot soldiers!', 'One more line of foot soldiers. Stand fast!'], ['More riders and swordsmen of the Sultan are coming!', 'His last riders come round both wings!']], LATER = 44, REST = 42, FRESH = [0, 0, 8, 9, 11]; // seconds between two lines; the rest after an attack; the men of Mewar who come up before each attack
const LINE = [['rajput', 0, 1, 10, 5], ['mewarhorse', -11, 1, 6, 3], ['mewarhorse', 11, 1, 6, 3], ['spearman', 0, -5.5, 16, 8], ['swordsman', 0, -2.4, 8, 8], ['archer', 0, 6, 12, 6]];

export const khatoli = {
  names: ['Mewar', 'Delhi'], flags: ['mewar', 'lodi'], weather: 'haze', nobuild: true, notrain: true,
  // The battle opens with the camp of Mewar behind the banner (js/missions/village.js): a third of the line stands, the rest is trained.
  village: { at: [60, 96], guard: 0.55, heed: true, res: { food: 1200, wood: 750, stone: 100, iron: 350 }, grace: 400, most: 85, hard: { foes: 1.1 }, foe: 'The Sultan’s army', folk: [[61, 56, 3], [19, 95, 2]],
    raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['mewarhorse', 'rajput'] } },
  land: plain.with({ woods: 'plains', wells: 0, starts: [[48, 84], [58, 17]], sights: [['well', 65.5, 55.5], ['cart', 40.5, 99.5], ['cart', 50.5, 104.5], ['haystack', 38.8, 102.6], ['haystack', 68.5, 51.5], ['cow2', 70.5, 58.5], ['cart', 52.5, 13.5], ['haystack', 22.5, 96.5]] }),
  story: '<b>Maharana Sangram Singh</b>, called Sanga, was the ruler of Mewar. He had lost an eye long ago, in a quarrel with his own brothers over who should rule. Now Ibrahim Lodi, the new Sultan of Delhi, had heard that the Maharana was taking land on his border, and he came himself with his army. His nobles were Afghans and good riders. So were the Maharana’s Rajputs. There was no wall here and no river to hide behind. Meet the Sultan in the open field, and keep the line together, whatever happens to the Maharana.',
  hint: 'Gather, build and train an army in the camp. Archer towers beside the banner break the charge of the Sultan’s horsemen, and one or two at home keep the village safe. Keep Maharana Sanga safe.',

  setup(g) {
    begin(g, { wave: 0, t: 16, said: 0, scars: 0, rage: 0, seen: 1, away: 0 });
    clear(g, (e) => far(e, BANNER) < 17 || far(e, IBRAHIM) < 13 || far(e, spot(45.6, 101)) < 10 || far(e, spot(62, 56)) < 8);
    homes(g, 0, [['house', 57, 52], ['house', 60, 51], ['house', 63, 51], ['house', 56, 56], ['house', 59, 58], ['house', 63, 59], ['house', 67, 58], ['house', 68, 54], ['house', 60, 55], ['house', 66, 62], ['house', 17, 92], ['house', 21, 92], ['house', 16, 96], ['house', 21, 97], ['house', 81, 102], ['house', 85, 102], ['house', 86, 106]]);
    tents(g, 0, [[37, 98], [41, 96], [47, 97], [51, 98], [54, 101], [53, 106], [48, 108], [42, 108], [37, 106], [35, 102], [45, 104]]);
    tents(g, 1, [[50, 11], [54, 9], [59, 8], [64, 9], [68, 12], [70, 16], [69, 21], [48, 15], [48, 20], [58, 13], [62, 13]]);
    for (const [type, dx, dy, n, wide] of LINE) ranks(g, type, 0, BANNER.x + dx, BANNER.y + dy, n, wide);
    const S = put(g, 'sanga', 0, BANNER.x, BANNER.y + 4)[0]; S.umbrella = true;
    post([...put(g, 'ibrahimlodi', 1, IBRAHIM.x, IBRAHIM.y + 2), ...ranks(g, 'lodihorse', 1, IBRAHIM.x, IBRAHIM.y + 4.5, many(g, 13), 7)], { guard: 1 });
    know(g, plain.open); mapped(g); for (const p of g.players) p.popCap = 180; g.task.t = 34; // the first riders: time to look round
  },

  judge(g) {
    const T = g.task, S = T.scars > 1 ? hero(g, 'sanga', 'Maharana Sanga') : mine(g, 0, 'sanga')[0] || null, dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g); led(g); if (S) S.crown = 1; // he keeps his place under the umbrella and does not ride after every enemy he sees
    const own = soldiers(g, 0), foes = soldiers(g, 1), I = mine(g, 1, 'ibrahimlodi')[0], done = (end, over) => { T.end = end; g.over = over; };
    if (T.scars < 2) lead(g, 'sanga', 'Maharana Sanga', S); // the two scars are the signs here
    if (!S) return done('king', 'defeat');
    if (T.said < 1 && g.time > 18) { T.said = 1; say(g, 'Dust in the north. The Sultan’s horsemen are coming.', true); ping(g, AFGHANS); }
    if (T.said < 2 && g.time > 28) { T.said = 2; say(g, 'Keep the line together, and then charge.'); }

    for (const u of own) if (u !== S && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 9) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012); // whoever is left alone for a while gets his breath back

    // the price: twice he pays, and his men see it
    if (T.scars < 2 && S.hp < S.maxHp * (T.scars ? 0.5 : 0.64)) {
      T.scars++; S.hp = S.maxHp * (T.scars < 2 ? 0.8 : 0.7); T.rage = g.time + RAGE; T.cry = g.time + 4; ping(g, S);
      say(g, T.scars < 2 ? 'The Maharana is hit! His arm is lost, but he will not leave the field.' : 'An arrow in the leg. From now on the Maharana stays on his horse.', true);
    }
    if (T.cry && g.time > T.cry) { T.cry = 0; say(g, 'His men have seen it. They fight harder than before.'); }

    // his men: furious, or without heart when nobody sees the Maharana
    const rage = g.time < T.rage, fight = own.filter((u) => u !== S && foes.some((o) => far(o, u) < 5)), seen = !fight.length || fight.some((u) => far(u, S) < SEEN), safe = !!S.housed; // safe: in the hall or a house. The men know where he is, and only fight a little less boldly
    T.away = seen ? 0 : T.away + dt; const lost = T.away > 5 && !safe; if (lost && !T.lost && !(g.time < T.look)) { T.look = g.time + 90; say(g, 'The men look round for the Maharana and do not see him.', true, S); } T.lost = lost ? 1 : 0;
    for (const u of own) wear(u, u === S ? sangaNow(T.scars) : rage ? like(u.type, 'rage', (d) => ({ atk: d.atk * 1.45, armor: (d.armor || 0) + 1 })) : lost ? like(u.type, 'lost', (d) => ({ atk: d.atk * 0.7 })) : safe && T.away > 5 ? like(u.type, 'safe', (d) => ({ atk: d.atk * 0.9 })) : UNITS[u.type]);

    // four attacks, each in two lines: the next comes when both lines are broken, or after a while
    const riders = foes.filter((u) => u.wave && !u.def.hero), left = riders.filter((u) => u.wave === T.wave).length, line = (list) => { for (const [side, men] of list) { let row = 0; for (const [type, n] of Object.entries(men)) for (const u of ranks(g, type, 1, AFGHANS.x + side * 18, AFGHANS.y - 3 + 3.4 * row++, type === 'elephant' ? n : count(g, n), 5)) { u.wave = T.wave; u.side = side; u.leg = 0; T.n++; if (T.wave === 4 && T.second) u.rear = 1; } } };
    const near = T.wave < 4 && own.filter((u) => far(u, IBRAHIM) < 25).length > 2; if (near && !T.all) say(g, 'Our men are too far out. The Sultan sends out his next men at once!', true); T.all = near ? 1 : 0; // only as long as they stay there
    const lines = BEHIND[T.wave] || [], sent = T.wave && T.second >= lines.length;
    if (T.wave && !sent && (g.time > T.tl + (near ? 10 : LATER) || (left < 3 && g.time > T.tl + 36))) { line(lines[T.second]); say(g, WORDS[T.wave][T.second], true); T.second++; T.tl = g.time; ping(g, AFGHANS); }
    if (T.wave < 4 && !T.won && (T.wave ? sent && (g.time > T.tl + 100 || (left < T.n * 0.15 && g.time > T.tl + (near ? 14 : 24) && (T.next ||= g.time + (near ? 1 : REST)) < g.time)) : g.time > T.t || near)) {
      const w = ++T.wave; T.t0 = T.tl = g.time; T.next = 0; T.n = 0; T.second = 0; line(NOSES[w]);
      if (w > 1) { cheer(g, 0.45); const n = FRESH[w] + (g.difficulty === 'easy' ? 3 : 0); for (const u of [...ranks(g, 'mewarhorse', 0, BANNER.x - 3, BANNER.y + 17, n, 5), ...ranks(g, 'spearman', 0, BANNER.x - 3, BANNER.y + 21, n >> 1, 5)]) { g.cmdMove([u], u.x + 3, u.y - 8, true); if (u.order) u.order.own = 1; } T.more = g.time + 6; } // they ride up to the line by themselves; own: no order of the player
      if (w === 4) for (const u of foes) if (u.guard) u.wave = 4;
      say(g, ['', 'His Afghan riders come straight at the Maharana’s banner.', 'Riders on both wings! Hold the middle too.', 'Now their foot soldiers come, a long line with bows behind it.', 'The Sultan himself is moving, with elephants and all he has left.'][w], true); ping(g, w < 4 ? AFGHANS : IBRAHIM);
    }
    if (T.wave > 3 && sent && !T.met && (g.time > T.tl + 45 || foes.some((u) => u.rear && u.lastHit > T.tl))) T.met = 1; // his last riders have come to blows
    if (I && !T.won && (T.wave < 4 || !sent || !T.met || left > T.n * 0.3) && (I.fled || I.hp < I.maxHp * 0.6)) I.fled = false, I.hp = Math.max(I.hp, I.maxHp * 0.6); // as long as his army stands round him the Sultan is not driven off
    if (T.more && g.time > T.more) { T.more = 0; say(g, 'Fresh men of Mewar have come up behind the banner.', false, BANNER); }
    if (I && T.wave > 3 && !led(g)) { // the line of Mewar has not had one word: the Sultan is not driven off by men who only stand there
      I.fled = false; I.hp = Math.max(I.hp, I.maxHp * 0.6); if (g.time > T.t0 + 60 + (T.extra || 0) * 45) { T.extra = (T.extra || 0) + 1; for (const u of ranks(g, 'lodihorse', 1, AFGHANS.x, AFGHANS.y - 3, count(g, 10 + 4 * T.extra), 5)) { u.wave = 4; u.side = 0; } say(g, 'The line of Mewar only waits, and the Sultan calls up more riders. Give the word, and drive him off!', true); ping(g, AFGHANS); }
    }
    const go = walker(g);
    for (const u of foes) {
      const close = own.some((o) => far(o, u) < 9);
      if (!u.wave) { if (own.some((o) => far(o, u) < 13)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (u.prince) { const p = u.post; if (own.some((o) => far(o, u) < 13)) hunt(g, [u]); else if (g.time > T.won + 100) go(u, S, 3, true); else if (!u.order && far(u, p) > 2) g.cmdMove([u], p.x, p.y, false); continue; }
      if (close) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u], u.id % 2 ? null : S, 9); continue; } // every second one rides for the umbrella
      if (u.side && !u.leg && !T.all) { const p = { x: BANNER.x + u.side * 22, y: BANNER.y - 14 }; if (far(u, p) < 5) u.leg = 1; else { go(u, p, 3, false); continue; } }
      go(u, u.def.hero ? { x: S.x, y: S.y - 12 } : S, 3, true);
    }
    if ((I && I.fled || !I) && !T.won) { // the Sultan goes, and a prince of his house stays behind to cover him
      T.won = g.time; say(g, 'The Sultan’s banner is turning back!'); for (const u of foes) { u.fled = true; u.order = null; } cheer(g, 0.4);
      const P = put(g, 'lodihorse', 1, PRINCE.x, PRINCE.y)[0], men = [P, ...ranks(g, 'lodihorse', 1, PRINCE.x, PRINCE.y + 4, count(g, g.difficulty === 'easy' ? 7 : 10), 5), ...ranks(g, 'archer', 1, PRINCE.x, PRINCE.y - 3, 5, 5)]; for (const u of men) { u.prince = 1; u.wave = 5; u.post = { x: u.x, y: u.y }; } P.lord = 1; P.maxHp = P.hp = 420; T.said = 3;
    }
    const P = mine(g, 1).find((u) => u.lord); if (P) wear(P, like('lodihorse', 'prince', () => ({ name: 'A prince of the Lodis', hp: 295, atk: 15, armor: 3, hero: true, flees: true, brief: 'He covers the way of the Sultan.', desc: 'A prince of the house of Lodi. He stays behind so that the Sultan can get away.' })));
    if (T.won && T.said < 4 && g.time > T.won + 5) { T.said = 4; say(g, 'A Lodi prince covers his way with the last riders. After them, and take him prisoner!'); ping(g, PRINCE); }
    if (T.won && !T.caught && (!P || P.fled)) { T.caught = g.time; say(g, 'The Lodi prince is a prisoner. He will not be harmed.'); for (const u of mine(g, 1)) if (!u.lord) { u.fled = true; u.order = null; } else { u.order = null; u.path = null; } }
    for (const u of mine(g, 1)) if (u.fled && !u.lord) { if (far(u, IBRAHIM) < 8 || u.y - O < 12) leave(g, u); else if (!u.order) g.cmdMove([u], IBRAHIM.x, IBRAHIM.y - 4, false); }
    if (T.caught && g.time > T.caught + 6) return done('won', 'victory');
  },

  rings: (g) => { const S = mine(g, 0, 'sanga')[0]; const P = g.task.won && !g.task.caught && mine(g, 1).find((u) => u.lord); return [...(g.task.won ? [] : [{ x: BANNER.x, y: BANNER.y, r: 5, name: 'The banner' }]), ...(S && g.task.lost ? [{ x: S.x, y: S.y, r: SEEN }] : []), ...(P ? [{ x: P.x, y: P.y, r: 2, bad: true, name: 'The Lodi prince' }] : [])]; },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'sanga')[0], I = mine(g, 1, 'ibrahimlodi')[0], out = [];
    const P = T.won && mine(g, 1).find((u) => u.lord);
    out.push(T.won ? T.caught ? 'The Lodi prince is a prisoner' : `Take the Lodi prince prisoner${health(P)}` : T.wave > 3 ? `Drive Sultan Ibrahim Lodi off${health(I)}` : { text: T.next ? 'A short rest. They will come again' : T.wave ? `Attack ${T.wave} of 4` : 'They are coming from the north', bad: T.wave > 0 && !T.next });
    if (g.time < T.rage) out.push(`Your men are furious: ${Math.ceil(T.rage - g.time)}`); else if (T.lost) out.push({ text: 'Nobody sees the Maharana', bad: true });
    if (T.scars) out.push(T.scars > 1 ? 'He has lost an arm, and one leg is lame' : 'He has lost an arm');
    out.push({ text: `Keep Maharana Sanga safe${health(S)}`, bad: T.scars > 1 }); return out;
  },

  truth: '<b>What happened at Khatoli:</b> Maharana Sanga won. After about five hours, it is said, the army of Delhi fled, and the Sultan with it. A Lodi prince was captured and, it is told, set free for a ransom. Some say today that it was Ibrahim himself, but the older books we read do not. The Maharana lost an arm to a sword, and an arrow lamed him for life. An older book blames a cannonball. According to tradition he later sat down on the floor before his nobles, because, he said, a man without an arm should not be king. They took him by the hand and led him back to the throne.',
  ending: (g) => (g.over === 'victory' ? ['Khatoli', 'Sultan Ibrahim Lodi left the field, and his army followed him. ' + (g.task.scars > 1 ? 'On this day the Maharana had lost an arm and been lamed in one leg, and he still sat upright.' : g.task.scars ? 'The Maharana had paid for this day with an arm, and he still sat upright.' : 'The Maharana sat upright in his saddle until the last of them was gone.')] : ['Maharana Sanga is wounded and carried away', 'The Maharana was carried from the field, and Mewar’s horsemen scattered. The road to Chittor lay open to the Sultan.']),
};

// ================================================================ 2. Dholpur, 1518 or 1519. Three camps that do not trust each other: whoever is attacked is alone for a minute, because the next general first asks himself whether he is sorry.
// If you wait too long they sit down together after all. Mian Husain stands aside and only watches, unless somebody comes too near him. The three separate camps are our invention.
export const CAMPS = [[10.7, 58], [22.1, 17], [68.9, 18.5]].map(([x, y]) => spot(x, y)), HUSAIN = spot(-8.5, 41.5), START2 = spot(47.6, 99), AWAY = spot(-9, 62);
const LORDS = ['Mian Makhan', 'Mian Farmuli', 'Mian Maruf'], CREWS = [{ swordsman: 10, spearman: 10, archer: 8, lodihorse: 6 }, { swordsman: 11, spearman: 11, archer: 8, lodihorse: 7, elephant: 1 }, { swordsman: 9, spearman: 9, archer: 8, lodihorse: 7 }];
const CREW = 0.76; // part of those men who are there: in a loose fight more of them strike at once
export const REAR = spot(-3, 62); // the road to Bayana, where the lords gather what is left
const TENTS = { easy: 0.4, standard: 0.45, hard: 0.25 }, FRESH2 = { easy: 16, standard: 18, hard: 38 }, LINES2 = [{ lodihorse: 11, archer: 5 }, { spearman: 12, archer: 6 }, { swordsman: 12, lodihorse: 6, archer: 4 }]; // TENTS: how many more come out of the tents of a camp, twice; FRESH2: men of Mewar who come up after each camp
const DOUBT = { easy: 95, standard: 80, hard: 72 }, AGREE = { easy: 190, standard: 150, hard: 130 }, PACK = 70; // how long the next one thinks; how long until they agree, counted from the last broken camp; how long the last one packs

export const dholpur = {
  names: ['Mewar', 'Delhi'], flags: ['mewar', 'lodi'], weather: 'fair', nobuild: true, notrain: true,
  walkin: true,
  village: { most: 90, comes: 'The attack begins', near: 'The scouts have counted the three camps. It will not be long.', here: 'The scouts are back. The three camps still stand apart.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['mewarhorse', 'rajput'] } },
  land: ravines.with({ woods: 'plains', wells: 0, starts: [[47.6, 100], [22, 16]], sights: [['well', 39.5, 56.5], ['well', 34.5, 65.5], ['well', 65.5, 75.5], ['cart', 43.5, 105.5], ['cart', 52.5, 102.5], ['haystack', 40.8, 101.6], ['cart', 26.5, 12.5], ['haystack', 7.5, 53.5], ['cart', 72.5, 22.5], ['banana', 45.5, 57.5]] }),
  story: 'The Sultan wanted his revenge. Against Maharana Sanga he sent his most famous generals, among them Mian Makhan, Mian Husain and Mian Maruf, and that was his mistake. He did not trust them, and they did not trust each other. Their camps lay by Dholpur. They stood far apart, and each had its own drum. When one was attacked, the next would first ask himself whether he really wanted to help. The Maharana had fewer men, one arm and one good leg. But his men all wanted the same thing. Strike quickly.',
  hint: 'Gather, build and train soldiers first. Beat the three camps one after another, before the next general makes up his mind to help.',

  setup(g) {
    begin(g, { camps: CAMPS.map(() => ({ s: 'sleep', t: 0, n: 0, left: 0 })), agree: AGREE[g.difficulty], said: 0, broken: 0, union: 0 });
    clear(g, (e) => CAMPS.some((c) => far(e, c) < 10) || far(e, START2) < 12 || far(e, HUSAIN) < 7 || far(e, spot(39, 61)) < 11 || far(e, spot(69, 74)) < 11);
    const F = [[62, 72], [66, 72], [66, 67], [76, 67], [76, 76], [72, 76], [72, 81], [62, 81]]; calm(g.addBuilding('gate_x', 1, O + 69, O + 67, true)); // the old fort looks on
    F.forEach(([x, y], i) => { const [a, b] = F[(i + 1) % F.length]; for (let n = Math.max(Math.abs(a - x), Math.abs(b - y)), k = 0; k < n; k++) { const p = x + Math.sign(a - x) * k, q = y + Math.sign(b - y) * k; if (!(q === 67 && p > 68 && p < 73) && g.canPlace(1, 'wall', O + p, O + q, true)) calm(g.addBuilding('wall', 1, O + p, O + q, true)); } });
    homes(g, 1, [['barracks', 72, 71], ['house', 67, 73], ['storehouse', 64, 77], ['house', 68, 78]]);
    homes(g, 0, [['house', 32, 53], ['house', 36, 52], ['house', 42, 53], ['house', 46, 54], ['house', 31, 58], ['house', 35, 57], ['market', 40, 58], ['house', 46, 59], ['house', 31, 63], ['house', 36, 62], ['house', 42, 63], ['house', 47, 64], ['house', 35, 68], ['house', 40, 68], ['house', 45, 69], ['storehouse', 30, 68]]);
    tents(g, 0, [[39, 98], [41, 104], [46, 106], [52, 106], [56, 102], [37, 101]]);
    const ring = [[-8, -3], [-6, -7], [-1, -8], [4, -7], [7, -3], [7, 3], [-8, 3], [-5, 7]];
    CAMPS.forEach((c, k) => {
      tents(g, 1, (k === 1 ? [...ring, [2, 8], [-3, -12], [3, -12]] : ring).map(([dx, dy]) => [c.x - O + dx, c.y - O + dy]));
      let row = 0; const men = put(g, ['makhan', 'farmuli', 'maruf'][k], 1, c.x, c.y - 3);
      for (const [type, n] of Object.entries(CREWS[k])) men.push(...ranks(g, type, 1, c.x + (type === 'elephant' ? 5 : 0), c.y - 1 + 1.8 * row++, type === 'elephant' ? n : many(g, n * CREW), 9, 1.25));
      post(men, { camp: k }); g.task.camps[k].n = men.length;
    });
    post([...put(g, 'husain', 1, HUSAIN.x, HUSAIN.y), ...ranks(g, 'lodihorse', 1, HUSAIN.x, HUSAIN.y + 2.4, many(g, 9), 5)], { watch: 1 });
    const S = put(g, 'sanga', 0, START2.x, START2.y + 3)[0]; S.umbrella = true; wear(S, sangaNow(2));
    ranks(g, 'rajput', 0, START2.x, START2.y - 1, 10, 5); ranks(g, 'mewarhorse', 0, START2.x - 11, START2.y - 1, 6, 3); ranks(g, 'mewarhorse', 0, START2.x + 10, START2.y - 1, 6, 3);
    ranks(g, 'spearman', 0, START2.x, START2.y - 6, 15, 5); ranks(g, 'swordsman', 0, START2.x - 9, START2.y - 6, 15, 5); ranks(g, 'archer', 0, START2.x + 9, START2.y - 6, 14, 5);
    know(g, ravines.open); mapped(g); for (const p of g.players) p.popCap = 180;
  },

  judge(g) {
    const T = g.task, S = hero(g, 'sanga', 'Maharana Sanga'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), all = mine(g, 1), done = (end, over) => { T.end = end; g.over = over; };
    if (!S) return done(T.union ? 'joined' : 'king', 'defeat'); wear(S, sangaNow(2));
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'Three camps, three drums, and nobody keeps the same time. Strike one camp now, and the next one before its drum wakes up.'); CAMPS.forEach((c) => ping(g, c)); }

    for (const u of own) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 7) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.015 * dt); // a breath between two camps
    T.camps.forEach((c, k) => {
      const at = CAMPS[k], men = all.filter((u) => u.camp === k && !u.fled); c.left = men.length; if (c.s === 'gone') return;
      const hit = men.length && own.some((o) => far(o, at) < 13 || (c.s === 'march' && men.some((u) => far(u, o) < 6)));
      if ((c.tents || 0) < 2 && c.s !== 'sleep' && men.length <= c.n * 0.4 && g.time > (c.tt || 0) + 16 && (hit || !men.length)) { // the rest of them were still in the tents
        c.tents = (c.tents || 0) + 1; c.tt = g.time; c.n = men.length; let row = 0; for (const [type, n] of Object.entries(CREWS[k])) if (type !== 'elephant') { const list = post(ranks(g, type, 1, at.x + 2, at.y - 4 + 1.8 * row++, many(g, n * CREW * TENTS[g.difficulty]), 7, 1.25), { camp: k }); c.n += list.length; men.push(...list); }
        say(g, c.tents < 2 ? `${['Mian Makhan’s', 'Mian Farmuli’s', 'Mian Maruf’s'][k]} other men run out of their tents. The camp is not beaten yet!` : 'And from the far side of the camp come the last of them!', true); ping(g, at);
      }
      if (c.tents > 1 && men.length <= c.n * 0.22) { // this camp is broken
        c.s = 'gone'; T.broken++; T.agree = g.time + AGREE[g.difficulty]; for (const u of men) { u.fled = true; u.order = null; }
        { const n = FRESH2[g.difficulty]; ranks(g, 'mewarhorse', 0, START2.x, START2.y - 4, n >> 1, 5); ranks(g, 'spearman', 0, START2.x, START2.y, n >> 1, 5); }
        if (T.broken < 3) { cheer(g, 0.45); say(g, `${LORDS[k]}’s drum is silent. In his tents the men of Mewar find bread and water.`); T.camps.forEach((o) => { if (o.s === 'think') { o.s = 'sleep'; o.t = 0; } }); }
        if (T.broken === 2) { const l = T.camps.find((o) => o.s !== 'gone'), n = T.camps.indexOf(l); if (l.s !== 'march') { l.s = 'pack'; l.t = g.time + PACK; } T.last = n; T.call = g.time + 6; }
        return;
      }
      if (hit && (c.s === 'sleep' || c.s === 'think')) {
        c.s = 'fight'; const rest = T.camps.map((o, n) => n).filter((n) => T.camps[n].s === 'sleep').sort((a, b) => far(CAMPS[a], at) - far(CAMPS[b], at));
        rest.forEach((n, i) => { T.camps[n].s = 'think'; T.camps[n].t = g.time + DOUBT[g.difficulty] * (1 + i * 0.7); T.camps[n].to = k; });
        if (!T.broken && rest.length) say(g, 'The first camp is under attack. The second is still talking about it.'); T.rider = g.time + 14;
      }
      if (c.s === 'think' && g.time > c.t) { c.s = 'march'; say(g, `Now ${LORDS[k]}’s drum has woken up. Be quick!`, true); ping(g, at); }
      if (c.s === 'pack' && g.time > c.t) { c.s = 'off'; c.t = g.time + 75; for (const u of men) u.post = { x: REAR.x + (u.id % 6) - 1, y: REAR.y + (u.id % 5) - 2 }; say(g, `${LORDS[k]} is riding off towards Bayana.`); }
      if (c.s === 'off' && g.time > c.t) { c.s = 'march'; c.to = undefined; say(g, `${LORDS[k]} has turned round on the road to Bayana. Now he comes back with all his men!`, true); ping(g, REAR); } // nobody gets away without a fight
    });
    if (T.call && g.time > T.call) { T.call = 0; if (T.camps[T.last].s === 'pack') { say(g, 'The last camp is packing its tents. After them!'); ping(g, CAMPS[T.last]); } }
    if (T.rider && g.time > T.rider) { T.rider = 0; if (T.said < 2) { T.said = 2; say(g, 'A rider goes from camp to camp. He gets a different answer everywhere.'); } }
    if (T.said === 2 && g.time > 75 && !T.eyes) { T.eyes = 1; say(g, 'One general stands aside with his men and only watches.'); ping(g, HUSAIN); }
    if (!T.union && T.broken < 2 && g.time > T.agree && (T.angry || !T.camps.some((c) => c.s === 'fight'))) { T.union = 1; for (const c of T.camps) if (c.s !== 'gone') c.s = 'march'; say(g, 'The generals have sat down together after all. All their drums beat the same time.', true); CAMPS.forEach((c, k) => { if (T.camps[k].s === 'march') ping(g, c); }); }

    if (!T.angry && own.some((o) => far(o, HUSAIN) < 8)) { T.angry = 1; if (!T.union) T.agree = Math.min(T.agree, g.time + 12); say(g, 'Our men have come too near to Mian Husain. Now he has made up his mind, against us.', true); ping(g, HUSAIN); }
    const go = walker(g);
    for (const u of all) {
      if (u.fled) { if (far(u, AWAY) < 7 || u.x - O < -10) leave(g, u); else if (!u.order) g.cmdMove([u], AWAY.x, AWAY.y, false); continue; }
      if (u.rear) { if (own.some((o) => far(o, u) < 11)) hunt(g, [u]); else if (g.time > T.tr + 90) go(u, S, 3, true); else if (!u.order && far(u, u.post) > 2) go(u, u.post, 2, false); continue; }
      if (u.watch) { if (T.angry) { if (own.some((o) => far(o, u) < 12)) hunt(g, [u]); else go(u, S, 3, true); } else if (u.order) { u.order = null; u.path = null; } continue; }
      const c = T.camps[u.camp], at = CAMPS[u.camp], near = own.some((o) => far(o, u) < 9);
      wear(u, c.s === 'pack' || c.s === 'off' ? like(u.type, 'pack', (d) => ({ atk: d.atk * 0.8 })) : T.union ? like(u.type, 'sworn', (d) => ({ atk: d.atk * 1.25, armor: (d.armor || 0) + 1 })) : UNITS[u.type]);
      if (c.s === 'off') { if (own.some((o) => far(o, u) < 9)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 3) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
      if (c.s === 'march') { if (near) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); } else go(u, T.union || T.camps[c.to]?.s === 'gone' || c.to === undefined ? S : CAMPS[c.to], 4, true); continue; }
      if (c.s === 'fight' || c.s === 'pack') { if (own.some((o) => far(o, at) < 15 || far(o, u) < 7)) hunt(g, [u]); else { if (c.s === 'fight') c.quiet = (c.quiet || 0) + dt / Math.max(1, c.left); if (!u.order && far(u, u.post) > 2) go(u, u.post, 2, false); } if (c.quiet > 12) { c.quiet = 0; c.s = 'sleep'; } continue; }
      if (own.some((o) => far(o, u) < 8)) hunt(g, [u]); else if (!u.order && far(u, u.post) > 2) go(u, u.post, 2, false);
    }
    // chased as far as Bayana: on the road there the lords stand once more, in two lines
    if (T.broken > 2 && !T.rear) { T.rear = 1; T.tr = g.time; cheer(g, 0.4); }
    if (T.rear && T.rear < 4 && (T.rear === 1 ? g.time > T.tr + 8 : g.time > T.tr + 30 && all.filter((u) => u.rear && !u.fled).length <= T.first * 0.4)) {
      let row = 0; const list = []; for (const [type, n] of Object.entries(LINES2[T.rear - 1])) list.push(...ranks(g, type, 1, REAR.x + 2, REAR.y - 3 + 1.8 * row++, many(g, g.difficulty === 'hard' ? n * 0.7 : n), 6, 1.4)); post(list, { rear: 1 }); T.first = list.length; cheer(g, 0.2); T.rear++; T.tr = g.time;
      say(g, ['The riders who got away have gathered on the road to Bayana. After them, before they come back!', 'Behind them stand their spearmen, in good order.', 'Their last men are coming up. One more charge, and the road to Bayana is free.'][T.rear - 2], true); ping(g, REAR);
    }
    if (T.rear === 4 && g.time > T.tr + 8 && all.filter((u) => u.rear && !u.fled).length <= T.first * 0.3) { if (!T.won) for (const u of all) if (u.rear) { u.fled = true; u.order = null; } T.won = (T.won || 0) + dt; if (T.won > 5) return done('won', 'victory'); }
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'sanga')[0], out = [T.rear ? g.over ? 'The road to Bayana is free' : `On the road to Bayana: ${mine(g, 1).filter((u) => u.rear && !u.fled).length} left` : `Camps broken: ${T.broken} of 3`];
    T.camps.forEach((c, k) => { if (c.s !== 'gone') out.push(c.s === 'march' ? { text: `${LORDS[k]} is marching`, bad: true } : c.s === 'think' ? { text: `${LORDS[k]} may come in ${clock(c.t - g.time)}`, bad: c.t - g.time < 20 } : c.s === 'fight' ? `${LORDS[k]}: ${c.left} men` : c.s === 'pack' ? `${LORDS[k]} leaves in ${clock(c.t - g.time)}` : c.s === 'off' ? `${LORDS[k]} rides off` : `${LORDS[k]} waits`); });
    if (!T.union && T.broken < 2 && !T.camps.some((c) => c.s === 'fight')) out.push({ text: `They agree in ${clock(Math.max(0, T.agree - g.time))}`, bad: T.agree - g.time < 30 });
    out.push(`Keep Maharana Sanga safe${health(S)}`); return out;
  },

  rings: (g) => (g.task.rear > 1 && !g.task.won ? [{ x: REAR.x, y: REAR.y, r: 6, name: 'Road to Bayana', bad: true }] : []),

  truth: '<b>What happened at Dholpur:</b> the army of Delhi was beaten again and chased as far as Bayana. The year is given as 1518 or 1519. An Afghan history says that Mian Husain left his own side before the battle and only looked on. The same book claims that he later surprised the Rajputs and beat them, but other histories do not mention it. Padshah Babur too writes that Ibrahim’s nobles turned against him at Dholpur. One of them, Daulat Khan of Lahore, later asked the ruler of Kabul for help. That ruler was Padshah Babur. The three separate camps are our invention.',
  ending: (g) => (g.over === 'victory' ? ['Dholpur', 'The three camps were empty, and the road towards Bayana was full of riders going home. Mewar’s border now ran close to Agra.'] : g.task.end === 'joined' ? ['The generals agree', 'The generals had joined their forces after all. Together they were too many for the men of Mewar.'] : ['Maharana Sanga is wounded and carried away', 'He was the first in the fight and the last who left it. Without him nobody held Mewar’s border.']),
};

// ================================================================ 3. Gagron, 1519. The king of Malwa must be taken alive. His men have ridden far: at first they are weak, and every minute they rest makes them stronger.
// When his guard is down, he stands at his banner, wounded. Then your men must step back out of the ring, and the Maharana alone rides up to him.
export const MAHMUD = spot(64.3, 95), ASAF = spot(45, 100), START3 = spot(14, 71), RING = 4.5;
const RESTED = 300, YIELD = 7, GUARD = 12, WAITS = 75, BEARS = { easy: 95, standard: 75, hard: 0 }, KHAN = { easy: 12, standard: 14, hard: 5 }; // seconds until they are fresh; how long the Maharana must be beside him; men of his guard; when he attacks by himself; alone in the ring, so many seconds at least pass before he falls: time to call the men out. KHAN: with how many riders the general of Gujarat comes at last

const ROAD3 = spot(64, 104), HELPS = { easy: 12, standard: 12, hard: 14 }; // the road by which the rest of the army of Malwa comes; so many friends of Medini Rai come up each time
const COLUMNS = [{ men: { spearman: 11, swordsman: 9, archer: 7 }, say: 'Half of his army was still on the road. The first of them come up now, covered with dust.' }, { men: { spearman: 13, swordsman: 9, archer: 8 }, say: 'In the middle of the army comes the baggage, and good foot soldiers walk beside it. They form up on the road.' }, { men: { malwahorse: 10, swordsman: 11, archer: 7 }, say: 'The rear of the army of Malwa comes up the road. After this one there is no other.' }];

export const gagron = {
  spares: true, // his king is to be taken alive: the line about the camps does not name him
  names: ['Mewar', 'Malwa'], flags: ['mewar', 'malwa'], weather: 'fair', nobuild: true, notrain: true,
  village: { grace: 490, lead: 1.4, most: 85, foe: 'Sultan Mahmud Khalji', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['mewarhorse', 'rajput'] } },
  land: rivers.with({ woods: 'hills', wells: 0, starts: [[14, 71], [64, 95]], sights: [['well', 38.5, 35.5], ['well', 58.5, 32.5], ['cart', 66.5, 99.5], ['cart', 69.5, 92.5], ['cart', 60.5, 101.5], ['cart', 11.5, 77.5], ['haystack', 8.5, 66.5], ['cart', 48.5, 103.5]] }),
  story: 'The Rajput chief Medini Rai had once saved the throne of Mahmud, Sultan of Malwa. Then Mahmud grew afraid of his helper and brought in an army from Gujarat to drive him out. Medini Rai came to Maharana Sanga for help. Now the Sultan marched on Gagron, with horsemen from Gujarat beside him. They had ridden far, and they were tired. Do not let them rest. But Mahmud always fought in the front line. Take him alive. Maharana Sanga did not kill a king who could no longer fight.',
  hint: 'Gather, build and train soldiers first. Beat down the Sultan’s guard, then ride to him with Maharana Sanga himself and take him alive.',

  setup(g) {
    begin(g, { said: 0, s: 'rest', yields: 0, in: 0 });
    clear(g, (e) => far(e, MAHMUD) < 15 || far(e, ASAF) < 10 || far(e, START3) < 13 || far(e, spot(41, 37)) < 9 || (e.x - O > 43 && e.x - O < 75 && e.y - O > 25 && e.y - O < 37));
    const wall = (x, y) => { if (g.canPlace(0, 'wall', O + x, O + y, true)) calm(g.addBuilding('wall', 0, O + x, O + y, true)); }; // the fort on its long rock looks on
    calm(g.addBuilding('gate_y', 0, O + 46, O + 29, true)); for (let x = 46; x <= 72; x++) { wall(x, 28); wall(x, 34); } for (let y = 29; y < 34; y++) { if (y > 32) wall(46, y); wall(72, y); }
    homes(g, 0, [['house', 58, 30], ['barracks', 62, 30], ['stable', 66, 30], ['storehouse', 52, 30]]);
    homes(g, 0, [['house', 34, 33], ['house', 38, 32], ['house', 42, 33], ['house', 33, 38], ['house', 37, 38], ['house', 43, 37], ['house', 35, 42], ['house', 40, 42], ['house', 44, 41], ['storehouse', 31, 41]]);
    tents(g, 0, [[6, 66], [10, 63], [15, 62], [20, 65], [6, 71], [7, 76], [12, 80], [18, 79]]);
    tents(g, 1, [[70, 90], [73, 94], [72, 99], [66, 103], [60, 104], [74, 103], [68, 108], [40, 104], [45, 107], [50, 105]]);
    const S = put(g, 'sanga', 0, START3.x, START3.y)[0]; S.umbrella = true; wear(S, sangaNow(2)); put(g, 'medini', 0, START3.x + 4, START3.y - 2);
    ranks(g, 'rajput', 0, START3.x + 1, START3.y + 3, 12, 6); ranks(g, 'mewarhorse', 0, START3.x + 14, START3.y - 5, 10, 5); ranks(g, 'spearman', 0, START3.x + 13, START3.y + 1, 14, 5); ranks(g, 'swordsman', 0, START3.x + 13, START3.y + 6.5, 12, 5); ranks(g, 'archer', 0, START3.x + 2, START3.y - 6, 12, 6);
    const M = put(g, 'mahmudkhalji', 1, MAHMUD.x - 3, MAHMUD.y - 3)[0]; M.umbrella = true; M.lord = 1; post([M], {});
    post(ranks(g, 'malwaguard', 1, MAHMUD.x - 4, MAHMUD.y - 0.5, GUARD, 6), { guard: 1 });
    post([...ranks(g, 'malwahorse', 1, MAHMUD.x - 7, MAHMUD.y - 8, many(g, 7), 4), ...ranks(g, 'spearman', 1, MAHMUD.x + 3, MAHMUD.y + 3.5, many(g, 9), 5), ...ranks(g, 'archer', 1, MAHMUD.x + 4, MAHMUD.y - 6, many(g, 7), 4)], { host: 1 });
    post([...put(g, 'asafkhan', 1, ASAF.x, ASAF.y - 4), ...ranks(g, 'gujarathorse', 1, ASAF.x, ASAF.y - 2, many(g, 7), 4)], { gujarat: 1 });
    know(g, rivers.open); mapped(g); for (const p of g.players) p.popCap = 140;
  },

  judge(g) {
    const T = g.task, S = hero(g, 'sanga', 'Maharana Sanga'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), M = foes.find((u) => u.lord), done = (end, over) => { T.end = end; g.over = over; };
    if (!M) return done('dead', 'defeat'); if (!S) return done('king', 'defeat');
    if (T.s !== 'alone' && !g.active.some((b) => b.kind === 'building' && b.owner === 0 && !b.dead && !b.fled && b.def.trains) && T.fell === g.stats[1].lost) { // the village is gone and nobody strikes back: he would only be hunted round and round
      T.none = (T.none || 0) + dt; if (T.none > (own.length < 2 ? 30 : 150) && !T.nobody) { T.nobody = T.none; say(g, own.length < 2 ? 'Maharana Sanga has no soldiers left.' : 'The village has fallen, and nobody strikes back. Attack them, or Sultan Mahmud keeps the field!', true); } if (T.nobody && T.none > T.nobody + 90) return done('men', 'defeat');
    } else { T.none = T.nobody = 0; T.fell = g.stats[1].lost; }
    // the leaders alone, with no soldier for three minutes: the day is over, also when there is still a village nobody trains in
    if (T.s !== 'rest' && T.s !== 'alone' && own.every((u) => u.def.hero)) { if (!T.lone) say(g, 'Maharana Sanga has no soldiers left.', true); T.lone = (T.lone || 0) + dt; if (T.lone > 180) return done('alone', 'defeat'); } else T.lone = 0;
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'They have only just arrived, and their horses are still wet. Attack them now, before they have rested.'); ping(g, MAHMUD); }
    if (T.said < 2 && g.time > 22) { T.said = 2; say(g, 'The general from Gujarat wants to wait. The Sultan does not.'); }

    const near = own.some((o) => foes.some((f) => far(o, f) < 12)), guard = foes.filter((u) => u.guard), host = foes.filter((u) => u.host), away = T.s === 'alone';
    if (T.s === 'rest' && (near || g.time > WAITS)) { T.s = 'fight'; T.n = host.length; T.t0 = g.time; T.see = g.time + 5; if (!near) say(g, 'The Sultan attacks, without waiting for anybody.', true); }
    if (T.see && g.time > T.see) { T.see = 0; say(g, 'There is Sultan Mahmud, in the very front of his line!'); ping(g, M); }
    if (T.s === 'fight' && host.length <= T.n * 0.3) { // his second line is still by the tents: there he turns once more
      T.s = 'back'; T.t0 = g.time; M.hp = Math.max(M.hp, M.maxHp * 0.85); M.order = null; cheer(g, 0.45); ranks(g, 'rajput', 0, MAHMUD.x - 24, MAHMUD.y - 10, g.difficulty === 'hard' ? 14 : 8, 4); T.more = g.time + 7; for (const u of host) { u.host = 0; u.fled = true; u.order = null; }
      const L = g.difficulty === 'hard' ? 0.75 : 1, at = { x: MAHMUD.x + 3, y: MAHMUD.y + 3 }, more = [...ranks(g, 'swordsman', 1, at.x - 4, at.y - 5, many(g, 6 * L), 3), ...ranks(g, 'spearman', 1, at.x + 4, at.y - 1, many(g, 7 * L), 4), ...ranks(g, 'archer', 1, at.x + 4, at.y + 4, many(g, 6 * L), 3)]; post(more, { host: 1, line: 2 }); T.n = more.length;
      say(g, 'His first line is broken. He rides back to his tents, where the second one is only now getting up.'); ping(g, MAHMUD);
    }
    const riders = foes.filter((u) => u.gujarat);
    if (T.s === 'back' && !T.khan && (T.col || 0) < COLUMNS.length && host.length <= T.n * 0.3 && (!host.length || host[0].line) && !(T.pause ||= g.time + 38)) {} else if (T.s === 'back' && !T.khan && T.pause && g.time > T.pause) { T.pause = 0; // half of his army was still on the road: it comes up tired, one body after the other
      const c = COLUMNS[T.col || 0], L = g.difficulty === 'hard' ? 0.75 : 1; T.col = (T.col || 0) + 1; T.t0 = g.time; for (const u of host) { u.fled = true; u.order = null; } cheer(g, 0.35); let row = 0;
      const more = Object.entries(c.men).flatMap(([type, n]) => ranks(g, type, 1, ROAD3.x, ROAD3.y - 3 * row++, many(g, n * L), 5)); post(more, { host: 1, line: 2, dust: 1 }); for (const u of more) u.hp = u.maxHp = Math.round(u.maxHp * 1.9); /* they hold longer, but strike less: see below */ T.n = more.length; host.length = 0; host.push(...more);
      for (const u of ranks(g, 'rajput', 0, MAHMUD.x - 24, MAHMUD.y - 10, HELPS[g.difficulty], 4)) g.cmdMove([u], MAHMUD.x - 12, MAHMUD.y - 5, true);
      say(g, c.say, true); ping(g, ROAD3);
    }
    if (T.s === 'back' && !T.khan && !T.pause && host.length <= T.n * 0.3 && (!host.length || host[0].line)) { // the general of Gujarat, who wanted to wait, cannot stand by any longer
      T.khan = g.time; for (const u of host) { u.fled = true; u.order = null; } cheer(g, 0.3); post(ranks(g, 'gujarathorse', 1, ASAF.x, ASAF.y + 2, Math.max(0, many(g, KHAN[g.difficulty]) - riders.length), 4), { gujarat: 1 }); T.riders = Math.max(riders.length, many(g, KHAN[g.difficulty]));
      say(g, 'His second line is broken too. Now Asaf Khan stands by him after all: the horsemen of Gujarat are coming!', true); ping(g, ASAF);
    } else if (T.s === 'back' && T.khan && g.time > T.khan + 2 && riders.length <= T.riders * 0.3) { T.s = 'last'; T.t0 = g.time; for (const u of riders) { u.fled = true; u.order = null; } for (const u of put(g, 'malwaguard', 1, M.x, M.y + 2, Math.max(0, (g.difficulty === 'hard' ? 7 : 10) - guard.length), 5)) u.guard = 1; say(g, 'His guard is down to a few riders. Beat them, but spare Sultan Mahmud himself.'); ping(g, M); }
    if (away && BEARS[g.difficulty]) { T.least = Math.max(0, (T.least ?? M.hp) - (M.maxHp * dt) / BEARS[g.difficulty]); M.hp = Math.max(M.hp, T.least); } // nobody strikes hard at a king who stands alone
    if (T.s === 'last' && guard.length <= 3 && g.time > T.t0 + 2) { T.s = 'alone'; T.t1 = g.time; if (BEARS[g.difficulty]) M.hp = Math.max(M.hp, M.maxHp * 0.85); T.post = { x: M.x, y: M.y }; say(g, 'He stands alone. Get the men out of the ring!', true); ping(g, M); T.call = g.time + 9; }
    if (away && !T.hurt && M.hp < M.maxHp * 0.6) { T.hurt = 1; say(g, 'He is wounded and still fighting. Nobody is to strike him down.', true); }
    if (T.call && g.time > T.call) { T.call = 0; say(g, 'Bring the Maharana to him. A king should yield to a king.'); }

    if (T.more && g.time > T.more) { T.more = 0; say(g, 'Friends of Medini Rai have come up from Malwa. They ride with the Maharana.'); }

    if (!away) for (const u of own) if (u.order && u.order.t === 'attack' && u.order.id === M.id) { const f = foes.filter((q) => q !== M && far(q, u) < 7).sort((a, b) => far(a, u) - far(b, u))[0]; if (f) g.cmdAttack([u], f); } // his men first
    if (!away) M.hp = Math.max(M.hp, M.maxHp * 0.6); // as long as his riders are round him they take the blows for him
    // tired men get stronger, minute by minute
    const fresh = Math.min(4, Math.floor((g.time / RESTED) * 4)); for (const u of foes) wear(u, u === M ? (away ? like(u.type, 'last', (d) => ({ atk: d.atk * 0.6, speed: 0.6 })) : T.khan ? like(u.type, 'waits', (d) => ({ atk: d.atk * 0.4 })) : UNITS[u.type]) : like(u.type, u.dust ? 'dust' : 'rest' + fresh, (d) => ({ atk: d.atk * (u.dust ? 0.42 : [0.55, 0.65, 0.8, 1, 1.25][fresh]), speed: d.speed * [0.8, 0.86, 0.92, 1, 1][u.dust ? 1 : fresh] })));
    if (fresh > 3 && !T.woke) { T.woke = 1; say(g, 'Their horses are dry and fed. Now it is a rested army.', true); }

    // once he stands alone, nobody goes for him by himself; whoever is still inside the ring strikes on
    const ring = own.filter((u) => u !== S && far(u, M) < RING), by = far(S, M) < RING && !S.housed; T.in = away ? ring.length : 0;
    wear(S, away && far(S, M) < 9 ? like('sanga', 'mild', (d) => ({ face: 'sangascars', atk: 0.01, armor: d.armor + 6, desc: 'Maharana of Mewar. He does not strike a king who can no longer fight.' })) : sangaNow(2));
    if (away) {
      for (const u of own) if (u.order && u.order.t === 'attack' && u.order.id === M.id && u !== S && (u.def.projectile || far(u, M) > RING)) { u.order = null; u.path = null; }
      for (const u of own) if (u !== S) { if (far(u, M) > RING) u.outside = 1; else if (u.outside && u.order && u.order.auto && u.order.id === M.id) { u.path = null; u.order = { t: 'wait', left: 1.6 }; } if (u.outside && !ring.includes(u) && far(u, M) < 13 && (!u.order || u.order.auto)) { u.path = null; u.order = { t: 'wait', left: 1.6 }; } } // whoever has once stepped back waits for the player's word
      if (by && !ring.length && !foes.some((f) => f !== M && far(f, M) < RING)) { T.yields += dt; if (T.yields >= YIELD) { T.won ||= g.time; } } else T.yields = Math.max(0, T.yields - dt);
      if (T.won) return done('won', 'victory');
    }
    const go = walker(g);
    for (const u of foes) {
      const close = own.some((o) => far(o, u) < 9);
      if (u === M) { if (T.s === 'rest') continue; if (away) { if (far(u, T.post) > 2.5 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], T.post.x, T.post.y, false); } else if (T.s === 'back' && (far(u, MAHMUD) > 6 || !close)) go(u, MAHMUD, 4, false); else if (close) hunt(g, [u]); else go(u, S, 5, true); continue; }
      if (T.s === 'rest') continue;
      const rides = T.khan && g.time > T.khan + 150; // nobody comes at them: they do not stand by the Sultan for ever
      if (u.gujarat) { if (T.khan && !rides ? close && far(u, M) < 14 : close) hunt(g, [u]); else if (T.khan) go(u, rides ? S : M, 5, true); else if (g.time > T.t0 + 30) go(u, own.reduce((b, o) => (far(o, u) < far(b, u) ? o : b)), 3, true); continue; } // they wait a little, as their general wanted
      if (u.guard && !away && far(u, M) > 7 && !close) { go(u, M, 3, true); continue; }
      if (close) hunt(g, [u]); else if (u.guard && T.s === 'back') go(u, M, 4, true); else if (away && u.host) { u.fled = true; u.order = null; } else if (!u.line || g.time > T.t0 + 22) go(u, S, 4, true);
    }
    for (const u of mine(g, 1)) if (u.fled && u !== M) { if (u.y - O > 106 || far(u, spot(66, 112)) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], O + 66, O + 110, false); }
  },

  rings: (g) => { const M = mine(g, 1, 'mahmudkhalji')[0], T = g.task; if (T.s === 'alone') return M ? [{ x: M.x, y: M.y, r: RING }] : []; const men = T.s === 'back' && !T.pause || T.s === 'last' ? mine(g, 1).filter((u) => !u.fled && (T.s === 'last' ? u.guard : T.khan ? u.gujarat : u.host)) : []; return men.length ? [{ x: men.reduce((s, u) => s + u.x, 0) / men.length, y: men.reduce((s, u) => s + u.y, 0) / men.length, r: 5, bad: true }] : []; }, // where those stand whom the task names

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'sanga')[0], M = mine(g, 1, 'mahmudkhalji')[0], n = mine(g, 1).filter((u) => u.guard && !u.fled).length, out = [], fresh = Math.min(1, g.time / RESTED);
    if (T.s === 'alone') { if (T.in) out.push({ text: `Out of the ring: ${T.in} men`, bad: true }); else out.push(T.yields > 0 ? { text: 'He yields', bar: T.yields / YIELD } : 'Bring Maharana Sanga into the ring'); } else out.push(T.s === 'last' ? `Beat his last guard: ${n} riders` : T.s === 'back' ? (T.khan ? 'Drive off the horsemen of Gujarat' : T.col ? 'Beat the men who come up the road' : 'Break his second line') : 'Break his first line');
    out.push({ text: `Keep Sultan Mahmud safe${health(M)}`, bad: T.s === 'alone' && M && M.hp < M.maxHp * 0.4 });
    if (T.s !== 'alone') out.push({ text: fresh < 1 ? 'Attack before they are rested' : 'They are rested', bar: fresh, bad: true });
    out.push(`Keep Maharana Sanga safe${health(S)}`); return out;
  },

  truth: '<b>What happened at Gagron:</b> Maharana Sanga won. Mahmud attacked at once with tired men, against the advice of the general from Gujarat. At the end he charged with only ten riders, and was taken covered with wounds. The Maharana took him to his own tent, had him nursed, and brought him to Chittor. After some months, most say three or six, he sent him home with an escort. Mahmud gave up his crown cap and golden belt and, it is said, a son as hostage. A history from Gujarat thinks that the Maharana was so gentle because he feared the neighbouring sultans. Others praised him. He kept a large part of Malwa.',
  ending: (g) => (g.over === 'victory' ? ['Gagron', 'Sultan Mahmud was a prisoner, and he was alive. The Maharana had him carried to his own tent, and his wounds were dressed.'] : g.task.end === 'men' ? ['The day is lost', 'The village had fallen, and nobody struck back. The Maharana rode home to Chittor, and Sultan Mahmud kept the field.'] : g.task.end === 'alone' ? ['The day is lost', 'No soldiers were left to fight. The Maharana rode home to Chittor, and Sultan Mahmud kept the field.'] : [g.task.end === 'dead' ? 'Sultan Mahmud is wounded' : 'Maharana Sanga is wounded and carried away', 'This was not the day that the Maharana wanted. A king struck down leaves a feud behind, and a wounded Maharana leaves Mewar without its leader.']),
};

// ================================================================ 4. Bayana, February 1527. Two enemies who must not meet: the garrison in the fort, and Babur's riders on the roads. All you see of them is dust.
// There are two gates. The riders go where fewer of your men stand, so it does not help to put everybody in front of one. That the relief reached these walls is ours: in truth it was met near Khanwa.
export const EAST = spot(39, 58), WEST = spot(13.5, 59.5), POSTS = [[34, 84], [68, 70], [8, 66], [84, 38]].map(([x, y]) => spot(x, y)), ROADS = [
  { name: 'the northern road', way: [[79, 5], [79, 24], [74.5, 39], [57, 55], [46, 60]] }, { name: 'the southern road', way: [[92, 94], [70, 76], [56, 66], [46, 60]] },
  { name: 'the road from Hindaun', way: [[12, 83], [22, 75], [14, 66]], west: 1 }, { name: 'the Agra road', way: [[96, 23], [81, 28], [74.5, 39], [57, 55], [46, 60]] }].map((r) => ({ ...r, way: r.way.map(([x, y]) => spot(x, y)) }));
const WARN = 17, LET = { easy: 14, standard: 10, hard: 9 }, OUT = spot(53, 69), MEET = spot(62, 52); // how long one sees the dust before the riders; how many may get in; where the garrison goes the first and the second time
const NEWS = [{ t: 14, men: { mughalbow: 7 } }, { t: 62, wind: 1 }, { t: 80, men: { mughalhorse: 8 } }, { t: 180, men: { mughalhorse: 7, mughalbow: 4 } }, { t: 196, wind: 1 }, { t: 292, men: { mughalhorse: 7 } }, { t: 392, men: { abdulaziz: 1, mughalhorse: 11, mughalbow: 7 }, road: 3, last: 1 }, { t: 428, men: { mughalhorse: 8, mughalbow: 5 }, road: 3, last: 1, more: 1 }], SALLY = [116, 404], MEWAT = [150, 330]; // MEWAT: when new men come up

export const bayana = {
  names: ['Mewar', 'Padshah Babur'], flags: ['mewar', 'timurid'], weather: 'haze', nobuild: true, notrain: true,
  walkin: true,
  village: { standard: { war: { tire: 1100 } }, most: 90, foe: 'The first relief from Agra', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['mewarhorse', 'rajput'] } },
  land: rock.with({ woods: 'hills', wells: 0, starts: [[34, 86], [26, 58]], sights: [['well', 81.5, 25.5], ['well', 49.5, 61.5], ['well', 36.5, 88.5], ['well', 23.5, 57.5], ['cart', 30.5, 88.5], ['cart', 71.5, 74.5], ['haystack', 52.5, 64.5], ['cart', 77.5, 30.5]] }),
  story: 'Padshah Babur, the ruler of Kabul, had beaten the Sultan of Delhi at Panipat. Many thought that he would take the treasure and go home. He stayed. Now the fight for Hindustan was between him and <b>Maharana Sanga</b>. Raja Hasan Khan of Mewat had joined the Maharana, and so had Prince Mahmud Lodi, the dead Sultan’s brother. So Afghans and Rajputs shared one camp. His men sat in the fort of Bayana, and riders were on the way to help them. Keep the riders away from the walls.',
  hint: 'Gather, build and train soldiers first. Watch the four roads for dust, and beat the riders before they reach the soldiers in the fort.',

  setup(g) {
    const lot = [0, 1, 2]; for (let k = 2; k > 0; k--) { const n = Math.floor(g.rnd() * (k + 1)); [lot[k], lot[n]] = [lot[n], lot[k]]; } if (ROADS[lot[0]].west) [lot[0], lot[1]] = [lot[1], lot[0]]; // the road from Hindaun is the shortest: nobody is ready for it as the first
    begin(g, { news: 0, sally: 0, in: 0, said: 0, dust: [], roads: [lot[0], lot[1], lot[2], lot[1], lot[0], lot[2], 3, 3], mewat: 0 });
    const F = [[3, 41], [11, 41], [11, 46], [28, 46], [28, 54], [34, 54], [34, 61], [16, 61], [16, 55], [3, 55]], inside = (e) => { const x = e.x - O, y = e.y - O; return (x > 1 && x < 13 && y > 39 && y < 58) || (x > 9 && x < 30 && y > 44 && y < 63) || (x > 26 && x < 38 && y > 52 && y < 63); };
    clear(g, (e) => inside(e) || POSTS.some((p) => far(e, p) < 11) || far(e, spot(47, 61)) < 8 || far(e, spot(78, 27)) < 11 || ROADS.some((r) => r.way.some((p) => far(e, p) < 4)));
    const hole = new Set(), door = (type, x, y) => { const b = calm(g.addBuilding(type, 1, O + x, O + y, true)); for (let k = 0; k < 4; k++) hole.add(type === 'gate_y' ? `${x},${y + k}` : `${x + k},${y}`); return b; }; door('gate_y', 34, 56); door('gate_x', 8, 55);
    F.forEach(([x, y], i) => { const [a, b] = F[(i + 1) % F.length], n = Math.max(Math.abs(a - x), Math.abs(b - y)); for (let k = 0; k < n; k++) { const p = x + Math.sign(a - x) * k, q = y + Math.sign(b - y) * k; if (!hole.has(`${p},${q}`) && g.canPlace(1, 'wall', O + p, O + q, true)) calm(g.addBuilding('wall', 1, O + p, O + q, true)); } });
    for (const [x, y] of [[31, 55], [31, 59], [6, 52], [12, 52], [25, 47], [12, 43]]) { const b = raise(g, 'tower', 1, O + x, O + y); if (b) b.fled = true; } // they shoot, but nobody can take them
    homes(g, 1, [['town', 6, 45], ['barracks', 19, 50], ['stable', 23, 50], ['storehouse', 25, 58], ['house', 14, 48], ['house', 15, 52], ['house', 19, 56], ['house', 21, 59], ['house', 5, 42]]);
    homes(g, 0, [['house', 43, 55], ['house', 48, 55], ['house', 52, 58], ['house', 42, 65], ['house', 47, 66], ['house', 52, 63]]);
    homes(g, 0, [['house', 72, 21], ['house', 75, 19], ['house', 82, 20], ['house', 85, 23], ['house', 71, 25], ['house', 74, 28], ['market', 83, 27], ['house', 72, 32], ['house', 82, 32], ['house', 86, 29], ['storehouse', 75, 24], ['house', 84, 16]]);
    tents(g, 0, [[28, 80], [28, 85], [31, 90], [37, 91], [40, 87], [40, 81], [63, 73], [67, 76], [73, 74], [74, 68], [3, 68], [6, 71], [11, 71], [88, 42], [84, 44], [90, 37]]);
    const [A, B, C, D] = POSTS, S = put(g, 'sanga', 0, A.x, A.y + 1)[0]; S.umbrella = true; wear(S, sangaNow(2)); put(g, 'hasankhan', 0, B.x, B.y - 1);
    ranks(g, 'rajput', 0, A.x, A.y - 3, 10, 5); ranks(g, 'spearman', 0, A.x, A.y + 3, 8, 4); ranks(g, 'archer', 0, A.x + 6, A.y + 1, 6, 3);
    ranks(g, 'mewatihorse', 0, B.x, B.y - 4, 10, 5); ranks(g, 'spearman', 0, B.x, B.y + 1.5, 7, 4);
    ranks(g, 'mewarhorse', 0, C.x, C.y - 2, 7, 4); ranks(g, 'spearman', 0, C.x, C.y + 2, 6, 3); ranks(g, 'archer', 0, C.x + 5, C.y + 2, 4, 2);
    ranks(g, 'mewarhorse', 0, D.x, D.y - 2, 8, 4); ranks(g, 'spearman', 0, D.x, D.y + 2, 6, 3); ranks(g, 'archer', 0, D.x + 5, D.y + 1, 4, 2);
    post([...ranks(g, 'swordsman', 1, O + 25, O + 55, many(g, 12), 4), ...ranks(g, 'spearman', 1, O + 20, O + 53.5, many(g, 9), 4), ...ranks(g, 'archer', 1, O + 30, O + 58, many(g, 7), 2)], { fort: 1 }); for (const u of mine(g, 1)) if (u.fort) u.fled = true;
    know(g, rock.open); mapped(g); for (const p of g.players) p.popCap = 170;
  },

  judge(g) {
    const T = g.task, S = hero(g, 'sanga', 'Maharana Sanga'), dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), all = mine(g, 1), done = (end, over) => { T.end = end; g.over = over; }; if (!S) return done('king', 'defeat'); wear(S, sangaNow(2));
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'The fort is surrounded. Help for it will come on one of four roads. Keep the riders ready in the middle, and watch for dust.'); ping(g, EAST); }

    // dust: riders behind it, or only the wind
    const n = NEWS[T.news];
    if (n && g.time > n.t) {
      const k = T.roads[T.news++], r = ROADS[k]; T.dust.push({ k, at: g.time + WARN, men: n.men || null, last: n.last }); ping(g, r.way[0]);
      say(g, n.more ? 'And still more dust behind them. Abdul Aziz has a second troop!' : n.road ? 'More dust, on the Agra road. This time it is many horses.' : `Dust on ${r.name}! Riders, or only the wind?`, true);
    }
    for (const d of T.dust) if (!d.done) {
      if (g.time > (d.p || 0)) { d.p = g.time + 4; ping(g, ROADS[d.k].way[0]); } if (g.time < d.at) continue; d.done = 1; const at = ROADS[d.k].way[0];
      if (!d.men) { say(g, `Only the wind on ${ROADS[d.k].name}.`); continue; }
      for (const [type, m] of Object.entries(d.men)) for (const u of ranks(g, type, 1, at.x, at.y, UNITS[type].hero ? 1 : many(g, m), 4)) { u.road = d.k; u.leg = 1; if (d.last) { u.last = 1; if (!u.def.hero) T.lasts = (T.lasts || 0) + 1; } }
    }

    if (T.mewat < 2 && g.time > MEWAT[T.mewat]) { T.mewat++; const B = POSTS[1], C = POSTS[0]; ranks(g, 'mewatihorse', 0, B.x, B.y - 1, 9, 5); ranks(g, 'spearman', 0, C.x, C.y + 1, 9, 5); say(g, T.mewat < 2 ? 'New men have come up: riders of Mewat for Raja Hasan Khan, and spearmen for the Maharana.' : 'More men of Mewat and Mewar have come into the camps.'); ping(g, B); }
    for (const u of own) if (u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // a breath between two alarms

    // the garrison comes out twice, and each time too far
    if (T.sally < 2 && g.time > SALLY[T.sally]) {
      const first = !T.sally++; T.back = g.time + (first ? 46 : 1e6); for (const u of all) if (u.fort) { u.fled = false; u.out = 1; u.order = null; u.home = 0; if (!first) u.hp = u.maxHp; }
      T.n = all.filter((u) => u.fort).length; T.aim = first ? 1 : 2; say(g, first ? 'The gate opens. The soldiers of the fort are coming out, and much too far.' : 'The soldiers of the fort come out once more, towards the Agra road!', true); ping(g, EAST); T.call = g.time + 9;
    }
    if (T.call && g.time > T.call) { T.call = 0; say(g, 'Drive them back before their friends arrive!'); }

    const go = walker(g, 14), gates = [EAST, WEST].map((p) => own.filter((u) => far(u, p) < 13).length), out = all.filter((u) => u.out && !u.fled);
    if (T.sally === 1 && out.length && (g.time > T.back || out.length < T.n * 0.45)) for (const u of out) { u.fled = true; u.home = 1; u.order = null; }
    for (const u of all) {
      const close = own.some((o) => far(o, u) < 8);
      if (u.fort) {
        if (!u.out) continue;
        if (u.home) { if (far(u, u.post) < 3) { u.out = 0; u.home = 0; u.order = null; } else if (!u.order) g.cmdMove([u], u.post.x, u.post.y, false); continue; }
        if (close) hunt(g, [u]); else go(u, T.aim > 1 ? MEET : OUT, 4, true); continue;
      }
      if (u.road === undefined) continue; if (u.fled) { if (!u.order) g.cmdMove([u], ROADS[3].way[0].x, ROADS[3].way[0].y, false); if (far(u, ROADS[3].way[0]) < 6) leave(g, u); continue; }
      const r = ROADS[u.road], W = r.way; u.gate ??= r.west ? 1 : 0; if (u.leg >= W.length - 1 && !u.turned && gates[u.gate] > 18 && gates[1 - u.gate] < gates[u.gate] / 2) { u.turned = 1; u.gate = 1 - u.gate; u.leg = 99; u.order = null; if (g.time > (T.turn || 0)) { T.turn = g.time + 20; say(g, 'Too many men stand at this gate. They ride round to the other one!', true); } }
      const door = [EAST, WEST][u.gate]; if (u.def.hero && far(u, door) < 7) { if (!T.turned) { T.turned = 1; say(g, 'Abdul Aziz turns round before the gate, to cover his riders with his standard.', true); ping(g, u); } u.leg = 99; if (!u.order || u.order.t === 'move') { u.order = null; hunt(g, [u]); } continue; } // the standard does not slip into the fort: it has to be won
      if (far(u, door) < 3.2) { leave(g, u); if (!u.def.hero) T.in++; if (g.time > (T.tell || 0)) { T.tell = g.time + 12; say(g, 'Riders have got through to the fort!', true); ping(g, door); } continue; }
      const hold = own.filter((o) => far(o, u) < 3.4).length; if (hold > 1 || (u.last && close)) { if (u.order && u.order.t === 'move') u.order = null; hunt(g, [u]); continue; } // they want to get through, and fight only where they are held
      if (u.order && u.order.t === 'attack' && !hold) u.order = null;
      if (u.leg < W.length) { if (far(u, W[u.leg]) < 4) { u.leg++; u.order = null; } if (u.leg < W.length) { go(u, W[u.leg], 2, false); continue; } } go(u, door, 1.5, false);
    }

    const A = mine(g, 1, 'abdulaziz')[0], troop = mine(g, 1).filter((u) => u.last && !u.fled && !u.def.hero).length, sent = T.news >= NEWS.length && T.dust.every((d) => d.done);
    if (A && (!sent || troop > (T.lasts || 0) * 0.35)) { A.fled = false; A.hp = Math.max(A.hp, A.maxHp * 0.6); } // as long as his riders are round him, nobody takes his standard
    const left = all.filter((u) => u.out && !u.fled).length;
    if (T.in >= LET[g.difficulty]) return done('in', 'defeat');
    if (sent) {
      if ((!A || A.fled) && !T.flag) { T.flag = 1; say(g, 'Their standard is taken. They are riding back to Padshah Babur.'); for (const u of all) if (u.road !== undefined) { u.fled = true; u.order = null; } }
      if (T.flag && T.sally > 1 && left <= T.n * 0.3) { T.won = (T.won || 0) + dt; for (const u of all) if (u.fort && !u.fled) { u.fled = true; u.home = 1; u.order = null; } if (T.won > 5) return done('won', 'victory'); }
    }
  },

  rings: (g) => ROADS.map((q, k) => ({ x: q.way[0].x, y: q.way[0].y, r: 5, name: 'Road', bad: g.task.dust.some((d) => d.k === k && !d.done) })), // the four roads; one with dust on it shows red

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'sanga')[0], all = mine(g, 1), out = [], rides = all.filter((u) => u.road !== undefined && !u.fled).length, left = all.filter((u) => u.out && !u.fled).length, A = all.find((u) => u.type === 'abdulaziz' && !u.fled);
    for (const d of T.dust) if (!d.done) out.push({ text: `Dust: ${ROADS[d.k].name}`, bad: true });
    if (rides) out.push({ text: `Riders on the way: ${rides}`, bad: true }); if (A) out.push(`Beat Abdul Aziz${health(A)}`);
    if (left) out.push({ text: `Out of the fort: ${left} men`, bad: true });
    out.push({ text: `Got through: ${T.in} of ${LET[g.difficulty]}`, bar: T.in / LET[g.difficulty], bad: true }, `Keep Maharana Sanga safe${health(S)}`); return out;
  },

  truth: '<b>What happened at Bayana:</b> Padshah Babur tells it himself. The soldiers of the fort came out too far and were beaten. His scouts could not get into the fort. Later a troop under Abdul Aziz, 1,000 to 1,500 men, was surprised near Khanwa and lost its flag. His men praised the Rajputs’ courage, and fear went through his camp. The Padshah gave up wine and had his cups broken. In his memoirs he uses the words of a holy war, to give his tired men courage, and he had his officers swear not to turn back; but Muslims fought on both sides. Whether Maharana Sanga took the fort is told differently. He did not attack at once, and the Padshah used the weeks to chain his carts together.',
  ending: (g) => (g.over === 'victory' ? ['Bayana', 'No help had reached Bayana, and the soldiers in the fort gave up. In Padshah Babur’s camp they now spoke of the Maharana’s horsemen in low voices.'] : g.task.end === 'king' ? ['Maharana Sanga is wounded and carried away', 'The four camps broke up, and each prince rode home by his own road.'] : ['The riders are inside', 'The riders had reached the soldiers of the fort, under the walls. Now Padshah Babur had an open door to the west.']),
};

// ================================================================ 5. Khanwa, 16 March 1527. Babur's guns stand behind a line of carts, chained together. In front of it nobody lives long; from behind the gunners are helpless.
// So one wing must be broken first. When the Maharana is hit, a noble takes his place under the umbrella, and the army holds together for five more minutes. Silhadi's troop stands on the right and does nothing: nobody knows why.
const CARTS = Array.from({ length: 12 }, (_, k) => [47 + k * 2, 26 + k * 2]), GUNS = [2, 4, 7, 9]; // the line runs down the screen; which carts have a gun behind them
const LOADS = [0, 2, 1, 3, 1, 0, 3, 2, 0, 3, 1]; // what lies on each cart: sacks of earth, bales, water jars, wood and ropes
export const behind = (u) => u.x - u.y > 20.5, RIGHT = spot(44, 19), LEFT = spot(76, 51), BABUR = spot(67, 25), CENTRE = spot(24, 74), SILHADI = spot(40, 87), LINE5 = spot(59, 38);
const WINGS = [{ at: RIGHT, lord: 'humayun', name: 'right' }, { at: LEFT, lord: 'mahdi', name: 'left' }], HOLDS = 300, HEART = 100, STRUCK = 140, RIDES = { easy: 420, standard: 340, hard: 230 }, AID = [[{ mughalhorse: 7, mughalbow: 4 }, { mughalhorse: 6, swordsman: 6, mughalbow: 4 }, { mughalhorse: 8, spearman: 7, mughalbow: 4 }], [{ mughalhorse: 7, spearman: 6 }, { mughalhorse: 6, swordsman: 6, mughalbow: 4 }]], HOUSE = [{ swordsman: 10, spearman: 8, mughalbow: 5 }, { spearman: 10, swordsman: 8, matchlockman: 4 }, { mughalhorse: 10, mughalbow: 6 }], MEWAR = { easy: 1.3, standard: 1.65, hard: 2.6 }, TENTS5 = spot(63, 29), crew = (g, n) => many(g, n * ({ standard: 0.9, hard: 0.84 }[g.difficulty] || 1)); // how long they fight on without the Maharana, and how much longer after each success; when he is hit at the latest; when Babur's wings come out by themselves; the fresh troops he sends to the wing that is attacked first, and to the other; his household troops before the tents; the strength of the Maharana's later men

export const khanwa = {
  names: ['Mewar', 'Padshah Babur'], flags: ['mewar', 'timurid'], weather: 'haze', folk: true, nobuild: true, notrain: true,
  walkin: { skip: ['ajja'], far: 24 },
  village: { guard: 0.6, keep: ['mewatihorse', 'lodihorse'], most: 110, comes: 'The battle begins', near: 'Dust in front of the carts. It will not be long.', here: 'Both armies stand ready.', raises: { town: ['villager'], barracks: ['spearman', 'swordsman'], range: ['archer'], stable: ['mewarhorse', 'rajput'] } },
  land: field.with({ woods: 'plains', wells: 0, starts: [[24, 74], [67, 25]], sights: [['well', 82.5, 30.5], ['well', 72.5, 24.5], ['cart', 8.5, 70.5], ['cart', 2.5, 61.5], ['haystack', 10.5, 60.5], ['cart', 70.5, 28.5], ['haystack', 84.5, 25.5], ['cow2', 86.5, 27.5]] }),
  story: 'There stood Padshah Babur’s army, behind its wagons. He had had carts tied together with chains, and between them stood cannon and men with long guns. Against him stood <b>Maharana Sanga</b>. It was said that he had won eighteen great battles. He had one eye, one arm and eighty scars. Behind him stood the princes of Rajasthan, the men of Raja Hasan Khan of Mewat, and the Afghans of Mahmud Lodi. Do not ride against the wagons. Break the Padshah’s wings, and come to the guns from behind.',
  hint: 'Gather, build and train soldiers first. Stay away from the front of the wagons, break one wing and take the guns from behind.',

  setup(g) {
    begin(g, { said: 0, wings: WINGS.map(() => ({ n: 0, left: 0, broken: 0, aid: 0, ta: 0 })), left: 0, struck: 0, guns: GUNS.length, flank: 0, help: 0 });
    clear(g, (e) => CARTS.some(([x, y]) => Math.abs(e.x - O - x - 1) + Math.abs(e.y - O - y - 1) < 12) || WINGS.some((w) => far(e, w.at) < 11) || far(e, BABUR) < 9 || far(e, CENTRE) < 15 || far(e, SILHADI) < 7 || far(e, spot(9, 56)) < 8 || far(e, spot(5, 65)) < 10 || far(e, spot(78, 27)) < 9);
    CARTS.forEach(([x, y], k) => { const b = g.addBuilding(k < CARTS.length - 1 ? 'wagon' : 'wagon_end', 1, O + x, O + y, true); if (b) { calm(b); b.seen = true; b.look = LOADS[k] || 0; } });
    homes(g, 0, [['house', 80, 21], ['house', 83, 22], ['house', 86, 24], ['house', 77, 24], ['house', 81, 25], ['house', 88, 28], ['house', 84, 28], ['house', 79, 29], ['house', 86, 32], ['house', 82, 33], ['storehouse', 90, 25], ['house', 84, 18]]);
    tents(g, 0, [[-1, 62], [2, 58], [8, 62], [10, 66], [7, 71], [1, 71], [-3, 67], [4, 66], [13, 61]]); tents(g, 1, [[66, 20], [70, 20], [73, 24], [64, 24]]);
    // his army: the guns and matchlocks behind the carts, two wings, the reserve
    GUNS.forEach((k) => { const [x, y] = CARTS[k]; for (const u of post(put(g, 'cannon', 1, O + x + 3.5, O + y - 1.5), { gun: 1 })) { u.dir = 5; u.firm = 1; u.hp = u.maxHp = 380; } });
    CARTS.forEach(([x, y], k) => { if (!GUNS.includes(k)) for (const u of post(put(g, 'matchlockman', 1, O + x + 2.6, O + y - 0.6, g.difficulty === 'easy' ? 1 : 2, 1), { gunner: 1 })) u.firm = 1; });
    post(ranks(g, 'swordsman', 1, O + 65, O + 33, crew(g, 10), 5), { gunner: 2 }); post(ranks(g, 'spearman', 1, O + 69, O + 38, crew(g, 8), 4), { gunner: 2 });
    WINGS.forEach((w, k) => { const men = [...put(g, w.lord, 1, w.at.x, w.at.y), ...ranks(g, 'mughalhorse', 1, w.at.x - 1, w.at.y + 2.5, crew(g, 10), 5), ...ranks(g, 'mughalbow', 1, w.at.x + 1, w.at.y - 5, crew(g, 6), 3), ...ranks(g, 'spearman', 1, w.at.x + 6, w.at.y - 1, crew(g, 7), 3)]; post(men, { wing: k }); g.task.wings[k].n = men.length; });
    const Z = put(g, 'babur', 1, BABUR.x, BABUR.y + 1)[0]; Z.umbrella = true; post([Z], { lord: 1 }); post(ranks(g, 'mughalhorse', 1, BABUR.x - 1, BABUR.y + 4, crew(g, 9), 5), { reserve: 1 });
    // yours: the princes of Rajasthan, Mewat, the Afghans of Mahmud Lodi
    const S = put(g, 'sanga', 0, CENTRE.x, CENTRE.y)[0]; S.umbrella = true; wear(S, sangaNow(2));
    ranks(g, 'rajput', 0, CENTRE.x + 1, CENTRE.y - 5, 12, 6); ranks(g, 'spearman', 0, CENTRE.x + 5, CENTRE.y + 3, 12, 4); ranks(g, 'archer', 0, CENTRE.x - 5, CENTRE.y + 3, 12, 4);
    put(g, 'hasankhan', 0, O + 11, O + 52); ranks(g, 'mewatihorse', 0, O + 10, O + 55, 10, 5); ranks(g, 'mewarhorse', 0, O + 17, O + 60, 8, 4);
    ranks(g, 'lodihorse', 0, CENTRE.x + 12, CENTRE.y + 7, 9, 3); ranks(g, 'swordsman', 0, CENTRE.x + 1, CENTRE.y + 10, 8, 4);
    for (const u of ranks(g, 'mewarhorse', 0, SILHADI.x, SILHADI.y, 10, 5)) { u.fled = true; u.keeps = 1; u.silhadi = 1; }
    know(g, field.open); mapped(g); for (const p of g.players) p.popCap = 140;
  },

  aim(g, u) { if (!u.silhadi) return false; if (g.time > (g.task.asked || 0)) { g.task.asked = g.time + 20; say(g, 'Raja Silhadi’s men are hesitating and take no orders. Nobody knows why.', true); } return true; },

  judge(g) {
    const T = g.task, S0 = mine(g, 0, 'sanga')[0], A = mine(g, 0, 'ajja')[0], S = S0 || A, dt = g.time - (T.now ?? g.time); T.now = g.time; mend(g);
    const own = soldiers(g, 0), foes = soldiers(g, 1), Z = mine(g, 1, 'babur')[0], done = (end, over) => { T.end = end; g.over = over; };
    lead(g, 'sanga', 'Maharana Sanga', S0).away = T.struck ? 1 : 0; if (S0) S0.crown = 1; if (T.struck) signs(g, 'ajja', 'Raj Rana Ajja of the Jhalas', A || null);
    if (!S) return done(T.struck ? 'noble' : 'king', 'defeat'); if (S0) wear(S0, sangaNow(2));
    if (T.said < 1 && g.time > 4) { T.said = 1; say(g, 'Chains between the carts. No horse will get through there.'); ping(g, LINE5); }
    if (T.said < 2 && g.time > 40) { T.said = 2; say(g, 'Raja Silhadi’s ten riders stand at the edge of the army, hesitate and take no orders. Nobody knows why.', false, SILHADI); }

    // the Maharana is hit: sooner in the thick of the fight, but at the latest after a while
    if (S0 && !T.struck && (S0.hp < S0.maxHp * 0.5 || g.time > STRUCK)) {
      T.struck = g.time; T.left = HOLDS; const us = soldiers(g, 0).filter((u) => u !== S0), mid = us.length ? { x: us.reduce((q, u) => q + u.x, 0) / us.length, y: us.reduce((q, u) => q + u.y, 0) / us.length } : S0, d = Math.max(1, Math.hypot(mid.x - S0.x, mid.y - S0.y)), back = Math.min(8, d), at = { x: S0.x + (mid.x - S0.x) / d * back, y: S0.y + (mid.y - S0.y) / d * back }; leave(g, S0); const N = put(g, 'ajja', 0, at.x, at.y)[0]; N.umbrella = true; N.dir = S0.dir; ping(g, N); // the noble takes the signs among his own men, some steps behind the place where the Maharana was hit, not alone among the enemy
      say(g, 'An arrow from far away has hit Maharana Sanga! A noble takes his place under the royal umbrella.', true); T.word = g.time + 5;
    }
    if (T.word && g.time > T.word) { T.word = 0; if (g.difficulty !== 'hard') cheer(g, 0.3); say(g, 'Maharana Sanga is carried to the rear and lives. Raj Rana Ajja of the Jhalas wears his signs, and the army fights on.'); ping(g, A || S); say(g, 'Keep Raj Rana Ajja behind the spearmen and away from the guns. For half a minute his guard shields him.'); }
    if (A && T.struck && g.time < T.struck + 30) A.hp = Math.max(A.hp, A.maxHp * 0.6); // time to lead him out: fifteen seconds after the Maharana was hit the day was lost before
    if (T.struck) { T.left = Math.max(0, T.left - dt); if (T.left <= 60 && !T.warn) { T.warn = 1; say(g, 'The first princes ask where the Maharana is.', true); } if (T.left <= 0) return done('time', 'defeat'); }

    // men who are not in the fight get their breath back; and new men come up behind the army after each success
    for (const u of own) if (!u.def.hero && u.hp < u.maxHp && g.time - (u.lastHit ?? -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.013 * dt);
    const gain = (text, k) => { const m = own.length ? { x: own.reduce((q, u) => q + u.x, 0) / own.length, y: own.reduce((q, u) => q + u.y, 0) / own.length } : S, l = far(m, CENTRE) || 1, at = { x: m.x + (CENTRE.x - m.x) / l * Math.min(l, 9), y: m.y + (CENTRE.y - m.y) / l * Math.min(l, 9) }, n = k * MEWAR[g.difficulty]; ranks(g, 'mewarhorse', 0, at.x, at.y, Math.round(6 * n), 3); ranks(g, 'spearman', 0, at.x - 4, at.y + 2, Math.round(8 * n), 4); ranks(g, 'archer', 0, at.x - 2, at.y + 5, Math.round(4 * n), 4); ping(g, at); if (T.struck) T.left = Math.min(HOLDS + 60, T.left + HEART); cheer(g, 0.25); say(g, text); }; if (T.next && g.time > T.next) { T.next = 0; gain('The next line of the princes has come up to you.', 1); }
    const lords = foes.filter((u) => u.def.hero), chief = lords.find((u) => u.type === 'babur'); if (chief && !T.beaten) { chief.fled = false; chief.hp = Math.max(chief.hp, chief.maxHp * 0.6); } // his own wound does not end the battle

    // his wings
    T.wings.forEach((w, k) => {
      const men = foes.filter((u) => u.wing === k); w.left = men.length; if (w.broken) return; const aid = AID[(T.first ?? k) === k ? 0 : 1], lord = men.find((u) => u.def.hero);
      if (!k && w.left < w.n * 0.7 && !T.shaken) { T.shaken = 1; say(g, 'The first charge has shaken his right wing!'); }
      if (lord && (w.aid < aid.length || w.left > w.n * 0.4)) lord.hp = Math.max(lord.hp, lord.maxHp * 0.6);
      if (w.aid < aid.length && w.left <= w.n * 0.4 && g.time > w.ta + 72) { // Babur sends fresh troops to the wing that gives way, as he tells it himself
        T.first ??= k; w.ta = g.time; let row = 0; const from = { x: BABUR.x + (WINGS[k].at.x - BABUR.x) * 0.35, y: BABUR.y + (WINGS[k].at.y - BABUR.y) * 0.35 }; for (const [type, n] of Object.entries(aid[w.aid])) for (const u of ranks(g, type, 1, from.x, from.y + 2 * row++, crew(g, n), 5)) { u.wing = k; u.post = { x: WINGS[k].at.x + (u.id % 5) - 2, y: WINGS[k].at.y + (u.id % 7) - 3 }; u.aid = 1; }
        say(g, ++w.aid === aid.length ? `Padshah Babur sends still more fresh troops to his ${WINGS[k].name} wing. They are the last he can spare for it.` : `Fresh troops from Padshah Babur’s centre are riding to his ${WINGS[k].name} wing!`, true); ping(g, from); T.next = g.time + 12; return;
      }
      if (w.aid < aid.length) return;
      if (w.left <= w.n * 0.3) { w.broken = 1; T.turn ||= g.time + 45; for (const u of men) { u.fled = true; u.order = null; } cheer(g, 0.45); say(g, T.guns ? 'One wing is breaking. Now turn on the guns!' : 'The other wing gives way as well.'); ping(g, LINE5); if (T.wings.filter((q) => q.broken).length === 1) gain('New men of Mewar and Mewat have come up, and the princes take heart.', 1.5); }
    });
    if (!T.help && T.wings.some((w, k) => own.filter((u) => far(u, WINGS[k].at) < 12).length > 3)) { T.help = g.time + 18; T.to = T.wings.findIndex((w, k) => own.filter((u) => far(u, WINGS[k].at) < 12).length > 3); }
    if (T.flank < 1 && (g.time > 95 || T.help)) { // his old trick: two bands ride round the wings and come from behind
      T.flank = 1; for (const [x, y] of [[36, 12], [88, 48]]) for (const u of ranks(g, 'mughalbow', 1, O + x, O + y, crew(g, 5), 3)) { u.flank = 1; u.via = x < 50 ? 0 : 1; }
      say(g, 'Riders on our flank. They want to get behind us.', true); ping(g, spot(36, 12)); ping(g, spot(88, 48));
    }
    if (!T.out && g.time > (RIDES[g.difficulty] ?? 230)) { T.out = 1; if (T.wings.some((w) => !w.broken)) say(g, 'Padshah Babur’s wings are riding out. He will not wait any longer.', true); }

    // guns and matchlocks: deadly to the front, helpless when somebody stands behind them
    const calmly = T.wings.every((w) => !w.broken); // when a wing has broken, the gunners look over their shoulders and shoot worse
    const go = walker(g), inside = own.filter((u) => behind(u) && far(u, LINE5) < 24); T.guns = foes.filter((u) => u.gun).length;
    for (const u of foes) {
      const close = own.some((o) => far(o, u) < 9);
      if (u.gun || u.gunner === 1) {
        const back = inside.some((o) => far(o, u) < 9); wear(u, back ? like(u.type, 'back', (d) => ({ atk: d.atk * 0.12, armor: 0 })) : like(u.type, (calmly ? 'front' : 'shaken') + g.difficulty, (d) => ({ atk: d.atk * (calmly ? 2.9 : 1.5), range: d.range + 2, los: d.range + 3, cooldown: d.cooldown * (g.difficulty === 'hard' ? 0.6 : 0.75), armor: (d.armor || 0) + 8 })));
        if (far(u, u.post) > 0.6) { u.x = u.post.x; u.y = u.post.y; u.path = null; } const t = u.order && u.order.id && g.byId.get(u.order.id); if (t && !back && behind(t)) u.order = null; continue;
      }
      if (u.flank) { if (close) hunt(g, [u]); else { const p = u.via ? spot(66, 72) : spot(26, 40); if (!u.leg && far(u, p) < 6) u.leg = 1; if (u.leg) go(u, S, 6, true); else go(u, p, 3, false); } continue; }
      if (T.tent || u.aid) { const foe = own.filter((o) => far(o, u) < (T.tent ? 60 : 13)).sort((a, b) => far(a, u) - far(b, u))[0]; if (close) hunt(g, [u]); else if (T.tent && !u.house && foe) go(u, foe, 4, true); else if (!T.tent && u.aid && !T.out) { if (foe) go(u, foe, 4, true); else go(u, u.post, 3, true); } else if (far(u, S) < 14 || T.out) go(u, S, 5, true); continue; }
      if (u.reserve) { if (close) hunt(g, [u]); else if (T.help && g.time > T.help) go(u, T.wings[T.to].broken ? LINE5 : WINGS[T.to].at, 5, true); continue; }
      if (own.some((o) => far(o, u) < (u.wing === undefined ? 8 : 11))) hunt(g, [u]); else if (T.turn && g.time > T.turn && u.wing !== undefined) go(u, { x: LINE5.x + 7, y: LINE5.y - 5 }, 5, true); else if (T.out && u.wing !== undefined) go(u, S, 5, true); else if (!u.order && far(u, u.post) > 2) go(u, u.post, 2, false);
    }
    for (const u of mine(g, 1)) if (u.fled) { if (u.y - O < 6 || far(u, spot(68, 3)) < 6) leave(g, u); else if (!u.order) g.cmdMove([u], O + 68, O + 3, false); }
    for (const u of mine(g, 0)) if (u.silhadi) { u.order = null; u.path = null; }
    // when the guns are silent his household troops stand before the tents, and who is left of the wings comes to them
    if (!T.guns && !T.tent) { T.tent = g.time; T.lines = 0; T.tl = -99; say(g, 'The guns are silent!'); gain('The road to Padshah Babur’s tents is open. New men are coming up: gather first, and rest a moment.', 1.3); }
    if (T.tent && !T.won) {
      const rest = foes.filter((u) => !u.gunner && u !== chief && !u.def.hero), few = Math.max(4, HOUSE.reduce((q, h) => q + Object.values(h).reduce((a, b) => a + b, 0), 0) * 0.2);
      if (T.lines < HOUSE.length && g.time > T.tent + 50 && (T.lines === 0 || (g.time > T.tl + 75 && rest.filter((u) => u.house).length <= few))) {
        let row = 0; for (const [type, n] of Object.entries(HOUSE[T.lines])) for (const u of ranks(g, type, 1, TENTS5.x + 2, TENTS5.y - 2 * row++, crew(g, n), 5)) { u.house = T.lines + 1; u.post = { x: u.x, y: u.y }; }
        T.lines++; T.tl = g.time; T.last = mine(g, 1).filter((u) => u.house === T.lines && !u.fled).length; ping(g, TENTS5); say(g, T.lines === 1 ? 'Padshah Babur’s household troops draw up before his tents.' : T.lines < HOUSE.length ? 'A second line of his household troops steps forward.' : 'His last riders come up to them. Padshah Babur himself is among them!', true); if (T.lines > 1) cheer(g, 0.35);
      }
      for (const u of foes) if (u.house && !u.order) { const near = own.filter((o) => far(o, u) < (g.time > T.tl + 45 ? 60 : 10)).sort((a, b) => far(a, u) - far(b, u))[0]; if (near) go(u, near, 3, true); }
      if (T.lines === HOUSE.length && g.time > T.tl + 15 && rest.length <= few && rest.filter((u) => u.house === T.lines).length <= T.last * 0.35 && T.wings.every((w, k) => w.broken || !foes.some((u) => u.wing === k && !u.def.hero) )) { T.won = g.time; T.beaten = 1; for (const u of foes) { u.fled = true; u.order = null; } say(g, 'Padshah Babur is led away from his tents. The field is ours!'); }
    }
    if (T.won && g.time > T.won + 7) return done('won', 'victory');
  },

  rings(g) { // where to go next
    const T = g.task; if (T.won) return [];
    if (!T.wings.some((w) => w.broken)) return WINGS.map((q) => ({ x: q.at.x, y: q.at.y, r: 5, bad: true, name: `His ${q.name} wing` }));
    const men = mine(g, 1).filter((u) => !u.fled && (T.guns ? u.gun : u.house)); return men.length ? [{ x: men.reduce((s, u) => s + u.x, 0) / men.length, y: men.reduce((s, u) => s + u.y, 0) / men.length, r: 6, bad: true, name: T.guns ? 'The guns' : 'Padshah Babur’s tents' }] : [];
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'sanga')[0], A = mine(g, 0, 'ajja')[0], out = [];
    if (!T.won && T.guns) out.push(T.wings.some((w) => w.broken) ? 'Go round where the wing stood, and take the guns from behind' : 'Break one of his two wings. Do not ride at the guns from the front');
    T.wings.forEach((w, k) => out.push(w.broken ? `His ${WINGS[k].name} wing is broken` : `His ${WINGS[k].name} wing: ${w.left} ${w.left === 1 ? 'man' : 'men'}`)); if (T.tent) out.push({ text: T.won ? 'Padshah Babur’s household troops are beaten' : `Padshah Babur’s household troops: ${T.lines ? soldiers(g, 1).filter((u) => u.house).length : 'drawing up'}`, bad: !T.won });
    if (T.guns) out.push({ text: `Guns still firing: ${T.guns} of ${GUNS.length}${T.guns && T.wings.some((w) => w.broken) ? '. Take them from behind' : ''}`, bad: T.guns > 0 });
    if (T.struck) out.push({ text: `The army keeps heart for ${clock(T.left)}`, bad: T.left < 60 }, `Keep Raj Rana Ajja safe${health(A)}`); else out.push(`Keep Maharana Sanga safe${health(S)}`); return out;
  },

  truth: '<b>What happened at Khanwa:</b> Padshah Babur won. Maharana Sanga’s horsemen charged for hours, but fresh troops, cannon and long guns broke them. The Maharana was hit and carried away unconscious. According to tradition a Jhala chief took his place under the royal umbrella. Raja Hasan Khan and many chiefs died. After the battle the Padshah had a tower built from the heads of the dead, as some rulers of his homeland did. Later books say that Silhadi changed sides. This is doubtful: Padshah Babur’s own report names Silhadi’s son among the Maharana’s dead. The Maharana vowed not to enter Chittor before he had beaten Padshah Babur. He died in 1528, reportedly poisoned by nobles who wanted no more war. His grandson was Maharana Pratap.',
  ending: (g) => (g.over === 'victory' ? ['The guns are silent', `A wing of Padshah Babur’s army was broken, and the guns behind the wagons were silent.${g.task.struck ? ' Maharana Sanga had been carried from the field, and he lived.' : ''} Nobody had thought that the wagons could be reached.`] : ['The army falls apart', 'The Maharana was carried from the field, and the guns went on firing. Without him the great army fell apart.']),
};
