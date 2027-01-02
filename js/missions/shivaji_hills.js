// Shivaji, chapters 1 and 3: Purandar (1648) and Kolhapur (1659). Facts and sources: docs/campaigns.md, section 6.
import { UNITS } from '../data.js';
import { O, put, raise, clear, mend, mine, clock, say, soldiers, health, hero, hunt, guard, station, leave, alive, atLeast } from './kit.js';
import { many, far, know, mapped, ping, calm, go, near } from './pratap_land.js';
import { NAMES, FLAGS, begin, tiles, ramparts, hillstone, homes, march, quarter, tough } from './shivaji_land.js';
import hill from '../lands/purandar.js';
import plain from '../lands/kolhapur.js';

const M = hill.marks, FORT = tiles(M.Fort), CAMP = tiles(M.Camp), PATH = hill.road('path');
const HEAPS = [['Stones1', 'Bend1', 'first'], ['Stones2', 'Bend2', 'second'], ['Stones3', 'Bend3', 'third']].map(([a, b, name]) => ({ at: tiles(M[a]), bend: tiles(M[b]), name }));
const WAVES = [{ swordsman: 12, spearman: 5 }, { swordsman: 15, spearman: 5, archer: 5 }, { swordsman: 16, spearman: 5, matchlockman: 4 }], WAIT = [45, 44, 48]; // the attacks, and how long each lets you wait
const SECOND = [{ swordsman: 5, spearman: 2 }, { swordsman: 7, archer: 2 }, { swordsman: 8, matchlockman: 2 }], BEHIND = 46; // the second line of each attack, so many seconds behind the first
const alone = (g) => HEAPS.filter((h, k) => g.task.heaps?.[k] && !near(g, 0, h.at, 3).length && !(g.time - (g.task.sent?.[h.name] ?? -99) < 25)), spare = (g) => soldiers(g, 0).filter((u) => u.heap === undefined && !u.def.hero && !HEAPS.some((h) => far(u, h.at) < 3) && !(u.order && u.order.t === 'attack')); // heaps with nobody beside them, and who may go there
const TENTS = [[-4, -3], [4, -4], [-4, 5]];
const REACH = 6.6, onBend = (g, h) => soldiers(g, 1).filter((u) => far(u, h.bend) < REACH).length; // how far the stones of a heap strike round its bend, and how many soldiers stand there

const FULL = { easy: 1, standard: 1.25, hard: 1.12 }; // how full the attacks are: without the stones they must be too much for him
const DAYLIGHT = 600; // seconds after the last attack until it is evening: by then their camp must be burnt

export const purandar = {
  HEAPS, // for the practice players
  names: NAMES, flags: FLAGS, nobuild: true, notrain: true, weather: 'fair',
  village: { standard: { war: { tire: 700 } }, hall: 'own', folk: [], most: 80, foe: 'The army of Bijapur', raises: { town: ['villager'], barracks: ['mavala', 'pattabaz'], range: ['archer'] } },
  land: hill.with({ sights: [['well', 61.5, 89.4], ['haystack', 66.4, 84.5], ['haystack', 47.4, 80.5], ['neem_1', 65.5, 88.5], ['mango_2', 47.4, 85.5], ['tuft1', 53.4, 88.4], ['tuft2', 63.5, 87.5], ['flowerA', 50.5, 80.4], ['shrub', 56.5, 89.4]], woods: 'hills', starts: [M.Gate, M.Camp], soil: [1.06, 0.9, 0.78], keep: (x, y) => Math.hypot(x - M.Fort[0], y - M.Fort[1]) < 13 || HEAPS.some((h) => Math.hypot(x + O - h.bend.x, y + O - h.bend.y) < 5) }),
  story: '<b>Shivaji Maharaj</b> was about eighteen, and he held forts that belonged to the Sultan of Bijapur. Now his father sat in the Sultan’s prison, and an army was climbing towards Purandar. The Maharaj had few men. They were farmers of these hills, called Mavale, and they knew how to walk on rock. The path had three bends, and above each lay a heap of stones. Do not go down to meet them. Let them come up tired.',
  hint: 'Gather, build and train soldiers first. Leave one man beside each heap of stones. Roll it down when the bend below is full of soldiers.',

  setup(g) {
    begin(g, { heaps: [0, 0, 0], wave: 0, next: WAIT[0], said: 0, held: 0, burnt: 0 }); know(g, (x, y) => hill.open(x, y) / 3);
    clear(g, (e) => far(e, CAMP) < 9 || HEAPS.some((h) => far(e, h.at) < 4.6 || (Math.abs((e.x - h.at.x) - (e.y - h.at.y)) < 4 && Math.abs(e.x + e.y - h.at.x - h.at.y - 6) < 7) || far(e, h.bend) < 3.5) || far(e, FORT) < 5 || hill.plan.wall.some(([x, y]) => Math.hypot(e.x - O - x, e.y - O - y) < 2)); ramparts(g, hill);
    calm(raise(g, 'town', 0, Math.round(FORT.x) - 2, Math.round(FORT.y) - 1)).style = 2;
    HEAPS.forEach((h, k) => { const b = raise(g, 'stoneheap', 0, Math.floor(h.at.x), Math.floor(h.at.y)); if (b) { b.fled = true; g.task.heaps[k] = b.id; } });
    for (const [x, y] of TENTS) { const b = raise(g, 'camp', 1, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y); calm(b); }
    station(put(g, 'spearman', 1, CAMP.x, CAMP.y + 1, many(g, 8), 4)).forEach((u) => { u.watch = 1; });
    for (const u of put(g, 'shivaji', 0, HEAPS[2].bend.x - 3, HEAPS[2].bend.y + 1)) u.hp = u.maxHp = 940; // he fights in the front row here, and there up to eight reach him at once
    put(g, 'mavala', 0, HEAPS[2].bend.x - 4, HEAPS[2].bend.y + 2, 26, 6); put(g, 'archer', 0, HEAPS[2].bend.x - 5, HEAPS[2].bend.y + 1, 8, 2);
    HEAPS.forEach((h) => put(g, 'mavala', 0, h.at.x, h.at.y + 1, 1)); mapped(g);
    hillstone(g); homes(g, [['cistern', 49, 87], ['storehouse', 62, 81], ['house', 48, 82], ['house', 51, 80], ['house', 61, 85]]);
  },

  judge(g) {
    tough(g, 1.15);
    if (g.task.fall && g.time >= g.task.fall.t) { const h = HEAPS[g.task.fall.k]; g.task.fall = null; g.mission.strike(g, h); }
    const T = g.task, S = hero(g, 'shivaji', 'Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 60;
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'They are at the foot of the hill. Put one man beside each heap of stones. Below each heap a golden ring marks its bend: roll the stones when many soldiers are inside it.'); }
    const climb = foes.filter((u) => u.wave), up = T.wave && !T.beaten;
    if (up && T.both && climb.length <= T.n * 0.15) { // what is left of an attack goes back
      for (const u of climb) { u.fled = true; u.off = 1; u.order = null; }
      T.beaten = 1; T.next = g.time + (WAIT[T.wave] || 0); const more = put(g, 'mavala', 0, FORT.x + 3, FORT.y - 1, [6, 8, 4][T.wave - 1], 4); go(g, more, tiles(M.Gate));
      say(g, T.wave < WAVES.length ? `The ${['first', 'second', 'third'][T.wave - 1]} attack is beaten. Rest your men. ${T.wave === 1 ? 'Six' : 'Eight'} men of the valley have come to help you.` : 'The third attack is beaten too, and they have nobody left. Now go down the path and burn their camp!');
    }
    if (T.wave < WAVES.length && (!T.wave || T.beaten) && g.time > T.next) {
      const men = WAVES[T.wave]; T.wave++; T.beaten = 0; T.n = 0; T.both = 0; T.t0 = g.time;
      for (const [type, n] of Object.entries(men)) for (const u of put(g, type, 1, CAMP.x + 5, CAMP.y + 2, many(g, n * (FULL[g.difficulty] || 1)), 5)) { u.wave = T.wave; T.n++; }
      ping(g, CAMP); say(g, ['Drums at the foot of the hill. The first of them are on the path.', 'They come again, and this time there are bowmen among them.', 'They send everybody they have, with guns in front. This is the last attack.'][T.wave - 1], true);
    }
    if (up && !T.both && g.time > T.t0 + BEHIND) { // more of them follow on the path
      T.both = 1; for (const [type, n] of Object.entries(SECOND[T.wave - 1])) for (const u of put(g, type, 1, CAMP.x + 5, CAMP.y + 2, many(g, n * (FULL[g.difficulty] || 1)), 5)) { u.wave = T.wave; T.n++; }
      ping(g, CAMP); say(g, ['A second line follows them up the path.', 'More of them are climbing behind the bowmen.', 'Their last men leave the camp and climb too.'][T.wave - 1], true);
    }
    for (const u of us) { // whoever stands by the stones stays there, unless he is sent elsewhere or somebody is upon him
      const k = u.heap ?? HEAPS.findIndex((h, n) => T.heaps[n] && far(u, h.at) < 2.2); if (k < 0) continue;
      if (!T.heaps[k] || (u.order && !u.order.auto && !u.order.back)) { u.heap = undefined; continue; } u.heap = k;
      if (u.order?.auto && !near(g, 1, u, 1.8).length) { g.cmdMove([u], HEAPS[k].at.x, HEAPS[k].at.y + 1, false); u.order.back = true; }
    }
    // the flat ground belongs to their horse until the last attack is beaten
    const last = T.wave === WAVES.length && T.beaten, bold = us.filter((u) => far(u, CAMP) < 13);
    if (!last && bold.length > 2 && g.time > (T.ride || 0)) { T.ride = g.time + 45; for (const u of put(g, 'bijapurhorse', 1, CAMP.x - 3, CAMP.y - 4, many(g, 12), 4)) u.ride = 1; ping(g, CAMP); say(g, 'Horsemen! On the flat ground they are the masters. Back up the path!', true); }
    const riders = foes.filter((u) => u.ride); if (bold.length && !last) hunt(g, riders, bold[0], 12); else for (const u of riders) { if (far(u, CAMP) < 6) leave(g, u); else go(g, [u], CAMP); }
    march(g, climb.filter((u) => !u.off), PATH.slice(1)); hunt(g, climb.filter((u) => !u.order && !u.off && far(u, FORT) < 9)); guard(g, foes.filter((u) => u.watch), 9);
    for (const u of mine(g, 1)) if (u.off) { if (far(u, CAMP) < 5) leave(g, u); else go(g, [u], CAMP); }
    if (!up) for (const u of us) if (far(u, FORT) < 16 && g.time - (u.lastHit || -99) > 6) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt); // rest and water

    if (last) for (const b of g.ents) if (b.type === 'camp' && b.owner === 1 && !b.base && !b.dead) { // a torch needs a quiet moment
      const by = near(g, 0, b, 4).length && !near(g, 1, b, 5).length; b.fire = by ? (b.fire || 0) + dt : 0; if (b.fire > 4) { b.fled = false; g.kill(b); T.burnt++; ping(g, b); if (T.burnt < TENTS.length) say(g, 'The tent burns.'); }
    }
    if (last && T.burnt < TENTS.length) { // the camp has to be burnt before it is evening: whoever stays on the hill, or in the houses, leaves it to them
      T.last ||= g.time; const left = T.last + DAYLIGHT - g.time; if (!T.late && left < DAYLIGHT / 2) { T.late = 1; say(g, 'It will be evening in five minutes. Burn their camp before that, or they stay at the foot of the hill.', true); ping(g, CAMP); } else if (T.late === 1 && left < 60) { T.late = 2; say(g, 'One minute more, then it is evening, and their camp still stands!', true); }
    }
    const alone = near(g, 1, FORT, 5).length && !near(g, 0, FORT, 7).length; T.held = alone ? T.held + dt : 0;
    if (alone && !T.warned) { T.warned = 1; say(g, 'They are in the fort! Drive them out!', true); } else if (!alone) T.warned = 0;
    mend(g);
    if (!S) { T.end = 'fallen'; g.over = 'defeat'; } else if (T.held > 20) { T.end = 'fort'; g.over = 'defeat'; } else if (us.length < 4) { T.end = 'spent'; g.over = 'defeat'; } else if (T.burnt >= TENTS.length) { T.end = 'burnt'; g.over = 'victory'; } else if (T.last && g.time > T.last + DAYLIGHT) { T.end = 'evening'; g.over = 'defeat'; }
  },
  acts(g) { return HEAPS.flatMap((h, k) => (g.task.heaps[k] && near(g, 0, h.at, 3).length ? [{ key: 'heap' + k, label: `Stones on the ${h.name} bend: ${onBend(g, h)} there` }] : [])).concat(alone(g).length && spare(g).length ? [{ key: 'watch', label: alone(g).length > 1 ? 'Send a man to each heap' : `Send a man to the ${alone(g)[0].name} heap` }] : []); },
  rings: (g) => HEAPS.flatMap((h, k) => (g.task.heaps[k] ? [{ x: h.bend.x, y: h.bend.y, r: REACH, bad: onBend(g, h) > 7, name: `${h.name[0].toUpperCase()}${h.name.slice(1)} bend` }] : [])), // where the stones of each heap strike: red when the bend is full
  act(g, key) {
    if (key === 'watch') { for (const h of alone(g)) { const u = spare(g).sort((a, b) => far(a, h.at) - far(b, h.at))[0]; if (!u) return; g.cmdMove([u], h.at.x, h.at.y + 1, false); g.task.sent = { ...g.task.sent, [h.name]: g.time }; } return; }
    const T = g.task, k = +key.slice(4), h = HEAPS[k], b = h && g.byId.get(T.heaps[k]); if (!b || !near(g, 0, h.at, 3).length) return;
    if (!onBend(g, h) && !(T.sure?.k === k && g.time - T.sure.t < 8)) { T.sure = { k, t: g.time }; say(g, `Nobody is on the ${h.name} bend now, and each heap works only once. Press again to roll it all the same.`, true); return; }
    T.heaps[k] = 0; const [x, y] = [Math.floor(b.x), Math.floor(b.y)]; g.stand(b, false); b.dead = true; calm(raise(g, 'stoneheap_rolled', 0, x, y)); T.fall = { k, t: g.time + 1.5 };
    for (let n = 0; n < 11; n++) { const w = n * 2.4, r = REACH * 0.8 * Math.sqrt((n + 0.5) / 11), tx = h.bend.x + Math.cos(w) * r, ty = h.bend.y + Math.sin(w) * r; g.projectiles.push({ sx: h.at.x, sy: h.at.y, sz: 1, x: h.at.x, y: h.at.y, z: 1, tx, ty, id: 0, t: -n * 0.09, dur: 1.25 + (n % 3) * 0.15, def: UNITS.mahashila, owner: 0, srcId: 0, roll: n + 1 }); } // the stones themselves, seen all the way down
    g.events.push({ type: 'collapse', x: h.at.x, y: h.at.y, owner: 0, size: 1 });
  },
  // They have come down on the bend.
  strike(g, h) {
    let n = 0; for (const u of soldiers(g, 1)) if (far(u, h.bend) < REACH) { n++; g.damage({ atk: 95, cls: 'gun' }, 0, null, u); if (!u.dead) { u.path = null; u.order = { t: 'wait', left: 2.5 }; } }
    g.events.push({ type: 'collapse', x: (h.at.x + h.bend.x) / 2, y: (h.at.y + h.bend.y) / 2, owner: 0, size: 2 }, { type: 'collapse', x: h.bend.x, y: h.bend.y, owner: 0, size: 3 });
    say(g, n > 7 ? 'The stones leap down the slope and sweep the bend clean!' : n ? `The stones go down. ${n === 1 ? 'One man was' : n + ' men were'} on the bend.` : 'The stones roll over an empty path.', !n);
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivaji')[0], out = [], left = T.heaps.filter(Boolean).length, last = T.wave === WAVES.length && T.beaten;
    if (last) out.push(`Burn the camp at the foot of the hill: ${T.burnt} of ${TENTS.length} tents`, 'Men beside a tent set it on fire', 'It takes 4 s, with no enemy near', { text: `Evening in ${clock(Math.max(0, (T.last ?? g.time) + DAYLIGHT - g.time))}`, bad: T.late > 0 });
    else if (left && T.wave && !T.beaten) { const full = HEAPS.map((h, k) => (T.heaps[k] ? onBend(g, h) : 0)), k = full.indexOf(Math.max(...full)); out.push(full[k] ? { text: `Soldiers on the ${HEAPS[k].name} bend: ${full[k]}`, bad: full[k] > 7 } : 'Soldiers on the bends: 0'); } // always one line, so that the buttons below stay where they are
    else { out.push({ text: `Beat back the attacks: ${T.wave - (T.beaten || !T.wave ? 0 : 1)} of ${WAVES.length}`, bar: (T.wave - (T.beaten || !T.wave ? 0 : 1)) / WAVES.length }); if (!T.wave || T.beaten) out.push(`The next attack in ${clock(Math.max(0, T.next - g.time))}`); out.push(left ? `Heaps of stones left: ${left}. Each works once` : 'The stones are used up'); const alone = HEAPS.filter((h, k) => T.heaps[k] && !near(g, 0, h.at, 3).length).map((h) => h.name); if (alone.length) out.push({ text: alone.length === 3 ? '3 heaps have nobody beside them: send a man to each' : `Nobody is beside the heap${alone.length > 1 ? 's' : ''} above the ${alone.join(' and the ')} bend: send a man ${alone.length > 1 ? 'to each' : 'there'}`, bar: 1, bad: true }); }
    if (T.held) out.push({ text: 'They hold the fort!', bar: T.held / 20, bad: true });
    out.push({ text: `Keep Shivaji Maharaj safe${health(S)}`, bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Shivaji Maharaj', mine(g, 0, 'shivaji')[0]), g.task.held > 0 && { text: `They hold the fort ${Math.floor(g.task.held)} of 20`, bad: true }, atLeast(soldiers(g, 0).length, 4, true)],

  truth: '<b>What happened at Purandar in 1648:</b> while Shivaji Maharaj’s father Shahaji Raje was a prisoner, Bijapur sent an army to win back Purandar. It could not drive Shivaji Maharaj out. So the poet of his own court tells it. How the fight went, hour by hour, is told only in later Marathi tales, with names and brave deeds that we cannot check; the stones, the three attacks and the burning camp are ours. How the Maharaj had got Purandar is told in more than one way: one story says that three brothers who kept the fort were quarrelling, and that he was called in, locked up all three and kept the place himself. Two later chronicles say that he gave the younger brothers land elsewhere. Why his father was arrested is disputed. The chronicles of Bijapur say that he had disobeyed orders in the south. A Maratha book written more than a hundred and fifty years later says that it was because of his son.',
  ending(g) {
    if (g.over === 'victory') return ['Purandar is held', `Their camp was empty. ${g.stats[0].lost} of the Maharaj’s men were dead. ${g.stats[0].lost ? 'The others' : 'They'} carried new stones up the hill.`];
    return { fort: ['Purandar is lost', 'Bijapur’s flag went up over the gate. The Maharaj slipped away over the rocks with those who could still walk.'], spent: ['The path is open', 'Too few men were left to close it.'], evening: ['Their camp still stands', 'All three attacks were beaten, but nobody went down the hill. In the evening the soldiers of Bijapur sat round their fires as before.'] }[g.task.end] || ['Shivaji Maharaj is wounded and carried away', 'His men carried him away over the rocks. Without him nobody held the path.'];
  },
};

// ================================================================ Kolhapur, 28 December 1659
// The open plain north-west of the town; where exactly the armies met is not known: docs/places/kolhapur.md.
const F = plain.marks, WEST = tiles(F.West), EAST = tiles(F.East), HOME = plain.road('miraj'), BACK = tiles([HOME[0], HOME[HOME.length - 1]].sort((a, b) => Math.hypot(b[0] - F.East[0], b[1] - F.East[1]) - Math.hypot(a[0] - F.East[0], a[1] - F.East[1]))[0]);
// The three blocks: side is their place in the line, left and right of its middle as they look at you. men, wide: how they stand
const BLOCKS = [
  { name: 'Fazl Khan’s wing', side: -12, men: { bijapurhorse: 12, spearman: 4 }, wide: 4 },
  { name: 'The other wing', side: 12, men: { bijapurhorse: 12, spearman: 4 }, wide: 4 },
  { name: 'The centre', side: 0, men: { elephant: 5, swordsman: 14, matchlockman: 7 }, wide: 7 },
  { name: 'The last squadron', side: 12, men: { bijapurhorse: 14 }, wide: 4 }, // kept behind; it takes the place of the first wing that breaks
];
// Kolhapur itself, a town for more than seven hundred years by then, south of the river and far from the field; its lanes are guessed, its great temple is not shown
const KARVIR = [[76, 37, 2, 1], [83, 36, 2, 1], [90, 34, 2, 1], [98, 36, 2, 1], [104, 40, 1, 2], [76, 50, 2, 1], [83, 53, 2, 1], [90, 55, 2, 1], [98, 53, 2, 1], [104, 48, 1, 1], [78, 31, 1, 1], [86, 29, 2, 1], [95, 29, 1, 1], [80, 58, 1, 1], [88, 60, 2, 1], [82, 41, 1, 1], [82, 48, 1, 1]];
const REST = 62, EVENING = 960; // seconds a beaten wing needs to form again; seconds until it is evening: by then the field must be won
const turn = (a, b, most) => { const d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); return a + Math.max(-most, Math.min(most, d)); };
const place = (L, side, i, j) => { const c = Math.cos(L.a), s = Math.sin(L.a); return { x: L.x + (side + i) * -s - j * c, y: L.y + (side + i) * c - j * s }; }; // i along the line, j behind it; L.a: where it looks

export const kolhapur = {
  names: NAMES, flags: FLAGS, nobuild: true, notrain: true, weather: 'fair',
  // The battle opens with a camp west of the field (js/missions/village.js): two fifths of the riders are there, the others are raised from the villages.
  village: { at: [F.West[0] - 9, F.West[1] + 9], guard: 0.5, res: { food: 1900, wood: 500, stone: 150, iron: 0 }, most: 85, foe: 'Rustam Zaman', folk: [[28, 62, 3], [47, 86, 2]],
    raises: { town: ['villager'], stable: ['marathahorse'] }, then(g) { g.task.n = 24; } },
  land: plain.with({ starts: [F.West, F.East], keep: (x, y) => Math.hypot(x - F.Field[0], y - F.Field[1]) < 24 }),
  story: 'Seven weeks before, Afzal Khan had stood at the door of Shivaji Maharaj. Eighteen days later the Maharaj held Panhala, and the land of Bijapur lay open. But then came a second army. Rustam Zaman led it, and Fazl Khan rode with him; it was his father who had died at Pratapgad. This time the Maharaj had no forest and no wall. He had horses that were faster than theirs. Leave the centre with its elephants alone. Ride round the wings and strike them from the side, and the centre will look behind it.',
  hint: 'Raise riders in the camp first. Then strike from the side or from behind, ride away, let the horses rest, and strike again.',

  setup(g) {
    begin(g, { line: { x: EAST.x, y: EAST.y, a: Math.atan2(WEST.y - EAST.y, WEST.x - EAST.x) }, blocks: BLOCKS.map((b) => ({ n: 0, heart: 100, broken: 0, side: b.side })), said: 0, n: 0, breath: 100 }); know(g, plain.open);
    clear(g, (e) => far(e, tiles(F.Field)) < 20); quarter(g, KARVIR, [[91, 38]], 19); const L = g.task.line;
    BLOCKS.slice(0, 3).forEach((b, k) => { let n = 0; for (const [type, many_] of Object.entries(b.men)) for (let q = 0, m = type === 'elephant' ? many_ : many(g, many_); q < m; q++) {
      const el = type === 'elephant', i = el ? (q - (m - 1) / 2) * 2.2 : ((n % b.wide) - (b.wide - 1) / 2) * 1.1, j = el ? -1.6 : Math.floor(n++ / b.wide) * 1.1, at = place(L, b.side, i, j), [u] = put(g, type, 1, at.x, at.y); if (u) { Object.assign(u, { block: k, i, j }); g.task.blocks[k].n++; }
    } });
    for (const [type, k, j] of [['fazlkhan', 0, -1.4], ['rustamzaman', 2, 5]]) { const at = place(L, BLOCKS[k].side, 0, j), [u] = put(g, type, 1, at.x, at.y); Object.assign(u, { block: k, i: 0, j }); }
    [[-5, -5], [-2, -2], [2, 2], [5, 5]].forEach(([x, y], k) => { for (const u of put(g, 'marathahorse', 0, WEST.x + x, WEST.y + y, 13, 4)) u.band = k; });
    put(g, 'shivajirides', 0, WEST.x - 2, WEST.y + 2); put(g, 'netaji', 0, WEST.x + 4, WEST.y + 3); g.task.n = soldiers(g, 0).length;
  },

  judge(g) {
    const T = g.task, L = T.line, S = hero(g, 'shivajirides', 'Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; if (!T.village) g.players[0].popCap = 60;
    if (!T.said && g.time > 3) { T.said = 1; say(g, 'There they stand: elephants in the middle, heavy riders on both wings. They turn slowly. Ride round them.'); }
    const mid = us.length ? { x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length } : WEST, both = T.blocks[0].broken && T.blocks[1].broken && T.blocks[3].broken, gone = T.blocks.findIndex((b, k) => k < 2 && b.broken);
    if (gone >= 0 && !T.last && g.time > T.blocks[gone].broken + 28) {
      T.last = 1; const b = T.blocks[3], at = place(L, 0, 0, 12); b.side = T.blocks[gone].side; b.from = g.time; let q = 0; for (const u of put(g, 'bijapurhorse', 1, at.x, at.y, Math.min(8, many(g, 8)), 4)) { Object.assign(u, { block: 3, i: (q % 4 - 1.5) * 1.1, j: Math.floor(q / 4) * 1.1 }); q++; b.n++; } b.from = g.time;
      ping(g, at); say(g, 'Rustam Zaman sends his last squadron out. It does not wait in the line: it rides straight at us!', true);
    }
    // the line turns after you and comes on, both slowly
    L.a = turn(L.a, Math.atan2(mid.y - L.y, mid.x - L.x), 0.045 * dt);
    if (g.time > 25 && Math.hypot(mid.x - L.x, mid.y - L.y) > 7) { const v = 0.4 * dt, x = L.x + Math.cos(L.a) * v, y = L.y + Math.sin(L.a) * v; if (plain.open(x - O, y - O) <= 0 && !plain.water(x - O, y - O)) { L.x = x; L.y = y; } }
    const ax = Math.cos(L.a), ay = Math.sin(L.a);

    T.blocks.forEach((b, k) => {
      if (b.broken || !b.n || g.time < (b.from || 0) + 3) return;
      if (b.away) { // fallen back behind the centre: they catch their breath and form again
        const men = mine(g, 1).filter((u) => u.block === k && !u.off); for (const u of men) { u.post = null; go(g, [u], place(L, b.side * 0.35, 0, 8)); u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.005 * dt); }
        if (g.time > b.away + REST) { b.away = 0; b.heart = 100; b.from = g.time; for (const u of men) { u.fled = false; u.back = 0; u.order = null; } ping(g, place(L, b.side, 0, 0)); say(g, `${BLOCKS[k].name} is back in the line. Beat it a second time, and it will not come back.`, true); }
        return;
      } const def = BLOCKS[k], men = foes.filter((u) => u.block === k && !u.def.hero), wing = k !== 2; let flank = 0, front = 0;
      for (const u of foes) if (u.block === k) u.post = place(L, b.side, u.i, u.j);
      const c = men.length ? { x: men.reduce((s, u) => s + u.x, 0) / men.length, y: men.reduce((s, u) => s + u.y, 0) / men.length } : L;
      for (const u of us) { const d = far(u, c); if (d < 6.8) { if (((u.x - c.x) * ax + (u.y - c.y) * ay) / (d || 1) < 0.45) flank++; else front++; } }
      if (wing && flank > 3 && flank > front) for (const u of men) u.cooldown = Math.min(1.5, Math.max(0, u.cooldown) + dt * (g.difficulty === 'hard' ? 0.8 : 0.85)); // struck from the side they get in each other’s way
      if (wing) { b.heart -= dt * (Math.min(12, flank) * (g.difficulty === 'hard' ? 0.46 : 0.4) + Math.min(12, front) * 0.04); if (flank > 3 && !b.told) { b.told = 1; say(g, `${def.name} is struck from the side, and its ranks fall into one another.`); } if (front > 5 && front > flank * 2 && !b.warn) { b.warn = 1; say(g, 'From the front they stand like a wall. Go round them!', true); } }
      else if (!both) for (const u of men) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // it stands firm, the tired men change places
      else b.heart = (men.length / b.n - 0.55) * 222;
      if (b.heart > 0 && (men.length > b.n * (k < 2 && !b.fell ? 0.5 : 0.25) || (!wing && !both))) return;
      if (k < 2 && !b.fell) { b.fell = 1; b.away = g.time; for (const u of mine(g, 1)) if (u.block === k) { u.fled = true; u.back = 1; u.order = null; } ping(g, c); const out = place(L, b.side * 2.3, 0, -3), men_ = us.filter((u) => far(u, c) < 11); if (men_.length) g.cmdMove(men_, out.x, out.y, false); /* else they turn on the centre by themselves, and it never tires */ say(g, `${def.name} falls back. Do not follow it: guns are waiting there! Your riders turn away. Let the horses rest.`); return; }
      b.broken = g.time; for (const u of foes) if (u.block === k) { u.fled = true; u.off = 1; u.order = null; u.post = null; }
      ping(g, c); if (wing) say(g, T.blocks.every((q, n) => n === 2 || q.broken) ? 'Nothing stands beside the centre any more. It looks behind it. Now!' : `${def.name} breaks and rides for the Miraj road.${k ? '' : ' Fazl Khan goes with it.'}`);
    });
    if (T.blocks[2].broken && !T.won) { T.won = g.time; say(g, 'The centre turns. Rustam Zaman leaves the field!'); for (const u of foes) if (!u.off) { u.fled = true; u.off = 1; } }
    guard(g, foes.filter((u) => u.post && !u.off && u.block !== 3), 6); hunt(g, foes.filter((u) => u.block === 3), S, 3); // the last squadron does not stand in line, it rides at the riders
    if (!both) { const shy = us.filter((u) => u.order && u.order.auto && u.order.t === 'attack' && g.byId.get(u.order.id)?.block === 2); // nobody rides at the firm centre of his own accord: he turns away from it. Who is told to, does
      if (shy.length) { const x = shy.reduce((n, u) => n + u.x, 0) / shy.length - L.x, y = shy.reduce((n, u) => n + u.y, 0) / shy.length - L.y, q = 18 / (Math.hypot(x, y) || 1); g.cmdMove(shy, L.x + x * q, L.y + y * q, false); } }
    // a small horse is fast, but not for long
    const busy = us.filter((u) => foes.some((v) => far(u, v) < 4)).length / (us.length || 1), clear_ = us.filter((u) => far(u, L) > 13).length / (us.length || 1);
    T.breath = Math.max(0, Math.min(100, T.breath + dt * (clear_ * 4.5 - busy * 2.2))); if (T.breath < 25) { for (const u of us) if (u.cooldown > 0) u.cooldown += dt * 0.45; if (!T.tired) { T.tired = 1; say(g, 'The horses are out of breath. Ride away from the enemy and let them rest!', true); } } else if (T.breath > 60) T.tired = 0;
    for (const u of mine(g, 1)) if (u.off || (u.fled && !u.back)) { if (far(u, BACK) < 5 || (T.won && g.time > T.won + 60)) leave(g, u); else go(g, [u], BACK); }
    if ((T.blocks[0].broken || T.blocks[1].broken || (T.blocks[0].fell && T.blocks[1].fell)) && !T.more) { T.more = 1; const more = put(g, 'marathahorse', 0, WEST.x - 6, WEST.y + 2, g.difficulty === 'hard' ? 40 : 28, 7); ping(g, WEST); say(g, 'More of your riders have come down from Panhala.'); for (const u of more) u.band = 4; }
    mend(g); for (const u of us) if (!u.def.hero && far(u, L) > 14 && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.03 * dt); // out of the fight the horses get their breath back

    if (!S) { T.end = 'fallen'; g.over = 'defeat'; } else if (us.length < T.n * 0.34) { T.end = 'spent'; g.over = 'defeat'; } else if (T.won && g.time > T.won + 6) { T.end = 'broken'; g.over = 'victory'; } else if (!T.won && g.time > EVENING) { T.end = 'evening'; g.over = 'defeat'; }
    if (!T.late && !T.won && g.time > EVENING - 180) { T.late = 1; say(g, 'The sun is going down. In three minutes it is dark, and Rustam Zaman still holds the field. Strike the wings now!', true); }
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivajirides')[0], out = [], w = [0, 1, 3].map((k) => ({ ...T.blocks[k], name: ['Fazl Khan’s wing', 'the other wing', '', 'the last squadron'][k] })), left = w.filter((b) => !b.broken).length, us = soldiers(g, 0).length, least = Math.ceil(T.n * 0.34);
    out.push(left ? 'Strike the wings from the side or from behind' : 'Both wings are gone. Break the centre!');
    w.forEach((b) => { if (!b.broken && b.n && !b.away) out.push({ text: `Courage of ${b.name}`, bar: b.heart / 100, bad: true }); });
    w.forEach((b) => { if (b.away) out.push({ text: `${b.name[0].toUpperCase()}${b.name.slice(1)} forms again in ${clock(Math.max(0, b.away + REST - g.time))}`, bar: (g.time - b.away) / REST, bad: true }); });
    out.push({ text: T.breath < 25 ? 'The horses are tired: ride away and rest' : 'Breath of your horses', bar: T.breath / 100, bad: T.breath < 25 });
    if (left) out.push('The centre stands firm: keep away from it'); if (T.late && !T.won) out.push({ text: `Dark in ${clock(Math.max(0, EVENING - g.time))}`, bar: (EVENING - g.time) / 180, bad: true });
    out.push(`Riders: ${us}. You need at least ${least}`, { text: `Keep Shivaji Maharaj safe${health(S)}`, bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Shivaji Maharaj', mine(g, 0, 'shivajirides')[0]), atLeast(soldiers(g, 0).length, Math.ceil(g.task.n * 0.34))],

  truth: '<b>What happened on 28 December 1659:</b> only weeks after Pratapgad, Shivaji Maharaj beat a second army of Bijapur near Kolhapur. Rustam Zaman led it, and Fazl Khan was with him. Modern books give about 10,000 men on their side and 3,500 to 5,000 riders on his, and say that he struck the wings and that the centre then left the field. We found no source of the time for this order of battle, nor for the losses, which the books give anywhere from 2,000 to 7,000 men. The exact field is not known either, and one historian puts the battle a month later. That the wings break from the side, form again once, and that the centre waits for them is our way of showing it. Afterwards Maratha riders went deep into the land of Bijapur. The Sultan did not give in. In the next spring he sent a better general.',
  ending(g) {
    if (g.over === 'victory') return ['The plain is empty', `The enemy rode away to Miraj. ${g.stats[0].lost} riders were dead. The others asked where they would ride next.`];
    if (g.task.end === 'evening') return ['It is dark', 'Rustam Zaman still stood in the field when the sun went down. The Maharaj led his riders back to the hills.'];
    return g.task.end === 'spent' ? ['Too few horses', 'More than half of the riders were gone. The Maharaj led the others back to the hills before the elephants reached them.'] : ['Shivaji Maharaj is wounded and carried away', 'His riders lifted him onto a horse and broke out towards Panhala. The field belonged to Bijapur.'];
  },
};
