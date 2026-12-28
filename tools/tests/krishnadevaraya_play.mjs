// The practice player for the campaign of Emperor Krishnadevaraya, used by pulakeshin.mjs.
// udayagiri: buttons (the two buttons of the battle for shields and stonecutters, the rest on the two northern paths), road (sixteen shields with the stonecutters, the rest in two groups on the two northern paths), bare (the same without shields), climb (everybody with the stonecutters), hunger (everybody on the northern paths, nobody works), idle.
// raichur: bait (six horsemen ride into the reach of the guns and out again, all others wait outside it with the Emperor; when the guns have fired everybody charges, the horsemen at the guns; then the marksmen clear the wall from far, the foot soldiers stand before them, and at last all go to the gate), all (everybody forward at once), slow (bait, but the charge comes late; not a wrong plan, it only costs more), nolong (bait, but at the fort everybody goes to the gate at once: it can still win, with far more dead), idle.
// kondavidu: door (the wounded back; horsemen and six spearmen with the chests on the western road, all others at the barrier; by night fourteen swordsmen go round the hill, all others stay at the barrier), storm (everybody against the western gate), herd (the same as door, but by night everybody goes round the hill, horses and elephants too), noroad (nobody goes to the chests), idle.
// diwani: posts (horsemen wait on the roads, everybody else strikes one camp after another from the outside in, lets the one who packs go, and steps back when the Sultan falls), crowd (everybody together, nobody on the roads), blind (posts, but nobody steps back from the Sultan), centre (straight at the Sultan's camp), idle.
import { withVillage } from './village_play.mjs';
import * as file from '../../js/missions/krishnadevaraya.js';
import * as siege from '../../js/missions/krishnadevaraya_sieges.js';
export const SLOW = { udayagiri: 'buttons', kondavidu: 'buttons' }; // the plan of the slow hand in tests/village.mjs: a beginner uses the two buttons of these battles
export const GOOD = { diwani: ['posts'], udayagiri: ['road', 'buttons'], kondavidu: ['door', 'buttons'], raichur: ['bait'] }, BAD = { diwani: ['crowd', 'blind', 'centre', 'idle'], udayagiri: ['bare', 'climb', 'hunger', 'idle'], kondavidu: ['storm', 'herd', 'noroad', 'idle'], raichur: ['all', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3.5)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length }), health = (us) => us.reduce((s, u) => s + u.hp, 0) / us.reduce((s, u) => s + u.maxHp, 0);
export const PLAY = {
  diwani(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, C = file.CAMPS, open = (k) => T.c[k].state === 'camp' || T.c[k].state === 'fight', K = me.find((u) => u.type === 'krishnadevaraya'), S = g.ents.find((u) => u.sultan && !u.dead);
    const horse = me.filter((u) => u.type === 'horseman'), split = mode === 'posts' || mode === 'blind', body = me.filter((u) => u !== K && !(split && u.type === 'horseman')), here = body.length ? mid(body) : K; if (K) { K.weak = K.hp < K.maxHp * (K.weak ? 0.8 : 0.5); flee(g, [K], K.weak ? file.HOME : here, 4); }
    if (T.sultan === 2 && mode !== 'blind') { const w = me.filter((u) => far(u, S) < 8); const H = file.HOME, d = Math.max(1, far(H, S)); flee(g, w, { x: S.x + (H.x - S.x) * 13 / d, y: S.y + (H.y - S.y) * 13 / d }, 1); return; /* all to one place, as a player does it: one choice of men, one click */ }
    const slow = body.filter((u) => far(u, here) > 11).length > body.length * 0.25, close = (to) => { if (slow && far(here, to) > 14) march(g, body, here, 5); else march(g, body, to, 5); };
    if (T.back) { march(g, horse, here, 6); if (!T.go && g.time < T.back + 60 && health(body) < 0.92) return; T.go = 1; return close(file.FOOT); }
    const next = mode === 'centre' ? [2, 0, 4, 1, 3].find(open) : [0, 1, 4, 3, 2].find((k) => open(k) && !T.c[k].pack); if (next === undefined) return;
    if (mode === 'centre') return close(C[next].at);
    if (g.time < 55) return;
    // after each camp back to the own camp: rest, and take the new men along
    if (K && T.beaten !== (K.homed || 0)) { const t = file.HOME; if (far(here, t) < 9 && !slow && (g.time > T.watch - 6 && (health(body) > 0.93 || T.left < 100))) K.homed = T.beaten; else { flee(g, body, t, 7); flee(g, horse, t, 7); return; } }
    const posts = file.ROADS.filter((r) => (r.a === next || r.b === next) && open(r.a) && open(r.b)), group = posts.map(() => []); if (split) horse.sort((a, b) => a.id - b.id).forEach((u, n) => { if (posts.length) group[n % posts.length].push(u); else body.push(u); }); if (!split) return close(C[next].at);
    if (split && T.c[next].state === 'fight' && T.c[next].sent && !T.riders) march(g, horse, C[next].at, 5); /* the letters are stopped: now into their back */ else
    posts.forEach((r, k) => { const rider = men(g, 1).find((u) => u.rider && far(u.rider.via, r.post) < 1); if (rider && !rider.rider.past && far(rider, r.post) < 13) g.cmdAttack(group[k], rider); else flee(g, group[k], r.post, 3); });
    const ready = posts.every((r, k) => group[k].filter((u) => far(u, r.post) < 6).length >= Math.min(6, group[k].length)) || T.c[next].state === 'fight', wait = far(here, C[next].at); if (next === 4 && mode !== 'crowd' && far(here, C[4].at) > far(C[0].at, C[4].at) + 3) { march(g, body, C[0].at, 5); return; } /* round by the east, not past the Sultan */ if (ready || wait > 24) close(C[next].at); else march(g, body, here, 6);
  },
  kondavidu(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, K = me.find((u) => u.type === 'krishnadevarayafoot'), army = me.filter((u) => u !== K).sort((a, b) => a.id - b.id), night = T.dark && g.time > T.dark + 24;
    if (K) flee(g, [K], siege.TENTS, 4);
    if (mode === 'storm') return g.time > 20 ? march(g, army, siege.FRONT_GATE, 3) : 0;
    if (mode === 'buttons') { for (const a of siege.kondavidu.acts(g)) siege.kondavidu.act(g, a.key); return flee(g, army.filter((u) => !u.ride && !u.round), { x: siege.DITCH.x - 3, y: siege.DITCH.y }, 6); } // only what a slow hand does: everybody to the ditch, and the two buttons
    const horse = army.filter((u) => u.type === 'horseman'), spears = army.filter((u) => u.type === 'spearman'), swords = army.filter((u) => u.type === 'swordsman');
    const escort = mode === 'noroad' || T.deal ? [] : [...horse, ...spears.slice(0, 6)], party = night && !T.alarm || T.open ? (mode === 'herd' ? army : [...swords, ...spears].filter((u) => u.hp > u.maxHp * 0.5).slice(0, Math.max(9, Math.min(g.difficulty === 'hard' ? 16 : 20, army.length - 18)))) : [], line = army.filter((u) => !escort.includes(u) && !party.includes(u));
    const weak = night ? [] : line.filter((u) => u.hp < u.maxHp * (u.resting ? 0.9 : 0.4)); /* by night everybody is loud at the ditch */ for (const u of line) u.resting = weak.includes(u); flee(g, weak, siege.TENTS, 6); // the wounded rest in the camp
    const post = { x: siege.DITCH.x - 3, y: siege.DITCH.y }, fit = line.filter((u) => !weak.includes(u)), foe = g.ents.some((u) => u.kind === 'unit' && !u.dead && !u.fled && u.owner === 1 && u.sortie && far(u, post) < 16); if (foe) march(g, fit, post, 6); else flee(g, fit, post, 6);
    if (escort.length) { const c = g.ents.find((u) => u.type === 'paychest' && !u.dead && !u.led); march(g, escort, c ? { x: c.x + 1, y: c.y + 2 } : siege.ROADS, 3.5); }
    if (party.length) { // round the hill, one stretch after another, and wait at the mouth of the valley for the others
      if (T.open) return march(g, party, siege.HALL, 4);
      const way = [siege.BEND, siege.ROUND, siege.MOUTH, siege.VALE, siege.EAST]; for (const u of party) { u.leg ??= 0; if (far(u, way[u.leg]) < 5 && u.leg < way.length - 1) u.leg++; flee(g, [u], way[u.leg], u.leg === way.length - 1 ? 1.5 : 3); }
    } else for (const u of army) u.leg = 0;
  },
  raichur(g, mode, me) {
    if (mode === 'idle' || g.time < 15) return; const T = g.task, K = me.find((u) => u.type === 'krishnadevaraya'), army = me.filter((u) => u !== K).sort((a, b) => a.id - b.id), horse = army.filter((u) => u.type === 'horseman'), long = army.filter((u) => u.long || u.type === 'figueiredo'), rest = army.filter((u) => !long.includes(u));
    const guns = g.ents.filter((u) => u.gun && !u.dead && u.owner === 1 && !u.run);
    if (!T.rout) { // one row of guns after another: west, east, then the rear
      const b = [0, 1, 2].find((k) => T.b[k].n); if (b === undefined) { if (K) flee(g, [K], siege.SAFE, 5); return march(g, army, siege.TENT, 5); } const B = T.b[b], at = siege.BAT[b], wait = siege.BEFORE[b], mine = guns.filter((u) => u.gun === b + 1);
      if (mode === 'all') { if (K) flee(g, [K], wait, 5); return march(g, army, at, 4); }
      const fit = army.filter((u) => u.hp > u.maxHp * 0.35), go = !B.held && g.time > B.fired + (mode === 'slow' ? 30 : 2) && g.time < B.fired + (mode === 'slow' ? 99 : 30);
      if (!go) { // wait outside the reach and rest; a few horsemen draw the fire
        const ready = fit.length > army.length * 0.7 && army.reduce((a, u) => a + u.hp / u.maxHp, 0) / army.length > (T.volleys ? 0.8 : 0), quick = horse.filter((u) => u.hp > u.maxHp * 0.6), bait = B.held && ready ? (quick.length >= 6 ? quick : [...quick, ...fit.filter((u) => u.type !== 'horseman')]).slice(0, 7) : [], others = army.filter((u) => !bait.includes(u)); flee(g, others, wait, 7); if (K) flee(g, [K], wait, 4);
        if (bait.length && (others.filter((u) => far(u, wait) < 12).length > others.length * 0.8 || T.adv)) flee(g, bait, { x: at.x + (wait.x - at.x) * 0.45, y: at.y + (wait.y - at.y) * 0.45 }, 2.5); else flee(g, bait, wait, 7);
        return;
      }
      if (K) flee(g, [K], { x: (wait.x + at.x) / 2, y: (wait.y + at.y) / 2 }, 4);
      for (const u of horse) if (!u.order || u.order.t !== 'attack') { const q = mine.slice().sort((a, c) => far(a, u) - far(c, u))[0]; if (q) g.cmdAttack([u], q); }
      return march(g, army.filter((u) => u.type !== 'horseman'), at, 5);
    }
    if (!T.town) return flee(g, army, siege.LEAGUER, 9);
    const door = siege.DOORWAY, back = { x: door.x + (siege.LEAGUER.x - door.x) * 0.42, y: door.y + (siege.LEAGUER.y - door.y) * 0.42 }, wall = g.ents.filter((u) => u.wall && !u.dead && !u.fled);
    if (T.clear || mode === 'nolong') { if (K) flee(g, [K], back, 4); return march(g, army, door, 4); }
    if (K) flee(g, [K], back, 4); flee(g, rest, { x: door.x + (siege.LEAGUER.x - door.x) * 0.3, y: door.y + (siege.LEAGUER.y - door.y) * 0.3 }, 2.5); // before the marksmen, outside the reach of the wall
    for (const u of long) { const near = wall.slice().sort((a, b) => far(a, u) - far(b, u)), t = near[(u.pick || 0) % (near.length || 1)]; if (!t) continue; const d = far(u, t); if (d > 9.3) { if (!u.order || u.order.t !== 'move' || g.time > (u.asked || 0) + 6) { if (u.asked && g.time > u.asked + 5 && Math.hypot(u.x - u.wasX, u.y - u.wasY) < 0.5) u.pick = (u.pick || 0) + 1; /* no way to that place: another archer */ u.asked = g.time; u.wasX = u.x; u.wasY = u.y; g.cmdMove([u], t.x + (u.x - t.x) * 8.8 / d, t.y + (u.y - t.y) * 8.8 / d); } } else if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } // just inside the reach of the long gun, outside the reach of the bows
  },
  udayagiri(g, mode, me) {
    if (mode === 'idle' || g.time < 20) return; const T = g.task, F = siege.FACES[T.face], K = me.find((u) => u.type === 'krishnadevaraya'), cut = me.filter((u) => u.type === 'stonecutter'), army = me.filter((u) => u !== K && u.type !== 'stonecutter');
    if (K) flee(g, [K], F ? siege.CAMP : siege.WAY_BELOW || siege.CAMP, 5);
    if (!F) return march(g, army, siege.GATE, 5);
    if (mode === 'buttons') { // shields first and then the stonecutters, by the two buttons; the others in two halves on the two paths, the men on foot who are not needed among them
      const b = g.mission.acts(g).map((q) => q.key), near = (u) => far(u, F) < 9; if (b.includes('cover')) g.mission.act(g, 'cover'); else if (b.includes('on')) g.mission.act(g, 'on');
      const foot = army.filter((u) => u.def.cls === 'inf').sort((p, q) => far(p, F) - far(q, F)), spare = [...foot.slice(14), ...army.filter((u) => u.def.cls !== 'inf')].filter((u) => !near(u)).sort((p, q) => p.id - q.id); [0, 1].forEach((w) => march(g, spare.filter((u) => u.id % 2 === w), siege.PATHS[w].watch, 3.5)); return;
    }
    const foot = army.filter((u) => u.type === 'spearman' || u.type === 'swordsman').sort((a, b) => a.id - b.id), others = army.filter((u) => !foot.includes(u)).sort((a, b) => a.id - b.id);
    // shields: the healthiest go up, who is badly hurt goes to rest
    if (mode !== 'bare' && mode !== 'hunger') { for (const u of foot) { if (u.job === 'rest' && u.hp > u.maxHp * 0.85) u.job = 0; if (u.job === 'shield' && u.hp < u.maxHp * 0.45) u.job = 'rest'; } const on = foot.filter((u) => u.job === 'shield'), want = mode === 'climb' ? 99 : 11; foot.filter((u) => !u.job).sort((a, b) => b.hp / b.maxHp - a.hp / a.maxHp).slice(0, Math.max(0, want - on.length)).forEach((u) => { u.job = 'shield'; }); }
    const sh = foot.filter((u) => u.job === 'shield'), rest = foot.filter((u) => u.job === 'rest'), free = [...foot.filter((u) => !u.job), ...others]; flee(g, rest, siege.RESTS(T.face), 3); flee(g, sh, F.foot, 1.8);
    if (mode !== 'hunger') { const go = mode === 'bare' || sh.filter((u) => far(u, F.foot) < 6).length >= 6; const w = cut.filter((u) => far(u, F) > 6.5); if (!go && mode !== 'bare') flee(g, cut, siege.RESTS(T.face), 3); // no shields, no work
      if (go && w.length) flee(g, w, F.foot, 2); }
    if (mode === 'climb') return flee(g, others, F.foot, 5);
    [0, 1].forEach((w) => { const us = free.filter((u, n) => n % 2 === w); march(g, us, siege.PATHS[w].watch, 3.5); });
  },
};
PLAY.udayagiri = withVillage(PLAY.udayagiri, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.diwani = withVillage(PLAY.diwani, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.raichur = withVillage(PLAY.raichur, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
PLAY.kondavidu = withVillage(PLAY.kondavidu, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 2, horseman: 2 }, villagers: 12 }); // opens with a village
