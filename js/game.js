// The simulation: entities, orders, combat, economy, fog of war. No drawing or input here.
import { SABHA, UNITS, BUILDINGS, NODES, GATHER_RATE, CARRY_MAX, START_RES, POP_AGE, POP_CAP, BATTLE_TIME, MAP_SIZE, resWord, takes, NEW_HALL, AGES, AGE_MAX, PLAYERS, queued, nameOf, costOf, ageOf, hpOf, popOf, armorOf, reachOf, volleyOf, proper } from './data.js';
import * as healing from './healing.js';
import * as trade from './trade.js';
import { IMPROVEMENTS, costNow, has, offers, learn, fieldFood, pace, load, force, health, range, beam, quench } from './improve.js';
import { edge, shoots } from './highground.js'; import { swift } from './missions/village_life.js'; import { again } from './again.js';
import { sight, plate, breach, stride, reload, drill, raise, reap, sturdy, slits, mending, studied, dropAll, heavy, leads } from './vidya.js';
import { realmsOf, mayTrain, barred } from './kingdoms.js';
import { ride } from './scout.js';
import { serve } from './fortworks.js';
import { MISSIONS } from './campaigns.js';
import { LOT, stall, deal, settle, priceOf } from './market.js';
import { cmdFish, facing, fishing, launch, mendBoats, navigable, stock, yardBar } from './dock.js';
import { via, sail, apart, turnTo, lies, off, bow, reaches, battle, founder, paddle, boards, board, goAboard, land } from './boats.js'; import { GameMap, T_WATER, T_FORD, mulberry32 } from './map.js';
import { pitch } from './camps.js';
import { settle as villageOf } from './missions/village.js';
import { doors, wayOut, fallen, lone } from './missions/chief.js';
import { flora, makeRoom } from './flora.js';
import { Herds } from './herds.js';
import { region, waysOf } from './regions.js'; import { Trodden } from './tallgrass.js'; import { lock } from './liftgate.js'; import { PART, STORES } from './single.js';
import { ownLand, settle as settleOwn } from './ownmap.js';
import { level, ease, inSight, outdoors, outfit, homestead, unveil } from './levels.js';
import { groundOf, fits } from './gathering.js';
import { tally, joined, trained, aged, traded, raised, gone, count } from './tally.js';
import { FAR, herds as country, held, stray } from './bigland.js';
import * as orders from './orders.js';
import * as room from './room.js';
import * as giant from './bigsiege.js';

const WATCH_CALM = 40; // seconds without an enemy in sight before a watchtower calls again
const CELL = 3; // spatial hash cell size in tiles
const QUEUE_MAX = 20, FIRE = 1 / 3, MENDED = 0.5; // below this part of its strength a tower is left by its archers, above that they go up again
const SOLID = new Set(['well', 'cart', 'pillar', 'pavilion_g']); // the sights of js/flora.js that stand in the way

// which tree pictures a forest is made of: sal (0, 4), neem (9), ashoka (13), palmyra palm (2), mango (3). Never banyan, pipal or khejri: nobody cuts those (js/flora.js, sacred)
const TREES = [0, 4, 9, 13, 2, 0, 4, 9, 13, 2, 3];


const CHASE = 13; // so many steps the guards of the town run after somebody who is going away
const MATES = 12; // so far the comrades of a man who is struck come to help him (open matches)
const STAGES = 8; // so many places on the way to a gathering point at most
const HELP = 46; // the same for villagers at work in the woods and at the rocks round the town: whoever has nothing to do comes to help them
const TOWN = 34; // so far from the hall reaches the town that idle soldiers guard in an open match
const WARD = 7; // so many steps who is told to defend goes from his place to meet an enemy
const ROAM = 10, STEP = 6; // steps a leader of the player goes from his place by himself; and his men, in a battle: whoever has no order goes no further after an enemy, and then back
export const WALK = 0.8; // everybody on land goes a little slower than the figures in js/data.js say (the owner's wish, 27 December: calmer steps); boats, carts and heavy engines as they were
export const PLENTY = 600; // so much of a good in store: whoever finds no more of it takes other work by himself; with less the player is called, for he has to decide where it shall come from
const BUSY = 5000; // so much is searched for ways in one step, counted in tiles (js/map.js work), before whoever is still to set out waits for the next one: a large troop sent off at once is spread over a few steps
const AXES = 4; // at least so much every blow of a hand weapon takes from the main house of an enemy camp: 35 spearmen break the strongest in under two minutes, 20 in three. Swordsmen were quick enough before
export class Game {
  static wide = 0.68; // men stand closer than when the reach of cannon balls and elephants (`splash`) was measured: the reach shrinks with it, so that a blow still meets as many of them
  static room = 0.72; // how far soldiers of one side stand apart, in parts of the sum of their `space` (js/data.js): shoulder to shoulder, as the owner wishes
  static roomOf(def) { return def.space * (def.space > 0.9 ? 1.1 : def.space > 0.55 ? 1.1 : Game.room); } // horses and elephants need the room their picture takes
  constructor({ seed = 1, difficulty = 'standard', mission = null, saved = null, age = 1, size = MAP_SIZE, herds = true, rules = (saved && saved.rules) || null, place = (saved && saved.place) || null, ownMap = (saved && saved.own) || null } = {}) { // rules: what was chosen in Single Player (js/single.js deal), or null // // place: the region of an open match (js/regions.js); null: the invented land
    this.beset = new Map(); // how many are upon each man, sword in hand (open matches only)
    this.volley = new Map(); // what one volley of all who aim at him would cost each man (open matches only)
    if (mission && !MISSIONS[mission]) throw new Error(`the battle ${mission} has not been fetched: await summon('${mission}') first`);
    this.mission = mission ? villageOf(MISSIONS[mission]) : null; // null: an open match. settle: a battle that opens with a village (js/missions/village.js)
    this.missionId = mission;
    this.seed = seed;
    this.rules = mission ? null : rules; this.difficulty = difficulty; this.began = age; // the age it started in
    this.rnd = mulberry32(saved ? saved.luck : seed * 7 + 3);
    if (this.mission) size = MAP_SIZE;
    if (ownMap && !this.mission) size = ownMap.size;
    this.map = new GameMap(size, seed, ownMap && !this.mission ? ownLand(ownMap) : this.mission ? this.mission.land : place && region(place, size, age, saved ? saved.land : 0, this.rules ? this.rules.names.length : 2, saved ? saved.bridges || [] : undefined), !!this.mission);
    size = this.map.size;
    const n = size * size;
    this.ents = [];
    this.byId = new Map();
    this.nextId = 1;
    this.projectiles = [];
    this.corpses = [];
    this.ruins = []; // what is left of destroyed buildings
    this.yards = []; // where they stood: the bare earth, the paving and the path stay, and the tall grass there lies flat
    this.events = []; // consumed by UI / audio each frame
    this.time = 0;
    this.over = null;
    const sides = this.sides = this.rules ? Math.max(2, Math.min(this.rules.names.length, this.map.starts.length)) : 2, all = Array.from({ length: sides }, (_, id) => id), teams = this.rules && sides > 2 && this.rules.teams; // 2, or up to 4 in Single Player
    this.team = all.map((o) => (teams ? teams[o] : o)); this.against = all.map((o) => all.filter((v) => this.team[v] !== this.team[o])); this.fallen = all.map(() => false);
    if (new Set(this.team).size < sides) this.map.pals = all.map((o) => all.map((v) => v !== o && this.team[v] === this.team[o])); // friends open their gates to each other
    if (sides > 2) waysOf(this.map, sides);
    this.stats = all.map(() => ({ killed: 0, lost: 0, razed: 0, raised: 0 }));
    this.players = all.map((id) => ({
      id, age, res: Object.fromEntries(Object.entries(START_RES).map(([r, v]) => [r, v + (age - 1) * 150])), pop: 0, popCap: 0, market: stall(),
      explored: new Uint8Array(n), visible: new Uint8Array(n), got: { food: 0, wood: 0, stone: 0, iron: 0 }, // got: all that was ever brought in
    }));
    this.tally = tally(this); // for the page of statistics at the end
    if (this.rules && this.rules.rich) for (const p of this.players) for (const r in STORES.rich) p.res[r] += STORES.rich[r];
    if (!this.mission) ((this.rules && this.rules.names) || realmsOf(this.map.land, age)).slice(0, sides).forEach((name, n) => { this.players[n].realm = name; });
    this.gridW = Math.ceil(size / CELL);
    this.grid = Array.from({ length: this.gridW * this.gridW }, () => []); this.manned = []; // manned: the squares where somebody stands, in order; a wide land has ten thousand, and nearly all are empty
    this.fogT = 0; this.checkT = 0; this.herds = new Herds(this); this.trod = new Trodden(this.map); // where feet have laid the tall grass flat: only for the eye
    this.map.tanks(); for (const m of flora(this.map).marks) if (m.name === 'hut') this.map.setBlock(m.tx, m.ty, 2, 0, true); else if (SOLID.has(m.name) || m.holy) this.map.setBlock(Math.floor(m.x), Math.floor(m.y), 1, 0, true); // people walk round a well, and nobody builds on it
    level(this); // what the level gives the player for the whole match: js/levels.js
    if (saved) return; // js/save.js puts everything back
    for (const nd of this.map.nodes) if (!nd.far) { this.nextId += nd.skip || 0; this.addNode(nd.type, nd.i, nd.j); }
    this.nextId += this.map.skip || 0; this.plantFar(); country(this);
    if (this.mission) { this.mission.setup(this); if (!(this.task && this.task.village)) homestead(this, this.ents.filter((e) => e.type === 'villager' && e.owner === 0 && !e.dead && !e.fled).length); pitch(this); outdoors(this); }
    else this.map.starts.slice(0, sides).forEach((s, p) => {
      const hall = this.addBuilding('town', p, s.x - 2, s.y - 2, true);
      const spots = hall.plan ? [[4, -1], [4, 1], [-1, 4], [0, 4], [4, 4]] : [[3, -1], [3, 1], [-1, 3], [1, 3], [3, 3]]; // with a court: beside the right wing and before the gateway
      for (let k = 0; k < 4; k++) Object.assign(this.addUnit('villager', p, s.x + spots[k][0] + 0.5, s.y + spots[k][1] + 0.5), { dir: [0, 7, 3, 1][k] });
      const [i, j] = this.map.nearestPassable(s.x + spots[4][0], s.y + spots[4][1]) || [s.x + spots[4][0], s.y + spots[4][1]]; this.addUnit('spearman', p, i + 0.5, j + 0.5); // a fruit grove may stand there
      if (this.map.land.towns) this.map.land.towns[p].settle(this);
      outfit(this, p, s); // the mill, three more villagers, fruit, stone and gold near the hall: js/levels.js
    });
    if (this.map.land.own) settleOwn(this); // ready houses and walls of an own map
    ease(this, herds); if (!this.mission) inSight(this); // Easy: more in the stores and near the hall
    unveil(this);
    this.cleared = makeRoom(this.map, (m) => this.ents.some((e) => e.kind === 'unit' && m.x - e.x > -1.5 && m.y - e.y > -1.5 && m.x - e.x < 4 && m.y - e.y < 4)); // no crown before those who stand here from the start
    if (!this.mission && herds) this.herds.settle(); // deer and sheep, in open matches only
    if (!this.mission) { stock(this); this.lore(); trade.inns(this); } // shoals of fish: js/dock.js
    this.updateFog();
  }
  // What everybody in a town knows without having gone there: where the nearest gold rock and the nearest quarry are. The ground round each
  // (two tiles) and a thin line of the way there count as seen once. Open matches only; they stand a little further out than the hall sees.
  lore() {
    const N = this.map.size;
    this.players.forEach((p, n) => {
      const h = this.active.find((e) => e.type === 'town' && e.owner === n), ex = p.explored; if (!h || !ex) return;
      const know = (x, y, r) => { for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (this.map.inside(i, j) && Math.hypot(i + 0.5 - x, j + 0.5 - y) <= r + 0.5) ex[j * N + i] = 1; };
      for (const type of ['iron', 'stone']) {
        let best = null, bd = 1e9; for (const e of this.ents) if (e.kind === 'node' && e.type === type) { const d = Math.hypot(e.x - h.x, e.y - h.y); if (d < bd) { bd = d; best = e; } }
        if (!best) continue;
        know(best.x, best.y, 2); for (let s = 0; s <= bd; s += 0.5) know(h.x + (best.x - h.x) * s / bd, h.y + (best.y - h.y) * s / bd, 0.4);
      }
    });
  }

  // ------------------------------------------------------------ who stands with whom
  // Would these two fight each other? Beasts and trees (-1) are nobody's friend, as ever.
  foe(a, b) { return a !== b && (a < 0 || b < 0 || this.team[a] !== this.team[b]); }
  // The kingdom that side o marches against: with several, the next one round the table that still stands, so that nobody has everybody against him; in two teams the enemies are shared out.
  rival(o) {
    if (this.sides === 2) return 1 - o; const foes = this.against[o].filter((v) => !this.fallen[v]); if (foes.length < 2) return foes.length ? foes[0] : this.against[o][0];
    if (this.against[o].length === this.sides - 1) return foes.find((v) => v > o) ?? foes[0];
    return foes[this.team.slice(0, o).filter((t) => t === this.team[o]).length % foes.length];
  }

  // ------------------------------------------------------------ entity creation
  // Everything but trees and rocks, in the order of `ents`: a large land has thousands of those, and most loops do not want them. Made anew when the list has changed.
  get active() {
    if (this.actOf !== this.ents || this.actLen !== this.ents.length) { this.actOf = this.ents; this.actLen = this.ents.length; this.act = this.ents.filter((e) => e.kind !== 'node'); }
    return this.act;
  }
  add(e) {
    e.id = this.nextId++;
    e.dead = false;
    this.ents.push(e);
    this.byId.set(e.id, e);
    return e;
  }
  // The trees and rocks of the wide country round a battle (js/bigland.js). They have numbers of their own, so that everything on the field keeps the number it always had. but: these not.
  plantFar(but = new Set()) {
    const was = this.nextId; let n = FAR; for (const nd of this.map.nodes) if (nd.far) { this.nextId = n++; if (!but.has(this.nextId)) this.addNode(nd.type, nd.i, nd.j).far = 1; } this.nextId = was;
  }
  addNode(type, i, j) {
    const def = NODES[type], v = this.map.variant[this.map.idx(i, j)];
    const e = this.add({
      kind: 'node', type, def, res: def.res, amount: def.amount, owner: -1,
      x: i + 0.5, y: j + 0.5, tx: i, ty: j, size: 1, variant: type === 'tree' ? TREES[v % TREES.length] : 0,
    });
    this.stand(e, true);
    return e;
  }
  // Marks the ground a building or tree stands on as taken, or free again.
  stand(e, on) {
    if (e.def.wet) return; // a shoal of fish: boats go over it
    const map = this.map, w = e.w || e.size, h = e.plan ? e.plan.length : e.h || e.size;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const x = e.tx + i, y = e.ty + j;
      if (e.plan && e.plan[j][i] !== '#') { if (e.plan[j][i] === '.') map.setOcc(x, y, 1, e.id, on); continue; } // the court of the Royal Hall: open ground, but the hall's
      if (e.def.walkable) { map.setOcc(x, y, 1, e.id, on); continue; }
      if (e.ajar && e.def.door.includes(i + j)) { map.setOcc(x, y, 1, e.id, on); continue; } // the gate of a fort that has given itself up stands open to everybody (js/missions/goon.js)
      map.setBlock(x, y, 1, e.id, on);
      if (e.kind === 'building' && map.inside(x, y)) map.side[map.idx(x, y)] = on ? e.owner + 1 + (e.lane || (e.built && !e.locked && e.def.door && e.def.door.includes(i + j)) ? 8 : 0) : 0; // lane: a barrier of felled trees, over which its own side climbs
    }
  }
  // The Royal Hall of a battle or of the start is given by the corner of the hall itself, as before it had a court: the court is laid out round it
  // if the ground is free, and otherwise this hall stands alone on its old plot (look 1: the old pictures).
  addBuilding(type, owner, tx, ty, built) {
    const def = BUILDINGS[type], alone = !!def.plan && built && (SABHA.alone.includes(this.missionId) || !this.canPlace(owner, type, tx - 1, ty, true, false)); if (def.plan && built && !alone) tx -= 1;
    const w = alone ? 4 : def.w || def.size, h = alone ? 4 : def.h || def.size, hp = owner < 0 ? def.hp : Math.round(hpOf(type, this.players[owner].age) * sturdy(this.players[owner], def)), cx = tx + w / 2, cy = ty + h / 2;
    if (built && (def.line || def.door)) { // the wall of a battle: the trees on its line go
      const gone = new Set(); for (let j = ty; j < ty + h; j++) for (let i = tx; i < tx + w; i++) { const n = this.map.inside(i, j) && this.byId.get(this.map.occ[this.map.idx(i, j)]); if (n && n.kind === 'node') { this.kill(n); this.byId.delete(n.id); gone.add(n); } }
      if (gone.size) this.ents = this.ents.filter((e) => !gone.has(e));
    }
    this.ruins = this.ruins.filter((r) => Math.abs(r.x - cx) >= (w + (r.w || r.size)) / 2 || Math.abs(r.y - cy) >= (h + (r.h || r.size)) / 2); // cleared for the new building
    const e = this.add({
      kind: 'building', type, def, owner, tx, ty, size: alone ? 4 : def.size, x: cx, y: cy,
      hp: built ? hp : 1, maxHp: hp, built: !!built, progress: built ? 1 : 0,
      queue: [], rally: null, cooldown: 0, amount: def.food ? fieldFood(this.players[owner], def.food) : 0, res: def.food ? 'food' : null, worker: 0, seen: owner === 0,
    });
    if (def.w) { e.w = w; e.h = h; }
    if (def.plan) { e.look = alone ? 1 : 0; if (!alone) e.plan = def.plan; }
    if (def.sacred) { e.style = this.players[owner].age; e.count = def.count; } // stays as it was begun, whatever age follows
    if (def.wharf) e.look = Math.max(0, facing(this.map, tx, ty)); // which way it looks out over the water
    this.stand(e, true);
    if (owner < 0) e.style = 2; else if (built) this.recomputePopCap(owner);
    return e;
  }
  addUnit(type, owner, x, y) {
    const def = UNITS[type], hp = Math.round(def.hp * health(this.players[owner], def));
    const e = this.add({
      kind: 'unit', type, def, owner, x, y, px: x, py: y, hp, maxHp: hp,
      dir: (owner === 0 ? 5 : 1) + (def.cls === 'elephant' || def.cls === 'chariot' ? -1 : 0), anim: 'idle', animT: 0, order: null, path: null, pathI: 0, goal: null,
      cooldown: 0, carry: null, scanT: this.rnd() * 0.5, repathT: 0, swing: null,
      wx: 0, wy: 0, still: 0, bend: 0, slack: 0, veer: 0, ease: 0, since: 0, calm: 0, place: null, step: null, // how he goes among the others (separate, js/room.js): given to everybody at once, so that all are alike and quickly read
    });
    this.players[owner].pop += def.pop; joined(this, e);
    return e;
  }
  recomputePopCap(owner) {
    let cap = (!owner && this.task && this.task.village && this.task.village.room) || 0; // room: for the men who stand there at the start of a battle with a village
    for (const e of this.active) if (e.kind === 'building' && e.owner === owner && !e.fled && e.built && !e.dead) cap += this.houses(e);
    this.players[owner].popCap = Math.min(this.popMostOf(owner), cap);
  }
  // The most people a side can have. A battle keeps the 60 it was made for unless it says `most`. An open match: by the age, and all there can be with the Great Capital.
  popMostOf(owner) { const p = this.players[owner]; return this.mission ? this.mission.most || 60 : this.rules ? Math.round((this.rules.limit * PART[p.age]) / 5) * 5 : has(p, 'capital') ? POP_CAP : POP_AGE[p.age] || POP_CAP; }
  get popMost() { return this.popMostOf(0); }
  // How long one worker builds it, in seconds: n workers are n times as fast. The battles keep the times they were made with.
  timeOf(b) { return (this.mission && BATTLE_TIME[b.type]) || b.def.time; }
  // Who is at work on a building now, and how long it still takes them, in seconds (Infinity: nobody works). Also for mending.
  workers(b) { let n = 0; this.forUnitsNear(b.x, b.y, b.size / 2 + 2, (u) => { if (u.kind === 'unit' && u.owner === b.owner && !u.dead && u.anim === 'build' && u.order && u.order.t === 'build' && u.order.id === b.id) n++; }); return n; }
  timeLeft(b, n = this.workers(b)) { const all = this.timeOf(b); return n ? (b.built ? (1 - b.hp / b.maxHp) * all * 1.5 : (1 - b.progress) * all) / n : Infinity; }
  houses(b) { return this.mission ? b.def.pop || 0 : popOf(b.type, this.players[b.owner].age); } // how many people this building has room for

  // ------------------------------------------------------------ queries
  // The hall itself within its court: there people bring what they carry, and there they go in.
  core(e) { return e.plan ? { kind: e.kind, def: e.def, tx: e.tx + 1, ty: e.ty, size: 4 } : e; }
  // Where people come out when no place is named: before the gateway of the court, or at the front corner.
  front(b) { return b.rally ? (b.rally.via ? b.rally.via[0] : b.rally) : b.plan ? { x: b.tx + 3, y: b.ty + 7 } : { x: b.x + b.size, y: b.y + b.size }; }
  rect(e) { return { tx: e.tx, ty: e.ty, size: e.size, w: e.w, h: e.h, walkable: e.kind === 'building' && e.def.walkable }; }
  dist(u, t) {
    if (t.kind === 'unit' && t.def.boat) return off(t, u.x, u.y) - (u.def.boat ? 0 : giant.hub(u.def));
    if (t.kind === 'unit') return Math.hypot(t.x - u.x, t.y - u.y) - giant.hub(u.def) - t.def.radius;
    const dx = Math.max(t.tx - u.x, 0, u.x - (t.tx + (t.w || t.size)));
    const dy = Math.max(t.ty - u.y, 0, u.y - (t.ty + (t.h || t.size)));
    return Math.hypot(dx, dy) - (u.kind === 'unit' ? giant.hub(u.def) : 0);
  }
  // How far somebody is from a building that shoots, counted from its walls and not from its middle: at the corner of the great hall archers stood outside a circle round its middle, and six of
  // them burnt it down with twenty people inside. And whoever sends arrows at a Royal Hall can be answered from its roofs, although his bow has learnt to carry farther. Guns still outrange it.
  wallward(b, v) {
    if (b.kind !== 'building' || v.kind !== 'unit') return Math.hypot(v.x - b.x, v.y - b.y);
    const d = this.dist(v, b), o = v.order; return Math.max(0, d - (b.type === 'town' && v.def.projectile === 'arrow' && o && o.t === 'attack' && o.id === b.id && d <= range(this.players[v.owner], v.def) + 0.3 ? 2.2 : 0)) + b.size / 2;
  }
  forUnitsNear(x, y, r, fn) {
    const c0 = Math.max(0, Math.floor((x - r) / CELL)), c1 = Math.min(this.gridW - 1, Math.floor((x + r) / CELL));
    const r0 = Math.max(0, Math.floor((y - r) / CELL)), r1 = Math.min(this.gridW - 1, Math.floor((y + r) / CELL));
    for (let gy = r0; gy <= r1; gy++) for (let gx = c0; gx <= c1; gx++) {
      const cell = this.grid[gy * this.gridW + gx];
      for (let n = 0; n < cell.length; n++) fn(cell[n]);
    }
  }
  shortest(u) { return this.mission ? 0 : u.def.near || 0; } // stone throwers and cannon cannot hit who stands closer than this; in open matches only, no battle changes
  findEnemyNear(e, range, unitsOnly) {
    let best = null, bd = 1e9; const least = this.shortest(e);
    const cx = e.x, cy = e.y;
    this.forUnitsNear(cx, cy, range + (e.kind === 'building' ? 4 : 1), (v) => {
      if (!this.foe(v.owner, e.owner) || v.dead || v.fled || v.def.caravan || (v.behind && e.owner === 0) || ((v.def.boat || v.swim || e.def.boat) && !reaches(e, v, e.def.range))) return;
      const d = this.wallward(e, v); if (least && this.dist(e, v) < least) return;
      if (d <= range && d + (v.def.sheds && e.def.projectile && e.def.projectile !== 'ball' ? 5 : 0) < bd) { bd = d + (v.def.sheds && e.def.projectile && e.def.projectile !== 'ball' ? 5 : 0); best = v; } // arrows are not wasted on a ram's roof while anybody else is near
    });
    if (best || unitsOnly) return best;
    for (const b of this.active) {
      if (b.kind !== 'building' || b.dead || !this.foe(b.owner, e.owner) || b.def.passive || b.fled) continue;
      const d = Math.hypot(b.x - cx, b.y - cy) - b.size / 2; if (least && this.dist(e, b) < least) continue;
      if (d <= range && d + (b.def.lowly ? 99 : 0) < bd) { bd = d + (b.def.lowly ? 99 : 0); best = b; } // a watchtower last of all
    }
    return best;
  }
  findNode(x, y, res, maxD, forUnit) {
    let best = null, bd = maxD;
    for (const e of this.ents) {
      if (e.dead || e.res !== res || (e.far && forUnit && forUnit.owner === 1 && this.mission && this.map.onField(Math.floor(x), Math.floor(y)))) continue; // the enemy's people of a battle work on its field, not out in the country
      if (e.kind === 'building') {
        if (!forUnit || e.owner !== forUnit.owner || !e.built) continue;
        if (e.worker && e.worker !== forUnit.id && this.farmBusy(e)) continue;
      }
      const d = Math.hypot(e.x - x, e.y - y);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }
  farmBusy(farm) {
    const w = this.byId.get(farm.worker);
    return !!(w && !w.dead && w.order && (w.order.id === farm.id || (w.order.then && w.order.then.id === farm.id)));
  }
  nearestDropsite(u) {
    const q = u.order && u.order.to && this.byId.get(u.order.to); if (q && !q.dead && q.built && q.owner === u.owner && takes(q.def, u.carry && u.carry.res)) return q; // the one the player has pointed at
    let best = null, bd = 1e9;
    for (const b of this.active) {
      if (b.kind !== 'building' || b.dead || b.owner !== u.owner || !b.built || !takes(b.def, u.carry && u.carry.res)) continue;
      const d = Math.hypot(b.x - u.x, b.y - u.y);
      if (d < bd) { bd = d; best = b; }
    }
    return best;
  }
  // What a building costs this side now: a kingdom without a Royal Hall gets its new one cheaper (open matches).
  costFor(owner, type) { return type === 'town' && this.homes() && !this.active.some((e) => e.type === 'town' && e.owner === owner && !e.dead) ? NEW_HALL : costOf(type, this.players[owner].age); }
  homes() { return !this.mission || (!!this.task?.village && !this.mission.nobuild); } // may a fallen Royal Hall be built again here?
  canAfford(owner, cost) {
    const r = this.players[owner].res;
    for (const k in cost) if (r[k] < cost[k]) return false;
    return true;
  }
  missing(owner, cost) {
    const r = this.players[owner].res;
    for (const k in cost) if (r[k] < cost[k]) return k;
    return null;
  }
  pay(owner, cost, sign = -1) {
    const r = this.players[owner].res;
    for (const k in cost) r[k] += sign * cost[k];
  }
  canPlace(owner, type, tx, ty, unseen = false, alone = unseen) { // alone: the Royal Hall without its court, on its old plot. A battle that is laid out (unseen) names the corner of the hall itself, see addBuilding
    if (alone && BUILDINGS[type].plan) { for (let j = ty; j < ty + 4; j++) for (let i = tx; i < tx + 4; i++) if (!this.tileFree(owner, BUILDINGS[type], i, j, unseen)) return false; return true; }
    const def = BUILDINGS[type], w = def.w || def.size, h = def.plan ? def.plan.length : def.h || def.size; if (def.wharf) return !yardBar(this, owner, tx, ty);
    if (owner === 0 && !unseen && (this.heapNear(tx, ty, w, h) || this.quietNear(tx, ty, w, h))) return false;
    for (let j = ty; j < ty + h; j++) for (let i = tx; i < tx + w; i++) if (!(def.plan && def.plan[j - ty][i - tx] === ' ') && !this.tileFree(owner, def, i, j, unseen)) return false;
    return true;
  }
  // A battle with heaps of stones (Purandar): nothing is built round them, or it would hide them and take the clicks.
  heapNear(tx, ty, w, h) { return !!this.task?.heaps && [].concat(this.task.heaps).some((id) => { const b = this.byId.get(id); return b && !b.dead && b.type === 'stoneheap' && b.x > tx - 3 && b.x < tx + w + 3 && b.y > ty - 3 && b.y < ty + h + 3; }); }
  // Places a battle needs open (task.hearing: Ahmadnagar, where one listens at the ground): a house on them would shut the listener out.
  quietNear(tx, ty, w, h) { return !!this.task?.hearing && this.task.hearing.some((q) => Math.hypot(q.x - Math.max(tx, Math.min(tx + w, q.x)), q.y - Math.max(ty, Math.min(ty + h, q.y))) < q.r); }
  // In words, for the player: what stands in the way of a building here.
  whyNot(owner, type, tx, ty, told) { // told: unseen ground whose nature is plain, since all round it is seen (js/render.js round)
    const def = BUILDINGS[type], map = this.map, w = def.w || def.size, h = def.plan ? def.plan.length : def.h || def.size, bad = new Set(); if (def.wharf) return yardBar(this, owner, tx, ty) || 'Nobody can build there'; if (this.heapNear(tx, ty, w, h)) return 'Keep the ground round the heap of stones free'; if (owner === 0 && this.quietNear(tx, ty, w, h)) return 'Keep this place free. Somebody must listen at the ground here';
    for (let j = ty; j < ty + h; j++) for (let i = tx; i < tx + w; i++) {
      if ((def.plan && def.plan[j - ty][i - tx] === ' ') || this.tileFree(owner, def, i, j)) continue;
      const e = map.inside(i, j) && this.byId.get(map.occ[map.idx(i, j)]);
      bad.add(!map.inside(i, j) ? 'The land ends here' : owner === 0 && !this.players[0].explored[map.idx(i, j)] && !(told && told[map.idx(i, j)]) ? 'Nobody has been there yet. Send somebody to look first' : map.deck && map.deck[map.idx(i, j)] ? 'The bridge must stay open' : map.terrain[map.idx(i, j)] >= T_WATER ? 'Nobody can build on water'
        : !e ? 'The ground is not free here. Try a little beside it' : e.kind === 'building' ? 'Another building stands there' : e.type === 'tree' ? 'Trees stand in the way' : e.type === 'berry' ? 'A fruit grove stands in the way' : 'Rocks stand in the way');
    }
    return [...bad][0] || 'Nobody can build there';
  }
  // Does only something stand here that chance has put there: a tree, a rock, an old well? It gives way when a battle is laid out (unseen): the well always, a tree or rock (wood) only for walls and gates.
  loose(i, j, wood) {
    const map = this.map; if (!map.inside(i, j)) return false; const k = map.idx(i, j), e = this.byId.get(map.occ[k]);
    return map.terrain[k] !== T_WATER && map.terrain[k] !== T_FORD && !(map.deck && map.deck[k]) && !map.tank.has(k) && !(map.steep && map.steep[k]) && (e ? wood && e.kind === 'node' : !map.occ[k]);
  }
  tileFree(owner, def, i, j, unseen) {
    const map = this.map;
    if (!map.areaFree(i, j, 1) && !this.under(owner, def, i, j) && !(unseen && this.loose(i, j, def.line || def.door))) return false;
    if (owner === 0 && !unseen && !this.players[0].explored[map.idx(i, j)]) return false;
    if (def.passive && !unseen) { // nobody is walled in on the spot he stands on
      let foe = false;
      this.forUnitsNear(i + 0.5, j + 0.5, 1, (v) => { if (v.owner !== owner && !v.dead && Math.floor(v.x) === i && Math.floor(v.y) === j) foe = true; });
      if (foe) return false;
    }
    return true;
  }
  // The own piece on this tile whose place a new gate or wall may take: a gate goes into any wall, a bamboo gate only into a bamboo fence, and a wall is laid over a fence. Or null.
  under(owner, def, i, j) { const e = (def.door || def.line) && this.map.inside(i, j) ? this.wallAt(i, j, owner, true) : null; return e && (def.soft ? def.door && e.def.soft : def.door || e.def.soft) ? e : null; }
  // the piece of wall or gate of this side on a tile, or null
  wallAt(i, j, owner, plain) {
    if (!this.map.inside(i, j)) return null;
    const e = this.byId.get(this.map.occ[this.map.idx(i, j)]);
    return e && !e.dead && e.kind === 'building' && e.owner === owner && (e.def.line || (!plain && e.def.door)) ? e : null;
  }
  // A row of wall between two tiles: straight along the map, or with one corner. Tiles that cannot be built on are left out.
  wallLine(owner, a, b, type = 'wall') {
    const dx = Math.abs(b[0] - a[0]), dy = Math.abs(b[1] - a[1]), out = [], sx = Math.sign(b[0] - a[0]), sy = Math.sign(b[1] - a[1]), def = BUILDINGS[type];
    const add = (i, j) => { const has = !!this.wallAt(i, j, owner) && !this.under(owner, def, i, j); out.push({ i, j, has, ok: !has && this.tileFree(owner, def, i, j) }); };
    let i = a[0], j = a[1]; add(i, j);
    const alongX = () => { while (i !== b[0]) { i += sx; add(i, j); } }, alongY = () => { while (j !== b[1]) { j += sy; add(i, j); } };
    if (dx >= dy) { alongX(); alongY(); } else { alongY(); alongX(); }
    const n = out.filter((t) => t.ok).length, one = costOf(type, this.players[owner].age), cost = {};
    for (const k in one) cost[k] = one[k] * n;
    return { tiles: out, n, cost };
  }
  placeLine(owner, a, b, builders, type = 'wall') {
    if (ageOf(BUILDINGS[type], this.mission) > this.players[owner].age) return 'Needs the ' + AGES[ageOf(BUILDINGS[type], this.mission)].name;
    const bar = barred(this, owner, type); if (bar) return bar; const line = this.wallLine(owner, a, b, type);
    if (!line.n) return 'Cannot build there';
    const miss = this.missing(owner, line.cost);
    if (miss) return 'Not enough ' + resWord(miss);
    this.pay(owner, line.cost);
    const row = line.tiles.filter((t) => t.ok).map((t) => { this.lift(owner, type, t.i, t.j); return this.addBuilding(type, owner, t.i, t.j, false); }), crew = (builders || []).filter((u) => u.type === 'villager');
    // the builders spread along the row, and each then goes on to the nearest piece that is not finished
    crew.forEach((u, n) => this.cmdBuild([u], row[Math.min(row.length - 1, Math.floor(((n + 0.5) * row.length) / crew.length))]));
    this.stepAside(row);
    return row;
  }
  // what a new gate or wall takes the place of goes
  lift(owner, type, tx, ty) { const def = BUILDINGS[type]; for (let j = 0; j < (def.h || 1); j++) for (let i = 0; i < (def.w || 1); i++) { const w = this.under(owner, def, tx + i, ty + j); if (w) { w.dead = true; this.stand(w, false); } } }
  // people standing idle or at work where something is going to be built walk off it, and then go on with what they did
  stepAside(blds) {
    const ids = new Set(blds.map((b) => b.id));
    for (const u of this.active) {
      if (u.kind !== 'unit' || u.dead || u.housed || (u.order && u.anim === 'walk') || !this.map.inside(Math.floor(u.x), Math.floor(u.y)) || !ids.has(this.map.occ[this.map.idx(Math.floor(u.x), Math.floor(u.y))])) continue;
      this.outside(u);
    }
  }
  // Out of a place where something is being built. Returns true if he has to go.
  outside(u) {
    const i = Math.floor(u.x), j = Math.floor(u.y), at = u.order;
    if (this.map.passable(i, j, via(u)) || (at && !['gather', 'build', 'wait'].includes(at.t))) return false; // wait: a guard or a lord who was told to stand and wait would be walled in
    const p = this.map.nearestPassable(i, j, 6, u.def.boat ? via(u) : -1);
    if (!p) return false;
    this.cmdMove([u], p[0] + 0.5, p[1] + 0.5);
    if (at) u.order.then = at;
    return true;
  }
  wonderOf(owner) { return this.active.find((e) => e.kind === 'building' && e.def.sacred && e.owner === owner && !e.dead); }

  // ------------------------------------------------------------ commands
  // add: only after what they are told already has been done (a way in several stages)
  // together: nobody runs ahead, all march at the pace of the slowest
  heeds(units) { return this.calling || !this.task?.foe?.alarm ? units : units.filter((u) => !u.called); } // soldiers who were called back to their camp take no orders from the battle until it is safe (js/missions/foecamp.js)
  cmdMove(units, x, y, attackMove, add, together) {
    units = this.heeds(units); if (!units.length) return;
    if (this.mission && this.mission.aim) units = units.filter((u) => !this.mission.aim(this, u, x, y)); // a stone thrower that is aimed at a place instead of sent there
    if (this.map.core) { const at = held(this, units, x, y); if (at) [x, y] = at; }
    const wet = units.filter((u) => u.def.boat); if (wet.length && wet.length < units.length) { for (const l of [wet, units.filter((u) => !u.def.boat)]) this.cmdMove(l, x, y, attackMove, add, together); return; } // boats and men: each kind goes where it can
    const pace = together && units.length > 1 ? Math.min(...units.map((u) => this.quick(u))) : undefined;
    const spots = units.length > 1 ? this.formation(x, y, units) : null;
    if (wet.length) { const trip = Math.round(this.time * 30) * 1000 + (this.trips = ((this.trips || 0) + 1) % 1000); for (const u of wet) u.trip = trip; } // boats sent off together may change places among themselves
    units.forEach((u) => {
      let s = (spots && spots.get(u)) || { x, y }; if (spots && this.map.core) { const at = held(this, [u], s.x, s.y); if (at) s = { ...s, x: at[0], y: at[1] }; }
      let last = add && u.order; if (last && last.t === 'attack' && last.resume) last = last.resume;
      while (last && last.then) last = last.then;
      if (last && (last.t === 'move' || last.t === 'amove')) { last.then = { t: attackMove ? 'amove' : 'move', x: s.x, y: s.y, pace, look: s.look }; return; }
      u.order = { t: attackMove ? 'amove' : 'move', x: s.x, y: s.y }; if (pace) u.order.pace = pace; if (s.look !== undefined) u.order.look = s.look;
      if (u.def.boat && u.guests && u.guests.length && this.map.dry(x, y)) u.order.then = { t: 'land', x, y }; // sent to a place on land: his men go ashore there
      if (this.map.work > BUSY) u.path = null; else this.pathTo(u, { x: s.x, y: s.y });
    });
  }
  // SEVERAL ORDERS, ONE AFTER THE OTHER (Shift and the right button). Each man keeps his own list: { x, y, amove } a place, { id, does } somebody or something, does: hit, work, in, go.
  // Is he busy with something that has an end? Work in the wood or a field, guard and patrol have none: there the next order begins at once.
  busy(u) { const o = u.order; return !!(u.todo && u.todo.length) || (!!o && !o.auto && !o.round && ['move', 'amove', 'form', 'attack', 'build', 'enter'].includes(o.t)); }
  cmdThen(units, q) {
    units = this.heeds(units); if (!units.length) return; const spots = q.id === undefined && units.length > 1 ? this.formation(q.x, q.y, units) : null;
    for (const u of units) { const l = u.todo ||= []; if (l.length && l[l.length - 1].does === 'work' && this.byId.get(l[l.length - 1].id)?.kind !== 'building') l.pop(); if (l.length > 19) continue; const s = spots && spots.get(u); l.push(s ? { ...q, x: s.x, y: s.y } : { ...q }); }
  }
  nextTodo(u) {
    const q = u.todo.shift(); if (!u.todo.length) delete u.todo; u.path = null; u.stay = null;
    if (q.id === undefined) { this.cmdMove([u], q.x, q.y, q.amove && u.def.atk > 0 && u.type !== 'villager'); return; }
    const t = this.byId.get(q.id); if (!t || t.dead || t.housed) return; // gone meanwhile: the next one
    if (q.does === 'hit') { if (this.foe(t.owner, u.owner)) this.cmdAttack([u], t); }
    else if (q.does === 'work') { if (t.kind === 'building' && (!t.built || t.hp < t.maxHp)) this.cmdBuild([u], t); else if (t.kind !== 'building' || t.type === 'farm') this.cmdGather([u], t); }
    else if (q.does === 'in') this.cmdEnter([u], t);
    else this.cmdMove([u], t.x, t.y, false);
  }
  // Does he go alone, ahead of those who were sent to the same place with him?
  ahead(u, o) {
    let some = false; const mine = Math.hypot(u.x - o.x, u.y - o.y);
    for (const e of this.active) {
      if (e === u || e.kind !== 'unit' || e.owner !== u.owner || e.dead || e.housed || e.def.cls === 'gun' || e.type === 'villager') continue; const q = e.order && (e.order.resume || e.order); if (!q || (q.t !== 'amove' && q.t !== 'attack') || Math.hypot((q.x ?? 1e9) - o.x, (q.y ?? 1e9) - o.y) > 9) continue;
      const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < 7 || Math.hypot(e.x - o.x, e.y - o.y) < mine) return false; some = true;
    }
    return some;
  }
  quick(u) { return u.def.speed * stride(this.players[u.owner], u.def) * (u.def.boat || u.def.speed < 1.4 ? 1 : WALK); } // on open ground, with what has been studied (js/vidya.js)
  speedOf(u) { return (u.order && u.order.pace) || this.quick(u); }
  // The orders of js/orders.js: a march in formation, the formation itself, guarding, a patrol, the pace of a march, lying in wait. Only the player's hand gives them; battles and the computer use cmdMove as ever.
  cmdMarch(units, x, y, opt) { return orders.march(this, units, x, y, opt); }
  cmdForm(units, kind) { orders.form(this, units, kind); }
  cmdGuard(units, target) { orders.guard(this, units, target); }
  cmdPatrol(units, pts, add) { orders.patrol(this, units, pts, add); }
  cmdPace(units, rush) { orders.pace(this, units, rush); }
  cmdLie(units, on) { orders.lie(this, units, on); }
  // Where each of a troop is to stand: in rows with gaps, face to the way they came along, the middle of the troop on the spot that was pointed at.
  // Men on foot in front, elephants, chariots and horsemen behind them, then archers and guns; a row holds men of one kind, unless only a few are left of it.
  // Only ground that can be reached from that spot is used, and not much farther round than straight: nobody stands behind a wall or across a river. Gives a map: unit -> { x, y, look }.
  formation(x, y, units) {
    const n = units.length, map = this.map, out = new Map(), own = via(units[0]), mx = units.reduce((a, u) => a + u.x, 0) / n, my = units.reduce((a, u) => a + u.y, 0) / n;
    const at = map.nearestPassable(Math.floor(x), Math.floor(y), 12, own); if (!at) return out;
    let fx = x - mx, fy = y - my, far = Math.hypot(fx, fy);
    if (far < 1.5) { const u = units[0]; fx = Math.cos(u.dir * Math.PI / 4); fy = Math.sin(u.dir * Math.PI / 4); far = 1; } // on the spot: as they look now
    const q = Math.round(Math.atan2(fy, fx) / (Math.PI / 4)) * Math.PI / 4, look = ((Math.round(q / (Math.PI / 4)) % 8) + 8) % 8; fx = Math.cos(q); fy = Math.sin(q); // one of the eight ways a man can look
    const rank = (u) => ({ inf: 0, villager: 0, elephant: 1, chariot: 2, cav: 2, archer: 3, gun: u.def.front ? (u.def.great ? 1.5 : 1) : 4 }[u.def.cls] ?? 2), side = (u) => (u.y - my) * fx - (u.x - mx) * fy, tall = (Math.abs(fx + fy) / 1.415) ** 2, more = 1 + 0.15 * tall, gap = (u) => u.def.boat ? u.def.beam * 1.2 : Math.max(0.64, u.def.space * 1.55, u.def.space > 0.55 ? u.def.space * 2.3 : 0) * (1.15 - 0.15 * tall); // one behind the other on the screen they need more room to be seen, whichever way they look: more, between the rows
    const line = [...units].sort((a, b) => rank(a) - rank(b) || gap(b) - gap(a) || a.id - b.id), all = line.reduce((a, u) => a + (u.def.boat ? u.def.long * u.def.beam * 1.5 : gap(u) * more), 0), wide = Math.max(3.2, Math.min(17, Math.sqrt(line.reduce((a, u) => a + gap(u) ** 2, 0) * 2.4))); // broader than deep
    // the ground round the spot, by steps from it
    const R = Math.ceil(wide / 2 + Math.sqrt(all) + 6), W = 2 * R + 1, steps = new Int16Array(W * W).fill(-1), row = [R * W + R]; steps[row[0]] = 0;
    for (let k = 0; k < row.length; k++) { const c = row[k], a = c % W, b = (c - a) / W; for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = a + i, v = b + j; if (u < 0 || v < 0 || u >= W || v >= W || steps[v * W + u] >= 0 || !map.passable(at[0] - R + u, at[1] - R + v, own)) continue; steps[v * W + u] = steps[c] + 1; row.push(v * W + u); } }
    const good = (px, py) => { const i = Math.floor(px) - at[0], j = Math.floor(py) - at[1]; if (Math.abs(i) > R || Math.abs(j) > R) return false; const s = steps[(j + R) * W + i + R]; return s >= 0 && s <= (Math.abs(i) + Math.abs(j)) * 1.4 + 4 && !this.gateAt(Math.floor(px), Math.floor(py)); };
    const cx = map.passable(Math.floor(x), Math.floor(y), own) ? x : at[0] + 0.5, cy = map.passable(Math.floor(x), Math.floor(y), own) ? y : at[1] + 0.5, rows = [];
    // first how it would be in the open, to know how deep the troop is; then again on the real ground
    const lay = (start, free) => {
      rows.length = 0; let back = start, k = 0;
      for (let r = 0; k < n && r < 60 && back < R * 1.4; r++) {
        const deep = line[k].def.boat ? line[k].def.long * 1.1 : gap(line[k]) * more / (1.15 - 0.15 * tall), men = []; let s = -wide / 2, last = null;
        while (k < n && s <= wide / 2 + 0.01) {
          const u = line[k], g = gap(u); if (last !== null && rank(u) !== last && men.length && ((n - k > 3 && s > -wide / 6) || u.def.great || men[0].u.def.great)) break; // the next kind begins a row of its own
          const p = s + g / 2, px = cx - fx * (back + deep / 2) - fy * p, py = cy - fy * (back + deep / 2) + fx * p; if (p + g / 2 > wide / 2 + 0.6) break;
          if (free || (good(px, py) && giant.roomy(this, u, px, py) && (!u.def.boat || lies(map, u.def, px, py, look)))) { men.push({ u, p, px, py }); last = rank(u); k++; s += g; } else s += 0.5;
        }
        if (men.length) rows.push(men);
        back += deep;
      }
      return [k, back];
    };
    const [, end] = lay(0, true), [got] = lay(-end / 2, false);
    for (const men of rows) { // a short row stands in the middle; whoever comes from the left stands on the left
      const off = men.length > 1 || rows.length > 1 ? -(men[0].p + men[men.length - 1].p) / 2 : -men[0].p, moved = men.map((m) => [m.px - fy * off, m.py + fx * off]), ok = moved.every(([a, b], k) => good(a, b) && giant.roomy(this, men[k].u, a, b) && (!men[k].u.def.boat || lies(map, men[k].u.def, a, b, look))), kinds = new Map();
      for (const m of men) { const g = gap(m.u); if (!kinds.has(g)) kinds.set(g, []); kinds.get(g).push(m.u); } // only men of the same breadth change places
      for (const l of kinds.values()) l.sort((a, b) => side(a) - side(b));
      men.forEach((m, k) => out.set(kinds.get(gap(m.u)).shift(), { x: ok ? moved[k][0] : m.px, y: ok ? moved[k][1] : m.py, look }));
    }
    if (got < n) { // too narrow for rows: the rest on any free ground, the nearest first
      const taken = [...out].map(([u, p]) => ({ x: p.x, y: p.y, r: Game.roomOf(u.def) })), rest = line.filter((u) => !out.has(u));
      for (const close of [0, 1]) for (const c of row) for (const [di, dj] of [[0.25, 0.25], [0.75, 0.75], [0.75, 0.25], [0.25, 0.75]]) { if (!rest.length) break; const a = c % W, px = at[0] - R + a + di, py = at[1] - R + (c - a) / W + dj; const q = Game.roomOf(rest[0].def); if (!close && !giant.roomy(this, rest[0], px, py)) continue; if (rest[0].def.boat && !close && !lies(map, rest[0].def, px, py, look)) continue; if (rest[0].def.boat ? taken.some((t) => Math.abs((t.x - px) * fx + (t.y - py) * fy) < rest[0].def.long * (close ? 0.8 : 1.05) && Math.abs((t.y - py) * fx - (t.x - px) * fy) < rest[0].def.beam * (close ? 0.9 : 1.1)) : taken.some((t) => Math.hypot(t.x - px, t.y - py) < (close && !rest[0].def.great ? Math.max(0.48, rest[0].def.space * 1.1) : (q + t.r) * (close ? 0.85 : 1)))) continue; taken.push({ x: px, y: py, r: q }); out.set(rest.shift(), { x: px, y: py, look }); }
    }
    return out;
  }
  gateAt(i, j) { const e = this.byId.get(this.map.occ[this.map.idx(i, j)]); return !!(e && !e.dead && e.kind === 'building' && e.def.door); }
  cmdAttack(units, target) {
    units = this.heeds(units);
    if (target.kind !== 'unit' && target.kind !== 'building') return; // no animal is ever attacked by an army
    if (target.def.caravan) { const men = units.filter((u) => u.def.atk > 0 && u.def.cls !== 'villager' && !u.def.walls); for (const u of men) { u.order = { t: 'rob', id: target.id, x: u.x, y: u.y }; u.path = null; } return; } // js/trade.js: its goods are taken, nobody is struck
    if (target.def.sacred || target.def.unarmed || target.def.inn) { this.cmdMove(units, target.x, target.y, true); return; } // it cannot be harmed, only surrounded
    if (target.fled && target.owner !== units[0]?.owner) { this.cmdMove(units, target.x, target.y, target.prize === 2); return; } // it cannot be struck: the men go and stand beside it (tents burn that way, js/missions/shivaji_hills.js)
    if (target.kind === 'building' && target.def.atk > 0 && target.built && units.some((u) => u.def.cls === 'villager')) { // villagers do not run under the arrows of a tower or hall: they would die there without a word
      units = units.filter((u) => u.def.cls !== 'villager'); if (target.owner !== 0 && !(this.time < this.shyT)) { this.shyT = this.time + 8; this.events.push({ type: 'say', text: `Villagers will not attack the ${target.def.name}: it shoots. Send soldiers.`, bad: false }); } if (!units.length) return;
    }
    if (target.behind && units[0]?.owner === 0) { this.cmdMove(units, target.x, target.y, true); return; } // his guard stands around him (behind, set by the battle): the men beat the guard on the way to him
    if (target.kind !== 'building') { const rams = units.filter((u) => u.def.walls); if (rams.length) { this.cmdMove(rams, target.x, target.y, true); units = units.filter((u) => !u.def.walls); if (!units.length) return; } } // a ram strikes only buildings
    const bare = units.filter((u) => !(u.def.atk > 0)); if (bare.length) { const docs = bare.filter((u) => u.def.heals), rest = bare.filter((u) => !u.def.heals); for (const u of docs) { const d = Math.hypot(target.x - u.x, target.y - u.y), k = Math.max(0, d - 6) / (d || 1); if (k) this.cmdMove([u], u.x + (target.x - u.x) * k, u.y + (target.y - u.y) * k, true); } if (rest.length) this.cmdMove(rest, target.x, target.y, false); units = units.filter((u) => u.def.atk > 0); } // who carries no weapon walks there and does not strike
    for (const u of units) { if (this.mission && this.mission.aim && this.mission.aim(this, u, target.x, target.y)) continue; if (u.vain) { if (u.owner && u.vain.id === target.id && this.time < u.vain.t) continue; delete u.vain; } u.order = { t: 'attack', id: target.id }; u.path = null; u.repathT = 0; }
  }
  cmdGather(units, node) {
    if (node.def?.wet) { cmdFish(this, units, node); return; }
    const beast = this.herds.fair(node) && node.def.family; // the only animals people may take
    if (!beast && node.kind !== 'node' && node.kind !== 'building') return;
    for (const u of units) {
      if (u.type !== 'villager') continue;
      u.order = beast ? { t: 'gather', id: node.id, res: 'food', x: node.x, y: node.y, beast } : { t: 'gather', id: node.id, res: node.res, x: node.x, y: node.y };
      u.path = null;
    }
  }
  cmdBuild(units, b) {
    for (const u of units) {
      if (u.type !== 'villager') continue;
      const o = u.order, was = !o || u.owner !== 0 ? null : o.t === 'gather' ? o : o.t === 'return' || o.t === 'build' ? o.then : null; // the player's villagers go back to it afterwards
      u.order = { t: 'build', id: b.id, then: was || null };
      u.path = null;
    }
  }
  // ------------------------------------------------------------ shelter: people on foot inside a hall, a tower or a house
  // Those inside are in b.guests: nobody sees, meets or strikes them, and they still count among the people. In an open match they are nowhere else (housed: true).
  // The battles look for their people in g.ents, and so does everything that asks for a leader: there those inside, and every leader, stay on the list with the number of
  // their house (housed: 17), so nobody ever thinks that they have fallen or gone. They stand on no square of the grid, so nobody meets them; who is after them goes for the house.
  // A leader who rides leaves the horse or the elephant at the door.
  walksIn(u, b) { if (b && b.def.boat) return boards(u, b); return (!!u.def.hero || ['villager', 'inf', 'archer'].includes(u.def.cls)) && !u.fled && !u.swim && !u.climb && !u.def.boat; }
  shelters(b) { if (b.def.boat) return !b.dead; return b.kind === 'building' && !!b.def.room && b.built && !b.dead && !b.fled; } // fled: a house of the story, that only stands there
  stays(u) { return !!this.mission || !!u.def.hero; }
  // Who is inside and still on the list: gets well there (updateBuilding), and comes out when an order reaches him, when the battle takes him away or sets him elsewhere, or when the house is no more.
  indoors(u) {
    if (u.order && (u.order.auto || u.order.own)) u.order = null; // only a real order: not what somebody does by himself, nor the waiting while a village is built (js/missions/village.js)
    const b = this.byId.get(u.housed), o = u.order, moved = Math.hypot(u.x - u.px, u.y - u.py) > 0.01;
    if (b && !b.dead && this.shelters(b) && b.owner === u.owner && !o && !u.fled && !moved) return;
    if (b && !b.dead && !moved) { this.cmdOut(b, (v) => v === u); if (o) u.order = o; }
    else { if (b && b.guests) b.guests = b.guests.filter((v) => v !== u); delete u.housed; delete u.then; delete u.bell; }
  }
  // The nearest hall, tower or house with a free place; a house, from which nobody shoots, only when it is clearly nearer. going: how many are on their way to each already.
  shelterFor(u, going = null, far = 1e9) {
    let best = null, bd = 1e9;
    for (const b of this.active) {
      if (b.owner !== u.owner || b.def.boat || b.quit !== undefined || !this.shelters(b) || (b.guests ? b.guests.length : 0) + ((going && going.get(b.id)) || 0) >= b.def.room) continue;
      const d = this.dist(u, b); if (d < far && d + (b.def.atk ? 0 : 4) < bd) { bd = d + (b.def.atk ? 0 : 4); best = b; }
    }
    return best;
  }
  // Go in: to b, or each to the nearest place that is free. bell: they go back to their work when it is over. Returns how many went.
  cmdEnter(units, b = null, bell = false) {
    if (b && b.def.boat) return board(this, units, b);
    const going = new Map(); let n = 0;
    for (const e of this.active) if (e.kind === 'unit' && e.order && e.order.t === 'enter' && !units.includes(e)) going.set(e.order.id, (going.get(e.order.id) || 0) + 1);
    for (const u of units) {
      const at = this.walksIn(u) && (b || this.shelterFor(u, going)); if (!at) continue;
      going.set(at.id, (going.get(at.id) || 0) + 1); n++;
      let was = bell ? u.order : null; if (was && !['gather', 'return', 'build'].includes(was.t)) was = null;
      u.order = { t: 'enter', id: at.id, then: was }; if (bell) u.order.bell = 1; if (b) u.order.dare = 1; u.path = null;
    }
    return n;
  }
  // The bell of the hall: every villager into the nearest hall, tower or house.
  ring(owner) { return this.cmdEnter(this.active.filter((e) => e.type === 'villager' && e.owner === owner && !e.dead && !e.housed && !(e.order && e.order.t === 'enter')), null, true); }
  rung(owner) { return this.active.some((e) => e.owner === owner && !e.dead && ((e.kind === 'unit' && e.order && e.order.t === 'enter' && e.order.bell) || (e.guests && e.guests.some((u) => u.bell)))); }
  // All clear: whom the bell called comes out again and goes back to work.
  allClear(owner) {
    for (const e of [...this.ents]) {
      if (e.owner !== owner || e.dead) continue;
      if (e.kind === 'unit' && e.order && e.order.t === 'enter' && e.order.bell) { e.order = e.order.then || null; e.path = null; } else if (e.guests && e.guests.length) this.cmdOut(e, (u) => u.bell);
    }
  }
  cmdOut(b, who = () => true) {
    if (b.def.boat) return land(this, b);
    const out = (b.guests || []).filter(who); if (!out.length) return 0;
    b.guests = b.guests.filter((u) => !out.includes(u));
    const spots = [], side = b.dead ? null : this.homeSide(b), { x: tx, y: ty } = this.front(b);
    for (let r = 1; r <= 7 && spots.length < out.length && !b.dead; r++) for (let j = b.ty - r; j < b.ty + b.size + r; j++) for (let i = b.tx - r; i < b.tx + b.size + r; i++) {
      if (i > b.tx - r && i < b.tx + b.size + r - 1 && j > b.ty - r && j < b.ty + b.size + r - 1) continue; // the ring of this distance only
      if (side ? side.has(this.map.idx(i, j)) : this.map.passable(i, j)) spots.push([i + 0.5, j + 0.5]);
    }
    if (!b.dead) spots.sort((p, q) => Math.hypot(p[0] - tx, p[1] - ty) - Math.hypot(q[0] - tx, q[1] - ty));
    if (b.dead) spots.push(...this.roundRuin(b, out.length));
    if (!spots.length) spots.push([b.x, b.y]);
    const chief = this.mission && b.owner === 0 ? out.find((u) => this.ruler(u)) : null, aside = chief && wayOut(this, b, spots)[0];
    out.forEach((u, n) => {
      const [x, y] = u === chief ? aside : spots[n % spots.length], k = Math.floor(n / spots.length) * 0.15;
      u.x = u.px = x + k; u.y = u.py = y + k; u.order = u.then || null; u.path = null; u.swing = null; u.anim = 'idle'; u.animT = 0;
      delete u.then; delete u.bell; delete u.housed;
      if (this.byId.get(u.id) !== u) { this.ents.push(u); this.byId.set(u.id, u); } // else he went in this very moment and is still on the list
    });
    if (chief && b.dead) fallen(this, b, chief);
    return out.length;
  }
  // The house fell: they stand round its ruin, as near as there is room, only where one can walk to from where it stood. So nobody comes out behind a wall, in water or in a rock.
  roundRuin(b, n) {
    const map = this.map, w = b.w || b.size, h = b.h || b.size, seen = new Set(), row = [], round = [], on = [], add = (i, j) => { const k = map.idx(i, j); if (!seen.has(k) && map.passable(i, j)) { seen.add(k); row.push([i, j]); } };
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) if (!b.plan || b.plan[j][i] !== ' ') add(b.tx + i, b.ty + j);
    for (let q = 0; q < row.length; q++) {
      const [i, j] = row[q], off = Math.max(b.tx - i, i - b.tx - w + 1, b.ty - j, j - b.ty - h + 1); (off > 0 ? round : on).push([i + 0.5, j + 0.5]);
      if (off < 7) for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) add(i + x, j + y);
    }
    const far = ([x, y]) => Math.max(Math.abs(x - b.x) - w / 2, Math.abs(y - b.y) - h / 2), ring = round.filter((p) => far(p) < 1), out = ring.filter((_, k) => ring.length <= n || (k * n) % ring.length < n); // all round it, not in a heap at one corner
    return [...out, ...ring.filter((p) => !out.includes(p)), ...on, ...round.filter((p) => !ring.includes(p)).sort((p, q) => far(p) - far(q))];
  }
  doEnter(u, o, dt) {
    const b = this.byId.get(o.id);
    if (!b || !this.shelters(b) || b.owner !== u.owner) { u.order = o.then || null; u.path = null; return; }
    if (b.quit !== undefined && !o.dare) { const c = this.shelterFor(u, null, 25); u.path = null; if (c) o.id = c.id; else u.order = o.then || null; return; } // it burns: only who was sent to this very tower goes in
    if ((b.guests ? b.guests.length : 0) >= b.def.room) { // full: the next one, or he waits beside it
      const c = this.shelterFor(u, null, 25); u.path = null;
      if (c) { o.id = c.id; return; }
      u.order = o.then ? { t: 'wait', left: 8, then: o.then } : null;
      this.events.push({ type: 'noroom', owner: u.owner, what: b.def.name });
      return;
    }
    const at = this.core(b);
    if (this.dist(u, at) > 0.6) {
      if (!this.walk(u, dt, this.rect(at))) return;
      u.path = null;
      if (this.dist(u, at) > (u.short ? 0.6 : 2.4)) { if ((o.tries = (o.tries || 0) + 1) > 3) u.order = o.then || null; return; } // no way in
    }
    u.housed = this.stays(u) ? b.id : true; u.order = null; u.path = null; u.swing = null; this.setAnim(u, 'idle'); u.px = u.x; u.py = u.y; this.events.push({ type: 'inside', id: u.id, at: b.id, owner: u.owner }); if (o.then) u.then = o.then; if (o.bell) u.bell = 1;
    (b.guests = b.guests || []).push(u);
  }
  // A tower that burns badly is left by its own archers and by whoever is inside. They go up again once it is mended to half. Who is sent in after that by the player's own order stays, and shoots.
  leaveFire(b) {
    const part = b.hp / b.maxHp;
    if (b.quit === undefined ? part >= FIRE : part <= MENDED) return;
    if (b.quit !== undefined) { delete b.quit; return; }
    b.quit = this.time; if (b.guests && b.guests.length) this.cmdOut(b);
    if (b.owner === 0 && !(this.time < this.fireSaid)) { this.fireSaid = this.time + 150; this.events.push({ type: 'say', text: 'The archers come down from the burning tower. Mend it, and they go up again.', x: b.x, y: b.y }); }
  }
  // How many shoot from this building now.
  bows(b) { return (b.quit === undefined ? volleyOf(b.type, this.players[b.owner].age) : 0) + this.aid(b); }
  // How many more arrows those inside add: one for each archer, one for every two others; one man alone is worth one as well.
  aid(b) {
    if (!b.guests || !b.guests.length) return 0;
    const bows = b.guests.filter((u) => u.def.cls === 'archer').length;
    return Math.min(b.def.aids || (b.def.room > 9 ? 5 : 3), bows + Math.ceil((b.guests.length - bows) / 2));
  }
  // A wounded soldier who stands idle beside his own hall gets well by and by.
  recover(u, dt) {
    if (u.hp >= u.maxHp || this.mission || this.time - (u.lastHit ?? -99) < 10) return;
    const part = mending(this.players[u.owner], this.active.some((b) => (b.type === 'town' || b.def.cares) && b.owner === u.owner && b.built && !b.dead && this.dist(u, b) < 7)); // js/vidya.js: surgeons heal anywhere, herbs faster
    if (part) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * part * dt);
  }
  // Pursue (as everybody does from the start) or hold ground: strike what comes within reach, never run after it. An order to attack somebody is obeyed all the same.
  cmdLock(gates, on) { let n = 0; for (const e of gates) if (e.kind === 'building' && e.def.door && lock(this, e, on)) n++; return n; } // js/liftgate.js
  // how: 'ward' defend the place: they meet whoever comes near (WARD), and go back; this stays through later orders, for the place they were sent to. Anything else that is true: hold ground. Nothing: pursue.
  cmdStance(units, how) { for (const u of units) if (u.type !== 'villager') { delete u.ward; delete u.firm; delete u.holds; if (how === 'ward') u.ward = 1; else if (how) { u.firm = 1; u.holds = 1; } } }
  // In a battle the player's archers who were told to hold their ground take the few steps they need to shoot back, at most STEP from their place, and then come back to it: one step behind the spears they would only watch.
  steps(u) { return !!u.holds && u.firm && !!u.def.projectile && !u.machine && u.def.cls === 'archer' && !!u.stay && this.tied(u); }
  // A leader fights like everybody else, and goes a little farther than the men for it: left without an order, whoever comes near their place (where they were put or last sent) is met, and then they go back to it. Nothing but the player's own order holds a leader back.
  tied(u) { return u.owner === 0 && (u.def.hero ? !this.mission || !!u.crown : !!this.mission && u.def.cls !== 'villager' && !u.fled && !u.def.boat); }
  leash(u) { return range(this.players[u.owner], u.def) + (u.firm ? STEP : u.ward ? WARD : u.def.hero ? ROAM + 2 : ROAM); }
  within(u, t) { const p = this.tied(u) ? u.stay : u.ward && (!u.order || u.order.auto) ? u.watchAt || u : null; return !p || this.dist({ ...u, x: p.x, y: p.y }, t) <= this.leash(u); }
  // Open match: who stood without an order, in the town or beside comrades in the country, comes back when the enemy is beaten or driven off. watchAt: where he stood.
  posted(u) { if ((this.mission && !u.ward) || u.owner !== 0 || u.watchAt || u.def.cls === 'villager' || this.tied(u)) return; if (!u.ward && this.inTown(u, HELP)) u.watchAt = { x: u.x, y: u.y }; else if (u.owner === 0) u.watchAt = { x: u.x, y: u.y, field: 1 }; }
  gone(u, t) { const p = u.watchAt; return u.ward ? !this.within(u, t) : p.field ? Math.hypot(t.x - p.x, t.y - p.y) > MATES + CHASE : !this.inTown(t, HELP + 4); } // field: he stood out in the country, with others
  inTown(e, r) { return this.active.some((b) => b.type === 'town' && b.owner === 0 && !b.dead && Math.hypot(b.x - e.x, b.y - e.y) < r); }
  toPost(u) { const p = u.watchAt; delete u.watchAt; u.path = null; u.order = p && Math.hypot(u.x - p.x, u.y - p.y) > 2 ? { t: 'move', x: p.x, y: p.y, auto: true } : null; }
  homeward(u) { // true when he has set out for it
    const p = u.stay, o = u.order; if (!this.tied(u) || !p) return false;
    const off = Math.hypot(u.x - p.x, u.y - p.y); if (off < 1.5) { p.tried = 0; return false; }
    if (p.tried > 2) { u.stay = null; return false; } // others stand there now: his place is here
    p.tried = (p.tried || 0) + 1; u.order = { t: 'move', x: p.x, y: p.y, auto: true, back: 1 }; u.path = null; return u.order !== o;
  }
  // Warriors whose king is to be won (spared: the number of that king): the player's men do not strike them down, but go for the king himself, unless they stand without an order and he is far off. js/missions/samudragupta_far.js
  meant(u, t, far = 40) { if (!t || !t.spared || u.owner !== 0 || t.owner === 0) return t; const q = this.byId.get(t.spared); return q && !q.dead && !q.fled && q.owner !== 0 && (far > 99 || (Math.hypot(q.x - u.x, q.y - u.y) < far && (u.order || this.within(u, q)))) ? q : t; }
  // The enemy he goes for by himself.
  foeFor(u) { const t = this.meant(u, this.foeNear(u)); return t && u.vain && u.vain.id === t.id && this.time < u.vain.t && this.dist(u, t) > range(this.players[u.owner], u.def) ? null : t; } // vain: to him he found no way just now
  // A ram strikes nothing but buildings: the nearest one in sight, houses that shoot first.
  wallNear(u) {
    const far = sight(this.players[u.owner], u.def); let best = null, low = far + 1;
    for (const e of this.active) if (e.kind === 'building' && !e.dead && !e.def.sacred && !e.def.walkable && !e.def.passive && e.type !== 'farm' && this.foe(e.owner, u.owner)) { const d = this.dist(u, e) - (e.def.atk ? 1.5 : 0); if (d < low && (!u.firm || d < 1) && (u.owner || e.seen)) { low = d; best = e; } }
    return best;
  }
  foeNear(u) {
    if (u.def.fishes || u.def.heals) return null; // they have no weapon
    if (u.def.walls) return this.wallNear(u);
    if (u.vyuha && orders.lying(u)) return null; // he lies in wait
    if (this.tied(u) && u.stay && !u.order) { const t = this.findEnemyNear(u, Math.min(sight(this.players[u.owner], u.def), this.leash(u) + 2)); return t && this.within(u, t) && (!u.firm || this.steps(u) || this.dist(u, t) <= range(this.players[u.owner], u.def) + 0.05) ? t : null; }
    if (u.ward && !u.order) { const t = u.def.projectile && !this.mission ? this.shotFoe(u, Math.min(sight(this.players[u.owner], u.def), this.leash(u) + 2)) : this.findEnemyNear(u, Math.min(sight(this.players[u.owner], u.def), this.leash(u) + 2)); return t && this.within(u, t) ? t : null; }
    if (!u.firm) return this.mission || u.def.cls === 'villager' ? this.findEnemyNear(u, sight(this.players[u.owner], u.def)) : u.def.projectile ? this.shotFoe(u, sight(this.players[u.owner], u.def)) : this.freeFoe(u, u.def.los);
    const far = range(this.players[u.owner], u.def), t = !this.mission && u.def.projectile ? this.shotFoe(u, far + 1.5, far + 0.05) : this.findEnemyNear(u, far + 1.5); return t && this.dist(u, t) <= far + 0.05 ? t : null;
  }
  cmdStop(units) { for (const u of units) { u.order = null; delete u.todo; u.stay = null; u.path = null; if (u.vyuha) delete u.vyuha.rank; } }
  cmdTrain(b, type) {
    const def = queued(type), p = this.players[b.owner];
    if (!b.built) return 'Not built yet';
    if (b.queue.length >= QUEUE_MAX) return 'Queue is full';
    if (IMPROVEMENTS[type]) { if (!offers(this, b).includes(type)) return 'You have that already'; }
    else if (UNITS[type] && this.mission && this.mission.raises) { if (!this.trains(b).includes(type)) return 'Not in this battle'; } // raises: what each building trains in this battle
    else if (UNITS[type]) { if ((def.own || def.rest || def.openly) && !mayTrain(this, b.owner, type)) return `Your kingdom has no ${def.name}`; if (ageOf(def, this.mission) > p.age) return 'Needs the ' + AGES[ageOf(def, this.mission)].name; if (p.age > (def.until || 4)) return `There is no new ${def.name} in the ${AGES[p.age].name}`; }
    else if (type !== 'age' + (p.age + 1)) return 'That age has already come';
    else if (p.age >= this.lastAge) return 'This battle belongs to its own age';
    else if (this.advancing(b.owner)) return 'The new age is already on its way';
    else if (!this.readyToAdvance(b.owner)) return this.lacksFor(b.owner);
    const cost = IMPROVEMENTS[type] ? costNow(this, type) : def.cost, miss = this.missing(b.owner, cost);
    if (miss) return 'Not enough ' + resWord(miss);
    this.pay(b.owner, cost);
    b.queue.push({ type, t: 0 });
    return null;
  }
  // What belongs to this building but to a later age (open matches): the menu shows it, dimmed, with the name of that age.
  shut(b) { const age = this.players[b.owner].age; return this.mission ? [] : (b.def.trains || []).filter((t) => mayTrain(this, b.owner, t) && ageOf(UNITS[t]) > age); }
  // what this building can train in its owner's age
  trains(b) { if (this.mission && this.mission.raises && !this.mission.notrain) { const own = (this.mission.raises[b.type] || []).filter((t) => UNITS[t]); if (b.type === 'town' && !own.includes('villager') && this.task?.village) return ['villager', ...own]; return b.type === 'stable' && own.length && !own.includes('scout') ? ['scout', ...own] : own; /* every stable has scouts */ } return this.mission && this.mission.notrain ? [] : (b.def.trains || (!this.mission && b.def.sends) || []).filter((t) => mayTrain(this, b.owner, t) && ageOf(UNITS[t], this.mission) <= this.players[b.owner].age && this.players[b.owner].age <= (UNITS[t].until || 4)); }
  // The nearest enemy round whom there is still room: about three men on foot can get at one, four at an elephant. So a fight spreads out into a line.
  // Only in open matches: the battles are balanced without it.
  freeFoe(u, far) {
    let best = null, low = 1e9;
    this.forUnitsNear(u.x, u.y, far + 1, (v) => {
      if (!this.foe(v.owner, u.owner) || v.dead || v.fled || v.def.caravan) return;
      const d = Math.hypot(v.x - u.x, v.y - u.y); if (d > far) return;
      const mine = u.order && u.order.t === 'attack' && u.order.id === v.id, n = (this.beset.get(v.id) || 0) - (mine ? 1 : 0), s = d + Math.max(0, n - (v.def.great ? 9 : v.def.radius > 0.5 ? 5 : 3)) * 1.1 - (mine ? 0.8 : 0) - this.liking(u, v);
      if (s < low) { low = s; best = v; }
    });
    return best || this.findEnemyNear(u, far);
  }
  // Among enemies who stand about equally near: whom his weapon is made for (spears against riders, riders against archers), and whoever strikes at him. In tiles, so that nobody runs past one enemy to get at a better one far behind.
  liking(u, v) { return (this.suits(u, v) > 1.15 ? 1.6 : 0) + (v.order && v.order.t === 'attack' && v.order.id === u.id && this.dist(v, u) <= v.def.range + 0.5 ? 1 : 0); }
  suits(u, v) { return (u.def.bonus && u.def.bonus[v.def.cls]) || (u.def.open && u.def.open[v.def.cls]) || 1; }
  hurts(u, v) { return Math.max(1, u.def.atk * force(this.players[u.owner], u.def) * this.suits(u, v) - (v.def.armor || 0) - plate(this.players[v.owner], v.def)); } // what one shot costs him, about
  aimAt(u, v) { this.volley.set(v.id, (this.volley.get(v.id) || 0) + this.hurts(u, v)); }
  // Archers and guns: the same, and not twenty of them at one man. Once those who aim at him already have enough to bring him down, the next takes his neighbour. reach: only whom he can hit from here.
  shotFoe(u, far, reach = 0) {
    const old = u.order && u.order.t === 'attack' ? u.order.id : 0, least = this.shortest(u), arrows = u.def.projectile !== 'ball'; let best = null, low = 1e9;
    this.forUnitsNear(u.x, u.y, far + 1, (v) => {
      if (!this.foe(v.owner, u.owner) || v.dead || v.fled || v.def.caravan || (v.behind && u.owner === 0) || ((v.def.boat || v.swim || u.def.boat) && !reaches(u, v, u.def.range))) return;
      const d = Math.hypot(v.x - u.x, v.y - u.y); if (d > far || (least && this.dist(u, v) < least) || (reach && this.dist(u, v) > reach)) return;
      const more = (this.volley.get(v.id) || 0) - (old === v.id ? this.hurts(u, v) : 0), s = d + Math.min(5, Math.max(0, more / v.hp - 0.8) * 3) + (v.def.sheds && arrows ? 5 : 0) - this.liking(u, v);
      if (s < low) { low = s; best = v; }
    });
    if (!best) return this.findEnemyNear(u, far);
    if (old !== best.id) this.aimAt(u, best); return best; // those who choose in the same moment see it already
  }
  // Is he as good as dead by the arrows that are in the air? Then the next one is meant for somebody else in reach. Never when the player has pointed at this very man.
  spare(u, o, t, far) {
    if (this.mission || !u.def.projectile || t.kind !== 'unit' || u.def.cls === 'villager' || (!o.auto && !(o.resume && o.resume.t !== 'attack'))) return t;
    let sure = 0; for (const p of this.projectiles) if (p.id === t.id && !p.done) { const by = this.byId.get(p.srcId); if (by && by.kind === 'unit') sure += this.hurts(by, t); }
    if (sure < t.hp) return t; const v = this.shotFoe(u, far + 1.5, far + 0.05); if (!v || v.kind !== 'unit' || v === t) return t; o.id = v.id; return v;
  }
  // Places in a fight. Everybody keeps so much room to his comrades, in parts of the sum of their `space` (a rider has nearly half as much again as a man on foot),
  // so that a big fight spreads into a loose line and nobody has to be pushed. Whose place is taken: he who stands, and he who is on his way to one (berth).
  static berth = 1;
  static air = 1.35; // his own people leave a hero so much more room, so that he can be seen
  roomAt(u, x, y, part = 1, standing = false) {
    let ok = true; const su = u.def.space, k = Game.berth * part;
    this.forUnitsNear(x, y, su + (standing ? 1.6 : 3.2), (v) => {
      if (!ok || v === u || v.dead) return;
      if (v.owner !== u.owner) { if (Math.hypot(v.x - x, v.y - y) < (u.def.radius + v.def.radius) * 1.25 * part) ok = false; return; }
      const w = v.path ? !standing && v.berth && v.order && v.order.t === 'attack' ? v.berth : null : v; if (w && Math.hypot(w.x - x, w.y - y) < (su + v.def.space) * k * (u.def.hero || v.def.hero ? Game.air : 1)) ok = false;
    });
    return ok;
  }
  // A free place from which u can strike t, the nearest side first; archers look along the arc on which they stand.
  berthAt(u, t) {
    const near = giant.hub(u.def) + t.def.radius, now = Math.hypot(u.x - t.x, u.y - t.y), far = range(this.players[u.owner], u.def), shoots = !!u.def.projectile, R = shoots ? Math.min(now, near + far * 0.95) : near + far * 0.85, a = Math.atan2(u.y - t.y, u.x - t.x), step = Math.min(0.6, (u.def.space * Game.berth) / Math.max(0.5, R)), most = shoots ? 8 : Math.floor(Math.PI / step), way = u.id % 2 ? 1 : -1;
    for (const part of [1, 0.64]) { let shut = 0;
    for (let n = 0; n <= most * 2; n++) {
      const b = a + (n % 2 ? way : -way) * Math.ceil(n / 2) * step, x = t.x + Math.cos(b) * R, y = t.y + Math.sin(b) * R;
      if (!this.map.passableAt(x, y, via(u))) shut++; else if (this.roomAt(u, x, y, part) && this.map.lineClear(t.x, t.y, x, y, via(u))) return { x, y, tight: part < 1 };
    }
    if (shut < most * 0.5) break; } // only between walls and trees do they stand closer
    return null;
  }
  // Where he waits when all places are taken: the nearest free ground at the side or behind, so that the troop grows broader and not deeper.
  restAt(u, t) {
    const a = Math.atan2(u.y - t.y, u.x - t.x), way = u.id % 2 ? 1 : -1;
    for (let r = 1; r <= 5; r++) for (const k of [2, -2, 1, -1, 0]) { const b = a + way * k * 0.6, l = r * u.def.space * 1.2, x = u.x + Math.cos(b) * l, y = u.y + Math.sin(b) * l; if (this.map.passableAt(x, y, via(u)) && this.roomAt(u, x, y, 0.9) && this.map.lineClear(u.x, u.y, x, y, via(u))) return { x, y }; }
    return null;
  }
  advancing(owner) { return this.active.some((e) => e.kind === 'building' && e.owner === owner && !e.dead && e.queue.some((q) => q.type.startsWith('age'))); }
  get lastAge() { return (this.mission && (this.mission.lastAge || (this.mission.village && this.players[0].age))) || AGE_MAX; } // no battle outgrows its own time
  lacksFor(owner) { // what still has to be built before the next age, by name
    const has = this.active.some((e) => e.type === 'barracks' && e.owner === owner && e.built && !e.dead); return has ? 'First build one more building that trains soldiers: an Archery Yard or a Stable' : 'First build a Barracks, and an Archery Yard or a Stable';
  }
  lacksShort(owner) { return this.active.some((e) => e.type === 'barracks' && e.owner === owner && e.built && !e.dead) ? 'Needs Archery or a Stable' : 'Needs a Barracks'; } // the same in a few words, for the button
  readyToAdvance(owner) {
    if (this.players[owner].age >= this.lastAge) return false;
    const has = new Set(this.active.filter((e) => e.kind === 'building' && e.owner === owner && e.built && !e.dead && e.def.trains && e.type !== 'town' && !e.def.wharf && !e.def.cares).map((e) => e.type));
    return has.has('barracks') && has.size >= 2;
  }
  enterAge(owner, age) {
    const p = this.players[owner], was = p.age;
    p.age = age;
    for (const e of this.active) if (e.kind === 'building' && e.owner === owner && !e.dead) { const up = hpOf(e.type, age) / hpOf(e.type, was); e.maxHp = Math.round(e.maxHp * up); e.hp *= up; }
    if (!this.mission) this.recomputePopCap(owner); // the houses are larger now
    this.events.push({ type: 'age', owner, age }); aged(this, owner, age);
  }
  cmdCancel(b, idx) {
    const q = b.queue[idx];
    if (!q) return;
    this.pay(b.owner, IMPROVEMENTS[q.type] ? costNow(this, q.type) : queued(q.type).cost, 1);
    b.queue.splice(idx, 1);
  }
  placeBuilding(owner, type, tx, ty, builders) {
    const def = BUILDINGS[type], cost = this.costFor(owner, type);
    if (ageOf(def, this.mission) > this.players[owner].age) return 'Needs the ' + AGES[ageOf(def, this.mission)].name;
    const bar = barred(this, owner, type); if (bar) return bar; if (def.wharf && !navigable(this)) return this.mission ? 'Not in this battle' : 'No water here is broad enough for boats';
    if (this.mission && (def.sacred || (def.studies && !this.mission.learns) || (this.mission.builds && type !== 'town' && !this.mission.builds.includes(type)))) return 'Not in this battle'; // builds: what may be built in this battle; without it everything
    if (def.one && this.active.some((e) => e.kind === 'building' && e.type === type && e.owner === owner && !e.dead)) return `You already have a ${def.name}`;
    if (def.most && this.active.filter((e) => e.kind === 'building' && e.type === type && e.owner === owner && !e.dead).length >= def.most) return `You already have ${def.most} of these`;
    if (def.sacred && this.wonderOf(owner)) return 'You already have a wonder';
    if (!this.canPlace(owner, type, tx, ty)) return this.whyNot(owner, type, tx, ty);
    const miss = this.missing(owner, cost);
    if (miss) return 'Not enough ' + resWord(miss);
    this.pay(owner, cost);
    if (def.door || def.line) this.lift(owner, type, tx, ty); // the gate takes the place of the wall
    const b = this.addBuilding(type, owner, tx, ty, false); if (cost !== def.cost) b.paid = cost; // what comes back if it is given up
    // whoever is in the middle of another house close by finishes that first: afterwards he goes on to this one by himself (updateBuild). Nobody leaves a begun house standing
    if (builders && builders.length) this.cmdBuild(owner === 0 && !def.line && !def.door && type !== 'town' ? builders.filter((u) => { const w = u.order && u.order.t === 'build' && this.byId.get(u.order.id); return !(w && !w.dead && !w.built && w.progress > 0 && Math.hypot(w.x - b.x, w.y - b.y) < 12); }) : builders, b);
    this.stepAside([b]);
    if (def.sacred) this.tell(b, 'begun');
    return b;
  }
  // What comes back when a building that is not finished is given up: the part that is not built yet, of the price that was paid.
  unbuilt(b) { const cost = b.paid || costOf(b.type, this.players[b.owner].age), back = {}; if (b.built) return back; for (const k in cost) { const n = Math.floor(cost[k] * (1 - Math.min(1, b.progress))); if (n > 0) back[k] = n; } return back; }
  cmdGiveUp(b) { if (!b || b.dead || b.built || b.kind !== 'building') return null; const back = this.unbuilt(b); this.pay(b.owner, back, 1); b.sent = true; this.kill(b); return back; }
  hasMarket(owner) { return this.active.some((e) => e.def.trades && e.owner === owner && e.built && !e.dead && !e.fled); } // the market of a village of the country beside the field is nobody's
  // Sell or buy a lot of one resource. Returns what stands in the way, or null.
  cmdTrade(owner, way, res) { if (!this.hasMarket(owner)) return 'Build a market first'; const no = deal(this.players[owner], way, res); if (!no) traded(this, owner); return no; }
  // add: one stage more (Shift). The places set before become the way there (via), the last one stays the gathering point itself.
  cmdRally(b, x, y, target, add) {
    const old = add && !b.def.wharf && b.rally && !b.rally.auto ? b.rally : null, via = old && [...(old.via || []), { x: old.x, y: old.y }].slice(-STAGES);
    this.gatherAt(b, x, y, target); if (via) b.rally.via = via;
  }
  gatherAt(b, x, y, target) {
    if (!target && !b.owner && b.type === 'town') { const n = this.nearestAnyNode(x, y, 3); if (n && !n.def?.wet && (n.res !== 'wood' || Math.hypot(n.x - x, n.y - y) < 2)) { b.rally = { x, y, id: 0, res: n.res }; return; } } // the flag stands a little beside a grove or a rock: that is what is meant
    b.rally = { x, y, id: target ? target.id : 0, res: (target && (target.res || (target.kind === 'beast' && 'food'))) || null };
  }

  // ------------------------------------------------------------ simulation step
  tick(dt) {
    if (this.over) return;
    this.time += dt; this.map.now = this.time; this.map.work = 0;
    for (const p of this.players) settle(p, dt);
    const grid = this.grid, manned = this.manned; for (const k of manned) grid[k].length = 0; manned.length = 0;
    this.beset.clear(); this.volley.clear();
    for (const e of this.active) {
      if (e.kind !== 'unit' || e.dead || e.housed) continue;
      const gx = Math.min(this.gridW - 1, Math.max(0, Math.floor(e.x / CELL)));
      const gy = Math.min(this.gridW - 1, Math.max(0, Math.floor(e.y / CELL)));
      const k = gy * this.gridW + gx; if (!grid[k].length) manned.push(k); grid[k].push(e);
      if (!this.mission && e.order && e.order.t === 'attack') { if (!e.def.projectile) this.beset.set(e.order.id, (this.beset.get(e.order.id) || 0) + 1); else { const v = this.byId.get(e.order.id); if (v && v.kind === 'unit' && !v.dead) this.aimAt(e, v); } }
    }
    manned.sort((a, b) => a - b); // the order of the squares, as if all were gone through
    if (this.vyuhas) orders.stepBodies(this, dt);
    const list = this.active;
    for (let n = 0, len = list.length; n < len; n++) {
      const e = list[n];
      if (e.dead) continue;
      if (e.kind === 'unit') { const dir = e.dir; this.updateUnit(e, dt); if (e.def.great) giant.turned(this, e, dir); }
      else if (e.kind === 'building') this.updateBuilding(e, dt);
      else if (e.kind === 'beast') this.herds.step(e, dt);
    }
    if (!this.mission) { mendBoats(this, dt); trade.step(this, dt); }
    this.separate(); this.trod.step(this);
    this.updateProjectiles(dt);
    for (const c of this.corpses) c.t += dt;
    while (this.corpses.length && (this.corpses[0].t > 60 || this.corpses.length > 120)) this.corpses.shift();
    for (const r of this.ruins) { if (Math.floor(r.t) !== Math.floor(r.t + dt) && r.type !== 'farm') room.outOf(this, r); r.t += dt; }
    while (this.ruins.length && (this.ruins[0].t > 170 || this.ruins.length > 60)) this.ruins.shift();
    const out = (e) => e.dead || e.housed === true; let sweep = this.active.some(out); // housed: he has gone in
    if (!sweep && (this.sweepT = (this.sweepT || 0) - dt) <= 0) { this.sweepT = 0.3; sweep = this.ents.some(out); } // trees and rocks, thousands of them, are looked through three times a second, or as soon as one is felled (kill)
    if (sweep) this.ents = this.ents.filter((e) => { const off = out(e); if (off) this.byId.delete(e.id); return !off; });
    this.fogT -= dt;
    if (this.fogT <= 0) { this.fogT = 0.25; this.updateFog(); }
    this.watchT = (this.watchT || 0) - dt;
    if (this.watchT <= 0) { this.watchT = 0.5; this.lookouts(); }
    this.checkT -= dt;
    if (this.checkT <= 0) { this.checkT = 1; ride(this); this.checkVictory(); }
  }

  setAnim(u, a) { if (u.anim !== a) { u.anim = a; u.animT = 0; } }
  face(u, dx, dy) {
    if (dx === 0 && dy === 0) return;
    if (u.def.boat) { turnTo(this, u, Math.atan2(dy, dx)); return; }
    u.dir = ((Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) % 8) + 8) % 8;
  }
  lookTo(u, dir) { if (u.def.boat) u.bound = dir; else u.dir = dir; } // a boat needs its time to come round
  pathTo(u, goal) {
    u.goal = goal; u.place = null; this.map.now = this.time;
    u.path = this.map.findPath(u.x, u.y, goal, giant.way(u));
    u.pathI = 0;
    u.short = !this.map.reached; // the way ends before the goal
  }
  // Moves along the path. Returns true when the path is finished.
  follow(u, dt) {
    if (u.def.boat) return sail(this, u, dt);
    if (!u.path || u.pathI >= u.path.length) return true;
    // In a crowd that all wants the same spot nobody would ever reach it: whoever gets no closer for a while takes it as reached.
    const aim = u.path[u.pathI], far = Math.hypot(aim.x - u.x, aim.y - u.y);
    if (u.aimI !== u.pathI || u.aimX !== aim.x || u.aimY !== aim.y || far < u.aimD - 0.04) { u.aimI = u.pathI; u.aimX = aim.x; u.aimY = aim.y; u.aimD = far; u.aimT = 0; }
    else {
      const last = u.pathI === u.path.length - 1, row = last && u.order && u.order.look !== undefined && far > 0.7; u.aimT += dt; // a place in the rows is worth some patience
      if ((u.aimT > (row ? 2.2 : 0.7) && far < 2.6) || (last && !row && u.aimT > 1.6 && far < 6)) { u.aimT = 0; if (++u.pathI >= u.path.length) return true; } // 6: sixty men sent to one spot fill so much round it
    }
    if (far < 5 && u.pathI === u.path.length - 1) room.arrive(this, u, far); // somebody stands there already: to a free place beside him
    else if (far < 0.8 && Math.abs(u.veer) > 0.05 && u.path[u.pathI + 1] && this.map.lineClear(u.x, u.y, u.path[u.pathI + 1].x, u.path[u.pathI + 1].y, giant.way(u))) u.pathI++; // in a crowd not everybody has to touch the same corner
    if (u.waits > this.time) { u.aimT = 0; this.setAnim(u, 'idle'); return false; } // a great machine lets another one go first
    let rem = this.speedOf(u) * dt;
    while (rem > 0 && u.pathI < u.path.length) {
      const w = u.path[u.pathI], dx = w.x - u.x, dy = w.y - u.y, d = Math.hypot(dx, dy);
      if (d <= rem) { u.x = w.x; u.y = w.y; rem -= d; u.pathI++; continue; }
      const nx = u.x + (dx / d) * rem, ny = u.y + (dy / d) * rem;
      if (!this.map.passableAt(nx, ny, via(u)) && this.map.passableAt(u.x, u.y, via(u))) {
        // past a corner he was pushed against he slips along its side
        const work = u.def.cls === 'villager', gx = work && Math.abs(nx - u.x) > rem * 0.35 && this.map.passableAt(nx, u.y, via(u)), gy = work && Math.abs(ny - u.y) > rem * 0.35 && this.map.passableAt(u.x, ny, via(u));
        if ((gx || gy) && (u.slip = (u.slip || 0) + 1) < 12) { if (gx) u.x = nx; else u.y = ny; this.face(u, dx, dy); return false; }
        u.slip = 0; // something was built in the way
        this.pathTo(u, u.goal); u.aimI = -1; const q = u.path[0];
        if (q && Math.hypot(q.x - u.x, q.y - u.y) < 0.21 && this.map.passableAt(q.x, q.y, via(u))) { u.x = q.x; u.y = q.y; u.pathI = 1; return u.path.length === 1; } // only the tip of a corner lies between him and that point, too little for lineClear to see: he would try it for ever
        return !u.path.length;
      }
      u.x = nx; u.y = ny; this.face(u, dx, dy); rem = 0;
    }
    return u.pathI >= u.path.length;
  }
  // Walks toward a goal, recomputing the path when missing. Returns true if the path ended.
  walk(u, dt, goal, refresh) {
    const o = u.order;
    if (o && o.hold > 0) { o.hold -= dt; this.setAnim(u, 'idle'); return false; } // nowhere to go just now: do not search for a way every moment
    if (!u.path && this.map.work > BUSY) return false; // he sets out a blink later
    if (!u.path || refresh) this.pathTo(u, goal);
    this.setAnim(u, 'walk');
    const end = this.follow(u, dt);
    if (end && u.short && o) o.hold = 1.2;
    return end;
  }
  // A soldier with no way to his goal turns on the wall, gate or house that bars it. Returns true if there is one.
  breach(u, o, goal) {
    if (u.def.cls === 'villager' || u.def.boat) return false;
    if (this.map.work > BUSY) return true; // the next moment is early enough to ask
    let b = null; // where others are at work already he helps them
    this.forUnitsNear(u.x, u.y, 7, (v) => { const w = v.owner === u.owner && v !== u && !v.dead && v.order && v.order.t === 'attack' && v.order.breach && this.byId.get(v.order.id); if (w && !w.dead && !b) b = w; });
    b = b || this.byId.get(this.map.findPath(u.x, u.y, goal, via(u), (id) => { const w = this.byId.get(id); return w ? 4 + (w.hp / 60) * (w.def.sacred || w.def.inn || w.fled ? 99 : 1) : 4; })); // the weakest place, if it is not too far round
    if (!b || b.kind !== 'building' || !this.foe(b.owner, u.owner) || b.def.sacred || b.def.inn || b.fled || b.id === o.id) return false; // fled: the battle has taken it out of the fight, nobody strikes at it
    u.order = { t: 'attack', id: b.id, breach: true, resume: o }; u.path = null; u.repathT = 0;
    return true;
  }

  // Nobody stands still for no reason. A soldier who has an order and has not come on for six seconds, though he does not fight, looks for his way anew; is there none, he takes the nearest enemy, gate or wall
  // to which there is one; is there none of these either, he goes on with his march or lets it be. Who only waits his turn behind his comrades looks round for an enemy with room at him, and else waits on.
  // Asked once a second. stoodAt: where he was when he last came on or struck, and when; astray: since when one of the enemy's men stands without an order because he found no way.
  unstick(u) {
    const o = u.order, h = u.stoodAt, away = !o && u.astray && this.mission && !u.fled && !u.firm && !u.machine;
    if (away) { // none of the enemy's men stays behind for ever: after ten seconds he goes for whatever he can reach
      if (this.time - u.astray < 10) return; u.astray = this.time; const t = this.reachable(u, 45);
      if (t) { delete u.astray; u.order = { t: 'attack', id: t.id, auto: true, far: true }; u.path = null; } return;
    }
    if (!o || u.fled || u.firm || u.machine || u.keeps || u.swing || u.cooldown > -1 || !(o.t === 'attack' || o.t === 'amove' || o.t === 'move') || !h || this.time - h.s > 1.5 || Math.hypot(u.x - h.x, u.y - h.y) > 0.7) { u.stoodAt = o ? { x: u.x, y: u.y, t: this.time, s: this.time, n: 0 } : null; return; }
    h.s = this.time; // s: when he was last asked: the time he stood without an order does not count
    if (this.time - h.t < 6) return; h.t = this.time; h.n++;
    if (o.t === 'move') { u.path = null; return; }
    const t = o.id && this.byId.get(o.id), waits = !!(o.t === 'attack' && u.berth && u.berth.wait); if (t && this.dist(u, t) <= range(this.players[u.owner], u.def) + 0.3 && this.map.lineClear(u.x, u.y, t.x, t.y, via(u))) return;
    if (!u.short && !waits && h.n < 2) { u.path = null; u.repathT = 0; return; } // there is a way: once more from the start
    if (t && !waits) u.vain = { id: t.id, t: this.time + 20 }; // for a while he does not think of this one again
    const v = this.reachable(u, sight(this.players[u.owner], u.def) + 3, o.id, waits) || (u.owner && this.mission && !waits ? this.reachable(u, 45, o.id) : null); if (!v && waits) return;
    u.path = null; u.repathT = 0;
    if (v) { u.order = o.t === 'attack' && (o.auto || o.resume) ? { t: 'attack', id: v.id, auto: o.auto, resume: o.resume } : { t: 'attack', id: v.id, resume: u.owner && o.t === 'attack' ? undefined : o }; u.berth = null; return; }
    if ((o.t === 'attack' && !o.auto && !o.resume && u.owner === 0)) return; // told by the player to go for this very one: he waits until a way opens
    u.order = (o.t === 'attack' ? o.resume : o.then) || null; if (!u.order && u.owner) u.astray = this.time;
  }
  // The enemy to whom he has the shortest way, within `far` as the crow flies: one look over the ground from where he stands, wider and wider, so nobody shut in is ever chosen. A house or wall only if no man is hardly farther.
  // room: only a man at whom there is a free place.
  reachable(u, far, but = 0, room = false) {
    const M = this.map, N = M.size, who = via(u), at = new Map();
    for (const e of this.active) {
      if (e.dead || e.fled || e.housed || e.def.caravan || e.def.inn || e.id === but || !this.foe(e.owner, u.owner) || (u.vain && u.vain.id === e.id && this.time < u.vain.t) || (e.kind === 'unit' ? (e.behind && u.owner === 0) || e.def.boat || this.meant(u, e) !== e : e.kind !== 'building' || room || e.def.sacred) || this.dist(u, e) > far) continue;
      if (e.kind === 'unit') { if (!room || this.berthAt(u, e)) at.set(Math.floor(e.y) * N + Math.floor(e.x), e); continue; }
      const w = e.w || e.size, h = e.h || e.size; for (let y = -1; y <= h; y++) for (let x = -1; x <= w; x++) if (x < 0 || y < 0 || x === w || y === h) { const k = (e.ty + y) * N + e.tx + x; if (!at.has(k)) at.set(k, e); }
    }
    if (!at.size) return null;
    const from = Math.floor(u.y) * N + Math.floor(u.x), core = M.core && M.core[from] ? M.core : null, seen = new Map([[from, 0]]), row = [from]; let house = null, last = far * 3 + 12;
    for (let q = 0; q < row.length && q < 6000; q++) {
      const k = row[q], n = seen.get(k), e = at.get(k); if (n > last) break;
      if (e) { if (e.kind === 'unit') return e; if (!house) { house = e; last = Math.min(last, n + 5); } }
      const i = k % N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const m = k + a + b * N; if (i + a < 0 || i + a >= N || m < 0 || m >= N * N || seen.has(m) || (core && !core[m]) || !M.passable(i + a, (m - i - a) / N, who)) continue; seen.set(m, n + 1); row.push(m); }
    }
    return house;
  }

  // Sent to a place with "Attack", he has come there, and enemies or their houses still stand in plain sight: he goes on at them, and comes back to this spot when nothing is left. Not the leaders, guns and machines, nor whoever is to hold his ground.
  goesOn(u, o) {
    if (u.owner !== 0 || !this.mission || u.def.hero || u.firm || u.machine || u.def.cls === 'gun' || u.def.cls === 'villager' || u.def.boat || !(u.def.atk > 0) || u.def.heals || u.def.walls) return false;
    const from = o.from || { x: u.x, y: u.y }; if (Math.hypot(u.x - from.x, u.y - from.y) > 14) return false;
    const t = this.reachable(u, 13); if (!t || (t.kind === 'building' && !t.seen) || (t.kind === 'unit' && !this.visibleAt(t.x, t.y)) || Math.hypot(t.x - from.x, t.y - from.y) > 18) return false;
    u.order = { t: 'attack', id: t.id, resume: { t: 'amove', x: from.x, y: from.y, from, look: o.look, own: o.own, seen: o.seen } }; u.path = null; return true; // own, seen: whose order it was goes with it, or Second Tarain counts it as a new word of the player
  }

  // On a rope up a rock face (Sinhagad): along its bends, step by step, and no order reaches him there. climb: { way: [{ x, y }], secs, f }
  climb(u, dt) {
    const c = u.climb, leg = c.way.slice(1).map((p, k) => Math.hypot(p.x - c.way[k].x, p.y - c.way[k].y)), all = leg.reduce((a, b) => a + b, 0); c.f = Math.min(1, (c.f || 0) + dt / c.secs);
    let d = c.f * all, k = 0; while (k < leg.length - 1 && d > leg[k]) d -= leg[k++]; const p = c.way[k], q = c.way[k + 1], f = leg[k] ? Math.min(1, d / leg[k]) : 1; u.x = p.x + (q.x - p.x) * f; u.y = p.y + (q.y - p.y) * f;
    u.animT += dt; u.dir = 6; u.path = null; u.swing = null; this.setAnim(u, 'walk'); if (c.f >= 1) { u.climb = null; u.px = u.x; u.py = u.y; }
  }

  updateUnit(u, dt) {
    if (u.swim) { paddle(this, u, dt); return; }
    if (u.housed) { this.indoors(u); u.px = u.x; u.py = u.y; return; }
    u.px = u.x; u.py = u.y;
    if (u.climb) { this.climb(u, dt); return; }
    u.cooldown -= dt; u.animT += dt;
    if (u.swing) {
      u.swing.t -= dt;
      if (u.swing.t <= 0) {
        const t = this.byId.get(u.swing.id);
        if (t && !t.dead && !(u.fled && u.order?.t !== 'attack')) { // who has given up lets the arrow go no more: nobody may strike back at him. A gun of the story (fled as well) is ordered to shoot
          if (u.def.projectile) this.shoot(u, t, u.def);
          else if (this.dist(u, t) <= u.def.range + 1) this.strike(u, t);
        }
        u.swing = null;
      }
    }
    if (u.aside && room.stepOn(this, u, dt)) return;
    if ((u.order || u.astray) && (u.stoodT = (u.stoodT ?? (u.id % 30) / 30) - dt) <= 0) { u.stoodT = 1; if (u.def.cls !== 'villager' && !u.def.boat) this.unstick(u); }
    if (u.def.heals && (!u.order || u.order.t === 'amove' || u.order.t === 'guard' || (u.order.t === 'move' && u.order.auto)) && healing.step(this, u, dt)) return;
    const o = u.order;
    if (u.stay && u.stay.lx !== undefined && Math.hypot(u.x - u.stay.lx, u.y - u.stay.ly) > 2) u.stay = null; // the battle has set him somewhere else
    if (this.tied(u)) { if (!o) u.stay ||= { x: u.x, y: u.y }; else if (!o.auto) u.stay = null; if (u.stay) { u.stay.lx = u.x; u.stay.ly = u.y; } }
    if (u.watchAt && o && !o.auto) delete u.watchAt; // the player has sent him somewhere: that is his place now
    if (!o && u.todo && u.todo.length && u.owner === 0 && !u.fled) { this.nextTodo(u); return; }
    if (!o) {
      if (!(u.load > this.time)) this.setAnim(u, 'idle'); // load: a stone thrower that is hauled down again
      if (u.def.cls !== 'villager' && !u.fled) {
        u.scanT -= dt;
        if (u.scanT <= 0) {
          u.scanT = 0.5;
          if (this.outside(u)) return; // he had stopped where something is being built
          const t = this.foeFor(u);
          if (!t && u.watchAt) { this.toPost(u); return; }
          if (t) { this.posted(u); if (t.kind === 'building' && u.watchAt?.field && !u.ward) delete u.watchAt; /* in the enemy's town he goes on from house to house */ u.order = { t: 'attack', id: t.id, auto: true }; u.path = null; if (u.stay) u.stay.tried = 0; } else if (u.vyuha && u.vyuha.rank && orders.toRank(this, u)) return; else if (!this.homeward(u)) this.recover(u, 0.5);
        }
      } else if (!u.fled && Math.floor((this.time + u.id * 0.13) * 2) !== Math.floor((this.time + u.id * 0.13 - dt) * 2) && this.outside(u)) return; // the same for a villager, twice a second (no clock of his own: scanT would shift what he does later)
      return;
    }
    switch (o.t) {
      case 'move':
        if (!u.path && this.map.work > BUSY) return; // he sets out a blink later
        if (!u.path) this.pathTo(u, { x: o.x, y: o.y });
        this.setAnim(u, 'walk');
        if (this.follow(u, dt)) { u.order = o.then || null; u.path = null; if (!u.order && o.look !== undefined) this.lookTo(u, o.look); }
        break;
      case 'wait': // he keeps out of harm's way for a moment
        this.setAnim(u, 'idle');
        if ((o.left -= dt) <= 0) { u.order = o.then || null; u.path = null; }
        break;
      case 'amove': {
        u.scanT -= dt;
        if (u.scanT <= 0) {
          u.scanT = 0.5;
          const t = this.foeFor(u);
          if (t) { u.order = { t: 'attack', id: t.id, resume: o }; u.path = null; return; }
          u.hangs = o.pace && u.owner === 0 && u.def.cls === 'gun' && !u.def.front && this.ahead(u, o) ? (u.hangs || 0) + 0.5 : 0; // a stone thrower waits for his own men, who fight on the way
        }
        if (u.hangs && u.hangs < 90) { u.path = null; this.setAnim(u, 'idle'); return; }
        if (!u.path && this.map.work > BUSY) return;
        if (!u.path) {
          this.pathTo(u, o);
          if (u.short && this.breach(u, o, { x: o.x, y: o.y })) return;
        }
        if (this.walk(u, dt, { x: o.x, y: o.y })) { const barred = u.short && this.breach(u, o, { x: o.x, y: o.y }); if (!barred && u.short) { this.pathTo(u, { x: o.x, y: o.y }); if (!u.short) { delete o.hold; break; } } /* the wall fell while he came up to it: on, through the hole */ if (!barred && o.round && orders.roundNext(this, u, o)) break; if (!barred) { u.order = o.then || null; u.path = null; if (!u.order && this.goesOn(u, o)) break; if (!u.order && o.look !== undefined) this.lookTo(u, o.look); } }
        break;
      }
      case 'form': orders.marchStep(this, u, o, dt); break;
      case 'guard': orders.guardStep(this, u, o, dt); break;
      case 'attack': this.doAttack(u, o, dt); break;
      case 'tend': healing.tend(this, u, o, dt); break;
      case 'trade': trade.carts(this, u, o, dt); break;
      case 'rob': trade.rob(this, u, o, dt); break;
      case 'gather': this.doGather(u, o, dt); break;
      case 'fish': fishing(this, u, o, dt); break;
      case 'board': goAboard(this, u, o, dt); break;
      case 'land': land(this, u, o.x, o.y); u.order = null; break;
      case 'enter': this.doEnter(u, o, dt); break;
      case 'return': this.doReturn(u, o, dt); break;
      case 'build': this.doBuild(u, o, dt); break;
    }
  }

  treesOnly(a, b) { // between the two stands nothing but trees
    const n = Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) * 5); let trees = 0;
    for (let k = 1; k < n; k++) { const x = Math.floor(a.x + (b.x - a.x) * k / n), y = Math.floor(a.y + (b.y - a.y) * k / n); if (this.map.passable(x, y, a.owner)) continue; const e = this.byId.get(this.map.occ[this.map.idx(x, y)]); if (!e || e.type !== 'tree') return false; trees++; }
    return trees > 0;
  }

  doAttack(u, o, dt) {
    let t = this.byId.get(o.id); if (t && t.housed) { const b = this.byId.get(t.housed); if (b && b.kind === 'building') { o.id = b.id; t = b; u.path = null; } } // he has gone inside: then for the house
    if (!t || t.dead || t.fled || !this.foe(t.owner, u.owner)) {
      u.order = o.resume || null; u.path = null;
      return;
    }
    if (o.from && Math.hypot(u.x - o.from.x, u.y - o.from.y) > 7) { u.order = o.resume; u.path = null; return; } // he does not run after him: back to the building
    if (o.resume && o.resume.t === 'guard' && orders.leash(this, u, o, t)) return; // a guard does not leave his charge far behind
    if (u.def.boat) { battle(this, u, o, dt, t, range(this.players[u.owner], u.def)); return; }
    if (o.breach && !o.storm && (u.lookT = (u.lookT || 2 + (u.id % 5) * 0.4) - dt) <= 0) { // once there is a hole somewhere, through it
      u.lookT = 3;
      const q = o.resume, k = q && (q.t === 'amove' ? q : this.byId.get(q.id));
      if (k && !k.dead) { this.map.findPath(u.x, u.y, k.kind === 'building' ? this.rect(k) : { x: k.x, y: k.y }, via(u)); if (this.map.reached) { u.order = q; u.path = null; u.repathT = 0; return; } }
    }
    if (!(u.def.atk > 0) || (u.def.walls && t.kind !== 'building')) { u.order = null; u.path = null; if (!o.auto) this.cmdMove([u], t.x, t.y, false); return; } // no weapon: an order to attack, however it came, is a walk to that place
    if (t.behind && u.owner === 0) { if (o.resume) { u.order = o.resume; u.path = null; } else if (o.auto) { u.order = null; u.path = null; u.scanT = 0; } else this.cmdMove([u], t.x, t.y, true); return; } // his guard has closed around him
    if (u.watchAt) { if (!o.auto) delete u.watchAt; else if (t.kind === 'unit' && this.gone(u, t)) { this.toPost(u); return; } } // he is driven off: nobody runs after him across the land
    if (u.watchAt && t.kind === 'unit') { // nor through the whole town after somebody who strikes nobody any more
      if (!t.order || t.order.t === 'attack' || t.path === null) delete o.run; else { o.run ||= { x: u.x, y: u.y }; if (Math.hypot(u.x - o.run.x, u.y - o.run.y) > CHASE) { this.toPost(u); u.scanT = 3; return; } }
    }
    const d = this.dist(u, t); let far = range(this.players[u.owner], u.def);
    if (!u.def.projectile && t.kind === 'unit' && d < 2.4 && d > far) { if (!o.across && u.short && u.path && u.pathI >= u.path.length && this.treesOnly(u, t)) o.across = t.id; if (o.across === t.id) far = 2.4; } // he stands in a thicket that no way leads into: he is struck across the trees, for else nobody could ever reach him
    const duel = t.kind === 'unit' && u.def.cls !== 'villager' && !u.firm && !u.machine && !o.breach, stands = !u.path && (u.anim === 'attack' || u.anim === 'guard');
    if (u.give) { if (u.give.till > this.time && u.path) { this.setAnim(u, 'walk'); if (!this.follow(u, dt)) return; } u.give = null; u.path = null; } // a few steps back between two shots (js/wits.js), and then he shoots again
    if (u.def.near && (u.back || d < this.shortest(u)) && this.tooClose(u, o, t, d, dt)) return;
    const press = t.kind === 'building' && !t.def.line && !t.def.door && !u.def.projectile && !u.machine && !u.firm && !o.breach; // round a house or a tent everybody stands on ground of his own, up to three rows deep, and strikes from there: nobody on top of another
    if (press && (o.spot || (d <= far + 0.05 && o.at !== t.id)) && !room.atWork(this, u, o, t, dt, 3, far + 0.9)) return;
    if (d <= (press && o.at === t.id ? far + 0.95 : far + (stands ? 0.3 : 0.05)) && (!duel || stands || this.roomAt(u, u.x, u.y, u.berth && u.berth.tight ? 0.6 : u.def.projectile || t.path ? 0.8 : 0.9, true) || (o.tight && u.def.projectile))) { // who has begun to fight stays where he is, though the other moves a little
      u.path = null;
      this.face(u, t.x - u.x, t.y - u.y);
      if (u.cooldown <= 0 && giant.looks(u)) {
        const v = this.spare(u, o, t, far); if (v !== t) { t = v; this.face(u, t.x - u.x, t.y - u.y); }
        u.cooldown = u.def.cooldown * reload(this.players[u.owner], u.def);
        u.anim = 'attack'; u.animT = 0; u.blow = (u.blow || 0) + 1;
        u.swing = { id: t.id, t: 0.32 }; if (!this.mission && o.resume && o.resume.t === 'form') { const b = this.vyuhas && this.vyuhas.list[o.resume.band]; if (b) b.fight = this.time; } // his formation goes on fighting
      } else if (u.anim !== 'attack') this.setAnim(u, 'guard'); // after a blow the picture goes over to the guard by itself
      return;
    }
    if (u.firm && (o.auto || o.resume) && !o.breach && !(t.kind === 'unit' && !o.resume && this.steps(u))) { u.order = o.resume || null; u.path = null; return; } // he holds his ground
    if (o.auto && !o.resume && u.stay && t.kind === 'unit' && !this.within(u, t)) { u.order = null; u.path = null; u.scanT = 0; return; } // he lets him go
    if (o.far && d <= sight(this.players[u.owner], u.def)) o.far = false; // he has come to help a house that was attacked: from here on he is a guard like any other
    if (o.auto && !o.far && !t.prize && u.def.cls !== 'villager' && d > sight(this.players[u.owner], u.def) + 5) { u.order = null; u.path = null; return; }
    u.repathT -= dt;
    let goal = t.kind === 'unit' ? { x: t.x, y: t.y } : this.rect(t);
    const runs = t.path && !(t.order && t.order.t === 'attack'); // whoever walks away is followed, as ever
    if (duel && !runs && d < Math.max(5, far + 1)) { // nearly there: to a free place of his own from which he can reach somebody, or he waits his turn at a distance
      if (u.repathT > 0 && u.berth && u.berth.of === o.id) { if (!u.berth.wait) { if (!this.walk(u, dt, u.berth)) return; u.berth.wait = 1; u.path = null; } else if (u.path) { if (this.follow(u, dt)) u.path = null; this.setAnim(u, u.path ? 'walk' : 'idle'); } else { this.setAnim(u, 'idle'); this.face(u, t.x - u.x, t.y - u.y); } return; }
      const open = (u.repathT <= 0 || !u.path || d <= far + 0.4) && this.map.lineClear(u.x, u.y, t.x, t.y, via(u)); // a wall or trees between them: he goes the long way like everybody
      if (!open && d <= far + 0.05) { u.path = u.berth = null; this.setAnim(u, 'guard'); return; }
      if (open) {
      u.repathT = 0.5 + this.rnd() * 0.4;
      let to = this.berthAt(u, t);
      const turn = (v) => { if (v === t) return; if (o.auto || o.resume) o.id = v.id; else u.order = { t: 'attack', id: v.id, resume: o }; }; // sent at this very one: he comes back to him afterwards
      if (!to && !u.def.projectile) { // no room at this one: at another near him
        const near = [], own = u.owner === 0 && !o.auto && !o.resume; /* the player has pointed at this very one: only at somebody close beside him instead, never across the field */ this.forUnitsNear(u.x, u.y, 8, (v) => { if (v !== t && !(own && Math.hypot(v.x - t.x, v.y - t.y) > 3.5) && this.foe(v.owner, u.owner) && !v.dead && !v.fled && !v.def.caravan && !(v.behind && u.owner === 0) && this.meant(u, v) === v) { const q = Math.hypot(v.x - u.x, v.y - u.y); if (q < 8) near.push([q, v]); } });
        near.sort((p, q) => p[0] - q[0] || p[1].id - q[1].id); near.unshift([d, t]);
        const at = near.find(([, v]) => this.dist(u, v) <= far); // no better place, but he can strike from here: he does not stand by and let himself be hit
        if (at && this.roomAt(u, u.x, u.y, 0.62, true)) { turn(at[1]); u.path = u.berth = null; this.setAnim(u, 'guard'); return; }
        for (const [, v] of near.slice(1, 10)) if (this.map.lineClear(u.x, u.y, v.x, v.y, via(u)) && (to = this.berthAt(u, v))) { turn(v); break; }
      }
      if (to) { u.berth = to; to.of = u.order.id; this.pathTo(u, to); this.setAnim(u, 'walk'); if (!u.short) return; }
      else if (u.def.projectile) { o.tight = 1; if (d <= far) return; }
      else {
        const rest = this.roomAt(u, u.x, u.y, 0.9) ? null : this.restAt(u, t); u.berth = { x: u.x, y: u.y, wait: 1, of: o.id }; u.path = null;
        if (rest) { this.pathTo(u, rest); this.setAnim(u, 'walk'); } else this.setAnim(u, 'idle');
        return;
      }
    }
    }
    u.berth = null;
    if (u.short && u.repathT > 0 && u.path && u.pathI >= u.path.length && !(o.hold > 0) && !t.path) { this.setAnim(u, 'idle'); this.face(u, t.x - u.x, t.y - u.y); return; } // he stands at the end of a way that leads no further: a pause before he looks again
    if (!(o.hold > 0) && (u.repathT <= 0 || !u.path || u.pathI >= u.path.length) && !(this.map.work > BUSY)) {
      u.repathT = 0.5 + this.rnd() * 0.4;
      if (o.breach) { // others crowd round the same spot: any piece of the wall within reach will do
        const r = Math.ceil(u.def.range), i = Math.floor(u.x), j = Math.floor(u.y);
        for (let y = -r; y <= r && r < 3; y++) for (let x = -r; x <= r; x++) {
          const w = this.sides > 2 ? this.against[u.owner].reduce((q, v) => q || this.wallAt(i + x, j + y, v), null) : this.wallAt(i + x, j + y, 1 - u.owner);
          if (w && this.dist(u, w) <= u.def.range) { o.id = w.id; return; }
        }
      }
      this.pathTo(u, goal);
      const end = u.path[u.path.length - 1] || u; if (u.short || (t.def.boat && Math.hypot(end.x - u.x, end.y - u.y) < 0.6)) { // no way in, or he stands on the bank as near to the boat as he can come
        if (Math.hypot(end.x - t.x, end.y - t.y) - (t.size || 0) / 2 > far) {
          if (this.breach(u, o, goal)) return;
          if (o.auto) { u.order = null; u.path = null; u.scanT = 3; return; } // out of reach: let him be
          if (o.resume && t.def.boat) { u.order = o.resume; u.path = null; u.scanT = 3; return; } // a boat that has left the bank: on with the march
          u.repathT = 2.5;
        }
      }
    }
    if ((u.short || t.def.boat) && u.path && u.pathI >= u.path.length && !(o.hold > 0)) { this.setAnim(u, 'idle'); this.face(u, t.x - u.x, t.y - u.y); return; } // nobody walks on the spot at the end of his way
    this.walk(u, dt, goal);
  }

  // Under the shortest distance of a stone thrower or cannon. Did it choose him itself, it looks for another who stands farther off; sent at him, it goes back until it can hit him. Held at its place, it waits.
  tooClose(u, o, t, d, dt) {
    const least = this.shortest(u); u.berth = null;
    if (o.auto) { const v = this.findEnemyNear(u, range(this.players[u.owner], u.def)); u.path = u.back = null; if (v) o.id = v.id; else { u.order = o.resume || null; u.scanT = 1; } return true; }
    if (u.firm || (u.back && u.back.of !== t.id)) { u.back = null; if (u.firm) { u.path = null; this.setAnim(u, 'idle'); this.face(u, t.x - u.x, t.y - u.y); return true; } }
    if (!u.back) {
      const away = Math.atan2(u.y - t.y, u.x - t.x), r = least - d + 1.2;
      for (const k of [0, 0.5, -0.5, 1, -1, 1.5, -1.5]) { const x = u.x + Math.cos(away + k) * r, y = u.y + Math.sin(away + k) * r; if (this.map.passableAt(x, y, via(u)) && this.map.lineClear(u.x, u.y, x, y, via(u))) { u.back = { x, y, of: t.id }; break; } }
      if (!u.back) { u.path = null; this.setAnim(u, 'idle'); this.face(u, t.x - u.x, t.y - u.y); return true; } // hemmed in
      this.pathTo(u, u.back);
    }
    this.setAnim(u, 'walk'); if (!u.path || this.follow(u, dt)) { u.back = null; u.path = null; } return true;
  }

  doGather(u, o, dt) {
    if (u.carry && u.carry.n >= load(this.players[u.owner], CARRY_MAX)) { u.order = { t: 'return', then: o }; u.path = null; return; }
    if (o.beast) { this.herds.work(u, o, dt); return; }
    let t = this.byId.get(o.id);
    const gone = !t || t.dead || t.amount <= 0 || (t.kind === 'building' && (!t.built || (t.worker && t.worker !== u.id && this.farmBusy(t))));
    if (gone) {
      t = this.findNode(o.x, o.y, o.res, 16, u) || (u.owner === 0 && this.otherNode(u, o, 20)); // the player's people go a little further before they give up
      if (!t) {
        const other = u.owner === 0 && this.players[0].res[o.res] >= PLENTY ? this.nearWork(u, 14) : null, go = other && { t: 'gather', id: other.id, res: other.res, x: other.x, y: other.y }; // then to the good of which least is in store, and only then he stands
        this.idles(u, go ? 'other' : 'spent', o.res, go && go.res);
        u.order = u.carry && u.carry.n >= 1 ? { t: 'return', then: go } : go;
        u.path = null;
        return;
      }
      o.id = t.id; o.x = t.x; o.y = t.y; o.fail = 0; delete o.no; u.path = null;
    }
    const farm = t.kind === 'building';
    if (farm) t.worker = u.id;
    const reach = farm ? Math.hypot(t.x - u.x, t.y - u.y) < 1.25 : this.dist(u, t) <= 0.5;
    if (!reach && !o.spot) o.at = 0;
    if (reach) {
      if (!farm && !room.atWork(this, u, o, t, dt)) return; // to a side of it where nobody stands yet
      u.path = null; o.fail = 0; if (o.no) delete o.no;
      if (farm && t.hp < t.maxHp && this.time - (t.lastHit ?? -99) > 10) t.hp = Math.min(t.maxHp, t.hp + t.maxHp * dt / 40); // whoever works in a burnt field puts out the fire and sets it right himself
      if (this.outside(u)) return;
      this.face(u, t.x - u.x + 0.01, t.y - u.y);
      this.setAnim(u, farm ? (t.amount < t.def.food / 2 ? 'reap' : 'hoe') : { wood: 'chop', stone: 'mine', iron: 'mine', food: 'forage' }[o.res]);
      if (!u.carry || u.carry.res !== o.res) u.carry = { res: o.res, n: 0 };
      const take = Math.min(GATHER_RATE[o.res] * pace(this.players[u.owner], o.res) * (farm ? reap(this.players[u.owner]) : 1) * dt, t.amount);
      t.amount -= take; u.carry.n += take;
      if (t.amount <= 0) this.exhaust(t);
      return;
    }
    if (this.walk(u, dt, this.rect(t))) {
      u.path = null;
      if (farm ? Math.hypot(t.x - u.x, t.y - u.y) < 1.25 : this.dist(u, t) <= 0.5) return; // he has arrived: that is no failure
      // the way ended before he was there: nobody comes to it, or others stand in the way
      o.fail = (o.fail || 0) + 1;
      if (o.fail < (u.short ? 2 : 3)) return;
      (o.no ||= []).push(t.id); o.fail = 0;
      const alt = o.no.length < 9 && (this.openNode(u, o) || this.otherNode(u, o, 14) || this.otherNode(u, o, 26)); // not one of those he has tried in vain
      if (alt) { o.id = alt.id; o.x = alt.x; o.y = alt.y; return; }
      this.idles(u, 'way');
      u.order = u.carry && u.carry.n >= 1 ? { t: 'return', then: null } : null;
    }
  }
  // The next thing of the kind o.res near the man, one that he has not tried in vain (o.no) and, for the player, that has been seen.
  otherNode(u, o, far) {
    let best = null, bd = far;
    for (const e of this.ents) {
      if (e.dead || e.res !== o.res || e.kind !== 'node' || (o.no && o.no.includes(e.id)) || (u.owner === 0 && !this.exploredAt(e.x, e.y))) continue;
      const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < bd) { bd = d; best = e; }
    }
    return best;
  }
  // The nearest of its kind to which there is a way on foot and a free side to stand at: in a thick wood the nearest trees are closed in by others.
  openNode(u, o) {
    const M = this.map, N = M.size, start = Math.floor(u.y) * N + Math.floor(u.x), seen = new Set([start]), row = [start], sides = [1, -1, N, -N];
    for (let q = 0; q < row.length && q < 5000; q++) {
      const k = row[q], i = k % N, j = (k - i) / N; let full = false;
      for (const s of sides) {
        const a = i + (s === 1) - (s === -1), b = j + (s === N) - (s === -N); if (!M.inside(a, b)) continue;
        const e = this.byId.get(M.occ[b * N + a]);
        if (e && e.kind === 'node' && !e.dead && e.res === o.res && !full && !(o.no && o.no.includes(e.id)) && !(u.owner === 0 && !this.exploredAt(e.x, e.y))) {
          this.forUnitsNear(i + 0.5, j + 0.5, 0.6, (v) => { if (v !== u && !v.dead && !v.path && Math.hypot(v.x - i - 0.5, v.y - j - 0.5) < 0.5) full = true; });
          if (!full) return e;
        }
        if (!seen.has(k + s) && M.passable(a, b, u.owner)) { seen.add(k + s); row.push(k + s); }
      }
    }
    return null;
  }
  // One of the player's villagers stops for a reason of the land and not because he was told to: js/tidings.js gathers these into one message.
  idles(u, why, res, to) { if (u.owner === 0) this.events.push({ type: 'idles', id: u.id, why, res, to, x: u.x, y: u.y }); }
  exhaust(t) {
    if (t.kind === 'building') {
      // farm: reseed automatically if the owner can pay
      if (this.canAfford(t.owner, t.def.cost)) { this.pay(t.owner, t.def.cost); t.amount = fieldFood(this.players[t.owner], t.def.food); }
      else { this.events.push({ type: 'farmSpent', owner: t.owner, x: t.x, y: t.y }); this.kill(t); }
    } else this.kill(t);
  }

  doReturn(u, o, dt) {
    const drop = this.nearestDropsite(u);
    if (!drop && u.carry && !this.mission) { // no place is left to bring it to: he piles it up where he stands, and it counts all the same. So whoever has lost everything can begin again
      u.path = null; if ((o.pile = (o.pile || 0) + dt) < 5) { this.setAnim(u, 'idle'); return; }
      const n = Math.round(u.carry.n), p = this.players[u.owner]; p.res[u.carry.res] += n; p.got[u.carry.res] += n; u.carry = null; u.order = o.then || null; return;
    }
    if (!drop || !u.carry) { u.order = o.then || null; u.path = null; return; }
    const at = this.core(drop), i = Math.floor(u.x) - drop.tx, j = Math.floor(u.y) - drop.ty; // into the court, towards the stairs: whoever stands in the court has brought it,
    const wing = (x) => this.dist(u, { kind: 'building', tx: drop.tx + x, ty: drop.ty + 2, size: 1, w: 1, h: 4 }) <= 0.5; // and the wings take it in from outside. Only the gateway side takes nothing: there one goes in
    if (this.dist(u, at) <= 0.5 || (drop.plan && ((j >= 0 && j < 6 && drop.plan[j][i] === '.') || wing(0) || wing(5)))) {
      this.players[u.owner].res[u.carry.res] += Math.round(u.carry.n); this.players[u.owner].got[u.carry.res] += Math.round(u.carry.n);
      u.carry = null; u.path = null;
      u.order = o.then || null;
      return;
    }
    if (this.walk(u, dt, this.rect(at), o.dropId !== drop.id)) u.path = null;
    o.dropId = drop.id;
  }

  doBuild(u, o, dt) {
    const b = this.byId.get(o.id);
    if (!b || b.dead) { u.order = o.then || null; u.path = null; return; }
    if (b.built && b.hp >= b.maxHp) {
      u.path = null; if (u.todo && u.todo.length) { u.order = null; return; } // the player has given him the next thing to do
      if (b.type === 'farm' && !this.farmBusy(b)) { u.order = { t: 'gather', id: b.id, res: 'food', x: b.x, y: b.y }; return; }
      let next = null, nd = 14;
      for (const e of this.active) {
        if (e.kind === 'building' && e.owner === u.owner && !e.built && !e.dead) {
          const d = Math.hypot(e.x - u.x, e.y - u.y);
          if (d < nd) { nd = d; next = e; }
        }
      }
      if (next) { u.order = { t: 'build', id: next.id, then: o.then || null }; return; }
      // nothing left to build: go and gather near a storehouse or grove just built
      const res = b.type === 'farm' ? 'food' : null;
      const near = b.def.takes ? this.findNode(b.x, b.y, b.def.takes, 7, u) : b.def.dropsite && b.type !== 'fort' ? this.nearestAnyNode(b.x, b.y, 7) : res ? this.findNode(b.x, b.y, res, 8, u) : null;
      const then = u.owner === 0 && !near && o.then && ['gather', 'return'].includes(o.then.t) ? null : o.then || null; // the player's people do not go to work that nobody gave them: they wait beside the tower or house they have built, and the button Idle finds them
      u.order = near ? { t: 'gather', id: near.id, res: near.res, x: near.x, y: near.y } : then || !u.owner ? then : null;
      if (!u.order) this.idles(u, 'done');
      return;
    }
    const there = this.dist(u, b) <= 0.5; if (!there && !o.spot) o.at = 0;
    if (there) {
      if (!room.atWork(this, u, o, b, dt)) return;
      u.path = null;
      if (this.outside(u)) return; // nobody builds a house round himself
      this.face(u, b.x - u.x + 0.01, b.y - u.y);
      this.setAnim(u, 'build');
      if (!b.built) {
        b.progress += dt * raise(this.players[b.owner]) / this.timeOf(b);
        b.hp = Math.min(b.maxHp, Math.max(b.hp, b.progress * b.maxHp));
        if (b.progress >= 1) {
          b.built = true; b.progress = 1;
          this.recomputePopCap(b.owner);
          if (b.def.door) this.stand(b, false), this.stand(b, true); // the leaves open for their owner from now on
          this.events.push({ type: 'built', owner: b.owner, x: b.x, y: b.y, name: b.def.name, what: b.type }); raised(this, b);
          if (b.def.sacred) { b.seen = true; this.tell(b, 'done'); }
        }
      } else b.hp = Math.min(b.maxHp, b.hp + (b.maxHp / (this.timeOf(b) * 1.5)) * dt);
      return;
    }
    if (this.walk(u, dt, this.rect(b))) { u.path = null; if (u.short && (o.fail = (o.fail || 0) + 1) > 8) { u.order = o.then || null; if (!u.order) this.idles(u, 'build'); } }
  }
  // For a builder of the player who had no work before (new, or called from idleness): of what lies within twelve steps, the good of which least is in store. Not in the middle of a battle: there he stays where he was sent.
  nearWork(u, far = 12) {
    const V = this.task?.village; if (u.owner !== 0 || (this.mission && !(V && (V.t0 === null || V.free)))) return null; // in a battle only while the village is built, and in the long war for the camps (js/missions/goon.js)
    const have = { ...this.players[0].res }; let best = null, low = Infinity;
    for (const v of this.active) if (v.type === 'villager' && v.owner === 0 && !v.dead && v !== u) { const r = v.order && (v.order.res || (v.order.then && v.order.then.res)); if (r in have) have[r] += 80; } // so that not all go to the same
    for (const [res, more] of [['food', 0], ['wood', 0], ['iron', 200], ['stone', 300]]) { if (have[res] + more >= low) continue; const n = this.findNode(u.x, u.y, res, far, u); if (n && this.exploredAt(n.x, n.y)) { best = n; low = have[res] + more; } } // food and wood first
    return best;
  }
  nearestAnyNode(x, y, maxD) {
    let best = null, bd = maxD;
    for (const e of this.ents) {
      if (e.kind !== 'node' || e.dead || e.def.wet) continue;
      const d = Math.hypot(e.x - x, e.y - y);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }

  updateBuilding(b, dt) {
    if (!b.built || b.owner < 0) return;
    if (b.def.sacred) { this.guard(b, dt); return; }
    if (!this.mission) { if (b.def.door) beam(this, b); else quench(this, b, dt); }
    if (b.guests && b.guests.some((u) => u.dead)) b.guests = b.guests.filter((u) => !u.dead); // whom a battle has taken off the field
    if (b.guests) for (const u of b.guests) if (u.hp < u.maxHp) u.hp = Math.min(u.maxHp, u.hp + u.maxHp * 0.012 * dt);
    if (b.type === 'tower') this.leaveFire(b);
    if (b.queue.length) {
      const q = b.queue[0], def = queued(q.type), p = this.players[b.owner];
      if (q.t < def.time) q.t += UNITS[q.type] && q.type !== 'villager' ? dt * drill(p) * (b.owner === 0 ? swift(this) : 1) : dt;
      const full = b.popBlocked; b.popBlocked = false;
      if (q.t >= def.time) {
        if (IMPROVEMENTS[q.type]) { b.queue.shift(); learn(this, b.owner, q.type); }
        else if (!UNITS[q.type]) { b.queue.shift(); this.enterAge(b.owner, +q.type.slice(3)); }
        else if (p.pop + def.pop <= p.popCap) { b.queue.shift(); this.spawn(b, q.type); }
        else { b.popBlocked = true; if (!full) this.events.push({ type: 'full', owner: b.owner }); }
      }
    }
    if (b.studies && b.studies.length) for (const k of studied(this, b, dt)) learn(this, b.owner, k); // the Vidyapitha: every study runs by itself
    if (b.def.turns) serve(this, b, dt);
    else if (b.def.atk) {
      b.cooldown -= dt;
      if (b.cooldown <= 0) {
        const age = this.players[b.owner].age, far = reachOf(b.type, age) + slits(this.players[b.owner], b.type) + b.size / 2, n = this.bows(b), foes = n ? this.foesOf(b, far, n) : [];
        if (b.aim && n) { const t = this.aimed(b, far); if (t) { foes.length = 0; for (let k = 0; k < n; k++) foes.push(t); } } // the player has pointed at somebody: all shoot at him
        if (foes.length) {
          foes.forEach((t, k) => this.shoot(b, t, b.def, k * 0.16, k));
          b.cooldown = b.def.cooldown;
        }
        else b.cooldown = 0.4;
      }
    }
  }
  // The enemy whom the player has pointed out to this building, as long as he can be hit.
  aimed(b, far) { const t = this.byId.get(b.aim); if (!t || t.dead || t.fled || t.housed || !this.foe(t.owner, b.owner)) { delete b.aim; return null; } return this.wallward(b, t) - (t.kind === 'building' ? t.size / 2 : 0) <= far && !(this.shortest(b) && this.dist(b, t) < this.shortest(b)) ? t : null; }
  // Point out an enemy to towers, halls and forts. Gives how many of them can hit him from where they stand.
  cmdAim(list, t) { let n = 0; for (const b of list) if (b.kind === 'building' && b.def.atk && b.built && !b.dead) { b.aim = t.id; if (this.aimed(b, reachOf(b.type, this.players[b.owner].age) + slits(this.players[b.owner], b.type) + b.size / 2)) { n++; b.cooldown = Math.min(b.cooldown, 0.1); } } return n; }
  // Whom each of the n archers of a building shoots at: they share the nearest enemies among them, those on the left of the picture for the man on the left.
  foesOf(b, far, n) {
    const t = this.findEnemyNear(b, far, true), foes = [];
    if (!t || n < 2) return t ? [t] : foes;
    this.forUnitsNear(b.x, b.y, far + 4, (v) => { if (v !== t && this.foe(v.owner, b.owner) && !v.dead && !v.fled && !v.def.caravan && this.wallward(b, v) <= far) foes.push(v); });
    foes.sort((p, q) => Math.hypot(p.x - b.x, p.y - b.y) - Math.hypot(q.x - b.x, q.y - b.y) || p.id - q.id); foes.unshift(t);
    const few = foes.slice(0, n).sort((p, q) => (p.x - p.y) - (q.x - q.y) || p.id - q.id);
    return Array.from({ length: n }, (_, k) => few[Math.floor(k * few.length / n)]);
  }
  // The count of a finished wonder. It rests while enemy soldiers alone hold the ground around it.
  guard(b, dt) {
    b.watchT = (b.watchT || 0) - dt;
    if (b.watchT <= 0) {
      b.watchT = 0.5;
      const n = [0, 0], r = b.size / 2 + 6; // n: friends of the wonder, enemies
      this.forUnitsNear(b.x, b.y, r, (v) => { if (!v.dead && !v.fled && v.type !== 'villager' && Math.hypot(v.x - b.x, v.y - b.y) <= r) n[this.foe(v.owner, b.owner) ? 1 : 0]++; });
      if (n[1] >= 3 && !n[0]) b.heldT = (b.heldT || 0) + 0.5; else b.heldT = 0;
      const held = b.heldT >= 6;
      if (held !== !!b.held) { b.held = held; this.tell(b, held ? 'held' : 'free'); }
    }
    if (b.held) return;
    const was = b.count;
    b.count -= dt;
    for (const m of [240, 60]) if (was > m && b.count <= m) this.tell(b, 'left', m / 60);
    if (b.count <= 0 && !this.kept) { b.count = 0; this.wonderWon = true; this.over = this.foe(0, b.owner) ? 'defeat' : 'victory'; this.winner = b.owner; }
  }
  tell(b, what, n) {
    const mine = b.owner === 0, name = nameOf(b.type, b.style), who = PLAYERS[b.owner].name, min = Math.round(b.def.count / 60);
    const text = {
      begun: mine ? `Work on the ${name} has begun. ${this.sides > 2 ? 'The other kingdoms' : PLAYERS[1].name} will hear of it, so keep soldiers near.` : `${who} has begun to build a ${name}.`,
      done: mine ? `The ${name} is finished. Guard the ground around it for ${min} minutes and the match is yours.` : `${who} has finished its ${name}. Hold the ground around it within ${min} minutes, or ${who} wins.`,
      held: mine ? `Enemy soldiers hold the ground around the ${name}. The count has stopped: drive them off.` : `Your soldiers hold the ground around the ${name}. The count has stopped.`,
      free: `The ground around the ${name} is free again, and the count goes on.`,
      left: mine ? `${n} more minute${n > 1 ? 's' : ''} for the ${name}. Hold on.` : `Only ${n} minute${n > 1 ? 's' : ''} left before ${who} wins with its ${name}.`,
    }[what];
    this.events.push({ type: 'say', text, bad: what === 'held' ? mine : what === 'free' ? !mine : !mine });
    this.events.push({ type: 'land', x: b.x, y: b.y });
  }
  // How much wood and how many houses stand before this tile, as the player looks at it: 0 to 4.
  veiled(i, j) {
    let n = 0;
    for (let k = 1; k <= 4; k++) if ([[k, k], [k + 1, k], [k, k + 1]].some(([a, c]) => { const e = this.map.inside(i + a, j + c) && this.byId.get(this.map.occ[this.map.idx(i + a, j + c)]); return e && !e.dead && (e.type === 'tree' || (e.kind === 'building' && e.type !== 'farm')); })) n++;
    return n;
  }
  // The free ground round a building on which its people step out: the nearest piece, the one towards the hall if there are several, and not a mere gap among trees,
  // so that nobody finds himself beyond a wall or a river. null: there is none.
  homeSide(b) {
    const map = this.map, x0 = b.tx - 7, y0 = b.ty - 7, x1 = b.tx + b.size + 6, y1 = b.ty + b.size + 6, seen = new Set(), hall = this.active.find((e) => e.type === 'town' && e.owner === b.owner && e.built && !e.dead) || b;
    const fixed = (x, y) => { const e = map.inside(x, y) && this.byId.get(map.occ[map.idx(x, y)]); return !e || e.dead || !!e.def.line || !!e.def.door; }; // water, rock, the edge of the land, a wall: no way over it
    let best = null, bv = 1e9;
    for (let r = 1; r <= 7 && bv >= 1e4; r++) for (let j = b.ty - r; j < b.ty + b.size + r; j++) for (let i = b.tx - r; i < b.tx + b.size + r; i++) {
      if (!map.passable(i, j) || seen.has(map.idx(i, j))) continue;
      const piece = new Set([map.idx(i, j)]), row = [[i, j]]; let near = 1e9, shut = false; seen.add(map.idx(i, j));
      for (let q = 0; q < row.length; q++) {
        const [x, y] = row[q]; near = Math.min(near, Math.hypot(x + 0.5 - hall.x, y + 0.5 - hall.y));
        for (const [u, v] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) { const k = map.idx(u, v); if (!map.passable(u, v)) { if (fixed(u, v)) shut = true; continue; } if (u < x0 || v < y0 || u > x1 || v > y1 || seen.has(k)) continue; seen.add(k); piece.add(k); row.push([u, v]); }
      }
      const value = near + (row.length < 12 && !shut ? 1e4 : 0); if (value < bv) { bv = value; best = piece; }
    }
    return best;
  }
  spawn(b, type) {
    if (b.def.wharf) { const u = launch(this, b, type); trained(this, u); return u; }
    // pick the free tile around the footprint closest to the rally point (or the front)
    const { x: tx, y: ty } = this.front(b);
    let best = null, bd = 1e9;
    const side = b.owner ? null : this.homeSide(b);
    for (const full of UNITS[type].great ? [true, false] : [false]) for (let r = full ? 2 : 1; r <= (side ? 7 : full ? 5 : 3) && (!best || (side && !b.rally && r <= 4)); r++) { // the player's men may take a few steps more to a place where he sees them
      for (let j = b.ty - r; j < b.ty + b.size + r; j++) for (let i = b.tx - r; i < b.tx + b.size + r; i++) {
        if (i >= b.tx && i < b.tx + b.size && j >= b.ty && j < b.ty + b.size) continue;
        if (side ? !side.has(this.map.idx(i, j)) : !this.map.passable(i, j)) continue;
        if (full && this.map.room(i, j, b.owner) < 2) continue; // a great machine comes out where its whole body has room
        const d = Math.hypot(i + 0.5 - tx, j + 0.5 - ty) + (b.rally || b.owner ? 0 : this.veiled(i, j) * 2);
        if (d < bd) { bd = d; best = [i, j]; }
      }
    }
    if (!best) best = [b.tx - 1, b.ty - 1];
    const u = this.addUnit(type, b.owner, best[0] + 0.5, best[1] + 0.5); this.stats[b.owner].raised = (this.stats[b.owner].raised || 0) + 1; trained(this, u); if (type === 'caravan') { this.events.push({ type: 'trained', owner: b.owner, x: u.x, y: u.y, unit: type }); trade.begin(this, u, b); return u; }
    this.events.push({ type: 'trained', owner: b.owner, x: u.x, y: u.y, unit: type });
    if (b.rally) {
      const t = b.rally.id ? this.byId.get(b.rally.id) : null;
      const more = type === 'villager' && b.rally.res && (!t || t.dead || (t.type === 'farm' && this.farmBusy(t))) ? this.findNode(b.rally.x, b.rally.y, b.rally.res, b.owner ? 12 : 20, u) || ((t && !t.dead) || !b.owner ? this.nearWork(u, 14) : null) : null; // the grove he was meant for is used up: the next one; is none left, the player's man takes other work near by and does not stand at the empty place
      if (t && t.kind === 'unit' && orders.joins(this, u, t)) { b.rally.x = t.x; b.rally.y = t.y; }
      else if (more) this.cmdGather([u], more);
      else if (t && !t.dead && (t.res || t.kind === 'beast') && type === 'villager') this.cmdGather([u], t);
      else if (type === 'villager' || b.owner || this.mission) this.cmdMove([u], b.rally.x, b.rally.y, type !== 'villager' && !(b.owner === 0 && this.task?.village?.t0 === null)); // while the village is built new men only walk to the gathering point: they must not begin the battle
      else { const s = this.placeInRow(u, b.rally.x, b.rally.y); this.cmdMove([u], s.x, s.y, true); }
      if (b.rally.auto && u.order) u.order.own = 1; // a gathering point that the battle has set is no order of the player
      if (b.rally.via && u.order) { const calm = type === 'villager' || (b.owner === 0 && this.task?.village?.t0 === null); for (const p of [...b.rally.via].reverse()) u.order = { t: calm ? 'move' : 'amove', x: p.x, y: p.y, then: u.order }; u.path = null; } // in stages
    } else if (!b.owner && type !== 'villager') { // nobody has said where: beside the house, not before it, one next to the other (js/gathering.js)
      let y = groundOf(this, b), s = y && this.placeInRow(u, y.x, y.y, y, b); if (y && !s) { y = groundOf(this, b, true); s = y && this.placeInRow(u, y.x, y.y, y, b); } /* that ground is full: the next one */ if (s) { this.cmdMove([u], s.x, s.y, false); if (u.order) { u.order.look = 1; if (this.mission) u.order.own = 1; } }
    }
    return u;
  }

  // The next free place in rows round a point: facing the player, seven or so side by side, the front row first.
  placeInRow(u, x, y, yard = null, house = null) {
    const busy = [], q = Math.SQRT1_2, wide = yard ? yard.r * 3 + 1 : 12, step = (n) => (n % 2 ? 1 : -1) * Math.ceil(n / 2); // 0, 1, -1, 2, -2 ...
    this.forUnitsNear(x, y, 14, (v) => { if (v !== u && !v.dead && v.owner === u.owner) busy.push(v.order && (v.order.t === 'move' || v.order.t === 'amove') ? { x: v.order.x, y: v.order.y, s: Game.roomOf(v.def) } : { x: v.x, y: v.y, s: Game.roomOf(v.def) }); });
    const w = this.map.passableAt(x, y, via(u)) && this.map.occ[this.map.idx(Math.floor(x), Math.floor(y))] === 0;
    for (let r = 0; w && r < 13; r++) for (let n = 0; n < wide; n++) {
      const c = step(n) * 0.74, d = (yard ? yard.r * 0.7 : 0) - r * 0.86, px = x + c * q + d * q, py = y - c * q + d * q, i = Math.floor(px), j = Math.floor(py);
      if (!this.map.passable(i, j, via(u)) || this.map.occ[this.map.idx(i, j)] || (house && !fits(this, house, yard, px, py)) || !giant.roomy(this, u, px, py) || (r + n && !this.map.lineClear(x, y, px, py, via(u)))) continue;
      if (busy.every((v) => Math.hypot(v.x - px, v.y - py) >= Math.max(0.62, v.s + Game.roomOf(u.def)))) return { x: px, y: py };
    }
    return house ? null : { x, y };
  }

  // ------------------------------------------------------------ combat
  // Where a heavy shot at somebody comes down: where he stands; or, when the gunners have learnt to reckon (`lead`), where he will be after `secs` if he goes straight on.
  landsAt(t, secs) {
    const w = secs && t.path && t.anim === 'walk' ? t.path[t.pathI] : null; if (!w) return { x: t.x, y: t.y };
    const d = Math.hypot(w.x - t.x, w.y - t.y) || 1, go = Math.min(d, this.speedOf(t) * secs); return { x: t.x + (w.x - t.x) / d * go, y: t.y + (w.y - t.y) / d * go };
  }
  shoot(src, t, def, wait = 0, man = 0) { // wait: seconds until this arrow leaves; man: which archer of a building shoots it
    if (src.def && src.def.boat && src.def.arc < 4) src = { ...src, ...bow(src) }; // the gun stands in the bows
    const d = Math.hypot(t.x - src.x, t.y - src.y);
    const dur = Math.max(0.12, d / (def.lob ? 6.5 : def.projectile === 'ball' ? 24 : 13)), at = !this.mission && t.kind === 'unit' && heavy(def) ? this.landsAt(t, leads(this.players[src.owner], def) ? dur : 0) : null; // at: a ball or a stone flies to a place, not after a man
    this.projectiles.push({
      sx: src.x, sy: src.y, sz: src.kind === 'building' ? 1.6 : 0.8, x: src.x, y: src.y, z: 1,
      tx: at ? at.x : t.x, ty: at ? at.y : t.y, id: t.id, t: -wait, dur, ...(at && { fixed: 1 }), def, owner: src.owner, srcId: src.id, man,
    });
    if (!wait) this.events.push({ type: 'shoot', by: src.id, sound: def.sound, x: src.x, y: src.y, many: src.kind === 'building' });
  }
  updateProjectiles(dt) {
    for (const p of this.projectiles) {
      let t = this.byId.get(p.id);
      if (t && !t.dead && !p.fixed) { p.tx = t.x; p.ty = t.y; }
      p.t += dt;
      const k = Math.max(0, Math.min(1, p.t / p.dur));
      p.x = p.sx + (p.tx - p.sx) * k; p.y = p.sy + (p.ty - p.sy) * k;
      p.z = p.sz * (1 - k) + 0.5 * k + Math.sin(k * Math.PI) * Math.min(1.6, p.dur * 2.2);
      if (k < 1) continue;
      p.done = true; const src = this.byId.get(p.srcId);
      if (p.fixed) { // whoever stands where it comes down is struck, he or another; those close by half as hard; and often nobody
        let near = 0.45; const was = t; t = null; this.forUnitsNear(p.tx, p.ty, 2, (v) => { if (v.dead || !this.foe(v.owner, p.owner)) return; const off = Math.hypot(v.x - p.tx, v.y - p.ty) - v.def.radius - (v === was ? 0.1 : 0); if (off < near) { near = off; t = v; } });
      }
      if (t && !t.dead) this.damage(p.def, p.owner, src, t);
      if (p.def.splash) this.forUnitsNear(p.tx, p.ty, p.def.splash + 1, (v) => { // a cannon ball ploughs on through whoever stands close
        if (v !== t && !v.dead && this.foe(v.owner, p.owner) && Math.hypot(v.x - p.tx, v.y - p.ty) <= p.def.splash * Game.wide) this.damage(p.def, p.owner, src, v, 0.5);
      });
    }
    if (this.projectiles.some((p) => p.done)) this.projectiles = this.projectiles.filter((p) => !p.done);
  }
  strike(u, t) {
    this.damage(u.def, u.owner, u, t);
    this.events.push({ type: 'hit', x: t.x, y: t.y, id: t.id, from: u.id, sx: u.x, sy: u.y, flesh: t.kind === 'unit', heavy: u.def.cls === 'elephant' || !!u.def.walls });
    if (u.def.sweep) { let n = u.def.sweep - 1; this.forUnitsNear(u.x, u.y, 2, (v) => { if (n > 0 && v !== t && !v.dead && !v.fled && this.foe(v.owner, u.owner) && this.dist(u, v) <= u.def.range + 0.35) { n--; this.damage(u.def, u.owner, u, v, 0.7); } }); }
    if (u.def.splash) {
      this.forUnitsNear(t.x, t.y, u.def.splash + 1, (v) => {
        if (v !== t && !v.dead && this.foe(v.owner, u.owner) && Math.hypot(v.x - t.x, v.y - t.y) <= u.def.splash * Game.wide) {
          this.damage(u.def, u.owner, u, v, 0.5);
        }
      });
    }
  }
  damage(def, owner, src, t, scale = 1) {
    if (!(def.atk > 0)) return; // no weapon, no blow: a missing atk is nothing, and nothing is never rounded up to one
    if (t.kind === 'beast') { this.herds.hit(t, def, src); return; }
    if (t.housed || t.swim || t.climb) return; // nobody is struck down from a rope
    const cls = t.kind === 'building' ? 'building' : t.def.cls; if (!this.mission && src && src.x !== undefined && shoots(def)) scale *= edge(this.map, src, t); // from a slope down, or up at one
    const mult = ((def.bonus && def.bonus[cls]) || (!this.mission && def.open && def.open[cls]) || 1) * (t.def.frail && def.projectile ? t.def.frail : 1) * (t.def.sheds && def.projectile && def.projectile !== 'ball' ? t.def.sheds : t.def.hewn && (def.cls === 'inf' || def.cls === 'villager') ? t.def.hewn : t.def.hewn && def.cls === 'cav' ? 0.6 : 1);
    const more = t.kind === 'unit' ? plate(this.players[t.owner], t.def) : 0; // js/vidya.js
    const axes = this.mission && t.base && t.kind === 'building' && (this.task?.foe?.hall === t.id || this.task?.village?.free?.camps?.some((c) => c.hall === t.id)) && src && src.kind === 'unit' && !def.projectile ? AXES : 0; // the main house of an enemy camp: many battles have no elephants and no engines, and there the men break it with axes and fire
    const dmg = Math.max(t.def.sheds && def.projectile && def.projectile !== 'ball' ? 0.2 : 1, axes, def.atk * force(this.players[owner], def) * (t.kind === 'building' ? breach(this.players[owner], def) : 1) * mult * scale - (t.kind === 'building' ? armorOf(t.type, this.players[t.owner].age) : def.pierce ? Math.min((t.def.armor || 0) + more, Math.max(0, (t.def.armor || 0) + more - def.pierce)) : (t.def.armor || 0) + more));
    if (t.fled || t.def.sacred || t.def.caravan || t.def.inn) return;
    if (!Number.isFinite(dmg)) return; // a thing without a weapon strikes nobody, and health always stays a number
    const held = this.mission && t.owner === 0 && t.def.hero && t.hp < t.maxHp * 0.45 ? 0.4 : 1; // round a wounded leader the men close up with their shields: there is time to bring him out
    t.hp -= t.guests && t.owner === 0 && this.mission ? doors(this, t, dmg) : dmg * held; // the leader is inside: js/missions/chief.js
    if (t.def.flees && t.hp <= 0) { // a leader fights until nothing is left, and is then wounded and out of the fight; see retired() and js/missions/porus.js
      t.hp = 1; t.fled = true; t.order = null; t.path = null; if (t.owner > 0 && !t.downed) { t.downed = this.time; this.events.push({ type: 'carried', x: t.x, y: t.y, owner: t.owner, name: t.def.name, rides: true }); }
    }
    t.lastHit = t.hit0 = this.time; if (t.def.hero) t.by = src ? src.type : '';
    if (t.def.boat) this.events.push({ type: 'timber', x: t.x, y: t.y, sx: src?.x, sy: src?.y, id: t.id, ball: def.projectile === 'ball' });
    else if (t.kind === 'unit') this.events.push({ type: 'bleed', x: t.x, y: t.y, sx: src?.x, sy: src?.y, big: t.def.cls === 'elephant', dead: t.hp <= 0 && !t.def.hero,
      by: src?.type, from: src?.id, blow: src?.blow, on: t.type, dir: t.dir, high: t.def.cls === 'cav' || t.def.cls === 'chariot', shot: !!(def.projectile || !def.cls), ball: def.projectile === 'ball', splash: scale < 1 });
    if (!t.alertT || this.time - t.alertT > 12) {
      t.alertT = this.time;
      this.events.push({ type: 'attacked', id: t.id, owner: t.owner, x: t.x, y: t.y, building: t.kind === 'building' });
    }
    if (t.hp <= 0) {
      if (t.kind === 'unit' && t.def.hero) { this.carry(t); return; }
      this.kill(t, owner);
      if (owner >= 0) this.stats[owner][t.kind === 'building' ? 'razed' : 'killed']++;
      return;
    }
    if (!src || src.dead) return;
    if (t.def.heals && t.kind === 'unit') { healing.away(this, t, src); }
    if (t.warded || t.vyuha) orders.struck(this, t, src);
    if (t.kind === 'unit' && t.def.cls === 'villager') { this.flee(t, src); if (t.owner) this.forUnitsNear(t.x, t.y, 5, (v) => { if (v !== t && v.type === 'villager' && v.owner === t.owner && !v.dead && !v.housed && Math.hypot(v.x - t.x, v.y - t.y) < 5) this.flee(v, src); }); } // the rival's run in together
    // fight back, and call idle friends nearby
    const lord = t.kind === 'unit' && t.owner === 0 && !!t.def.hero && !!src && src.kind === 'unit'; // the player's leader is struck: his men within 15 steps who have nothing to do come and fight for him, and are not called back half way
    const wide = lord || !this.mission && t.kind === 'building' && src && src.kind === 'unit'; // in an open match no soldier stands and watches while a house of his town burns in sight
    const home = !(this.time < this.homeT) && !this.mission && t.owner === 0 && src.kind === 'unit' && (t.kind === 'building' || t.def.cls === 'villager') && this.inTown(t, t.def.cls === 'villager' ? HELP : TOWN); // in the own town everybody who has nothing to do comes, from whichever end of it; asked once a second
    if (home) this.homeT = this.time + 1;
    // Who stands together answers together: in an open match the comrades within MATES steps who have nothing to do come too, and go back to their places afterwards. Not who was told to hold his ground or lies in wait. Asked once a second for each man who is struck.
    const mates = !this.mission && !home && !lord && t.kind === 'unit' && t.def.cls !== 'villager' && src.kind === 'unit' && src.def.atk > 0 && !(this.time < t.cryT); if (mates) t.cryT = this.time + 1;
    const came = [], free = (v) => !v.order && !v.firm && v.owner === t.owner && !(v.vyuha && orders.lying(v));
    const respond = (v, near = true) => {
      if (v.def.heals || (v.def.walls && src.kind !== 'building') || (v.def.near && this.dist(v, src) < this.shortest(v))) return;
      if (v.dead || v.fled || v.owner !== t.owner || ((src.def.boat || v.def.boat || v.swim) && !reaches(v, src, v.def.range)) || v.def.cls === 'villager' || (v.firm && !this.steps(v) && this.dist(v, src) > range(this.players[v.owner], v.def) + 0.05) || !this.within(v, src)) return;
      if (!v.order || (v.order.t === 'attack' && (v.order.auto || v.order.breach) && this.byId.get(v.order.id)?.kind === 'building')) {
        if (v.order && v.order.breach && src.kind === 'building') return;
        this.posted(v); v.order = { t: 'attack', id: this.meant(v, src).id, auto: true, resume: v.order && v.order.resume }; v.path = null; if (wide || home || !near) v.order.far = true;
      }
    };
    if (t.kind === 'unit') respond(t);
    // On his way to somebody farther off by his own choice, and another strikes him here: he turns on that one. Whoever the player has pointed at comes first, as ever.
    if (!this.mission && t.kind === 'unit' && src.kind === 'unit' && src.def.atk > 0 && !t.def.heals && !t.def.walls && t.def.cls !== 'villager' && t.order && t.order.t === 'attack' && t.order.id !== src.id && (t.order.auto || (t.order.resume && t.order.resume.t === 'amove'))) { const q = this.byId.get(t.order.id), far = range(this.players[t.owner], t.def); if (q && q.kind === 'unit' && this.dist(t, q) > far + 0.4 && this.dist(t, src) <= far + 0.4 && this.dist(t, src) >= this.shortest(t)) { t.order.id = src.id; t.path = null; } }
    // Sent at a building, and somebody who stands near strikes one of them: he and those beside him answer first, and then go on with the building. Elephants and engines are not put off their work. Open matches, and the war for the camps after a battle: there nobody stands at a tent and lets himself be struck down (Umberkhind, 29:38).
    const answer = (v) => {
      const o = v.order; if (!o || o.t !== 'attack' || o.auto || o.resume || v.dead || v.owner !== t.owner || !['inf', 'archer', 'cav', 'chariot'].includes(v.def.cls) || this.byId.get(o.id)?.kind !== 'building' || this.dist(v, src) > Math.max(4, range(this.players[v.owner], v.def))) return;
      v.order = { t: 'attack', id: src.id, resume: o, from: { x: v.x, y: v.y } }; v.path = null;
    };
    if ((!this.mission || this.task?.village?.free) && t.owner === 0 && t.kind === 'unit' && src.kind === 'unit' && src.def.atk > 0) this.forUnitsNear(t.x, t.y, 5, (v) => { if (Math.hypot(v.x - t.x, v.y - t.y) < 5) answer(v); });
    const call = home ? 2 * TOWN : lord ? 15 : wide ? 17 : t.kind === 'building' || t.def.cls === 'villager' ? 10 : mates ? MATES : t.def.hero ? 8.5 : 6; // a cry from the houses carries farther, and nobody stands and watches when the leader is struck
    this.forUnitsNear(t.x, t.y, call, (v) => { const d = Math.hypot(v.x - t.x, v.y - t.y); if (d >= call || (home && d >= 17 && !this.inTown(v, HELP))) return; const near = !mates || d < 6; if (near) respond(v); else if (free(v)) { respond(v, false); if (v.order) came.push(v); } });
    for (const u of came) this.forUnitsNear(u.x, u.y, 3.5, (v) => { if (free(v) && Math.hypot(v.x - u.x, v.y - u.y) < 3.5) respond(v, false); }); // a troop comes as a whole, not only its nearer half
  }
  // Villagers at work run from a soldier to the nearest hall or tower that shoots, wait there a moment, and then go on with their work.
  flee(u, src) {
    const o = u.order;
    if (this.mission || src.kind !== 'unit' || src.def.cls === 'villager' || u.fleeT > this.time || (o && !['gather', 'return', 'build'].includes(o.t))) return;
    let safe = null, bd = 30;
    for (const b of this.active) if (b.kind === 'building' && b.owner === u.owner && b.built && b.def.atk && !b.dead) { const d = this.dist(u, b); if (d > 2.5 && d < bd) { bd = d; safe = b; } }
    if (!safe) return;
    u.fleeT = this.time + 14;
    if (u.owner) { const b = this.shelterFor(u, null, 30); if (b) { u.order = { t: 'enter', id: b.id, then: o }; u.path = null; return; } } // the rival's go inside; js/ai.js calls them out
    const dx = safe.x - src.x, dy = safe.y - src.y, d = Math.hypot(dx, dy) || 1, r = safe.size / 2 + 1.5; // behind it, as seen from the enemy
    const at = this.map.nearestPassable(Math.floor(safe.x + (dx / d) * r), Math.floor(safe.y + (dy / d) * r), 6);
    if (!at) return;
    this.cmdMove([u], at[0] + 0.5, at[1] + 0.5);
    u.order.then = { t: 'wait', left: 5, then: o };
  }
  // Whoever has a name is never shown as dead: badly wounded, and carried away from the field at once. A battle that hangs on them asks for them as before and does not find them.
  carry(u) {
    if (u.dead) return; u.dead = true; u.hp = 0; this.players[u.owner].pop -= u.def.pop;
    for (const l of this.task?.leaders || []) if (l.id === u.id) { l.now = 0; l.out = 1; }
    if (this.task && u.owner === 1) (this.task.hauled ||= []).push(u.type); // js/missions/foecamp.js
    this.events.push({ type: 'carried', x: u.x, y: u.y, owner: u.owner, name: u.def.name });
  }
  kill(e, by = -1) { // by: the side whose doing it is
    if (e.dead) return;
    if (e.kind === 'unit' && e.def.hero && e.sent !== true) { this.carry(e); return; }
    e.dead = true; this.sweepT = 0; gone(this, e, by);
    if (e.kind === 'unit') {
      this.players[e.owner].pop -= e.def.pop;
      if (e.sent !== true) this.stats[e.owner].lost++; // sent: 1 or true, who leaves the field by the story
      this.corpses.push({ type: e.type, id: e.id, owner: e.owner, x: e.x, y: e.y, dir: e.dir, t: 0 }); if (e.def.boat) founder(this, e, this.corpses[this.corpses.length - 1]);
      this.events.push({ type: 'death', what: e.type, sent: e.sent === true, given: e.given, by, x: e.x, y: e.y, owner: e.owner, cls: e.def.cls, dir: e.dir, drawn: e.def.cls === 'gun' && !e.def.lob && !e.def.front && e.anim === 'walk', wreck: !this.mission && e.def.cls === 'gun' && (e.def.lob || e.def.front) });
    } else if (e.kind === 'building') {
      this.stand(e, false); if (e.guests) this.cmdOut(e); this.trod.flat(e, this.time);
      if (e.built && !e.def.walkable && !e.def.passive && (e.owner === 0 || e.seen)) this.yards.push({ id: e.id, x: e.x, y: e.y, tx: e.tx, ty: e.ty, w: e.w, h: e.h, size: e.size, type: e.type, owner: e.owner, built: true, pitched: e.pitched, age: this.players[e.owner]?.age || 1 });
      for (let n = e.queue.length - 1; n >= 0; n--) this.cmdCancel(e, n);
      if (e.studies) dropAll(this, e); // what was being studied stops; the cost comes back like that of a queue
      if (e.owner >= 0) this.recomputePopCap(e.owner); if (e.type === 'town' && e.built) this.hallFell(e.owner);
      if ((e.type !== 'farm' || e.amount > 0) && !e.def.sacred && (e.built || e.progress > 0.4)) this.ruins.push({ kind: 'ruin', type: e.type, pitched: e.pitched, owner: e.owner, x: e.x, y: e.y, size: e.size, w: e.w, h: e.h, look: e.def.turns ? e.dir ?? 1 : e.def.plan || e.def.wharf ? e.look ?? e.id : e.id, age: e.style || this.players[e.owner].age, t: 0 });
      if (e.type !== 'farm') this.events.push({ type: 'collapse', what: e.type, tent: e.pitched, id: e.id, age: e.style || this.players[e.owner]?.age, built: !!e.built, sent: !!e.sent, by, x: e.x, y: e.y, owner: e.owner, size: e.w ? 2 : e.size });
    } else {
      this.stand(e, false);
    }
  }

  // The hall is lost, the match is not: his villagers can build a new one, and he is told so.
  hallFell(owner) {
    if (owner || !this.homes() || this.active.some((b) => b.type === 'town' && b.owner === owner && !b.dead)) return;
    const hands = this.active.some((u) => u.type === 'villager' && u.owner === owner && !u.dead), c = NEW_HALL;
    this.events.push({ type: 'say', text: hands ? `Your Royal Hall has fallen. Your villagers can build a new one: ${c.wood} wood, ${c.stone} stone.` : 'Your Royal Hall has fallen, and you have no villager to build a new one.', bad: true });
  }
  // Between enemies everybody keeps a little room round himself, about as much as his body needs: they close up until their shields nearly touch. All that presses on
  // a man in one step is added up first and then moves him once, never faster than a slow walk; a trifle too close is close enough, so that nobody trembles. Who fights keeps his place.
  // People of one side never push each other: they pass close by, and who stands is moved by nobody (js/room.js).
  separate() {
    const map = this.map, grid = this.grid, W = this.gridW, all = [], was = [], boats = [], tight = []; let big = 0, great = false; // big: the room of the largest who is here: nobody has to look farther (0.3: so much have they moved since the grid was made)
    const engaged = (u) => !u.path && (u.swing || u.anim === 'attack' || u.anim === 'guard') && u.order && u.order.t === 'attack';
    for (const k of this.manned) for (const u of grid[k]) if (u.def.boat) { if (!u.dead) boats.push(u); } else if (!u.dead) {
      was.push(u.wx || 0, u.wy || 0); u.wx = u.wy = u.bend = u.slack = 0; u.still = engaged(u) || (!u.path && (u.def.cls === 'gun' || u.def.sight === 'cart')) ? 0 : u.path ? 1 : 0.3; all.push(u); if (u.def.space > big) big = u.def.space; if (u.def.great) great = true; if (u.anim === 'walk') u.since = this.time; else if (u.place) u.place = null;
    }
    for (const k of this.manned) for (let a = 0, cell = grid[k]; a < cell.length; a++) {
      const u = cell[a]; if (u.dead || u.def.boat) continue;
      const su = u.def.space, r = su + Math.min(great ? 1.75 : 1.25, big + 0.3), walks = u.anim === 'walk', foot = su < 0.55 && !u.def.hero, c0 = Math.max(0, Math.floor((u.x - r) / CELL)), c1 = Math.min(W - 1, Math.floor((u.x + r) / CELL)), r0 = Math.max(0, Math.floor((u.y - r) / CELL)), r1 = Math.min(W - 1, Math.floor((u.y + r) / CELL));
      for (let gy = r0; gy <= r1; gy++) for (let gx = c0; gx <= c1; gx++) {
        const other = grid[gy * W + gx];
        for (let n = 0; n < other.length; n++) {
          const v = other[n]; if (v.id <= u.id || v.dead || v.def.boat) continue;
          let dx = v.x - u.x, dy = v.y - u.y; const sum = su + v.def.space, d2 = dx * dx + dy * dy; if (d2 >= sum * sum) continue;
          if ((u.def.great || v.def.great) && (u.owner === v.owner || giant.walksInto(u, v))) giant.shove(this, u, v, dx, dy, Math.sqrt(d2));
          if (u.owner === v.owner) {
            const goes = v.anim === 'walk'; if (!walks && !goes) { if (d2 > sum * sum * 0.33 && foot && v.def.space < 0.55 && !v.def.hero) continue; const w = room.crowded(this, u, v, Math.sqrt(d2)); if (w) tight.push(w); continue; } // men on foot shoulder to shoulder: the usual case
            const d = Math.sqrt(d2); if (walks) room.steer(u, v, dx, dy, d, sum); if (goes) room.steer(v, u, -dx, -dy, d, sum); continue;
          }
          let d = Math.sqrt(d2);
          const min = (u.def.radius + v.def.radius) * 0.9; if (d >= min * 0.95) continue;
          let wu = u.still, wv = v.still; if (wu === 1 && wv < 1) wv *= 0.25; else if (wv === 1 && wu < 1) wu *= 0.25; // the one who walks makes way
          if (!wu && !wv) { if (d > min * 0.6) continue; wu = wv = 0.1; } // two who fight and stand almost inside each other: half a step apart, so slowly that nobody sees it
          if (d < 0.001) { dx = Math.cos(u.id * 2.4); dy = Math.sin(u.id * 2.4); d = 1; }
          const push = (min - d) * 0.3, ux = (dx / d) * push, uy = (dy / d) * push;
          u.wx -= ux * wu; u.wy -= uy * wu; v.wx += ux * wv; v.wy += uy * wv;
        }
      }
    }
    if (boats.length) apart(this, boats);
    let n = 0;
    for (const u of all) {
      if (u.anim === 'walk' && (u.bend || u.slack || u.veer || u.ease)) room.veer(this, u);
      if (u.still === 0.3 && (u.wx || u.wy || was[n] || was[n + 1])) { u.wx = was[n] * 0.8 + u.wx * 0.2; u.wy = was[n + 1] * 0.8 + u.wy * 0.2; } n += 2; // who stands in the press gives way evenly, and does not tremble between two neighbours
      if (!u.wx && !u.wy) continue; const shoved = u.shoved; if (shoved) delete u.shoved; const l = Math.hypot(u.wx, u.wy); if (l < 0.0004) { if (u.still === 0.3 && l < 1e-6) u.wx = u.wy = 0; continue; } const k = Math.min(1, (shoved ? shoved : u.still === 1 ? 0.045 : u.still ? 0.014 : 0.007) / l), x = u.x + u.wx * k, y = u.y + u.wy * k; // tiles in one step of 1/30 second
      if (map.passableAt(x, y, via(u))) { u.x = x; u.y = y; } else if (map.passableAt(x, u.y, via(u))) u.x = x; else if (map.passableAt(u.x, y, via(u))) u.y = y;
    }
    // nobody slips through between the corners of two trees or houses that touch: behind them may be a spot with no way out (one stood in a wood for the rest of the match)
    for (const u of all) { const i = Math.floor(u.x), j = Math.floor(u.y), a = Math.floor(u.px), b = Math.floor(u.py); if (i !== a && j !== b && Math.abs(i - a) === 1 && Math.abs(j - b) === 1 && !u.def.boat && !map.passable(i, b, via(u)) && !map.passable(a, j, via(u)) && map.passable(a, b, via(u))) { u.x = u.px; u.y = u.py; u.path = null; } }
    for (const u of tight) if (!u.aside && !(u.calm > this.time)) room.stepAside(this, u);
  }

  // The watchtowers: when enemy soldiers come into sight of one that has seen nobody for a while, its owner is told once (event 'sighted': where, how many).
  // b.saw: when it last had an enemy in sight. Villagers and beasts are nobody's alarm.
  lookouts() {
    for (const b of this.active) {
      if (b.kind !== 'building' || !b.def.watch || !b.built || b.dead || b.owner < 0) continue;
      const far = sight(this.players[b.owner], b.def, true) + b.size / 2; let n = 0, first = null, fd = 1e9;
      this.forUnitsNear(b.x, b.y, far, (v) => {
        if (v.kind !== 'unit' || !this.foe(v.owner, b.owner) || v.owner < 0 || v.dead || v.fled || v.def.cls === 'villager' || !v.def.atk) return;
        const d = Math.hypot(v.x - b.x, v.y - b.y); if (d > far) return;
        n++; if (d < fd) { fd = d; first = v; }
      });
      if (!n) continue;
      if (this.time - (b.saw ?? -1e9) > WATCH_CALM) this.events.push({ type: 'sighted', owner: b.owner, id: b.id, x: first.x, y: first.y, n });
      b.saw = this.time; b.sawAt = [first.x, first.y];
    }
  }

  // ------------------------------------------------------------ fog of war and victory
  updateFog() {
    const p = this.players[0], N = this.map.size, vis = p.visible, ex = p.explored;
    vis.fill(0);
    for (const e of this.active) {
      if ((e.owner !== 0 && (e.owner < 0 || this.team[e.owner] !== this.team[0])) || e.dead) continue; // friends share what they see
      const r = (e.kind === 'beast' ? e.def.los : sight(p, e.def, true)) + (e.kind === 'building' ? e.size / 2 : 0), r2 = r * r;
      const cx = Math.floor(e.x), cy = Math.floor(e.y), ri = Math.ceil(r);
      for (let j = Math.max(0, cy - ri); j <= Math.min(N - 1, cy + ri); j++) {
        const dy = j - cy, row = j * N;
        for (let i = Math.max(0, cx - ri); i <= Math.min(N - 1, cx + ri); i++) {
          const dx = i - cx;
          if (dx * dx + dy * dy <= r2) { vis[row + i] = 1; ex[row + i] = 1; }
        }
      }
    }
    for (const e of this.active) {
      if (e.kind === 'building' && e.owner !== 0 && !e.seen) {
        if (vis[this.map.idx(Math.floor(e.x), Math.floor(e.y))] || vis[this.map.idx(e.tx, e.ty)] ||
            vis[this.map.idx(e.tx + (e.w || e.size) - 1, e.ty + (e.h || e.size) - 1)]) e.seen = true;
      }
    }
    this.fogVersion = (this.fogVersion || 0) + 1;
  }
  visibleAt(x, y) {
    const i = Math.floor(x), j = Math.floor(y);
    return this.map.inside(i, j) && this.players[0].visible[j * this.map.size + i] === 1;
  }
  exploredAt(x, y) {
    const i = Math.floor(x), j = Math.floor(y);
    return this.map.inside(i, j) && this.players[0].explored[j * this.map.size + i] === 1;
  }
  // Is this the main character of the battle, with whom it is lost? Such a one does not go with the army unasked.
  ruler(e) { return e.owner === 0 && !!this.mission && (this.task?.leaders || []).some((l) => l.id === e.id && !l.soft && !l.away && !l.out); }
  // Many battles keep the leader of the other side until his army is beaten: they used to hold his health at half, and he could not be hurt. Now his health is what it is: he fights until it is empty and is carried off (retired: nobody sees him or strikes him),
  // and the battle goes on against his men and learns that he is beaten when it is ready to. rose: the battle itself has brought him back, with new strength.
  retire(lords, was) {
    lords.forEach((u, n) => {
      if (u.dead || u.owner === 0) return;
      if (u.rose) { delete u.rose; delete u.retired; delete u.downed; return; }
      if (u.maxHp === was[n][1] && u.hp > was[n][0] && !(this.time < 2)) u.hp = was[n][0];
      if (u.downed === undefined) return;
      const held = !u.fled; u.fled = true; if (u.retired) { u.order = null; u.path = null; return; }
      if (held || !u.order || u.order.away) { // no battle has told him where to ride: away from those who beat him, and out of sight
        if (!u.order || !u.order.away) { let x = 0, y = 0, n = 0; this.forUnitsNear(u.x, u.y, 14, (v) => { if (v.owner === 0 && !v.dead) { x += v.x; y += v.y; n++; } }); const a0 = n ? Math.atan2(u.y - y / n, u.x - x / n) : 0; let to = null;
          for (const r of [22, 16, 10]) for (const d of [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4, 3.1]) { const p = this.map.nearestPassable(Math.floor(u.x + Math.cos(a0 + d) * r), Math.floor(u.y + Math.sin(a0 + d) * r), 3); if (!to && p && this.map.lineClear(u.x, u.y, p[0] + 0.5, p[1] + 0.5)) to = p; }
          if (to) { this.cmdMove([u], to[0] + 0.5, to[1] + 0.5, false); if (u.order) u.order.away = 1; } else u.order = null; }
        if (!this.visibleAt(u.x, u.y) || this.time > u.downed + (u.order ? 16 : 4)) { u.retired = 1; u.order = null; u.path = null; }
      }
    });
  }
  // Can the human player see this entity right now (or remember it)?
  shown(e) {
    if (e.retired) return false;
    if (e.owner === 0 || e.known || (e.owner > 0 && this.team[e.owner] === this.team[0])) return true; // known: scouts have told of it (the guns at Panipat)
    if (e.kind === 'unit' || e.kind === 'beast') return this.visibleAt(e.x, e.y);
    if (e.kind === 'building') return e.seen;
    return this.exploredAt(e.x, e.y);
  }
  checkVictory() {
    count(this); if (this.kept) return; // won already, and the player goes on for as long as he likes
    if (this.mission) { stray(this); const lords = this.active.filter((e) => e.kind === 'unit' && e.owner > 0 && e.def.hero && !e.dead), was = lords.map((e) => [e.hp, e.maxHp]); this.mission.judge(this); this.retire(lords, was); lone(this); return; }
    const alive = this.players.map(() => false);
    for (const e of this.active) {
      if (e.dead || e.owner < 0) continue;
      if (e.kind === 'building' && e.type !== 'farm' && !e.def.passive && !e.def.lowly) alive[e.owner] = true; // bare walls and watchtowers do not make a kingdom
      else if (e.kind === 'unit' && !e.owner) alive[0] = true; // the player is not beaten while any of his people live: they can build a new hall
    }
    for (const p of this.players) if (alive[p.id] && !p.pop && this.deserted(p.id)) alive[p.id] = false;
    if (this.sides > 2) for (const o of this.against.keys()) if (!alive[o] && !this.fallen[o]) this.fall(o); // one fewer, and the match goes on
    if (!alive[0]) this.over = 'defeat';
    else if (!this.against[0].some((o) => alive[o])) { if (!again(this)) this.over = 'victory'; } // js/again.js: not before a long round is over
    else for (const o of this.against[0]) if (alive[o]) this.showLast(o);
  }
  // A kingdom of several has lost its last stronghold: whoever is left of its people lays down his arms and goes, and its fields and walls lie open.
  fall(o) {
    this.fallen[o] = true; if (!o) return; this.lastFell = o;
    for (const e of [...this.active]) if (e.owner === o && e.kind === 'building' && !e.dead) this.kill(e);
    for (const e of this.ents) if (e.owner === o && e.kind === 'unit') e.dead = true;
    this.players[o].pop = 0; if (this.foe(0, o) && this.against[0].every((q) => this.fallen[q])) return; // the last one: the page of the victory says it, or a prince founds a new town (js/again.js), and then it has not fallen
    this.events.push({ type: 'say', text: proper(`${this.players[o].realm} has fallen.`), bad: !this.foe(0, o) });
  }
  // The rival's hall is down and only a few of the buildings are left that keep the kingdom alive: the country people tell where they stand, so that nobody searches for them in the dark.
  showLast(o) {
    const own = this.ents.filter((e) => e.kind === 'building' && e.owner === o && !e.dead), whose = PLAYERS[o].name; if (own.some((e) => e.type === 'town' && e.built)) return; // a new one that is only begun does not hide the others
    const last = own.filter((e) => e.type !== 'farm' && !e.def.passive && !e.def.lowly), fresh = last.filter((e) => !e.told); if (last.length > 6 || !fresh.length) return;
    const P = this.players[0], N = this.map.size; for (const e of fresh) { e.told = 1; e.seen = true; for (let j = -3; j <= 3; j++) for (let i = -3; i <= 3; i++) { const x = Math.floor(e.x) + i, y = Math.floor(e.y) + j; if (this.map.inside(x, y)) P.explored[y * N + x] = 1; } this.events.push({ type: 'land', x: e.x, y: e.y }); }
    this.lastSaid ||= {}; if (last.length > 1 && this.time - (this.lastSaid[o] ?? -99) < 60) return; this.lastSaid[o] = this.time; // he builds on: each new hut is shown, but told once a minute
    this.events.push({ type: 'say', text: proper(last.length > 1 ? `Only ${last.length} buildings of ${whose} are left: destroy them. Country people show where they stand: they are on the small map.` : `Only one building of ${whose} is left: destroy it. Country people show where: it is on the small map.`), x: fresh[0].x, y: fresh[0].y });
  }
  // Empty houses do not make one either: nobody is left, and nobody can be raised. Then the match does not wait until the last hut is pulled down.
  deserted(owner) {
    const p = this.players[owner], mine = this.active.filter((e) => e.owner === owner && !e.dead);
    if (mine.some((e) => e.kind === 'unit' || (e.def.sacred && e.built) || (e.queue && e.queue.length))) return false;
    if (p.popCap > 0 && mine.some((e) => e.built && e.def.trains && this.trains(e).some((t) => this.canAfford(owner, UNITS[t].cost)))) return false;
    if (p.popCap <= 0 || !this.hasMarket(owner) || !mine.some((e) => e.built && e.def.trains)) return true;
    let purse = p.market.purse; for (const r in p.res) purse += Math.floor(p.res[r] / LOT) * priceOf(p, 'sell', r); // he may still sell what he has and hire
    return purse < priceOf(p, 'buy', 'food');
  }
  revealAll() {
    this.players[0].explored.fill(1);
    for (const e of this.active) if (e.kind === 'building') e.seen = true;
  }
}

export { T_WATER };
