// The signature scene of the trailer ends in smoke and goes over into this: near on a fort wall full of smoke after a gun's shot, then up to the ordinary view of a player, and the real panel of the game slides in.
module.exports = { battle: 'raichur', river: 'deep', seconds: 5, before: 2.2, panel: true, lay: async (K) => {
  const { g, M, R } = K; K.empty(); K.age(4); K.need = /_a4/; K.C = [197.2, 216.2]; K.face(6); K.war();
  { const N = M.size, T = M.terrain; for (let j = 190; j < 250; j++) for (let i = 172; i < 235; i++) { const k = j * N + i; if (T[k] === 1 && !(i >= 192 && i <= 210 && j >= 199 && j <= 221) && Math.sin(i * 0.7 + j * 0.3) + Math.sin(j * 0.8 - i * 0.4) > -0.9) T[k] = 0; } M.ground = null; R.chunks.clear(); R.lows.clear(); }
  K.gone((e) => (e.kind === 'node' && e.y > 216 && e.y < 234 && e.x > 184 && e.x < 214) || (e.kind === 'building' && e.owner === 0)); K.marks((m) => m.y > 216 && Math.hypot(m.x - 197, m.y - 222) < 16); K.R.drawEmbers = () => {};
  const at = (x, y) => g.ents.find((e) => e.kind === 'building' && !e.dead && e.tx === x && e.ty === y), W = [195, 196, 197, 198].map((x) => at(x, 215)); K.gone((e) => e === at(194, 213) || e === at(195, 210));
  const G = [-8.2, -4.6, -1.0, 2.6].map((w, k) => K.man('siegegun', 0, -8.2 - (k % 2) * 0.5, w)); K.hold(G); for (const u of G) { u.def = Object.assign(Object.create(u.def), { range: 14 }); u.cooldown = 99; }
  const line = K.rows('matchlockman', 0, -5.6, -9, 9, 2, 0.9, 0.85), foot = K.rows(['swordsman', 'spearman', 'guardsman'], 0, -10.4, -4, 16, 4, 0.9, 0.85), ride = K.rows(['rajput', 'horseman'], 0, -10.2, 8.5, 6, 3, 1.5, 1.2), E = [[-11, 13.6], [-13.4, 12], [-14.6, 14.6]].map(([l, w]) => K.man('warelephant', 0, l, w)), hero = K.man('krishnadevaraya', 0, -7.2, 6.4); K.hold([...line, ...foot, ...ride, ...E, hero]);
  const wall = K.onWall(['archer', 'archer', 'matchlockman', 'spearman'], 1, 22, (e) => !W.includes(e) && e.y > 204, 0.34, [68, 64]), D = K.rows(['spearman', 'swordsman', 'guardsman'], 1, 3.6, -1, 9, 3, 0.9, 0.9); K.hold(D);
  const ours = [...G, ...line, ...foot, ...ride, ...E, hero]; K.tough([...ours, ...wall, ...D], 30); for (const u of wall) if (u.def.cls === 'archer') u.def = Object.assign(Object.create(u.def), { range: 15, los: 18 });
  for (const e of g.ents) if (e.kind === 'building' && e.owner === 1 && !W.includes(e)) e.maxHp = e.hp = 1e6;
  K.each((s) => { for (const e of W) if (e && !e.dead) e.hp = e.maxHp * (s < -0.3 ? 1 : 0.45); });
  // the shot falls at -0.35 s, so that the first picture is full of its smoke; the wall comes down in it
  G.slice(0, 2).forEach((u, k) => { K.when(-1.0 + k * 0.1, () => { u.cooldown = 0; if (W[k]) g.cmdAttack([u], W[k]); }); K.when(-0.85 + k * 0.12, () => K.gunsmoke(u, 0.7, 40)); }); [2, 3].forEach((n, k) => { K.when(2.2 + k * 0.35, () => { G[n].cooldown = 0; const t = at(200 + k * 3, 215) || at(199, 215); if (t) g.cmdAttack([G[n]], t); }); K.when(2.32 + k * 0.35, () => K.gunsmoke(G[n], 0.7, 40)); });
  [-0.35, -0.28, -0.2, -0.1].forEach((t, k) => K.when(t, () => { if (W[k] && !W[k].dead) g.kill(W[k], 0); }));
  K.when(0.2, () => { K.against(line, wall); K.against(wall.filter((u) => u.def.cls === 'archer'), line); for (const u of [...line, ...wall]) u.firm = 1; });
  K.when(1.0, () => { K.to([hero], 2.6, -0.6); ride.forEach((u, k) => { u.firm = 0; g.cmdMove([u], ...K.T(2 + (k % 4) * 0.8, -1.4 + (k % 3) * 0.7), true); }); }); K.when(1.3, () => foot.forEach((u, k) => { u.firm = 0; g.cmdMove([u], ...K.T(0.8 - (k >> 3) * 0.7, -1.6 + (k % 8) * 0.45), true); })); K.when(1.6, () => E.forEach((u) => K.go([u], 7, -9))); K.when(1.4, () => K.against(D, [hero, ...ride]));
  // the smoke and dust of the blow, as thick as a wall at second 0, torn open in a second
  const q = (l, w) => K.Q({ x: K.T(l, w)[0], y: K.T(l, w)[1] }); { const [l0, w0] = q(0.4, -0.9); for (let k = 0; k < 150; k++) { const t = -0.9 + 1.1 * K.rnd(), [x, y] = K.P(l0 - 7 + K.rnd() * 14, w0 - 6 + K.rnd() * 15), [l, w] = K.I({ x, y }), z = 2.8 + K.rnd() * 2.6, up = K.rnd() * 50; K.when(t, () => K.smoke(l, w, z, up)); } }
  K.camera([[-1, 3.9, ...q(0.4, -0.9)], [0.7, 3.7, ...q(0.2, -0.9)], [2.9, 1.12, -1.2, 0.8], [3.3, 1.06, -1.2, 0.9], [7, 1.02, -1.2, 0.9]]);
  // what the player has chosen when the panel comes: the Emperor and his riders
  K.chosen = [hero, ...ride]; K.panelAt = 3;
  const L = [{ tone: ['#ffc08a', 0.66], sun: [1.02, -0.05, 1.1, '#ff8430', 0.62], edge: 0.42 }, { tone: ['#fff0d6', 0.4], sun: [1.02, -0.1, 0.9, '#ffd79a', 0.22], edge: 0.16 }], Q = [{ grey: 0.14, deep: 0.5, glow: 0.26, far: [0.24, 4], near: [0.84, 5], mist: ['#ffcf9c', 0.3, 0, 0.6, 1], motes: 0.3 }, { grey: 0.04, deep: 0.3, glow: 0.08, far: [0.02, 1], near: [0.98, 1], mist: ['#ffcf9c', 0, 0, 0.6, 1], motes: 0 }];
  K.light = (s) => K.mix(L[0], L[1], K.ease(s, 1.2, 3.2)); K.air = (s) => K.mix(Q[0], Q[1], K.ease(s, 1.2, 3));
  return { ...K.count(), W: W.map((e) => !!e) };
} };
