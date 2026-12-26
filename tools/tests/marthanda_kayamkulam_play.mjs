// The practice players for Kayamkulam (js/missions/marthanda_kayamkulam.js), used by legend.mjs.
// drill: the horsemen test the walls and ride back; twelve Nairs at a time stand in the yard, three groups; the others stand between the gate and the yard; then everybody north.
// two, one: as drill, but north after two groups, or after one. nodrill: the walls are tested, then north at once. storm: everybody stays under the walls for a minute, then as drill. idle.
import { kayamkulam } from '../../js/missions/marthanda_kayamkulam.js';
export const GOOD = { kayamkulam: ['drill'] }, BAD = { kayamkulam: ['nodrill', 'one', 'two', 'storm', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const go = (g, us, to, fight = false, slack = 3) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > slack + 1.5))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
export const PLAY = {
  kayamkulam(g, mode, me) {
    if (mode === 'idle') return; const T = g.task, P = kayamkulam.places, foes = g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === 1);
    const slow = mode === 'slow'; if (slow) mode = 'drill'; // slow: the good plan by a newcomer with a slow hand: places only, everybody north in one body, no order in a fight (legend.mjs kayamkulam standard slow 1 2 3)
    const K = me.find((u) => u.type === 'marthanda'), men = me.filter((u) => u.type !== 'stockadegun' && u !== K), want = mode === 'two' ? 2 : mode === 'one' ? 1 : mode === 'nodrill' ? 0 : P.GROUPS;
    const press = g.mission.acts(g); if (press.length) g.mission.act(g, press[0].key);
    // ---- the walls
    if (!T.tested) { const party = mode === 'storm' ? men : men.filter((u) => u.type === 'maravar'); go(g, party, P.TEST, false, 2.5); return; }
    if (mode === 'storm' && g.time < T.tested + 55) { go(g, men, P.TEST, false, 2.5); return; }
    // ---- north
    if (T.groups >= want || T.out || !men.some((u) => u.type === 'nair')) { // by the road round the lake, and stand a little before their first line: they come one line after another
      if (slow) { const end = P.ROAD[P.ROAD.length - 1]; go(g, me.filter((u) => u.type !== 'stockadegun'), end, false, 5); return; }
      const end = P.ROAD[P.ROAD.length - 1], line = foes.filter((u) => u.line), there = men.filter((u) => far(u, end) < 14);
      const last = P.ROAD.length - 1, wait = P.ROAD[last - 1], ready = T.out || men.filter((u) => far(u, wait) < 9 || u.way === last).length >= men.length * 0.85; // gather before the field, then forward together
      for (const u of men) { u.way ??= 1; while (u.way < last - (ready ? 0 : 1) && far(u, P.ROAD[u.way]) < 6) u.way++; if (u.order && u.order.t === 'attack') continue; const t = line.filter((v) => far(v, u) < 10).sort((a, b) => far(a, u) - far(b, u))[0]; if (t && far(u, end) < 16) g.cmdAttack([u], t); else go(g, [u], u.way === P.ROAD.length - 1 ? { x: end.x + ((u.id % 9) - 4) * 1.1, y: end.y - (u.type === 'guardmusket' || u.type === 'nairarcher' ? 2.5 : 0) + (u.id % 2) } : P.ROAD[u.way], far(u, end) < 20, 2.5); }
      if (K) go(g, [K], there.length > 8 ? { x: end.x, y: end.y - 5 } : men.length ? P.ROAD[Math.max(0, Math.min(...men.map((u) => u.way)) - 1)] : P.CAMP, false, 3);
      return;
    }
    // ---- the drill, and the watch between the gate and the yard
    const raw = men.filter((u) => u.type === 'nair').sort((a, b) => a.id - b.id), k = T.groups + 1, group = raw.filter((u) => u.drill === k), pick = group.length ? group : raw.slice(0, P.GROUP), rest = men.filter((u) => !pick.includes(u));
    const close = foes.some((u) => u.sally && far(u, P.YARD) < 9);
    for (const u of pick) { if (close && !slow) { const t = foes.filter((v) => far(v, u) < 9)[0]; if (t && (!u.order || u.order.t !== 'attack')) g.cmdAttack([u], t); } else go(g, [u], { x: P.YARD.x + ((u.id % 4) - 1.5) * 1.1, y: P.YARD.y + ((u.id >> 2) % 3 - 1) * 1.1 }, false, 1.2); }
    const out = foes.filter((u) => u.sally), post = { x: (P.SOUTHB.x + P.CAMP.x) / 2, y: P.SOUTHB.y - 6.5 };
    if (out.length) { const t = out.sort((a, b) => far(a, post) - far(b, post))[0]; if (far(t, post) < 16 && !slow) { for (const u of rest) if (!u.order || u.order.t !== 'attack') go(g, [u], t, true, 2); } else go(g, rest, post, false, 4); } else go(g, rest, post, false, 4);
    if (K) go(g, [K], P.CAMP, false, 4);
  },
};
