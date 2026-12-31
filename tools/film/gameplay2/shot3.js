// 3. The storm on the fort (Vajragad beside Purandar), late light. Few men, each band with one task: the ram goes up the road to the gate, two ladders stand at the right wall, five archers before the wood keep the wall busy, a second band comes up the road.
module.exports = { battle: 'purandar1665', seconds: 4, before: 3, lay: async (K) => {
  const { g, R, M } = K, mid = [K.Z / 2, K.Z / 2]; K.C = mid; K.empty(); K.age(4); K.war();
  for (const e of g.ents) if (e.kind === 'building' && K.Q(e)[0] > 16) { e.owner = 1; e.seen = true; } K.gone((e) => e.kind === 'building' && K.Q(e)[0] > 37 && e.type !== 'camp');
  const gate = g.ents.find((e) => e.kind === 'building' && e.def.door && e.owner === 1); K.C = [gate.x, gate.y]; K.face(6); // forward: from the road into the fort; l and w of K.P now count from the gate
  // ---- the land: a road over the saddle to the gate, open ground before it, the wood of the slope left and right of it
  const way = [[-34, 1], [-22, 2.2], [-14, 5.2], [-8.6, 7.4], [-4.6, 5.6], [-1.6, 1.8], [0, 0]], near = (l, w) => { let d = 1e9; for (let k = 1; k < way.length; k++) { const [a, b] = way[k - 1], [c, e] = way[k], t = Math.max(0, Math.min(1, ((l - a) * (c - a) + (w - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2))); d = Math.min(d, Math.hypot(l - a - (c - a) * t, w - b - (e - b) * t)); } return d; };
  const { lift } = await import('/js/ground.js'), seen = (e) => { const [l, w] = K.Q(e); return [l, w - lift(M, e.x, e.y) / 22.6]; }; // where a thing stands in the picture: the slope lifts it
  K.gone((e) => { if (e.kind !== 'node') return false; const [l, w] = seen(e); return near(l, w) < 2.6 || (l > -13 && l < 9 && w > 1 && w < 8.6) || (l > 2 && l < 15 && w > 0 && w < 8.6); });
  { const add = R.addEffect.bind(R); R.addEffect = (e) => add(e.type === 'cloud' ? { ...e, r: e.r * 0.32, life: e.life * 0.6, alpha: 0.55 } : e); } { const F = R.bits.feats, puff = F.puff.bind(F); F.puff = (x, y, o) => puff(x, y, { ...o, size: (o.size ?? 1) * 0.6, alpha: (o.alpha ?? 0.9) * 0.45 }); } K.need = /gate_x/; // the gate falls, and one sees it
  M.land.roads = [...(M.land.roads || []), way.map(([l, w]) => { const [x, y] = K.P(l, w); return [x - (M.off || 0), y - (M.off || 0)]; })]; M.ground = null; R.chunkMap = null; R.wornMap = null;
  for (const e of g.ents) if (e.kind === 'building') g.stand(e, true);
  [[4.2, -3.6], [8.6, -6]].forEach(([l, w]) => K.house('tower', l, w, { owner: 1, r: 1 }));
  K.wild(-14, 16, 7, 17, 0.55);
  // ---- the men; K.T(l, w): l into the fort, w along the wall to the right
  // A man whose way is written down: f(s) gives [l, w, steps up a ladder 0..1, direction]. The game moves him, his feet go with the ground, and on a ladder with the rungs.
  const gait = R.gait.bind(R), looks = R.town.looks.bind(R.town);
  R.gait = (a, e) => { const q = gait(a, e); if (e.rung > 0) { q.d = e.rung * 3.4; q.moved = a.time; q.dir = e.dir; } return q; };
  R.town.looks = (e) => { if (!(e.rung > 0)) return looks(e); const a = Math.min(1, e.rung / 0.82), b = Math.max(0, (e.rung - 0.82) / 0.18), [x, y] = e.lands; return { sx: -23 * a + (x + 23) * b, sy: -76 * a + (y + 76) * b, on: false }; };
  g.climb = (u, dt) => { const [l, w, up, dir] = u.climb.f(window.now); [u.x, u.y] = K.T(l, w); u.rung = up; u.dir = dir; u.path = null; u.animT += dt; g.setAnim(u, 'walk'); };
  const ram = K.man('ram', 0, -7.75, 0, 6), crew = [[-7.2, -2.1], [-9.6, -2.0]].map(([l, w]) => K.man('mavala', 0, l, w));
  crew.forEach((u, k) => { u.climb = { f: (s) => [-4.3 - k * 1.9 + Math.min(s, 2.5 + k * 0.3) * 1.27 + Math.max(0, s - 2.5 - k * 0.3) * 2.6, -2.1 + Math.max(0, s - 2.5 - k * 0.3) * 0.9, 0, 6] }; });
  // Tanaji and four men overtake the ram and are through the gate as it falls: they run from the first picture to the last
  const rush = [[0, 0], [1.1, 0.5], [1.5, -0.55], [2.5, 0.15], [3.2, -0.5]].map(([back, side], k) => { const u = K.man(k ? ['mavala', 'swordsman'][k % 2] : 'tanaji', 0, -14, -2); u.climb = { f: (s) => { const l = -1.1 + (s - 2.7) * 2.6 - back, v = Math.max(0, Math.min(1, (l + 2.5) / 2.6)), w = 2.35 - 1.75 * v * v * (3 - 2 * v) + side * (1 - 0.45 * v); return [l, w, 0, 6]; } }; return u; }), hero = rush[0];
  // two ladders at the right wall, three men to each; every one runs in from the field and climbs without a halt
  const climbers = []; for (const [at, t0] of [[3.6, -1.9], [6.6, -1.2]]) { K.decor('ladder_e', ...K.Q({ x: K.T(at, 6.35)[0], y: K.T(at, 6.35)[1] }));
    for (let k = 0; k < 3; k++) { const step = k % 2 ? 0.7 : -0.3, t = t0 + k * 1.75, side = (k % 2 ? -1 : 1) * 0.5, u = K.man(k % 2 ? 'swordsman' : 'mavala', 0, at, 9, 4); u.lands = [(-0.8 + step) * 32, (-0.8 - step) * 16 - 62]; u.climb = { f: (s) => { const far = Math.max(0, t - s) * 2.6, up = Math.max(0, Math.min(1, (s - t) / 2.5)); return [at + side * Math.min(1, far / 3) - far * 0.35, 6.5 + far * 0.94, up, 4]; }, t }; climbers.push(u); K.each((s) => { if (u.climb && s > t + 2.5) { u.climb = null; u.rung = 0; const [x, y] = K.T(at + step, 5.7); u.x = u.px = x; u.y = u.py = y; K.perch([u], 62); g.cmdAttack([u], W3[at > 5 ? 1 : 0]); u.firm = 1; } }); } }
  // the second band on the road, two by two
  const band = []; { const len = [0]; for (let k = 1; k < way.length; k++) len.push(len[k - 1] + Math.hypot(way[k][0] - way[k - 1][0], way[k][1] - way[k - 1][1])); const on = (d) => { let k = 1; while (k < len.length - 1 && len[k] < d) k++; const f = Math.max(0, Math.min(1, (d - len[k - 1]) / (len[k] - len[k - 1]))), [a, b] = way[k - 1], [c, e] = way[k]; return [a + (c - a) * f, b + (e - b) * f, (c - a) / (len[k] - len[k - 1]), (e - b) / (len[k] - len[k - 1])]; };
    const soft = (d) => { const m = [0, 0, 0, 0]; for (let q = -4; q <= 4; q++) on(d + q * 0.45).forEach((v, n) => { m[n] += v / 9; }); return m; };
    for (let k = 0; k < 10; k++) { const u = K.man(['mavala', 'spearman', 'mavala', 'swordsman'][k % 4], 0, -20 - k, -20), back = Math.floor(k / 2) * 1.15 + K.rnd() * 0.5, side = (k % 2 ? 0.55 : -0.55) + (K.rnd() - 0.5) * 0.4; u.climb = { f: (s) => { const [l, w, a, b] = soft(22.4 + s * 2.45 - back), [x, y] = K.P(l - b * side, w + a * side), [i, j] = K.I({ x, y }), d = Math.atan2(b - a, a + b); return [i, j, 0, ((Math.round(d / (Math.PI / 4)) % 8) + 8) % 8]; } }; band.push(u); } }
  const bow = [[0.9, 6.3], [1.9, 5.3], [3.3, 5.6], [2.3, 6.9], [4.4, 6.6]].map(([l, w]) => { const [i, j] = K.I({ x: K.P(l, w)[0], y: K.P(l, w)[1] }); return K.man('archer', 0, i, j, 6); });
  // ---- those within
  const wall = (t, l, w, dir) => { const u = K.man(t, 1, l, w, dir); return u; }, W1 = [-4.6, -3.5, -2.6, 3.7, 4.7].map((w, k) => wall('archer', -0.34, w, 2)), W2 = [1.6, 5.1, 8.3].map((l) => wall('archer', l - 0.34, 5.66, 0)), W3 = [[3.0], [7.3]].map(([l]) => wall('spearman', l - 0.34, 5.66, 0));
  K.perch([...W1, ...W2, ...W3]); for (const u of W1) u.up = 69; for (const u of [...W2, ...W3]) u.up = 62;
  const guard = [[4.6, -1.4], [5.2, -0.4], [5.8, -1.7], [4.4, 0.6], [6.4, -0.8]].map(([l, w], k) => K.man(k % 2 ? 'spearman' : 'guardsman', 1, l, w, 2));
  K.tough([...rush, ...crew, ...bow, ...climbers, ...band], 30); K.tough([...W1, ...W2, ...W3, ...guard], 30); gate.locked = true; g.stand(gate, true);
  K.when(-9, () => { g.cmdAttack([ram], gate); K.against(bow, [...W1.slice(3), ...W2.slice(0, 1)]); K.against(W1.slice(0, 3), rush); K.against(W1.slice(3), crew); K.against(W2, bow); for (const u of [...W1, ...W2, ...W3, ...bow]) u.firm = 1; });
  K.when(1.62, () => { g.kill(gate, 0); K.hold([ram]); }); K.when(1.9, () => K.against(guard, rush.slice(0, 4))); K.when(3.45, () => { for (const u of rush.slice(0, 3)) u.climb = null; K.against(rush.slice(0, 3), guard); });
  K.camera([[-0.4, 1.86, -3.2, 1.2], [0.5, 1.9, -2.9, 1.2], [1.9, 2.2, -1.0, 0.8], [4.4, 2.75, 1.2, 0.2]]);
  K.light = { tone: ['#ffd3a0', 0.36], sun: [-0.05, 0.05, 1, '#ff8a3a', 0.42], edge: 0.28 };
  return K.count();
} };
