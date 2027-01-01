// 6. Noon: the market square of old Delhi, inside the red wall.
module.exports = { battle: 'delhi', seconds: 7.4, before: 5, lay: async (K) => {
  const { g } = K; K.empty(); K.noBeasts(); K.C = [K.M.off + 5, K.M.off + 53.4]; K.C = K.P(-2.4, -5.2); K.look(2.8, -0.4, -1.6); K.gone((e) => e.type === 'barracks' || e.type === 'cannon');
  const B = [], put = (t, l, w, look) => { const b = K.house(t, l, w, { r: 2, look, owner: 1 }); if (b) B.push(b); return b; };
  put('market', -3.6, -6.6); put('house', 3.4, -7.4, 1);
  K.decors([['wares1', -3.4, 1.6], ['wares2', -1.6, 3.4], ['wares3', 1.4, 3.8], ['wares1', 3.6, 2.2], ['wares2', 5.2, 0.8], ['wares3', -5, 3.6], ['wares1', -2.8, 5.2], ['wares2', 2.8, 5.4], ['wares1', 6.6, 3.6], ['wares3', 5.6, 5.4], ['pots', 0, 1.6], ['cart', 5.6, 1.6]].map(([n, l, w]) => [n, l - 1.6, w - 3.6]));
  const st = (l, w, d, c, rest, t = 'villager') => K.stand(t, l - 1.6, w - 3.6, d, 'idle', { cloth: c, rest }); // who sells sits behind the goods
  [[-3.9, 0.9, 1, 10, 3], [-2.2, 2.7, 1, 13, 3, 'villagerw'], [0.9, 3, 1, 11, 3], [3.2, 1.4, 1, 14, 3, 'villagerw'], [4.8, 0, 1, 12, 3], [-5.6, 2.8, 1, 15, 3], [-3.3, 4.5, 1, 12, 3, 'villagerw'], [2.3, 4.7, 1, 15, 3], [6.1, 2.8, 1, 10, 3], [5.1, 4.6, 1, 13, 3, 'villagerw']].forEach((q) => st(...q));
  [[-2.6, 2.2, 3, 14, '', 'villagerw'], [-0.9, 4.2, 4, 11, 2], [2, 4.4, 4, 12, '', 'villagerw'], [4.2, 2.9, 4, 10, 2], [5.9, 1.4, 4, 13, ''], [-4.3, 4.4, 4, 13, ''], [3.6, 6.2, 4, 14, '', 'villagerw'], [7.2, 4.2, 4, 11, '', 'villagerw']].forEach((q) => st(...q));
  const lanes = [[[4, -5], [0, -1.6], [-4, 2.6], [-7.4, 6.2]], [[-3.6, -2.6], [-1, -4.2], [2, -3.2], [2.8, -0.6], [0.4, 1.9], [-2.8, 1], [-3.6, -2.4]], [[-6.6, 6.6], [-3.4, 3], [0.6, 2.4], [2.8, -1.4], [3.2, -5]], [[-0.6, -9], [-1, -5], [1, -3.2], [2.8, 0], [0, 3], [-5, 5]], [[-3, 7], [-3, 3.4], [-1.8, 0.9], [-1.8, -3.2], [0, -4.8]]];
  let n = 0; for (const [k, L] of lanes.entries()) for (let d = 1; d < 22; d += 2.4) K.walk(n % 3 ? 'villager' : 'villagerw', k % 2 ? L : L.map((p) => [p[0] + (n % 3) * 0.3, p[1] + (n % 4) * 0.2]), 0.62 + (n % 4) * 0.05, { cloth: 10 + (n * 5) % 6, d, calm: true, ...(n % 4 === 1 ? { load: 'food' } : n % 4 === 3 ? { pot: true } : {}) }), n++;
  K.beast('cow', -4.6, 4.6, 7, 'stand', { sheet: 'cow_c' }); K.flock('parakeet', 7, 14, -2, -1, 0.1, { when: 2.4, h: 2.7, up: 3, wide: 2.5 });
  K.hour = () => ({ gain: '#1c1b18', tone: '#fffaf2', deep: 0.26 }); K.glide(TALL ? [[0, 1, -40, -60], [7.4, 1.1, 0, 0]] : [[0, 1.22, 0, 0], [7.4, 1, -140, -60]]);
  return { put: B.map((e) => [e.type, ...K.Q(e).map(Math.round)]), all: g.ents.filter((e) => e.kind === 'building' && !e.def.line).map((e) => [e.type, ...K.Q(e).map((n) => +n.toFixed(1))]).filter((q) => Math.abs(q[1]) < 15 && Math.abs(q[2]) < 16).join(' ') };
} };
