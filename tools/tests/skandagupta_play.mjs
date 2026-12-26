// The practice player for the campaign of Samrat Skandagupta, used by pulakeshin.mjs.
// bareearth: fires (the prince goes from fire to fire with whoever he has, wakes the elephant drivers on the way, keeps away from the fire that is not his, and attacks the camp at first light),
//   half (only the four nearest fires, then the camp at first light), rush (straight at the camp with the six he has), late (all fires, but he waits until the camp has slept it off), moth (to the nearest light, whoever sits there), idle.
// granaries: every plan but idle sends the villagers to the rice fields and trains horsemen, archers and spearmen as the stores allow. carts (two bodies of horsemen stand at one storehouse after another until its carts are loaded and ride home beside them; everybody else waits inside the walls),
//   chase (the whole army after the nearest riders), hold (a fifth of the army at every storehouse, and nobody goes with the carts), untrained (the good plan, but the villagers stand idle and nobody is trained), idle.
import * as file from '../../js/missions/skandagupta.js';
export const GOOD = { bareearth: ['fires'], granaries: ['carts'] }, BAD = { bareearth: ['half', 'rush', 'late', 'moth', 'idle'], granaries: ['chase', 'hold', 'untrained', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const flee = (g, us, to, slack = 2) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 3)); if (w.length) g.cmdMove(w, to.x, to.y, false); };
const march = (g, us, to, slack = 4) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))); if (w.length) g.cmdMove(w, to.x, to.y, true); };
const mid = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
export const PLAY = {
  bareearth(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, K = me.find((u) => u.type === 'skandaprince'), body = me.filter((u) => u !== K), here = body.length ? mid(body) : K; if (!K) return;
    const storm = () => { march(g, body, file.CAMP, 5); K.weak = K.hp < K.maxHp * (K.weak ? 0.8 : 0.5); const L = Math.max(1, far(here, file.CAMP)), back = { x: here.x + ((here.x - file.CAMP.x) / L) * (K.weak ? 14 : 5), y: here.y + ((here.y - file.CAMP.y) / L) * (K.weak ? 14 : 5) }; flee(g, [K], back, 3); };
    if (mode === 'rush') return storm();
    const F = file.FIRES, stops = mode === 'moth' ? [0, 6, 'picket', 5, 7, 1, 2, 3, 4] : mode === 'half' ? [0, 6, 5, 7] : [0, 1, 2, 'tusk', 3, 4, 5, 6, 7], todo = stops.find((k) => (k === 'tusk' ? !T.tusk : k === 'picket' ? g.ents.some((u) => u.picket && !u.dead && !u.fled) : !T.fire[k]));
    const wake = (g.task.dawn ?? file.DAWN) + file.WAKE[g.difficulty];
    if (todo === undefined || (mode !== 'late' && g.time > wake - 95)) { if (mode === 'late' && !T.woke) return march(g, body, here, 6); if (g.time < (g.task.dawn ?? file.DAWN) - 25 && mode !== 'moth') return march(g, body, here, 6); return storm(); }
    const to = todo === 'tusk' ? file.TUSKERS : todo === 'picket' ? file.PICKET : F[todo].at;
    const slow = body.filter((u) => far(u, here) > 10).length > body.length * 0.25; if (slow && far(here, to) > 9) { march(g, body, here, 4); flee(g, [K], here, 3); return; }
    march(g, body, to, 4); const fight = men(g, 1).some((u) => far(u, K) < 8); if (far(here, to) < 9 && !fight) flee(g, [K], to, 1.2); else flee(g, [K], here, 3);
  },
  granaries(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, K = me.find((u) => u.type === 'skandagupta'), V = file.VILLAGES, foes = men(g, 1), store = (k) => { const b = g.byId.get(T.store[k]); return b && !b.dead; }, cart = (k) => g.ents.find((c) => c.type === 'supplycart' && c.grain === k && !c.dead && !c.parked);
    if (mode !== 'untrained') { // the town works and trains: every idle villager to a rice field of his own, and a soldier in each house of arms whenever the stores allow it
      const hands = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0 && e.type === 'villager'), farms = g.ents.filter((e) => e.kind === 'building' && !e.dead && e.owner === 0 && e.type === 'farm' && e.village === undefined).sort((a, b) => a.id - b.id);
      hands.sort((a, b) => a.id - b.id).forEach((v, n) => { if (!v.order && farms.length) g.cmdGather([v], farms[n % farms.length]); });
      for (const [house, type] of [['stable', 'horseman'], ['range', 'archer'], ['barracks', 'spearman']]) { const b = g.ents.find((e) => e.kind === 'building' && !e.dead && e.owner === 0 && e.type === house); if (b && b.queue.length < 2) g.cmdTrain(b, type); }
    }
    const army = me.filter((u) => u !== K && u.type !== 'supplycart' && u.type !== 'villager'), horse = army.filter((u) => u.type === 'horseman').sort((a, b) => a.id - b.id), foot = army.filter((u) => u.type !== 'horseman');
    if (mode === 'chase') { if (K) flee(g, [K], file.FORT, 4); const here = army.length ? mid(army) : file.FORT, foe = foes.sort((a, b) => far(a, here) - far(b, here))[0]; if (foe) march(g, army, foe, 3); return; }
    if (K) flee(g, [K], file.YARD, 4);
    if (mode === 'hold') { army.sort((a, b) => a.id - b.id).forEach((u, n) => { const k = n % 5; u.keep = k; }); for (let k = 0; k < 5; k++) march(g, army.filter((u) => u.keep === k), V[k].at, 4); return; }
    const inside = (u) => Math.abs(u.x - file.FORT.x) < 10 && Math.abs(u.y - file.FORT.y) < 9, hold = (us) => { const near = foes.filter(inside).sort((a, b) => far(a, file.GREAT) - far(b, file.GREAT))[0]; if (near) march(g, us, near, 2); else flee(g, us.filter((u) => far(u, file.FORT) > 7), { x: file.FORT.x - 1, y: file.FORT.y }, 5); }; // nobody goes out after them: whoever comes in is met
    const plans = [[1, 3], [2, 4]], size = (n) => army.filter((v) => v.grp === n).length; for (const u of army) u.grp ??= g.time < 3 ? (u.type === 'horseman' ? 0 : u.type === 'spearman' ? 1 : 2) : u.type === 'horseman' ? (size(0) <= size(1) ? 0 : 1) : 2; // the horsemen of the guard ride to one storehouse and its spearmen march to another, at once; every horseman from the stable joins the smaller body; all the others who are trained wait inside the walls
    hold(army.filter((u) => u.grp === 2));
    plans.forEach((list, n) => {
      const us = army.filter((u) => u.grp === n); if (!us.length) return; const k = list.find((q) => (T.s[q] < 2 && store(q)) || (T.s[q] === 2 && cart(q)));
      if (k === undefined || T.last) return hold(us);
      if (T.s[k] < 2) return flee(g, us, V[k].at, 3.5);
      const c = cart(k), L = Math.max(1, far(c, file.YARD)), ahead = { x: c.x - ((file.YARD.x - c.x) / L) * 3, y: c.y - ((file.YARD.y - c.y) / L) * 3 } /* behind it, so that nobody stands in its way */; if (foes.some((u) => far(u, c) < 7)) march(g, us, ahead, 3); else flee(g, us, ahead, 3);
    });
  },
};
