// 2a. THE WALL: the great gun looks into our eyes, its crew round it, the ranks waiting behind it.
module.exports = { battle: 'raichur', seconds: 1.44, before: 1.5, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.C = [205.5, 238.5]; K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 9 && w > -13 && w < 13; }); K.war(); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 9 && Math.abs(w) < 14; }); K.wild(-12, 12, -20, 14, 0.2);
  const G = K.one('siegegun', 0, [[-0.15, 0.6]], 0, { look: 1 }); K.gun = G;
  const T = ['swordsman', 'spearman', 'matchlockman', 'spearman', 'swordsman']; for (let r = 0; r < 7; r++) for (let k = 0; k < 9; k++) { const l = (k - 4) * 0.86 + (r % 2) * 0.43 + (K.rnd() - 0.5) * 0.2, w = -3.6 - r * 1.75 + (K.rnd() - 0.5) * 0.5; K.one(T[(r * 2 + (k > 4)) % 5], 0, [[l, w]], 0, { look: 1 }); }
  for (const [n, l, w] of [['tuft1', -3, 4.6], ['tuft2', 2.6, 5.4], ['stoneheap', 3.1, 3.2], ['shrub', -2.9, 7.4], ['fern', 2.2, 8.2], ['rocks1', -0.8, 9.2]]) K.decor(n, l, w);
  K.camera([[-1, 6.2, 0.05, -0.05], [1.6, 7.4, -0.05, -0.2]]);
  // ---- the match goes to the powder; sparks; then the fire comes straight at us until nothing else is left
  const FIRE = 1.2; K.told = { fire: FIRE }; K.when(FIRE - 0.27, () => { G.way.before = G.way.end = 'attack'; g.setAnim(G, 'attack'); }); K.shocks.push([FIRE, 26]); const r = window.mk(5), SP = Array.from({ length: 70 }, () => [0.45 + r() * 0.85, r() * 6.28, 0.4 + r(), r()]);
  K.lamps = (c, wide, high, s) => { const k = wide / 1080, z = K.R.cam.zoom * k, [fx, fy] = K.R.project(G.x, G.y), at = (x, y) => [fx * k + x * z, fy * k + y * z], q = Math.max(0, Math.min(1, (s - 0.3) / 0.6)), [ex, ey] = at(16 - 15 * q, -52 - 10 * q); c.globalCompositeOperation = 'screen';
    const glow = (x, y, rad, a, list) => { const f = c.createRadialGradient(x, y, 0, x, y, rad); list.forEach(([p, col]) => f.addColorStop(p, col)); c.globalAlpha = Math.min(1, a); c.fillStyle = f; c.fillRect(0, 0, wide, high); };
    const hot = s > 0.85 ? 1 + (s - 0.85) * 5 : 1; glow(ex, ey, (7 + 2 * Math.sin(s * 60)) * z * hot, 1, [[0, '#fff6d0'], [0.25, '#ffb040'], [1, 'rgba(120,30,0,0)']]);
    for (const [t, a, v, e] of SP) { const u = s - t * (0.55 + 0.45 * 1); if (u < 0 || u > 0.35 || t < 0.5) continue; c.globalAlpha = 1 - u / 0.35; c.fillStyle = e > 0.5 ? '#ffe9a0' : '#ffae3a'; c.beginPath(); c.arc(ex + Math.cos(a) * v * 34 * u * z, ey + (Math.sin(a) * v * 26 * u - 22 * u + 90 * u * u) * z, (0.5 + e * 0.5) * z, 0, 7); c.fill(); }
    const u = s - FIRE; if (u >= 0) { const [mx, my] = at(0, -6), n = Math.min(1, u / 0.2), R2 = (30 + 420 * n ** 1.5) * z; glow(mx, my, R2, 1, [[0, '#ffffff'], [0.35 + 0.35 * n, '#fff3c0'], [0.7 + 0.15 * n, 'rgba(255,160,50,.9)'], [1, 'rgba(160,50,0,0)']]); c.globalCompositeOperation = 'source-over'; c.globalAlpha = Math.max(0, (n - 0.45) / 0.55) ** 1.2; c.fillStyle = '#fff6dc'; c.fillRect(0, 0, wide, high); } };
  K.light = { tone: ['#ffcf98', 0.6], sun: [-0.05, 0, 1.4, '#ff9a3a', 0.42], edge: 0.42 };
  return K.count();
} };
