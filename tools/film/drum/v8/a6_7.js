// A great gun fires and the wall of a fort comes down. Raichur, grey noon; seen from behind the guns.
module.exports = { battle: 'raichur', river: 'deep', seconds: 1.5, before: 2.2, lay: async (K) => {
  const { g, M, R } = K; K.empty(); K.age(4); K.need = /_a4/; K.C = [197.2, 216.2]; K.face(6); K.war();
  { const N = M.size, T = M.terrain; for (let j = 190; j < 250; j++) for (let i = 172; i < 235; i++) { const k = j * N + i; if (T[k] === 1 && !(i >= 192 && i <= 210 && j >= 199 && j <= 221) && Math.sin(i * 0.7 + j * 0.3) + Math.sin(j * 0.8 - i * 0.4) > -0.9) T[k] = 0; } M.ground = null; R.chunks.clear(); R.lows.clear(); }
  K.gone((e) => (e.kind === 'node' && e.y > 216 && e.y < 234 && e.x > 184 && e.x < 214) || (e.kind === 'building' && e.owner === 0)); K.marks((m) => m.y > 216 && Math.hypot(m.x - 197, m.y - 222) < 16); R.drawEmbers = () => {};
  const at = (x, y) => g.ents.find((e) => e.kind === 'building' && !e.dead && e.tx === x && e.ty === y), W = [194, 195, 196, 197, 198, 199].map((x) => at(x, 215)).filter((e) => e && e.type === 'wall');
  const G = [-4.4, -0.7, 3.2].map((w, k) => K.man('siegegun', 0, -6.2 - (k % 2) * 0.5, w)); K.hold(G); for (const u of G) { u.def = Object.assign(Object.create(u.def), { range: 14 }); u.cooldown = 99; }
  Object.defineProperty(G[0], 'dir', { get: () => 7, set() {}, configurable: true, enumerable: true }); // it is aimed already
  const line = K.rows('matchlockman', 0, -4.6, 7.4, 7, 2, 0.9, 0.85), crew = [[-7.6, -2.9], [-7.9, -5.6], [-7.7, 1], [-8, 4.6], [-6.4, -2.6], [-7, 1.7]].map(([l, w]) => K.man('matchlockman', 0, l, w)), foot = K.rows(['swordsman', 'spearman'], 0, -9.6, 0, 14, 3, 0.9, 0.85); K.hold([...line, ...crew, ...foot]);
  const wall = K.onWall(['archer', 'archer', 'spearman'], 1, 20, (e) => e.y > 204, 0.34, [68, 64]), D = K.rows(['spearman', 'swordsman'], 1, 3.2, -1, 8, 2, 0.9, 0.9); K.hold(D); K.tough([...G, ...line, ...foot, ...crew, ...D], 30);
  for (const e of g.ents) if (e.kind === 'building' && e.owner === 1 && !W.includes(e)) e.maxHp = e.hp = 1e6; K.each((s) => { for (const e of W) if (!e.dead) e.hp = e.maxHp * (s < 0.5 ? 1 : 0.4); });
  G.slice(0, 2).forEach((u, k) => { K.when(0.02 + k * 0.1, () => { u.cooldown = 0; const t = at(196 + k, 215); if (t) g.cmdAttack([u], t); }); K.when(0.14 + k * 0.12, () => K.gunsmoke(u, 0.3, 40)); });
  const mid = 196; W.forEach((e, k) => K.when(0.5 + Math.abs(e.tx - mid) * 0.07, () => { if (!e.dead) { for (const u of wall) if (!u.dead && Math.hypot(u.x - e.x, u.y - e.y) < 1) { u.up = 0; g.kill(u, 0); } g.kill(e, 0); } }));
  const q = (l, w) => K.Q({ x: K.T(l, w)[0], y: K.T(l, w)[1] }); K.camera([[-1, 2.9, ...q(-2.4, -1.8)], [2.6, 3.3, ...q(-0.9, -1.4)]]);
  K.light = { tone: ['#f4dcc0', 0.6], sun: [0.05, -0.1, 1, '#ffb878', 0.34], edge: 0.4 }; K.air = { grey: 0.28, deep: 0.6, glow: 0.22, far: [0.16, 4], near: [0.86, 5], mist: [['#e4d4c4', 0.2, 0, 0.5, 1]], motes: 0.15 };
  return { ...K.count(), W: W.length };
} };
