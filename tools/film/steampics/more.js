// What the scenes of the Steam pictures share beyond kit.js. Runs in the page, before a scene is laid out.
module.exports = async () => {
  const K = window.K, { g, R, M } = K, { PICS } = await import('/js/grove.js');
  // trees by name (assets/sprites/manifest.json, nodes), at places of the picture: [name, l, w]
  const wood = (n) => (R.sprites.man.nodes[n] ? n : null);
  K.trees = async (list) => {
    const files = [...new Set(list.map((q) => wood(q[0])).filter(Boolean).map((n) => R.sprites.man.nodes[n].file))].filter((f) => !R.sprites.raw[f]);
    await Promise.all(files.map((f) => new Promise((ok) => { const i = new Image(); i.onload = () => { R.sprites.raw[f] = i; ok(); }; i.onerror = ok; i.src = '/assets/sprites/' + f; })));
    let n = 0; for (const [name, l, w] of list) { const [x, y] = K.P(l, w), i = Math.floor(x), j = Math.floor(y); if (!M.inside(i, j) || M.terrain[M.idx(i, j)] >= 2 || M.occ[M.idx(i, j)] || PICS.indexOf(name) < 0) { console.log('no tree', name, l, w); continue; } const e = K.node('tree', i, j); if (e && R.sprites.trees) { R.sprites.trees[j * R.sprites.across + i] = PICS.indexOf(name); n++; } } return n;
  };
  // houses keep one tile from the water, so that their little gardens lie on dry land; small things of the yard are never set down in the river
  { const house = K.house, decor = K.decor, own = M.floor; K.house = (t, l, w, q = {}) => { if (q.shore) return house(t, l, w, q); M.floor = (k) => { const N = M.size; for (const d of [0, 1, -1, N, -N, N + 1, -N - 1, N - 1, 1 - N]) if (own.call(M, k + d) === 2 || own.call(M, k + d) === 3) return 9; return own.call(M, k); }; try { return house(t, l, w, q); } finally { M.floor = own; } };
    K.decor = (n, l, w) => { if (!/boat|lotus|pads|reeds|ghat/.test(n) && K.floor(...K.P(l, w)) >= 2) { console.log('in the water:', n, l, w); return; } decor(n, l, w); }; }
  K.tent = (cloth, l, w, owner = 1) => { const b = K.house('house', l, w, { owner, r: 2 }); if (b) b.pitched = cloth; return b; };
  // whoever waits for the enemy lowers his spear or draws his bow, no spear goes up again between two breaths
  const ready = (K.waiting = new Set()), pic = R.sprites.unitFrame.bind(R.sprites); R.sprites.unitFrame = (type, own, dir, anim, a, v, u, ...q) => pic(type, own, dir, u && ready.has(u) && anim === 'idle' ? 'guard' : anim, a, v, u, ...q);
  K.brace = (U, dir) => { for (const u of U) { ready.add(u); u.firm = 1; if (dir !== undefined) K.each(() => { if (!u.dead && u.firm && !u.path) u.dir = dir; }); } return U; };
  K.pace = (U, v) => { for (const u of U) u.def = Object.assign(Object.create(u.def), { speed: v }); return U; };
  // men at written places of the fight, a little uneven
  K.set = (t, own, list, dir, wild = 0.25) => list.map(([l, w], k) => K.man([].concat(t)[k % [].concat(t).length], own, l + (K.rnd() - 0.5) * wild, w + (K.rnd() - 0.5) * wild, dir)).filter(Boolean);
  // Nobody is thrown down: whom an elephant or a horse comes upon, he springs aside and runs. All live.
  K.flee = (A, F, { reach = 2.4, side = 1.5, far = 6, v = 3.2 } = {}) => { const off = (K.off ||= new Set()); K.each(() => { for (const a of A) { const [al, aw] = K.I(a), way = a.owner ? -1 : 1; for (const f of F) { if (off.has(f)) continue; const [l, w] = K.I(f), d = (l - al) * way; if (d < -0.4 || d > reach || Math.abs(w - aw) > side) continue; off.add(f); ready.delete(f); f.firm = 0; K.pace([f], v * (0.9 + K.rnd() * 0.2)); K.go([f], way * far, (w >= aw ? 1 : -1) * far * 0.55); } } }); };
  // dusk over an open match, which has no battle of its own: the game's night (js/render.js) is asked only while a picture is drawn. n(second) 0..1
  K.dusk = (n) => { const f = typeof n === 'function' ? n : () => n, draw = R.draw, as = { night: () => f(window.now), lights: () => (K.fires ? K.fires() : []) }; K.drawAs = as; if (g.mission) { K.rules.night = as.night; K.rules.lights = as.lights; return; } R.draw = function (...a) { g.mission = as; try { return draw.apply(this, a); } finally { g.mission = null; } }; };
  // the lamps in the houses (js/hearth.js): their pictures are fetched before the first one is taken
  K.homes = async () => { const S = R.sprites; for (const e of g.ents) if (e.kind === 'building' && e.owner >= 0) { const L = S.looks(e.type, e.style || g.players[e.owner].age), m = (S.man.hearths || {})[L[(e.look ?? e.id) % L.length]]; if (m && !R.hearth.sheets.has(m.file)) { const i = new Image(); i.src = '/assets/sprites/' + m.file; R.hearth.sheets.set(m.file, i); await i.decode().catch(() => {}); } } };
  // level, green ground over a part of the picture: where(l, w) says where bare earth turns to grass and slopes to level ground (as the map maker can paint it)
  K.green = (where, grass = true) => { const N = M.size; for (let k = 0; k < N * N; k++) { const [l, w] = K.Q({ x: k % N + 0.5, y: Math.floor(k / N) + 0.5 }); if (!where(l, w)) continue; if (M.steep && M.steep[k]) { M.steep[k] = 0; M.block[k] = 0; if (M.relief) M.relief[k] *= 0.3; } if (grass && M.terrain[k] === 1) M.terrain[k] = 0; } M.deep = null; M.ground = null; if (M.shifted) M.shifted(); R.chunkMap = null; R.wornMap = null; };
  K.wave = (l, w) => Math.sin(l * 0.9 + w * 0.4) + Math.sin(w * 1.1 - l * 0.5 + 2) * 0.8 + Math.sin(l * 2.1 + w * 1.7) * 0.4;
  // people on their daily ways keep a little more room between them than the game asks for, so that in a still picture nobody stands inside another
  { const stroll = K.stroll; K.stroll = (...a) => { const U = stroll(...a); for (const u of U) u.def = Object.assign(Object.create(u.def), { space: Math.max(u.def.space, 0.46) }); return U; }; }
  // everybody lives: the blow is seen, nobody falls
  K.immortal = () => K.each(() => { for (const e of g.ents) if (e.kind === 'unit' && !e.dead) { e.maxHp = Math.max(e.maxHp, 1e6); e.hp = e.maxHp; } });
  // whose pictures stand upon one another? Pairs in sight whose feet are nearer than `least` tiles (big beasts more)
  K.crowded = (least = 0.55) => { const U = g.ents.filter((e) => e.kind === 'unit' && !e.dead && (() => { const [x, y] = R.project(e.x, e.y); return x > 0 && x < 1920 && y > 0 && y < 1100; })()), out = [], room = (e) => (e.def.cls === 'elephant' ? 1.1 : e.def.cls === 'cav' ? 0.75 : 0.45); for (let i = 0; i < U.length; i++) for (let j = 0; j < i; j++) { const d = Math.hypot(U[i].x - U[j].x, U[i].y - U[j].y); if (d < Math.max(least, (room(U[i]) + room(U[j])) * 0.62)) { const [x, y] = R.project(U[i].x, U[i].y); out.push([U[i].type, U[j].type, +d.toFixed(2), Math.round(x), Math.round(y)]); } } return out; };
};
