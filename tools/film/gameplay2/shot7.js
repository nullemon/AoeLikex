// 7. Night: a camp by the bend of the stream of Narrai. A small troop of riders with torches breaks in between the fires; one tent comes down, guards run to their arms.
// Few people, five groups, each doing one thing. Everybody goes his own drawn way (W.walk): nobody pushes, nobody slides, all ways run in the eight directions the figures are painted in.
module.exports = { battle: 'narrai2', seconds: 4.5, before: 2, lay: async (K) => {
  const { g, M, R } = K; K.empty(); K.age(4); K.C = [199.5, 190]; if (g.task && g.task.foe) g.task.foe.dress = [];
  K.gone((e) => { const [l, w] = K.Q(e); return Math.abs(l) < 20 && w > -19 && w < 20; }); K.war(); K.marks((m) => { const [l, w] = K.Q(m); return Math.abs(l) < 20 && Math.abs(w) < 20; });
  // ---- the land: the stream is broader here, sand at its edge
  { const N = M.size, wet = []; for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const k = j * N + i; if (M.terrain[k] >= 2 && Math.hypot(i - K.C[0], j - K.C[1]) < 30) wet.push([i, j]); }
    for (const [a, b] of wet) for (let y = -3; y <= 2; y++) for (let x = -3; x <= 2; x++) { const i = a + x, j = b + y, k = j * N + i, d = Math.hypot(x + 0.7, y + 0.7); if (M.block[k] || M.steep?.[k]) continue; if (d < 1.7) M.terrain[k] = 2; else if (d < 2.4 && M.terrain[k] < 2) M.terrain[k] = 1; }
    M.deep = null; M.shifted(); R.chunkMap = null; R.shores = undefined;
    const F = (await import('/js/ground.js')).groundFields(M); for (const a of F.shelf.values()) for (let k = a.length - 1; k >= 0; k--) if (/^(shrub|fern|log1)$/.test(a[k].name || '')) { const [l, w] = K.Q({ x: a[k].i + 0.5, y: a[k].j + 0.5 }); if (Math.abs(l) < 20 && w > -5 && w < 12) a.splice(k, 1); } } // the riders' ground is open
  K.wild(-20, 20, -22, 20, 0.5);
  K.need = /^tentsmall_white$/;
  const { PICS } = await import('/js/grove.js'), tree = (name, l, w) => { const [x, y] = K.P(l, w), i = Math.floor(x), j = Math.floor(y), k = M.idx(i, j); if (M.terrain[k] >= 2 || M.occ[k]) return; const e = K.node('tree', i, j); if (e && R.sprites.trees) R.sprites.trees[j * R.sprites.across + i] = PICS.indexOf(name); return e; };
  const woods = [['banyan_2', -8.4, 7.6], ['mango_1', -10.6, 5.2], ['peepal_1', 11.2, 1.6], ['jamun_1', 12.6, 5.4], ['arjuna_1', 8.4, -5.6], ['mango_2', 12.8, -2.2], ['neem_1', 11.4, 10.4], ['peepal_2', -4.6, -10.6], ['mango_3', -7.4, -9.4], ['arjuna_2', -1.8, -12.6], ['tamarind_1', 2.4, -13.4], ['jamun_2', -10.6, -8.2], ['neem_2', 5.4, -15], ['banyan_3', -13, -10], ['tamarind_2', 14.4, 8.6], ['banyan_1', 1.6, 12], ['arjuna_1', 1.9, -4.4], ['mango_2', 9.6, 9.4], ['mango_1', 9, -13.6]];
  await Promise.all([...new Set(woods.map((q) => R.sprites.man.nodes[q[0]].file))].filter((f) => !R.sprites.raw[f]).map((f) => new Promise((ok) => { const i = new Image(); i.onload = () => { R.sprites.raw[f] = i; ok(); }; i.onerror = ok; i.src = '/assets/sprites/' + f; }))); const grown = woods.filter(([n, l, w]) => !tree(n, l, w)).map((q) => q.join(' '));
  for (const [n, l, w] of [['reeds1', -5.6, -3.4], ['reeds2', 0.2, -5], ['reeds1', 5.2, -6.6], ['shrub', -6.4, 4.6], ['fern', -7, 5.8]]) K.decor(n, l, w);
  // ---- the camp
  const tent = (cloth, l, w) => { const b = K.house('house', l, w, { owner: 1, r: 1 }); if (b) b.pitched = cloth; return b; };
  const lord = tent('tentlord_white', 4.6, -3.4), falls = tent('tentsmall_white', 1.2, -1.2); tent('tentsmall2_white', -3.2, -1.6); tent('tentsmall_white', 8.6, -2.4); tent('tentsmall2_white', 7.6, 7.2); tent('tentmess_white', 2.2, 8.4); tent('tentsmall_white', 12, -6);
  const lamps = [], fire = (l, w, r) => { const [x, y] = K.P(l, w); lamps.push({ x, y, r }); }; for (const [n, l, w, r] of [['cookplace_white', -1.2, -0.3, 4.6], ['campfire', 5.4, 0.2, 5], ['cookplace_white', 4.2, 6.2, 4.8]]) { K.decor(n, l, w); fire(l, w, r); }
  for (const [n, l, w] of [['armsrack_white', 9.2, 1.6], ['campspears', 8.2, 0.8], ['campbales', 6.4, -4.4], ['pots', 3.2, 6.4], ['horseline_white', 10.6, -0.6], ['woodpile', -0.6, 6.8]]) K.decor(n, l, w);
  // ---- ways. A way: [[l, w], ...] in tiles of the picture; v: tiles a second, or [[second, v], ...]; from: second at which he sets out; end: what he does when he is there
  const S = new Set(), up = g.updateUnit.bind(g), sep = g.separate.bind(g);
  const lay = (u, way, v, { from = -9, end = 'idle', look, before = 'idle' } = {}) => { const P = way.map(([l, w]) => K.P(l, w)), L = [0]; for (let k = 1; k < P.length; k++) L.push(L[k - 1] + Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1])); u.way = { P, L, v, from, end, look, before, d: 0 }; u.x = u.px = P[0][0]; u.y = u.py = P[0][1]; u.dir = Math.round(Math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]) / (Math.PI / 4) + 8) % 8; S.add(u); return u; };
  const at = (W, d) => { const { P, L } = W; let k = 1; while (k < P.length - 1 && L[k] < d) k++; const q = Math.max(0, Math.min(1, (d - L[k - 1]) / (L[k] - L[k - 1] || 1))); return [P[k - 1][0] + (P[k][0] - P[k - 1][0]) * q, P[k - 1][1] + (P[k][1] - P[k - 1][1]) * q]; };
  g.updateUnit = (u, dt) => { const W = u.way; if (!W || u.dead) return up(u, dt); u.px = u.x; u.py = u.y; u.animT += dt; const s = window.now, all = W.L[W.L.length - 1];
    if (s < W.from) { g.setAnim(u, W.before); return; } if (W.d >= all) { if (W.look !== undefined) u.dir = W.look; if (u.anim !== W.end) g.setAnim(u, W.end); return; }
    const v = typeof W.v === 'number' ? W.v : W.v.reduce((a, [t, q]) => (s >= t ? q : a), W.v[0][1]); W.d = Math.min(all, W.d + v * Math.min(1, (s - W.from) / 0.25 + 0.3) * dt); const p = at(W, W.d), a = at(W, Math.max(0, W.d - 0.35)), b = at(W, Math.min(all, W.d + 0.35)); u.x = p[0]; u.y = p[1]; u.dir = Math.round(Math.atan2(b[1] - a[1], b[0] - a[0]) / (Math.PI / 4) + 8) % 8; g.setAnim(u, 'walk'); };
  g.separate = () => { const keep = [...S].filter((u) => !u.dead).map((u) => [u, u.x, u.y]); sep(); for (const [u, x, y] of keep) { u.x = x; u.y = y; } };
  const man = (t, own) => { const u = g.addUnit(t, own, ...K.P(0, 3)); u.stay = null; return u; }, go = (t, own, way, v, o) => lay(man(t, own), way, v, o);
  // 1. the troop: seven riders, the commander ahead; at the falling tent it parts: he and three men up to the great tent, three down to the lower fire
  const x0 = -13.4, v = 3.7, lane = 3, troop = []; const ride = (t, back, off, turn, rise, far) => { const a = turn - Math.abs(off) * 0.3; troop.push(go(t, 0, [[x0 - back, lane + off], [a, lane + off], [a + 0.5, lane + off + rise * 0.2], [a + 0.5 + far, lane + off + rise * (0.2 + far)], [a + 20, lane + off + rise * (0.2 + far)]], v)); };
  ride('birnarayan', 0, 0, 2.6, -1, 1.6); ride('rajput', 1.9, -1.4, 2.2, -1, 1.3); ride('rajput', 2.2, 1.5, 1.4, 1, 1.4); ride('horseman', 4.1, 0.2, 2.4, -1, 1.5); ride('rajput', 4.6, 2.4, 0.4, 1, 1.2); ride('horseman', 5.8, -1.1, 2, -1, 1.2); ride('horseman', 6.6, 1.4, 1, 1, 1.5);
  // 2. guards run from the tents to their arms, and stand against them there
  const arms = [[8, 2.4], [8.7, 3.1], [7.7, 3.6], [9.3, 4.2], [8.5, 4.9]]; arms.forEach(([l, w], k) => { const d = 4.6 + k * 0.8; go(k % 2 ? 'spearman' : 'guardsman', 1, k < 3 ? [[l - d * 0.5, w - d * 0.5 - 1.4], [l - 0.9, w - 0.9], [l, w]] : [[l - 1, w + d], [l - 0.2, w + 1], [l, w]], 2.3, { from: 0.2 + k * 0.18, end: 'guard', look: 3 }); });
  // the watch of the great tent steps before its door; two men leap out of the tent that comes down
  [[4.6, -0.9], [5.6, -1.3], [6.5, -0.8]].forEach(([l, w], k) => go(['guardsman', 'spearman', 'guardsman'][k], 1, [[l + 1.8, w - 1.8 - k * 0.2], [l, w]], 2.2, { from: 1 + k * 0.25, end: 'guard', look: 3 }));
  [[2.2, -0.4], [2.5, -0.9]].forEach(([l, w], k) => go(['archer', 'swordsman'][k], 1, [[l, w], [l + 0.9, w + 0.9 - k * 0.8], [l + 8, w + 1 - k]], 2.4, { from: 0.7 + k * 0.45 }));
  // 3. the men at the lower fire spring up and run for the trees
  [[3, 5.4], [5.2, 5.2], [5.7, 6.8], [2.6, 7]].forEach(([l, w], k) => go(['archer', 'swordsman', 'archer', 'spearman'][k], 1, [[l, w], [l + 1.2, w + 1.2 * (k ? 1 : 0.2)], [l + 9, w + 1.2 + k * 0.4]], 2.3, { from: 0.5 + k * 0.3, look: 3 }));
  // 4. two sentries in the lane: one is thrown aside, the other gets away
  const sentry = go('spearman', 1, [[-3.4, 2.6], [-1.6, 2.6]], 1.1, { from: -3, look: 3, end: 'guard' }); go('spearman', 1, [[-2.2, 4.6], [-1.2, 5.6], [1.6, 8.4]], 2.3, { from: -0.5 }); K.face(7); K.trample(troop, [sentry], { reach: 0.9, side: 0.9, far: 0.8 });
  // 5. far off, beyond the water: three more riders with torches along the bank
  const beyond = [0, 2.2, 4.1].map((b, k) => go(k ? 'horseman' : 'rajput', 0, [[-10.6 - b, -7.7 + k * 0.2], [3, -10 + k * 0.2], [16, -12.4 + k * 0.2]], 2.9));
  K.when(1.35, () => { if (falls && !falls.dead) g.kill(falls, 0); });
  const torch = (u) => ({ x: u.x, y: u.y, r: 2.3 }); K.rules.night = () => 1; K.rules.lights = () => [...lamps, ...[troop[0], troop[3], troop[4], ...beyond].filter((u) => !u.dead).map(torch)];
  K.camera([[-0.4, 2.3, -2.4, -0.2], [1.4, 2.36, -0.2, 0], [4.6, 2.6, 4.4, 0.2]]);
  // firelight: warm pools that flicker, laid over the blue; the ground takes the colour, the dark between them stays dark
  K.lamps = (c, wide, high, s) => { const z = R.cam.zoom * wide / 1920; K.rules.lights().forEach((q, n) => { const [x, y] = R.project(q.x, q.y), r = q.r * 54 * z * (1 + 0.05 * Math.sin(s * 11 + n * 2.3) + 0.04 * Math.sin(s * 19 + n)), k = wide / 1920; for (const [mode, a, r2, one, two] of [['color-dodge', 0.62, r, 'rgba(190,104,36,1)', 'rgba(96,44,12,0.5)'], ['screen', 0.34, r * 0.5, 'rgba(255,150,60,1)', 'rgba(200,80,20,0.3)']]) { c.save(); c.globalCompositeOperation = mode; c.globalAlpha = a; c.translate(x * k, y * k - 10 * z); c.scale(1, 0.56); const f = c.createRadialGradient(0, 0, 0, 0, 0, r2); f.addColorStop(0, one); f.addColorStop(0.45, two); f.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = f; c.fillRect(-r2, -r2, 2 * r2, 2 * r2); c.restore(); } }); };
  K.light = { gain: '#585c66', tone: ['#8aa0f4', 0.6], edge: 0.3 };
  return { ...K.count(), notGrown: grown, tents: g.ents.filter((e) => e.pitched && !e.dead && e.owner === 1).length };
} };
