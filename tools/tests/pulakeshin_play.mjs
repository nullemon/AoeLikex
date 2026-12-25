// The practice player for the campaign of Pulakeshin, used by pulakeshin.mjs and pulakeshin_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
// narmada: watch (pickets stay, the reserve goes where a picket has seen a real column), chase (the reserve rides after every new dust, true or not), first (to the first dust of every attack, and there it stays), river (everybody at the middle ford),
// vatapi: hold (some men on each hill, the reserve where they come, after dark by the southern hill to the camp), road (the same, but after dark straight down the road), sleep (the same, but nobody goes out at night),
// town (everybody in the town), plain (everybody to the camp at once), idle.
// split (the reserve shared among the passes for good), one (everybody at the middle pass), idle.
import * as file from '../../js/missions/pulakeshin.js';
export const GOOD = { narmada: ['watch'], vatapi: ['hold'] }, BAD = { narmada: ['chase', 'first', 'river', 'split', 'one', 'idle'], vatapi: ['road', 'sleep', 'town', 'plain', 'idle'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (far(u, to) > slack && (!u.order || (u.order.t !== 'attack' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 4))) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6) g.cmdMove([u], to.x, to.y, false); };
export const PLAY = {
  narmada(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'pulakeshin'), W = file.PASSES; if (mode === 'idle' || !P) return;
    const rest = me.filter((u) => u.picket === undefined && u.type !== 'elephant'), foes = men(g, 1).filter((u) => !u.trick), plain = { x: W[1].low.x + 8, y: W[1].low.y + 8 };
    if (P.hp < P.maxHp * 0.5) P.weak = 1; else if (P.hp > P.maxHp * 0.8) P.weak = 0; if (P.weak) { flee(g, P, W[1].ford); rest.splice(rest.indexOf(P), 1); }
    if (mode === 'river') { march(g, me, W[1].ford, 6); return; }
    if (mode === 'one') { march(g, me, W[1].low, 6); return; }
    if (mode === 'split') { rest.forEach((u) => march(g, [u], W[u.id % 3].low, 5)); return; }
    if (mode === 'chase' || mode === 'first') { const all = T.dust.filter((d) => d.told).sort((a, b) => a.from - b.from), q = all[mode === 'first' ? 0 : all.length - 1]; if (q && (mode !== 'first' || T.gone !== T.day)) { T.go = q.pass; T.gone = T.day; } if (T.go !== undefined) march(g, rest, W[T.go].pass); return; }
    const real = T.dust.filter((d) => d.seen && Object.values(d.men).reduce((s, n) => s + n, 0) > 5).sort((a, b) => a.at - b.at)[0], f = nearest(P, foes);
    const low = foes.filter((u) => u.leg > 0), l = nearest(P, low); // those who are through go first
    march(g, me.filter((u) => u.type === 'elephant'), l || plain, 4);
    if (f && far(f, P) < 9 && rest.includes(P) && rest.filter((u) => u !== P && far(u, f) < 5).length < 5) { const L = Math.max(0.1, far(f, P)); g.cmdMove([P], P.x + ((P.x - f.x) / L) * 5, P.y + ((P.y - f.y) / L) * 5, false); rest.splice(rest.indexOf(P), 1); } // the king does not ride ahead of his men
    march(g, rest, l || (f && W[f.pass].pass) || (real && W[real.pass].pass) || plain, l ? 1 : 5);
  },
  vatapi(g, mode, me) {
    const T = g.task, P = me.find((u) => u.type === 'pulakeshin'), H = file.HILLS, home = file.TOWN, dark = g.time > 352; if (mode === 'idle' || !P) return;
    if (mode === 'plain') { march(g, me, file.CAMP, 3); return; }
    if (mode === 'town') { march(g, me, home, 6); return; }
    if (P.hp < P.maxHp * 0.45) P.weak = 1; else if (P.hp > P.maxHp * 0.75) P.weak = 0;
    for (const u of me) if (u.hill === undefined) u.hill = [0, 1].find((k) => far(u, H[k].top) < 6) ?? 2;
    const rest = me.filter((u) => u.hill === 2 && !(u === P && P.weak)), foes = men(g, 1).filter((u) => !u.camp && !u.watch); if (P.weak) flee(g, P, { x: home.x + 4, y: home.y - 5 });
    if (dark && mode !== 'sleep') {
      const all = me.filter((u) => !(u === P && P.weak)); if (mode === 'road') { march(g, all, file.CAMP, 2); return; }
      if (!T.gather) T.gather = 1; if (T.gather === 1) { for (const u of all) if (far(u, H[1].foot) > 5) flee(g, u, H[1].foot); if (all.filter((u) => far(u, H[1].foot) < 7).length > all.length * 0.8 || g.time > 415) T.gather = 2; return; }
      const G = men(g, 1).find((u) => u.type === 'paranjothi'); all.forEach((u) => (u === P && all.filter((o) => far(o, file.CAMP) < 9).length < 9 ? march(g, [u], H[1].foot, 4) : far(u, file.CAMP) < 9 && G && u.def.cls !== 'archer' && (!u.order || u.order.id !== G.id) ? g.cmdAttack([u], G) : march(g, [u], file.CAMP, 3))); return;
    }
    for (const k of [0, 1]) march(g, me.filter((u) => u.hill === k), H[k].top, 4);
    const close = [...foes].sort((a, b) => Math.min(far(a, home), far(a, H[0].top), far(a, H[1].top)) - Math.min(far(b, home), far(b, H[0].top), far(b, H[1].top)))[0];
    if (!close) march(g, rest, home, 5); else march(g, rest, [home, H[0].top, H[1].top].sort((a, b) => far(close, a) - far(close, b))[0], 4);
  },
};
