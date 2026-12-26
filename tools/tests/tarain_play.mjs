// The plan "wings" of tarain.mjs as a practice player for slow_hand.cjs: the centre stands, the wings ride round when the lancers have charged; the king is led back when he is badly hurt.
export const GOOD = { tarain: ['wings'] }, BAD = { tarain: ['charge', 'idle'] };
export const PLAY = { tarain(g, mode, me) {
  if (mode === 'idle') return; const K = me.find((u) => u.type === 'prithviraj'), foes = g.ents.filter((e) => !e.dead && !e.fled && e.owner === 1), T = g.task; if (K && K.hp < K.maxHp * 0.55) g.cmdMove([K], 91, 91, false);
  if (mode === 'charge' || (T.stage >= 2 && g.time > T.next - 36)) for (const u of me) if (!u.order && !(u === K && K.hp < K.maxHp * 0.55) && (mode === 'charge' || u.type === 'rajput' || T.stage >= 4)) { let b = null, bd = 1e9; for (const e of foes) { const d = Math.hypot(e.x - u.x, e.y - u.y); if (d < bd) { bd = d; b = e; } } if (b && !(u.def.hero && bd > 9)) g.cmdMove([u], b.x, b.y, true); }
} };
