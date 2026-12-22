// Computer opponent. Plays by the same rules as the player (same costs, same build times).
import { UNITS, BUILDINGS } from './data.js';

const LEVELS = {
  easy: { think: 2.2, villagers: 14, firstAttack: 480, wave: 5, waveGrow: 2, waveMax: 14 },
  standard: { think: 1.2, villagers: 20, firstAttack: 330, wave: 7, waveGrow: 3, waveMax: 24 },
  hard: { think: 0.8, villagers: 26, firstAttack: 240, wave: 9, waveGrow: 4, waveMax: 34 },
};

export class AI {
  constructor(game, owner) {
    this.g = game;
    this.owner = owner;
    this.cfg = LEVELS[game.difficulty] || LEVELS.standard;
    this.t = 2;
    this.wave = this.cfg.wave;
    this.attackers = new Set();
    this.lastAttack = 0;
  }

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
    const count = (t) => blds.filter((b) => b.type === t).length;
    const town = blds.find((b) => b.type === 'town' && b.built) || blds.find((b) => b.built);
    if (!town) return;
    const pending = blds.filter((b) => !b.built);

    // --- economy: villagers
    if (vills.length < this.cfg.villagers && town.type === 'town' && town.queue.length < 2) g.cmdTrain(town, 'villager');
    this.assign(vills, blds, town, pending);

    // --- construction
    const building = (t) => pending.some((b) => b.type === t);
    const want = (t, cond) => cond && !building(t) && g.canAfford(me, BUILDINGS[t].cost);
    const vc = vills.length;
    if (want('house', p.popCap - p.pop < 4 && p.popCap < 60)) this.build('house', town, vills);
    else if (want('barracks', count('barracks') < 1 && vc >= 7)) this.build('barracks', town, vills);
    else if (want('range', count('range') < 1 && vc >= 10)) this.build('range', town, vills);
    else if (want('storehouse', count('storehouse') < 2 && vc >= 8)) this.buildStore(town, vills, count('storehouse') === 0 ? 'wood' : 'iron');
    else if (want('farm', count('farm') < Math.min(9, Math.floor(vc / 2.5)) && (p.res.food < 60 || !g.findNode(town.x, town.y, 'food', 12, null)) && g.time > 100)) this.build('farm', town, vills);
    else if (want('stable', count('stable') < 1 && vc >= 14)) this.build('stable', town, vills);
    else if (want('elephantpen', count('elephantpen') < 1 && g.time > 600)) this.build('elephantpen', town, vills);
    else if (want('tower', count('tower') < 2 && g.time > 420)) this.build('tower', town, vills);
    else if (want('barracks', count('barracks') < 2 && g.time > 540)) this.build('barracks', town, vills);

    // --- army production
    if (p.pop < p.popCap) {
      for (const b of blds) {
        if (!b.built || !b.def.trains || b.type === 'town' || b.queue.length >= 2) continue;
        const opts = b.def.trains.filter((t) => g.canAfford(me, UNITS[t].cost));
        if (opts.length) g.cmdTrain(b, opts[Math.floor(g.rnd() * opts.length)]);
      }
    }

    // --- defence: everyone at home responds to an attack on the base
    const threat = this.threat(blds, vills);
    if (threat) {
      for (const u of army) {
        if (this.attackers.has(u.id)) continue;
        if (!u.order || u.order.t === 'move') { u.order = { t: 'attack', id: threat.id, auto: true }; u.path = null; }
      }
    }

    // --- attack waves
    for (const id of this.attackers) { const u = g.byId.get(id); if (!u || u.dead) this.attackers.delete(id); }
    const home = army.filter((u) => !this.attackers.has(u.id));
    if (g.time > this.cfg.firstAttack && home.length >= this.wave && g.time - this.lastAttack > 60) {
      this.lastAttack = g.time;
      this.wave = Math.min(this.cfg.waveMax, this.wave + this.cfg.waveGrow);
      for (const u of home) this.attackers.add(u.id);
    }
    // keep the attackers moving toward the nearest enemy building
    const idle = [...this.attackers].map((id) => g.byId.get(id)).filter((u) => u && !u.dead && !u.order);
    if (idle.length) {
      const lead = idle[0];
      let target = null, bd = 1e9;
      for (const e of g.ents) {
        if (e.dead || e.owner < 0 || e.owner === me) continue;
        const d = Math.hypot(e.x - lead.x, e.y - lead.y) + (e.kind === 'unit' ? 6 : 0);
        if (d < bd) { bd = d; target = e; }
      }
      if (target) g.cmdMove(idle, target.x, target.y, true);
    } else if (!this.attackers.size) {
      // gather the home army in front of the base
      const s = g.map.starts[me], o = g.map.starts[1 - me];
      const dx = o.x - s.x, dy = o.y - s.y, d = Math.hypot(dx, dy);
      const rx = s.x + (dx / d) * 7, ry = s.y + (dy / d) * 7;
      const stray = home.filter((u) => !u.order && Math.hypot(u.x - rx, u.y - ry) > 5);
      if (stray.length) g.cmdMove(stray, rx, ry, true);
    }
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

  assign(vills, blds, town, pending) {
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
    const share = g.time < 150 ? { food: 0.6, wood: 0.4, stone: 0, iron: 0 } : { food: 0.42, wood: 0.34, stone: 0.08, iron: 0.16 };
    const stock = g.players[this.owner].res;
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
