// Computer opponent. Plays by the same rules as the player (same costs, same build times).
import { barred } from './kingdoms.js';
import { UNITS, BUILDINGS, AGES, ageOf, takes, proper } from './data.js';
import { wish, IMPROVEMENTS } from './improve.js';
import { lead, wants } from './healing.js';
import { merchants, pickets } from './trade.js';
import { wishStudy, begin } from './vidya.js';
import { Rampart } from './rampart.js';
import { LOT, offOf } from './market.js';
import { onWay } from './regions.js';
import { clear, hold, watch } from './bridges.js';
import { towns } from './again.js';
import { helm, raiseYard, wantsYard } from './dock.js';
import { manner } from './rivals.js';
import { sideOf } from './tidings.js';
import { wits, hopeless } from './wits.js';
import { spy } from './scout.js';

// spare: soldiers it keeps beyond the size of its next wave.
// rest: seconds between two waves (60 where nothing is said).
// walls: from when it walls its town (from the second age on), and masons: how many villagers work on that. wonder: from when it thinks of a wonder, if it is strong.
// gains: from when it buys improvements (js/improve.js), gainRest: seconds between two, gainMen: soldiers it wants to have first.
// ramAt, careAt: from when it builds rams, and a House of Healing (Easy and Medium late, so that a newcomer meets them one after the other).
// steps: from when it buys the later steps of the Weapon Smithy, stepRest: seconds after one of them (Easy and Medium take them slowly, or their matches become too hard).
// learnAt: from when it builds the Vidyapitha (js/vidya.js), studies: how many studies it lets run at the same time. A study is paid out of what is left, like an improvement, so soldiers still come.
// raid: how many horsemen go after villagers, and from when. nerve: a wave turns back when fewer than this part of it is left.
// mercy: until then it lets a weak enemy live. A wave goes home when it has pulled down two buildings or been in the town for a minute and a half.
// At any time it then sends no more than the wave, and an enemy without soldiers is given time to recover.
// late: from then on, in the third age or later, it lets its kingdom grow: waves up to waveLate, moreHands villagers, people in all (never more than its age holds, popMostOf in js/game.js). Before that it stays at 60 people, as in the battles.
// last (Easy: very late, or its saved-up army falls on a beginner who is still alive): from then on it wants an end in an open match: every soldier goes, more follow as soon as there are ten, nobody turns back, and the places where the enemy raises his men come first.
// pack (Standard): from the third age on, in an open match, it does not set out with fewer than so many, so that armies meet and not one small party after another; its wall then gets fewer hands, only while a dozen soldiers stand, no villagers of its own for stone, and no more than wallMost pieces, and wood that lies unused becomes more fields and food.
// soft (Standard): the beginning of an open match, until `until`. It pays only the visits listed: from when, and with how many at least and at most. Such a troop goes home when half of it is lost,
// or when it has done what a mild rival comes for (enough below). No riders hunt villagers yet, and no more than `army` soldiers are raised.
// spyAt: from when somebody goes to look at the other town (spy in js/scout.js), spyRest: seconds until another follows one who has fallen.
const LEVELS = {
  easy: { think: 2.2, spyAt: 240, spyRest: 300, villagers: 14, firstAttack: 810, wave: 4, waveGrow: 1, waveMax: 12, rest: 240, mercy: 1500, raid: 0, raidAt: 0, nerve: 0, spare: 2, age2: 960, age3: 1400, age4: 1900, walls: 0, masons: 0, menders: 1, wonder: 2400, gains: 1230, gainRest: 200, gainMen: 4, steps: 2400, stepRest: 500, ramAt: 2700, careAt: 2400, learnAt: 1320, studies: 1, late: 1800, last: 3600, waveLate: 15, moreHands: 14, people: 60 },
  standard: { think: 1.2, spyAt: 20, spyRest: 180, villagers: 20, firstAttack: 400, wave: 11, waveGrow: 3, waveMax: 26, raid: 3, raidAt: 540, nerve: 0.35, spare: 14, age2: 600, age3: 860, age4: 1250, walls: 640, masons: 3, menders: 2, wonder: 1700, gains: 480, gainRest: 80, richer: { waveGrow: 2, waveMax: 22, waveLate: 36 }, steps: 2100, stepRest: 400, ramAt: 1800, careAt: 1500, learnAt: 560, studies: 2, late: 1200, last: 1500, waveLate: 42, moreHands: 32, people: 100, pack: 19, wallMost: 45, soft: { until: 1110, army: 12, visits: [[560, 5, 7], [830, 8, 10]] } },
  hard: { think: 0.7, spyAt: 10, spyRest: 100, villagers: 30, firstAttack: 430, wave: 20, waveGrow: 5, waveMax: 36, raid: 4, raidAt: 480, nerve: 0.45, spare: 99, age2: 480, age3: 700, age4: 1020, walls: 540, masons: 4, menders: 3, wonder: 1500, gains: 330, gainRest: 45, learnAt: 420, studies: 4, late: 900, last: 1350, waveLate: 60, moreHands: 48, people: 160 },
};
// what an army is made of when nothing is known about the enemy
const MIX = { ram: 0.3, scout: 0, spearman: 1.1, swordsman: 1.2, archer: 1.2, horseman: 0.8, chariot: 0.6, elephant: 0.55, guardsman: 1.5, warelephant: 0.5, rajput: 1.1, cholaguard: 1.0, matchlockman: 1.4, savar: 1.2, cannon: 0.45, longbowman: 0.9, javelin: 0.05, khandait: 1.3, pattabaz: 1.3, mahashila: 0.3, thrower: 0.3, rathamusala: 0.3, owncamelgun: 1 };
const KIN = { cav: 'rajput', inf: 'guardsman' }; // a kingdom's own soldier is liked as much as these are (js/rivals.js)
const NEEDED = new Set(['house', 'farm', 'storehouse', 'town', 'barracks', 'market']); // what it still builds when it wants an end
const OUTSIDE = new Set(['house', 'market', 'siegeyard', 'smithy', 'elephantpen', 'arogya', 'vidya']); // what may stand before the town when there is no room left in it
const RAISES = new Set(['range', 'stable']); // with a pack to gather it also builds these up again: men from one barracks come one by one
const REACH = 46; // how far from the hall it digs for ore
const price = (goal) => (BUILDINGS[goal] || AGES[goal.slice(3)]).cost;

export class AI {
  constructor(game, owner) {
    this.g = game;
    this.owner = owner;
    // with the smithy, rams, javelins and caravans every one of its soldiers is worth more: so fewer come at a time (richer)
    this.cfg = LEVELS[game.difficulty] || LEVELS.standard; if (!game.mission && this.cfg.richer && !UNITS.ram.unseen) this.cfg = { ...this.cfg, ...this.cfg.richer }; if (game.rules) this.cfg = manner(this.cfg, LEVELS[game.difficulty] ? game.difficulty : 'standard', game.rules.ways[owner], game.rules.limit); // the character chosen in Single Player
    this.t = 2;
    this.wave = this.cfg.wave;
    this.attackers = new Set();
    this.raiders = new Set();
    this.known = {}; // enemy units it has seen: id -> kind
    this.mem = {}; // where it has seen what stands or walks there, open matches: id -> [x, y, when]
    this.phase = null; // of the wave under way: 'gather' then 'assault'
    this.phaseT = 0; this.since = 0; this.razed = 0; this.sent = 0; this.full = {}; // full: when it last found no room for a building
    this.lastAttack = 0; this.lastRaid = 0; this.rebalanceT = 0;
    this.walls = this.cfg.walls && !game.mission ? new Rampart(game, owner, this.cfg.masons + (this.yard ? 1 : 0)) : null; // a town with room has a longer wall
  }
  get foe0() { return this.foe === 0; } // is it the player it marches against?
  get yard() { const t = this.g.map.land.towns; return t && !t[this.owner].old && !this.g.mission ? t[this.owner].drill : null; } // the drill ground of its town
  // Has it come to its full strength? And how large its waves, its villages and its whole people may then be.
  get great() { const g = this.g; return !g.mission && g.time > this.cfg.late && g.players[this.owner].age >= 3; }
  get final() { return !this.g.mission && this.g.time > this.cfg.last && !this.g.wonderOf(this.owner); }
  get soft() { return !this.g.mission && this.cfg.soft && this.g.time < this.cfg.soft.until && !this.target() ? this.cfg.soft : null; }
  // Single Player, Easy and Medium (tire in js/rivals.js): it no longer makes good what it loses, against a small kingdom from a certain time on, or once its hall has fallen (hall 2; until a quarter of an hour after `last`).
  // finish (js/rivals.js): from then on a player with almost no soldiers is not spared any longer.
  get weak() {
    const f = this.cfg.finish, g = this.g; if (!f || !g.rules || g.time < f.from) return false;
    if (!this.seenWeak || g.time - this.seenWeak.at > 5) this.seenWeak = { at: g.time, yes: g.ents.filter((e) => e.owner === this.foe && e.kind === 'unit' && !e.dead && e.type !== 'villager' && !e.def.boat).length < f.men };
    return this.seenWeak.yes;
  }
  // steady (js/rivals.js, Medium): it never stops raising men by rule, as long as it has people and goods. Whoever has pulled down many of its houses (worn) or comes again and again and loses many men (bled) has worn it
  // down: then it stays at a smaller size (thin) and raises more slowly (slow), and it is beaten by what it loses.
  get worn() { const s = this.cfg.steady, g = this.g; return !!s && !!g.rules && ((this.hall === 2 && !(g.players[0].pop >= this.cfg.guard.strong && g.time < this.cfg.tire)) || (g.time > this.cfg.tire && g.players[0].pop < 80 && (g.stats[this.foe].razed >= s.worn || g.stats[this.foe].lost >= s.bled))); }
  // So many soldiers it then still wants: a few less with every house that has fallen and after minute 50, and it goes on raising them however many villagers and elephants it has.
  get least() { const s = this.cfg.steady; return Math.round(Math.max(s.few, s.men - 0.25 * Math.max(0, this.g.stats[this.foe].razed - s.worn) - Math.max(0, this.g.time - 3000) / 120) * (this.hall === 2 ? 0.6 : 1) * (this.cfg.mates || 1)); }
  // So many people it then has by its own clock, whatever the player does: a little more every minute. Against a small kingdom less, but there too it grows (small: so many, and so many more in every minute from the 29th on).
  get clock() {
    const s = this.cfg.steady, g = this.g; if (!s || !g.rules || g.time < s.from) return 0;
    const own = Math.min(s.least + s.each * (g.time - s.from) / 60, Math.max(s.over + s.part * g.players[0].pop, s.small[0] + s.small[1] * Math.max(0, g.time - s.from - 600) / 60));
    return Math.round((this.worn ? s.thin : own) * (this.cfg.mates || 1));
  }
  // and so many times as many seconds lie between two soldiers as before: more when worn down, and then, from minute 50 on, slowly more and more, so that the match comes to an end.
  get slowly() { const s = this.cfg.steady; return s && this.worn ? s.slow * (1 + Math.max(0, this.g.time - 3000) / 400) : 1; }
  get tired() { return !this.weak && !!this.cfg.tire && !(this.cfg.steady && this.g.rules && this.hall !== 2) && ((this.hall === 2 && !(this.cfg.guard && this.g.players[0].pop >= this.cfg.guard.strong && this.g.time < this.cfg.tire) && this.g.time < this.cfg.last + 900) || (!this.final && this.g.time > this.cfg.tire && this.g.players[0].pop < (this.cfg.guard ? 80 : 70) && this.g.players[0].pop > 9) || (this.g.time > this.cfg.last + 600 && this.g.players[0].pop > 29)); } // ten minutes of the last fight, and the player still stands: now it is spent, and the match comes to an end
  // Medium in Single Player: against a player whose kingdom has grown well (more than 40 people) it keeps so many more men in the first twenty minutes, and more of them come on a visit. A newcomer never notices.
  answers(part) { return this.cfg.follow ? Math.max(0, Math.round((this.g.players[0].pop - 40) * part)) : 0; }
  // So many people the player has, as it measures itself by them. wane (js/rivals.js, Medium): late in a match it no longer keeps up with a very large kingdom: whoever is far ahead shall come to an end.
  get rated() { const n = this.g.players[0].pop, w = this.cfg.wane, t = this.g.time; return w && this.g.rules && n > w.above && t > w.from ? w.above + (n - w.above) * Math.max(0, 1 - (t - w.from) / w.takes) : n; }
  // guard (js/rivals.js): against a player whose kingdom has grown well its town grows with him: more men at home, more hands, more towers. What marches out does not grow by it (js/ai.js command, stay).
  ward(what) { return this.cfg.guard && this.g.rules && !this.tired && !this.worn ? Math.max(0, Math.round((this.rated - this.cfg.guard.over) * (this.cfg.guard[what] || 0) / Math.sqrt(this.g.sides > 2 ? this.g.against[0].length : 1))) : 0; } // several rivals: each a little
  get pack() { return !this.g.mission && this.cfg.pack && this.g.players[this.owner].age >= 3 ? this.cfg.pack : 0; }
  get long() { return !!this.g.rules && this.g.time > 2400; } // Single Player after forty minutes, on every level: it builds up the places that raise soldiers again, or thousands would lie unused beside one barracks and nobody would win
  get waveMost() { return this.great ? this.cfg.waveLate : this.cfg.waveMax; }
  get hands() { const most = this.hall === 2 && this.tired ? 8 : this.great ? this.cfg.moreHands : Math.min(this.cfg.moreHands, Math.max(this.cfg.villagers + this.ward('hands'), Math.round(this.clock * 0.45))); return this.cfg.follow && this.g.time > this.cfg.follow.from ? Math.min(most, Math.max(14, Math.round(this.people * (this.last ? 0.4 : this.clock ? 0.5 : 0.6)))) : most; }
  get last() { return !!this.cfg.mercy && !!this.g.rules && this.g.time > this.cfg.last + 300; } // Easy and Medium: the match has been open for more than an hour, now it shall end, one way or the other
  get people() {
    const most = Math.min(this.g.popMostOf(this.owner), this.great ? (this.cfg.grow ? Math.min(this.cfg.grow[1], Math.round(this.cfg.people + this.cfg.grow[0] * Math.max(0, this.g.time - this.cfg.late) / 60)) : this.cfg.people) : 60 + this.ward('people')), f = this.cfg.follow, n = f && this.rated;
    const own = !f || this.g.time < f.from ? most : Math.min(most, Math.max(f.least + (this.final ? 12 + (this.g.time - this.cfg.last) / 30 : 0), Math.round(n * (f.part + Math.max(0, Math.min(1 - f.part, (n - 60) / 210))))) + (this.soft ? this.answers(0.4) : 0));
    const clock = this.clock; if (clock && (this.worn || clock > own)) return Math.min(most, clock);
    return this.tired ? Math.min(own, this.hall === 2 ? 8 : Math.max(14, own - (this.g.time - this.cfg.tire) / 20)) : own;
  }
  // everything needed to carry on after loading a saved game
  // Everything it bears in mind is kept, whatever it is, so that nothing new is forgotten here: only the game itself, its level and the wall (which has a save of its own) are not.
  save() {
    const o = {}; for (const [k, v] of Object.entries(this)) if (!['g', 'cfg', 'owner', 'walls'].includes(k)) o[k] = v instanceof Set ? [...v] : v;
    return { ...o, walls: this.walls && this.walls.save() };
  }
  restore({ walls, ...o }) {
    if (this.walls) this.walls.restore(walls);
    Object.assign(this, o); this.attackers = new Set(o.attackers); this.raiders = new Set(o.raiders); if (o.posts) this.posts = new Set(o.posts); // posts: js/trade.js
  }

  // Single Player: a kingdom that has clearly lost does not let itself be looked for, it gives up (never the player's own). First it says so, and a little later it is over.
  // Clearly lost: its hall has fallen and hardly anybody is left, or after an hour it has less than half as many people as the strongest of its enemies.
  yield(p) {
    const g = this.g, me = this.owner; if (!me || !g.rules || g.wonderOf(me) || g.time < 1200) return false;
    const top = Math.max(...g.players.filter((q) => g.foe(q.id, me)).map((q) => q.pop)), lost = (this.hall === 2 && p.pop <= 8 && top >= 24) || (g.time > 3900 && top >= 24 && p.pop < top * 0.5) || this.spent(top);
    if (!lost) { this.yields = 0; return false; }
    if (!this.yields) { this.yields = g.time + 20; g.events.push({ type: 'say', text: proper(!g.foe(0, me) || !towns(g) || g.against[0].some((o) => o !== me && !g.fallen[o]) ? `${p.realm} can fight no more. Its people ask for peace.` : `${p.realm} cannot hold this town any longer. Its people are leaving it.`), bad: !g.foe(0, me) }); }
    if (g.time < this.yields) return false;
    g.fall(me); return true;
  }

  // guard: its hall lies in ruins and hardly a soldier stands: villagers alone do not hold out for a quarter of an hour behind their houses.
  // steady: or it is beaten in the field: most of its town has been pulled down (beaten: so many buildings), and for a minute and a half it has had less than a third of the enemy's soldiers. Not before no prince can come any more (js/again.js).
  spent(top) {
    const g = this.g, s = this.cfg.steady, beaten = !!s && this.worn && g.time > 2880 && g.stats[this.foe].razed >= s.beaten; if (!this.cfg.guard || !(beaten || (this.hall === 2 && this.tired)) || top < 24) return false;
    if (!this.spentT || g.time - this.spentT.at > 5) {
      const own = g.active.filter((e) => e.owner === this.owner && !e.dead), men = (who) => g.active.filter((e) => e.owner === who && !e.dead && e.kind === 'unit' && e.type !== 'villager' && !e.def.boat && !e.def.heals && !e.def.caravan).length, n = men(this.owner);
      const yes = (!own.some((e) => e.type === 'town' && e.built) && n < 4) || (beaten && n * 3 < men(this.foe)); this.spentT = { at: g.time, since: yes ? this.spentT?.since || g.time : 0 };
    }
    return !!this.spentT.since && g.time - this.spentT.since > 90;
  }

  update(dt) {
    this.t -= dt;
    if (this.t > 0) return;
    this.t = this.cfg.think;
    const g = this.g, me = this.owner, p = g.players[me];
    if (this.cfg.guard && (g.again || 0) !== (this.again || 0)) { this.again = g.again; this.hall = this.yields = 0; this.spentT = null; } // a prince has founded a new town (js/again.js): it lives and defends itself, and does not sit on its goods
    if (this.yield(p)) return;
    const mine = g.active.filter((e) => e.owner === me && !e.dead);
    const units = mine.filter((e) => e.kind === 'unit');
    const vills = units.filter((u) => u.type === 'villager');
    const healers = units.filter((u) => u.def.heals), army = units.filter((u) => u.type !== 'villager' && u.id !== this.spy && !u.def.boat && !u.def.heals && !u.def.caravan); // its boats go their own way: js/dock.js
    const blds = mine.filter((e) => e.kind === 'building');
    const town = blds.find((b) => b.type === 'town' && b.built) || blds.find((b) => b.built && !b.def.passive);
    if (!town) return;
    if (blds.some((b) => b.type === 'town' && b.built)) this.hall = this.hall || 1; else if (this.hall) this.hall = 2;
    const inside = blds.reduce((n, b) => n + (b.guests ? b.guests.filter((u) => u.type === 'villager').length : 0), 0); this.callOut(blds);
    const pending = blds.filter((b) => !b.built && (!b.def.passive || b.def.sacred)); // the rampart has its own crew
    this.look(mine); if (!g.mission && this.cfg.spyAt) spy(this, army, blds, !!this.threat(blds, vills));
    if (!g.mission) for (const b of pending) if (b.lastHit !== undefined && g.time - b.lastHit < 3 && b.hp < b.maxHp * Math.max(0.1, b.progress) * 0.35 && !army.some((u) => Math.hypot(u.x - b.x, u.y - b.y) < 9)) g.cmdGiveUp(b); // a site that is about to fall and that nobody defends: at least what is not built yet comes back

    // --- one thing to save for at a time; soldiers are paid from what is left over
    const threat = this.threat(blds, vills);
    const due = (k) => (BUILDINGS[k] ? g.costFor(me, k) : price(k));
    let goal = this.goal(town, blds, pending, vills.length, army.length); if (this.final && !NEEDED.has(goal) && !((this.pack || this.long) && RAISES.has(goal))) goal = null; // all it has goes into soldiers now
    // a wonder is paid from plenty: while the army is thin, or the enemy's own wonder stands, soldiers come first
    const keep = goal && !threat && !this.final && army.length >= (goal === 'wonder' ? this.host() : 3 + (NEEDED.has(goal) ? 0 : Math.round(this.ward('men') / 2))) && !this.target() ? { ...due(goal) } : {};
    if (!g.mission && !this.final && p.age >= 2 && g.time > this.cfg.wonder * 0.6 && !g.wonderOf(me) && army.length >= 6) keep.iron = Math.max(keep.iron || 0, price('wonder').iron); // the ore runs out: the wonder's part is laid by in time

    if (g.rules && p.pop >= g.popMostOf(me) && town.queue.length > 1 && town.queue[0].type === 'villager' && town.queue.some((q) => q.type.startsWith('age'))) g.cmdCancel(town, 0); // the kingdom is full: whoever can no longer be raised must not hold up the new age
    if (vills.length + inside < this.hands && town.type === 'town' && town.queue.length < 2) g.cmdTrain(town, 'villager');
    this.assign(vills, blds, town, pending, goal);
    this.saving = goal === 'wonder'; // then it stays at home and does not wear itself out in small raids
    this.trade(goal, p);
    if (goal && g.canAfford(me, due(goal))) {
      if (goal === 'storehouse') this.buildStore(town, vills, blds.some((b) => b.type === 'storehouse') ? 'iron' : 'wood', blds.filter((b) => b.type === 'storehouse').length > 1 ? this.farOre(town, blds) : null);
      else if (goal === 'dock') raiseYard(this, vills);
      else if (!BUILDINGS[goal]) g.cmdTrain(town, goal);
      else this.build(goal, town, vills);
    }
    if (this.walls && p.age >= 2 && g.time > this.cfg.walls && vills.length >= 12 && army.length >= (this.pack ? 12 : 3) && (this.walls.crew = this.pack ? 1 : this.cfg.masons + (this.yard ? 1 : 0))) this.walls.update(town, blds, vills, this.pack && blds.filter((b) => b.def.passive && !b.def.sacred).length >= this.cfg.wallMost ? { ...keep, wood: 1e9, stone: 1e9 } : keep, !threat); // enough wall: only mended from then on
    if (!threat && !this.tired && !this.worn) this.mend(blds, vills);
    if (!threat && !this.final && g.time > (this.ward('men') > 4 ? Math.min(480, this.cfg.gains) : this.cfg.gains) && g.time > (this.nextGain || 0) && army.length >= (this.cfg.gainMen || 6)) this.improve(blds, army, keep, p);
    if (!threat && !this.final && g.time > this.cfg.learnAt && g.time > (this.nextStudy || 0) && army.length >= 4) this.study(blds, keep, p, units);
    if (!threat && !this.final && healers.length < wants(army.length)) this.above('arogya', 'vaidya', blds, keep, p);
    if (!g.mission && !threat && army.length >= 10 && g.time > (this.cfg.ramAt || 0) && !army.some((u) => u.def.cls === 'gun' || u.def.cls === 'elephant')) this.above('siegeyard', 'ram', blds, keep, p); // somebody has to open the gates
    if (!g.mission) { merchants(this, blds, units, keep, p, !!threat || this.final); pickets(this, army, !!threat); }
    this.train(blds, army, keep, p, vills.length);
    if (!g.mission) helm(this, blds, army, goal && (goal.startsWith('age') || goal === 'wonder') ? price(goal) : {}, !!threat || ['house', 'town', 'barracks'].includes(goal));

    // --- defence: everyone at home responds to an attack on the base
    const rally = threat && this.rally(threat, army, town);
    if (threat) {
      for (const u of army) {
        if (rally && rally.has(u)) continue;
        if (this.attackers.has(u.id) || (u.def.walls && threat.kind !== 'building') || (threat.def.boat && !u.def.projectile)) continue; // nobody wades out to a boat
        if (!u.order || u.order.t === 'move') { u.order = { t: 'attack', id: threat.id, auto: true }; u.path = null; }
      }
    }
    if (threat && this.cfg.nerve && this.attackers.size && !this.final) this.recall(army, threat);
    this.command(army, town);
    if (healers.length) lead(this, healers, army, town);
  }
  // Attacked by more than stand at home, its men do not run at them one after another: they gather at the hall, under its arrows, and strike together once they are enough or the enemy is there.
  // Returns those who gather. Only where js/rivals.js says so (guard).
  rally(threat, army, town) {
    const g = this.g; if (!this.cfg.guard || !g.rules || town.type !== 'town' || this.final || this.tired) return null;
    const foes = [], men = army.filter((u) => !this.attackers.has(u.id) && !this.raiders.has(u.id) && !u.def.walls && Math.hypot(u.x - town.x, u.y - town.y) < 34); g.forUnitsNear(threat.x, threat.y, 11, (v) => { if (g.foe(v.owner, this.owner) && !v.dead && v.type !== 'villager') foes.push(v); });
    if (g.time - (this.rallied || -99) > 40) this.rallyT = g.time; const near = Math.hypot(threat.x - town.x, threat.y - town.y) < 10, few = this.power(men) < this.power(foes) * 0.55; if (foes.length < 5 || near || !men.length) return null;
    this.rallied = g.time; if (!few && (g.time - this.rallyT > 10 || men.every((u) => Math.hypot(u.x - town.x, u.y - town.y) < 9))) return null; // ten seconds are enough: longer, and the houses at the edge burn
    const go = men.filter((u) => Math.hypot(u.x - town.x, u.y - town.y) > 7 && !(u.order && u.order.t === 'move')), d = Math.hypot(threat.x - town.x, threat.y - town.y) || 1;
    if (go.length) g.cmdMove(go, town.x + (threat.x - town.x) / d * 4.5, town.y + (threat.y - town.y) / d * 4.5, false);
    return new Set(men);
  }
  // One Vaidya, and later a few more, for a larger army; and one ram.
  above(house, type, blds, keep, p) {
    const b = blds.find((e) => e.type === house && e.built); if (!b || b.queue.length || p.pop + UNITS[type].pop > p.popCap || !this.g.trains(b).includes(type)) return; // they come above the number of people it keeps, or a kingdom that is full would never have any
    if (Object.entries(UNITS[type].cost).every(([r, c]) => p.res[r] - (keep[r] || 0) >= c + (r === 'food' ? 60 : 0))) this.g.cmdTrain(b, type);
  }
  // Its villagers fled into the hall and the towers (flee in js/game.js). They come out when no soldier has been near for a while, or at last to eat.
  callOut(blds) {
    const g = this.g;
    for (const b of blds) {
      if (!b.guests || !b.guests.length) continue;
      let near = false; g.forUnitsNear(b.x, b.y, 13, (v) => { if (g.foe(v.owner, this.owner) && !v.dead && v.def.cls !== 'villager' && Math.hypot(v.x - b.x, v.y - b.y) < 13) near = true; });
      b.since = b.since || g.time; if (near || !b.calm) b.calm = g.time;
      if (g.time - b.calm > 5 || g.time - b.since > 75) { g.cmdOut(b); b.since = b.calm = 0; }
    }
  }
  // The kingdom it fights at present: js/game.js rival.
  get foe() { return this.g.rival(this.owner); }
  // The town is being overrun while the army is away: the wave turns back, unless it has all but reached the other town.
  recall(army, threat) {
    const g = this.g, s = g.map.starts[this.owner], foes = [], near = [], away = [];
    g.forUnitsNear(threat.x, threat.y, 10, (v) => { if (g.foe(v.owner, this.owner) && !v.dead && v.type !== 'villager') foes.push(v); });
    for (const u of army) (this.attackers.has(u.id) ? away : Math.hypot(u.x - threat.x, u.y - threat.y) < 16 ? near : []).push(u);
    if (!away.length || foes.length < 4 || this.power(near) > this.power(foes) * 0.8) return;
    const o = g.map.starts[this.foe], x = away.reduce((a, u) => a + u.x, 0) / away.length, y = away.reduce((a, u) => a + u.y, 0) / away.length;
    if (Math.hypot(x - s.x, y - s.y) > Math.hypot(x - o.x, y - o.y) * 1.6) return;
    this.attackers.clear(); this.phase = null; this.lastAttack = g.time;
    g.cmdMove(away, threat.x, threat.y, true);
  }

  // Remember which enemies its own people have come across. It knows no more than they do.
  look(mine) {
    const g = this.g;
    for (const id in this.known) if (!g.byId.has(+id)) delete this.known[id];
    for (const e of mine) {
      const r = e.def.los;
      g.forUnitsNear(e.x, e.y, r, (v) => { if (g.foe(v.owner, this.owner) && !v.dead && Math.hypot(v.x - e.x, v.y - e.y) <= r) { this.known[v.id] = v.type; if (!g.mission) this.mem[v.id] = [v.x, v.y, g.time]; } });
    }
    if (g.mission) return; this.eyes = g.time;
    // An honest rival, open matches: where something is it knows only from its own people (and its friends'). Houses stay where they were seen; of people it remembers the place for a while.
    const us = g.sides > 2 ? g.active.filter((e) => e.owner >= 0 && g.team[e.owner] === g.team[this.owner] && !e.dead) : mine;
    for (const id in this.mem) if (!g.byId.has(+id)) delete this.mem[id];
    for (const b of g.active) {
      if (b.kind !== 'building' || b.dead || this.mem[b.id] || b.owner < 0 || !g.foe(b.owner, this.owner)) continue; const h = (b.size || 2) / 2;
      if (us.some((u) => { const d = Math.hypot(u.x - b.x, u.y - b.y) - h; return d <= u.def.los || (b.def.atk && d <= b.def.range && u.lastHit !== undefined && g.time - u.lastHit < 2); })) this.mem[b.id] = [b.x, b.y, g.time]; // whoever is shot at knows from where
    }
    if (!(g.time < (this.told || 0))) { // the hall has fallen and few houses are left: country people tell where they stand, as they tell the player (showLast in js/game.js)
      this.told = g.time + 5; const own = g.active.filter((e) => e.kind === 'building' && e.owner === this.foe && !e.dead), last = own.filter((e) => e.type !== 'farm' && !e.def.passive && !e.def.lowly);
      if (last.length <= 6 && !own.some((e) => e.type === 'town' && e.built)) for (const b of last) this.mem[b.id] ||= [b.x, b.y, g.time];
    }
  }

  // Nobody lays the first stone of a new hall under the eyes of an army: only when no enemy soldier was within 16 steps for 20 seconds. Open matches only.
  quietAt(at) {
    const g = this.g; if (g.mission) return true;
    let near = false; g.forUnitsNear(at.x, at.y, 16, (v) => { if (!near && !v.dead && !v.fled && v.def.atk > 0 && v.def.cls !== 'villager' && g.foe(v.owner, this.owner) && Math.hypot(v.x - at.x, v.y - at.y) <= 16) near = true; });
    if (near || this.sawT === undefined) this.sawT = near ? g.time : -99; return g.time - this.sawT > 20;
  }
  // The next building worth having, or null.
  goal(town, blds, pending, vc, soldiers) {
    if (!blds.some((b) => b.type === 'town') && !this.quietAt(town)) return null; // until then it lays no other stone either: else it would put up house after house in the middle of the fight
    const g = this.g, p = g.players[this.owner], t = g.time;
    const n = (k) => blds.filter((b) => b.type === k).length, busy = (k) => pending.some((b) => b.type === k), next = p.age + 1;
    const open = (k) => !BUILDINGS[k] || !BUILDINGS[k].unseen && ageOf(BUILDINGS[k], g.mission) <= p.age, first = this.cfg.first && !open(this.cfg.first) ? null : this.cfg.first; // what belongs to a later age is passed over, so that it never waits for it
    const want = [
      ['town', !blds.some((b) => b.type === 'town')],
      ['house', p.popCap - p.pop < (vc < 12 ? 3 : 6) && p.popCap < this.people + (n('arogya') || (n('siegeyard') && !UNITS.ram.unseen) || (n('market') && !BUILDINGS.sarai.unseen) ? 10 : 0)], // room for the physicians, a ram and caravans
      ['storehouse', n('storehouse') < 1 && vc >= 7],
      ['barracks', n('barracks') < 1 && vc >= 8],
      ['farm', n('farm') < (p.res.wood > 700 ? Math.min(this.pack ? 24 : 14, Math.floor(vc / 1.7)) : Math.min(9, Math.floor(vc / 2.5))) && t > 100 && (p.res.food < 90 || !g.findNode(town.x, town.y, 'food', 12, null))],
      ...(first ? [[first, n(first) < 1 && vc >= 10], [first, n(first) < (t > 1200 ? 3 : 2) && t > 600 && vc >= 16 && p.res.wood > 450]] : []),
      ['range', n('range') < 1 && vc >= 11],
      ['mill', !g.mission && n('mill') < 1 && n('farm') > 2 && vc >= 10], // every kingdom begins with one: only when it has lost it
      ['storehouse', n('storehouse') < 2 && vc >= 12],
      ['stable', n('stable') < 1 && vc >= 14 && soldiers >= 4],
      ['market', !g.mission && !BUILDINGS.market.unseen && n('market') < 1 && vc >= 13 && (t > 540 || ['stone', 'iron', 'wood'].some((r) => this.gone(r)))],
      ['dock', !g.mission && wantsYard(this, blds, vc, soldiers)], // js/dock.js
      ['age' + next, (t > this.cfg['age' + next] || (this.cfg.guard && g.rules && g.players[0].age >= next)) && g.readyToAdvance(this.owner) && !g.advancing(this.owner) && !['stone', 'iron'].some((r) => p.res[r] < AGES[next].cost[r] && this.lost(r))],
      ['vidya', !g.mission && !BUILDINGS.vidya.unseen && n('vidya') < 1 && t > this.cfg.learnAt && vc >= 14 && soldiers >= 4], // the seat of learning, once the town stands and a few soldiers guard it
      ['barracks', this.pack && p.res.wood > 700 && n('barracks') < 3 && vc >= 16],
      ['lookout', !g.mission && n('lookout') < 1 && t > 300 && vc >= 10], // a watchtower at the edge of the town, on the side of the enemy
      ['tower', n('tower') < 1 && t > (this.cfg.towerAt || 420)],
      ['elephantpen', n('elephantpen') < 1 && vc >= 13 && t > 420],
      ['siegeyard', !g.mission && n('siegeyard') < 1 && vc >= 13 && t > 420 && soldiers >= 4],
      ['barracks', n('barracks') < 2 && t > 660 && vc >= 16],
      ['arogya', !g.mission && n('arogya') < 1 && vc >= 14 && soldiers >= 8 && t > (this.cfg.careAt || this.cfg.gains)],
      ['smithy', !g.mission && n('smithy') < 1 && vc >= 14 && soldiers >= 6 && t > Math.max(430, this.cfg.gains)],
      ['tower', n('tower') < (this.cfg.towers || 3) + this.ward('towers') && t > (this.cfg.towers > 3 || this.ward('towers') ? 300 + 90 * n('tower') : 780)],
      ['lookout', !g.mission && n('lookout') < 2 && t > 700 && vc >= 14], // and one on the flank
      ['fort', !g.mission && !BUILDINGS.fort.unseen && n('fort') < 1 && t > 1000 && vc >= 20 && soldiers >= 8 && !(p.res.stone < 650 && this.lost('stone'))], // one, late, when the town can spare the stone
      ['malik', t > 1100 && vc >= 24 && soldiers >= 8 && !barred(g, this.owner, 'malik') && !['stone', 'iron'].some((r) => p.res[r] < price('malik')[r] && this.lost(r))], // it saves for it late, when the town is large and an army stands
      ['storehouse', !g.mission && n('storehouse') < 5 && vc >= 14 && t > 600 && !!this.farOre(town, blds)],
      ['wonder', this.strong(vc)],
    ];
    const w = want.find(([k, yes]) => yes && open(k) && (!(this.pack || this.long) || !this.final || NEEDED.has(k) || RAISES.has(k)) && (!(this.tired || this.worn) || NEEDED.has(k)) && !busy(k) && !(this.full[k] > t - 45)); // where there was no room for it, it goes on with the next thing for a while
    return w ? w[0] : null;
  }

  // Late in a match, with a full army and nobody stronger in sight, it can win by a wonder.
  strong(vc) {
    const g = this.g, me = this.owner, p = g.players[me];
    if (g.mission || p.age < BUILDINGS.wonder.age || g.time < this.cfg.wonder || vc < this.cfg.villagers * 0.7 || g.wonderOf(me) || g.advancing(me)) return false;
    if (g.difficulty !== 'hard' && g.players.some((q, k) => k && k !== me && g.wonderOf(k))) return false; // one wonder of the rivals at a time: three at once cannot be stopped by one army (Easy, 42 minutes)
    if (Object.keys(price('wonder')).some((r) => p.res[r] < price('wonder')[r] && this.lost(r))) return false;
    const army = g.active.filter((e) => e.owner === me && e.kind === 'unit' && !e.dead && e.type !== 'villager'), foes = Object.values(this.known).filter((k) => k !== 'villager').length;
    return army.length >= this.host() && army.length >= foes;
  }
  // the army it wants to have before it thinks of a wonder
  host() { return Math.min(10, Math.ceil(this.cfg.waveMax * 0.45)); }
  // Damaged buildings are mended once the fighting is over, the hall and the wonder's guards first.
  mend(blds, vills) {
    const g = this.g, hurt = blds.filter((b) => b.built && !b.def.passive && b.type !== 'farm' && b.hp < b.maxHp * 0.75 && g.time - (b.lastHit || -99) > 10).sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp);
    if (!hurt.length || vills.length < 6) return;
    const at = (v) => v.order && v.order.t === 'build' && g.byId.get(v.order.id), busy = vills.filter((v) => { const b = at(v); return b && b.built && !b.def.passive; }).length;
    const b = hurt.find((h) => !vills.some((v) => at(v) === h));
    if (!b || busy >= this.cfg.menders) return;
    const v = this.builder(vills, b.x, b.y);
    if (v && !(v.carry && v.carry.n > 6)) g.cmdBuild([v], b);
  }

  // Soldiers in the proportions that answer what the enemy has been seen to field.
  train(blds, army, keep, p, hands = 0) {
    if (blds.some((b) => b.popBlocked && b.queue[0] && (UNITS[b.queue[0].type]?.walls || UNITS[b.queue[0].type]?.heals || UNITS[b.queue[0].type]?.caravan))) return; // a ram, a caravan or a Vaidya is ready and waits for a free place: the next one is theirs
    // The elephant lord has grown up without elephants: from the Kila Age on two of them may come above the number of people it keeps, or a small kingdom that is full would never have any.
    const herd = !this.g.mission && this.cfg.first === 'elephantpen' && !this.tired && this.g.players[this.owner].age >= BUILDINGS.elephantpen.age && army.filter((u) => u.def.cls === 'elephant').length < 2 ? 2 * UNITS.elephant.pop : 0, only = herd && p.pop >= this.people; // only: nobody but them
    const many = this.worn ? this.least : this.soft ? this.soft.army + this.answers(0.7) : Math.max(this.clock && this.people - this.hands, (this.target() ? this.waveMost : this.wave) + this.cfg.spare + (this.great && this.cfg.more || 0) + this.ward('men')); // with a clock of its own: everybody who is no villager
    const idle = this.clock ? Math.max(0, hands - this.hands) : 0; // more villagers than it wants by now: they take no soldier's place
    if (p.pop >= Math.min(p.popCap, this.worn ? 1e9 : this.people + herd + idle) || army.length >= many) return;
    if (this.cfg.follow && this.g.time < (this.nextMan || 0)) return;
    const g = this.g, seen = { inf: 0, archer: 0, cav: 0, chariot: 0, elephant: 0 };
    let all = 0;
    for (const id in this.known) { const c = UNITS[this.known[id]]?.cls; if (c in seen) { seen[c]++; all++; } }
    const part = (c) => (all ? seen[c] / all : 0) * Math.min(1, all / 5), mix = { ...MIX };
    mix.spearman += 2.4 * (part('cav') + part('chariot')) + 3 * part('elephant');
    mix.javelin += 2.6 * part('archer'); mix.archer += 1.6 * part('inf'); mix.swordsman += 0.8 * part('inf'); mix.guardsman += 0.8 * part('inf'); mix.warelephant += 0.4 * part('inf'); mix.horseman += 2.2 * part('archer'); mix.elephant += 0.4 * part('inf'); mix.rajput += 1.8 * part('archer'); mix.cholaguard += 2.2 * (part('cav') + part('chariot')) + 2.6 * part('elephant');
    const have = {}; let total = 1;
    for (const u of army) { have[u.type] = (have[u.type] || 0) + 1; total++; }
    for (const b of blds) for (const q of b.queue) if (mix[q.type]) { have[q.type] = (have[q.type] || 0) + 1; total++; }
    const makers = blds.filter((b) => b.built && b.def.trains && b.type !== 'town' && !b.def.wharf && !b.def.cares), can = new Set(makers.flatMap((b) => g.trains(b)).filter((k) => UNITS[k].atk && UNITS[k].cls !== 'villager'));
    for (const k of can) if (mix[k] === undefined) mix[k] = this.worth(k, part); // a kind this list does not know yet
    // What a character is known for comes first (kin in js/rivals.js: so many of them): it keeps room for them until they can be trained, and then trains nobody else as long as a handful guards the town.
    const loved = this.cfg.kin && !g.mission ? [...can].filter((k) => this.cfg.likes[k] > 2) : null, ours = loved && army.filter((u) => this.cfg.likes[u.type] > 2).length + blds.reduce((q, b) => q + b.queue.filter((x) => this.cfg.likes[x.type] > 2).length, 0);
    if (loved && !loved.length && this.soft && army.length >= 6 + this.answers(0.5)) return; const first = loved && loved.length && ours < this.cfg.kin && army.length >= 6 + this.ward('men') ? new Set(loved) : null;
    if (can.has('guardsman')) mix.swordsman = 0.3; // the better man for the same iron
    if (can.has('rajput')) mix.horseman = 0.4; // enough for raids
    if (can.has('cholaguard')) mix.spearman *= 0.4;
    // no use saving for what can never be paid: late in the game the iron is all dug up
    for (const k of can) for (const r in UNITS[k].cost) if (p.res[r] < UNITS[k].cost[r] && this.gone(r)) can.delete(k);
    if (this.cfg.likes) for (const k in this.cfg.likes) if (mix[k]) mix[k] *= this.cfg.likes[k];
    if (this.cfg.likes) for (const k of can) if (UNITS[k].own && !this.cfg.likes[k]) mix[k] *= this.cfg.likes[KIN[UNITS[k].cls]] || 1;
    let sum = 0;
    for (const k of can) sum += mix[k];
    const short = (k) => (mix[k] / sum) * total - (have[k] || 0);
    const pays = (cost) => Object.keys(cost).every((r) => p.res[r] - (keep[r] || 0) >= cost[r]);
    // put money aside for the kind it lacks most, so that elephants and chariots are not crowded out by cheap spearmen
    const lack = [...can].sort((x, y) => short(y) - short(x))[0];
    if (!first && lack && total > 7 + this.ward('men') && !pays(UNITS[lack].cost)) { keep = { ...keep }; for (const r in UNITS[lack].cost) keep[r] = (keep[r] || 0) + UNITS[lack].cost[r]; }
    for (const b of makers) {
      if (b.queue.length >= 2) continue;
      const best = g.trains(b).filter((k) => (!only || UNITS[k].cls === 'elephant') && (!first || first.has(k)) && pays(UNITS[k].cost)).sort((x, y) => short(y) - short(x))[0];
      // rather save for what is missing than take whatever is cheap
      if (best && (short(best) > -1 || p.res.food > 500)) {
        g.cmdTrain(b, best);
        if (this.cfg.follow) { this.nextMan = g.time + this.cfg.follow.pace * this.slowly * (UNITS[best].cls === 'elephant' ? 2 : 1) * Math.min(1, 40 / Math.max(1, this.rated)) ** (this.soft ? 2 : 1); return; } // losses are not made good while the fight still goes on
      }
    }
  }

  // One improvement at a time, out of what is left after the next building or age and a few soldiers.
  improve(blds, army, keep, p) {
    const spare = (r) => p.res[r] - 0.6 * (keep[r] || 0) - (r === 'food' ? 120 : 60), w = wish(this.g, blds, army, spare, this.g.time > (this.cfg.steps || 0));
    if (w && !this.g.cmdTrain(w.b, w.k)) this.nextGain = this.g.time + (IMPROVEMENTS[w.k].gives && this.cfg.stepRest || this.cfg.gainRest) * (this.ward('men') > 4 ? 45 / this.g.players[0].pop : 1);
  }
  // The studies of the Vidyapitha have a turn of their own, half as long: they run side by side, and what pays early is taken first (wishStudy in js/vidya.js).
  study(blds, keep, p, units) {
    const spare = (r) => p.res[r] - 0.6 * (keep[r] || 0) - (r === 'food' ? 120 : 60), s = wishStudy(this.g, blds, units, spare, this.cfg.studies || 1);
    if (s && !begin(this.g, s.b, s.k)) this.nextStudy = this.g.time + this.cfg.gainRest / 2;
  }

  // How many of a newer kind of soldier it wants, judged by his class alone.
  worth(k, part) {
    const { cls, bonus = {} } = UNITS[k];
    let n = { inf: 1.4, archer: 1.3, cav: 1, chariot: 0.6, elephant: 0.5 }[cls] || 0.4; // engines and the like: a few
    for (const c of ['inf', 'archer', 'cav', 'chariot', 'elephant']) if (bonus[c] > 1) n += (bonus[c] - 1) * 1.6 * part(c);
    return n;
  }
  // One trade at a time: it buys what the next thing on its list lacks, or what the map no longer gives, and pays with what it has too much of.
  trade(goal, p) {
    const g = this.g;
    if (!g.hasMarket(this.owner)) return;
    const need = goal ? price(goal) : {}, all = Object.keys(p.res), poor = p.pop < 6 && p.res.food < 100, want = (r) => (poor ? 0 : (need[r] || 0) + (r === 'food' ? 300 : 200)); // kept for soldiers, but for the last few people everything is sold
    const gap = !poor && this.walls && !this.pack && this.walls.short && p.res.stone < 60 && offOf(p, 'stone') < 80; // a hole in the rampart: stone before anything else, or the cheaper gold is bought for ever and the hole stays
    const lack = poor ? 'food' : gap ? 'stone' : all.filter((r) => p.res[r] < Math.max(need[r] || 0, this.gone(r) ? 250 : r === 'wood' ? 0 : r === 'food' && this.pack && p.res.wood > 900 ? 300 : 60)).sort((a, b) => offOf(p, a) - offOf(p, b))[0];
    if (lack && offOf(p, lack) < 80 && !g.cmdTrade(this.owner, 'buy', lack)) return;
    const spare = all.filter((r) => r !== lack && (poor || !this.gone(r)) && p.res[r] >= want(r) + LOT * (lack ? 1 : 6) && (gap || offOf(p, r) > -40)).sort((a, b) => p.res[b] - want(b) - p.res[a] + want(a))[0];
    if (spare && (lack || p.market.purse < 600)) g.cmdTrade(this.owner, 'sell', spare);
  }
  // it can neither be dug nor bought
  lost(r) { return this.gone(r) && !this.g.hasMarket(this.owner); }
  // nothing left of it as far as its villagers go (farms always give food)
  gone(r) { const s = this.g.map.starts[this.owner]; return r !== 'food' && !this.g.ents.some((e) => e.kind === 'node' && e.res === r && !e.dead && Math.hypot(e.x - s.x, e.y - s.y) < REACH); }
  // The nearest ore it still digs, when that is a long way from every storehouse.
  farOre(town, blds) {
    for (const r of ['iron', 'stone']) {
      const node = this.g.findNode(town.x, town.y, r, REACH, null);
      if (node && !blds.some((b) => takes(b.def, r) && Math.hypot(b.x - node.x, b.y - node.y) < 11)) return node;
    }
    return null;
  }

  power(list) { let s = 0; for (const u of list) s += Math.sqrt(u.hp * u.def.atk) * (u.def.walls ? 0.2 : 1) * (u.def.cls === 'villager' ? 0.3 : 1); return s; }

  // Waves, raids and the army at home.
  command(army, town) {
    const g = this.g, cfg = this.cfg, me = this.owner, s = g.map.starts[me], o = g.map.starts[this.foe];
    for (const set of [this.attackers, this.raiders]) for (const id of set) { const u = g.byId.get(id); if (!u || u.dead) set.delete(id); }
    if (this.called) { // a troop that was announced: whoever waits for it is told when it never comes
      if ([...this.attackers].some((id) => { const u = g.byId.get(id); return Math.hypot(u.x - o.x, u.y - o.y) < 22; })) this.called = false;
      else if (!this.attackers.size) { this.called = false; g.events.push({ type: 'say', text: proper(`The soldiers of ${g.players[me].realm} did not reach your town.`) }); }
    }
    const home = army.filter((u) => !this.attackers.has(u.id) && !this.raiders.has(u.id) && !this.posts?.has(u.id));
    const toward = (part) => clear(g.map, (k) => (g.map.land.way ? onWay(g.map.land, me, k, this.foe) : { x: s.x + (o.x - s.x) * k, y: s.y + (o.y - s.y) * k }), part); // never on a bridge or right before it

    // a few stragglers do not hold up the next wave, and an enemy without soldiers is not given time to recover
    const mild = g.time < (cfg.mercy || 0) && !this.target() && !this.weak, final = this.final;
    const beaten = !cfg.mercy && g.time > 700 && !Object.values(this.known).some((k) => k !== 'villager'), p = g.players[me];
    // elephants take the room of three: with the kingdom full, half the number is a whole army
    const full = p.pop >= this.people - 3 ? Math.ceil(this.wave * 0.5) : this.wave;
    const mark = this.target(), own = g.wonderOf(me), many = cfg.nerve ? 12 : 8;
    const late = mark && mark.built && mark.count < 100; // the last moment: whoever there is
    const pack = this.pack, still = g.time - this.lastAttack; // after seven minutes without an attack fifteen will do
    const soft = this.soft, visit = soft && (soft.visits[this.visits || 0] || [1e9, 99, 99]);
    if (soft) { // whoever chases beaten attackers turns round half way, or the chase would become an early attack
      const astray = home.filter((u) => u.order && Math.hypot(u.x - o.x, u.y - o.y) < Math.hypot(u.x - s.x, u.y - s.y));
      if (astray.length) g.cmdMove(astray, toward(0.12).x, toward(0.12).y, false);
    }
    const herd = cfg.herd && !this.herded && !mark && g.time > (soft ? soft.visits[0][0] : 0) && home.some((u) => u.def.cls === 'elephant'); // the elephant lord does not wait long to show the first one he has
    const need = herd ? cfg.herd : visit ? (g.time > visit[0] ? visit[1] : 1e9) : pack && !mark && !own ? Math.max(still > 420 ? 15 : pack, this.clock && !final ? Math.round(home.length * cfg.steady.goes) : 0) : mark ? (late ? 3 : Math.min(many, cfg.waveMax)) : own ? 99 : beaten && !this.saving && !this.rebuffed ? Math.min(6, this.wave) : final ? Math.min(full, g.time - this.lastAttack > 200 ? 18 : 32) : full; // its own wonder is not left alone
    if (this.attackers.size < Math.max(1, this.sent * 0.35) && (g.time > cfg.firstAttack || mark) && home.length >= need + (mark || final ? 0 : this.ward('stay')) && g.time - this.lastAttack > (late ? 25 : (cfg.rest || 60) * (this.worn && !final ? cfg.steady.calm : 1))) {
      if (herd) this.herded = true; this.lastAttack = g.time; this.phase = 'gather'; this.phaseT = g.time; this.sent = home.length; this.attackers.clear();
      if (!cfg.shy || g.active.filter((e) => e.owner === this.foe && e.kind === 'unit' && !e.dead && e.type !== 'villager' && !e.def.boat).length >= cfg.shy) this.wave = Math.min(this.waveMost, this.wave + cfg.waveGrow); // shy: js/rivals.js
      const stay = visit ? Math.max(0, home.length - visit[2] - this.answers(0.2)) : final ? 0 : cfg.mercy && !mark ? home.length - need : mark || !cfg.nerve ? 0 : Math.max(this.ward('stay'), Math.min(6, home.length - need)), kin = (u) => (u.def.walls ? -1 : cfg.kin && cfg.likes[u.type] > 2 ? 0 : 1), go = [...home].sort((a, b) => kin(a) - kin(b) || a.id - b.id).slice(0, home.length - stay); // whoever is more than the wave needs, the newest, keeps watch at home
      this.sent = go.length; this.since = 0; this.razed = g.stats[me].razed; // since: when the first of them reached the town
      if (g.rules && this.foe0 && (visit || !this.warned)) { this.warned = true; this.called = true; g.events.push({ type: 'say', text: proper(`Soldiers of ${g.players[me].realm} are on the march to your town${sideOf(g, s.x, s.y) ? ` from the ${sideOf(g, s.x, s.y)}` : ''}. Keep spearmen near the hall.`), bad: true }); } // nobody is surprised at the first knock
      if (visit) this.visits = (this.visits || 0) + 1;
      this.small = !!visit; this.rebuffed = !visit && !mark && go.length < full; // a small raid is tried once; if its men do not come back, the next one waits for the whole wave
      for (const u of go) this.attackers.add(u.id);
      const at = toward(0.36); // on its own side of the river, so that the slow ones catch up
      g.cmdMove(go, at.x, at.y, true);
    }
    else if (final && this.attackers.size && this.phase === 'assault' && home.length >= 10) { for (const u of home) this.attackers.add(u.id); this.sent = this.attackers.size; g.cmdMove(home, toward(0.85).x, toward(0.85).y, true); } // more men for the last fight
    const wave = [...this.attackers].map((id) => g.byId.get(id));
    if (wave.length) {
      if (this.phase === 'gather') {
        const at = toward(0.36), there = wave.filter((u) => Math.hypot(u.x - at.x, u.y - at.y) < 5 + Math.sqrt(wave.length) * 1.3).length; // they stand in rows, and the rows are broad
        if (there >= wave.length * 0.8 || g.time - this.phaseT > 50) { this.phase = 'assault'; for (const u of wave) if (!u.order || u.order.t !== 'attack') u.order = null; }
      } else {
        const cx = wave.reduce((a, u) => a + u.x, 0) / wave.length, cy = wave.reduce((a, u) => a + u.y, 0) / wave.length, foes = [];
        g.forUnitsNear(cx, cy, 10, (v) => { if (g.foe(v.owner, me) && !v.dead) foes.push(v); });
        if (!final && (this.small ? wave.length <= this.sent / 2 : wave.length < this.sent * cfg.nerve && this.power(foes) > this.power(wave) * 1.3) || hopeless(this, wave)) {
          g.cmdMove(wave, toward(0.12).x, toward(0.12).y, false); // beaten: save the rest for the next wave
          this.attackers.clear(); this.lastAttack = g.time;
        } else if ((mild || this.small) && this.enough(wave, o)) {
          g.cmdMove(wave, toward(0.12).x, toward(0.12).y, false); this.attackers.clear(); this.lastAttack = g.time; // it was a lesson, not the end
        } else this.press(this.seize(wave));
      }
    }

    wits(this, army, [...this.attackers].map((id) => g.byId.get(id)), o, toward(0.12)); // js/wits.js: how the men are led

    // horsemen slip round the fighting and hunt villagers at work
    const riders = home.filter((u) => u.type === 'horseman');
    if (cfg.raid && !soft && !this.raiders.size && g.time > cfg.raidAt && riders.length >= cfg.raid && g.time - this.lastRaid > 150) {
      this.lastRaid = g.time; if (g.rules && this.foe0 && !this.rode) { this.rode = true; g.events.push({ type: 'say', text: proper(`Horsemen of ${g.players[me].realm} ride out to hunt villagers. The bell calls everybody inside.`), bad: true }); }
      for (const u of riders.slice(0, cfg.raid + 1)) this.raiders.add(u.id);
    }
    const raid = [...this.raiders].map((id) => g.byId.get(id));
    if (raid.length) {
      const free = raid.filter((u) => !u.order || (u.order.t === 'attack' && g.byId.get(u.order.id)?.kind === 'building'));
      if (raid.length < 2) { g.cmdMove(raid, s.x, s.y, false); this.raiders.clear(); }
      else if (free.length) {
        const prey = this.nearest(free[0], (e) => e.type === 'villager', (e) => -0.7 * Math.hypot(e.x - o.x, e.y - o.y)); // best those far from their hall
        if (prey) g.map.findPath(free[0].x, free[0].y, prey, me);
        if (prey && g.map.reached) { if (prey.gone) g.cmdMove(free, prey.x, prey.y, true); else g.cmdAttack(free, prey); } // gone: seen there a while ago
        else if (!prey && !g.mission && (this.hunts = this.rideOf === this.lastRaid ? this.hunts + 1 : 0) < 5) { this.rideOf = this.lastRaid; const a = Math.atan2(s.y - o.y, s.x - o.x) + [0, 0.8, -0.8, 1.6, -1.6][this.hunts], at = g.map.nearestPassable(Math.floor(o.x + Math.cos(a) * 20), Math.floor(o.y + Math.sin(a) * 20), 6) || [s.x, s.y]; g.cmdMove(free, at[0] + 0.5, at[1] + 0.5, true); } // nobody has seen a villager yet: they look round the edge of the town
        else { g.cmdMove(raid, s.x, s.y, false); this.raiders.clear(); } // nobody to be had, or all behind walls
      }
    }

    if (hold(this, home)) return; // the enemy is at a bridge near the town: js/bridges.js
    if (!this.attackers.size) { // gather the home army in front of the base
      const d = Math.hypot(o.x - s.x, o.y - s.y), at = own ? { x: own.x + Math.sign(o.x - s.x) * 5, y: own.y + Math.sign(o.y - s.y) * 5 } : this.yard ? { x: s.x + (this.yard.x - s.x) * 0.5, y: s.y + (this.yard.y - s.y) * 0.5 } : toward(7 / d); // on the square, near its villagers: at the far end of the drill ground they came too late
      const stray = army.filter((u) => !this.raiders.has(u.id) && !this.posts?.has(u.id) && !u.order && Math.hypot(u.x - at.x, u.y - at.y) > 5 + Math.sqrt(army.length) * 1.3);
      if (stray.length) g.cmdMove(stray, at.x, at.y, true);
    }
  }
  // Has a wave of a mild rival done all it came for?
  enough(wave, o) {
    if (!this.since && wave.some((u) => Math.hypot(u.x - o.x, u.y - o.y) < 16)) this.since = this.g.time;
    return this.g.stats[this.owner].razed >= this.razed + 2 || (this.since > 0 && this.g.time - this.since > 90);
  }
  // The wonder the other side is building or has built, once there is something to stop.
  target() { const w = this.g.sides > 2 ? this.g.against[this.owner].map((o) => this.g.wonderOf(o)).find((q) => q && (q.built || q.progress > 0.25)) : this.g.wonderOf(1 - this.owner); return w && (w.built || w.progress > 0.25) ? w : null; }
  // The nearest of the wave stand around the enemy's wonder to stop its count; the rest are free for other work. Returns those without orders.
  seize(wave) {
    const w = this.target();
    if (!w) return wave.filter((u) => !u.order);
    const far = (u) => Math.hypot(u.x - w.x, u.y - w.y), guard = [...wave].sort((a, b) => far(a) - far(b)).slice(0, Math.max(8, Math.ceil(wave.length * 0.6)));
    const go = guard.filter((u) => far(u) > w.size / 2 + 5.5 && (!u.order || (u.order.t === 'attack' && !u.order.breach && this.g.byId.get(u.order.id)?.kind === 'building')));
    if (go.length) this.g.cmdMove(go, w.x + 3.5, w.y + 3.5, true);
    return wave.filter((u) => !u.order && !guard.includes(u));
  }
  // The nearest of the enemy's people or houses that it knows of. Somebody who is out of sight now is looked for where he was seen last (gone), a villager for a minute and a half, a soldier for half a minute.
  nearest(from, test, extra = () => 0) {
    const g = this.g; let best = null, bd = 1e9, at = null;
    for (const e of g.mission ? g.ents : Object.keys(this.mem).map((id) => g.byId.get(+id))) {
      if (!e || e.dead || e.housed || e.owner !== this.foe || !test(e)) continue; let p = e;
      if (!g.mission && e.kind === 'unit') { const [x, y, t] = this.mem[e.id]; if (t < this.eyes) { if (g.time - t > (e.type === 'villager' ? 90 : 30) || Math.hypot(from.x - x, from.y - y) < 3) continue; p = { x, y }; } }
      const d = Math.hypot(p.x - from.x, p.y - from.y) + extra(e);
      if (d < bd) { bd = d; best = e; at = p; }
    }
    return best && at !== best ? { id: best.id, type: best.type, kind: 'unit', def: best.def, x: at.x, y: at.y, gone: true } : best;
  }
  // It knows of nothing there: to the place of the other town, which everybody knows, and then round it, wider and wider.
  seek(idle) {
    const g = this.g, o = g.map.starts[this.foe], c = idle[0]; if (this.soughtOf !== this.foe + ':' + this.lastAttack) { this.soughtOf = this.foe + ':' + this.lastAttack; this.sought = 0; }
    let to = o; if (this.sought || Math.hypot(c.x - o.x, c.y - o.y) < 9) { const k = ++this.sought, a = k * 1.1 + this.lastAttack, r = 8 + (k * 1.6) % (g.map.size * 0.7), N = g.map.size, p = g.map.nearestPassable(Math.max(3, Math.min(N - 4, Math.floor(o.x + Math.cos(a) * r))), Math.max(3, Math.min(N - 4, Math.floor(o.y + Math.sin(a) * r))), 6); if (p) to = { x: p[0] + 0.5, y: p[1] + 0.5 }; }
    g.cmdMove(idle, to.x, to.y, true);
  }
  // Elephants and swordsmen break buildings; the others go for people first.
  press(idle) {
    if (!idle.length) return;
    const g = this.g, rams = idle.filter((u) => u.def.bonus?.building), rest = idle.filter((u) => !u.def.bonus?.building);
    if (rams.length) { const b = this.nearest(rams[0], (e) => e.kind === 'building' && e.type !== 'farm' && !e.def.passive, (e) => (this.final && e.def.trains && e.built ? -9 : e.def.lowly ? 30 : 0)); if (b) g.cmdAttack(rams, b); else if (!g.mission && !rest.length) this.seek(rams); else if (!g.mission) rest.push(...rams); }
    if (rest.length) { const t = this.nearest(rest[0], (e) => e.type !== 'farm' && !e.def.passive && !e.def.boat, (e) => (e.kind === 'unit' ? 0 : e.def.lowly ? 30 : 4)); if (t) g.cmdMove(rest, t.x, t.y, true); else if (!g.mission) this.seek(rest); }
  }

  threat(blds, vills) {
    const g = this.g;
    for (const e of [...blds, ...vills]) {
      if (e.lastHit && g.time - e.lastHit < 4) {
        const t = g.findEnemyNear(e, 9, true);
        if (t) return t;
      }
    }
    const own = g.wonderOf(this.owner);
    return own ? g.findEnemyNear(own, own.size / 2 + 7, true) : null;
  }

  assign(vills, blds, town, pending, goal) {
    const g = this.g, great = pending.find((b) => b.def.sacred);
    if (great) for (let n = vills.filter((v) => v.order && v.order.id === great.id).length; n < Math.min(8, vills.length * 0.4); n++) { const v = this.builder(vills, great.x, great.y); if (!v) break; g.cmdBuild([v], great); }
    if (!g.mission && goal && (g.players[this.owner].age < 2 || (goal.startsWith('age') && g.difficulty === 'hard')) && g.time - (this.sentT || 0) > 15) { // before there is a market, and on Hard for every new age: when nobody is idle, two are called away to dig what is still lacking
      const has = g.players[this.owner].res, at = (v) => v.order && (v.order.res || (v.order.then && v.order.then.res));
      for (const r of ['stone', 'iron']) {
        if (has[r] >= (price(goal)[r] || 0) || vills.filter((v) => at(v) === r).length > 1) continue;
        const node = g.findNode(town.x, town.y, r, REACH, null), v = node && vills.filter((q) => q.order && q.order.t === 'gather' && ['food', 'wood'].includes(at(q)) && !(q.carry && q.carry.n > 4)).sort((x, y) => has[at(y)] - has[at(x)])[0];
        if (v) { g.cmdGather([v], node); this.sentT = g.time; break; }
      }
    }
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
    const stock = g.players[this.owner].res, gram = !g.mission && g.players[this.owner].age < 2; if (gram && g.time >= 150) Object.assign(share, { food: 0.42, wood: 0.42, iron: 0.09 }); // spearmen and archers are paid in food and wood; gold and stone are for the next age
    if ((this.walls && !this.pack && this.walls.short > stock.stone) || (this.ward('men') > 4 && stock.stone < 150)) share.stone = 0.15; // stone for towers, before the great army comes
    const late = !g.mission && g.time > this.cfg.wonder * 0.7 && !g.wonderOf(this.owner), enough = (r) => Math.max(gram && (r === 'stone' || r === 'iron') ? 180 : stock.food < 120 && (r === 'stone' || r === 'iron') ? 260 : 450, (goal && price(goal)[r]) || 0, late ? price('wonder')[r] : 0);
    if (late) for (const r of ['stone', 'iron']) if (stock[r] < price('wonder')[r]) share[r] = Math.max(share[r], 0.16); // stone for the wonder is not dug in a day
    if (goal) for (const r in price(goal)) if (stock[r] < price(goal)[r]) share[r] = Math.max(0.1, share[r]) * 1.5;
    for (const r in share) if (stock[r] > enough(r)) share[r] *= 0.25;
    // move a couple of workers off whatever is piling up
    if (g.time - (this.rebalanceT || 0) > 20) {
      this.rebalanceT = g.time;
      const rich = Object.keys(share).filter((r) => stock[r] > enough(r));
      const poor = Object.keys(share).some((r) => share[r] && stock[r] < 80);
      if (rich.length && poor) {
        let moved = 0;
        for (const v of vills) {
          if (moved < 3 && v.order && v.order.t === 'gather' && rich.includes(v.order.res)) { tally[v.order.res]--; v.order = null; v.path = null; idle.push(v); moved++; }
        }
      }
    }
    if (this.pack) for (const r of ['wood', 'stone', 'iron']) if (this.gone(r)) share[r] = 0; // or everybody sent for stone that is not there would cut wood for ever, beside empty fields
    for (const v of idle) {
      let pick = 'food', worst = 1e9;
      for (const r in share) {
        if (!share[r]) continue;
        const ratio = tally[r] / (share[r] * total);
        if (ratio < worst) { worst = ratio; pick = r; }
      }
      const beast = pick === 'food' && g.herds.choice(v, vills, town);
      if (beast) { g.cmdGather([v], beast); tally.food++; continue; }
      let node = g.findNode(town.x, town.y, pick, 26, v) || (!g.mission && (pick === 'stone' || pick === 'iron') ? g.findNode(town.x, town.y, pick, REACH, v) : null);
      if (!node) node = g.findNode(town.x, town.y, 'wood', 40, v);
      if (node) { g.cmdGather([v], node); tally[node.res]++; }
    }
  }

  site(type, cx, cy, minR = 4, maxR = 16, within = !!(this.walls && this.walls.ring && maxR > 8)) {
    const g = this.g, size = BUILDINGS[type].size;
    const tries = [];
    for (let r = minR; r <= maxR; r++) {
      for (let n = 0; n < 14; n++) {
        const a = g.rnd() * Math.PI * 2;
        tries.push([Math.round(cx + Math.cos(a) * r - size / 2), Math.round(cy + Math.sin(a) * r - size / 2)]);
      }
      for (const [tx, ty] of tries) {
        // keep a one-tile lane around every building so units can pass
        const lane = !this.g.mission && type !== 'farm' && r < maxR ? 2 : 1; // two tiles where there is room
        if (g.map.areaFree(tx - lane, ty - lane, size + 2 * lane) && !(this.walls && this.walls.bars(tx, ty, size)) && (!within || this.walls.inside(tx + size / 2, ty + size / 2))) return [tx, ty];
      }
      tries.length = 0;
    }
    return within ? this.site(type, cx, cy, minR, maxR, false) : null; // no room left behind the rampart
  }
  // The place the plan of the town has for it (js/towns.js), behind the rampart if there is one.
  laid(plan, type) {
    const w = this.walls, ok = (tx, ty, size) => !(w && w.bars(tx, ty, size)) && this.g.canPlace(this.owner, type, tx, ty), age = this.g.players[this.owner].age;
    return (w && w.ring && plan.best(this.g, type, age, (x, y, s) => ok(x, y, s) && w.inside(x + s / 2, y + s / 2), plan.old ? 20 : undefined)) || plan.best(this.g, type, age, ok) || plan.best(this.g, type, age, ok, 24);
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
  // Where it would put a building of this kind now: [tx, ty], or null if there is no room.
  spot(type, town) {
    const plan = this.g.map.land.towns && Math.hypot(town.x - this.g.map.starts[this.owner].x, town.y - this.g.map.starts[this.owner].y) < 3 && type !== 'wonder' && type !== 'town' && type !== 'lookout' && this.g.map.land.towns[this.owner];
    return type === 'lookout' ? this.outlook(town) : (plan && this.laid(plan, type)) || (type === 'wonder' ? this.site(type, town.x, town.y, 7, 24) : this.site(type, town.x, town.y, type === 'farm' ? 3 : 5))
      || (OUTSIDE.has(type) && !this.g.mission ? this.site(type, town.x, town.y, 17, 30, false) : null); // a great kingdom needs twenty houses and more: the last ones stand before the town; and so do the market, without which no caravan goes out, and the yards when the town has no room left
  }
  build(type, town, vills) {
    const at = this.spot(type, town);
    if (!at) { this.full[type] = this.g.time; return; }
    // One worker alone takes the whole time. Only the wonder gets more hands (four): several builders on a small house cost more in walking than they save.
    const crew = [], want = this.g.mission ? 1 : BUILDINGS[type].time >= 600 ? Math.min(4, Math.max(1, Math.floor(vills.length / 4))) : 1;
    while (crew.length < want) { const v = this.builder(vills.filter((q) => !crew.includes(q)), at[0], at[1]); if (!v) break; crew.push(v); }
    if (crew.length) this.g.placeBuilding(this.owner, type, at[0], at[1], crew);
  }
  // Where a watchtower stands: at the edge of the town, the first towards the enemy, the second on the flank.
  outlook(town) {
    const g = this.g, s = town, o = g.map.starts[this.foe], second = g.active.some((e) => e.owner === this.owner && e.type === 'lookout' && !e.dead), at = watch(this); if (at) return at; // where a bridge leads to its town
    const a = Math.atan2(o.y - s.y, o.x - s.x) + (second ? (this.owner ? 1.7 : -1.7) : 0), far = this.yard ? 19 : 15;
    for (const r of [far, far - 3, far + 3, far - 6]) for (const turn of r < far - 3 ? [0] : [0, 0.45, -0.45]) { const at = this.site('lookout', s.x + Math.cos(a + turn) * r, s.y + Math.sin(a + turn) * r, 0, 3, false); if (at) return at; }
    return null;
  }
  buildStore(town, vills, res, there) {
    const g = this.g;
    const node = there || g.findNode(town.x, town.y, res, 30, null);
    if (!node || Math.hypot(node.x - town.x, node.y - town.y) < 7) { if (res === 'wood') this.buildStore(town, vills, 'iron'); else if (!g.mission) this.full.storehouse = g.time; return; } // nothing far enough away to need one: on with the next thing
    const at = this.site('storehouse', node.x, node.y, 2, 6) || this.site('storehouse', node.x, node.y, 3, 9, false);
    if (!at) { this.full.storehouse = g.time; return; }
    const v = this.builder(vills, at[0], at[1]);
    if (v) g.placeBuilding(this.owner, 'storehouse', at[0], at[1], [v]);
  }
}

// The computer's kingdoms of a match: one, or several that are led and saved together. first: what restore gets from a save.
export function rivalsOf(game) { return game.sides > 2 ? new Rivals(game) : new AI(game, 1); }
class Rivals {
  constructor(game) { this.g = game; this.all = game.players.slice(1).map((p) => new AI(game, p.id)); this.all.forEach((a, n) => { a.t += n * a.cfg.think / this.all.length; }); // they do not all think in the same moment
    // Several against one: on Easy and Medium each brings fewer men and they do not come in the same minute, so that together they are hardly more than one rival would be.
    // On Easy nothing ties their size to the player's (follow in js/rivals.js): so three of them would each become as large as one. Each stays smaller instead.
    const crowd = game.difficulty === 'easy' && game.rules ? [1, 1, 0.75, 0.55][Math.min(3, game.against[0].length)] : 1;
    if (crowd < 1) for (const a of this.all) if (game.foe(0, a.owner)) a.cfg = { ...a.cfg, people: Math.round(a.cfg.people * crowd), grow: a.cfg.grow && a.cfg.grow.map((v) => Math.round(v * crowd)), waveLate: Math.max(6, Math.round(a.cfg.waveLate * crowd)), rest: Math.round(a.cfg.rest / crowd) };
    if (game.difficulty !== 'hard') for (const a of this.all) {
      const mates = this.all.filter((o) => game.rival(o.owner) === game.rival(a.owner)), n = mates.length, k = mates.indexOf(a), f = 1 / Math.sqrt(n), c = a.cfg, few = (v) => Math.max(3, Math.round(v * f)); if (n < 2) continue;
      a.cfg = { ...c, mates: f /* each grows by its own clock only so far (steady) */, waveMax: few(c.waveMax), waveLate: few(c.waveLate), firstAttack: c.firstAttack + k * 90, rest: Math.round((c.rest || 60) / f), soft: c.soft && { ...c.soft, visits: c.soft.visits.filter((_, q) => q % n === k || c.soft.visits.length <= n).map(([t, p, q]) => [t + k * 45, few(p), few(q)]) } }; a.wave = Math.min(a.wave, a.cfg.waveMax);
    }
  }
  update(dt) { for (const a of this.all) if (!this.g.fallen[a.owner]) a.update(dt); }
  save() { return this.all.map((a) => a.save()); }
  restore(list) { this.all.forEach((a, n) => { if (list[n]) a.restore(list[n]); }); }
}
