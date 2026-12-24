// Game data: every number that defines units, buildings and resources lives here.
// Ages 1 (Rival Kingdoms) and 2 (Great Empires) so far.

export const TILE_W = 64;
export const TILE_H = 32;
export const MAP_SIZE = 72;
export const POP_CAP = 60;

export const RES = ['food', 'wood', 'stone', 'iron'];
export const RES_LABEL = { food: 'Food', wood: 'Wood', stone: 'Stone', iron: 'Iron' };

// The ages, and what it takes to reach each. An advance stands in the Royal Hall's queue like a unit, under the key 'age2'.
export const AGES = {
  1: { name: 'Rival Kingdoms', roman: 'I' },
  2: { name: 'Great Empires', roman: 'II', cost: { food: 400, wood: 300, stone: 100, iron: 100 }, time: 60, sturdier: 1.25,
    desc: 'Brick, tile and polished stone: all buildings stand a quarter stronger. Brings the Guardsman and the Tower Elephant.' },
};
export const AGE_MAX = 2;
// whatever can stand in a building's queue: a unit, or the next age
export const queued = (type) => UNITS[type] || { ...AGES[type.slice(3)], name: 'Age of ' + AGES[type.slice(3)].name, pop: 0 };

export const PLAYERS = [
  { id: 0, name: 'Magadha', color: '#c8372d', dark: '#7d1f18', light: '#f0a49c' },
  { id: 1, name: 'Kosala', color: '#2f6fb5', dark: '#1b4272', light: '#a5c8ee' },
];

// classes: inf, archer, cav, chariot, elephant, villager, building
export const UNITS = {
  villager: {
    name: 'Villager', hp: 30, atk: 3, range: 0.5, cooldown: 1.5, speed: 2.3, los: 5, pop: 1,
    cls: 'villager', cost: { food: 50 }, time: 12, radius: 0.28, /* room it keeps from others */ space: 0.34,
    desc: 'Gathers food, wood, stone and iron. Builds and repairs.',
  },
  spearman: {
    name: 'Patti Spearman', hp: 55, atk: 5, range: 0.6, cooldown: 1.6, speed: 2.3, los: 5, pop: 1,
    cls: 'inf', cost: { food: 40, wood: 20 }, time: 13, radius: 0.28, space: 0.42,
    bonus: { cav: 2.5, chariot: 2.5, elephant: 2.2 },
    desc: 'Cheap infantry. Strong against horses, chariots and elephants.',
  },
  swordsman: {
    name: 'Swordsman', hp: 70, atk: 9, armor: 1, range: 0.5, cooldown: 1.5, speed: 2.3, los: 5, pop: 1,
    cls: 'inf', cost: { food: 50, iron: 25 }, time: 15, radius: 0.28, space: 0.42,
    bonus: { building: 1.5 },
    desc: 'Iron broadsword. Strong in close combat.',
  },
  archer: {
    name: 'Longbowman', hp: 35, atk: 6, range: 6, cooldown: 2.0, speed: 2.3, los: 7, pop: 1,
    cls: 'archer', cost: { food: 30, wood: 40 }, time: 15, radius: 0.28, space: 0.42, projectile: 'arrow',
    bonus: { inf: 1.3 },
    desc: 'Bamboo bow as tall as the archer. Long range, weak up close.',
  },
  horseman: {
    name: 'Horseman', hp: 75, atk: 8, range: 0.6, cooldown: 1.5, speed: 3.7, los: 6, pop: 1,
    cls: 'cav', cost: { food: 70, iron: 30 }, time: 18, radius: 0.36, space: 0.60,
    bonus: { archer: 2, villager: 1.5 },
    desc: 'Fast raider. Runs down archers.',
  },
  chariot: {
    name: 'War Chariot', hp: 95, atk: 8, range: 4.5, cooldown: 1.8, speed: 3.4, los: 7, pop: 2,
    cls: 'chariot', cost: { food: 60, wood: 70, iron: 30 }, time: 24, radius: 0.46, space: 0.95, projectile: 'arrow',
    desc: 'Two-horse chariot carrying an archer. Fast and ranged.',
  },
  elephant: {
    name: 'War Elephant', hp: 330, atk: 20, armor: 2, range: 0.8, cooldown: 2.2, speed: 1.7, los: 5, pop: 3,
    cls: 'elephant', cost: { food: 180, iron: 80 }, time: 34, radius: 0.62, space: 1.05, splash: 1.0,
    bonus: { building: 2.5 },
    desc: 'Tramples infantry and batters walls. Slow and costly.',
  },
  // ---- Age 2
  guardsman: {
    name: 'Royal Guardsman', art: 'swordsman', age: 2, hp: 115, atk: 11, armor: 2, range: 0.5, cooldown: 1.5, speed: 2.1, los: 5, pop: 1,
    cls: 'inf', cost: { food: 65, iron: 40 }, time: 19, radius: 0.28, space: 0.44, bonus: { building: 1.5 },
    desc: 'The empire’s standing army: iron helmet, laced armour, broadsword and a shield nearly as tall as he is.',
  },
  warelephant: {
    name: 'Tower Elephant', art: 'elephant', age: 2, hp: 390, atk: 13, armor: 3, range: 5.5, cooldown: 1.5, speed: 1.7, los: 8, pop: 3,
    cls: 'elephant', cost: { food: 180, wood: 60, iron: 90 }, time: 36, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    desc: 'Archers behind a parapet on the elephant’s back. Hard to stop, best kept behind a line of infantry.',
  },
  // ---- found only in battles of the campaign. art: whose pictures to use; hero: carries a pennant, one of a kind
  phalangite: {
    name: 'Pikeman of the Phalanx', hp: 75, atk: 6, armor: 1, range: 1.2, cooldown: 1.7, speed: 1.9, los: 5, pop: 1,
    cls: 'inf', cost: {}, time: 1, radius: 0.28, space: 0.42, bonus: { cav: 2.2, chariot: 2.2, elephant: 1.9 },
    desc: 'Macedonian infantry with a pike several times a man’s height. Deadly from the front, slow, helpless against arrows.',
  },
  companion: {
    name: 'Companion Horseman', hp: 105, atk: 10, armor: 1, range: 0.6, cooldown: 1.5, speed: 3.7, los: 6, pop: 1,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.60, bonus: { archer: 1.8, villager: 1.5 },
    desc: 'Alexander’s best riders. Meet them with spears and elephants.',
  },
  alexander: {
    name: 'Alexander', hp: 420, atk: 17, armor: 2, range: 0.7, cooldown: 1.4, speed: 3.6, los: 7, pop: 1, hero: true, flees: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    desc: 'King of Macedon, on his black horse Bucephalas.',
  },
  porus: {
    name: 'King Porus', art: 'elephant', hp: 720, atk: 24, armor: 3, range: 0.8, cooldown: 2.1, speed: 1.8, los: 7, pop: 3, hero: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, splash: 1.0, bonus: { building: 2.5 },
    desc: 'You. If he falls, the battle is lost. His wounds heal slowly when he is out of the fight.',
  },
  prince: {
    name: 'Son of Porus', art: 'chariot', hp: 210, atk: 11, armor: 1, range: 4.8, cooldown: 1.7, speed: 3.4, los: 8, pop: 2, hero: true,
    cls: 'chariot', cost: {}, time: 1, radius: 0.46, space: 0.95, projectile: 'arrow',
    desc: 'Leads the chariots that watch the upper ford. His name is not recorded.',
  },
  ashoka: {
    name: 'Ashoka', art: 'horseman', hp: 480, atk: 18, armor: 3, range: 0.7, cooldown: 1.4, speed: 3.4, los: 8, pop: 1, hero: true,
    cls: 'cav', cost: {}, time: 1, radius: 0.36, space: 0.62, bonus: { archer: 1.6 },
    desc: 'You, in the eighth year of your reign. If you fall, the war is lost. Wounds heal slowly away from the fight.',
  },
  kalingaking: {
    name: 'King of Kalinga', art: 'warelephant', hp: 760, atk: 16, armor: 3, range: 5.5, cooldown: 1.4, speed: 1.7, los: 8, pop: 3, hero: true, flees: true,
    cls: 'elephant', cost: {}, time: 1, radius: 0.62, space: 1.05, projectile: 'arrow', bonus: { inf: 1.3 },
    desc: 'He defends his own city. No source has kept his name.',
  },
};

export const BUILDINGS = {
  town: {
    name: 'Royal Hall', size: 4, hp: 1600, cost: { wood: 300, stone: 200 }, time: 90, los: 9,
    pop: 10, dropsite: true, trains: ['villager'], atk: 6, range: 6, cooldown: 2, armor: 3,
    desc: 'Heart of the kingdom. Trains villagers and stores all resources.',
  },
  house: {
    name: 'House', size: 2, hp: 250, cost: { wood: 30 }, time: 16, los: 3, pop: 5, armor: 1,
    desc: 'Supports 5 more people.',
  },
  storehouse: {
    name: 'Storehouse', size: 2, hp: 350, cost: { wood: 80 }, time: 22, los: 4, dropsite: true, armor: 1,
    desc: 'Villagers drop resources here. Build near forests and mines.',
  },
  farm: {
    name: 'Farm', size: 3, hp: 120, cost: { wood: 60 }, time: 14, los: 2, walkable: true, food: 400,
    desc: 'Rice field. One villager harvests it until the soil is spent.',
  },
  barracks: {
    name: 'Barracks', size: 3, hp: 700, cost: { wood: 150 }, time: 35, los: 5, armor: 2,
    trains: ['spearman', 'swordsman', 'guardsman'],
    desc: 'Trains the infantry.',
  },
  range: {
    name: 'Archery Yard', size: 3, hp: 650, cost: { wood: 150, stone: 30 }, time: 35, los: 5, armor: 2,
    trains: ['archer'],
    desc: 'Trains longbowmen.',
  },
  stable: {
    name: 'Stable', size: 3, hp: 700, cost: { wood: 180, stone: 50 }, time: 40, los: 5, armor: 2,
    trains: ['horseman', 'chariot'],
    desc: 'Trains horsemen and war chariots.',
  },
  elephantpen: {
    name: 'Elephant Stockade', size: 4, hp: 900, cost: { wood: 200, stone: 100 }, time: 50, los: 5, armor: 2,
    trains: ['elephant', 'warelephant'],
    desc: 'Trains war elephants.',
  },
  tower: {
    name: 'Watchtower', size: 2, hp: 500, cost: { wood: 50, stone: 120 }, time: 35, los: 9, armor: 3,
    atk: 7, range: 7, cooldown: 1.8,
    desc: 'Shoots arrows at enemies in range.',
  },
  // passive: soldiers do not attack it of their own accord. Stands in battles only, so far.
  wall: {
    name: 'Rampart', size: 1, hp: 420, cost: { stone: 15 }, time: 10, los: 1, armor: 4, passive: true,
    desc: 'Earth faced with brick, with a timber fence on top. Elephants and swords can break it.',
  },
};

export const BUILD_MENU = ['house', 'farm', 'storehouse', 'barracks', 'range', 'stable', 'elephantpen', 'tower', 'town'];

// Resource nodes placed on the map.
export const NODES = {
  tree: { name: 'Sal Tree', res: 'wood', amount: 100, blocks: true },
  berry: { name: 'Fruit Grove', res: 'food', amount: 200, blocks: true },
  stone: { name: 'Stone Quarry', res: 'stone', amount: 350, blocks: true },
  iron: { name: 'Iron Ore', res: 'iron', amount: 350, blocks: true },
};

export const GATHER_RATE = { food: 0.85, wood: 0.75, stone: 0.65, iron: 0.65 };
export const CARRY_MAX = 10;
export const START_RES = { food: 250, wood: 250, stone: 150, iron: 0 };
