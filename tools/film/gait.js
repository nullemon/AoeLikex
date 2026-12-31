// The proof that nobody slides: eight men on foot cross green land at full speed (behind) and eight at half speed (in front); the camera stands still.
//   node tools/film/gameplay2/film.cjs ../gait --png --out FOLDER        (60 pictures a second)
module.exports = { battle: 'tarain', seconds: 3.5, before: 0.6, lay: async (K) => {
  K.empty(); K.age(3); K.C = [K.Z / 2, K.Z / 2]; K.clear(-24, 24, -20, 20); K.war();
  const kinds = ['spearman', 'swordsman', 'archer', 'guardsman', 'cholaguard', 'matchlockman', 'mavala', 'spearman'], men = (l0, w0) => kinds.map((t, k) => K.man(t, 0, l0 - (k % 4) * 1.7 - Math.floor(k / 4) * 0.8, w0 + Math.floor(k / 4) * 1.35 + (k % 2) * 0.4));
  const fast = men(1.6, -3.1), slow = men(3.4, 0.5); K.all = { fast, slow }; window.GAIT = K.all;
  K.when(-0.6, () => { K.go([...fast, ...slow], 22); }); K.steps.push(() => { for (const u of slow) if (u.order) u.order.pace = K.g.quick(u) * 0.5; for (const u of fast) if (u.order) u.order.pace = undefined; });
  K.camera([[-1, 3, 2.4, -0.2], [9, 3, 2.4, -0.2]]); K.light = { tone: ['#fff4e0', 0.15] };
  // measured in the running game: while a foot stands, the way of the man against the way that the pictures shown take the foot back under him
  const S = K.R.sprites, log = new Map(), DUTY = { run: 0.31, march: 0.6 };
  K.steps.push((t) => { if (t < 0.4) return; (window.MARKS ||= []).push([fast[0], slow[0]].map((u) => [t, ...K.R.project(u.x, u.y), (S.steps.get(u) || {}).at].map((v) => +(v || 0).toFixed(3)))); for (const u of [...fast, ...slow]) { const m = S.man.units[u.def.art && !S.man.units[u.type] ? u.def.art : u.type], q = S.steps.get(u); let r = log.get(u); if (!r) log.set(u, (r = { x: u.sx, y: u.sy, d: 0, now: [null, null], done: [], way: 0, t0: t })); r.d += Math.hypot((u.sx - r.x) / 64, (u.sy - r.y) / 32) * Math.SQRT2; r.x = u.sx; r.y = u.sy; r.t = t; if (!q || !m.pace) continue;
    const g = q.run ? 'run' : 'march', n = m.anims[g][1], round = n / m.pace[g], f = Math.floor(q.at * n) / n; r.g = g; for (const k of [0, 1]) { const p = (f + k / 2) % 1, on = p < DUTY[g] - 0.001; let c = r.now[k]; if (on && (!c || p < c.p)) c = r.now[k] = { p, d0: r.d, p0: p, way: 0, back: 0 }; else if (on) { if (p > c.p) { c.way = r.d - c.d0; c.back = (p - c.p0) * round; } c.p = p; } else if (c) { if (c.p0 < 0.07 && c.way > 0.1) r.done.push(c); r.now[k] = null; } } } });
  const count = K.count; K.count = () => ({ ...count(), marks: window.MARKS && window.MARKS.length > 150 ? window.MARKS : 0, slip: [...log].map(([u, r]) => { const w = r.done.reduce((a, c) => a + c.way, 0), b = r.done.reduce((a, c) => a + c.back, 0); return `${u.type} ${(r.d / Math.max(0.01, r.t - r.t0)).toFixed(2)} tiles/s ${r.g || 'old'} ${r.done.length} footfalls slip ${w ? ((100 * (w - b)) / w).toFixed(1) : '-'}%`; }) });
  return K.count();
} };
