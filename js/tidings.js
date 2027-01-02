// What a player who looks elsewhere must be told: the goal of an open match, the fall of the rival's hall, villagers who stop, buildings and soldiers that are lost.
// Things that happen close together are gathered into one message; in the News every lost building has a line of its own.
import { towns, mayCome } from './again.js';
import { BUILDINGS, UNITS, PLAYERS, nameOf, proper } from './data.js';
import { NAMES as TREE_NAMES } from './grove.js';
import { flora } from './flora.js';
import { royalTent } from './sprites.js';

const cap = (s) => s[0].toUpperCase() + s.slice(1), an = (s) => (/^[AEIOaeiou]/.test(s) ? 'an ' : 'a ') + s;
// Spearman: Spearmen, Archer: Archers, Barracks: Barracks, Horseman of Malwa: Horsemen of Malwa.
export const many = (name) => name.replace(/^(.*?)(?= (?:of|with|from|for|in) |$)/, (w) => (/man$/.test(w) ? w.slice(0, -3) + 'men' : /s$/.test(w) ? w : w + 's'));
export const some = (n, name) => (n === 1 ? (name === 'Royal Hall' ? 'the ' + name : an(name)) : `${n} ${many(name)}`);
const row = (l) => (l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l[l.length - 1] : l[0]);
const sums = (names) => { const n = new Map(); for (const k of names) n.set(k, (n.get(k) || 0) + 1); return [...n].map(([k, v]) => some(v, k)); };

// Which side of the hall a place is on, by the real north of the land (map.north: degrees clockwise from the top of the screen).
export function whereabouts(g, x, y) {
  const hall = g.active.find((e) => e.kind === 'building' && e.type === 'town' && e.owner === 0 && !e.dead); if (!hall) return '';
  const dx = x - hall.x, dy = y - hall.y, name = nameOf('town', g.players[0].age); if (Math.hypot(dx, dy) < 7) return `beside the ${name}`;
  return `${wind(g, dx, dy)} of the ${name}`;
}
const wind = (g, dx, dy) => { const turn = Math.atan2(dx + dy, dx - dy) * 180 / Math.PI + 90 - (Number.isFinite(g.map.north) ? g.map.north : 0); return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][((Math.round(turn / 45) % 8) + 8) % 8]; }; // clockwise from north
// The side alone, 'north-west'; '' where there is no hall to count from.
export const sideOf = (g, x, y) => { const w = whereabouts(g, x, y); return / of the /.test(w) ? w.split(' of the ')[0] : ''; };
// Where the kingdoms lie that must still be beaten, as long as none of their buildings has been seen: the side only, the place must be found. A newcomer marched about for five minutes and more before he found the other town.
const lies = (g) => { const by = foes(g).filter((o) => g.map.starts[o] && !g.active.some((e) => e.kind === 'building' && e.type === 'town' && e.owner === o && e.seen && !g.again && !e.dead)).map((o) => [PLAYERS[o].name, sideOf(g, g.map.starts[o].x, g.map.starts[o].y)]).filter(([, w]) => w); return by.length ? `${row(by.map(([name, w], n) => `${name} ${n ? '' : 'lies '}${w}`))}${by.length > 1 ? '' : ` of the ${nameOf('town', g.players[0].age)}`}.${Math.abs(g.map.north || 0) > 12 ? ' The compass beside the small map shows north.' : ''}` : ''; };
// The buildings that keep a side alive: the rule of Game.checkVictory.
export const strong = (g, side) => g.active.filter((e) => e.kind === 'building' && e.owner === side && !e.dead && e.type !== 'farm' && !e.def.passive && !e.def.lowly);

const foes = (g) => (g.fallen ? g.against[0].filter((o) => !g.fallen[o]) : [1]), called = (list) => row(list.map((o) => PLAYERS[o].name)); // the kingdoms still to be beaten: one, or up to three in Single Player
const pals = (g) => { const l = (g.players || []).slice(1).map((p) => p.id).filter((o) => g.foe && !g.foe(0, o)); return l.length ? `${called(l)} ${l.length > 1 ? 'stand' : 'stands'} with you.` : ''; };

const stalls = (g) => !BUILDINGS.market.unseen && (BUILDINGS.market.age || 1) <= g.players[0].age; // may he build a Market already?

// What a new building is for, said when the first of its kind is ready: nobody has to find out by himself.
const USE = { vidya: 'Click it and choose what the scholars study.', market: 'Click it to sell what you have too much of and buy what you need.', barracks: 'Click it to train soldiers.', range: 'Click it to train archers.', stable: 'Click it to train riders.', elephantpen: 'Click it to train elephants.', siegeyard: 'Click it to build engines that break walls and buildings.', smithy: 'Click it to forge better weapons and armour.' };

export class Tidings {
  constructor(app) { this.app = app; }
  begin(g) { this.of = g; this.passed = 0; this.idle = null; this.gone = null; this.dead = null; this.hall = null; this.shift = null; this.idleT = this.goneT = this.wallT = this.deadT = -99; this.fell = []; this.lookT = 0; this.most = 0; this.few = false; this.warned = this.blind = this.behind = false; this.beats = this.soon = 0; this.ready = new Set(); this.bellT = this.calm = this.siteT = this.mendT = 0; this.siteAt = this.ownHall = null; this.dryT = 360; this.heapT = 420; }

  // The goal of an open match, where a battle shows its goals.
  goal(g) {
    const all = foes(g), foe = called(all), friends = pals(g), left = all.flatMap((o) => strong(g, o)), few = g.stats[0].razed > 0 && (left.length <= 5 || (left.every((e) => e.told) && !left.some((e) => e.type === 'town')));
    if (g.kept) return { title: 'Your land', lines: ['You have won. Build for as long as you like.'] };
    if (!all.length) return { title: 'The goal', lines: ['No kingdom is left that stands against you.'] }; // the moment between the last fall and the page of the victory
    return { title: 'The goal', lines: [proper(`Destroy all buildings of ${foe}, or leave nobody to fight for ${all.length > 1 ? 'them' : 'it'}.`), few ? `${left.length} ${left.length === 1 ? 'is' : 'are'} left.` : 'Fields, walls and watchtowers do not count.', ...(g.again ? [towns(g) ? `New towns that can still come: ${towns(g)}, none after minute 48.` : 'This is their last town.'] : []), ...(friends ? [proper(friends)] : []), ...((where) => (where ? [proper(where)] : []))(lies(g))] };
  }
  // The first words of an open match: the goal, and then the first step.
  first(g, touch) {
    const foe = called(foes(g)), friends = pals(g);
    return proper(`${g.map.land.open || g.sides > 2 ? '' : `${foe} lies across the river. `}${friends && friends + ' '}Destroy all buildings of ${foe} to win. First ${touch ? 'tap a villager, then tap' : 'click a villager, then right-click'} a fruit grove or a tree. Build houses, then a Barracks.`);
  }
  // The name of what lies under a mouse that has rested for a moment; nothing over the land itself, over what is chosen, or while something is being placed or drawn.
  rest(app) {
    const v = app.view, inp = app.input, now = performance.now(), at = inp.hoverX + ',' + inp.hoverY + ',' + Math.round(app.renderer.cam.x) + ',' + Math.round(app.renderer.cam.y);
    if (at !== this.restAt) { this.restAt = at; this.restT = now; v.name = null; return; }
    if (now - this.restT < 450) return; if (!v.placing && !(now - this.askT < 250)) { this.askT = now; v.hover = inp.entityAt(inp.hoverX, inp.hoverY); } // the view may have moved below it, or he may have walked away
    const e = v.hover; if (!e && !v.placing && !v.box && !inp.pointers.size && app.renderer.canvas.matches(':hover') && inp.hut(inp.hoverX, inp.hoverY)) { v.name = 'A village house: nobody’s enemy'; v.nameX = inp.hoverX; v.nameY = inp.hoverY; return; }
    if (!e || e.dead || v.placing || v.box || inp.pointers.size || !app.renderer.canvas.matches(':hover') || v.selected.has(e.id) || !app.game.shown(e)) { v.name = null; return; }
    v.name = (e.kind === 'building' ? (royalTent(e) ? 'Royal Tent' : nameOf(e.type, e.style)) : e.kind === 'node' && e.type === 'tree' && TREE_NAMES[app.sprites.treeKind(e)]) || e.def.name; if (e.kind === 'node' && e.type === 'tree') v.name += ': wood'; v.nameX = inp.hoverX; v.nameY = inp.hoverY;
  }
  // Who is attacked.
  attacked(g, ev) {
    const t = g.byId.get(ev.id); if (!t) return ev.building ? 'Your buildings are under attack' : 'Your people are under attack';
    if (t.kind === 'building') return `Your ${nameOf(t.type, t.style || g.players[0].age)} is under attack`;
    if (t.def.hero) return `${t.def.name} is under attack`;
    let same = 0, all = 0; g.forUnitsNear(t.x, t.y, 6, (u) => { if (u.owner === 0 && !u.dead && Math.hypot(u.x - t.x, u.y - t.y) < 6 && (u.type === 'villager') === (t.type === 'villager')) { all++; if (u.type === t.type) same++; } });
    return all > 3 ? `Your ${same === all ? many(t.def.name) : 'soldiers'} are under attack` : `Your ${t.def.name} is under attack`;
  }

  event(g, ev) {
    if (this.of !== g) this.begin(g);
    const t = g.time;
    if (ev.type === 'idles' && ev.why === 'other') (this.shift ||= { t, all: new Map() }).all.set(ev.id, ev);
    else if (ev.type === 'built' && ev.owner === 0 && !(g.mission && g.mission.lesson) && USE[ev.what] && !this.ready.has(ev.what)) { const n = g.active.filter((e) => e.type === ev.what && e.owner === 0 && e.built && !e.dead).length; this.ready.add(ev.what); if (n < 2) this.say(g, `The ${nameOf(ev.what, g.players[0].age)} is ready. ${USE[ev.what]}`, '', [ev.x, ev.y], true, 5000); }
    else if (ev.type === 'idles') (this.idle ||= { t, all: new Map() }).all.set(ev.id, ev);
    else if (ev.type === 'collapse' && ev.what && !ev.sent) {
      if (ev.owner > 0 && ev.what === 'town' && ev.built && !g.mission && g.foe(0, ev.owner)) /* a hall that is only being built again is no new victory */ this.hall = { t, x: ev.x, y: ev.y, of: ev.owner };
      if (ev.owner !== 0 || (g.mission && ev.by !== 1)) return;
      const d = BUILDINGS[ev.what]; if (d.line) { if (t - this.wallT > 40) { this.wallT = t; this.say(g, 'The enemy has broken a hole in the wall', 'bad', [ev.x, ev.y], true); } return; }
      if (ev.what === 'town') { this.ownHall = { t, x: ev.x, y: ev.y, name: nameOf('town', ev.age) }; if (!g.mission) return; }
      (this.gone ||= { t, all: [] }).all.push({ name: (ev.built ? '' : 'unfinished ') + nameOf(ev.what, ev.age), x: ev.x, y: ev.y });
    } else if (ev.type === 'death' && ev.owner === 0 && ev.what && !ev.sent && !ev.given) { const d = this.dead ||= { t, all: [] }; d.all.push(UNITS[ev.what].name); if (['gun', 'boat'].includes(UNITS[ev.what].cls)) d.arms = 1; d.last = t; d.at = [ev.x, ev.y]; if (UNITS[ev.what].cls !== 'villager' && !UNITS[ev.what].unarmed) this.fell.push({ t, x: ev.x, y: ev.y }); }
  }
  // A battle speaks for itself: what one of its messages has just told is not told again.
  told(g, name) { const w = name.split(' ').pop().toLowerCase(); return !!g.mission && this.app.ui.news.some((m) => !m.ours && Math.abs(m.t - g.time) < 5 && !/under attack/.test(m.text) && m.text.toLowerCase().includes(w)); }
  say(g, text, kind, at, keep, stay = 7000) { const ui = this.app.ui; text = proper(text); if (/[.!?] /.test(text) && !/[.!?:)”"]$/.test(text)) text += '.'; /* whoever says two sentences ends the second one too */ if (keep) ui.keep(text, kind, at, true); ui.toast(text, kind, stay, at, true); }

  hear(g, list) { try { for (const ev of list) this.event(g, ev); this.tick(g); } catch (e) { if (!this.fault) console.error('tidings', this.fault = e); } }
  // After the bell: nobody is near any more, and the villagers still sit inside. Said once for each bell.
  quiet(g) {
    const t = g.time; if (t < (this.bellT || 0)) return; this.bellT = t + 2; if (!g.rung(0)) { this.calm = 0; return; } if (this.calm === -1) return;
    const full = g.active.filter((e) => e.owner === 0 && e.kind === 'building' && e.guests && e.guests.some((u) => u.bell)); if (!full.length) return;
    if (g.active.some((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.def.unarmed && e.owner > 0 && g.foe(0, e.owner) && g.visibleAt(e.x, e.y) && full.some((b) => Math.hypot(b.x - e.x, b.y - e.y) < 24))) { this.calm = 0; return; }
    this.calm ||= t; if (t - this.calm > 12) { this.calm = -1; const h = g.active.find((e) => e.owner === 0 && e.type === 'town' && !e.dead) || full[0]; this.say(g, 'The enemy is gone, and the villagers are still inside. Choose the Royal Hall and press “Come out”: they go back to work.', '', [h.x, h.y], true, 9000); }
  }
  // A house that is only begun and stands alone: whoever gets three building orders one after the other goes to the last. Said once for each house, after 45 seconds, and only when no enemy is near (docs/writing/PLAY-V94.md).
  sites(g) {
    const t = g.time; if (t < (this.siteT ?? 0) || (g.mission && g.mission.lesson)) return; this.siteT = t + 2; const at = this.siteAt ||= new Map(), busy = new Set(), folk = g.active.filter((e) => e.owner === 0 && e.type === 'villager' && !e.dead && !e.fled);
    for (const u of folk) for (let o = u.order, n = 0; o && n < 12; o = o.then, n++) if (o.t === 'build') busy.add(o.id);
    for (const b of g.active) {
      if (b.kind !== 'building' || b.owner !== 0 || b.built || b.dead || b.fled || b.def.line) continue; const was = at.get(b.id);
      if (busy.has(b.id) || was === undefined) { if (was !== Infinity) at.set(b.id, t); continue; }
      if (t - was < 45 || was === Infinity || !folk.length || g.active.some((e) => e.kind === 'unit' && e.owner > 0 && !e.dead && !e.fled && g.foe(0, e.owner) && Math.hypot(e.x - b.x, e.y - b.y) < 18)) continue;
      at.set(b.id, Infinity); this.siteT = t + 30; this.say(g, `The ${nameOf(b.type, g.players[0].age)} is only begun, and nobody is building it. Send a villager to it.`, '', [b.x, b.y], true, 9000); return;
    }
  }
  // An army that is beaten far from the eye, the own hall, and the last people: once a second, in open matches.
  army(g) {
    const t = g.time, V = g.mission && g.task && g.task.village; this.quiet(g); this.sites(g); if ((g.mission && !(V && V.t0 !== null)) || t < this.lookT) return; this.lookT = t + 1; // in a battle, once it has begun, only the last part: that an army is beaten
    if (!V && this.ownHall && t - this.ownHall.t > 1) {
      const h = this.ownHall; this.ownHall = null;
      if (g.active.some((e) => e.owner === 0 && e.type === 'town' && !e.dead)) /* the last one: js/game.js has said it, with the price of a new one */ this.say(g, `A ${h.name} is lost`, 'bad', [h.x, h.y], true);
    }
    // The own hall is half burnt and it is quiet again: nothing in the game says that villagers mend it. At most once in five minutes, and not while somebody is at it.
    if (t > (this.mendT ?? 0) && !(g.mission && g.mission.lesson)) {
      const h = g.active.find((e) => e.owner === 0 && e.type === 'town' && e.built && !e.dead && !e.fled && e.hp < e.maxHp * 0.6), near = (e) => Math.hypot(e.x - h.x, e.y - h.y) < 18;
      if (h && t - (h.lastHit ?? -99) > 12 && !g.active.some((e) => e.kind === 'unit' && !e.dead && !e.fled && (e.owner > 0 && g.foe(0, e.owner) && near(e) || e.owner === 0 && e.order && e.order.t === 'build' && e.order.id === h.id)) && g.active.some((e) => e.owner === 0 && e.type === 'villager' && !e.dead)) {
        this.mendT = t + 300; this.say(g, `The ${nameOf('town', g.players[0].age)} is badly damaged. Villagers can mend it: choose some and send them to it.`, '', [h.x, h.y], true, 9000);
      }
    }
    // Three places are left, those in training counted: said once, and again only when houses have made more room since. A house takes its time, and "No room" comes too late for it.
    const p = g.players[0], own = g.active.filter((e) => e.owner === 0 && e.kind === 'building' && !e.dead && !e.fled), room = p.popCap - p.pop - own.reduce((n, b) => n + b.queue.reduce((m, q) => m + (UNITS[q.type] ? UNITS[q.type].pop || 1 : 0), 0), 0);
    if (!V && room <= 3 && p.popCap > p.pop && p.popCap > this.soon && p.popCap < g.popMostOf(0)) { this.soon = p.popCap; if (!own.some((b) => !b.built && b.def.pop)) this.say(g, 'Soon no room for more people. Build a house.', '', null, false); }
    let all = 0, last = null; const soldiers = [];
    for (const e of g.active) { if (e.owner !== 0 || e.dead) continue; if (e.guests) all += e.guests.filter((u) => u.housed === true).length; if (e.kind !== 'unit') continue; all++; last = e; if (e.def.cls !== 'villager' && !e.def.unarmed) soldiers.push(e); }
    // The villages of the wide country look like a small town. Who marches out for the first time takes them for the enemy, and his men stand there and do nothing. Said once, before the first house of the enemy has been seen.
    if (!g.mission && !this.passed) { if (g.active.some((e) => e.kind === 'building' && e.owner > 0 && g.foe(0, e.owner) && e.seen)) this.passed = 1; else { const at = flora(g.map).marks.find((m) => m.name === 'hut' && soldiers.filter((u) => Math.hypot(u.x - m.x, u.y - m.y) < 9).length > 2); if (at) { this.passed = 1; this.say(g, `This village belongs to no kingdom. March on. ${lies(g)}`, '', [at.x, at.y], true, 9000); } } }
    this.most = Math.max(this.most, all); if (all > 6) this.few = false;
    if (!V && this.most > 7 && all < 4 && all && !this.few) { this.few = true; this.say(g, all > 1 ? `Only ${all} of your people are left` : 'Only one of your people is left', 'bad', last && [last.x, last.y], true, 9000); }
    // A new age that stands in the queue behind villagers for whom there is no room would wait for ever. Said once each time.
    const stuck = own.find((b) => { const n = b.queue.findIndex((q) => q.type.startsWith('age')), u = n > 0 && UNITS[b.queue[0].type]; return u && p.pop + (u.pop || 1) > p.popCap; });
    if (!V && stuck && !this.behind) { const n = stuck.queue.findIndex((q) => q.type.startsWith('age')); this.say(g, `The new age waits behind ${n > 1 ? `${['two', 'three', 'four'][n - 2] || n} villagers` : 'a villager'}, and there is no room for ${n > 1 ? 'them' : 'one more'}. ${p.popCap < g.popMostOf(0) ? `Build a house, or take ${n > 1 ? 'them' : 'the villager'} out of the queue` : `Take ${n > 1 ? 'them' : 'the villager'} out of the queue`}: choose the ${nameOf('town', p.age)} and click ${n > 1 ? 'their pictures' : 'the picture'}.`, '', [stuck.x, stuck.y], true, 9000); }
    this.behind = !!stuck;
    // Gold and stone do not come by themselves, and a newcomer who only cuts wood stays in the first age for ever. Said from the sixth minute on when hardly any is left and nobody digs, twice at most.
    if (!V && t >= this.dryT && this.dryT < 1200) {
      const hall = own.find((b) => b.type === 'town' && b.built), dry = hall && all > 8 ? ['iron', 'stone'].filter((r) => p.res[r] < 60 && !g.ents.some((u) => u.owner === 0 && !u.dead && u.type === 'villager' && ((u.order && (u.order.res === r || (u.order.then && u.order.then.res === r))) || (u.carry && u.carry.res === r)))) : [], k = dry[0];
      if (k) {
        const NAME = { iron: 'gold', stone: 'stone' }, rocks = dry.map((r) => [NAME[r], g.ents.filter((e) => e.kind === 'node' && e.res === r && !e.dead && Math.hypot(e.x - hall.x, e.y - hall.y) < 30).sort((a, b) => Math.hypot(a.x - hall.x, a.y - hall.y) - Math.hypot(b.x - hall.x, b.y - hall.y))[0]]), there = rocks.filter(([, e]) => e), both = dry.length > 1;
        if (there.length || !g.hasMarket(0)) {
          this.dryT += 480; const at = there[0] && there[0][1], seen = p.explored, dark = at && seen && !seen[Math.floor(at.y) * g.map.size + Math.floor(at.x)]; // rocks that he has not found: the eye would show him black ground
          this.say(g, `Nobody gathers ${both ? 'gold or stone' : NAME[k]}, and ${p.age < g.lastAge ? 'the next age' : 'your town'} needs ${both ? 'both' : 'it'}. ${there.length ? (dark ? `There is ${there[0][0]} ${whereabouts(g, at.x, at.y)}, where nobody of yours has been yet. Send three villagers there to look for the rocks.` : `Send ${row(there.map(([name, e], n) => `${n ? 'two' : 'three villagers'} to the ${name} rocks ${whereabouts(g, e.x, e.y)}`))}.`) : p.age < BUILDINGS.market.age && !g.mission ? 'Send a Scout out to find some.' : (stalls(g) ? `A Market sells ${both ? 'them' : NAME[k]}: build one.` : 'Send somebody to look for more.')}`, '', at ? [at.x, at.y] : null, true, 9000);
        }
      }
    }
    // Much of one good and hardly any of another: a newcomer lets it lie, for nothing tells him that it can be changed. Twice at most.
    if (!(V && V.free) && (!g.mission || !g.mission.nobuild) && t >= this.heapT && this.heapT < 1400) {
      const kinds = ['food', 'wood', 'stone', 'iron'], much = kinds.reduce((a, r) => (p.res[r] > p.res[a] ? r : a)), few = kinds.reduce((a, r) => (p.res[r] < p.res[a] ? r : a)), name = (r) => (r === 'iron' ? 'gold' : r), hall = own.some((b) => b.type === 'town' && b.built);
      if (p.res[few] < 250 && p.res[much] > (p.res[few] < 40 && g.mission ? 700 : 1200) && hall) { this.heapT = t + 480; const m = own.find((b) => b.def.trades && b.built); if (m || !own.some((b) => b.def.trades)) this.say(g, `There is much ${name(much)} in store, but little ${name(few)}. ${m ? 'The Market changes one for the other.' : few === 'food' && !own.some((b) => b.type === 'farm') && !g.ents.some((e) => e.kind === 'node' && e.res === 'food' && !e.dead && Math.hypot(e.x - own[0].x, e.y - own[0].y) < 25) ? `Let two villagers build ${nameOf('farm', p.age)}: that is food which does not end.` : stalls(g) ? 'Build a Market: it changes one for the other.' : `Send some villagers from ${name(much)} to ${name(few)}.`}`, '', m ? [m.x, m.y] : null, true, 9000); }
    }
    // Whoever is sent at a building with the right button strikes that and nobody else until it falls, even when he is struck himself. Said once, when four are being hurt like this.
    if (!this.blind) { let n = 0, at = null; for (const u of soldiers) { const o = u.order, b = o && o.t === 'attack' && !o.auto && !o.resume && g.byId.get(o.id); if (b && b.kind === 'building' && u.lastHit && t - u.lastHit < 2) { n++; at = u; } } if (n > 3) { this.blind = true; this.say(g, 'Your soldiers strike the building and do not fight back. Press Attack (Q) and click the ground beside it: then they fight whoever comes.', 'bad', [at.x, at.y], true, 9000); } }
    this.fell = this.fell.filter((q) => t - q.t < 90); const n = this.fell.length; if (n < 6) return;
    const q = this.fell[n - 1], near = (o) => Math.hypot(o.x - q.x, o.y - q.y) < 22, fell = this.fell.filter(near), left = soldiers.filter(near).length, was = fell.length + left;
    if (fell.length < 6 || left > was / 4 || soldiers.filter((o) => Math.hypot(o.x - q.x, o.y - q.y) < 42).length > was / 3 || (left && t - q.t < 4)) return; // only when the fight is over
    this.fell = []; this.dead = null; this.deadT = t; const foe = g.active.find((e) => e.kind === 'building' && e.owner > 0 && g.foe(0, e.owner) && !e.dead && e.seen && Math.hypot(e.x - q.x, e.y - q.y) < 24), home = whereabouts(g, q.x, q.y);
    this.say(g, `Your army${foe ? (foe.type === 'camp' || g.mission ? ' at the camp of the enemy' : ` before ${PLAYERS[foe.owner].name}`) : home ? ' ' + home : ''} is beaten, ${left ? `${left} of ${was} ${left > 1 ? 'are' : 'is'} left` : `nobody of ${was} is left`}${foe ? (!soldiers.some((e) => e.def.cls === 'elephant') && !(g.mission && g.mission.raises && !g.mission.raises.elephantpen) ? (g.mission || g.players[0].age >= BUILDINGS.elephantpen.age ? '. Gather a larger army, and take elephants along: they break buildings' : g.players[0].age >= BUILDINGS.siegeyard.age ? '. Gather a larger army, and take engines from a Siege Yard along: they break buildings' : '. Gather a larger army before the next march') : '. Gather a larger army before the next march') : ''}`, 'bad', [q.x, q.y], true, 9000);
    if (foe) this.beats++;
  }
  tick(g) {
    if (this.of !== g) this.begin(g);
    if (g.over) return; const t = g.time;
    if (this.gone && t - this.gone.t > 1.5 && t - this.goneT > 8) { // a town that burns: not a new line for each roof
      this.goneT = t;
      const all = this.gone.all.filter((q) => !this.told(g, q.name)); this.gone = null;
      if (all.length) {
        for (const q of all) { const at = whereabouts(g, q.x, q.y); this.app.ui.keep(`${cap(some(1, q.name))} is destroyed${at ? ', ' + at : ''}`, 'bad', [q.x, q.y], true); }
        const p = g.players[0], last = all[all.length - 1], at = all.length === 1 && whereabouts(g, last.x, last.y), room = !g.mission && p.popCap < p.pop;
        this.say(g, `${cap(row(sums(all.map((q) => q.name))))} ${all.length > 1 ? 'are' : 'is'} destroyed${at ? ', ' + at : ''}${room ? `. ${p.popCap ? `There is room for ${p.popCap} people only` : "There is no room for new people"}: build houses` : ''}`, 'bad', [last.x, last.y]);
      }
    }
    if (this.hall && t - this.hall.t > 1.5) {
      const h = this.hall, left = strong(g, h.of), foe = PLAYERS[h.of].name; this.hall = null;
      if (left.length && !left.some((e) => e.type === 'town')) { // now is the time: whoever waits finds the town built up again
        const dx = left.reduce((n, e) => n + e.x - h.x, 0) / left.length, dy = left.reduce((n, e) => n + e.y - h.y, 0) / left.length, near = left.reduce((a, e) => (Math.hypot(e.x - h.x - dx, e.y - h.y - dy) < Math.hypot(a.x - h.x - dx, a.y - h.y - dy) ? e : a));
        const where = Math.hypot(dx, dy) < 4 ? 'around the hall' : `${left.length > 2 ? 'mostly ' : ''}${wind(g, dx, dy)} of the hall`, one = left.length === 1, back = g.active.some((e) => e.owner === h.of && e.type === 'villager' && !e.dead);
        this.say(g, `The ${nameOf('town', g.players[h.of].age)} of ${foe} is destroyed. Strike now${back ? ', before its villagers build it again' : ''}: ${one ? 'one more building stands' : 'its other buildings stand'} ${where}. When ${one ? 'it falls' : 'they fall'} too, ${foes(g).length > 1 ? `${foe} is beaten` : mayCome(g) ? 'this town is beaten, but a prince of theirs may found another' : 'the match is won'}.`, '', [near.x, near.y], true, 9000);
      }
    }
    if (!g.mission && g.difficulty === 'standard' && !this.warned && t >= 420) { // the first visit on Medium comes after nine minutes (js/ai.js, soft)
      this.warned = true; const has = (k) => g.active.some((e) => e.owner === 0 && e.type === k && !e.dead);
      if (t < 440) this.say(g, `${called(foes(g))} ${foes(g).length > 1 ? 'are' : 'is'} training soldiers. ${has('barracks') ? `Train soldiers too${has('lookout') ? '' : ', and build a Watchtower'}.` : 'Build a Barracks and train soldiers too.'}`, '', null, true, 9000);
    }
    if (this.shift && t - this.shift.t > 5) { // what they gathered is used up, and they have gone to other work by themselves (js/game.js, nearWork): it stands in the News, nobody is called
      const all = [...this.shift.all.values()], n = all.length, e = all[n - 1], res = (k) => (k === 'iron' ? 'gold' : k); this.shift = null;
      if (e.res === 'food') this.say(g, `No more food is near, and ${n > 1 ? `${n} villagers have` : 'a villager has'} gone to other work. Build Rice Fields in time, 60 wood each: one villager works on each.`, '', [e.x, e.y], true, 9000); else this.app.ui.keep(`No more ${res(e.res)} is near, and much is in store. ${n > 1 ? `${n} villagers have` : 'A villager has'} gone to other work: ${row([...new Set(all.map((q) => res(q.to)))])}.`, '', [e.x, e.y], true);
    }
    if (this.idle && t - this.idle.t > 3 && t - this.idleT > 20) {
      const free = (e) => { const u = g.byId.get(e.id); return u && !u.dead && !u.housed && (!u.order || (u.order.t === 'return' && !u.order.then)); }, all = [...this.idle.all.values()].filter(free); this.idle = null;
      if (all.length) {
        this.idleT = t; const n = all.length, last = all[all.length - 1], who = n > 1 ? `${n} villagers` : 'A villager', wait = n > 1 ? 'wait' : 'waits', u = g.byId.get(last.id), why = all.every((e) => e.why === last.why) ? last.why : '';
        const farm = last.res === 'food' && !(g.mission && (g.mission.nobuild || (g.mission.builds && !g.mission.builds.includes('farm'))));
        const text = why === 'spent' ? `${{ wood: 'The trees here are cut down', food: 'The food here is used up', stone: 'The stone here is broken out', iron: 'The gold here is dug out' }[last.res] || 'Nothing is left to gather here'}, and nothing more of the kind is close by. ${who} ${wait}: the Idle button finds them.${farm ? ' Build Rice Fields for more food.' : ''}${last.res === 'iron' && !g.mission && !BUILDINGS.market.unseen ? (g.hasMarket(0) ? ' The Market sells gold.' : stalls(g) ? ' A Market sells gold: build one.' : '') : ''}`
          : why === 'done' ? `The building is finished. ${who} ${wait} for new work: the Idle button finds them.`
          : why === 'way' || why === 'build' ? `${who} ${n > 1 ? 'find' : 'finds'} no way to the work and ${wait}: the Idle button finds them.` : `${who} have stopped work and wait: the Idle button finds them.`;
        this.say(g, n > 1 ? text : text.replace('finds them', 'leads there'), '', [u.x, u.y], true, 8000);
      }
    }
    this.army(g);
    const d = this.dead; if (d && (t - d.last > 5 || t - d.t > 25) && t - this.deadT > (g.mission ? 60 : 30)) {
      this.dead = null; this.deadT = t; const text = `${d.arms ? 'Lost' : 'Fallen'}: ${row(sums(d.all).map((s) => s.replace(/^an? /, '1 ')))}`;
      this.app.ui.keep(text, '', d.at, true); if (!g.mission) this.app.ui.toast(text, '', 4500, d.at, true); // in a battle only the News: its own messages go first
    }
  }
}
