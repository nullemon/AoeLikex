// 1. The first 1.2 seconds stand behind the tearing cloth of the shadow theatre (docs/next-work-31-gameplay.md); then straight in: the King of Kalinga on his war elephant in the middle of the picture wades to the right through the ford, water at every step, three more behind him.
// Few men, each group ONE deed: four elephants come out of the river and stride through a line of spears; riders sweep round its near flank; archers beyond the bend loose together. Kalinga, golden morning: the river's bend, the road that leads on from the ford, the wood, the town.
module.exports = { battle: 'kalinga', seconds: 5.2, before: 1, lay: async (K) => {
  const { g } = K; K.empty(); K.age(3); K.C = K.P(-38.7, 4);  K.war(); K.clear(4, 9, -12, 14); K.clear(8.9, 11, -5.5, 15); K.clear(10.9, 24, -3.4, 15); for (const [l, w] of [[15.4, -5.6], [18.4, -6.4], [17, -8.8], [13.6, -8.6]]) K.house('house', l, w, { owner: 1, r: 2 }); K.clear(-9, -3, -7, 8);
  // They wade: the water stands over the feet, rings run outwards from every step, drops fly. Painted over the finished picture, only where the land is a ford.
  const WATER = (K, U) => { const rings = [], drops = [], was = new Map(), seen = new Map(), rnd = mk(77), ford = (x, y) => K.floor(x, y) === 3 || K.g.map.terrain[K.g.map.idx(Math.floor(x), Math.floor(y))] === 3;
    K.each((s) => { for (const u of U) { if (u.dead) continue; const q = was.get(u) || { x: u.x, y: u.y, d: rnd() * 0.5, n: 0 }; was.set(u, q); q.d += Math.hypot(u.x - q.x, u.y - q.y); q.x = u.x; q.y = u.y; const big = u.def.cls === 'elephant'; if (q.d < (big ? 0.46 : 0.4)) continue; q.d = 0; q.n++;
      const [l, w] = K.I(u), a = big ? (q.n % 2 ? 0.52 : -0.42) : 0.05, b = big ? (q.n % 4 > 1 ? 0.3 : -0.3) : 0, [x, y] = K.T(l + a, w + b); if (!ford(x, y)) continue; rings.push({ x, y, t: s, r: big ? 1 : 0.5 }); for (let k = 0; k < (big ? 26 : 7); k++) { const v = rnd() * 6.28, f = (big ? 34 : 15) * (0.3 + rnd()); drops.push({ x, y, t: s, vx: Math.cos(v) * f + (big ? 9 : 4), vy: Math.sin(v) * f * 0.4, up: (big ? 62 : 34) * (0.45 + rnd() * 0.75), r: (big ? 1 : 0.8) * (0.2 + rnd() * 0.45) }); } } });
    K.lamps = (c, W, H, s) => { const R = K.R, z = R.cam.zoom * W / 1920, at = (x, y) => R.project(x, y).map((v) => v * W / 1920); c.globalCompositeOperation = 'source-over';
      for (const u of U) { if (u.dead || !ford(u.x, u.y)) continue; const big = u.def.cls === 'elephant', [x, y] = at(u.x, u.y), [ul, uw] = K.I(u); let deep = 0; for (let k = -4; k <= 4; k++) if (ford(...K.T(ul + k * (big ? 0.28 : 0.1), uw))) deep++; deep = Math.max(0, deep / 9 - 0.35) / 0.65; seen.set(u, (seen.get(u) ?? deep) * 0.88 + deep * 0.12); const rx = (big ? 47 : 9) * z, h = (big ? 22 : 6) * z, y1 = y + (big ? 7 : 2) * z; c.save(); c.translate(x, y1 - h / 2); c.scale(1, h / 2 / rx); const f = c.createRadialGradient(0, rx * 0.35, 0, 0, 0, rx); f.addColorStop(0, 'rgba(126,186,170,.78)'); f.addColorStop(0.72, 'rgba(126,186,170,.66)'); f.addColorStop(1, 'rgba(126,186,170,0)'); c.globalAlpha = Math.min(deep, seen.get(u)); c.fillStyle = f; c.beginPath(); c.arc(0, 0, rx, 0, 7); c.fill(); c.restore(); }
      c.strokeStyle = '#f4fff8'; for (const q of rings) { const a = s - q.t; if (a < 0 || a > 1.1) continue; const [x, y] = at(q.x, q.y); for (const g of [0, 0.22]) { const b = a - g; if (b <= 0) continue; const r = (5 + 24 * b ** 0.7) * q.r * z; c.globalAlpha = 0.42 * (1 - a / 1.1) ** 1.3; c.lineWidth = (1.5 - a) * 0.75 * z; c.beginPath(); c.ellipse(x, y, r, r * 0.48, 0, 0, 7); c.stroke(); } }
      c.fillStyle = '#f7fffb'; for (const d of drops) { const a = s - d.t, y0 = d.up * a - 130 * a * a; if (a < 0 || a > 0.9 || y0 < -1) continue; const [x, y] = at(d.x, d.y); c.globalAlpha = 0.85; c.beginPath(); c.ellipse(x + d.vx * a * z, y + (d.vy * a - y0) * z, d.r * z, d.r * z * 1.25, 0, 0, 7); c.fill(); }
    }; };
  const pace = (U, p) => { for (const u of K.live(U)) for (let o = u.order; o; o = o.then) o.pace = p; }, go = (U, l, w, p, strike) => { K.go(U, l, w, strike); if (p) pace(U, p); };
  const men = (t, own, list) => list.map(([l, w]) => K.man(t, own, l + (K.rnd() - 0.5) * 0.3, w + (K.rnd() - 0.5) * 0.3)).filter(Boolean);
  for (const [l, w, t] of [[-5.2, 8.6, 'tree'], [-6.6, 9.4, 'tree'], [14.6, 11], [16, 9.6], [16.8, 11.4], [13, 12.6]].map((q) => [...q, 'tree'])) K.node(t, ...K.P(l, w).map(Math.floor)); // big trees near the lens
  const lead = K.man('kalingaking', 0, 0, 0.2), E = [lead, ...men('elephant', 0, [[-2.4, -3.3], [-3.1, 2.9], [-6, -0.5]])].filter(Boolean);
  const foot = men('swordsman', 0, [[-4.2, -1.7], [-4.7, 1], [-5.3, -3.9], [-5.8, 2.2], [-7.6, -2.2], [-7, 3.4], [-8, 0.9]]);
  const bows = men('archer', 0, [[5.2, -7.4], [6, -8.2], [6.3, -6.9], [7, -7.8], [7.4, -6.7], [6.6, -9.2], [7.9, -8.3]]);
  const ride = men('rajput', 0, [[8.3, 8.9], [7, 9.9], [9, 10.5], [6.7, 11.8], [8.4, 12.3], [6.2, 13.8], [7.8, 14.3]]);
  const line = men('spearman', 1, [[8.7, -4.8], [8.1, -3.5], [7.7, -2.2], [7.5, -0.9], [7.5, 0.4], [7.8, 1.7], [8.3, 3], [9, 4.2], [9.95, -4.15], [9.35, -2.85], [8.95, -1.55], [8.75, -0.25], [8.75, 1.05], [9.05, 2.35], [9.55, 3.65]]);
  const late = men('spearman', 1, [[15.6, -0.6], [16.2, 0.7], [16.8, -1.4], [17.2, 0.2], [17.9, 1.5], [18.4, -0.4]]);
  K.tough([...E, ...foot, ...ride], 20);
  K.U.archer.range = 9;
  K.when(-9, () => { go(E, 26, 0); go(foot, 26, 0, 2.2); go(line, -9, 0, 1); go(late, -12, 0); });
  K.when(0.6, () => K.against(bows, late)); K.when(0.7, () => go(ride, 0.8, -7)); K.when(2, () => ride.forEach((u) => go([u], 6.5, 0.4 - K.I(u)[1] * 0.75))); K.when(3.1, () => go(ride, 14, -1.5));
  K.each((s) => { if (s < 0.7 || s >= 3.75) return; for (const u of K.live(line)) { u.order = null; u.path = null; u.firm = 1; u.dir = 3; if (u.anim !== 'attack') g.setAnim(u, 'guard'); const [ul, uw] = K.I(u); if (E.some((e) => { const [l, w] = K.I(e); return ul - l < 2.4 && ul > l && Math.abs(w - uw) < 1.6; })) g.setAnim(u, 'attack'); } }); // they stop, plant their feet and lower the spears
  K.when(3.2, () => go(late, 16, 0, 2.7)); K.when(3.75, () => go([...late, ...line.filter((u) => K.I(u)[0] > K.I(lead)[0] + 1)], 16, 0, 2.7)); K.when(3.76, () => K.against(line.filter((u) => K.I(u)[0] <= K.I(lead)[0] + 1), [...foot, ...E])); K.when(3.6, () => K.against(foot, line.filter((u) => K.I(u)[0] <= K.I(lead)[0] + 1)));
  K.trample(E, [...line, ...late], { reach: 1.7, side: 1.35, far: 1 }); K.trample(ride, [...line, ...late], { reach: 0.8, side: 0.5, far: 0.5 });
  K.lead = lead; WATER(K, [...E, ...foot]);
  K.camera([[-0.4, 3, 1.1, -1.7], [0.3, 3, 1.5, -1.6], [1.6, 2.6, 4, -0.9], [5.4, 2.1, 8.5, 0.3]]); // 3 is as near as the game's own zoom goes
  K.light = { tone: ['#ffe6bc', 0.5], sun: [-0.05, -0.15, 0.95, '#ffa23c', 0.5], edge: 0.25 };
  return K.count();
} };
