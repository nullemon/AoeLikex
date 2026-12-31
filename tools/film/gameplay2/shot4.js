// 4. The ford of the Banas below Haldighati, clear forenoon. Our riders burst down through the shallow water in a wedge; a short line of spears holds the bank before the village; our archers loose together
// from the reeds near the lens; far off the other side's riders come along the road to our second wave. The water carries the picture: a bend of the river, a village, big trees, open meadow.
module.exports = { battle: 'haldighati', river: 'deep', seconds: 4, before: 1.3, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4); K.each(() => { K.R.town.waves.length = 0; }); /* the houses are of the fourth age from the first picture on */ K.C = [144.9, 126.6]; K.face(0); K.war(); K.wild(-20, -4, 1, 16, 0.5); K.wild(4, 22, -14, -5, 0.45); K.clear(-9, 6, -9, 4);
  K.gone((e) => { const [l, w] = K.Q(e); return e.kind === 'building' && l > -1 && l < 3.6 && w > 3 && w < 11; });
  const pace = (U, v) => { for (const u of U) u.def = Object.assign(Object.create(u.def), { speed: v }); return U; }, put = (t, own, L, dir) => L.map(([l, w]) => K.man(t, own, l, w, dir)).filter(Boolean), at = (t, own, L, dir) => L.map(([l, w]) => { const [x, y] = K.P(l, w), u = g.addUnit(t, own, x, y); u.stay = null; u.dir = dir; return u; });
  // our wedge: one ahead, the others spread behind him with room between the horses
  const R = pace(put('rajput', 0, [[-6.4, 2.2], [-8.0, 1.0], [-8.2, 3.4], [-9.8, 2.3], [-10.4, 0.3], [-10.7, 4.2], [-12.3, 1.3], [-12.7, 3.3]]), 4.2), F = pace(put('swordsman', 0, [[-9.6, 6.0], [-10.2, 7.2], [-11.0, 5.4], [-11.6, 6.7], [-12.4, 5.9], [-12.8, 7.3]]), 2.6), E = pace(at('elephant', 0, [[-12.5, -4.2], [-10.4, -7.6]], 0), 1.3);
  const B = at('archer', 0, [[-6.0, 6.0], [-5.1, 7.0], [-6.7, 7.2], [-5.6, 8.2], [-7.6, 8.4], [-6.6, 9.4]], 7);
  const post = [[3.5, 0.0], [3.3, 0.9], [3.2, 1.8], [3.2, 2.7], [3.3, 3.6], [3.5, 4.5], [3.8, 5.4], [4.7, 1.4], [4.6, 3.1], [4.9, 4.7]], S = pace(put('spearman', 1, post.map(([l, w], k) => [l + 2.6 + (k * 0.618 % 1) * 1.8, w + (w - 2.6) * 0.22 + (k % 3) * 0.3]), 4), 2.5), A = at('archer', 1, [[1.7, 8.2], [2.9, 8.7], [2.2, 9.8], [3.5, 10.2]], 5), H = pace(at('horseman', 1, [[9.6, -7.2], [11.2, -8.4], [11.6, -6.4], [13.4, -7.4]], 3), 3.7);
  K.hold([...A, ...B]); K.tough(R, 9); K.lead = R[0];
  K.when(-9, () => { K.go(R, 17, 0.6); K.go(F, 15, -2.6); K.go(E, 9, 0); H.forEach((u, k) => g.cmdMove([u], ...K.P(-3.6 - k * 0.5, -2.4 + (k % 2) * 1.3), false)); /* down to the ford, into our second wave */ });
  S.forEach((u, k) => K.when(-0.9 + (k * 0.381 % 1) * 0.5, () => g.cmdMove([u], ...K.T(...post[k]), false)));
  // whoever waits for the enemy lowers his spear or draws his bow and looks at the ford
  const wait = new Set([...S, ...A, ...B]), pic = K.R.sprites.unitFrame.bind(K.R.sprites); K.R.sprites.unitFrame = (type, own, dir, anim, a, v, u, ...q) => pic(type, own, dir, u && wait.has(u) && anim === 'idle' ? 'guard' : anim, a, v, u, ...q); K.each(() => { for (const u of S) if (!u.dead && !u.path && u.anim === 'idle') { u.dir = 4; u.firm = 1; } });
  K.when(0.3, () => K.against(B, S)); K.when(0.1, () => K.against(A, R)); K.trample(R, S, { reach: 1.1, side: 0.6, far: 0.9 });
  K.when(2.3, () => K.against(K.live(S), R)); K.when(1.9, () => K.go(R.slice(0, 3), 5, 5)); K.when(2.6, () => { for (const u of K.live(A)) { u.firm = 0; g.cmdMove([u], ...K.P(6, 13), false); } }); K.when(2.5, () => K.against(R.slice(3), [...K.live(S), ...A])); K.when(1.9, () => K.against(H, F)); K.when(2.3, () => K.against(F.slice(0, 4), H));
  // a little life far off: deer that run from the riders, white egrets that rise from the ford
  K.quiet = false; const herd = (l, w, kinds, roam) => K.L.group(...K.P(l, w), kinds, roam); herd(0.2, -7.0, ['buck', 'doe', 'doe', 'doe', 'doe'], 2); herd(2.6, -2.2, ['egret', 'egret', 'egret', 'egret'], 1); herd(-3.4, 3.6, ['egret', 'egret', 'egret'], 1);
  { const B_ = K.R.bits, puff = B_.puff.bind(B_); let n = 0; B_.puff = (x, y, a, how, big, more) => { if (how !== 'water') return puff(x, y, a, how, big, more); if (n++ % 2) return; return puff(x, y, a * 0.6, how, false, more); }; } // small, light splashes
  K.camera([[-0.4, 2.4, -2.6, -0.6], [1.5, 2.62, -0.7, 1.3], [4.4, 3, 0.5, 3.0]]);
  K.light = { tone: ['#fff3dc', 0.5], sun: [0.05, -0.2, 1, '#ffe7b0', 0.28], edge: 0.2 };
  return K.count();
} };
