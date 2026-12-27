// The practice player for the campaign of Hammira, used by pulakeshin.mjs and pulakeshin_screens.cjs in the same way as pulakeshin_play.mjs.
// ranthambore: sally (everybody meets each machine on the steep path, burns it and goes home before the riders are there), foot (only the horsemen go, the others stay), wait (everybody inside),
// camp (everybody to the camp of Delhi), stay (as sally, but nobody goes home), idle.
// hinduvat: height (on the height until the call, then everybody to the camp), follow (after whoever runs), rush (everybody to the camp at once), sit (never down), idle.
// stone: lead (the southern thrower at the dead tree in time, the western one on the mound, then the sally), chase (always where he is now), sally (out to the camp at once), late (as lead, but nobody rides out), idle.
// lastgate: hold (men at the tower, at the gate and above the tunnel, none beside the two generals), trust (the best men stand with the generals), square (everybody by the hall), ran (out against the camp of the Sultan), idle.
import * as file from '../../js/missions/hammir.js';
import { withVillage } from './village_play.mjs';
export const GOOD = { ranthambore: ['sally'], hinduvat: ['height'], stone: ['lead'], lastgate: ['hold'] }, BAD = { ranthambore: ['wait', 'camp', 'stay', 'idle'], hinduvat: ['follow', 'rush', 'sit', 'idle'], stone: ['sally', 'late', 'idle'], lastgate: ['trust', 'square', 'ran', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  ranthambore(g, mode, me) {
    const T = g.task, H = me.find((u) => u.type === 'hammira'), O = file.GATE.x - 40, home = { x: O + 40, y: O + 52 }; if (mode === 'idle' || !H) return;
    const army = me.filter((u) => u.type !== 'stonethrower' && (mode !== 'foot' || u.def.cls === 'cav')), foes = men(g, 1);
    if (mode === 'camp') { march(g, army, file.TENTS, 3); return; }
    const M = mode === 'wait' ? null : T.mach.map((m) => m.s && m.s < 4 && m.leg > 4 && g.byId.get(m.id)).find(Boolean);
    if (H.hp < H.maxHp * 0.45) H.weak = 1; else if (H.hp > H.maxHp * 0.8) H.weak = 0;
    const riders = foes.filter((u) => u.rides), tired = mode === 'sally' && army.reduce((s, u) => s + u.hp, 0) < army.reduce((s, u) => s + u.maxHp, 0) * 0.5;
    if (M && !tired && !(mode === 'sally' && riders.length && riders.some((u) => far(u, M) < 9) && far(M, file.GATE) > 40)) {
      const guards = foes.filter((u) => far(u, M) < 7); for (const u of army) if (u === H && (H.weak || army.filter((o) => far(o, M) < 7).length < 8)) flee(g, u, H.weak ? home : file.BEND); else if (guards.length) march(g, [u], guards.reduce((b, f) => (far(f, u) < far(b, u) ? f : b)), 1.5); else if (u.def.cls !== 'archer') { if (far(u, M) > 2 && (!u.order || u.order.t !== 'move')) g.cmdMove([u], M.x, M.y, false); }
    } else if (mode !== 'stay') for (const u of army) if (!file.within(u)) flee(g, u, home);
  },
  hinduvat(g, mode, me) {
    const T = g.task, heroes = me.filter((u) => u.def.hero), army = me.filter((u) => !u.def.hero), up = mode !== 'rush' && !(mode === 'follow' && T.s === 'run') && (T.s !== 'worn' || T.call); if (mode === 'idle') return;
    for (const u of me) { u.home ||= { x: u.x, y: u.y }; if (u.hp < u.maxHp * 0.45) u.weak = 1; else if (u.hp > u.maxHp * 0.8) u.weak = 0; }
    if (up || mode === 'sit') { for (const u of me) if (u.def.hero && u.weak) flee(g, u, { x: file.PASS.x + 6, y: file.PASS.y + 3 }); else march(g, [u], u.home, 4); return; }
    const goal = mode === 'follow' && T.s === 'run' ? file.DEAD : file.ULUGH, van = army.filter((u) => far(u, goal) < 14).length;
    if (!T.gather && T.s === 'worn') T.gather = g.time; if (T.s === 'worn' && g.time < T.gather + 26) { march(g, me, { x: file.DEAD.x + 4, y: file.DEAD.y }, 6); return; }
    march(g, army, goal, 3); for (const u of heroes) if (van > 12 && !u.weak) march(g, [u], goal, 5); else flee(g, u, { x: file.DEAD.x + 4, y: file.DEAD.y });
  },
  stone(g, mode, me) {
    const T = g.task, O = file.GATE3.x - 49, H = me.find((u) => u.type === 'hammira'), army = me.filter((u) => !u.mine), N = men(g, 1).find((u) => u.type === 'nusratkhan'), gate = g.ents.some((b) => b.gate && !b.dead); if (mode === 'idle' || !H) return;
    for (const u of army) { u.home ||= { x: u.x, y: u.y }; if (u.hp < u.maxHp * 0.4) u.weak = 1; else if (u.hp > u.maxHp * 0.8) u.weak = 0; }
    if (T.s === 'ride') for (const u of me) if (u.mine && !(u.load > g.time)) {
      const west = u.x - O < 50 && u.y - O > 56, south = u.y - O > 56 && !west, tree = file.ROUND[7];
      if (mode === 'chase') { if (N && T.leg && far(u, N) < file.REACH) g.cmdMove([u], N.x, N.y, false); else if (west && T.mound > 30) g.cmdMove([u], file.HEAP.x, file.HEAP.y, false); } else if (west && T.mound > 25) g.cmdMove([u], file.HEAP.x, file.HEAP.y, false);
      else if (south && N && T.leg === 7 && T.way > 0) { const eta = far(N, tree) / 2.5, fly = far(u, tree) / file.SPEED3; if (eta < fly && eta > fly - 1.6) g.cmdMove([u], tree.x, tree.y, false); }
    }
    const out = mode === 'sally' || (mode !== 'late' && T.s === 'mourn' && !T.late);
    const U = men(g, 1).find((u) => u.type === 'ulughkhan'); if (out && T.road) { const van = army.filter((u) => far(u, file.JHAIN3) < 14).length; for (const u of army) if (u.weak) flee(g, u, u.home); else if (u !== H || van > 12) march(g, [u], U && van > 8 ? U : file.JHAIN3, 3); return; } // after him, down the road to Jhain
    if (out) { const bend = { x: O + 53, y: O + 42 }; if (!T.gone && T.s === 'mourn') T.gone = g.time; const van = army.filter((u) => far(u, file.KHAN) < 13).length; for (const u of army) if (u.weak) flee(g, u, u.home); else if (T.gone && g.time < T.gone + 14) march(g, [u], bend, 4); else if (u !== H || van > 12) march(g, [u], file.KHAN, 3); else march(g, [u], bend, 4); return; }
    const inside = men(g, 1).filter(file.within3);
    for (const u of army) if (inside.length && u !== H) march(g, [u], inside[0], 2); else if (!gate && u !== H) march(g, [u], { x: file.GATE3.x, y: file.GATE3.y + 2 }, 5); else if (!file.within3(u)) flee(g, u, u.home);
  },
  lastgate(g, mode, me) {
    const T = g.task, O = file.GATE4.x - 56, H = me.find((u) => u.type === 'hammira'), army = me.filter((u) => !u.mine && !u.gen), gens = me.filter((u) => u.gen), foes = men(g, 1), inside = foes.filter(file.within4); if (mode === 'idle' || !H) return;
    for (const u of me) if (u.mine && !(u.load > g.time) && T.ramp > 25 && far(u, file.RAMP) < file.REACH) g.cmdMove([u], file.RAMP.x, file.RAMP.y + 2, false);
    if (mode === 'ran') { march(g, [...army, ...gens], file.RAN, 4); return; }
    if (mode === 'square') { march(g, [...army, ...gens], { x: O + 58, y: O + 53 }, 5); return; }
    const gate = { x: O + 56, y: O + 46 }, swords = army.filter((u) => u.type === 'swordsman'), best = swords.length > 6 ? swords : [...swords, ...army.filter((u) => u.type === 'spearman')], horse = army.filter((u) => u.type === 'rajput'), bows = army.filter((u) => u.def.projectile), rest = army.filter((u) => !best.includes(u) && !horse.includes(u) && !bows.includes(u) && !u.def.hero);
    const job = (us, p, slack) => { for (const u of us) { const f = inside.reduce((b, e) => (far(e, u) < (b ? far(b, u) : 12) ? e : b), null); if (f && !u.def.projectile) march(g, [u], f, 1.5); else if (far(u, p) > slack) flee(g, u, p); } };
    const G = gens.find((u) => u.type === 'ratipala'); if (mode === 'trust' && G) { job([...best, ...horse, ...bows], { x: G.x, y: G.y }, 4); job(gens, { x: O + 72, y: O + 49 }, 6); } else { job(best, file.TOP, 3.4); job(bows.slice(0, 12), { x: file.TOP.x + 1, y: file.TOP.y - 2 }, 5); job(horse, T.mine ? file.MINE : gate, 3); job(bows.slice(12), gate, 5); job(gens, T.mine && horse.length < 3 ? file.MINE : { x: gate.x + 4, y: gate.y + 3 }, 6); }
    job(rest, gate, 4); job(army.filter((u) => u.def.hero && u !== H), gate, 5); if (far(H, { x: O + 62, y: O + 53 }) > 3) flee(g, H, { x: O + 62, y: O + 53 });
  },
};
PLAY.ranthambore = withVillage(PLAY.ranthambore, { build: ['barracks', 'range', 'stable'], train: { swordsman: 2, spearman: 3, archer: 2, rajput: 2 }, villagers: 12 }); // opens with a village
PLAY.hinduvat = withVillage(PLAY.hinduvat, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 3 }, villagers: 12 }); // opens with a village
PLAY.stone = withVillage(PLAY.stone, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 3 }, villagers: 12 }); // opens with a village
PLAY.lastgate = withVillage(PLAY.lastgate, { build: ['barracks', 'range', 'stable'], train: { swordsman: 3, spearman: 3, archer: 3 }, villagers: 12 }); // opens with a village
