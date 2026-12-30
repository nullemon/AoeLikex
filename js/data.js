// Game data: every number that defines units, buildings and resources lives here.
// Four ages: Gram (village), Nagar (city), Kila (fort) and Shahi (royal).

import { IMPROVEMENTS } from './improve.js';
import { EYES, SIDES } from './eyes.js';

export const TILE_W = 64;
export const TILE_H = 32;
export const MAP_SIZE = 72; // of the battles; an open match can be on wider land
export const LANDS = [161, 188, 219]; // small, medium, large: 26,000, 35,000 and 48,000 tiles, as the battles have them (100, 128 and 152 until 26 December, 72 before; saved games of those sizes still open)
export const POP_CAP = 250; // the most people one side can ever have in an open match
// How many people a kingdom can hold in each age of an open match, and with the Great Capital (js/improve.js). Houses and the Royal Hall give the room.
// A battle says `most` if it wants another number than 60.
export const POP_AGE = { 1: 100, 2: 125, 3: 150, 4: 200 };

export const RES = ['food', 'wood', 'stone', 'iron'];
export const RES_LABEL = { food: 'Food', wood: 'Wood', stone: 'Stone', iron: 'Gold' }; // the fourth is gold for the player; its key in code and in saved games stays `iron`
export const resWord = (k) => (RES_LABEL[k] || k).toLowerCase();

// The ages, and what it takes to reach each. An advance stands in the Royal Hall's queue like a unit, under the key 'age2'.
export const AGES = {
  1: { name: 'Gram Age', roman: 'I' },
  2: { name: 'Nagar Age', roman: 'II', cost: { food: 400, wood: 300, stone: 100, iron: 100 }, time: 60, sturdier: 1.25,
    desc: 'The age of cities. Brick and stone make all buildings a quarter stronger. New: Market, Vidyapitha, Siege Yard, towers and walls, Swordsman, Horseman.', then: 'The age of cities. Brick and stone make all buildings a quarter stronger. New: Royal Guard, Elephant Archers.',
    news: 'The town is built anew in brick, tile and stone.' },
  3: { name: 'Kila Age', roman: 'III', cost: { food: 700, wood: 350, stone: 250, iron: 150 }, time: 75, sturdier: 1.55,
    desc: 'The age of forts. Granite makes all buildings stronger again. New: Elephant Yard, Fort, War Elephant, Royal Guard, Rajput Horseman, Chola Spearman.',
    news: 'Stonecutters raise the town again in carved granite.' },
  4: { name: 'Shahi Age', roman: 'IV', cost: { food: 1000, wood: 400, stone: 450, iron: 300 }, time: 90, sturdier: 1.9,
    desc: 'The royal age. Buildings are stronger still. New: Elephant Archers, Matchlock Man, Armoured Savar, Bronze Cannon.',
    news: 'Domes and kiosks of red sandstone and marble rise over the town.' },
};
export const AGE_MAX = 4;
// whatever can stand in a building's queue: a unit, an improvement (js/improve.js), or the next age
export const queued = (type) => UNITS[type] || IMPROVEMENTS[type] || { ...AGES[type.slice(3)], pop: 0 };

// The two realms of an open match on no named land, by the age it begins in: where and when, what is told, you, your neighbour. Each pair really stood
// against each other (docs/places/regions.md, "The land without a name"). On a named land js/regions.js has the names.
export const REALMS = {
  1: ['Ganges plain, 600 BCE', 'Sixteen kingdoms want this plain.', 'Magadha', 'Kosala'],
  2: ['The road to Kalinga, 261 BCE', 'A young emperor wants the rich coast in the east.', 'Maurya', 'Kalinga'],
  3: ['The rivers of the south, 1007 CE', 'Forts of carved stone guard every crossing.', 'Chola', 'Chalukya'],
  4: ['The hills of Rajasthan, about 1600', 'Red domes rise, and matchlocks speak.', 'Mewar', 'Amber'],
};
export const realmTale = (age, more = () => '') => { const [head, text, you, foe] = REALMS[age] || REALMS[1]; return [head, `${text} You play <b>${you}</b>. Across the river, <b>${foe}</b> is arming.${more(you)}`]; };

export const PLAYERS = [
  { id: 0, cloth: 0, name: REALMS[1][2], color: '#c8372d', dark: '#7d1f18', light: '#f0a49c' },
  { id: 1, cloth: 1, name: REALMS[1][3], color: '#2f6fb5', dark: '#1b4272', light: '#a5c8ee' },
  { id: 2, cloth: 2, name: '', color: '#e8b21c' }, { id: 3, cloth: 3, name: '', color: '#3f9a3c' }, // only in Single Player against several
];

// the cloth a side can wear
export const COLOURS = [
  { name: 'Vermilion', color: '#c8372d' }, { name: 'Indigo', color: '#2f6fb5' }, { name: 'Turmeric', color: '#e8b21c' }, { name: 'Leaf', color: '#3f9a3c' },
  { name: 'Jasmine', color: '#ece6d8' }, { name: 'Plum', color: '#8a3f9c' }, { name: 'Peacock', color: '#17a3a0' }, { name: 'Marigold', color: '#ee7a1c' },
];
// mine: number of the player's colour. The other side wears indigo, or vermilion against indigo and peacock; further sides whatever is not easily taken for one of these.
const ALIKE = [[0, 7], [1, 6], [2, 7]];
export const clothsOf = (mine) => { if (EYES.on && SIDES[mine]) return [mine, ...SIDES[mine]]; const out = [mine]; for (const c of [1, 0, 2, 3, 5, 4, 6, 7]) if (out.length < 4 && !out.includes(c) && !ALIKE.some((p) => p.includes(c) && p.some((q) => q !== c && out.includes(q)))) out.push(c); return out; };
export function wear(...asked) { // the colours of the sides; those not given follow from the first
  const all = asked.filter((c, n) => COLOURS[c] && asked.indexOf(c) === n); for (const c of [...clothsOf(asked[0]), 4, 5, 6, 7]) if (all.length < 4 && !all.includes(c)) all.push(c);
  all.forEach((c, n) => { PLAYERS[n].cloth = c; PLAYERS[n].color = COLOURS[c].color; });
}

// classes: inf, archer, cav, chariot, elephant, gun, villager, building
export const UNITS = {
  villager: {
    name: 'Villager', hp: 30, atk: 3, range: 0.5, cooldown: 1.5, speed: 2.3, los: 5, pop: 1,
    cls: 'villager', cost: { food: 50 }, time: 12, radius: 0.28, /* room it keeps from others */ space: 0.34,
    brief: 'Gathers goods, builds and repairs.',
    desc: 'Gathers food, wood, stone and gold. Builds and repairs.',
  },
  spearman: {
    name: 'Spearman', hp: 55, atk: 5, range: 0.6, cooldown: 1.6, speed: 2.3, los: 5, pop: 1,
    cls: 'inf', cost: { food: 40, wood: 20 }, time: 13, radius: 0.28, space: 0.42,
    bonus: { cav: 2.5, chariot: 2.5, elephant: 2.2 },
    brief: 'Stops horses and elephants. Fears swords.',
    desc: 'Foot soldier with a spear. Cheap. Strong against horses, chariots and elephants, weak against swords and arrows.',
  },
  robber: { // only in First Steps (js/missions/firststeps.js): runs away before he is badly hurt
    name: 'Robber', hp: 40, atk: 1, range: 0.6, cooldown: 1.8, speed: 2.6, los: 5, pop: 1, flees: 0.4,
    cls: 'inf', cost: { food: 40 }, time: 13, radius: 0.28, space: 0.42,
    brief: 'Runs away when beaten.',
    desc: 'One of a few robbers who sit in an old camp. Runs away when beaten.',
  },
  swordsman: {
    name: 'Swordsman', age: 2, was: 1, hp: 70, atk: 9, armor: 1, range: 0.5, cooldown: 1.5, speed: 2.3, los: 5, pop: 1,
    cls: 'inf', cost: { food: 50, iron: 25 }, time: 15, radius: 0.28, space: 0.42,
    bonus: { building: 1.5 },
    desc: 'Iron broadsword. Strong in close combat.',
  },
  archer: {
    name: 'Archer', hp: 35, atk: 6, range: 6, cooldown: 2.0, speed: 2.3, los: 7, pop: 1,
    cls: 'archer', cost: { food: 30, wood: 40 }, time: 15, radius: 0.28, space: 0.42, projectile: 'arrow',
    bonus: { inf: 1.3 },
    brief: 'Good against men on foot, weak close by.',
    desc: 'Shoots far with a bamboo bow as tall as he is. Weak when the enemy is close.',
  },
  // openly: only in open matches. Its way and its gold: js/trade.js. Nobody ever strikes it: the oxen are never hurt.
  caravan: {
    name: 'Caravan', age: 2, openly: true, art: 'supplycart', sight: 'cart', unarmed: true, caravan: true, hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 1.7, los: 5, pop: 1,
    cls: 'villager', cost: { wood: 120, iron: 40 }, time: 25, radius: 0.60, space: 1.1,
    brief: 'Goes to far markets and rest houses, brings gold.',
    desc: 'Goes by itself to a rest house or a far market and brings gold home. The longer the way, the more gold. Enemies take its goods, but the oxen run off unhurt.',
  },
  // openly: only in open matches. A beam under a roof, pushed by men, no animal draws it. walls: it strikes only buildings. sheds: so much of an arrow, javelin or bullet gets through the roof; hewn: so much harder men on foot strike it.
  ram: {
    name: 'Wall Breaker', age: 2, openly: true, front: true, walls: true, sheds: 0.12, hewn: 1.5, hp: 260, atk: 25, armor: 2, range: 0.7, cooldown: 2.4, speed: 1.3, los: 6, pop: 3,
    cls: 'gun', cost: { food: 40, wood: 150 }, time: 32, radius: 0.62, space: 1.15, sound: 'ram', bonus: { building: 3 },
    brief: 'Breaks gates and houses. Arrows glance off its roof.',
    desc: 'A heavy beam under a roof, pushed by men. Breaks gates, walls and houses. Arrows hardly hurt it, but men on foot hew it to pieces. Send guards along.',
  },
  // openly: only in open matches. heals: so much health he gives back in a second (js/healing.js). A physician, no man of religion, and he wins nobody over.
  vaidya: {
    name: 'Vaidya', age: 3, openly: true, heals: 2.4, hp: 45, atk: 0, range: 0.5, cooldown: 1.5, speed: 2.3, los: 7, pop: 1,
    cls: 'inf', cost: { food: 80, iron: 30 }, time: 22, radius: 0.28, space: 0.42,
    brief: 'Heals the wounded. Has no weapon.',
    desc: 'A physician with a bag of herbs. He walks with the army and heals wounded men and animals. He has no weapon. Keep him behind the others.',
  },
  // openly: only in open matches; frail below 1: his cane shield takes part of every shot. History: docs/buildings/javelin.md
  javelin: {
    name: 'Javelin Thrower', openly: true, hp: 40, atk: 4, range: 4.5, cooldown: 1.8, speed: 2.5, los: 6, pop: 1, frail: 0.65,
    cls: 'archer', cost: { food: 35, wood: 25 }, time: 13, radius: 0.28, space: 0.42, projectile: 'javelin',
    bonus: { archer: 2.7 },
    brief: 'Cheap. Beats archers, weak against all others.',
    desc: 'A lightly armed man with a bundle of javelins and a cane shield. Costs little. Strong against archers and gunmen on foot, weak against everybody else.',
  },
  horseman: {
    name: 'Horseman', age: 2, was: 1, hp: 75, atk: 8, range: 0.6, cooldown: 1.5, speed: 3.7, los: 6, pop: 1,
    cls: 'cav', cost: { food: 70, iron: 30 }, time: 18, radius: 0.36, space: 0.60,
    bonus: { archer: 2, villager: 1.5 }, open: { gun: 1.5 }, // open: only in open matches
    brief: 'Fast raider. Strong against archers.',
    desc: 'Fast raider. Strong against archers and the crews of siege engines.',
  },
  scout: {
    name: 'Scout', hp: 60, atk: 4, range: 0.6, cooldown: 1.6, speed: 4.3, los: 11, pop: 1, scouts: true,
    cls: 'cav', cost: { food: 60 }, time: 14, radius: 0.36, space: 0.60, bonus: { villager: 1.2 },
    brief: 'Sees far and rides fast. No fighter.',
    desc: 'Sees farther than anybody and rides fast, but he is no fighter. He can explore the land by himself.',
  },
  chariot: {
    name: 'War Chariot', hp: 95, atk: 8, range: 4.5, cooldown: 1.8, speed: 3.4, los: 7, pop: 2,
    cls: 'chariot', until: 2, /* its last age: chariots had left the battlefield before the forts */ cost: { food: 60, wood: 70, iron: 30 }, time: 24, radius: 0.46, space: 0.95, projectile: 'arrow',
    brief: 'Fast, and shoots from far. Keep it from spears.',
    desc: 'An archer in a chariot with two horses. Fast, and shoots from far away. No longer made from the Kila Age on.',
  },
  elephant: {
    name: 'War Elephant', age: 3, was: 1, hp: 330, atk: 20, armor: 2, range: 0.8, cooldown: 2.2, speed: 1.7, los: 5, pop: 3,
    cls: 'elephant', cost: { food: 180, iron: 80 }, time: 34, radius: 0.62, space: 1.05, splash: 1.0,
    bonus: { building: 2.5 },
    brief: 'Breaks walls and crowds. Keep spears away.',
    desc: 'Breaks walls and tramples foot soldiers. Slow and costs a lot.',
  },
  // ---- Age 2
  guardsman: {
    name: 'Royal Guard', art: 'swordsman', age: 3, was: 2, hp: 115, atk: 11, armor: 2, range: 0.5, cooldown: 1.5, speed: 2.1, los: 5, pop: 1,
    cls: 'inf', cost: { food: 65, iron: 40 }, time: 19, radius: 0.28, space: 0.44, bonus: { building: 1.5 },
    brief: 'Strong, well armoured. Good against buildings.',
    desc: 'The empire’s best foot soldier, with armour, a broad sword and a shield nearly as tall as he is.',
  },
  warelephant: {
    name: 'Elephant Archers', art: 'elephant', age: 4, was: 2, hp: 390, atk: 13, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.7, los: 8, pop: 3,
    cls: 'elephant', cost: { food: 180, wood: 60, iron: 90 }, time: 36, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Good against men on foot. Keep spears away.',
    desc: 'Archers shoot from its back. Hard to stop. Keep foot soldiers in front of it.',
  },
  // ---- Age 3
  rajput: {
    name: 'Rajput Horseman', art: 'horseman', age: 3, hp: 135, atk: 13, armor: 2, range: 0.6, cooldown: 1.5, speed: 3.5, los: 6, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 60 }, time: 23, radius: 0.36, space: 0.60, bonus: { archer: 1.8, villager: 1.5 }, open: { gun: 1.5 },
    brief: 'Rides down archers. Avoid spears.',
    desc: 'Heavy rider with a straight sword. Beats archers, swordsmen and the crews of siege engines. Keep him away from spears.',
  },
  cholaguard: {
    name: 'Chola Spearman', art: 'guardsman', age: 3, hp: 125, atk: 9, armor: 2, range: 0.7, cooldown: 1.5, speed: 2.3, los: 5, pop: 1,
    cls: 'inf', cost: { food: 70, wood: 20, iron: 30 }, time: 19, radius: 0.28, space: 0.44, bonus: { cav: 2.2, chariot: 2.2, elephant: 2 },
    brief: 'The best answer to horses and elephants.',
    desc: 'A soldier of the Chola king’s own regiments. The best answer to horses and elephants.',
  },
  // ---- Age 4. projectile 'ball': flies flat and fast; sound: of the shot
  matchlockman: {
    name: 'Matchlock Man', art: 'archer', age: 4, hp: 50, atk: 17, armor: 0, range: 6.5, cooldown: 3.4, speed: 2.0, los: 8, pop: 1,
    cls: 'archer', cost: { food: 50, iron: 45 }, time: 20, radius: 0.28, space: 0.46, projectile: 'ball', sound: 'matchlock', bonus: { inf: 1.25 },
    brief: 'Shoots far and hard, but loads very slowly.',
    desc: 'Banduqchi: a soldier with a long gun, lit by a glowing cord. Hits very hard, loads very slowly.',
  },
  savar: {
    name: 'Armoured Savar', art: 'horseman', age: 4, hp: 170, atk: 15, armor: 4, range: 0.7, cooldown: 1.5, speed: 3.3, los: 6, pop: 1,
    cls: 'cav', cost: { food: 100, iron: 85 }, time: 26, radius: 0.36, space: 0.62, bonus: { archer: 1.6, gun: 2, villager: 1.5 },
    brief: 'Strong against guns and archers.',
    desc: 'Savar, a rider: he and his horse wear armour. Arrows hardly hurt him, and he is good against guns.',
  },
  cannon: {
    name: 'Bronze Cannon', art: 'chariot', age: 4, hp: 150, atk: 42, armor: 1, range: 8.5, near: 3, cooldown: 6, speed: 1.1, los: 9, pop: 3,
    cls: 'gun', cost: { food: 60, wood: 120, iron: 170 }, time: 42, radius: 0.60, space: 1.25, projectile: 'ball', sound: 'cannon', splash: 1.1, bonus: { building: 6, elephant: 1.6 },
    brief: 'Breaks walls from afar. Helpless at close range.',
    desc: 'Breaks walls and groups of soldiers from far away. Oxen pull it. Helpless when the enemy is close.',
  },
  // ---- found only in battles of the campaign. art: whose pictures to use; hero: carries a pennant, one of a kind
  phalangite: {
    name: 'Pikeman of the Phalanx', hp: 75, atk: 6, armor: 1, range: 1.2, cooldown: 1.7, speed: 1.9, los: 5, pop: 1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: { cav: 2.2, chariot: 2.2, elephant: 1.9 },
    brief: 'Strong against horses, weak against arrows.',
    desc: 'Macedonian foot soldier with a very long pike. Strong from the front, slow, and weak against arrows.',
  },
  companion: {
    name: 'Companion Horseman', hp: 105, atk: 10, armor: 1, range: 0.6, cooldown: 1.5, speed: 3.7, los: 6, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8, villager: 1.5 },
    brief: 'Rides for King Alexander. Meet him with spears.',
    desc: 'King Alexander’s best riders. Meet them with spears and elephants.',
  },
  alexander: {
    name: 'King Alexander', hp: 420, atk: 17, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.6, los: 7, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    desc: 'King of Macedon, on his black horse Bucephalas.',
  },
  porus: {
    name: 'King Porus', art: 'elephant', hp: 720, atk: 24, armor: 3, range: 0.8, cooldown: 2.1, speed: 1.8, los: 7, pop: 3, hero: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, splash: 1.0, bonus: { building: 2.5 },
    brief: 'The king. Wounded, he gets well at home.',
    desc: 'King of the Pauravas, on his elephant. Badly wounded, he gets well at home while the Royal Hall stands. His wounds heal slowly when he is out of the fight.',
  },
  prince: {
    name: 'Son of King Porus', short: 'King’s Son', art: 'chariot', hp: 210, atk: 11, armor: 1, range: 4.8, cooldown: 1.7, speed: 3.4, los: 8, pop: 2, hero: true,
    cls: 'chariot', cost: {}, time: 1, radius: 0.46, space: 0.95, projectile: 'arrow',
    brief: 'Son of King Porus. He leads the chariots.',
    desc: 'Leads the chariots that watch the upper ford. His name is not recorded.',
  },
  ashoka: {
    name: 'Samrat Ashoka', art: 'horseman', hp: 480, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The emperor. Wounded, he gets well at home.',
    desc: 'The Samrat, in the eighth year of his reign. Badly wounded, he gets well at home while the Royal Hall stands. Wounds heal slowly away from the fight.',
  },
  kalingaking: {
    name: 'King of Kalinga', art: 'warelephant', hp: 760, atk: 16, armor: 3, range: 5.5, cooldown: 1.4, speed: 1.7, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'He defends his own city. His name is not known.',
    desc: 'He defends his own city. No source has kept his name.',
  },
  ghuridarcher: {
    name: 'Ghurid Horse Archer', art: 'horseman', hp: 80, atk: 8, range: 5, cooldown: 1.7, speed: 3.8, los: 8, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'Shoots and rides off. Answer with archers.',
    desc: 'Shoots from the saddle and rides off before you reach him. Corner him, or answer with your own archers.',
  },
  ghuridlancer: {
    name: 'Ghurid Lancer', art: 'companion', hp: 135, atk: 13, armor: 2, range: 0.7, cooldown: 1.5, speed: 3.5, los: 6, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8 },
    brief: 'Armoured rider of Ghor. Use spears.',
    desc: 'Armoured horseman from the hills of Ghor. Meet him with spears.',
  },
  muizz: {
    name: 'Sultan Muhammad of Ghor', short: 'Sultan Muhammad', art: 'ghuridlancer', hp: 820, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Ruler at Ghazni. If he is hurt, his army breaks.',
    desc: 'Ruler of the Ghurids at Ghazni. When he is wounded, his army will break.',
  },
  prithviraj: {
    name: 'Prithviraj Chauhan', art: 'ashoka', hp: 620, atk: 17, armor: 2, range: 5.5, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, projectile: 'arrow', bonus: { archer: 1.4 },
    brief: 'The Chauhan king. Keep him out of danger.',
    desc: 'King of the Chauhans, with his bow. Badly wounded, he gets well at home while the Royal Hall stands. When he rests, his wounds heal slowly.',
  },
  govindrai: {
    name: 'Govind Rai of Delhi', short: 'Govind Rai', art: 'elephant', hp: 680, atk: 22, armor: 3, range: 0.8, cooldown: 2.0, speed: 1.9, los: 7, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, splash: 1.0, bonus: { building: 2.5 },
    brief: 'He leads your front line from his elephant.',
    desc: 'Leads the front line of your army from the back of his elephant.',
  },
  kadambavasa: {
    name: 'Minister Kadambavasa', art: 'cholaguard', hp: 420, atk: 15, armor: 3, range: 0.7, cooldown: 1.4, speed: 2.4, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.8, elephant: 1.6 },
    brief: 'First minister. Good against horses.',
    desc: 'First minister of Prithviraj Chauhan. He led the armies while the king was a boy, and the foot soldiers trust him.',
  },
  skanda: {
    name: 'General Skanda', art: 'rajput', hp: 440, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads your horsemen. Good against archers.',
    desc: 'General of the horsemen. His family served the king’s father before him.',
  },
  bhuvanaika: {
    name: 'Bhuvanaikamalla', art: 'warelephant', hp: 700, atk: 15, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.8, los: 8, pop: 3, hero: true, flees: 0.02,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3, building: 1.5 },
    brief: 'The king’s great-uncle, a master of elephants.',
    desc: 'Uncle of the king’s mother, famous for his skill with elephants. He has seen many young kings.',
  },
  nagarjuna: {
    name: 'Nagarjuna Chauhan', art: 'rajput', hp: 500, atk: 15, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.7, los: 7, pop: 1, hero: true, flees: 0.4,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The king’s cousin. He wants the throne.',
    desc: 'A cousin of Prithviraj Chauhan. His father was king too, and he thinks that the throne is his.',
  },
  devabhata: {
    name: 'Devabhata', art: 'guardsman', hp: 720, atk: 17, armor: 4, range: 0.6, cooldown: 1.4, speed: 2.3, los: 7, pop: 1, hero: true, flees: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'He stays when others ride away.',
    desc: 'He stays when others ride away. No source says more of him than that.',
  },
  alha: {
    name: 'Alha of Mahoba', art: 'elephant', hp: 780, atk: 21, armor: 3, range: 0.8, cooldown: 2.0, speed: 1.9, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, splash: 1.0,
    brief: 'The calm brother in the ballad of Bundelkhand.',
    desc: 'Hero of the ballad of Bundelkhand, the calm one of two brothers. He holds what he is told to hold.',
  },
  udal: {
    name: 'Udal of Mahoba', art: 'rajput', hp: 560, atk: 17, armor: 2, range: 0.7, cooldown: 1.3, speed: 3.8, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The younger brother, always first to ride out.',
    desc: 'The younger brother in the ballad, always the first to ride out.',
  },
  // ---- Samudragupta (js/missions/samudragupta.js). Everybody wears the clothes of others.
  samudragupta: {
    name: 'Samrat Samudragupta', art: 'horseman', hp: 680, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'His father chose him as king. Keep him out of danger.',
    desc: 'His father chose him as king. Badly wounded, he gets well at home while the Royal Hall stands. When he rests, his wounds heal slowly.',
  },
  chandragupta: {
    name: 'Chandragupta Maurya', art: 'rajput', hp: 700, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The pupil of Chanakya. Keep him out of danger.',
    desc: 'Nobody can say for certain where he came from. Badly wounded, he gets well at home while the Royal Hall stands. When he rests, his wounds heal slowly.',
  },
  chanakya: { // nobody strikes at him: he is surrounded
    name: 'Chanakya', art: 'villager', unarmed: true, hp: 300, range: 0.5, cooldown: 9, speed: 1.35, los: 6, pop: 0, hero: true,
    cls: 'villager', cost: {}, time: 1, radius: 0.26, space: 0.42,
    brief: 'Teacher of Samrat Chandragupta Maurya. Never leave him behind.',
    desc: 'Teacher of Samrat Chandragupta Maurya, also called Kautilya. A great book on the art of ruling bears his name. He carries no weapon.',
  },
  bhaddasala: {
    name: 'General Bhaddasala', art: 'chariot', hp: 900, atk: 13, armor: 3, range: 4.5, cooldown: 1.9, speed: 3.1, los: 9, pop: 2, hero: true, flees: 0.2,
    cls: 'chariot', cost: {}, time: 1, radius: 0.62, space: 1.5, bonus: { inf: 1.3 },
    brief: 'The general of the Nandas.',
    desc: 'General of the Nandas. One old book names him and nothing more. He serves his king to the end.',
  },
  chandraguptaking: {
    name: 'Samrat Chandragupta Maurya', short: 'Samrat Chandragupta', art: 'elephant', hp: 950, atk: 20, armor: 4, range: 0.8, cooldown: 2, speed: 1.9, los: 9, pop: 3, hero: true, flees: 0.02,
    cls: 'elephant', cost: {}, time: 1, radius: 0.72, space: 1.9, bonus: {},
    brief: 'Samrat of the Mauryas. Only he can make peace.',
    desc: 'Now lord of nearly the whole north. Only he can make peace. When he rests, his wounds heal slowly.',
  },
  seleucus: {
    name: 'King Seleucus', art: 'companion', hp: 600, atk: 14, armor: 4, range: 0.7, cooldown: 1.5, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.4,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'Once a general of King Alexander, now a king.',
    desc: 'Once a general of King Alexander, now a king. He fights hard, and he knows when to stop.',
  },
  ferryman: { // looks over the river for you; nobody strikes at him
    name: 'Ferryman', art: 'villager', unarmed: true, hp: 60, range: 0.5, cooldown: 9, speed: 2.2, los: 21, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.26, space: 0.42,
    brief: 'He watches the other bank for you.',
    desc: 'He has taken people over the Indus all his life. He watches the other bank for you.',
  },
  // Emperor Krishnadevaraya (js/missions/krishnadevaraya.js)
  krishnadevaraya: {
    name: 'Emperor Krishnadevaraya', art: 'rajput', hp: 760, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The new ruler of Vijayanagara. Keep him out of danger.',
    desc: 'The new ruler of Vijayanagara. Badly wounded, he gets well at home while the Royal Hall stands. When he rests, his wounds heal slowly.',
  },
  timmarasu: { // nobody strikes at him
    name: 'Minister Timmarasu', art: 'villager', unarmed: true, hp: 300, range: 0.5, cooldown: 9, speed: 1.4, los: 6, pop: 0, hero: true,
    cls: 'villager', cost: {}, time: 1, radius: 0.26, space: 0.42,
    brief: 'The old minister. He looks before he speaks.',
    desc: 'The emperor’s old minister, who served two kings before him. He carries a purse and no weapon.',
  },
  mahmudbahmani: {
    name: 'Sultan Mahmud Shah Bahmani', short: 'Sultan Mahmud', art: 'savar', hp: 800, atk: 9, armor: 3, range: 0.7, cooldown: 1.6, speed: 3, los: 9, pop: 1, hero: true, flees: 0.02, // at the very last he is beyond help, and the battle is lost
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'The Sultan. He must not be killed.',
    desc: 'The Sultan rules in name, and his lords do as they like. Today he wants to show them that he is still there.',
  },
  stonecutter: { // he works by himself at the rock beside him: js/missions/krishnadevaraya_sieges.js. A hurt one is led away
    name: 'Stonecutter', art: 'villager', unarmed: true, hp: 60, range: 0.5, cooldown: 9, speed: 2.2, los: 6, pop: 1, flees: 0.1,
    cls: 'villager', cost: {}, time: 1, radius: 0.26, space: 0.42,
    brief: 'He breaks the rock that stands beside him.',
    desc: 'Lead him to a rock, and he breaks it with a long hammer. He carries no shield, so somebody must stand beside him.',
  },
  rautaraya: {
    name: 'Tirumala Rautaraya', art: 'swordsman', hp: 520, atk: 17, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.3, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    brief: 'He holds the fort for the king of Odisha.',
    desc: 'Uncle of the king of Odisha. He holds the fort, and he shares his rice with the last of his men.',
  },
  krishnadevarayafoot: { // the Emperor on foot, where no horse can go quietly: js/missions/krishnadevaraya_sieges.js
    name: 'Emperor Krishnadevaraya', art: 'swordsman', hp: 640, atk: 17, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.3, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    brief: 'The ruler of Vijayanagara, on foot. Keep him out of danger.',
    desc: 'The ruler of Vijayanagara, on foot among his men. Badly wounded, he gets well at home while the Royal Hall stands. When he rests, his wounds heal slowly.',
  },
  paychest: { // two porters carry it on a pole; no animal draws it. Nobody strikes at it or at them: it is led away, or brought in
    name: 'Pay chest', art: 'villager', unarmed: true, hp: 100, range: 0.5, cooldown: 9, speed: 1.15, los: 4, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.34, space: 0.6,
    brief: 'Gold for the army, carried by porters.',
    desc: 'Gold for the army, from the capital. Porters carry it on a pole. It goes on while soldiers walk beside it. Whoever stands alone with it leads it away.',
  },
  virabhadra: { // nobody strikes at him: he is to be taken alive
    name: 'Prince Virabhadra', art: 'swordsman', hp: 400, atk: 12, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.3, los: 8, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    brief: 'Son of the king of Odisha. Take him alive.',
    desc: 'Son of King Prataparudra of Odisha. His father is fighting on three borders at once, and has given him the best men he had.',
  },
  figueiredo: { // Cristovão de Figueiredo, horse trader from Goa, with his marksmen: hired men on the Emperor's side (Nuniz)
    name: 'Cristovão de Figueiredo', short: 'Figueiredo', art: 'matchlockman', hp: 320, atk: 28, armor: 1, range: 9.5, cooldown: 3.2, speed: 2, los: 11, pop: 1, hero: true, flees: 0.3,
    cls: 'archer', cost: {}, time: 1, radius: 0.28, space: 0.46, projectile: 'ball', sound: 'matchlock', bonus: { inf: 1.25 },
    brief: 'A Portuguese horse trader with a long gun.',
    desc: 'A Portuguese horse trader from Goa. He came to sell horses, and he asked to see the fort. His long gun shoots further than any bow.',
  },
  ismailadil: {
    name: 'Sultan Ismail Adil Shah of Bijapur', short: 'Sultan Ismail Adil Shah', art: 'warelephant', hp: 900, atk: 14, armor: 4, range: 5.5, cooldown: 1.5, speed: 1.8, los: 9, pop: 3, hero: true, flees: 0.5,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'The Sultan of Bijapur, on his elephant.',
    desc: 'The Sultan of Bijapur. He became king as a boy, and a minister locked him up in his own palace; his mother freed him. He leaves the field alive.',
  },
  yusufadil: {
    name: 'Yusuf Adil Khan of Bijapur', short: 'Yusuf Adil Khan', art: 'savar', hp: 680, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 9, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.4 },
    brief: 'The strongest of the lords. He does not run.',
    desc: 'The strongest of the lords. He loves music and good books, and he does not run.',
  },
  achyuta: {
    name: 'King Achyuta', art: 'chariot', hp: 460, atk: 13, armor: 2, range: 4.8, cooldown: 1.6, speed: 2.6, los: 8, pop: 2, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.55, space: 0.95, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'King in Ahichchhatra. He leaves if wounded.',
    desc: 'King in Ahichchhatra, where his coins are found. When he is wounded, he and his men go home.',
  },
  nagasena: {
    name: 'King Nagasena', art: 'horseman', hp: 560, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 2.8, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'King in Padmavati. He leaves if wounded.',
    desc: 'King of the Nagas in Padmavati. When he is wounded, he and his men go home.',
  },
  ganapati: {
    name: 'King Ganapati', art: 'elephant', hp: 700, atk: 20, armor: 3, range: 0.8, cooldown: 2.0, speed: 1.9, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, bonus: { inf: 1.4 },
    brief: 'Naga king. If his elephant turns, all leave.',
    desc: 'King of the Nagas, perhaps in Mathura. When his elephant turns, his men go home with him.',
  },
  forestking: {
    name: 'King of the Forest', art: 'archer', hp: 620, atk: 13, armor: 2, range: 6, cooldown: 1.6, speed: 2.5, los: 8, pop: 1, hero: true, flees: true,
    cls: 'archer', cost: {}, time: 1, radius: 0.28, space: 0.44, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'King of one valley. If wounded, he yields.',
    desc: 'He rules one valley, and nobody has ever told him what to do. When he is wounded, he yields.',
  },
  valleyking: {
    name: 'King of the Long Valley', art: 'warelephant', hp: 1100, atk: 15, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.8, los: 8, pop: 1, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'Oldest forest king. If wounded, he yields.',
    desc: 'The oldest of the forest kings. When he is wounded, he yields.',
  },
  ugrasena: {
    name: 'King Ugrasena', art: 'horseman', hp: 620, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'King in Palakka. When wounded, he gives up.',
    desc: 'King in Palakka, a place that is hard to find today. When he is wounded, he gives himself up.',
  },
  nilaraja: {
    name: 'King Nilaraja', art: 'chariot', hp: 600, atk: 13, armor: 2, range: 4.8, cooldown: 1.6, speed: 2.8, los: 8, pop: 1, hero: true, flees: true,
    cls: 'chariot', cost: {}, time: 1, radius: 0.5, space: 0.95, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'King in Avamukta. When wounded, he gives up.',
    desc: 'King in Avamukta. Nobody knows for certain where it was. When he is wounded, he gives himself up.',
  },
  hastivarman: {
    name: 'King Hastivarman', art: 'elephant', hp: 800, atk: 20, armor: 3, range: 0.8, cooldown: 2, speed: 1.9, los: 8, pop: 1, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, bonus: { inf: 1.4 },
    brief: 'King in Vengi. When wounded, he gives up.',
    desc: 'King in Vengi, of the house of Shalankayana. When he is wounded, he gives himself up.',
  },
  vishnugopa: {
    name: 'Prince Vishnugopa', art: 'warelephant', hp: 1000, atk: 15, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.9, los: 8, pop: 1, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'Prince in Kanchi. When wounded, he gives up.',
    desc: 'A prince in Kanchi, probably of the Pallava house. When he is wounded, he gives himself up.',
  },
  // ---- Pulakeshin the Second (js/missions/pulakeshin.js). Everybody wears the clothes of others.
  puriking: {
    name: 'Lord of Puri', art: 'swordsman', hp: 900, atk: 17, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.3, los: 8, pop: 1, hero: true, flees: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.44,
    brief: 'A Maurya of the Konkan. Wounded, he gives up.',
    desc: 'A Maurya of the Konkan. His name is not written anywhere. When he is wounded, he gives himself up.',
  },
  pulakeshin: {
    name: 'Pulakeshin II', art: 'horseman', hp: 760, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The Chalukya king. Keep him out of danger.',
    desc: 'King of the Chalukyas. Badly wounded, he gets well at home while the Royal Hall stands. Wounds heal slowly away from the fight.',
  },
  harsha: {
    name: 'Samrat Harsha', art: 'warelephant', hp: 760, atk: 15, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.8, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'King of the north. When wounded, he turns back.',
    desc: 'King of the north, a poet and a friend of scholars. When he is wounded, he will turn back.',
  },
  mangalesha: {
    name: 'King Mangalesha', art: 'horseman', hp: 700, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 2.4, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The king’s uncle. He wants the throne for his son.',
    desc: 'Uncle of Pulakeshin II, king of the Chalukyas for many years and a strong one. He wants the throne for his son.',
  },
  paranjothi: {
    name: 'General Paranjothi', art: 'guardsman', hp: 620, atk: 17, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.5, los: 8, pop: 1, hero: true, flees: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'General of the Pallavas. Strong against horses.',
    desc: 'General of the Pallavas. When he is wounded, his men will lead him away, and the army goes with him.',
  },
  // ---- Naiki Devi (js/missions/naiki.js). She has a picture of her own, which cannot fall; the others wear the clothes of others.
  naiki: {
    name: 'Rani Naiki Devi and the child king', short: 'Rani Naiki Devi', hp: 780, atk: 14, armor: 3, range: 5.5, cooldown: 1.5, speed: 2.1, los: 9, pop: 3, hero: true, flees: 0.05, // she and the child are led away, never struck down
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Rani of the Chaulukyas, with her son, the king.',
    desc: 'The Rani, with her son, the king, beside her. Whoever sees him fights better. Badly wounded, she gets well at home while the Royal Hall stands.',
  },
  // Peshwa Bajirao and those who ride with and against him: js/missions/bajirao.js. Stand-ins until they have figures of their own (docs/writing/figures-needed.md).
  bajirao: {
    name: 'Peshwa Bajirao', art: 'horseman', hp: 760, atk: 18, armor: 3, range: 0.7, cooldown: 1.3, speed: 4.2, los: 22, pop: 1, hero: true, flees: 0.05,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6, gun: 2 },
    brief: 'Peshwa of the Marathas. Wounded, he gets well at home.',
    desc: 'First minister of the Marathas. He sleeps in the saddle and eats raw millet from his hand. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  malharrao: {
    name: 'Malhar Rao Holkar', art: 'horseman', hp: 520, atk: 16, armor: 2, range: 0.7, cooldown: 1.4, speed: 4.0, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6, gun: 2 },
    brief: 'Maratha captain. Good against guns.',
    desc: 'Captain of the Marathas. He was born in a family of shepherds, and nobody watches a road better.',
  },
  ranojishinde: {
    name: 'Ranoji Shinde', art: 'horseman', hp: 520, atk: 16, armor: 2, range: 0.7, cooldown: 1.4, speed: 4.0, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6, gun: 2 },
    brief: 'Trusted by the Peshwa. Good against guns.',
    desc: 'Captain of the Marathas. The Peshwa trusts him with the places that must not be lost.',
  },
  chhatrasal: {
    name: 'Maharaja Chhatrasal', art: 'guardsman', hp: 520, atk: 16, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.4, los: 8, pop: 1, hero: true, flees: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'He freed Bundelkhand. Good against horses.',
    desc: 'He began with thirty men and made Bundelkhand free. Almost eighty years old, and still on the wall.',
  },
  bangash: {
    name: 'Nawab Muhammad Khan Bangash', short: 'Nawab Bangash', art: 'ghuridarcher', hp: 760, atk: 18, armor: 4, range: 5.5, cooldown: 1.7, speed: 3.1, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'General of the emperor. A man of his word.',
    desc: 'General of the emperor, an Afghan of about sixty-five. Stubborn, brave, and a man of his word.',
  },
  qaimkhan: {
    name: 'Qaim Khan', art: 'ghuridlancer', hp: 520, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Son of Muhammad Khan Bangash, come to save him.',
    desc: 'Son of Muhammad Khan Bangash. He has collected every rider he could find to save his father.',
  },
  mirhasankhan: {
    name: 'Mir Hasan Khan', art: 'savar', hp: 520, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads young nobles, many of them new to war.',
    desc: 'Officer of the emperor. He leads the young nobles of Delhi, and many of them have never seen a battle.',
  },
  shivsingh: {
    name: 'Raja Shiv Singh', art: 'rajput', hp: 420, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A Rajput officer of the emperor, old in war.',
    desc: 'A Rajput officer of the emperor, grey and experienced. He has warned the young riders.',
  },
  nizam: {
    name: 'Nizam Asaf Jah', art: 'warelephant', hp: 1000, atk: 16, armor: 4, range: 5.5, cooldown: 1.5, speed: 1.8, los: 9, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'With his guns around him nobody can touch him.',
    desc: 'Nizam Asaf Jah of the Deccan, the most careful general of the empire. With his guns around him nobody can touch him.',
  },
  nizamhorse: {
    name: 'Horseman of the Nizam', art: 'savar', hp: 125, atk: 12, armor: 3, range: 0.7, cooldown: 1.5, speed: 3.2, los: 7, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Stronger than a Maratha rider, but slower.',
    desc: 'Heavy horse of the Deccan. Stronger than a Maratha rider, but slower, and always thirsty.',
  },
  countryfolk: { // villagers of the country in a battle that opens with a village (js/missions/village.js): they join when the player's people come near
    name: 'Villager of the Country', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 2.3, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'He joins when a villager or a soldier comes to him.',
    desc: 'A villager of this country. Nobody harms him. When a villager or a soldier comes near, he joins them and works for the army.',
  },
  traveller: { // whoever comes to the village while it is built: js/missions/village_life.js gives him his own name
    name: 'Traveller', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 2.1, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'Nobody harms him.', desc: 'He comes from far away and soon goes on. Nobody harms him.',
  },
  tradecart: {
    name: 'Trader’s Cart', art: 'supplycart', sight: 'cart', unarmed: true, hp: 100, range: 0.5, cooldown: 9, speed: 1.7, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.60, space: 1.1,
    brief: 'Cloth, salt, iron and grain.', desc: 'Cloth, salt, iron and grain. The trader changes goods for goods and then drives on.',
  },
  hunter: { // these three are travellers with figures of their own
    name: 'Hunter', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 2.1, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'Nobody harms him.', desc: 'He knows every path of this country. Nobody harms him.',
  },
  mastersmith: {
    name: 'Old Master Smith', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 2.1, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'Nobody harms him.', desc: 'He has made weapons for forty years. As long as he is here, soldiers are ready sooner.',
  },
  trader: {
    name: 'Trader', art: 'supplycart', unarmed: true, hp: 100, range: 0.5, cooldown: 9, speed: 1.7, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.60, space: 1.1,
    brief: 'Cloth, salt, iron and grain.', desc: 'Cloth, salt, iron and grain. The trader changes goods for goods and then goes on with his bullock.',
  },
  watercarrier: {
    name: 'Water Carrier', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 1.7, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'Nobody harms him. Without guards he turns back.',
    desc: 'Carries water in a leather bag for the whole camp. Nobody harms him; without his guards he turns back.',
  },
  // Rani Durgavati and those who fight with and against her: js/missions/durgavati.js. Stand-ins until they have figures of their own (docs/writing/figures-needed.md).
  durgavati: {
    name: 'Rani Durgavati', art: 'warelephant', hp: 900, atk: 16, armor: 3, range: 5.5, cooldown: 1.4, speed: 2.4, los: 10, pop: 3, hero: true, flees: 0.05, // led away, never struck down
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Rani of Garha. Wounded, she gets well at home.',
    desc: 'The Rani, on the fastest elephant of Garha. Badly wounded, she gets well at home while the Royal Hall stands. When she rests, her wounds heal slowly.',
  },
  bazbahadur: {
    name: 'Sultan Baz Bahadur', art: 'savar', hp: 720, atk: 16, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Sultan of Malwa. If his army loses, he leaves.',
    desc: 'The young Sultan of Malwa, a lover of music. When his army is beaten, he rides away.',
  },
  ledelephant: {
    name: 'War Elephant', art: 'elephant', hp: 360, atk: 20, armor: 2, range: 0.8, cooldown: 2.2, speed: 1.8, los: 6, pop: 3, flees: 0.2,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, splash: 1.0, bonus: { building: 2.5 },
    brief: 'Breaks walls. When badly hurt, it is led away.',
    desc: 'Hard to stop. When it is badly hurt, its driver leads it away from the field.',
  },
  birnarayan: {
    name: 'Prince Bir Narayan', art: 'horseman', hp: 640, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Son of Rani Durgavati. He rides down archers.',
    desc: 'The son of Rani Durgavati, about eighteen years old. When he is wounded, he is brought to safety.',
  },
  khanofkara: {
    name: 'Asaf Khan', art: 'warelephant', hp: 900, atk: 16, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.8, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Governor of Kara. He trusts his cannon most.',
    desc: 'Governor of Kara for Padshah Akbar. He trusts his cannon more than his horsemen.',
  },
  gondarcher: {
    name: 'Gond Archer', art: 'archer', hp: 46, atk: 7, range: 6.5, cooldown: 1.8, speed: 2.7, los: 9, pop: 1,
    cls: 'archer', cost: { food: 40, wood: 25 }, time: 14, radius: 0.28, space: 0.42, projectile: 'arrow', bonus: { inf: 1.3 }, // trained where a battle opens with a village
    brief: 'Knows these hills. Good against men on foot.',
    desc: 'Lives in one of the villages of Garha and knows these hills. He comes when he has seen the Rani.',
  },
  malwarider: {
    name: 'Horseman of Malwa', art: 'ghuridlancer', hp: 118, atk: 12, armor: 2, range: 0.7, cooldown: 1.5, speed: 3.4, los: 7, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Strong on open ground. On the road, use spears.',
    desc: 'Rides for the Sultan of Malwa. Strong on open ground; on the steep road spears stop him.',
  },
  kelhana: {
    name: 'King Kelhana of Nadol', short: 'King Kelhana', art: 'rajput', hp: 420, atk: 16, armor: 3, range: 0.6, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8 },
    brief: 'A Chauhan lord whose town has just been taken.',
    desc: 'A Chauhan lord. The enemy has just taken his town.',
  },
  kirtipala: {
    name: 'Maharaja Kirtipala of Jalor', short: 'Maharaja Kirtipala', art: 'rajput', hp: 420, atk: 16, armor: 3, range: 0.6, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8 },
    brief: 'Younger brother of King Kelhana of Nadol.',
    desc: 'King Kelhana’s younger brother. An inscription praises him for this day.',
  },
  dharavarsha: {
    name: 'King Dharavarsha of Abu', short: 'King Dharavarsha', art: 'archer', hp: 420, atk: 16, armor: 2, range: 6.5, cooldown: 1.5, speed: 2.7, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'archer', cost: {}, time: 1, radius: 0.28, space: 0.44, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Paramara lord of Abu, famous for his bow.',
    desc: 'The Paramara lord of the mountain, famous for his bow.',
  },
  // ---- the campaign of Maharana Pratap (js/missions/pratap.js). The people wear the clothes of others until their own are drawn.
  pratap: {
    name: 'Maharana Pratap', art: 'rajput', hp: 820, atk: 19, armor: 4, range: 0.8, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true, flees: 0.02, // struck down, he is carried off: neither he nor his horse is seen dying
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Maharana of Mewar. Keep him out of danger.',
    desc: 'Maharana of Mewar, lance in hand. Badly wounded, he gets well at home while the Royal Hall stands. Wounds heal slowly away from the fight.',
  },
  hakimkhan: {
    name: 'Hakim Khan Sur', art: 'ghuridlancer', hp: 400, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'An Afghan who leads your first line.',
    desc: 'An Afghan of the house of Sur. He leads your first line against the Mughals.',
  },
  ramshah: {
    name: 'Raja Ramshah Tomar', short: 'Raja Ramshah', art: 'rajput', hp: 380, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 7, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Heir of Gwalior. He leads the right wing.',
    desc: 'Heir to the lost throne of Gwalior, long a guest of Mewar. He leads the right wing, with his three sons.',
  },
  jhala: {
    name: 'The Jhala Chief', art: 'rajput', hp: 440, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Chief of the Jhalas. He leads the left wing.',
    desc: 'Leads the left wing. Some books call him Bida, others Man Singh.',
  },
  ranapunja: {
    name: 'Rana Punja', art: 'archer', hp: 260, atk: 13, armor: 1, range: 6.5, cooldown: 1.6, speed: 2.6, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'archer', cost: {}, time: 1, radius: 0.28, space: 0.44, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Chief of Panarwa. The Bhil bowmen follow him.',
    desc: 'Chief of Panarwa in the hills. The Bhil bowmen follow him.',
  },
  amarsingh: {
    name: 'Prince Amar Singh', art: 'horseman', hp: 640, atk: 17, armor: 3, range: 0.8, cooldown: 1.4, speed: 3.7, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Maharana Pratap’s eldest son. Keep him out of danger.',
    desc: 'Eldest son of Maharana Pratap. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  bhamashah: {
    name: 'Bhamashah', art: 'horseman', hp: 340, atk: 14, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Mewar’s minister. He gave the money for war.',
    desc: 'Minister of Mewar, a Jain. He gave his fortune for a new army, and he fights in it.',
  },
  mansingh: {
    name: 'Raja Man Singh of Amber', short: 'Raja Man Singh', art: 'warelephant', hp: 900, atk: 16, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.8, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Rajput prince and general of Padshah Akbar.',
    desc: 'A Rajput prince and Padshah Akbar’s general, 25 years old. He knows how the men of Mewar fight.',
  },
  mujahidbeg: {
    name: 'Mujahid Beg', art: 'ghuridlancer', hp: 480, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 7, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Officer of the emperor’s post at Mohi.',
    desc: 'Officer of the post at Mohi. The emperor trusted him with the plain.',
  },
  bhil: {
    name: 'Bhil Archer', art: 'archer', hp: 42, atk: 7, range: 6.5, cooldown: 1.8, speed: 2.7, los: 9, pop: 1,
    cls: 'archer', cost: { food: 40 }, time: 10, radius: 0.28, space: 0.42, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Quick in the hills. Good against men on foot.',
    desc: 'Man of the hills, quick on his feet. He knows every path and every tree.',
  },
  mughalhorse: {
    name: 'Imperial Horseman', art: 'ghuridlancer', hp: 120, atk: 12, armor: 2, range: 0.6, cooldown: 1.5, speed: 3.4, los: 6, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 30 }, time: 18, radius: 0.36, space: 0.60, bonus: { archer: 1.7 },
    brief: 'Well armed. Rides down archers. Use spears.',
    desc: 'Horseman of the emperor’s army, well armed and well paid.',
  },
  mughalbow: {
    name: 'Imperial Horse Archer', art: 'ghuridarcher', hp: 78, atk: 8, range: 5, cooldown: 1.8, speed: 3.5, los: 8, pop: 1,
    cls: 'cav', cost: { food: 70, wood: 30, iron: 10 }, time: 17, radius: 0.36, space: 0.60, projectile: 'arrow', bonus: { inf: 1.2 },
    desc: 'Shoots from the saddle. Ride him down.',
  },
  jaimal: {
    name: 'Rao Jaimal Rathore', short: 'Rao Jaimal', art: 'guardsman', hp: 600, atk: 19, armor: 4, range: 0.6, cooldown: 1.4, speed: 2.4, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'Lord of Merta. He commands the fort.',
    desc: 'Lord of Merta, sixty years old. He commands the fort, and by night he sees to the wall himself.',
  },
  patta: {
    name: 'Rao Patta Chundawat', art: 'swordsman', hp: 560, atk: 20, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'Young lord of Kelwa. He too commands Chittor.',
    desc: 'The young lord of Kelwa. He shares the command of Chittor with Rao Jaimal Rathore.',
  },
  jagannath: {
    name: 'Jagannath Kachhwaha', art: 'savar', hp: 760, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Prince of Amber, sent to find Maharana Pratap.',
    desc: 'A Rajput prince of Amber in the emperor’s service. He has orders to find Maharana Pratap.',
  },
  mewarhorse: {
    name: 'Rider of Mewar', art: 'horseman', hp: 90, atk: 10, armor: 1, range: 0.6, cooldown: 1.5, speed: 3.7, los: 6, pop: 1,
    cls: 'cav', cost: { food: 80 }, time: 14, radius: 0.36, space: 0.60, bonus: { archer: 1.8 },
    brief: 'Fast rider of Mewar. He rides down archers.',
    desc: 'He brings his own horse and sword. All he asks is grain.',
  },
  // ---- the campaign of Shivaji (js/missions/shivaji.js). Everybody wears the clothes of others until his own are drawn: docs/campaigns.md, section 6, "Figures to be made".
  shivaji: {
    name: 'Shivaji Maharaj', art: 'swordsman', hp: 720, atk: 18, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.8, los: 8, pop: 1, hero: true, flees: 0.02, // struck down, he is carried off: he is never seen dying
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'He leads his people. Wounded, he gets well at home.',
    desc: 'He leads the Marathas. Badly wounded, he gets well at home while the Royal Hall stands. Wounds heal slowly away from the fight.',
  },
  kanhoji: {
    name: 'Kanhoji Jedhe', art: 'guardsman', hp: 440, atk: 16, armor: 3, range: 0.6, cooldown: 1.4, speed: 2.6, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'Head of a great family. He changed sides.',
    desc: 'Head of a great family of these valleys. Bijapur called him to its side, but he came to Shivaji Maharaj.',
  },
  moropant: {
    name: 'Moropant Pingle', art: 'mavala', hp: 400, atk: 14, armor: 2, range: 0.6, cooldown: 1.4, speed: 2.6, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'A minister. He builds forts and leads men.',
    desc: 'A minister of the Maharaj. He keeps accounts, builds forts and leads men on foot.',
  },
  netaji: {
    name: 'Netaji Palkar', art: 'marathahorse', hp: 460, atk: 16, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.9, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads your riders. Good against archers.',
    desc: 'Leader of the Maharaj’s riders, and the fastest rider of the hills.',
  },
  fazlkhan: {
    name: 'Fazl Khan', art: 'savar', hp: 620, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Son of Afzal Khan, and an officer of Bijapur.',
    desc: 'Son of Afzal Khan, an officer of Bijapur. He does not know yet that his father is dead.',
  },
  shivajirides: {
    name: 'Shivaji Maharaj', art: 'marathahorse', hp: 720, atk: 18, armor: 3, range: 0.7, cooldown: 1.3, speed: 3.9, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    desc: 'The Maharaj, on horseback. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  bajiprabhu: {
    name: 'Bajiprabhu Deshpande', art: 'guardsman', hp: 640, atk: 20, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.6, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.8 },
    brief: 'Knows every path here. Strong against horses.',
    desc: 'Bajiprabhu Deshpande, about forty-five years old, who knows every path of these hills.',
  },
  firangoji: {
    name: 'Firangoji Narsala', art: 'mavala', hp: 520, atk: 17, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.5, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'Commander of Chakan. Knows every stone.',
    desc: 'Commander of Chakan. He has been in this fort for many years and knows every stone of it.',
  },
  murarbaji: {
    name: 'Murarbaji Deshpande', art: 'guardsman', hp: 620, atk: 21, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.8, los: 7, pop: 1, hero: true, // he can fall, as he did, and the battle goes on
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.8, gun: 2 },
    brief: 'Purandar’s commander. Only he leads you out.',
    desc: 'Commander of Purandar. If he is carried from the field, the fort fights on, but it can no longer go out and attack.',
  },
  dilerkhan: {
    name: 'Diler Khan', art: 'ghuridarcher', hp: 760, atk: 19, armor: 4, range: 5.5, cooldown: 1.7, speed: 3.3, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'The emperor’s Afghan general, a fine archer.',
    desc: 'Afghan general of the emperor, and a very good archer. He was the one who wanted to take this fort.',
  },
  shaistakhan: {
    name: 'Shaista Khan', art: 'guardsman', hp: 300, atk: 12, armor: 2, range: 0.6, cooldown: 1.6, speed: 2.3, los: 4, pop: 1, hero: true, flees: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    brief: 'The emperor’s uncle, just out of his sleep.',
    desc: 'Uncle of the emperor and his governor in the Deccan. He was asleep a moment ago.',
  },
  tanaji: {
    name: 'Tanaji Malusare', art: 'guardsman', hp: 600, atk: 20, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.8, los: 7, pop: 1, hero: true, // he can fall, as he did, and the battle goes on
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: { elephant: 1.5 },
    brief: 'Friend of Shivaji Maharaj. He gives men courage.',
    desc: 'A companion of Shivaji Maharaj since their young days. If he is carried away, his men lose courage, until his brother stands among them.',
  },
  suryaji: {
    name: 'Suryaji Malusare', art: 'mavala', hp: 520, atk: 17, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.8, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: { elephant: 1.5 },
    brief: 'Brother of Tanaji Malusare. Stays calm.',
    desc: 'The brother of Tanaji Malusare. He waits below the gate, and he does not lose his head.',
  },
  udaybhan: {
    name: 'Uday Bhan', art: 'guardsman', hp: 640, atk: 20, armor: 4, range: 0.6, cooldown: 1.3, speed: 2.4, los: 6, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Kondhana’s commander. He fights in front.',
    desc: 'A Rajput in the emperor’s service, commander of Kondhana. He does not hide behind his men.',
  },
  kartalabkhan: {
    name: 'Kartalab Khan', art: 'savar', hp: 560, atk: 16, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.1, los: 6, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Uzbek general of the emperor on a forest path.',
    desc: 'An Uzbek general of the emperor. He chose this forest path so that nobody would see him.',
  },
  raibagan: { // she cannot be harmed, and she strikes nobody here
    name: 'Rai Bagan', art: 'horseman', unarmed: true, hp: 500, range: 0.6, cooldown: 9, speed: 3.2, los: 6, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62,
    brief: 'Royal Tigress of Mahur. She does not fight here.',
    desc: 'Savitribai of Mahur, the Royal Tigress. She leads her family’s soldiers and warned Kartalab Khan.',
  },
  // the Road from Surat, Salher (js/missions/shivaji_road.js and shivaji_salher.js)
  prataprao: {
    name: 'Prataprao Gujar', art: 'marathahorse', hp: 520, atk: 17, armor: 3, range: 0.7, cooldown: 1.3, speed: 3.9, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Commander of all the riders. He is quick.',
    desc: 'Commander of all the riders of Shivaji Maharaj. He strikes, turns away, and strikes again.',
  },
  ikhlaskhan: {
    name: 'Ikhlas Khan', art: 'ghuridlancer', hp: 420, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A young and brave officer. He never waits.',
    desc: 'A young officer of the emperor, brave and quick to charge. He does not wait for his friends.',
  },
  daudkhan: {
    name: 'Daud Khan Qureshi', art: 'savar', hp: 760, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3, los: 9, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The emperor’s general. He has marched all night.',
    desc: 'General of the emperor. He has marched all night, and he stays with his guns.',
  },
  suryajikakde: {
    name: 'Suryaji Kakde', art: 'mavala', hp: 460, atk: 19, armor: 2, range: 0.6, cooldown: 1.2, speed: 2.8, los: 7, pop: 1, hero: true, // he can fall, as he did, and the battle goes on
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6, gun: 2 },
    brief: 'A friend of Shivaji Maharaj since their youth.',
    desc: 'A friend of Shivaji Maharaj since they were young. He is always the first at the enemy’s guns.',
  },
  kondaji: {
    name: 'Kondaji Farzand', art: 'guardsman', hp: 560, atk: 22, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.8, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'He asked for only sixty men.',
    desc: 'Captain of Shivaji Maharaj. He asked for only sixty men and a few trumpets. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  annajidatto: {
    name: 'Annaji Datto', art: 'mavala', hp: 420, atk: 14, armor: 2, range: 0.6, cooldown: 1.2, speed: 2.8, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Minister of Shivaji Maharaj.',
    desc: 'Minister of Shivaji Maharaj. He waits in the forest with the main force until the signal burns.',
  },
  trumpeter: {
    name: 'Trumpeter', art: 'mavala', hp: 90, atk: 6, armor: 1, range: 0.6, cooldown: 1.2, speed: 2.9, los: 7, pop: 1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Frightens guards, if he stands alone.',
    desc: 'Blows the trumpet in the dark. Three or four of them, far from one another, sound like an army.',
  },
  killedar: {
    name: 'Commander of the Fort', art: 'guardsman', hp: 430, atk: 15, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.7, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'He holds Panhala for Bijapur.',
    desc: 'He holds Panhala for Bijapur, and comes out sword in hand when the trumpets sound.',
  },
  bahlolkhan: {
    name: 'Bahlol Khan', art: 'savar', hp: 620, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: true, // he outlived both battles: beaten, he turns back
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'General of Bijapur. His Afghans do not run.',
    desc: 'General of Bijapur. A hard fighter, and his Afghans stay with him to the last.',
  },
  anandrao: {
    name: 'Anandrao', art: 'marathahorse', hp: 440, atk: 16, armor: 2, range: 0.7, cooldown: 1.3, speed: 4, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Leads the riders at Prataprao Gujar’s side.',
    desc: 'Leads the riders at Prataprao Gujar’s side. Calm when others are not.',
  },
  hambirrao: {
    name: 'Hambirrao Mohite', art: 'marathahorse', hp: 600, atk: 19, armor: 3, range: 0.7, cooldown: 1.3, speed: 4, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'His voice holds the army together.',
    desc: 'His voice holds the army together. Frightened men take courage near him, and those who run turn round.',
  },
  shivajiraja: {
    name: 'Chhatrapati Shivaji Maharaj', short: 'Shivaji Maharaj', art: 'shivaji', hp: 760, atk: 19, armor: 3, range: 0.6, cooldown: 1.3, speed: 2.8, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'The crowned Chhatrapati. Wounded, he gets well at home.',
    desc: 'Chhatrapati since last summer. Badly wounded, he gets well at home while the Royal Hall stands. His wounds heal slowly away from the fight.',
  },
  muhammadkhan: {
    name: 'Muhammad Khan', art: 'guardsman', hp: 520, atk: 17, armor: 4, range: 0.6, cooldown: 1.3, speed: 2.6, los: 8, pop: 1, hero: true, flees: true, // he was spared
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'He holds Ponda for Bijapur, and holds it well.',
    desc: 'Commander of Ponda for Bijapur. He knows where men dig, and he is always at the wall that is in danger.',
  },
  axeman: {
    name: 'Man with an Axe', art: 'mavala', hp: 60, atk: 7, armor: 0, range: 0.5, cooldown: 1.5, speed: 3, los: 6, pop: 1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Cuts wood, and closes a road with trees.',
    desc: 'Cuts wood in the forest by himself when he stands there. On the mountain road he fells trees across the way.',
  },
  narahari: {
    name: 'Narahari Rudra', art: 'annajidatto', hp: 460, atk: 15, armor: 2, range: 0.6, cooldown: 1.2, speed: 2.7, los: 9, pop: 1, hero: true, flees: 0.02,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: { cav: 1.3 },
    brief: 'He was left behind to take Vellore.',
    desc: 'The officer whom Chhatrapati Shivaji Maharaj left behind with some thousand men to take Vellore. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  abdullahkhan: {
    name: 'Abdullah Khan', art: 'guardsman', hp: 600, atk: 16, armor: 4, range: 0.6, cooldown: 1.3, speed: 2.4, los: 8, pop: 1, hero: true, flees: 0.1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'He holds Vellore for Bijapur.',
    desc: 'He holds Vellore for Bijapur, behind his deep ditch. He waits for help from Bijapur.',
  },
  shivajiraider: {
    name: 'Chhatrapati Shivaji Maharaj', short: 'Shivaji Maharaj', art: 'shivajirides', hp: 760, atk: 19, armor: 3, range: 0.7, cooldown: 1.3, speed: 2.4, los: 7, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The Maharaj on horseback. Wounded, he gets well at home.',
    desc: 'The Maharaj on horseback, on his last campaign. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  bahirji: {
    name: 'Bahirji Naik', art: 'marathahorse', hp: 380, atk: 13, armor: 2, range: 0.6, cooldown: 1.2, speed: 4.2, los: 13, pop: 1, hero: true, flees: 0.05,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.6 },
    brief: 'The chief scout. He sees far and finds the paths.',
    desc: 'Chief scout of Chhatrapati Shivaji Maharaj. He sees farther than all the others. Let him stand where a path is hidden, and he finds it.',
  },
  tiredrider: {
    name: 'Tired Rider', art: 'marathahorse', hp: 84, atk: 10, range: 0.6, cooldown: 1.4, speed: 2.2, los: 7, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8, gun: 2 },
    brief: 'He has ridden for days. His horse is slow now.',
    desc: 'He has been in the saddle for days, and his horse is slow now. The horses of the enemy are fresh: do not try to outrun them.',
  },
  sidhoji: {
    name: 'Sidhoji Nimbalkar', art: 'marathahorse', hp: 520, atk: 17, armor: 3, range: 0.7, cooldown: 1.3, speed: 3.9, los: 8, pop: 1, hero: true, flees: 0.02,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He holds the rear against Ranmast Khan.',
    desc: 'He has turned his men round to hold Ranmast Khan, so that the others can ride on.',
  },
  ranmastkhan: {
    name: 'Ranmast Khan', art: 'savar', hp: 620, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 8, pop: 1, hero: true, flees: 0.1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He follows the column for the emperor.',
    desc: 'An officer of Padshah Aurangzeb. He follows the track of the loads and does not give up.',
  },
  jalnaload: {
    name: 'Load from Jalna', art: 'supplycart', unarmed: true, hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 0.36, los: 4, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.36, space: 0.6, bonus: {},
    brief: 'Slow. Leave it behind, and they stop for it.',
    desc: 'Gold and cloth from Jalna, and very slow. Leave it behind, and the pursuers stop to gather it up.',
  },
  jinjicart: {
    name: 'Cart from Jinji', art: 'jinjicart', unarmed: true, hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 1.6, los: 5, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.60, space: 1.1, bonus: {},
    brief: 'Rice, stone and wood for the camp.',
    desc: 'Rice, stone and wood for the camp, and two more men. Do not leave it alone when the enemy is near.',
  },
  grainbearer: { // he carries food into a besieged fort by night; nobody strikes him, he is caught
    name: 'Grain for Vellore', art: 'villager', unarmed: true, hp: 60, atk: 0, range: 0.5, cooldown: 9, speed: 2.1, los: 4, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Catch him before he reaches the gate.',
    desc: 'He carries a sack of rice to the fort by night. Come close to him, and the rice is yours.',
  },
  miner: {
    name: 'Miner', art: 'mavala', hp: 66, atk: 6, armor: 0, range: 0.5, cooldown: 1.5, speed: 2.7, los: 6, pop: 1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: {},
    brief: 'Digs, raises a bank, fills the ditch.',
    desc: 'Works by himself where he stands before the wall: he digs, raises a bank of earth and fills the ditch.',
  },
  camelgun: {
    name: 'Camel Gun', art: 'mughalbow', hp: 110, atk: 26, armor: 1, range: 7.5, cooldown: 5, speed: 2.2, los: 9, pop: 2,
    cls: 'archer', cost: {}, time: 1, radius: 0.42, space: 0.75, projectile: 'ball', sound: 'matchlock', bonus: { cav: 1.4 },
    desc: 'A small gun on the back of a camel: it is quickly where it is needed. The camel kneels down and is not harmed.',
  },
  packload: { // nobody strikes at it, and nobody harms the oxen: it is led away, or brought back
    name: 'Load from Surat', art: 'supplycart', unarmed: true, hp: 100, range: 0.5, cooldown: 9, speed: 1.5, los: 4, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.5, space: 0.6,
    desc: 'Part of the treasure. It goes on only with riders beside it. Whoever stands alone with it leads it away.',
  },
  litter: { // nobody strikes at it: it is surrounded
    name: 'Palanquin', art: 'villager', hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 1.6, los: 5, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.34, space: 0.6,
    brief: 'Lost if only enemies stand round it.',
    desc: 'Two men carry a closed chair. Nobody sees who is in it. It is lost if only enemies stand round it.',
  },
  maharajlitter: { // the two palanquins of Panhala, so that each card says who sits in it
    name: 'Shivaji Maharaj', art: 'litter', goods: true, hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 1.6, los: 5, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.34, space: 0.6,
    brief: 'In a palanquin. Keep men beside it.',
    desc: 'Shivaji Maharaj sits in this palanquin. It is lost if only enemies stand round it. Its men walk with it.',
  },
  kashidlitter: {
    name: 'Shiva Kashid', art: 'litter', goods: true, hp: 100, atk: 0, range: 0.5, cooldown: 9, speed: 1.6, los: 5, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.34, space: 0.6,
    brief: 'In a palanquin. The enemy may find him.',
    desc: 'Shiva Kashid sits in this palanquin. The enemy is to find it and take him for the Maharaj.',
  },
  rustamzaman: {
    name: 'Rustam Zaman', art: 'savar', hp: 700, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'General of Bijapur. He spares his soldiers.',
    desc: 'General of Bijapur. An experienced man who does not waste his soldiers.',
  },
  mavala: {
    name: 'Mavala', art: 'swordsman', hp: 66, atk: 10, armor: 1, range: 0.5, cooldown: 1.4, speed: 2.8, los: 6, pop: 1,
    cls: 'inf', cost: { food: 50 }, time: 12, radius: 0.28, space: 0.42, bonus: { elephant: 1.5, gun: 2 },
    brief: 'Quick on hills. Good against cannon.',
    desc: 'Farmer and foot soldier of the hill valleys. Sword and shield, no armour, sure on rock and quick uphill.',
  },
  marathahorse: {
    name: 'Maratha Light Horse', art: 'horseman', hp: 84, atk: 10, range: 0.6, cooldown: 1.4, speed: 4.1, los: 7, pop: 1,
    cls: 'cav', cost: { food: 80 }, time: 14, radius: 0.36, space: 0.60, bonus: { archer: 1.8, gun: 2 },
    brief: 'Very fast. Good against guns and archers.',
    desc: 'Small tough horse, spear and sword, a bag of grain. He strikes the side and is gone.',
  },
  bijapurhorse: {
    name: 'Horseman of Bijapur', art: 'savar', hp: 130, atk: 12, armor: 3, range: 0.6, cooldown: 1.5, speed: 3.2, los: 6, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 30 }, time: 18, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Strong on open ground, weak in the forest.',
    desc: 'Heavy rider of the Sultan. Very strong on open ground, weak in the forest.',
  },
  // sight: used until the sheet of the bronze cannon is there
  siegegun: {
    name: 'Siege Gun', art: 'cannon', sight: 'siegegun', hp: 240, atk: 24, armor: 2, range: 10.5, cooldown: 7, speed: 0.9, los: 9, pop: 3,
    cls: 'gun', cost: {}, time: 1, radius: 0.60, space: 1.25, projectile: 'ball', sound: 'cannon', splash: 0.9, bonus: { building: 5 },
    brief: 'It fires by day. Go out by night and silence it.',
    desc: 'It breaks walls by day. By night its crew sleeps: ride out and drive a nail into its fuse hole, so that it cannot fire.',
  },
  // ---- soldiers and machines of single kingdoms, in open matches (js/kingdoms.js, docs/weapons.md). own: only those kingdoms train him; rest: everybody else
  // does. pierce: so much of the armour does not count; sweep: how many men near him one stroke can hit; frail: how much more a shot hurts him.
  longbowman: {
    name: 'Longbowman', art: 'archer', own: true, unseen: true, age: 2, hp: 40, atk: 13, range: 7.5, cooldown: 3.0, speed: 1.9, los: 8, pop: 1,
    cls: 'archer', cost: { food: 45, wood: 55 }, time: 19, radius: 0.28, space: 0.42, projectile: 'arrow', bonus: { inf: 1.3 },
    brief: 'Shoots very far and hard, but slowly.',
    desc: 'His bow is as tall as he is, and he holds it to the ground with his foot. Shoots very far and hard, but slowly.',
  },
  khandait: {
    name: 'Rajput with Khanda', art: 'guardsman', own: true, unseen: true, age: 3, hp: 108, atk: 13, armor: 2, range: 0.5, cooldown: 1.5, speed: 2.1, los: 5, pop: 1,
    cls: 'inf', cost: { food: 70, iron: 50 }, time: 20, radius: 0.28, space: 0.44, pierce: 2, frail: 1.5, bonus: { building: 1.4 },
    brief: 'Good against armour, weak against arrows.',
    desc: 'A straight khanda in one hand, a katar in the other that goes through armour. Slow, and arrows hurt him.',
  },
  pattabaz: {
    name: 'Dandpatta Swordsman', art: 'swordsman', own: true, unseen: true, age: 4, hp: 86, atk: 10, armor: 1, range: 0.7, cooldown: 1.4, speed: 2.4, los: 5, pop: 1,
    cls: 'inf', cost: { food: 70, iron: 45 }, time: 20, radius: 0.28, space: 0.42, sweep: 3, frail: 1.5,
    brief: 'Hits several men at once. Weak against arrows.',
    desc: 'The long blade is fixed to his iron glove. One stroke can hit three men. Weak against arrows and guns.',
  },
  mahashila: {
    name: 'Mahashilakantaka', art: 'stonethrower', own: true, unseen: true, age: 2, hp: 180, atk: 42, armor: 2, range: 8.5, near: 3, cooldown: 9, speed: 0.8, los: 9, pop: 3,
    cls: 'gun', cost: { food: 40, wood: 185, stone: 75 }, time: 44, radius: 0.70, space: 1.5, projectile: 'ball', lob: true, sound: 'creak', splash: 1.3, bonus: { building: 5 },
    brief: 'Throws greater stones, but more slowly.', desc: 'Breaks walls and crowds with great stones, as the old Jain books tell. Slower than other throwers, and helpless when the enemy is close.',
  },
  // Rathamusala: a heavy cart with maces that turn; men push it from inside, no animal draws it (docs/weapons.md). front: it goes with the first rank
  rathamusala: {
    name: 'Rathamusala', art: 'mahashila', own: true, unseen: true, front: true, age: 2, hp: 230, atk: 15, armor: 4, range: 0.7, cooldown: 1.6, speed: 1.6, los: 6, pop: 3,
    cls: 'gun', cost: { food: 60, wood: 170, iron: 90 }, time: 36, radius: 0.62, space: 1.15, splash: 1.0, bonus: { inf: 1.4 },
    brief: 'Mows down men on foot, as the old Jain books tell.', desc: 'A heavy cart with turning maces, as the old Jain books tell. Mows down foot soldiers. Slow, poor against walls, and riders bring it down.',
  },
  thrower: {
    name: 'Stone Thrower', art: 'stonethrower', rest: 'mahashila', age: 2, /* the Arthashastra knows stones thrown by machines (docs/weapons.md) */ hp: 170, atk: 34, armor: 2, range: 8.5, near: 3, cooldown: 8, speed: 0.9, los: 9, pop: 3,
    cls: 'gun', cost: { food: 40, wood: 160, stone: 60 }, time: 40, radius: 0.70, space: 1.5, projectile: 'ball', lob: true, sound: 'creak', splash: 1.0, bonus: { building: 5 },
    brief: 'Breaks walls from far away, but slowly.', desc: 'Breaks walls and houses with heavy stones, from far away but slowly. Helpless when the enemy is close.',
  },
  // The same men as in the battles, for hire in open matches. A key of their own, so that no battle changes. lent: his own pictures are those of `art`; nothing stands in for him.
  ownmavala: {
    name: 'Mavala', art: 'mavala', lent: true, own: true, unseen: true, age: 4, hp: 80, atk: 11, armor: 1, range: 0.5, cooldown: 1.4, speed: 2.8, los: 6, pop: 1,
    cls: 'inf', cost: { food: 60, iron: 25 }, time: 14, radius: 0.28, space: 0.42, bonus: { elephant: 1.5, gun: 2 },
    brief: 'Quick and cheap. Good against guns.',
    desc: 'Foot soldier from the hill valleys west of Pune. Quick, cheap and good against guns and elephants. He has little armour: keep him away from heavy riders.',
  },
  ownmaratha: {
    name: 'Maratha Light Horse', art: 'marathahorse', lent: true, own: true, unseen: true, age: 4, hp: 104, atk: 11, range: 0.6, cooldown: 1.4, speed: 4.1, los: 8, pop: 1,
    cls: 'cav', cost: { food: 85, iron: 30 }, time: 17, radius: 0.36, space: 0.60, bonus: { archer: 1.8, gun: 2, villager: 1.5 },
    brief: 'The fastest rider. No armour.',
    desc: 'Small tough horse, spear and sword, a bag of grain. Nobody is faster. Good against archers and guns, but he has no armour.',
  },
  ownafghan: {
    name: 'Afghan Rider', art: 'lodihorse', lent: true, own: true, unseen: true, age: 4, hp: 128, atk: 12, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.6, los: 7, pop: 1,
    cls: 'cav', cost: { food: 95, iron: 55 }, time: 23, radius: 0.36, space: 0.62, bonus: { cav: 1.35, archer: 1.4, villager: 1.5 },
    brief: 'Beats other riders. Avoid spears.',
    desc: 'His family came from the hills of the Afghans and found land and service here. He beats other riders. Keep him away from spears.',
  },
  ownmalwa: {
    name: 'Horseman of Malwa', art: 'malwahorse', lent: true, own: true, unseen: true, age: 4, hp: 112, atk: 11, armor: 1, range: 0.7, cooldown: 1.5, speed: 3.5, los: 7, pop: 1,
    cls: 'cav', cost: { food: 80, iron: 35 }, time: 14, radius: 0.36, space: 0.62, bonus: { archer: 1.6, villager: 1.5 },
    brief: 'Cheap and soon ready. Not very strong.',
    desc: 'Rides for the Sultan at Mandu. He costs little and is soon ready, but an armoured rider is stronger than he is.',
  },
  owngujarat: {
    name: 'Horseman of Gujarat', art: 'gujarathorse', lent: true, own: true, unseen: true, age: 4, hp: 165, atk: 14, armor: 5, range: 0.7, cooldown: 1.5, speed: 3.0, los: 6, pop: 1,
    cls: 'cav', cost: { food: 100, iron: 80 }, time: 26, radius: 0.36, space: 0.62, bonus: { archer: 1.6, villager: 1.5 },
    brief: 'Arrows hardly hurt him. A slow rider.',
    desc: 'Heavy rider in good armour, from the rich ports of the west. Arrows and swords hardly hurt him, but other riders are faster.',
  },
  ownmewati: {
    name: 'Rider of Mewat', art: 'mewatihorse', lent: true, own: true, unseen: true, age: 4, hp: 112, atk: 13, armor: 1, range: 0.7, cooldown: 1.5, speed: 3.9, los: 8, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 45 }, time: 20, radius: 0.36, space: 0.62, bonus: { archer: 2, villager: 1.5 },
    brief: 'Fast, best against archers. Little armour.',
    desc: 'From the hills south of Delhi. Mewat stood by Mewar at Khanwa in 1527. Fast, and best against archers. He has little armour.',
  },
  owncamelgun: {
    name: 'Camel Gun', camel: true, art: 'camelgun', lent: true, own: true, unseen: true, age: 4, hp: 120, atk: 36, armor: 1, range: 7.5, cooldown: 4.6, speed: 2.6, los: 9, pop: 2,
    cls: 'archer', cost: { food: 70, wood: 40, iron: 80 }, time: 30, radius: 0.42, space: 0.75, projectile: 'ball', sound: 'matchlock', bonus: { cav: 1.8 },
    brief: 'A quick gun. Good against riders, poor at walls.',
    desc: 'A small gun on the back of a camel, quickly where it is needed. Good against riders, but loads slowly and is poor against walls. The camel is never harmed.',
  },
  // lob: the stone flies high and slowly. Pictures: tools/blender/stonethrower.py
  stonethrower: {
    name: 'Stone Thrower', hp: 700, atk: 34, armor: 14, range: 11, cooldown: 9, speed: 0.8, los: 9, pop: 3,
    cls: 'gun', cost: {}, time: 1, radius: 0.70, space: 1.5, projectile: 'ball', lob: true, sound: 'creak', splash: 1.1, bonus: { building: 5 },
    brief: 'Breaks gates from afar. Torches can burn it.',
    desc: 'Throws heavy stones at gates, far but slowly. It is dry wood: men with torches can burn it.',
  },
  hammira: {
    name: 'Hammir Dev Chauhan', short: 'Hammir Dev', art: 'rajput', hp: 700, atk: 19, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.8, gun: 2 },
    brief: 'King of Ranthambore. Wounded, he gets well at home.',
    desc: 'King of Ranthambore, the last great Chauhan. Whoever is his guest is safe with him. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  delhihorse: {
    name: 'Horseman of Delhi', art: 'ghuridlancer', hp: 125, atk: 12, armor: 2, range: 0.7, cooldown: 1.5, speed: 3.5, los: 7, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Strong against archers, weak against spears.',
    desc: 'A paid rider of the Sultan, with lance and mail. The same men have beaten off the Mongols.',
  },
  delhibow: {
    name: 'Horse Archer of Delhi', art: 'ghuridarcher', hp: 80, atk: 8, range: 5, cooldown: 1.7, speed: 3.7, los: 7, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'Shoots, turns and comes back. Do not follow him.',
    desc: 'He shoots, turns, and comes back. When he runs, look where he wants to take you.',
  },
  mongolguest: {
    name: 'Mongol Rider', art: 'ghuridarcher', hp: 95, atk: 9, armor: 1, range: 5.5, cooldown: 1.6, speed: 3.8, los: 8, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'Guest of Ranthambore. Shoots from the saddle.',
    desc: 'He came with Muhammad Shah and is a guest of Ranthambore. He knows every trick of the army that he left.',
  },
  muhammadshah: {
    name: 'Muhammad Shah', art: 'ghuridarcher', hp: 520, atk: 15, armor: 3, range: 5.5, cooldown: 1.4, speed: 3.7, los: 9, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'The guest whom Hammir Dev Chauhan protects.',
    desc: 'A Mongol, a Muslim, and Hammir Dev Chauhan’s guest. This war is about him, and he will not leave his host.',
  },
  virama: {
    name: 'Prince Virama', art: 'rajput', hp: 740, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.8 },
    brief: 'Prince and brother of Hammir Dev Chauhan.',
    desc: 'The brother of Hammir Dev Chauhan. Where the king cannot be, he stands.',
  },
  nusratkhan: {
    name: 'Nusrat Khan', art: 'ghuridlancer', hp: 1000, atk: 16, armor: 13, range: 0.7, cooldown: 1.4, speed: 2.5, los: 6, pop: 1, hero: true, flees: 0.05,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'The Sultan’s minister and general.',
    desc: 'The Sultan’s minister and general. He looks at every work himself.',
  },
  jaja: {
    name: 'Jaja', art: 'guardsman', hp: 620, atk: 18, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.5, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'He serves Hammir Dev Chauhan and holds the gate.',
    desc: 'An officer of Hammir Dev Chauhan. He will hold a gate for as long as there is one.',
  },
  ratipala: {
    name: 'Ratipala', art: 'guardsman', hp: 480, atk: 16, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.5, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'A general. He was long in the Sultan’s tent.',
    desc: 'One of Hammir Dev Chauhan’s generals. He was a long time in the Sultan’s tent, and he says little about it.',
  },
  ranamalla: {
    name: 'Ranamalla', art: 'guardsman', hp: 480, atk: 16, armor: 3, range: 0.6, cooldown: 1.2, speed: 2.5, los: 7, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { cav: 1.6 },
    brief: 'A general. He worries about the grain.',
    desc: 'One of Hammir Dev Chauhan’s generals. He asks every morning how much grain is left.',
  },
  alauddin: {
    name: 'Sultan Alauddin Khalji', art: 'guardsman', hp: 900, atk: 12, armor: 6, range: 0.6, cooldown: 1.6, speed: 1.8, los: 4, pop: 1, hero: true, flees: 0.5,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    desc: 'Sultan of Delhi. He has time, and he has sand.',
  },
  ulughkhan: {
    name: 'Ulugh Khan', art: 'ghuridlancer', hp: 760, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The Sultan’s brother and his best commander.',
    desc: 'The Sultan’s brother and best commander. He leaves a lost field in good time.',
  },
  // ---- Maharana Sanga (js/missions/sanga.js). Everybody wears the clothes of others for now.
  sanga: {
    name: 'Maharana Sanga', art: 'rajput', hp: 760, atk: 24, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Maharana of Mewar. Wounded, he gets well at home.',
    desc: 'Maharana of Mewar. He lost an eye long ago. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  // only a face: how he looks after Khatoli, one arm lost and one leg stiff (tools/blender/mewar.py). In battle he stays 'sanga', see SCARS in js/missions/sanga.js.
  sangascars: {
    name: 'Maharana Sanga', art: 'sanga', hp: 760, atk: 24, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Maharana of Mewar. Wounded, he gets well at home.',
    desc: 'Maharana of Mewar. He lost an eye long ago. Badly wounded, he gets well at home while the Royal Hall stands.',
  },
  lodihorse: {
    name: 'Afghan Rider', art: 'ghuridlancer', hp: 120, atk: 12, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 30 }, time: 18, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Strong against archers, weak against spears.',
    desc: 'He or his father came from the hills of the Afghans. He serves the Sultan of Delhi, and he rides very well.',
  },
  ibrahimlodi: {
    name: 'Sultan Ibrahim Lodi', art: 'ghuridlancer', hp: 800, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.4,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Sultan of Delhi. He does not trust his nobles.',
    desc: 'The new Sultan of Delhi. He does not trust his nobles, and they know it.',
  },
  makhan: {
    name: 'Mian Makhan', art: 'ghuridlancer', hp: 520, atk: 15, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.2,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He says that he leads the Sultan’s army.',
    desc: 'He leads the army that the Sultan has sent, or so he says.',
  },
  farmuli: {
    name: 'Mian Farmuli', art: 'ghuridlancer', hp: 520, atk: 15, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.2,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A nobleman of Delhi with many doubts.',
    desc: 'A nobleman of Delhi. He has the largest camp and the largest doubts.',
  },
  maruf: {
    name: 'Mian Maruf', art: 'ghuridlancer', hp: 520, atk: 15, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.2,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'An old general who would rather go home.',
    desc: 'An old general. He has already looked where the road home is.',
  },
  husain: {
    name: 'Mian Husain', art: 'ghuridlancer', hp: 520, atk: 15, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.2,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He stands aside with his riders and watches.',
    desc: 'He stands aside with his riders and only watches.',
  },
  medini: {
    name: 'Medini Rai', art: 'rajput', hp: 620, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1, hero: true, flees: 0.1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A Rajput chief from Malwa, and your ally.',
    desc: 'A Rajput chief from Malwa. He once saved the throne of the man he now rides against.',
  },
  mahmudkhalji: {
    name: 'Sultan Mahmud Khalji', art: 'savar', hp: 1500, atk: 16, armor: 5, range: 0.7, cooldown: 1.4, speed: 3.1, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Sultan of Malwa. He must be taken alive.',
    desc: 'Sultan of Malwa. He fights in the front line, and he must be taken alive.',
  },
  malwaguard: {
    name: 'Guard of the Sultan', art: 'savar', hp: 150, atk: 13, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.1, los: 8, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He stays beside Sultan Mahmud Khalji.',
    desc: 'He has sworn to stay beside Sultan Mahmud, however tired his horse is.',
  },
  malwahorse: {
    name: 'Horseman of Malwa', art: 'ghuridlancer', hp: 120, atk: 12, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He has ridden all day, and his horse is thirsty.',
    desc: 'He has ridden all day, and nobody gave him time to water his horse.',
  },
  gujarathorse: {
    name: 'Horseman of Gujarat', art: 'savar', hp: 130, atk: 13, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Lent by the Sultan of Gujarat, and not rested.',
    desc: 'His Sultan has lent him to Sultan Mahmud. He would rather have rested first.',
  },
  asafkhan: {
    name: 'Asaf Khan', art: 'savar', hp: 560, atk: 15, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.25,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'General from Gujarat. He wanted to wait.',
    desc: 'The general from Gujarat. He advised the Sultan to wait.',
  },
  hasankhan: {
    name: 'Raja Hasan Khan', short: 'Raja Hasan', art: 'savar', hp: 680, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.05,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Lord of Mewat and ally of Maharana Sanga.',
    desc: 'Lord of Mewat, a Muslim, and an ally of Maharana Sanga. He did not go over to Padshah Babur.',
  },
  mewatihorse: {
    name: 'Rider of Mewat', art: 'ghuridlancer', hp: 115, atk: 12, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.6, los: 8, pop: 1,
    cls: 'cav', cost: { food: 90, iron: 10 }, time: 16, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Rides with Raja Hasan Khan. Good against archers.',
    desc: 'He has come with Raja Hasan Khan from the hills south of Delhi.',
  },
  abdulaziz: {
    name: 'Abdul Aziz', art: 'ghuridlancer', hp: 620, atk: 16, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.25,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'An officer of Padshah Babur with many riders.',
    desc: 'Padshah Babur has sent him with a standard and more than a thousand riders.',
  },
  ajja: {
    name: 'Raj Rana Ajja of the Jhalas', short: 'Raj Rana Ajja', art: 'rajput', hp: 900, atk: 17, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Chief of the Jhalas, in the Maharana’s place.',
    desc: 'A chief of the Jhalas. He has taken the Maharana’s place under the umbrella, so that the army does not see that he is gone.',
  },
  babur: {
    name: 'Padshah Babur', art: 'ghuridarcher', hp: 900, atk: 15, armor: 5, range: 5.5, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.45,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, projectile: 'arrow', bonus: { archer: 1.6 },
    brief: 'From Kabul. He trusts his carts and his guns.',
    desc: 'He has come from Kabul and wants to stay. He trusts his carts, his guns and his patience.',
  },
  humayun: {
    name: 'Prince Humayun', art: 'ghuridlancer', hp: 560, atk: 15, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Eldest son of the emperor, on the right wing.',
    desc: 'Padshah Babur’s eldest son, nineteen years old. He leads the right wing.',
  },
  mahdi: {
    name: 'Mahdi Khwaja', art: 'ghuridlancer', hp: 560, atk: 15, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads the left wing for Padshah Babur.',
    desc: 'He is married to Padshah Babur’s sister and leads the left wing.',
  },
  // ---- Sultana Chand Bibi (js/missions/chandbibi.js). She and the others wear the clothes of others for now.
  chandbibi: {
    name: 'Sultana Chand Bibi', art: 'villagerw', hp: 800, atk: 18, armor: 4, range: 0.6, cooldown: 1.3, speed: 2.4, los: 8, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: {},
    brief: 'She holds Ahmadnagar for a king who is a child.',
    desc: 'Once regent of Bijapur, now she holds Ahmadnagar for a small boy. She wears armour and a veil, and the men look to see where she stands.',
  },
  murad: {
    name: 'Prince Murad', art: 'ghuridlancer', hp: 700, atk: 14, armor: 4, range: 0.6, cooldown: 1.5, speed: 3.2, los: 7, pop: 1, hero: true, flees: 0.4,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'Son of Padshah Akbar. His generals quarrel.',
    desc: 'A son of Padshah Akbar, about twenty-five years old. His generals quarrel, and he cannot stop them.',
  },
  suhail: {
    name: 'Suhail Khan', art: 'savar', hp: 920, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'General of Bijapur. He leads three armies.',
    desc: 'General of Bijapur. For once three kingdoms have put their armies under one man.',
  },
  rahim: {
    name: 'Khan-i-Khanan Abdur Rahim', short: 'Khan-i-Khanan', art: 'ghuridlancer', hp: 900, atk: 16, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 8, pop: 1, hero: true, flees: 0.35,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A famous poet and a dangerous soldier.',
    desc: 'A poet whose verses are still sung, and a dangerous soldier.',
  },
  akbar: {
    name: 'Padshah Akbar', art: 'ghuridlancer', hp: 800, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 9, pop: 1, hero: true, flees: 0.35,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'The young emperor. He likes to aim the guns.',
    desc: 'Emperor since he was thirteen. He likes to aim the guns himself.',
  },
  aliquli: {
    name: 'Ali Quli Khan Shaibani', art: 'ghuridlancer', hp: 1150, atk: 18, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.5, los: 9, pop: 1, hero: true, flees: 0.2,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Uzbek leader of the vanguard. He rides fast.',
    desc: 'An Uzbek who rides at the head of the vanguard. Whoever fights well under him rides fast.',
  },
  samrathemu: {
    name: 'Samrat Hemu Vikramaditya', art: 'warelephant', hp: 1500, atk: 17, armor: 4, range: 5.5, cooldown: 1.4, speed: 1.9, los: 10, pop: 3, hero: true, flees: 0.5, // led away, never struck down
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.2 },
    brief: 'He has won many battles and the throne of Delhi.',
    desc: 'He once sold saltpetre. He has won twenty-two battles, and he sits on the throne of Delhi. His elephant is called Hawai.',
  },
  bairamkhan: {
    name: 'Bairam Khan', art: 'ghuridlancer', hp: 800, atk: 16, armor: 4, range: 0.7, cooldown: 1.4, speed: 3.3, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'He guides the young emperor and gives orders.',
    desc: 'Guardian of the young emperor. He gives the orders.',
  },
  akbarboy: {
    name: 'Padshah Akbar, fourteen years old', short: 'Padshah Akbar', art: 'ghuridlancer', unarmed: true, hp: 400, atk: 1, armor: 2, range: 0.6, cooldown: 3, speed: 3.3, los: 7, pop: 1, hero: true, flees: 0.9,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'The young emperor. He comes after the battle.',
    desc: 'Emperor for nine months. He comes when the battle is over.',
  },
  surjanhada: {
    name: 'Rao Surjan Hada', art: 'guardsman', hp: 135, atk: 13, armor: 2, range: 0.6, cooldown: 1.5, speed: 2.4, los: 6, pop: 1, hero: true,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.46, bonus: { archer: 1.8, villager: 1.5 },
    brief: 'Lord of Bundi. Nobody harms him here.',
    desc: 'Lord of Bundi. He holds Ranthambore, and nobody harms him here.',
  },
  duda: {
    name: 'Kunwar Duda', art: 'horseman', unarmed: true, hp: 400, atk: 1, armor: 2, range: 0.6, cooldown: 3, speed: 3.3, los: 7, pop: 1, hero: true, flees: 0.9,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'Rao Surjan Hada’s elder son, unarmed.',
    desc: 'Elder son of Rao Surjan Hada of Bundi. He has come without weapons, and nobody harms him.',
  },
  bhoj: {
    name: 'Kunwar Bhoj', art: 'horseman', unarmed: true, hp: 400, atk: 1, armor: 2, range: 0.6, cooldown: 3, speed: 3.3, los: 7, pop: 1, hero: true, flees: 0.9,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: {},
    brief: 'Rao Surjan Hada’s younger son, unarmed.',
    desc: 'Younger son of Rao Surjan Hada of Bundi. He has come without weapons, and nobody harms him.',
  },
  // leaders who were played by an ordinary soldier's picture until they had their own (tools/blender/standins.py)
  husainmirza: {
    name: 'Muhammad Husain Mirza', short: 'Muhammad Husain', art: 'lodihorse', hp: 900, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Leader of the Mirzas. He looks for the Padshah.',
    desc: 'He comes from the house of Timur, as the Padshah does. He wanted Gujarat for himself and his brothers, and he fights well.',
  },
  ikhtiyar: {
    name: 'Ikhtiyar-ul-Mulk', art: 'lodihorse', hp: 900, atk: 17, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'A noble of the old sultans of Gujarat.',
    desc: 'A noble of the old sultans of Gujarat. He does not want to serve a new lord.',
  },
  azizkoka: {
    name: 'Mirza Aziz Koka', art: 'ghuridlancer', hp: 520, atk: 16, armor: 3, range: 0.6, cooldown: 1.5, speed: 3.4, los: 6, pop: 1, hero: true, flees: 0.25,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.7 },
    brief: 'He has held the city for weeks.',
    desc: 'Padshah Akbar’s foster brother. He has held the city for weeks.',
  },
  ramya: {
    name: 'Ramya', art: 'lodihorse', hp: 480, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads a wing of Samrat Hemu.',
    desc: 'He leads a wing of Samrat Hemu.',
  },
  shadikhan: {
    name: 'Shadi Khan Kakar', art: 'lodihorse', hp: 480, atk: 16, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.5, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He leads a wing of Samrat Hemu.',
    desc: 'He leads a wing of Samrat Hemu.',
  },
  shahbazkhan: {
    name: 'Shahbaz Khan', art: 'lodihorse', hp: 700, atk: 14, armor: 4, range: 0.7, cooldown: 1.5, speed: 3.2, los: 8, pop: 1, hero: true, flees: 0.4,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He commands the siege.',
    desc: 'Padshah Akbar’s general before Kumbhalgarh. He does not go home when the season turns.',
  },
  dewaircommander: {
    name: 'Commander of the Post', art: 'ghuridlancer', hp: 420, atk: 14, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true, flees: 0.3,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'He holds the last post in the valley.',
    desc: 'He holds the post at the village of Dewair. The books do not agree about his name.',
  },
  jalaluddin: {
    name: 'Sultan Jalaluddin Khalji', short: 'Sultan Jalaluddin', art: 'lodihorse', hp: 900, atk: 8, armor: 5, range: 0.7, cooldown: 1.8, speed: 2.6, los: 8, pop: 1, hero: true, flees: 0.6,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    brief: 'Sultan of Delhi, about seventy years old.',
    desc: 'Sultan of Delhi, about seventy years old. He counts what a fort would cost him.',
  },
  // unarmed: belongs to no fight. Such people and things are also set to fled, so that nobody can strike them. sight: the still picture that stands in for them.
  supplycart: {
    name: 'Enemy Grain Cart', sight: 'cart', unarmed: true, hp: 100, range: 0.5, cooldown: 9, speed: 0.8, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.60, space: 1.1,
    brief: 'Beat its guards and ride up to take the grain.',
    desc: 'Grain for the enemy’s camp. Beat its guards and ride up to it: the driver runs, and the grain is yours.',
  },
  carter: {
    name: 'Cart Driver', art: 'villager', unarmed: true, hp: 30, range: 0.5, cooldown: 9, speed: 2.4, los: 3, pop: 0,
    cls: 'villager', cost: {}, time: 1, radius: 0.28, space: 0.34,
    brief: 'Unarmed. He is paid to drive. Let him run.',
    desc: 'Unarmed. He is paid to drive, not to die. Let him run.',
  },
};

export const BUILDINGS = {
  town: {
    name: 'Royal Hall', size: 4, room: 20, hp: 1600, cost: { wood: 300, stone: 200 }, time: 90, los: 9,
    pop: 10, pops: { 2: 15, 3: 20, 4: 20 }, dropsite: true, trains: ['villager'], atk: 6, range: 6, cooldown: 2, armor: 3, reach: { 3: 6.5, 4: 7 }, volley: { 2: 2, 3: 2, 4: 3 },
    brief: 'The heart of your kingdom. Trains villagers.',
    desc: 'The heart of your kingdom. Trains villagers, and they can bring everything here.',
  },
  house: {
    name: 'House', size: 2, room: 5, hp: 250, cost: { wood: 30 }, time: 16, los: 3, pop: 5, /* larger families in larger houses, by age */ pops: { 2: 7, 3: 9, 4: 10 }, armor: 1,
    brief: 'Room for more people, and more in each new age.',
    desc: 'Room for more people: 5 in the first age, 7, 9 and 10 in the later ones.',
  },
  storehouse: {
    name: 'Storehouse', size: 2, hp: 350, cost: { wood: 80 }, time: 22, los: 4, dropsite: true, armor: 1,
    brief: 'Villagers bring goods here. Build it near trees.',
    desc: 'Villagers bring wood, stone, gold and food here. Build it near trees and stone.',
  },
  // takes: only food is brought here.
  mill: {
    name: 'Mill', size: 2, hp: 300, cost: { wood: 60 }, time: 18, los: 4, dropsite: true, takes: 'food', armor: 1,
    brief: 'Villagers bring food here. Build it near fields and fruit.',
    desc: 'Villagers bring food here, and only food. Build it near rice fields and fruit groves. A field needs no mill, but the way is shorter.',
  },
  farm: {
    name: 'Rice Field', size: 3, hp: 120, cost: { wood: 60 }, time: 14, los: 2, walkable: true, food: 400,
    brief: 'One villager works each field. It is sown again by itself.',
    desc: 'One villager works each field, so build one for every villager who is to farm. A harvested field is sown again by itself for 60 wood: it gives food as long as you have wood.',
  },
  barracks: {
    name: 'Barracks', size: 3, hp: 700, cost: { wood: 150 }, time: 35, los: 5, armor: 2,
    trains: ['spearman', 'swordsman', 'guardsman', 'cholaguard', 'matchlockman', 'khandait', 'pattabaz', 'ownmavala'],
    desc: 'Trains foot soldiers.',
  },
  range: {
    name: 'Archery Yard', size: 3, hp: 650, cost: { wood: 150, stone: 30 }, time: 35, los: 5, armor: 2,
    trains: ['archer', 'javelin', 'longbowman'],
    desc: 'Trains archers.',
  },
  stable: {
    name: 'Stable', size: 3, hp: 700, cost: { wood: 180, stone: 50 }, time: 40, los: 5, armor: 2,
    trains: ['scout', 'horseman', 'chariot', 'rajput', 'savar', 'ownmaratha', 'ownafghan', 'ownmalwa', 'owngujarat', 'ownmewati'],
    brief: 'Trains horsemen, and chariots in the early ages.',
    desc: 'Trains horsemen, and war chariots before the Kila Age.',
  },
  elephantpen: {
    name: 'Elephant Yard', age: 3, was: 1, size: 4, hp: 900, cost: { wood: 200, stone: 100 }, time: 50, los: 5, armor: 2,
    trains: ['elephant', 'warelephant'],
    brief: 'War elephants. They break walls.',
    desc: 'Trains war elephants. They break walls and trample foot soldiers.',
  },
  // engines: in the battles of the campaigns nobody builds it, unless a battle names it in `raises` (js/kingdoms.js barred)
  siegeyard: {
    name: 'Siege Yard', age: 2, engines: true, size: 4, hp: 800, cost: { wood: 200, stone: 80 }, time: 45, los: 5, armor: 2,
    trains: ['thrower', 'mahashila', 'ram', 'rathamusala', 'cannon', 'owncamelgun'],
    brief: 'Siege machines and guns to break walls.',
    desc: 'Carpenters and smiths build stone throwers here, and cannon in the Shahi Age. They break walls from far away.',
  },
  // Stands in the middle of the land from the start (js/trade.js); nobody builds, owns or harms it. History: docs/buildings/sarai.md
  sarai: {
    name: 'Rest House', age: 1, openly: true, inn: true, passive: true, size: 3, hp: 1000, cost: {}, time: 1, los: 0, armor: 0,
    brief: 'Keep soldiers here alone: 30 gold a minute.',
    desc: 'A house for travellers on the old road. It belongs to nobody and nobody harms it. The side that alone keeps soldiers beside it gets 30 gold a minute. Caravans can trade here.',
  },
  // History: docs/buildings/arogya.md. The wounded who rest beside it get well, as beside the Royal Hall.
  arogya: {
    name: 'House of Healing', age: 3, openly: true, size: 3, hp: 600, cost: { wood: 175 }, time: 35, los: 5, armor: 2,
    trains: ['vaidya'], cares: true,
    brief: 'Trains the Vaidya. The wounded rest beside it.',
    desc: 'Physicians live here among their herbs. Trains the Vaidya, who walks with the army and makes the wounded well. Wounded soldiers who rest beside the house get well too.',
  },
  // openly: only in open matches. It trains nobody; its rows of improvements stand in js/improve.js. History: docs/buildings/smithy.md
  smithy: {
    name: 'Weapon Smithy', age: 2, openly: true, size: 3, hp: 650, cost: { wood: 150 }, time: 35, los: 5, armor: 2,
    brief: 'Better weapons and armour. Trains nobody.',
    desc: 'Smiths make better blades, arrows and armour for the whole army, one step in each age. It trains nobody.',
  },
  market: {
    name: 'Market', names: { 1: 'Village Market', 3: 'Stone Market', 4: 'Royal Market' }, age: 2, was: 1, size: 3, hp: 450, cost: { wood: 120 }, time: 30, los: 5, armor: 1, trades: true, sends: ['caravan'], // sends: only in open matches (js/trade.js)
    brief: 'Sell what you can spare. Buy what you lack.',
    desc: 'Sell what you have too much of and buy what you lack.',
  },
  // studies: what js/vidya.js offers is studied here, many at once. one: each side has one at a time. Its pictures: tools/blender/vidya.py; what it rests on: docs/vidyapitha.md.
  // It is a worldly house of learning: no monastery and no temple school, its teachers and pupils plain scholars. unseen: nobody builds it before its pictures are there (js/sprites.js).
  vidya: {
    name: 'Vidyapitha', age: 2, was: 1, size: 3, hp: 600, cost: { wood: 175, stone: 75 }, time: 45, los: 5, armor: 2, studies: true, one: true,
    brief: 'Seat of learning. Many studies at once.',
    desc: 'The seat of learning. Teachers of the bow, of healing, statecraft, the stars and the crafts make the whole kingdom better. Up to 15 studies run at the same time.',
  },
  tower: {
    name: 'Archer Tower', age: 2, was: 1, size: 2, room: 5, hp: 500, cost: { wood: 50, stone: 120 }, time: 35, los: 9, armor: 3,
    atk: 7, range: 7, cooldown: 1.8, reach: { 2: 7.5, 3: 8, 4: 9 }, volley: { 2: 2, 3: 2, 4: 3 },
    brief: 'Shoots arrows at enemies inside the ring.',
    desc: 'Shoots arrows at every enemy inside the ring. Each new age brings more archers, who shoot further.',
  },
  // The strongest house a player builds himself (docs/buildings/fort.md). aids: so many more arrows at most from those inside; most: so many on each side. Open matches only (js/kingdoms.js barred).
  // unseen: nobody builds it before its pictures are there (js/sprites.js).
  fort: {
    name: 'Fort', age: 3, size: 7, dropsite: true, room: 20, aids: 10, most: 3, hp: 6400, sturdy: { 3: 1, 4: 1.2 }, cost: { stone: 650 }, time: 200, los: 11, armor: 6, unseen: true,
    pop: 20, trains: ['guardsman', 'longbowman', 'khandait', 'pattabaz', 'ownmavala', 'rajput', 'ownmaratha', 'ownafghan', 'ownmalwa', 'owngujarat', 'ownmewati'],
    atk: 8, range: 8, cooldown: 2, volley: { 3: 5, 4: 5 },
    brief: 'Shoots five arrows at once, more with archers inside.',
    desc: 'The strongest building. It shoots five arrows at once, and more when archers are inside. Villagers can bring wood, food, stone and gold here. It shelters twenty people, makes room for twenty more in your kingdom, and trains its best soldiers. Stone throwers, cannon and elephants break it.',
  },
  // It only sees. lowly: soldiers and the rival's waves turn to it last, and it does not keep a beaten kingdom alive. watch: it tells its owner when enemies come into sight (js/game.js, lookouts).
  lookout: {
    name: 'Watchtower', size: 1, hp: 90, cost: { wood: 25 }, time: 10, los: 12.5, lowly: true, watch: true,
    brief: 'Sees far and warns you. It cannot shoot.',
    desc: 'A man on a high platform sees far and warns you when enemies come near. It cannot shoot, is built in a moment and is easily broken.',
  },
  // own: only some kingdoms build it (js/kingdoms.js); only: one in the whole match, for the first who builds it; turns: it is aimed and fired by js/fortworks.js, which holds for soldiers and machines, never buildings
  malik: {
    name: 'Malik-e-Maidan', size: 3, age: 4, own: true, only: true, turns: true, hp: 700, cost: { wood: 150, stone: 300, iron: 350 }, time: 100, los: 12, armor: 5,
    atk: 80, range: 12, cooldown: 18, projectile: 'ball', sound: 'greatgun', splash: 2.1, bonus: { gun: 2, elephant: 1.6 },
    brief: 'Shoots far, loads slowly.', // on the panel, where one line is left
    desc: 'The great gun cast at Ahmadnagar in 1549. Fires far into crowds and at machines, but turns and loads very slowly, cannot be moved, and cannot hit anybody who stands close.',
  },
  // passive: soldiers do not attack it of their own accord, only when it bars their way. line: laid as a row, from one point to another.
  // names, costs, sturdy (times hp): for each age.
  wall: {
    name: 'Wall', names: { 1: 'Palisade', 3: 'Granite Wall', 4: 'Red Fort Wall', 7: 'Barrier of Felled Trees' }, age: 2, was: 1, size: 1, hp: 420, sturdy: { 1: 0.6, 2: 1.25, 3: 1.9, 4: 2.5 },
    cost: { wood: 4, stone: 8 }, costs: { 1: { wood: 8 }, 3: { stone: 14 }, 4: { stone: 18 } }, time: 7, los: 1, armor: 4, armors: { 1: 2 }, passive: true, line: true,
    brief: 'Elephants and siege machines break it. Swords are slow.',
    desc: 'Choose where it begins and ends. Villagers build it piece by piece. Elephants and swords can break it.',
  },
  // w, h: tiles along the two sides of the map, where a building is not square. door: which of them the owner's people can walk through
  gate_x: {
    name: 'City Gate', names: { 1: 'Bamboo Gate', 3: 'Granite Gate', 4: 'Red Fort Gate' }, age: 2, was: 1, size: 4, w: 4, h: 1, door: [1, 2], hp: 900, sturdy: { 1: 0.6, 2: 1.25, 3: 1.9, 4: 2.5 },
    cost: { wood: 50, stone: 60 }, costs: { 1: { wood: 60 }, 3: { wood: 40, stone: 100 }, 4: { wood: 40, stone: 130 } }, time: 30, los: 3, armor: 4, armors: { 1: 2 }, passive: true,
    brief: 'Opens for your people. Enemies must break it. You can keep it shut.',
    desc: 'Opens for your own people. Enemies must break it. You can put it into a wall.',
  },
  // The fence of the first age (docs/buildings/fence.md), one look for all ages. soft: a wall or a gate of stone may be laid over it, and its own gate takes the place of nothing but fence.
  fence: {
    name: 'Bamboo Fence', openly: true, size: 1, hp: 110, cost: { wood: 3 }, time: 3.5, los: 1, armor: 0, passive: true, line: true, soft: true,
    brief: 'Cheap and weak. It only holds enemies up.',
    desc: 'Choose where it begins and ends. Costs only wood and is quickly built, but every sword breaks it soon. Later a wall can be laid over it.',
  },
  fence_gate_x: {
    name: 'Bamboo Gate', openly: true, size: 3, w: 3, h: 1, door: [1], hp: 220, cost: { wood: 20 }, time: 10, los: 2, armor: 0, passive: true, soft: true,
    brief: 'Opens for your people. Enemies break it soon.',
    desc: 'A small gate for a bamboo fence. It opens for your own people. Enemies must break it.',
  },
  // only in battles: a fire to call for help. lit is set on it by the battle, and nobody can break it
  beacon: {
    name: 'Beacon', sight: 'lamp', size: 1, hp: 200, cost: {}, time: 10, los: 2, armor: 9, passive: true,
    brief: 'Its fire warns everybody far around.',
    desc: 'A big fire that warns everybody far around. Dry wood on a stone platform, ready to be lit.',
  },
  // only in battles: boulders held back by two logs, to be rolled down on a path (js/missions/shivaji_hills.js)
  // only in battles: a cart of the line that Babur had chained together at Khanwa (tools/blender/sanga.py, js/missions/sanga.js)
  wagon: {
    name: 'Chained Cart', size: 2, hp: 900, cost: {}, time: 10, los: 1, armor: 9, passive: true,
    brief: 'Cannon and men with long guns stand behind it.',
    desc: 'Tied to the next cart with an iron chain. Behind it stand cannon and men with long guns.',
  },
  wagon_end: {
    name: 'Chained Cart', size: 2, hp: 900, cost: {}, time: 10, los: 1, armor: 9, passive: true,
    brief: 'The last cart. Here one can get round the line.',
    desc: 'The last cart of the line. Here one can get round it.',
  },
  // only in battles: a ramp of bags full of sand, three pieces that rise towards the wall behind them (tools/blender/hammir.py, js/missions/hammir.js)
  bags1: {
    name: 'Ramp of Bags', size: 3, hp: 900, cost: {}, time: 10, los: 1, armor: 9, passive: true,
    brief: 'Stones tear holes in it. Fire eats its wood.',
    desc: 'Bags full of sand, one upon another. Stones tear holes in it, and fire eats the wood that holds it.',
  },
  bags2: {
    name: 'Ramp of Bags', size: 3, hp: 900, cost: {}, time: 10, los: 1, armor: 9, passive: true,
    brief: 'Stones tear holes in it. Fire eats its wood.',
    desc: 'Bags full of sand, one upon another. Stones tear holes in it, and fire eats the wood that holds it.',
  },
  bags3: {
    name: 'Ramp of Bags', size: 3, hp: 900, cost: {}, time: 10, los: 1, armor: 9, passive: true,
    brief: 'Stones tear holes in it. Fire eats its wood.',
    desc: 'Bags full of sand, one upon another. Stones tear holes in it, and fire eats the wood that holds it.',
  },
  stoneheap: {
    name: 'Heap of Stones', sight: 'stoneheap', size: 1, hp: 300, cost: {}, time: 10, los: 14, /* from the heap one looks down on the whole bend below it: otherwise the soldiers there stay hidden, and nobody knows when to roll */ armor: 9, passive: true,
    brief: 'Put one man beside it to roll the stones down.',
    desc: 'Big stones above the path. Put one man beside them and roll them down when the bend is full. Works once.',
  },
  stoneheap_rolled: {
    name: 'Empty Log Rack', sight: 'stoneheap_rolled', size: 1, hp: 300, cost: {}, time: 10, los: 14, /* the place still looks down on the bend: else the stones, and whom they met, would be lost in the dark the moment they roll */ armor: 9, passive: true,
    brief: 'It is empty. Its stones lie below the slope.',
    desc: 'The logs lie loose, and the stones are at the bottom of the slope.',
  },
  camp: {
    name: 'Camp', size: 3, hp: 500, cost: {}, time: 10, los: 8, pop: 45, armor: 1, dropsite: true, trains: ['villager', 'bhil', 'mewarhorse'],
    brief: 'A camp for the day, quickly packed and moved.',
    desc: 'Tents, a fire and grain for the day. It can be packed quickly and put up again somewhere else.',
  },
  // a covered way of planks and earth, under which miners go forward to a wall: one piece of it. The two lie along the two sides of the map
  trench_x: {
    name: 'Covered Trench', size: 2, hp: 260, cost: {}, time: 10, los: 2, armor: 2, passive: true,
    brief: 'It leads to the wall. Break its front by night.',
    desc: 'Under its roof they dig towards the wall, to blow it up with gunpowder. Break its front end by night.',
  },
  cistern: {
    name: 'Cistern', size: 3, hp: 900, cost: {}, time: 10, los: 2, armor: 9, passive: true,
    brief: 'The whole fort drinks from this water.',
    desc: 'All the water of the fort. Every man inside drinks from it.',
  },
  // sacred: nobody can harm it. Finished, it must stand for count seconds, and its side wins. Enemy soldiers who hold the ground around it alone stop the count.
  wonder: {
    name: 'Great Stupa', names: { 3: 'Great Temple', 4: 'Garden Palace' }, age: 3, size: 6, hp: 4000, cost: { food: 1000, wood: 1000, stone: 900, iron: 300 }, time: 840, los: 9, armor: 9,
    passive: true, sacred: true, count: 480,
    brief: 'Keep enemies away from it long enough to win.',
    desc: 'Keep it standing for eight minutes and you win. Enemy soldiers close to it stop the clock.',
  },
};
// How long one worker builds, in seconds. Two workers take half the time, four a quarter, and so on, for everything (doBuild in js/game.js).
// The battles of the campaigns were balanced with the older, shorter times and keep them: BATTLE_TIME.
export const BATTLE_TIME = { town: 90, house: 16, storehouse: 22, farm: 14, barracks: 35, range: 35, stable: 40, elephantpen: 50, siegeyard: 45, market: 30, tower: 35, malik: 100, gate_x: 30, gate_y: 30 };
BUILDINGS.trench_y = { ...BUILDINGS.trench_x };
BUILDINGS.gate_y = { ...BUILDINGS.gate_x, w: 1, h: 4 };
BUILDINGS.fence_gate_y = { ...BUILDINGS.fence_gate_x, w: 1, h: 3 };
// What a siege leaves before a wall (Ponda): ladders, a dry ditch, a bank of earth. _e: the wall runs along y and is climbed from the side of the larger x; _n: along x, from the smaller y. _a and _b: the closed ends of a row.
{
  const piece = (id, name, size, walkable, brief) => { BUILDINGS[id] = { name, sight: id, size, hp: 300, cost: {}, time: 10, los: 1, armor: 9, passive: true, walkable, brief, desc: brief }; };
  for (const w of ['e', 'n']) {
    piece(`ladder_${w}`, 'Ladder', 1, true, 'One man after the other climbs up here.'); piece(`ladder_${w}_fall`, 'Broken Ladder', 1, true, 'It was thrown down from the wall.');
    for (const end of ['', '_a', '_b', '_c']) { // _c: a middle piece without baskets and spades
      if (end !== '_c') { piece(`ditch_${w}${end}`, 'Ditch', 2, true, 'A dry ditch. No ladder stands in it before it is filled.'); piece(`ditch_${w}_full${end}`, 'Filled Ditch', 2, true, 'Filled with branches and earth. The way to the wall is open.'); }
      piece(`bank_${w}1${end}`, 'Bank of Earth', 2, true, 'The miners have only just begun.'); piece(`bank_${w}2${end}`, 'Bank of Earth', 2, false, 'It grows. It reaches to the waist.'); piece(`bank_${w}${end}`, 'Bank of Earth', 2, false, 'Behind it nobody on the wall can see you.');
    }
  }
  piece('ladder_burnt', 'Burnt Ladder', 1, true, 'They came out by night and burned it.');
}
// flees: a leader of the other side who is not struck down but leaves the field wounded. The number was the part of the health that was left then: it is taken off the whole now, so that everybody fights until the bar is empty, just as long as before.
for (const d of Object.values(UNITS)) if (d.flees) { const low = d.flees === true ? 0.25 : d.flees; if (low > 0.03) d.hp = Math.max(60, Math.round(d.hp * (1 - low) / 5) * 5); d.flees = true; }
for (const table of [UNITS, BUILDINGS]) for (const d of Object.values(table)) if (d.brief) Object.defineProperty(d, 'brief', { enumerable: false }); // brief: the desc in two short lines, for the panel. A mission that copies a unit and gives it its own desc does not take the brief along.
export const nameOf = (type, age) => (BUILDINGS[type].names && BUILDINGS[type].names[age]) || BUILDINGS[type].name;
export const takes = (def, res) => !!def.dropsite && (!def.takes || !res || def.takes === res); // may this be brought here?
// What a new Royal Hall costs in an open match for a kingdom that has none left: little enough that a few villagers can gather it.
export const NEW_HALL = { wood: 200, stone: 100 };
// From which age on somebody can have this unit or building. was: the age it had before the ages of the open match were set in order (27 December); the battles of the campaigns that let their houses train everything keep that one.
export const ageOf = (d, mission) => (mission && d.was) || d.age || 1;
export const costOf = (type, age) => (BUILDINGS[type].costs && BUILDINGS[type].costs[age]) || BUILDINGS[type].cost;
export const armorOf = (type, age) => (BUILDINGS[type].armors && BUILDINGS[type].armors[age]) || BUILDINGS[type].armor || 0;
// How far a building shoots, counted from its walls, and how many arrows it sends at once.
export const reachOf = (type, age) => (BUILDINGS[type].reach && BUILDINGS[type].reach[age]) || BUILDINGS[type].range || 0;
export const volleyOf = (type, age) => (BUILDINGS[type].volley && BUILDINGS[type].volley[age]) || 1;
export const popOf = (type, age) => (BUILDINGS[type].pops && BUILDINGS[type].pops[age]) || BUILDINGS[type].pop || 0; // how many people it has room for (open matches)
export const hpOf = (type, age) => Math.round(BUILDINGS[type].hp * ((BUILDINGS[type].sturdy && BUILDINGS[type].sturdy[age]) || AGES[age].sturdier || 1));

export const BUILD_MENU = ['house', 'farm', 'mill', 'storehouse', 'market', 'vidya', 'barracks', 'range', 'stable', 'elephantpen', 'siegeyard', 'smithy', 'arogya', 'lookout', 'tower', 'fort', 'malik', 'fence', 'fence_gate_x', 'wall', 'gate_x', 'town', 'wonder'];

// Half of the villagers are women. Which picture and which voices one of the people has.
export const woman = (u) => u.type === 'villager' && u.id % 2 === 1;
export const faceOf = (u) => (woman(u) ? 'villagerw' : (u.def && u.def.face) || u.type); // face: the same person looks different now (Maharana Sanga after Khatoli)

// Resource nodes placed on the map.
export const NODES = {
  tree: { name: 'Sal Tree', res: 'wood', amount: 100, blocks: true },
  berry: { name: 'Fruit Grove', res: 'food', amount: 200, blocks: true },
  stone: { name: 'Stone Quarry', res: 'stone', amount: 350, blocks: true },
  iron: { name: 'Gold Rock', res: 'iron', amount: 600, blocks: true },
};

// The Royal Hall with its court (tools/blender/hallcourt.py, docs/buildings/royalhall.md): the plot is 6 x 6. Rows from the back to the front:
// '#' built on, '.' the open court where people walk, ' ' ground that is not the hall's. The hall itself is the block of 4 x 4 at the back.
// court(false) gives the hall its old plot of 4 x 4 back: js/sprites.js does that as long as the pictures of the court are not there.
// The seventh row lies before the plot: the two tiles before the gateway, which stay open ground too, so that nobody builds the court shut.
// alone: battles whose hall keeps its old plot, because the court would push a neighbour from its true place or be shut in by the walls there.
export const SABHA = { size: 6, plan: [' #### ', ' #### ', '######', '######', '#....#', '##..##', '  ..  '], alone: [] };
export function court(on) { const t = BUILDINGS.town; t.size = on ? SABHA.size : 4; if (on) t.plan = SABHA.plan; else delete t.plan; }
court(true);

export const GATHER_RATE = { food: 0.85, wood: 0.75, stone: 0.65, iron: 0.65 };
export const CARRY_MAX = 10;
export const START_RES = { food: 250, wood: 250, stone: 150, iron: 0 };
// a kingdom's name inside a sentence: "the Mughal Empire", but "Mewar"
export const proper = (text) => text.replace(/(^|[.!?] )Mughal Empire\b/g, '$1The Mughal Empire').replace(/(?<![Tt]he )\bMughal Empire\b/g, 'the Mughal Empire');
