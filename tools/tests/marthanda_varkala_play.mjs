// The practice player for The Lost Winter (Varkala), used by legend.mjs.
// half: everybody into the fort, then Ramayyan Dalawa with the horsemen and half the foot to the border post, back as soon as the third body of riders is beaten; the powder is led away from grenades.
// careless: as half, but the powder stays where it is. stay: everybody holds the fort. south: everybody goes south. noreturn: half goes south and stays there. idle.
import { varkala } from '../../js/missions/marthanda_varkala.js';
export const GOOD = { varkala: ['half'] }, BAD = { varkala: ['stay', 'south', 'noreturn', 'careless', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const go = (g, us, to, fight = false, slack = 3) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > slack + 1.5))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
export const PLAY = {
  varkala(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, P = varkala.places, foes = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1);
    const all = g.ents.filter((e) => e.kind === 'unit' && !e.dead && e.owner === 0), powder = all.find((u) => u.type === 'powderload'), K = me.find((u) => u.type === 'marthanda');
    const men = me.filter((u) => u.type !== 'stockadegun' && u !== K && u.type !== 'powderload').sort((a, b) => a.id - b.id);
    if (!T.role) { T.role = 1; let n = 0, a = 0; for (const u of men) { if (u.type === 'ramayyan' || u.type === 'maravar') u.half = 1; else if (far(u, P.FORWARD) < 14 && u.type === 'nair' && n < 15) { u.half = 1; n++; } else if (far(u, P.FORWARD) < 14 && u.type === 'nairarcher' && a < 5) { u.half = 1; a++; } } }
    const slow = mode === 'slow'; if (slow) mode = 'half'; // slow: the good plan by a newcomer with a slow hand: places only, no order in a fight (legend.mjs varkala standard slow 1 2 3)
    const split = mode === 'half' || mode === 'noreturn' || mode === 'careless', goes = (u) => (mode === 'south' ? true : split ? u.half : false);
    const southern = men.filter(goes), home = men.filter((u) => !goes(u));
    // the powder: away from the grenades, to the middle of the fort
    if (powder && mode !== 'stay' && mode !== 'careless' && foes.some((u) => u.type === 'dutchgrenadier')) go(g, [powder], { x: P.HEART.x + 1, y: P.HEART.y + 0.5 }, false, 1.5);
    // the southern half
    const done = T.south && (mode === 'half' || mode === 'careless' || mode === 'south');
    if (g.time < 34 || done) home.push(...southern); else {
      const riders = foes.filter((u) => u.rider), near = riders.filter((u) => far(u, P.POST) < 16);
      if (near.length && !slow) { const t = near[0]; go(g, southern, t, true, 2); } else go(g, southern, { x: P.POST.x, y: P.POST.y + 2 }, false, 5);
    }
    // the fort: behind the gate that is attacked; out through the gate at those who shoot at the fence
    const storm = foes.filter((u) => u.side), nearN = storm.filter((u) => far(u, P.NGATE) < 13 || (P.within(u) && u.side === 'n')), nearS = storm.filter((u) => far(u, P.SGATE) < 13 || (P.within(u) && u.side === 's'));
    if (slow) { go(g, home, P.HEART, false, 4); return; }
    const foot = home.filter((u) => u.type !== 'nairarcher'), bows = home.filter((u) => u.type === 'nairarcher');
    const inN = { x: P.NGATE.x, y: P.NGATE.y - 3.5 }, inS = { x: P.SGATE.x, y: P.SGATE.y + 3.5 };
    const share = nearN.length + nearS.length ? nearS.length / (nearN.length + nearS.length) : 0;
    foot.forEach((u, k) => { const s = k < Math.round(foot.length * share), list = s ? nearS : nearN, at = s ? inS : inN, t = list.filter((v) => far(v, at) < 14).sort((a, b) => far(a, u) - far(b, u))[0]; if (t) { if (!u.order || u.order.t !== 'attack') g.cmdAttack([u], t); } else go(g, [u], at, false, 3.5); });
    bows.forEach((u, k) => { const s = k < Math.round(bows.length * share), at = s ? { x: inS.x - 3, y: inS.y + 1.5 } : { x: inN.x - 3, y: inN.y - 1.5 }; if (!u.order || u.order.t !== 'attack') go(g, [u], at, false, 3.5); });
  },
};
