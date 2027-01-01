// Moving picture 2: a siege gun fires, the wall of Ranthambore cracks and falls, and the men run for the gap. Then it stands again and the picture begins anew.
module.exports = { battle: 'ranthambore_akbar', colours: [0, 1], loop: 5.2, fold: 0.7, fps: 20, before: 3, lay: async (K) => {
  const { g } = K; K.empty(); K.age(4, 3); K.war(); K.C = [184, 178.5]; K.face(6);
  const at = (x) => g.ents.find((e) => e.kind === 'building' && !e.dead && e.tx === x && e.ty === 178), W = [182, 183, 184, 185].map(at); for (const e of g.ents) if (e.kind === 'building') e.fled = false;
  K.gone((e) => { const [l, w] = K.I(e); return e.kind === 'node' && l < 0 && l > -14 && w > -14 && w < 14; }); { const own = (l, w) => K.I({ x: K.P(l, w)[0], y: K.P(l, w)[1] }); K.green((l, w) => { const [f, s] = own(l, w); return f < -1 && f > -24 && s > -24 && s < 22; }, false); K.green((l, w) => { const [f] = own(l, w); return f < -2 && f > -24 && K.wave(l, w) > 0.1; }); }
  const G = K.set('siegegun', 0, [[-7.4, -2.4], [-7.2, 1.6]], 6, 0); K.hold(G); for (const u of G) { u.def = Object.assign(Object.create(u.def), { range: 15, los: 18 }); u.at0 = [u.x, u.y]; } K.noPrints();
  const run = K.set(['swordsman', 'spearman', 'swordsman'], 0, [[-4.4, 4], [-5.2, 5], [-4.2, 5.9], [-5.8, 6.3], [-6.4, 4.6], [-7, 5.9], [-4.6, 7.4], [-7.6, 7.2]], 6, 0.4), foe = K.set(['guardsman', 'swordsman'], 1, [[2.4, -1.6], [2.6, 0], [2.3, 1.5], [3.8, -0.8], [3.9, 0.9]], 2, 0.3), wall = K.onWall(['archer', 'spearman'], 1, 9, (e) => !W.includes(e) && e.ty === 178 && e.tx > 173, 0.34, [74, 62]);
  K.immortal(); K.hold(run); K.each((s) => { if (s < 1.85) for (const u of run) { u.firm = 1; u.order = null; u.path = null; u.home0 ||= [u.x, u.y]; [u.x, u.y] = u.home0; u.px = u.x; u.py = u.y; u.dir = 6; } }); K.brace(foe, 2); K.brace(wall, 2); K.pace(run, 2.5); for (const e of g.ents) if (e.kind === 'building' && e.owner === 1 && !W.includes(e)) e.maxHp = e.hp = 1e6;
  K.each((s) => { for (const e of W) if (e && !e.dead) e.hp = e.maxHp * (s < 1.15 ? 1 : 0.4); for (const u of G) { [u.x, u.y] = u.at0; u.px = u.x; u.py = u.y; u.path = null; u.dir = 6; if (s < 0.3) { u.cooldown = 5; u.order = null; } } });
  G.forEach((u, k) => K.when(0.35 + k * 0.22, () => { u.cooldown = 0; u.cd = 0; g.cmdAttack([u], W[1 + k]); })); K.when(1.6, () => { for (const u of G) { u.order = null; u.cooldown = 99; } });
  [[1, 1.35], [2, 1.5], [0, 1.75], [3, 1.9]].forEach(([k, t]) => K.when(t, () => { if (W[k] && !W[k].dead) g.kill(W[k], 0); }));
  run.forEach((u, k) => K.when(1.9 + k * 0.12, () => { u.firm = 0; u.def = Object.assign(Object.create(u.def), { space: 0.42 }); g.cmdMove([u], ...K.T(3 - (k % 3) * 0.8, -0.8 + (k % 4) * 0.55), false); }));
  K.camera([[-4, 2.9, -2.6, -0.6], [9, 2.9, -2.6, -0.6]]); return K.count();
} };
