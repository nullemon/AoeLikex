// Shivaji Maharaj, The Far Roads: Ponda, April to May 1675. Two clocks and one heap of wood. Facts and sources: docs/campaigns.md, section 15; the ground: docs/places/ponda.md.
// Axemen cut wood in the forest. It goes into ladders, or across the mountain road on which Bahlol Khan is coming. Miners make the way to the wall. Whoever gives up is spared.
import { O, put, raise, clear, mend, mine, clock, say, soldiers, hero, leave, alive, fort, inside } from './kit.js';
import { far, know, ping, go, near, calm } from './pratap_land.js';
import { begin, tiles, tough, homes } from './shivaji_land.js';
import country from '../lands/ponda.js';

const M = country.marks, CAMP = tiles(M.Camp), GHAT = tiles(M.Ghat), WOOD = tiles(M.Wood), ROAD = country.road('ghat'), GROVE = 10;
const X0 = 19, X1 = 37, Y0 = 72, Y1 = 90, YARD = tiles([28, 81]), GATE = tiles([X1 + 3, Y0 + 4]);
const SITES = [{ name: 'east', foot: tiles([X1 + 6.5, 86]), w: 'e', top: tiles([X1 - 2.5, 86]) }, { name: 'north', foot: tiles([26, Y0 - 7.5]), w: 'n', top: tiles([26, Y0 + 3.5]) }]; // where the wall can be climbed
const FORCE = { easy: 0.52, standard: 0.62, hard: 0.78 }, lot = (g, n) => Math.max(1, Math.round(n * FORCE[g.difficulty]));
const CUT = { easy: 0.055, standard: 0.048, hard: 0.04 }, LADDER = 30, MOST = 8, LEAST = 4, BANK = 25, FILL = 40, BLOCK = 30; // wood a second for each axeman; what everything costs
const COMES = { easy: 310, standard: 246, hard: 268 }, HEW = { easy: 180, standard: 185, hard: 140 }; // when Bahlol Khan stands in the mountains; seconds he needs for the trees across the road at one place
const RAIDS = [235, 330, 425, 1e9];
// A row of four pieces along the wall at one of the two places: the ditch right under it, the bank of earth outside the ditch. Behind the northern wall both lie a little farther out, or the wall would hide them
const row = (k, what) => [0, 1, 2, 3].map((n) => { const end = n === 0 ? '_a' : n === 3 ? '_b' : n === 2 && what.startsWith('bank') ? '_c' : '', bank = what.startsWith('bank'); return k ? [what + end, O + 22 + 2 * n, O + Y0 - (bank ? 6 : 3)] : [what + end, O + X1 + (bank ? 3 : 1), O + 82 + 2 * n]; });
const lay = (g, k, what, kind) => { // in place of what lay there of the same kind; whoever stands in the way steps back
  for (const e of g.ents) if (e.piece === kind + k && !e.dead) { g.stand(e, false); e.dead = true; }
  for (const [type, x, y] of row(k, what)) { const e = g.addBuilding(type, 0, x, y, true); calm(e); e.seen = true; e.piece = kind + k; }
  for (const u of g.active) if (u.kind === 'unit' && !u.dead && !g.map.passable(Math.floor(u.x), Math.floor(u.y))) { const q = g.map.nearestPassable(Math.floor(u.x + (k ? 0 : 2)), Math.floor(u.y - (k ? 2 : 0))); if (q) { u.x = q[0] + 0.5; u.y = q[1] + 0.5; u.path = null; } }
};
const rungs = (g, S) => S.forEach((s, k) => { // as many ladders at the wall as T.S says; one that was thrown down lies there
  const have = g.ents.filter((e) => e.piece === 'ladder' + k && !e.dead); while (have.length > s.up) { const e = have.pop(); g.stand(e, false); e.dead = true; const f = g.addBuilding(`ladder_${SITES[k].w}_fall`, 0, e.tx, e.ty, true); calm(f); f.seen = true; f.piece = 'fallen' + k; }
  for (let n = 0; have.length < s.up && n < 8; n++) { const x = O + (k ? 22 + n : X1 + 1), y = O + (k ? Y0 - 1 : 82 + n); if (have.some((e) => e.tx === x && e.ty === y)) continue; for (const e of g.ents) if (e.piece === 'fallen' + k && !e.dead && e.tx === x && e.ty === y) e.dead = true; const e = g.addBuilding(`ladder_${SITES[k].w}`, 0, x, y, true); calm(e); e.seen = true; e.piece = 'ladder' + k; have.push(e); }
});
const R = 5.5, ARRIVED = 10, WORK = [42, 34, 46]; // how near one works; how near the camp the other army has won; seconds for eight miners: mine, bank, ditch
const still = (u) => { u.scanT = 3; if (!u.order || u.order.auto || u.order.t === 'wait') { u.path = null; u.order = { t: 'wait', left: 1.6 }; } };
const nearest = (u, list) => list.reduce((b, v) => (!b || far(u, v) < far(u, b) ? v : b), null);
// The three places on the mountain road where the hills come close together: a row of tiles from rock to rock
const SPOTS = [[83.6, 17.6], [81, 24.8], [77.7, 29.4]].map((p) => {
  let k = 1, b = 1e9; for (let n = 1; n < ROAD.length; n++) { const d = Math.hypot((ROAD[n][0] + ROAD[n - 1][0]) / 2 - p[0], (ROAD[n][1] + ROAD[n - 1][1]) / 2 - p[1]); if (d < b) { b = d; k = n; } }
  const [a, c] = [ROAD[k - 1], ROAD[k]], L = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, nx = -(c[1] - a[1]) / L, ny = (c[0] - a[0]) / L, seen = new Set();
  for (const d of [1, -1]) for (let q = 0; q < 14; q += 0.25) { const x = p[0] + nx * q * d, y = p[1] + ny * q * d; if (country.shut(x, y) && q > 1) break; const i = Math.floor(x), j = Math.floor(y); seen.add(`${i},${j}`); seen.add(`${Math.floor(x + 0.6)},${j}`); }
  return { ...tiles(p), row: [...seen].map((s) => s.split(',').map(Number)) };
});

const ladders = (T) => T.ladders + (T.queue || 0) + (T.making ? 1 : 0) + T.S.reduce((a, s) => a + s.up, 0); // ladders made or being made

export const ponda = {
  places: { CAMP, WOOD, SPOTS, SITES, GATE, YARD, GHAT, inYard: (u) => inside({ x0: O + X0, y0: O + Y0, x1: O + X1, y1: O + Y1 }, u) }, // for the practice players
  names: ['Marathas', 'Bijapur'], flags: ['maratha', 'bijapur'], nobuild: true, notrain: true, weather: 'fair',
  village: { most: 90, comes: 'The digging can begin', near: 'The miners have looked at the ground. It will not be long.', here: 'The miners are ready to dig.', keep: ['miner', 'axeman'], raises: { town: ['villager'], barracks: ['mavala'], range: ['archer'], stable: ['marathahorse'] } },
  land: country.with({ starts: [M.Camp, M.Fort], keep: (x, y) => (Math.hypot(x - M.Camp[0], y - M.Camp[1]) > 10 && Math.hypot(x - 28, y - 81) > 17) || (x > X0 - 10 && x < X1 + 10 && y > Y0 - 10 && y < Y1 + 10 && !(x > X0 + 1 && x < X1 - 1 && y > Y0 + 1 && y < Y1 - 1)) }), // wells, cattle, ricks and old trees only round the camp and inside the fort: nothing stands where ditch, bank and ladders will be, or in the gateway
  story: "<b>Chhatrapati Shivaji Maharaj</b> had been a crowned king since the summer before. Ponda guarded the inland side of Goa, and he had failed here before. Muhammad Khan held the fort for Bijapur with food for four months. The Maharaj had foot soldiers, miners and men with axes. Five hundred ladders were being made, and five hundred gold bracelets waited for the first men on the wall. Bahlol Khan wanted to come down through the mountains and help the fort. There were many trees along his road. Do not run out of wood.",
  hint: "Gather, build and train soldiers first. Use the wood wisely: trees across the road stop the army that comes to help the fort, and ladders bring the men over the wall.",
  truth: "<b>What happened at Ponda:</b> the fort fell after about a month, probably in early May 1675. Muhammad Khan fought well. He stopped the first four mines that were dug under his walls. The Maratha chronicle says that a later one opened the fort. The Portuguese in Goa promised to stay out of it, but secretly sent ten boats with food, which Chhatrapati Shivaji Maharaj caught. Bahlol Khan did not come through: the road was blocked with felled trees and guarded. The English at Karwar heard that he had also been given a large sum of gold. The end was cruel. Nearly everyone in the fort was killed. Muhammad Khan saved himself and four or five others by promising to hand over the other forts. In our battle men who give up may live. By the end of May the coast to the south was the Maharaj’s.",

  setup(g) {
    begin(g, { wood: 75, ladders: 0, B: SPOTS.map(() => ({ part: g.difficulty === 'standard' ? 0.35 : 0, /* on Medium some trunks lie there already: a slow hand can close the road once before Bahlol Khan comes */ left: 0 })), S: SITES.map((s, k) => ({ step: k ? 1 : 0, part: 0, up: 0, lost: 0 })), thrown: 0 }); know(g, (x, y) => country.open(x, y) / 2);
    clear(g, (e) => far(e, CAMP) < 9 || SPOTS.some((s) => far(e, s) < 6) || SITES.some((s) => far(e, s.foot) < 9) || far(e, GATE) < 6 || far(e, GHAT) < 7);
    fort(g, { x0: O + X0, y0: O + Y0, x1: O + X1, y1: O + Y1, owner: 1, gates: [['e', 2]] }); for (const e of g.active) if (e.kind === 'building') { calm(e); e.seen = true; } SITES.forEach((p, k) => lay(g, k, `ditch_${p.w}`, 'ditch'));
    homes(g, [['town', 21, 79], ['storehouse', 20, 85], ['house', 26, 87], ['house', 29, 87], ['cistern', 26, 81]], 1);
    for (const [x, y] of [[-4, 4], [1, 6], [5, 3], [6, -2], [-1, 1]]) calm(raise(g, 'camp', 0, Math.round(CAMP.x) + x, Math.round(CAMP.y) + y));
    put(g, 'shivajiraja', 0, CAMP.x - 3, CAMP.y - 3); put(g, 'mavala', 0, CAMP.x - 5, CAMP.y - 4, g.difficulty === 'hard' ? 48 : 52, 7); put(g, 'archer', 0, CAMP.x - 7, CAMP.y + 2, 10, 5); put(g, 'marathahorse', 0, CAMP.x + 3, CAMP.y - 7, 8, 4);
    put(g, 'axeman', 0, WOOD.x - 4, WOOD.y + 5, 14, 5); put(g, 'miner', 0, SITES[0].foot.x + 3, SITES[0].foot.y, 8, 3);
    const S = mine(g, 0, 'shivajiraja')[0]; S.maxHp = Math.round(S.maxHp * (g.difficulty === 'hard' ? 2 : 1.4)); S.hp = S.maxHp;
    put(g, 'muhammadkhan', 1, YARD.x, YARD.y); put(g, 'guardsman', 1, YARD.x + 2, YARD.y + 1, lot(g, 12), 4); put(g, 'swordsman', 1, YARD.x - 1, YARD.y + 3, lot(g, 13), 5); put(g, 'matchlockman', 1, YARD.x + 4, YARD.y + 2, lot(g, 10), 3); put(g, 'archer', 1, YARD.x + 1, YARD.y - 4, lot(g, 10), 5);
    mine(g, 1).forEach((u) => { u.holds = 1; }); g.task.n = soldiers(g, 1).length;
  },

  judge(g) {
    tough(g, 1.05); mend(g); const T = g.task, S = hero(g, 'shivajiraja', 'Chhatrapati Shivaji Maharaj'), us = soldiers(g, 0), foes = soldiers(g, 1), dt = g.time - (T.at ?? g.time); T.at = g.time; g.players[0].popCap = 90;
    const once = (key, text, bad) => { if (!(T.told ??= {})[key]) { T.told[key] = 1; say(g, text, bad); } };
    if (!S) { T.end = 'king'; g.over = 'defeat'; return; }
    const axes = us.filter((u) => u.type === 'axeman'), diggers = us.filter((u) => u.type === 'miner'), men = us.filter((u) => u.type !== 'axeman' && u.type !== 'miner' && u.def.cls !== 'cav'), resting = (u) => !u.order || u.order.t === 'wait';
    const out = foes.filter((v) => !v.holds); for (const u of us) { // men hit from the wall do not look for a way in to the marksman: there is none
      const under = !u.def.projectile && !this.places.inYard(u) && !out.some((w) => far(u, w) < 8); if (under && !u.firm) { u.firm = 1; u.kept = 1; } else if (!under && u.kept) { delete u.firm; delete u.kept; }
      if (u.def.projectile || this.places.inYard(u)) continue; if (u === S) { const v = u.order && u.order.t === 'attack' && g.byId.get(u.order.id); if (v && v.holds) { u.order = null; u.path = null; } continue; } // he stays by his men and strikes only whoever comes to him, by the rule for all leaders (js/game.js, tied)
      u.scanT = 3; const t = u.order && u.order.t === 'attack' && g.byId.get(u.order.id), v = nearest(u, out.filter((w) => far(u, w) < 8 && !w.fled)); if (v && (!u.order || u.order.t === 'wait' || t && t.holds)) g.cmdAttack([u], v); else if (t && t.holds) g.cmdStop([u]);
    }
    if (g.time > 4) once('start', 'The axes are at work in the forest, and the miners before the wall.'); if (g.time > 20) once('road', 'Three places on the mountain road can be closed with trees, for 30 wood each. Their rings show on the small map.'); if (g.time > 105) { const n = T.B.filter((b) => b.level).length; once('left', n ? `Bahlol Khan has left Miraj. ${n} of the three places on his road ${n > 1 ? 'are' : 'is'} closed.` : 'Bahlol Khan has left Miraj. Send the axes to the mountain road.', true); }

    // ---- who is lost at the work is followed by others from the camp: the way to the wall can always be finished
    for (const [type, who, least, n, wait, lost, come] of [['miner', diggers, T.S.some((s) => s.step > 2) ? 0 : 3, 6, 25, 'Hardly a miner is left. Others are coming from the camp.', 'New miners have come from the camp. Send them to the wall, and soldiers with them.'], ['axeman', axes, 4, 8, 30, 'Hardly an axeman is left. Others are coming from the camp.', 'New men with axes have come from the camp.']]) {
      const key = 'more_' + type; if (who.length >= least) { T[key] = 0; continue; } if (!T[key]) { T[key] = g.time + wait; say(g, lost, true); } else if (g.time > T[key]) { T[key] = 0; put(g, type, 0, CAMP.x + 2, CAMP.y - 3, n, 4); ping(g, CAMP); say(g, come); }
    }

    // ---- the axes: the forest gives wood, the road takes it
    T.cutters = axes.filter((u) => far(u, WOOD) < GROVE && resting(u)).length; T.wood += T.cutters * CUT[g.difficulty] * dt;
    SPOTS.forEach((p, k) => {
      const b = T.B[k], hands = axes.filter((u) => far(u, p) < 6 && resting(u)).length, level = b.level || 0; if (b.gone || level || !hands || foes.some((v) => !v.holds && far(v, p) < 4)) return;
      const want = Math.min(BLOCK * (1 - b.part), hands * 0.17 * dt, T.wood); if (want < 0.01) { once('nowood' + Math.floor(g.time / 60), 'There is no wood left for the road.', true); return; } T.wood -= want; b.part += want / BLOCK;
      if (b.part > 0.98) {
        b.part = 0; b.level = level + 1; b.left = HEW[g.difficulty]; ping(g, p); { for (const [x, y] of p.row) if (g.canPlace(0, 'wall', O + x, O + y, true)) { const w = calm(g.addBuilding('wall', 0, O + x, O + y, true)); w.style = 7; w.log = k + 1; w.seen = true; g.stand(w, false); w.lane = 1; g.stand(w, true); } } // our own men climb over the trunks
        for (const u of g.active) if (u.kind === 'unit' && !u.dead && !g.map.passable(Math.floor(u.x), Math.floor(u.y))) { const q = g.map.nearestPassable(Math.floor(u.x - 2), Math.floor(u.y + 2)); if (q) { u.x = q[0] + 0.5; u.y = q[1] + 0.5; u.path = null; } }
        say(g, 'The road is closed with trees. That buys us time. Our own men can climb over them.');
      }
    });

    // ---- the miners
    SITES.forEach((p, k) => {
      const s = T.S[k], hands = diggers.filter((u) => far(u, p.foot) < R && resting(u)).length; if (s.step > 2) return;
      if (!s.paid && s.step) { const cost = s.step === 1 ? BANK : FILL; if (!hands) return; if (T.wood < cost) { once('dig' + s.step + k, s.step === 1 ? 'The miners need wood for the bank.' : 'The miners need wood to fill the ditch.'); return; } T.wood -= cost; s.paid = 1; }
      s.part += (hands / 8) * dt / WORK[s.step]; if (s.step === 1) { const high = s.part > 0.6 ? 2 : s.part > 0.15 ? 1 : 0; if (high > (s.high || 0)) { s.high = high; lay(g, k, `bank_${p.w}${high}`, 'bank'); } } if (s.part < 1) return; s.part = 0; s.paid = 0; s.step++; ping(g, p.foot);
      if (s.step === 1) { say(g, 'Muhammad Khan has found our mine. Soon his gate will open: put soldiers beside the miners!', true); for (const u of diggers) if (far(u, p.foot) < R) u.hp = Math.max(8, u.hp * 0.6); }
      else if (s.step === 2) { lay(g, k, `bank_${p.w}`, 'bank'); say(g, 'A bank of earth, close to the wall. Behind it we are safe.'); } else { lay(g, k, `ditch_${p.w}_full`, 'ditch'); lay(g, k, `bank_${p.w}1`, 'bank'); say(g, 'The ditch is full. Ladders forward!'); }
    });
    const safe = (v) => SITES.some((p, k) => (T.S[k].step > 1 || v.type === 'miner') && far(v, p.foot) < R); // miners work under wooden shields
    if (T.making && g.time > T.making) { T.ladders++; T.making = T.queue ? g.time + 7 : 0; if (T.queue) T.queue--; }

    // ---- the ladders: over them goes one man after the other
    let up = 0; SITES.forEach((p, k) => {
      const s = T.S[k]; if (!s.up) return; up += s.up; const there = men.filter((u) => far(u, p.foot) < R + 1 && !this.places.inYard(u)); s.hand = (s.hand || 0) + dt * s.up / 3.2;
      while (s.hand >= 1) { s.hand--; const u = nearest(k ? { x: p.foot.x, y: O + Y0 } : { x: O + X1, y: p.foot.y }, there.filter((v) => v !== S || there.length < 4)); if (!u) { s.hand = 0; break; } there.splice(there.indexOf(u), 1); const q = g.map.nearestPassable(Math.floor(p.top.x + (k ? (u.id % 5) - 2 : 0)), Math.floor(p.top.y + (k ? 0 : (u.id % 5) - 2))); if (!q) break; u.x = q[0] + 0.5; u.y = q[1] + 0.5; u.path = null; u.order = null; T.over = (T.over || 0) + 1; if (T.over === 1) { ping(g, p.top); say(g, 'The first man is on the wall. A gold bracelet for him!'); } }
      const held = foes.filter((v) => far(v, p.top) < 4.5).length, ours = us.filter((v) => far(v, p.top) < 4.5 && this.places.inYard(v)).length; s.push = held > ours * 1.3 ? (s.push || 0) + dt : Math.max(0, (s.push || 0) - dt);
      if (s.push > 11) { s.push = 0; s.up--; T.thrown++; say(g, s.up ? 'They have thrown a ladder down.' : 'The last ladder on this side is down. Make new ones!', true); }
    });

    rungs(g, T.S);

    // ---- the garrison: at the wall that is in danger. Its marksmen see nobody behind the bank
    const G = foes.filter((u) => u.holds), K = mine(g, 1, 'muhammadkhan')[0], within = us.filter((u) => this.places.inYard(u)), danger = SITES.map((p, k) => 0.5 + (T.S[k].up ? 8 : 0) + T.S[k].step * 1.5 + near(g, 0, p.foot, 9).length * 0.6);
    const next = T.S.findIndex((s) => s.step && s.part > 0.5 && s.step < 3 && !s['out' + s.step]); if (next >= 0) { const s = T.S[next]; s['out' + s.step] = 1; if (!T.told['sally' + s.step]) { T.told['sally' + s.step] = 1; ping(g, GATE); say(g, 'The gate opens! They want to drive the miners away.', true); G.filter((u) => u !== K && !u.def.projectile).slice(0, lot(g, s.step === 1 ? 5 : 6)).forEach((u) => { u.holds = 0; u.sally = next + 1; u.order = null; const q = g.map.nearestPassable(Math.floor(GATE.x), Math.floor(GATE.y) + u.id % 3); if (q) { u.x = q[0] + 0.5; u.y = q[1] + 0.5; } }); } }
    if (!within.length) for (const u of G) if (!u.fled) u.hp = Math.max(u.hp, u.maxHp * (u.def.hero ? 1 : 0.7)); // behind their parapet arrows do little; the wall must be climbed
    G.forEach((u, n) => {
      if (u.fled) return; const t = nearest(u, within); if (t && far(t, u) < (u.def.projectile ? 7 : 12)) { if (!u.order || u.order.t !== 'attack' || g.byId.get(u.order.id)?.dead) g.cmdAttack([u], t); return; }
      const k = u === K ? (danger[1] > danger[0] ? 1 : 0) : (n + 0.5) / G.length < danger[0] / (danger[0] + danger[1]) ? 0 : 1, p = SITES[k].top, post = { x: p.x + (k ? (n % 9) * 1.1 - 4.4 : (n % 2) * -1.3), y: p.y + (k ? (n % 2) * 1.3 : (n % 9) * 1.1 - 4.4) };
      if (u.def.projectile && far(u, post) < 3) { const v = nearest(u, us.filter((w) => far(w, u) < u.def.range + 1 && !safe(w) && !this.places.inYard(w))); if (v) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], v); return; } }
      if (u.order && u.order.t === 'attack') u.order = null; if (far(u, post) > 1.6) go(g, [u], post); else still(u);
    });
    if (!T.over && g.time > RAIDS[T.raid || 0]) { // at night they come for the ladders
      T.raid = (T.raid || 0) + 1; ping(g, GATE); say(g, T.ladders ? 'The gate opens! They want to burn the ladders.' : 'The gate opens! They want to drive us from the ditch.', true); const k = T.S[1].step > T.S[0].step ? 1 : 0; for (const u of put(g, 'swordsman', 1, GATE.x, GATE.y, lot(g, 6 + T.raid), 3)) u.sally = k + 1;
    }
    SITES.forEach((p, k) => { const s = T.S[k], in_ = foes.filter((u) => u.sally === k + 1 && far(u, p.foot) < 3.5).length, ours = near(g, 0, p.foot, R).length; s.burn = in_ > ours ? (s.burn || 0) + dt : 0; if (s.burn > 6 && T.ladders) { s.burn = 0; T.ladders--; const b = g.addBuilding('ladder_burnt', 0, Math.floor(p.foot.x) + 1, Math.floor(p.foot.y) + (T.burnt = (T.burnt || 0) + 1) - 2, true); calm(b); b.seen = true; say(g, 'They have burned a ladder!', true); } });
    for (const u of foes) if (u.sally) { const p = SITES[u.sally - 1].foot, t = nearest(u, us.filter((v) => far(v, u) < 6)); if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], p); }

    // ---- Bahlol Khan on the road
    if (!T.army && g.time > COMES[g.difficulty]) { T.army = 1; ping(g, GHAT); say(g, 'Bahlol Khan’s army is in the mountains!', true); for (const u of [...put(g, 'bahlolkhan', 1, GHAT.x, GHAT.y), ...put(g, 'bijapurhorse', 1, GHAT.x, GHAT.y + 1, 22, 4), ...put(g, 'archer', 1, GHAT.x - 1, GHAT.y + 5, 8, 4), ...put(g, 'spearman', 1, GHAT.x, GHAT.y + 3, 12, 4)]) u.relief = 1; }
    if (T.army) {
      const C = foes.filter((u) => u.relief), k = T.B.findIndex((b) => b.level && !b.gone && b.left > 0), stop = k >= 0 ? SPOTS[k] : null, at = stop && { x: stop.x + (GHAT.x - stop.x) / far(GHAT, stop) * 2.6, y: stop.y + (GHAT.y - stop.y) / far(GHAT, stop) * 2.6 };
      if (stop) {
        const b = T.B[k], hands = C.filter((u) => far(u, stop) < 9).length, watch = us.filter((u) => u.type !== 'axeman' && far(u, stop) < 9).length; T.hewn = hands >= 6 ? k : -1; if (hands >= 6) b.left -= dt * (watch >= 5 ? 0.6 : 1); if (hands >= 6) once('hew' + k, 'They are cutting their way through the trees.', true);
        if (b.left <= 0) { b.gone = 1; for (const e of g.ents) if (e.log === k + 1 && !e.dead) { if (g.stand) g.stand(e, false); e.dead = true; } ping(g, stop); say(g, T.B.some((q) => q.level && !q.gone) ? 'One barrier is open. The next still holds.' : 'The road is open, and Bahlol Khan is coming!', true); }
      } else T.hewn = -1;
      for (const u of C) {
        const t = nearest(u, us.filter((v) => far(v, u) < u.def.range + 3.5)); if (t && (!stop || u.def.projectile)) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); continue; }
        if (stop) { if (far(u, at) > 6) go(g, [u], at); else still(u); } else { if (u.order && u.order.t !== 'move') u.order = null; go(g, [u], CAMP); }
        if (!stop && far(u, CAMP) < ARRIVED) { T.end = 'late'; g.over = 'defeat'; return; }
      }
      T.near = C.reduce((a, u) => Math.min(a, far(u, CAMP)), 999);
    }

    // ---- they give up
    const left = G.filter((u) => !u.fled).length ; T.left = left;
    if (!T.won && within.length >= 5 && (left <= Math.ceil(T.n * 0.28) || (K && K.fled && left <= T.n * 0.4))) { T.won = g.time; ping(g, YARD); say(g, 'They are laying down their arms. Let them live.'); for (const u of foes) if (!u.relief) { u.fled = true; u.order = null; } }
    if (T.won) { for (const u of mine(g, 1)) if (!u.relief) still(u); if (g.time > T.won + 6) g.over = 'victory'; return; }
    if (us.filter((u) => u.type !== 'axeman' && u.type !== 'miner').length < 8) { T.end = 'few'; g.over = 'defeat'; }
  },

  acts(g) {
    const T = g.task; if (T.won) return []; const n = T.ladders + (T.queue || 0) + (T.making ? 1 : 0), ready = SITES.some((p, k) => T.S[k].step > 2), up = T.S.reduce((a, s) => a + s.up, 0);
    return [...(n + up < MOST ? [{ key: 'ladder', label: `Ladder: ${LADDER} wood` }] : []), ...(ready && T.ladders >= (up ? 1 : LEAST) ? [{ key: 'climb', label: 'Ladders forward!' }] : [])];
  },
  act(g, key) {
    const T = g.task; if (T.won) return;
    if (key === 'ladder') {
      const up = T.S.reduce((a, s) => a + s.up, 0); if (T.ladders + (T.queue || 0) + (T.making ? 1 : 0) + up >= MOST) return; if (T.wood < LADDER) { if (!(g.time < T.short + 4)) { T.short = g.time; say(g, ladders(T) ? 'There is no wood for another ladder yet.' : T.B.some((b) => b.level) ? 'No wood for ladders! We put too much on the road.' : 'No wood for ladders yet.', true); } return; }
      T.wood -= LADDER; if (T.making) T.queue = (T.queue || 0) + 1; else T.making = g.time + 7;
    }
    if (key === 'climb') {
      const ready = SITES.map((p, k) => k).filter((k) => T.S[k].step > 2), up = T.S.reduce((a, s) => a + s.up, 0); if (!ready.length || T.ladders < (up ? 1 : LEAST)) return; const n = ready.map((k) => soldiers(g, 0).filter((u) => far(u, SITES[k].foot) < 9 && u.def.cls !== 'cav').length), all = n.reduce((a, b) => a + b, 0);
      if (all < 6) { say(g, 'Nobody stands ready at the ditch. Bring the men there first.', true); return; } const total = T.ladders; ready.forEach((k, q) => { const part = q === ready.length - 1 ? T.ladders : Math.round(total * n[q] / all); T.S[k].up += part; T.ladders -= part; if (part) ping(g, SITES[k].foot); });
    }
  },

  tasks(g) {
    const T = g.task, S = mine(g, 0, 'shivajiraja')[0], out = [], up = T.S.reduce((a, s) => a + s.up, 0), made = T.ladders + (T.queue || 0) + (T.making ? 1 : 0);
    if (T.won) return ['Ponda is taken'];
    out.push(`Wood: ${Math.floor(T.wood)}, men cutting: ${T.cutters || 0}`, `Ladders: ${up ? `${up} on the wall, ` : ''}${made} ready`);
    SITES.forEach((p, k) => { const s = T.S[k]; if (s.step > 2) out.push(`Way to the ${p.name} wall is ready`); else if (k && !s.part && s.step < 2) out.push(`Or the ${p.name} wall: no mine needed, only a bank (${BANK} wood)`); else out.push({ text: `${['Mine', `Bank (${BANK} wood)`, `Filling the ditch (${FILL} wood)`][s.step]} at the ${p.name} wall`, bar: s.part }); });
    const closed = T.B.filter((b) => b.level && !b.gone).length; out.push(`Mountain road: ${closed ? `${closed} of 3 closed` : 'open'}. A barrier takes ${BLOCK} wood`); if (T.S.some((s) => s.step > 2) && !up) out.push(made < LEAST ? `“Ladders forward!” needs ${LEAST} ladders` : 'Soldiers on foot to the ditch, then “Ladders forward!”');
    if (T.army) { const b = T.B[T.hewn]; out.push(b ? { text: `They cut through in ${clock(b.left)}`, bar: 1 - b.left / HEW[g.difficulty], bad: true } : { text: 'Bahlol Khan is on the march', bad: true, bar: Math.max(0, 1 - (T.near || 90) / 90) }); } else if (g.time > 105) out.push(`Bahlol Khan here in ${clock(COMES[g.difficulty] - g.time)}`);
    if (T.over) out.push(`Soldiers of the fort: ${T.left}`); out.push({ text: 'Chhatrapati Shivaji Maharaj', bar: S ? S.hp / S.maxHp : 0 }); return out;
  },
  risks: (g) => [alive('Chhatrapati Shivaji Maharaj', mine(g, 0, 'shivajiraja')[0]), g.task.army && { text: 'Bahlol Khan is near', bad: true }],
  rings(g) { const T = g.task; if (T.won) return []; return [{ x: WOOD.x, y: WOOD.y, r: GROVE, name: 'Wood' }, ...SPOTS.filter((p, k) => !T.B[k].gone).map((p) => ({ x: p.x, y: p.y, r: 6, name: 'Close the road', bad: !T.B[SPOTS.indexOf(p)].level })), ...SITES.map((p) => ({ x: p.foot.x, y: p.foot.y, r: R, name: 'Climb here' }))]; },

  ending(g) {
    const T = g.task; if (g.over === 'victory') return ['Ponda is taken', 'The ladders held, and Ponda was taken before the other army was over the mountains.'];
    return { king: ['Chhatrapati Shivaji Maharaj is wounded and carried away', 'His guards carried him back to the camp, and nobody thought of the ladders any more.'], few: ['Too few', 'There were too few men left to climb a wall. Ponda stayed with Bijapur.'] }[T.end] || ['Too late', 'Bahlol Khan’s drums sounded behind the camp. The ladders stayed in the grass, and Ponda stayed with Bijapur.'];
  },
};
