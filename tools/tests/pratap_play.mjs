// The practice players for the campaign of Maharana Pratap, used by pratap.mjs and pratap_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/pratap.js';
const O = 29;
export const GOOD = { haldighati: ['field', 'pass'], gogunda: ['roads'], mohi: ['wait'], dewair: ['fires', 'crowd'], chittor: ['hold', 'sally'], kumbhalgarh: ['wait', 'soon'], lasthunt: ['move'] }, BAD = { haldighati: ['rush', 'idle'], gogunda: ['town', 'idle'], mohi: ['early'], dewair: ['alone'], chittor: ['torch', 'out', 'idle'], kumbhalgarh: ['run', 'stay'], lasthunt: ['stay', 'charge'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = (x, y) => ({ x: x + O, y: y + O }), slant = (s, d) => S((s + d) / 2, (s - d) / 2);
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (!u.order && far(u, to) > slack) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6) g.cmdMove([u], to.x, to.y, false); };

export const PLAY = {
  haldighati(g, mode, me) {
    const T = g.task, P = one(g, 'pratap'), back = slant(98, 2); if (mode === 'idle' || !P) return;
    if (mode === 'pass' && T.offer && !T.given) file.haldighati.act(g, 'umbrella');
    if (mode === 'pass' && T.way) { flee(g, P, slant(133, 2)); march(g, me.filter((u) => u !== P), slant(84, 0)); return; }
    if (P.hp < P.maxHp * 0.5) P.weak = 1; else if (P.hp > P.maxHp * 0.85) P.weak = 0; const hurt = mode !== 'rush' && P.weak; if (hurt) flee(g, P, back);
    if (mode === 'field' && T.offer && !T.given && P.hp < P.maxHp * 0.3) file.haldighati.act(g, 'umbrella');
    const foes = men(g, 1), body = mode === 'rush' ? 3 : [0, 2, 1, 3].find((k) => T.bodies[k].state < 2 && foes.some((u) => u.body === k));
    const close = nearest(P, foes.filter((u) => far(u, nearest(u, me)) < 9)), aim = close || nearest(P, foes.filter((u) => u.body === body)) || nearest(P, foes);
    if (mode !== 'rush' && (T.beat || T.drums) && (!T.total || g.time < T.drums + 240) && !close) { march(g, me, slant(86, 0)); return; } // the line forms again at the mouth of the pass, and rests
    if (aim) march(g, me.filter((u) => !(hurt && u === P)), aim, 1);
  },
  gogunda(g, mode, me) {
    const T = g.task, P = one(g, 'pratap'); if (mode === 'idle' || !P || T.gone) return;
    if (mode === 'town') { march(g, me, S(36, 36)); return; }
    const wait = [S(14, 31), S(44, 14), S(59, 45)], carts = g.ents.filter((e) => e.type === 'supplycart' && !e.dead && !e.left), order = [2, 0, 1, 2, 1, 0];
    const c = nearest(P, carts.filter((e) => far(e, S(36, 36)) > 14)), hurt = P.hp < P.maxHp * 0.45;
    if (hurt) for (const u of me) if (u !== P && u.order && u.order.t !== 'attack') u.order = null;
    if (me.some((u) => far(u, S(36, 36)) < 14)) for (const u of me) if (far(u, S(36, 36)) < 15) flee(g, u, wait[order[T.n % 6]]);
    if (c && far(c, P) < 16) { const foe = nearest(c, men(g, 1).filter((u) => far(u, c) < 8)); for (const u of me) if (!(hurt && u === P)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], (foe || c).x, (foe || c).y, true); } }
    else { const to = c ? wait[c.road] : wait[order[T.n % 6]]; for (const u of me) if (far(u, to) > 5 && (!u.order || (u.order.t === 'move' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))) g.cmdMove([u], to.x, to.y, false); }
    if (hurt) { const foe = nearest(P, men(g, 1)); if (foe && far(foe, P) < 8) g.cmdMove([P], P.x * 2 - foe.x, P.y * 2 - foe.y, false); }
  },
  mohi(g, mode, me) {
    const T = g.task, P = one(g, 'pratap'), beg = g.ents.find((e) => e.type === 'mujahidbeg' && !e.dead); if (!P) return;
    if (mode === 'wait' && !T.free) { // one patrol after another, where nobody hears it
      if (g.byId.get(T.fire).lit) { for (const u of me) flee(g, u, S(20, 60)); return; }
      const lair = S(20, 60), foes = men(g, 1), busy = foes.filter((u) => u.ride === undefined), prey = nearest(P, foes.filter((u) => u.ride !== undefined && busy.every((b) => far(b, u) > 14) && far(u, S(36, 36)) > 15 && far(u, P) < 26));
      for (const u of me) if (u.def.cls === 'cav') { if (prey) { if (!u.order || u.order.t === 'move') g.cmdMove([u], prey.x, prey.y, true); } else if (far(u, lair) > 5) flee(g, u, lair); }
      return;
    }
    const hurt = mode === 'wait' && P.hp < P.maxHp * 0.45; if (hurt) flee(g, P, S(24, 56));
    const aim = nearest(P, men(g, 1).filter((u) => u.at === 'post')) || beg; if (aim) march(g, me.filter((u) => !(hurt && u === P)), aim, 1);
  },
  dewair(g, mode, me) {
    const T = g.task, k = T.posts.findIndex((p) => !p.taken), P = one(g, 'pratap'), A = one(g, 'amarsingh'); if (!P || !A) return;
    if (k < 0) { const foe = nearest(P, men(g, 1).filter((u) => u.at === 4 && far(u, slant(31, 14)) < 16)); for (const u of me) if (!u.order) { const to = foe && !(u.def.hero && u.hp < u.maxHp * 0.5) ? foe : slant(31, 12); if (far(u, to) > 6 || foe) g.cmdMove([u], to.x, to.y, true); } return; }
    const p = T.posts[k], fire = g.byId.get(p.fire), foes = men(g, 1).filter((u) => u.at === k || u.at === 4 || u.news);
    if (mode === 'alone') { march(g, [P], nearest(P, foes) || fire, 1); return; }
    for (const u of [P, A]) if (u.hp < u.maxHp * 0.6) u.weak = 1; else if (u.hp > u.maxHp * 0.8) u.weak = 0;
    const hurt = [P, A].filter((u) => u.weak), safe = me.filter((u) => !u.def.hero).sort((a, b) => far(b, fire) - far(a, fire))[0];
    for (const u of hurt) { const foe = nearest(u, foes); if (foe && far(foe, u) < 7) flee(g, u, safe && far(safe, foe) > far(u, foe) ? safe : { x: O + (k > 1 ? 28 : 28), y: O + 80 }); }
    const rest = me.filter((u) => !hurt.includes(u)), slow = rest.filter((u) => u.type !== 'horseman'), mid = { x: slow.reduce((s, u) => s + u.x, 0) / (slow.length || 1), y: slow.reduce((s, u) => s + u.y, 0) / (slow.length || 1) };
    if (mode === 'fires') { // the horsemen wait for the others, and then ride straight to the beacon
      const near_ = slow.length && far(mid, fire) < 15, to = near_ ? { x: fire.x + 1, y: fire.y + 1 } : slow.length ? mid : fire;
      for (const u of rest) if (u.type === 'horseman' && far(u, to) > 3 && (!u.order || (near_ && u.order.t === 'amove'))) g.cmdMove([u], to.x, to.y, !near_);
    } else march(g, rest.filter((u) => u.type === 'horseman'), nearest(mid, foes) || fire, 1);
    const aim = nearest(mid, foes) || fire;
    march(g, slow, aim, 1);
  },
  chittor(g, mode, me) {
    if (mode === 'idle') return; const c = g.time % 124, dark = c > 72, foes = men(g, 1).filter((u) => u.type !== 'siegegun'), heart = S(33, 33), J = me.filter((u) => u.def.hero);
    if (mode === 'out') { const gun = nearest(S(40, 30), men(g, 1).filter((u) => u.type === 'siegegun')); if (gun) march(g, me, gun, 1); return; }
    const gaps = []; for (let k = 17; k <= 40; k++) for (const [x, y] of [[40, k], [k, 40]]) { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); if (!b || b.dead || !b.built) gaps.push(S(x, y)); }
    if (dark) {
      const head = g.ents.filter((e) => e.type.startsWith('trench') && !e.dead).sort((a, b) => far(a, heart) - far(b, heart))[0];
      for (const u of J) if (mode === 'torch' && gaps.length) flee(g, u, nearest(u, gaps)); else flee(g, u, S(28, 29));
      if (mode === 'sally' && c < 108 && head && far(head, heart) < 22 && !gaps.length) { const go = me.filter((u) => u.type === 'swordsman'); for (const u of go) if (!u.order || u.order.t === 'move') g.cmdAttack([u], head); }
      else for (const u of me) if (!u.def.hero && far(u, heart) > 6) flee(g, u, heart); return;
    }
    for (const u of me) {
      if (u.def.hero && u.hp < u.maxHp * 0.5) { flee(g, u, S(24, 24)); continue; }
      const foe = nearest(u, foes.filter((f) => far(f, S(28, 28)) < 18 || (gaps.length && far(f, nearest(f, gaps)) < 3))), gap = nearest(u, gaps), at = gap ? { x: gap.x - (gap.x > gap.y ? 3 : 0), y: gap.y - (gap.x > gap.y ? 0 : 3) } : heart;
      if (foe) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order && far(u, at) > 4) g.cmdMove([u], at.x, at.y, true);
    }
  },
  kumbhalgarh(g, mode, me) {
    const T = g.task, c = g.time % 106, dark = c > 60, left = T.watch.filter((w) => !w).length, P = one(g, 'pratap'), REF = S(12, 60);
    const out = mode === 'run' ? 1 : mode === 'stay' ? 0 : T.off || T.known || (dark && c < 72 && (left <= (mode === 'soon' ? 1 : 0) || T.water < 14));
    if (out) {
      T.off = 1; if (mode !== 'run' && !T.fires && dark) file.kumbhalgarh.act(g, 'fires');
      for (const u of me) { const foe = nearest(u, men(g, 1)), way = [S(36, 26), S(30, 29), S(24, 38), S(19, 48), REF], n = u.way || 0; if (n < 4 && far(u, way[n]) < 3) u.way = n + 1; const to = way[u.way || 0]; if (u !== P && foe && P && far(foe, P) < 7) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order || u.order.t === 'move') flee(g, u, to); }
      return;
    }
    const inn = men(g, 1).filter((u) => u.x > O + 38 && u.x < O + 57 && u.y > O + 15 && u.y < O + 34);
    me.forEach((u, k) => { if (u.def.hero && u.hp < u.maxHp * 0.5) { flee(g, u, S(42, 20)); return; } const foe = nearest(u, inn), to = k % 2 ? S(54, 25) : S(48, 31); if (foe) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order && far(u, to) > 4) g.cmdMove([u], to.x, to.y, true); });
  },
  lasthunt(g, mode, me) {
    const T = g.task, camp = g.byId.get(T.camp), P = one(g, 'pratap'); if (!P) return;
    const G = [[70, -40], [40, -26], [36, 12], [62, 38], [98, 28], [104, -14]].map(([s, d]) => slant(s, d)), foes = men(g, 1), cols = foes.filter((u) => u.col !== undefined), here = G[T.at];
    if (camp && !camp.dead) { const f = g.players[0].res.food; if (camp.queue.length < 2 && f >= 80) g.cmdTrain(camp, f % 2 || me.length % 3 ? 'mewarhorse' : 'bhil'); }
    if (mode === 'charge') { const p = T.posts.findIndex((q) => !q.taken); march(g, me, nearest(P, foes.filter((u) => u.hold === p)) || slant(26, 40), 1); return; }
    if (!T.home) {
      const safe = (n) => cols.reduce((m, u) => Math.min(m, far(u, G[n])), 99), near_ = safe(T.at);
      if (mode === 'move' && camp && !T.move && (T.smoke > 0.75 || near_ < 12)) { const n = [(T.at + 1) % 6, (T.at + 5) % 6].sort((a, b) => safe(b) - safe(a))[0]; if (safe(n) > near_ || T.smoke > 0.75) file.lasthunt.act(g, 'to' + n); }
      const foe = nearest(here, foes.filter((u) => far(u, here) < 9));
      for (const u of me) { if (foe && !(u.def.hero && u.hp < u.maxHp * 0.5)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (foe && u.def.hero && far(foe, u) < 7) flee(g, u, { x: u.x * 2 - foe.x, y: u.y * 2 - foe.y }); else if (far(u, here) > 6) flee(g, u, { x: here.x + 2, y: here.y + 2 }); }
      return;
    }
    if (me.length < 16 && g.time < T.home + 45) return; const p = T.posts.findIndex((q) => !q.taken), at = slant(...[[26, 40], [116, 40]][Math.max(0, p)]);
    for (const u of me) if (u.def.hero && u.hp < u.maxHp * 0.5) flee(g, u, here); else march(g, [u], nearest(at, foes.filter((q) => q.hold === p)) || at, 1);
  },
};
