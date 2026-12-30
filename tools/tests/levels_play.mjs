// node tools/tests/levels_play.mjs <easy|standard|hard> <newcomer|ordinary|good> <land|old> <seed ...>   (SIZE=188, MINUTES=60, LOUD=1)
// Practice players for open matches: three kinds of people against the computer of each level (js/ai.js), for the targets of js/levels.js.
// A practice player uses the orders the mouse gives (cmdTrain, cmdGather, placeBuilding, cmdMove, cmdAttack ...) and nothing else. It differs from the computer in what people differ:
//   hand    how many orders it can give in a second; an order it has no hand for is simply not given, and it tries again later; while its men fight, the fight comes first
//   eyes    it attacks only what the player's own fog has shown (buildings once seen, soldiers in sight); the computer's own list of everything is closed to it
//   head    what it thinks of, and when: see KINDS. The newcomer forgets houses, builds his barracks late, knows no counters, walls or improvements.
// It is the computer's own town-building (where a house goes, who cuts wood) with these three things changed; it is not a person. One line for each match.
import { Game } from '../../js/game.js'; import { AI } from '../../js/ai.js'; import { Rampart } from '../../js/rampart.js'; import { BUILDINGS, AGES, UNITS } from '../../js/data.js';

// hand: orders a second. think: seconds between two looks at the whole kingdom. houseLate: seconds he stands at the limit before he thinks of a house.
// war: from when he builds his first barracks. tower: archer towers he sets. scout: sends his first soldier to look. counters: trains against what he has seen.
// heeds: a careful beginner who does what the game tells him (js/tidings.js, the messages of js/ai.js): see heed().
// last: from then on he wants an end, as somebody does who sees that he is ahead (newcomer from minute 35, ordinary 25, good 20). The rest as LEVELS in js/ai.js.
export const KINDS = {
  // one order every three seconds; follows the first hint (houses, then a barracks) late; a tower only when he has been attacked for a while; no counters, improvements, market or walls
  newcomer: { heeds: 1, digs: 370, hand: 1 / 3, think: 3, villagers: 16, houseLate: 25, war: 240, tower: 1, towerAt: 900, firstAttack: 900, wave: 14, waveGrow: 2, waveMax: 24, rest: 150, raid: 0, raidAt: 0, nerve: 0, spare: 6, age2: 840, age3: 1500, age4: 2300, walls: 0, masons: 0, menders: 1, wonder: 1e9, gains: 1e9, gainRest: 300, late: 1500, last: 2100, waveLate: 30, moreHands: 22, people: 90, market: 0 },
  // two orders in three seconds; houses a little late; barracks in the third minute, all three yards, two towers, improvements and market; trains against what has attacked him; no walls, no scout
  ordinary: { digs: 240, hand: 2 / 3, think: 2, villagers: 24, houseLate: 6, war: 150, tower: 2, towerAt: 420, firstAttack: 600, wave: 16, waveGrow: 4, waveMax: 34, rest: 90, raid: 0, raidAt: 0, nerve: 0.3, spare: 8, age2: 560, age3: 900, age4: 1400, walls: 0, masons: 0, menders: 2, wonder: 1e9, gains: 600, gainRest: 90, late: 1000, last: 1500, waveLate: 50, moreHands: 36, people: 140, market: 1, counters: 1 },
  // five orders in three seconds; houses in time; barracks at once, scout, towers, a wall from the seventh minute, every improvement, ages as soon as they can be paid; goes home when a march fails
  // an order a second: a good player who is not quick; no scout, no wall
  able: { digs: 200, hand: 1, think: 1.3, villagers: 30, houseLate: 0, war: 110, tower: 2, towerAt: 360, firstAttack: 540, wave: 20, waveGrow: 5, waveMax: 40, rest: 60, raid: 0, raidAt: 0, nerve: 0.35, spare: 30, age2: 460, age3: 760, age4: 1150, walls: 0, masons: 0, menders: 2, wonder: 1e9, gains: 420, gainRest: 60, late: 880, last: 1320, waveLate: 64, moreHands: 48, people: 170, market: 1, counters: 1 },
  good: { digs: 170, hand: 5 / 3, think: 0.8, villagers: 36, houseLate: 0, war: 90, tower: 3, towerAt: 300, firstAttack: 480, wave: 22, waveGrow: 5, waveMax: 44, rest: 45, raid: 0, raidAt: 0, nerve: 0.4, spare: 99, age2: 380, age3: 640, age4: 960, walls: 420, masons: 4, menders: 3, wonder: 1e9, gains: 300, gainRest: 40, late: 780, last: 1200, waveLate: 80, moreHands: 60, people: 200, market: 1, counters: 1, scout: 1 },
};
const LIMITED = new Set(['cmdTrain', 'cmdGather', 'cmdBuild', 'placeBuilding', 'cmdMove', 'cmdAttack', 'cmdTrade', 'cmdOut', 'cmdEnter']);
const price = (goal) => (BUILDINGS[goal] || AGES[goal.slice(3)]).cost;

export class Person extends AI {
  constructor(game, kind) {
    const q = KINDS[kind], me = { orders: 0, given: 0, dropped: 0 }, bound = new Map();
    // the hand: every order goes through here
    const hand = new Proxy(game, {
      get(t, k) {
        if (LIMITED.has(k)) return (...a) => { // while his men fight, orders for the fight come first: one order is kept back for them
          const war = (k === 'cmdMove' || k === 'cmdAttack') && a[0] && a[0][0] && a[0][0].type !== 'villager';
          if (me.orders < (me.fight && !war ? 2 : 1)) { me.dropped++; return 'no hand free'; } me.orders--; me.given++; return t[k](...a);
        };
        const v = t[k]; if (typeof v !== 'function') return v;
        let f = bound.get(k); if (!f || f.of !== v) { f = v.bind(t); f.of = v; bound.set(k, f); } return f;
      },
      set(t, k, v) { t[k] = v; return true; },
    });
    super(hand, 0);
    this.real = game; this.kind = kind; this.q = q; this.cfg = q; this.hand = me; this.wave = q.wave; this.full0 = 0; this.blockedAt = 0;
    this.walls = q.walls ? new Rampart(hand, 0, q.masons) : null;
  }
  get pack() { return 0; } get soft() { return null; } // final (from `last` on) is the computer's own: everybody goes, more follow, nobody turns back, and the places that raise soldiers come first
  update(dt) {
    const m = this.hand; m.orders = Math.min(Math.max(m.fight ? 2 : 1, this.q.hand * 2), m.orders + this.q.hand * dt); // he can catch up on two seconds, not more
    m.fight = this.phase === 'assault' && this.attackers.size > 0 || this.real.ents.some((e) => e.owner === 0 && !e.dead && e.lastHit && this.real.time - e.lastHit < 6);
    if (!this.q.counters) this.known = {}; // he does not look at what the others bring
    const g = this.real, p = g.players[0];
    if (p.pop >= p.popCap) this.blockedAt = this.blockedAt || g.time; else this.blockedAt = 0;
    if (this.q.scout && !this.scouted && g.time > 20) { // the first soldier walks to where the other town must be, and stops in sight of it
      const u = g.ents.find((e) => e.owner === 0 && e.kind === 'unit' && e.type !== 'villager' && !e.dead), s = g.map.starts[0], o = g.map.starts[1];
      if (u) { this.g.cmdMove([u], s.x + (o.x - s.x) * 0.84, s.y + (o.y - s.y) * 0.84, false); this.scouted = 1; }
    }
    super.update(dt);
    if (this.q.heeds) this.heed(g);
  }
  // "Keep spearmen near the hall": five stay at home when he marches. "Soldiers are on the march to your town": he looks at what comes into his sight, and five seconds later an army that is not
  // yet close to the other town turns back, if fewer stand at home than come. When villagers are struck and nobody is there to help, he rings the bell (they come out by themselves: callOut in js/ai.js).
  // And nobody of his waits for the slow ones on the road: that is the computer's art (together in js/wits.js), and it cost him no order.
  heed(g) {
    this.marched = this.lastAttack; this.waited = 1e9; if (g.time < (this.heedT || 0)) return; this.heedT = g.time + 1;
    const s = g.map.starts[0], o = g.map.starts[this.foe], far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), vis = g.players[0].visible, N = g.map.size, men = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.def.atk > 0 && e.type !== 'villager' && !e.def.boat);
    const own = men.filter((u) => u.owner === 0), here = own.filter((u) => far(u, s) < 20).length, foes = men.filter((u) => g.foe(u.owner, 0) && far(u, s) < 26 && vis[Math.floor(u.y) * N + Math.floor(u.x)]).length;
    if (this.attackers.size && this.guarded !== this.lastAttack) {
      const stay = own.filter((u) => u.type === 'spearman' && this.attackers.has(u.id) && far(u, s) < 25).slice(0, 5);
      if (!stay.length || this.g.cmdMove(stay, s.x, s.y + 6, true) !== 'no hand free') { this.guarded = this.lastAttack; for (const u of stay) this.attackers.delete(u.id); }
    }
    if (foes < 3) { this.newsAt = 0; return; } this.newsAt = this.newsAt || g.time; if (g.time - this.newsAt < 5 || here >= foes) return;
    const away = own.filter((u) => this.attackers.has(u.id)), x = away.reduce((a, u) => a + u.x, 0) / away.length, y = away.reduce((a, u) => a + u.y, 0) / away.length;
    if (away.length && Math.hypot(x - o.x, y - o.y) > 25 && this.g.cmdMove(away, s.x, s.y + 6, true) !== 'no hand free') { this.attackers.clear(); this.phase = null; this.lastAttack = this.guarded = g.time; }
    if (g.time > (this.rangT || 0) && this.hand.orders >= 1 && g.ents.some((e) => e.owner === 0 && e.type === 'villager' && !e.dead && e.lastHit && g.time - e.lastHit < 4)) { this.hand.orders--; this.hand.given++; this.rangT = g.time + 90; this.rang = (this.rang || 0) + 1; g.ring(0); }
  }
  // digs: from then on he sends villagers to gold and stone when it runs out and nobody digs (the newcomer because the game tells him to, js/tidings.js). The computer's own way moves only people who stand idle.
  assign(vills, blds, town, pending, goal) {
    const g = this.real, p = g.players[0], at = (v) => v.order && (v.order.res || (v.order.then && v.order.then.res)), many = this.q.hand < 1 ? 3 : 5;
    if (g.time > this.q.digs && vills.length > 8) for (const r of ['iron', 'stone']) {
      const n = vills.filter((v) => at(v) === r).length; if (p.res[r] >= (this.q.hand < 1 ? 60 : 150) || n >= (r === 'iron' ? many : many - 1) || (this.digging !== r && n)) continue;
      const v = vills.filter((q) => ['wood', 'food'].includes(at(q)) && !(q.carry && q.carry.n > 4)).sort((a, b) => p.res[at(b)] - p.res[at(a)])[0], node = v && g.findNode(town.x, town.y, r, 30, v);
      if (node && this.g.cmdGather([v], node) !== 'no hand free') this.digging = r; break;
    }
    super.assign(vills, blds, town, pending, goal);
  }
  // what he thinks of next
  goal(town, blds, pending, vc, soldiers) {
    const g = this.real, q = this.q, p = g.players[0], t = g.time;
    const n = (k) => blds.filter((b) => b.type === k).length, busy = (k) => pending.some((b) => b.type === k), next = p.age + 1;
    const room = p.popCap - p.pop, house = q.houseLate ? this.blockedAt && t - this.blockedAt > q.houseLate : room < (vc < 12 ? 3 : 7);
    const war = t > q.war, poorFood = p.res.food < 90 || !g.findNode(town.x, town.y, 'food', 12, null);
    const want = [
      ['town', !blds.some((b) => b.type === 'town')],
      ['house', house && p.popCap < this.people],
      ['farm', n('farm') < Math.min(q.hand < 1 ? 8 : p.res.wood > 600 ? 22 : 12, Math.floor(vc / (q.hand < 1 ? 2.5 : 2))) && t > 100 && poorFood],
      ['storehouse', n('storehouse') < 1 && vc >= 7 && q.hand >= 1],
      ['barracks', war && n('barracks') < 1 && vc >= 7],
      ['storehouse', n('storehouse') < 1 && vc >= 10],
      ['range', war && n('range') < 1 && vc >= (q.hand < 1 ? 13 : 11)],
      ['tower', q.tower >= 1 && n('tower') < 1 && t > q.towerAt],
      ['storehouse', n('storehouse') < 2 && vc >= 12 && q.hand >= 1],
      ['stable', war && n('stable') < 1 && vc >= 14 && soldiers >= 4],
      ['market', q.market && !BUILDINGS.market.unseen && n('market') < 1 && vc >= 13 && (t > 540 || ['stone', 'iron', 'wood'].some((r) => this.gone(r)))],
      ['siegeyard', BUILDINGS.siegeyard && n('siegeyard') < 1 && vc >= 13 && soldiers >= 6 && t > (q.hand < 1 ? 1500 : 420)],
      ['age' + next, AGES[next] && t > q['age' + next] && g.readyToAdvance(0) && !g.advancing(0) && !['stone', 'iron'].some((r) => p.res[r] < AGES[next].cost[r] && this.lost(r))],
      ['barracks', q.hand >= 1 && p.res.wood > 500 && n('barracks') < (q.hand > 1 ? 3 : 2) && vc >= 16],
      ['smithy', q.hand >= 1 && !BUILDINGS.smithy.unseen && n('smithy') < 1 && vc >= 14 && soldiers >= 6],
      ['lookout', q.scout && n('lookout') < 1 && t > 240 && vc >= 10],
      ['elephantpen', n('elephantpen') < 1 && vc >= 13 && t > (q.hand < 1 ? 1500 : 420) && p.age >= (BUILDINGS.elephantpen.age || 1)],
      ['tower', q.tower >= 2 && n('tower') < 2 && t > q.towerAt + 200],
      ['tower', q.tower >= 3 && n('tower') < 4 && t > q.towerAt + 360],
      ['range', q.hand > 1 && n('range') < 2 && p.res.wood > 600 && vc >= 20],
      ['stable', q.hand > 1 && n('stable') < 2 && p.res.wood > 700 && vc >= 24],
      ['storehouse', n('storehouse') < 5 && vc >= 14 && t > 600 && q.hand >= 1 && !!this.farOre(town, blds)],
    ];
    const w = want.find(([k, yes]) => yes && (BUILDINGS[k] ? (BUILDINGS[k].age || 1) <= p.age : true) && !busy(k) && !(this.full[k] > t - 45));
    return w ? w[0] : null;
  }
  // only what his own eyes have shown him
  nearest(from, test, extra = () => 0) {
    const g = this.real, vis = g.players[0].visible, N = g.map.size, foe = this.foe; let best = null, bd = 1e9;
    for (const e of g.ents) {
      if (e.dead || e.owner !== foe || !test(e)) continue;
      if (e.kind === 'building' ? !e.seen : !vis[Math.floor(e.y) * N + Math.floor(e.x)]) continue;
      const d = Math.hypot(e.x - from.x, e.y - from.y) + extra(e);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  }
  // nothing in sight: on towards the other town, and when that is gone, round it in widening rings, as somebody does who looks for the last house
  press(idle) {
    if (!idle.length) return;
    const g = this.real, o = g.map.starts[this.foe]; if (this.after !== this.foe) { this.after = this.foe; this.sought = 0; } // the next rival, once one has fallen
    const seen = this.nearest(idle[0], (e) => e.type !== 'farm' && !e.def.passive);
    if (seen) return super.press(idle);
    const c = idle[0], at = Math.hypot(c.x - o.x, c.y - o.y) > 9 && !this.sought ? o : (() => { this.sought = (this.sought || 0) + 1; const k = this.sought, a = k * 1.1, r = 8 + k * 1.6; return { x: Math.max(3, Math.min(g.map.size - 4, o.x + Math.cos(a) * r)), y: Math.max(3, Math.min(g.map.size - 4, o.y + Math.sin(a) * r)) }; })();
    this.g.cmdMove(idle, at.x, at.y, true);
  }
}

if (process.argv[1] && process.argv[1].endsWith('levels_play.mjs')) {
  const [diff, kind, land, ...seeds] = process.argv.slice(2), size = +(process.env.SIZE || 188), T = 60 * +(process.env.MINUTES || 60), dt = 1 / 20;
  for (const seed of seeds.map(Number)) {
    const g = new Game({ seed, size, difficulty: diff, place: land === 'old' ? null : land }), ai = new AI(g, 1), me = new Person(g, kind), t0 = Date.now();
    const ages = [{}, {}], hurt = [0, 0], most = [0, 0], low = { vill: 99, at: 0 }; let fault = '', n = 0, waves = 0, lastWave = 0;
    try {
      while (g.time < T && !g.over) {
        g.tick(dt); me.update(dt); ai.update(dt);
        for (const e of g.events) if (e.type === 'age') ages[e.owner][e.age] = Math.round(g.time);
        g.events.length = 0;
        if (ai.attackers.size && ai.lastAttack !== lastWave) { lastWave = ai.lastAttack; waves++; }
        if (++n % 40) continue;
        const c = [[0, 0], [0, 0]]; for (const e of g.ents) if (!e.dead && e.kind === 'unit' && e.owner >= 0) c[e.owner][e.type === 'villager' ? 0 : 1]++;
        for (const o of [0, 1]) { most[o] = Math.max(most[o], c[o][1]); if (!hurt[o] && g.ents.some((e) => e.owner === o && e.kind === 'building' && e.lastHit)) hurt[o] = Math.round(g.time); }
        if (g.time > 120 && c[0][0] < low.vill) { low.vill = c[0][0]; low.at = Math.round(g.time); }
        if (process.env.LOUD && n % 2400 === 0) console.log(`  ${(g.time / 60).toFixed(0)} min: people ${c[0]} against ${c[1]}, ages ${g.players.map((p) => p.age)}, goods ${Object.values(g.players[0].res).map(Math.round)} against ${Object.values(g.players[1].res).map(Math.round)}, orders given ${me.hand.given} not given ${me.hand.dropped}, buildings ${[0, 1].map((o) => g.ents.filter((e) => e.kind === 'building' && e.owner === o && !e.dead && !e.def.passive && e.type !== 'farm').length)}`);
      }
    } catch (e) { fault = ' FAULT ' + e.stack.split('\n').slice(0, 3).join(' | '); }
    const res = g.over === 'victory' ? 'won' : g.over === 'defeat' ? 'lost' : 'open', min = (s) => (s ? (s / 60).toFixed(1) : '-');
    console.log(`${diff} ${kind} ${land} ${size} seed ${seed}: ${res} at ${min(g.time)} min; ages ${[2, 3, 4].map((a) => min(ages[0][a])).join(' ')} against ${[2, 3, 4].map((a) => min(ages[1][a])).join(' ')}; first hurt ${min(hurt[0])} against ${min(hurt[1])}; most soldiers ${most.join(' against ')}; rival's marches ${waves}; killed ${g.stats[0].killed} lost ${g.stats[0].lost} razed ${g.stats[0].razed} buildings lost ${g.stats[1].razed}; fewest villagers ${low.vill} at ${min(low.at)}; orders ${me.hand.given}, ${Math.round(100 * me.hand.dropped / Math.max(1, me.hand.given + me.hand.dropped))} % not given; ${((Date.now() - t0) / 1000).toFixed(0)} s${fault}`);
  }
}
