// The practice player for A Jar of Water (js/missions/rajendra_ganges.js), used by chola.mjs.
// ganges: round (out by the long road through the hills, home by the short one, grain bought, never faster than the carts), short (the short road both ways, through every army), same (the long road both ways),
// once (as round, but the grain of the first village is taken: must hurt, not lose), take (as round, but the grain is taken), ahead (as round, but the soldiers do not wait for the carts), hungry (as round, but no village is asked), idle.
import * as file from '../../js/missions/rajendra_ganges.js';
export const GOOD = { ganges: ['round'] }, BAD = { ganges: ['short', 'same', 'take', 'ahead', 'hungry', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const move = (g, us, to, fight, slack = 3) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || (fight && u.order.t === 'attack' ? false : Math.hypot((u.order.x ?? 1e9) - to.x, (u.order.y ?? 1e9) - to.y) > 2.5))); if (w.length) g.cmdMove(w, to.x, to.y, fight); };
const P = file.ganges.places, C = P.ROADS.coast, F = P.ROADS.forest, at = (list, p) => list.reduce((b, q, k) => (far(q, p) < far(list[b], p) ? k : b), 0), fork = at(C, P.FORK);
const OUT = { coast: [...C.slice(1), P.BANKS[0]], forest: [...C.slice(1, fork + 1), ...F.slice(1), P.BANKS[1]] }, side = { x: F[F.length - 1].x + 8, y: F[F.length - 1].y + 14 };
const HOME = { coast: [...C.slice(0, -2).reverse(), P.CAMP], forest: [...F.slice(0, -1).reverse(), ...C.slice(0, fork).reverse(), P.CAMP] };
export const PLAY = {
  ganges(g, mode, me) {
    if (mode === 'idle' || !me.length) return; const T = g.task, A = me.find((u) => u.type === 'araiyan'), body = me.filter((u) => u !== A && u.type !== 'rajendra'), jar = g.ents.find((e) => e.cart === 0 && !e.dead); if (!A || !jar) return;
    const out = mode === 'short' ? 'coast' : 'forest', back = mode === 'short' || mode === 'same' ? out : 'coast', B = (T.bot ??= { leg: 0, home: 0 });
    let list = OUT[out]; if (T.full) { if (!B.home) { B.home = 1; B.leg = 0; } list = back === out ? HOME[back] : [side, { x: side.x + 13, y: side.y + 1 }, ...HOME.coast.slice(1)]; }
    while (B.leg < list.length - 1 && far(A, list[B.leg]) < 4.5) B.leg++; const to = list[B.leg];
    if (mode !== 'hungry' && g.mission.village(g, A) >= 0 && (T.grain < 75 || T.full)) { if (mode === 'take' || (mode === 'once' && !T.taken)) g.mission.act(g, 'take'); else if (T.coins) g.mission.act(g, 'buy'); }
    const foes = men(g, 1).filter((u) => far(u, jar) < 11), carts = g.ents.filter((e) => e.cart !== undefined && !e.dead), last = carts[carts.length - 1];
    if (foes.length && mode !== 'ahead') { move(g, [A], jar, false, 2.5); const near = foes.sort((a, b) => far(a, jar) - far(b, jar))[0]; const guards = body.filter((u, k) => k % 4 === 0), rest = body.filter((u, k) => k % 4); move(g, guards, jar, true, 3); move(g, rest, near, true, 2); return; } // the carts first
    const lag = far(last, A) > 8 || body.filter((u) => far(u, A) > 9).length > body.length * 0.3;
    if (mode === 'ahead') { move(g, [A, ...body], to, true, 3); return; }
    if (lag) { move(g, body, A, true, 4); return; }
    move(g, [A], to, false, 2); move(g, body, { x: A.x + (to.x - A.x) * 0.35, y: A.y + (to.y - A.y) * 0.35 }, true, 3.5);
  },
};
