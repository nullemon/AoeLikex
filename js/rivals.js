// The characters of the computer's kingdoms in Single Player. Each changes how js/ai.js plays, never what things cost or how strong its people are.
// A match without a character ('even', older saves) plays exactly as LEVELS in js/ai.js says.
//   likes   how much more or less of a kind of soldier it wants       first   the yard it builds before all others, and of which it later has several
//   kin     so many of the kinds it likes most (likes above 2) it wants before it trains anybody else, once a handful guards the town
//   towers  archer towers in all (3 where nothing is said)            towerAt from when it builds the first
export const RIVALS = {
  even: { name: 'Even-handed', says: 'Builds, trades and fights in equal measure.', pic: 'unit:swordsman' },
  raider: { name: 'Raider', says: 'Comes early and often, in small parties.', pic: 'unit:spearman' },
  builder: { name: 'Builder', says: 'Stays behind walls and towers, then marches late with a great army.', pic: 'building:tower' },
  horse: { name: 'Horse lord', says: 'Fights from the saddle and hunts villagers in the fields.', pic: 'unit:horseman' },
  elephant: { name: 'Elephant lord', says: 'Starts slowly. Later, elephants break the walls.', pic: 'unit:elephant' },
};
export const WAYS = Object.keys(RIVALS);

const HOW = {
  even: { standard: { towers: 3, towerAt: 400, age2: 480, soft: { until: 1140, army: 14, visits: [[560, 5, 6], [900, 6, 8]] } } },
  raider: {
    easy: { firstAttack: 660, wave: 3, waveMax: 7, rest: 170, waveLate: 10 },
    standard: { age2: 660, age3: 1380, waveGrow: 1, rest: 130, pack: 6, raid: 3, raidAt: 1800, waveMax: 9, waveLate: 16, soft: { until: 1140, army: 10, visits: [[480, 3, 3], [620, 3, 4], [760, 4, 5], [900, 4, 6], [1020, 5, 6]] } },
    hard: { firstAttack: 270, wave: 8, waveGrow: 3, waveMax: 26, rest: 45, raid: 5, raidAt: 330, waveLate: 42 },
  },
  builder: {
    easy: { firstAttack: 1200, wave: 5, waveGrow: 1, walls: 900, masons: 1, towers: 4, towerAt: 380, wallMost: 45 },
    standard: { likes: { thrower: 3, cannon: 3 }, kin: 2, age2: 480, age3: 1320, walls: 720, masons: 3, wallMost: 70, towers: 5, towerAt: 560, raid: 0, pack: 10, rest: 270, waveMax: 18, waveLate: 34, soft: { until: 1200, army: 14, visits: [[900, 7, 9]] } },
    hard: { firstAttack: 760, wave: 32, waveMax: 46, walls: 400, masons: 5, towers: 9, towerAt: 260, raid: 0, waveLate: 75 },
  },
  horse: {
    all: { first: 'stable', likes: { horseman: 3.4, rajput: 3, savar: 3, chariot: 1.8, spearman: 0.5, swordsman: 0.6, guardsman: 0.6, elephant: 0.4, warelephant: 0.4, archer: 0.8 } },
    easy: { raid: 2, raidAt: 1800, wave: 3, waveMax: 6, waveLate: 8 }, standard: { kin: 8, age2: 420, age3: 1260, raid: 4, raidAt: 1200, pack: 9, soft: { until: 1140, army: 12, visits: [[690, 5, 7], [960, 7, 9]] } }, hard: { raid: 6, raidAt: 390 },
  },
  elephant: {
    all: { first: 'elephantpen', likes: { elephant: 5, warelephant: 5, horseman: 0.4, chariot: 0.4, spearman: 0.8 }, raid: 0 },
    easy: { firstAttack: 1020 }, standard: { kin: 3, herd: 4, age2: 420, age3: 700, pack: 6, soft: { until: 1200, army: 10, visits: [[720, 4, 5], [1080, 5, 8]] } }, hard: { firstAttack: 560, wave: 16 },
  },
};
// shy (Easy): against a player with fewer soldiers than this its next march is no larger than the last.
// Medium must be won by somebody who gives one order in three seconds. So in Single Player a wave goes home again when it has done its work (mercy, as on Easy) for the first
// half hour, and it wants an end only after an hour. tire: from then on, against a player with 10 to 69 people, it raises nobody in the place of its dead, mends nothing and builds only
// what it needs, on Easy too: or a slow player would run against its towers for ever (js/ai.js tired). If the match is still open after the hour it grows again and comes with all it has. follow: from that second on it is no larger than this part of the player's people (the whole of it once the player
// has 140), but always `least`; pace: seconds between two soldiers against a player of up to 40 people, fewer against a larger one: it grows as the player does, up to the limit. Whoever does nothing is still beaten.
// Hard: it grows with the player too (follow), a little behind him: somebody good beats it, somebody ordinary now and then. finish: from then on a player with fewer soldiers than that is spared no longer.
// guard (Medium): what the rival's TOWN has more, for each of the player's people above `over`: people, hands (villagers), men (soldiers), stay (of these never march), towers. So a slow player meets the calm town of before, and a quick one
// cannot walk into an empty one. Whoever has a guard also goes up an age as soon as the player has, saves for an age or a yard only when enough men stand at home, and gathers at the hall when attacked (js/ai.js rally).
// wane (Medium): from that second on, and wholly so many seconds later, those of the player's people above `above` count no longer when it measures its own kingdom by his. Newcomer and ordinary player have fewer and never notice.
// strong: against a player of so many people it builds up its fallen hall again until `tire`; against a smaller one it gives up. Measured in docs/writing/BALANCE-part8.md.
// steady (Medium): from that second on it has so many people by its own clock (least, and each more in every minute), but never more than over + part * the player's, or small: [so many, and so many more in every minute from the 29th on]; half of them soldiers.
// worn, bled: after the 38th minute, with so many of its buildings fallen or so many men lost against it, a player below 80 people has worn it down: it then wants men to few soldiers, each raised slow times as slowly, and marches calm times as seldom; thin: its people then.
// It never stops raising them, and is beaten by what it loses. beaten: with so many buildings gone and hardly a soldier left it asks for peace. goes: this part of the men at home marches together.
// Before, it raised nobody at all from the 38th minute on against a kingdom of fewer than 80, and after 50 minutes stood there with thirty men and ten thousand food (docs/threads/loi-game.md).
const CALM = { easy: { tire: 1800, shy: 8 }, standard: { follow: { from: 600, part: 0.93, least: 35, pace: 14 }, guard: { over: 50, strong: 75, people: 0.9, hands: 0.55, men: 0.4, stay: 0.5, towers: 0.05 }, wane: { from: 2100, takes: 600, above: 80 }, wonder: 4200, mercy: 1600, late: 1800, tire: 2280, last: 3600, steady: { from: 1110, least: 48, each: 0.5, over: -60, part: 2, small: [36, 0.6], worn: 4, bled: 120, beaten: 35, thin: 44, men: 16, few: 8, slow: 3.2, calm: 5, goes: 0.33 }, walls: 1080, masons: 2, towers: 1, think: 1.6, rest: 135, waveMax: 20, waveLate: 32, finish: { from: 1200, men: 9 }, spare: 6, age2: 600, age3: 1320, age4: 2400, gains: 900, gainRest: 170, villagers: 18, pack: 12 }, hard: { follow: { from: 480, part: 0.8, least: 44, pace: 10 } } };
// How large its kingdom becomes where the people limit was chosen (rules.limit): the part of the limit it fills in the end, villagers beyond its usual number, soldiers it keeps beyond a wave.
// On Medium it grows on for half an hour: from half of the limit, a hundredth part more in every minute.
const FILL = { easy: [0.34, 0, 4, 0, 0.34], standard: [0.32, 0.03, 8, 0.012, 0.88], hard: [0.96, 0.10, 99, 0, 0.96] };

// The settings of js/ai.js for one kingdom. cfg: those of the level.
export function manner(cfg, level, way, limit) {
  const how = HOW[way] || {}, c = { ...cfg, ...(limit && CALM[level]), ...how.all, ...how[level] };
  if (!limit) return c;
  const [part, hands, more, each, top] = FILL[level] || FILL.standard, big = limit / 200;
  c.people = Math.round(limit * part); c.grow = [limit * each, Math.round(limit * top)]; c.moreHands = Math.min(Math.round(c.people * 0.48), Math.round(c.moreHands * (0.6 + 0.4 * big) + limit * hands)); c.villagers = Math.min(c.villagers, c.moreHands);
  c.waveLate = Math.round(c.waveLate * (0.55 + 0.45 * big)); c.more = Math.round(more * big);
  return c;
}
