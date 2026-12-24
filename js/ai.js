// Computer opponent. Plays by the same rules as the player (same costs, same build times).
import { UNITS, BUILDINGS, AGES } from './data.js';

// spare: soldiers it keeps beyond the size of its next wave.
// raid: how many horsemen go after villagers, and from when. nerve: a wave turns back when fewer than this part of it is left.
const LEVELS = {
  easy: { think: 2.2, villagers: 14, firstAttack: 480, wave: 5, waveGrow: 2, waveMax: 14, raid: 0, raidAt: 0, nerve: 0, spare: 2, age2: 960, age3: 1400, age4: 1900 },
  standard: { think: 1.2, villagers: 20, firstAttack: 400, wave: 11, waveGrow: 3, waveMax: 26, raid: 3, raidAt: 540, nerve: 0.35, spare: 14, age2: 600, age3: 860, age4: 1250 },
  hard: { think: 0.7, villagers: 30, firstAttack: 430, wave: 20, waveGrow: 5, waveMax: 36, raid: 4, raidAt: 480, nerve: 0.45, spare: 99, age2: 480, age3: 700, age4: 1020 },
};
// what an army is made of when nothing is known about the enemy
const MIX = { spearman: 1.1, swordsman: 1.2, archer: 1.2, horseman: 0.8, chariot: 0.6, elephant: 0.55, guardsman: 1.5, warelephant: 0.5, rajput: 1.1, cholaguard: 1.0 };
const price = (goal) => (BUILDINGS[goal] || AGES[goal.slice(3)]).cost;

export class AI {
  constructor(game, owner) {
    this.g = game;
    this.owner = owner;
    this.cfg = LEVELS[game.difficulty] || LEVELS.standard;
    this.t = 2;
    this.wave = this.cfg.wave;
    this.attackers = new Set();
    this.raiders = new Set();
    this.known = {}; // enemy units it has seen: id -> kind
    this.phase = null; // of the wave under way: 'gather' then 'assault'
    this.phaseT = 0; this.sent = 0;
    this.lastAttack = 0; this.lastRaid = 0; this.rebalanceT = 0;
  }
  // everything needed to carry on after loading a saved game
  save() {
    const o = {};
    for (const k of ['t', 'wave', 'known', 'phase', 'phaseT', 'sent', 'lastAttack', 'lastRaid', 'rebalanceT']) o[k] = this[k];
    return { ...o, attackers: [...this.attackers], raiders: [...this.raiders] };
  }
  restore(o) { Object.assign(this, o); this.attackers = new Set(o.attackers); this.raiders = new Set(o.raiders); }

  update(dt) {
    this.t -= dt;
    if (this.t > 0) return;
    this.t = this.cfg.think;
    const g = this.g, me = this.owner, p = g.players[me];
    const mine = g.ents.filter((e) => e.owner === me && !e.dead);
    const units = mine.filter((e) => e.kind === 'unit');
    const vills = units.filter((u) => u.type === 'villager');
    const army = units.filter((u) => u.type !== 'villager');
    const blds = mine.filter((e) => e.kind === 'building');
    const town = blds.find((b) => b.type === 'town' && b.built) || blds.find((b) => b.built);
    if (!town) return;
    const pending = blds.filter((b) => !b.built);
    this.look(mine);

    // --- one thing to save for at a time; soldiers are paid from what is left over
    const threat = this.threat(blds, vills);
    const goal = this.goal(town, blds, pending, vills.length, army.length);
    const keep = goal && !threat && army.length >= 3 ? price(goal) : {};

    if (vills.length < this.cfg.villagers && town.type === 'town' && town.queue.length < 2) g.cmdTrain(town, 'villager');
    this.assign(vills, blds, town, pending, goal);
    if (goal && g.canAfford(me, price(goal))) {
      if (goal === 'storehouse') this.buildStore(town, vills, blds.some((b) => b.type === 'storehouse') ? 'iron' : 'wood');
      else if (!BUILDINGS[goal]) g.cmdTrain(town, goal);
      else this.build(goal, town, vills);
    }
    this.train(blds, army, keep, p);

    // --- defence: everyone at home responds to an attack on the base
    if (threat) {
      for (const u of army) {
        if (this.attackers.has(u.id)) continue;
        if (!u.order || u.order.t === 'move') { u.order = { t: 'attack', id: threat.id, auto: true }; u.path = null; }
      }
    }
    this.command(army, town);
  }

  // Remember which enemies its own people have come across. It knows no more than they do.
  look(mine) {
    const g = this.g;
    for (const id in this.known) if (!g.byId.has(+id)) delete this.known[id];
    for (const e of mine) {
      const r = e.def.los;
      g.forUnitsNear(e.x, e.y, r, (v) => { if (v.owner !== this.owner && !v.dead && Math.hypot(v.x - e.x, v.y - e.y) <= r) this.known[v.id] = v.type; });
    }
  }

  // The next building worth having, or null.
  goal(town, blds, pending, vc, soldiers) {
    const g = this.g, p = g.players[this.owner], t = g.time;
    const n = (k) => blds.filter((b) => b.type === k).length, busy = (k) => pending.some((b) => b.type === k), next = p.age + 1;
    const want = [
      ['town', !blds.some((b) => b.type === 'town')],
      ['house', p.popCap - p.pop < (vc < 12 ? 3 : 6) && p.popCap < 60],
      ['storehouse', n('storehouse') < 1 && vc >= 7],
      ['barracks', n('barracks') < 1 && vc >= 8],
      ['farm', n('farm') < (p.res.wood > 700 ? Math.min(14, Math.floor(vc / 1.7)) : Math.min(9, Math.floor(vc / 2.5))) && t > 100 && (p.res.food < 90 || !g.findNode(town.x, town.y, 'food', 12, null))],
      ['range', n('range') < 1 && vc >= 11],
      ['storehouse', n('storehouse') < 2 && vc >= 12],
      ['stable', n('stable') < 1 && vc >= 14 && soldiers >= 4],
      ['age' + next, t > this.cfg['age' + next] && g.readyToAdvance(this.owner) && !g.advancing(this.owner) && !['stone', 'iron'].some((r) => p.res[r] < AGES[next].cost[r] && this.gone(r))],
      ['tower', n('tower') < 1 && t > 420],
      ['elephantpen', n('elephantpen') < 1 && vc >= 13 && t > 420],
      ['barracks', n('barracks') < 2 && t > 660 && vc >= 16],
      ['tower', n('tower') < 3 && t > 780],
    ];
    const w = want.find(([k, yes]) => yes && !busy(k));
    return w ? w[0] : null;
  }

  // Soldiers in the proportions that answer what the enemy has been seen to field.
  train(blds, army, keep, p) {
    if (p.pop >= p.popCap || army.length >= this.wave + this.cfg.spare) return;
    const g = this.g, seen = { inf: 0, archer: 0, cav: 0, chariot: 0, elephant: 0 };
    let all = 0;
    for (const id in this.known) { const c = UNITS[this.known[id]].cls; if (c in seen) { seen[c]++; all++; } }
    const part = (c) => (all ? seen[c] / all : 0) * Math.min(1, all / 5), mix = { ...MIX };
    mix.spearman += 2.4 * (part('cav') + part('chariot')) + 3 * part('elephant');
    mix.archer += 1.6 * part('inf'); mix.swordsman += 0.8 * part('inf'); mix.guardsman += 0.8 * part('inf'); mix.warelephant += 0.4 * part('inf'); mix.horseman += 2.2 * part('archer'); mix.elephant += 0.4 * part('inf'); mix.rajput += 1.8 * part('archer'); mix.cholaguard += 2.2 * (part('cav') + part('chariot')) + 2.6 * part('elephant');
    const have = {}; let total = 1;
    for (const u of army) { have[u.type] = (have[u.type] || 0) + 1; total++; }
    for (const b of blds) for (const q of b.queue) if (mix[q.type]) { have[q.type] = (have[q.type] || 0) + 1; total++; }
    const makers = blds.filter((b) => b.built && b.def.trains && b.type !== 'town'), can = new Set(makers.flatMap((b) => g.trains(b)));
    if (can.has('guardsman')) mix.swordsman = 0.3; // the better man for the same iron
    if (can.has('rajput')) mix.horseman = 0.4; // enough for raids
    if (can.has('cholaguard')) mix.spearman *= 0.4;
    // no use saving for what can never be paid: late in the game the iron is all dug up
    for (const k of can) for (const r in UNITS[k].cost) if (p.res[r] < UNITS[k].cost[r] && this.gone(r)) can.delete(k);
    let sum = 0;
    for (const k of can) sum += mix[k];
    const short = (k) => (mix[k] / sum) * total - (have[k] || 0);
    const pays = (cost) => Object.keys(cost).every((r) => p.res[r] - (keep[r] || 0) >= cost[r]);
    // put money aside for the kind it lacks most, so that elephants and chariots are not crowded out by cheap spearmen
    const lack = [...can].sort((x, y) => short(y) - short(x))[0];
    if (lack && total > 7 && !pays(UNITS[lack].cost)) { keep = { ...keep }; for (const r in UNITS[lack].cost) keep[r] = (keep[r] || 0) + UNITS[lack].cost[r]; }
    for (const b of makers) {
      if (b.queue.length >= 2) continue;
      const best = g.trains(b).filter((k) => pays(UNITS[k].cost)).sort((x, y) => short(y) - short(x))[0];
      // rather save for what is missing than take whatever is cheap
      if (best && (short(best) > -1 || p.res.food > 500)) { g.cmdTrain(b, best); }
    }
  }

  // nothing left of it on the whole map (farms always give food)
  gone(r) { return r !== 'food' && !this.g.ents.some((e) => e.kind === 'node' && e.res === r && !e.dead); }

  power(list) { let s = 0; for (const u of list) s += Math.sqrt(u.hp * u.def.atk) * (u.def.cls === 'villager' ? 0.3 : 1); return s; }

  // Waves, raids and the army at home.
  command(army, town) {
    const g = this.g, cfg = this.cfg, me = this.owner, s = g.map.starts[me], o = g.map.starts[1 - me];
    for (const set of [this.attackers, this.raiders]) for (const id of set) { const u = g.byId.get(id); if (!u || u.dead) set.delete(id); }
    const home = army.filter((u) => !this.attackers.has(u.id) && !this.raiders.has(u.id));
    const toward = (k) => ({ x: s.x + (o.x - s.x) * k, y: s.y + (o.y - s.y) * k });

    // a few stragglers do not hold up the next wave, and an enemy without soldiers is not given time to recover
    const beaten = g.time > 700 && !Object.values(this.known).some((k) => k !== 'villager'), need = this.target() ? Math.min(8, this.wave) : beaten ? Math.min(6, this.wave) : this.wave;
    if (this.attackers.size < Math.max(1, this.sent * 0.35) && g.time > cfg.firstAttack && home.length >= need && g.time - this.lastAttack > 60) {
      this.lastAttack = g.time; this.phase = 'gather'; this.phaseT = g.time; this.sent = home.length; this.attackers.clear();
      this.wave = Math.min(cfg.waveMax, this.wave + cfg.waveGrow);
      for (const u of home) this.attackers.add(u.id);
      const at = toward(0.36); // on its own side of the river, so that the slow ones catch up
      g.cmdMove(home, at.x, at.y, true);
    }
    const wave = [...this.attackers].map((id) => g.byId.get(id));
    if (wave.length) {
      if (this.phase === 'gather') {
        const at = toward(0.36), there = wave.filter((u) => Math.hypot(u.x - at.x, u.y - at.y) < 7).length;
        if (there >= wave.length * 0.8 || g.time - this.phaseT > 50) { this.phase = 'assault'; for (const u of wave) if (!u.order || u.order.t !== 'attack') u.order = null; }
      } else {
        const cx = wave.reduce((a, u) => a + u.x, 0) / wave.length, cy = wave.reduce((a, u) => a + u.y, 0) / wave.length, foes = [];
        g.forUnitsNear(cx, cy, 10, (v) => { if (v.owner === 1 - me && !v.dead) foes.push(v); });
        if (wave.length < this.sent * cfg.nerve && this.power(foes) > this.power(wave) * 1.3) {
          g.cmdMove(wave, toward(0.12).x, toward(0.12).y, false); // beaten: save the rest for the next wave
          this.attackers.clear(); this.lastAttack = g.time;
        } else this.press(this.seize(wave));
      }
    }

    // horsemen slip round the fighting and hunt villagers at work
    const riders = home.filter((u) => u.type === 'horseman');
    if (cfg.raid && !this.raiders.size && g.time > cfg.raidAt && riders.length >= cfg.raid && g.time - this.lastRaid > 150) {
      this.lastRaid = g.time;
      for (const u of riders.slice(0, cfg.raid + 1)) this.raiders.add(u.id);
    }
    const raid = [...this.raiders].map((id) => g.byId.get(id));
    if (raid.length) {
      const free = raid.filter((u) => !u.order || (u.order.t === 'attack' && g.byId.get(u.order.id)?.kind === 'building'));
      if (raid.length < 2) { g.cmdMove(raid, s.x, s.y, false); this.raiders.clear(); }
      else if (free.length) {
        const prey = this.nearest(free[0], (e) => e.type === 'villager', (e) => -0.7 * Math.hypot(e.x - o.x, e.y - o.y)); // best those far from their hall
        if (prey) g.cmdAttack(free, prey); else this.raiders.clear();
      }
    }

    if (!this.attackers.size) { // gather the home army in front of the base
      const d = Math.hypot(o.x - s.x, o.y - s.y), at = toward(7 / d);
      const stray = army.filter((u) => !this.raiders.has(u.id) && !u.order && Math.hypot(u.x - at.x, u.y - at.y) > 5);
      if (stray.length) g.cmdMove(stray, at.x, at.y, true);
    }
  }
  // The wonder the other side is building or has built, once there is something to stop.
  target() { const w = this.g.wonderOf(1 - this.owner); return w && (w.built || w.progress > 0.25) ? w : null; }
  // The nearest of the wave stand around the enemy's wonder to stop its count; the rest are free for other work. Returns those without orders.
  seize(wave) {
    const w = this.target();
    if (!w) return wave.filter((u) => !u.order);
    const far = (u) => Math.hypot(u.x - w.x, u.y - w.y), guard = [...wave].sort((a, b) => far(a) - far(b)).slice(0, Math.max(8, Math.ceil(wave.length * 0.6)));
    const go = guard.filter((u) => far(u) > w.size / 2 + 4 && (!u.order || (u.order.t === 'attack' && !u.order.breach && this.g.byId.get(u.order.id)?.kind === 'building')));
    if (go.length) this.g.cmdMove(go, w.x + 3.5, w.y + 3.5, true);
    return wave.filter((u) => !u.order && !guard.includes(u));
  }
  nearest(from, test, extra = () => 0) {
    let best = null, bd = 1e9;
    for (const e of this.g.ents) {
      if (e.dead || e.owner !== 1 - this.owner || !test(e)) continue;
      const d = Math.hypot(e.x - from.x, e.y - from.y) + extra(e);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }
  // Elephants and swordsmen break buildings; the others go for people first.
  press(idle) {
    if (!idle.length) return;
    const g = this.g, rams = idle.filter((u) => u.def.bonus?.building), rest = idle.filter((u) => !u.def.bonus?.building);
    if (rams.length) { const b = this.nearest(rams[0], (e) => e.kind === 'building' && e.type !== 'farm' && !e.def.passive); if (b) g.cmdAttack(rams, b); }
    if (rest.length) { const t = this.nearest(rest[0], (e) => e.type !== 'farm' && !e.def.passive, (e) => (e.kind === 'unit' ? 0 : 4)); if (t) g.cmdMove(rest, t.x, t.y, true); }
  }

  threat(blds, vills) {
    const g = this.g;
    for (const e of [...blds, ...vills]) {
      if (e.lastHit && g.time - e.lastHit < 4) {
        const t = g.findEnemyNear(e, 9, true);
        if (t) return t;
      }
    }
    return null;
  }

  assign(vills, blds, town, pending, goal) {
    const g = this.g;
    const idle = vills.filter((v) => !v.order);
    if (!idle.length) return;
    // help unfinished buildings first
    for (const b of pending) {
      const helpers = vills.filter((v) => v.order && v.order.t === 'build' && v.order.id === b.id).length;
      if (helpers < 1 && idle.length) g.cmdBuild([idle.pop()], b);
    }
    const tally = { food: 0, wood: 0, stone: 0, iron: 0 };
    for (const v of vills) {
      const o = v.order && (v.order.t === 'gather' ? v.order : v.order.then);
      if (o && o.res) tally[o.res]++;
    }
    const total = vills.length;
    const share = g.time < 150 ? { food: 0.6, wood: 0.4, stone: 0, iron: 0 } : { food: 0.41, wood: 0.36, stone: 0.07, iron: 0.16 };
    const stock = g.players[this.owner].res;
    if (goal) for (const r in price(goal)) if (stock[r] < price(goal)[r]) share[r] = Math.max(0.1, share[r]) * 1.5;
    for (const r in share) if (stock[r] > 450) share[r] *= 0.25;
    // move a couple of workers off whatever is piling up
    if (g.time - (this.rebalanceT || 0) > 20) {
      this.rebalanceT = g.time;
      const rich = Object.keys(share).filter((r) => stock[r] > 450);
      const poor = Object.keys(share).some((r) => share[r] && stock[r] < 80);
      if (rich.length && poor) {
        let moved = 0;
        for (const v of vills) {
          if (moved < 3 && v.order && v.order.t === 'gather' && rich.includes(v.order.res)) { tally[v.order.res]--; v.order = null; v.path = null; idle.push(v); moved++; }
        }
      }
    }
    for (const v of idle) {
      let pick = 'food', worst = 1e9;
      for (const r in share) {
        if (!share[r]) continue;
        const ratio = tally[r] / (share[r] * total);
        if (ratio < worst) { worst = ratio; pick = r; }
      }
      let node = g.findNode(town.x, town.y, pick, 26, v);
      if (!node) node = g.findNode(town.x, town.y, 'wood', 40, v);
      if (node) { g.cmdGather([v], node); tally[node.res]++; }
    }
  }

  site(type, cx, cy, minR = 4, maxR = 16) {
    const g = this.g, size = BUILDINGS[type].size;
    const tries = [];
    for (let r = minR; r <= maxR; r++) {
      for (let n = 0; n < 14; n++) {
        const a = g.rnd() * Math.PI * 2;
        tries.push([Math.round(cx + Math.cos(a) * r - size / 2), Math.round(cy + Math.sin(a) * r - size / 2)]);
      }
      for (const [tx, ty] of tries) {
        // keep a one-tile lane around every building so units can pass
        if (g.map.areaFree(tx - 1, ty - 1, size + 2)) return [tx, ty];
      }
      tries.length = 0;
    }
    return null;
  }
  builder(vills, x, y) {
    let best = null, bd = 1e9;
    for (const v of vills) {
      if (v.order && v.order.t === 'build') continue;
      const d = Math.hypot(v.x - x, v.y - y) + (v.order ? 4 : 0);
      if (d < bd) { bd = d; best = v; }
    }
    return best;
  }
  build(type, town, vills) {
    const at = this.site(type, town.x, town.y, type === 'farm' ? 3 : 5);
    if (!at) return;
    const v = this.builder(vills, at[0], at[1]);
    if (v) this.g.placeBuilding(this.owner, type, at[0], at[1], [v]);
  }
  buildStore(town, vills, res) {
    const g = this.g;
    const node = g.findNode(town.x, town.y, res, 30, null);
    if (!node || Math.hypot(node.x - town.x, node.y - town.y) < 7) { if (res === 'wood') this.buildStore(town, vills, 'iron'); return; }
    const at = this.site('storehouse', node.x, node.y, 2, 6);
    if (!at) return;
    const v = this.builder(vills, at[0], at[1]);
    if (v) g.placeBuilding(this.owner, 'storehouse', at[0], at[1], [v]);
  }
}
