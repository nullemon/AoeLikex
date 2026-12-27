// The practice players for the campaign of Maharana Pratap, used by pratap.mjs and pratap_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/pratap.js';
import { O } from '../../js/missions/kit.js';
import { withVillage } from './village_play.mjs';
import { RAMPART, inFort } from '../../js/missions/pratap_sieges.js';
import KHAMNOR from '../../js/lands/haldighati.js';
import BASIN from '../../js/lands/gogunda.js';
import NAAL from '../../js/lands/dewair.js';
import HILLS from '../../js/lands/lasthunt.js';
export const SLOW = { haldighati: 'together' }; // the plan of the slow hand in tests/village.mjs: a beginner keeps the whole army in one body
export const GOOD = { haldighati: ['field', 'pass'], gogunda: ['roads'], mohi: ['wait'], dewair: ['fires', 'crowd'], chittor: ['hold', 'sally'], kumbhalgarh: ['wait', 'soon'], lasthunt: ['move'] }, BAD = { haldighati: ['rush', 'idle'], gogunda: ['town', 'idle'], mohi: ['early'], dewair: ['alone'], chittor: ['torch', 'out', 'idle'], kumbhalgarh: ['run', 'stay'], lasthunt: ['stay', 'charge'] };
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y), S = (x, y) => ({ x: x + O, y: y + O }), slant = (s, d) => S((s + d) / 2, (s - d) / 2);
export const men = (g, o) => g.ents.filter((e) => e.kind === 'unit' && !e.dead && !e.fled && !e.base && e.owner === o), one = (g, type) => men(g, 0).find((u) => u.type === type);
const nearest = (at, list) => list.reduce((b, e) => (!b || far(e, at) < far(b, at) ? e : b), null);
const march = (g, us, to, slack = 5) => { for (const u of us) if (!u.order && far(u, to) > slack) g.cmdMove([u], to.x, to.y, true); };
const flee = (g, u, to) => { if (!u.order || u.order.t !== 'move' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 6) g.cmdMove([u], to.x, to.y, false); };

// Haldighati as a newcomer plays it: everybody together at one group after the other, back to the pass while it is quiet; the Maharana behind his men, and into the pass when he is wounded. home: he rides home when he can
const middle = (us) => ({ x: us.reduce((s, u) => s + u.x, 0) / us.length, y: us.reduce((s, u) => s + u.y, 0) / us.length });
const all = (g, us, to, fight, slack) => { const w = us.filter((u) => far(u, to) > slack && (!u.order || u.order.t === 'attack' || Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5)); if (w.length > us.length * 0.3) g.cmdMove(us, to.x, to.y, fight); };
function together(g, mode, me) {
  const T = g.task, P = one(g, 'pratap'), foes = men(g, 1); if (!P) return; const { Mouth, Balicha } = KHAMNOR.marks, mouth = S(...Mouth), back = { x: mouth.x + 3, y: mouth.y + 6 }, army = me.filter((u) => u !== P), m = middle(army.length ? army : [P]);
  if (mode === 'home' && T.offer && !T.given) { g.mission.act(g, 'umbrella'); return; } if (T.way && mode === 'home') { all(g, [P], S(...Balicha), false, 4); return; }
  const near = foes.filter((u) => far(u, m) < 13), body = T.firm ? 5 : [0, 2, 1, 3].find((k) => T.bodies[k].state < 2 && foes.some((u) => u.body === k)), prey = foes.filter((u) => u.body === body);
  all(g, [P], P.hp < P.maxHp * 0.6 || T.drums ? back : { x: m.x + 2, y: m.y + 4 }, false, 5);
  const aim = near.length ? near : !T.beat && !T.drums ? prey : T.total > 1 ? foes : null; if (aim && aim.length) all(g, army, middle(aim), true, 2); else all(g, army, mouth, true, 6);
}

export const PLAY = {
  haldighati(g, mode, me) {
    if (mode === 'together' || mode === 'home') return together(g, mode, me);
    const T = g.task, P = one(g, 'pratap'), { Mouth, Balicha } = KHAMNOR.marks, back = S(Mouth[0] + 2, Mouth[1] + 5); if (mode === 'idle' || !P) return;
    if (mode === 'pass' && T.offer && !T.given) file.haldighati.act(g, 'umbrella');
    if (mode === 'pass' && T.way) { flee(g, P, S(...Balicha)); march(g, me.filter((u) => u !== P), S(Mouth[0] - 2, Mouth[1] - 2)); return; }
    if (P.hp < P.maxHp * 0.5) P.weak = 1; else if (P.hp > P.maxHp * 0.85) P.weak = 0; const hurt = mode !== 'rush' && P.weak; if (hurt) flee(g, P, back);
    if (mode === 'field' && T.offer && !T.given && P.hp < P.maxHp * 0.3) file.haldighati.act(g, 'umbrella');
    const foes = men(g, 1), body = mode === 'rush' ? 3 : T.firm ? 5 : [0, 2, 1, 3].find((k) => T.bodies[k].state < 2 && foes.some((u) => u.body === k));
    const close = nearest(P, foes.filter((u) => far(u, nearest(u, me)) < 9)), aim = close || nearest(P, foes.filter((u) => u.body === body)) || nearest(P, foes);
    if (mode !== 'rush' && (T.beat || T.next || T.drums) && !(T.total > 1 && g.time > T.last + 20) && !close) { march(g, me, S(...Mouth)); return; } // the line forms again at the mouth of the pass, and rests
    if (aim) march(g, me.filter((u) => !(hurt && u === P)), aim, 1);
  },
  gogunda(g, mode, me) {
    const T = g.task, P = one(g, 'pratap'); if (mode === 'idle' || !P || T.gone) return;
    if (mode === 'town') { march(g, me, S(55, 55)); return; }
    const wait = ['North', 'East', 'West'].map((k) => S(...BASIN.marks[k])), carts = g.ents.filter((e) => e.type === 'supplycart' && !e.dead && !e.left), order = [2, 0, 1, 2, 1, 0];
    const c = nearest(P, carts.filter((e) => far(e, S(55, 55)) > 19)), hurt = P.hp < P.maxHp * 0.45;
    if (hurt) for (const u of me) if (u !== P && u.order && u.order.t !== 'attack') u.order = null;
    if (me.some((u) => far(u, S(55, 55)) < 19)) for (const u of me) if (far(u, S(55, 55)) < 20) flee(g, u, wait[order[T.n % 6]]);
    if (c && far(c, P) < 16) { const foe = nearest(c, men(g, 1).filter((u) => far(u, c) < 8)); for (const u of me) if (!(hurt && u === P)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], (foe || c).x, (foe || c).y, true); } }
    else { const to = c ? wait[c.road] : wait[order[T.n % 6]]; for (const u of me) if (far(u, to) > 5 && (!u.order || (u.order.t === 'move' && Math.hypot(u.order.x - to.x, u.order.y - to.y) > 5))) g.cmdMove([u], to.x, to.y, false); }
    if (hurt) { const foe = nearest(P, men(g, 1)); if (foe && far(foe, P) < 8) g.cmdMove([P], P.x * 2 - foe.x, P.y * 2 - foe.y, false); }
  },
  mohi(g, mode, me) {
    const T = g.task, P = one(g, 'pratap'), beg = g.ents.find((e) => e.type === 'mujahidbeg' && !e.dead); if (!P) return;
    if (mode === 'wait' && !T.free) { // one patrol after another, where nobody hears it
      if (g.byId.get(T.fire).lit) { for (const u of me) flee(g, u, S(5, 58)); return; }
      const lair = S(5, 58), foes = men(g, 1), busy = foes.filter((u) => u.ride === undefined), prey = nearest(P, foes.filter((u) => u.ride !== undefined && busy.every((b) => far(b, u) > 14) && far(u, S(36, 36)) > 15 && far(u, P) < 26));
      for (const u of me) if (u.def.cls === 'cav') { if (prey) { if (!u.order || u.order.t === 'move') g.cmdMove([u], prey.x, prey.y, true); } else if (far(u, lair) > 5) flee(g, u, lair); }
      return;
    }
    const hurt = mode === 'wait' && P.hp < P.maxHp * 0.45; if (hurt) flee(g, P, S(16, 55));
    const aim = nearest(P, men(g, 1).filter((u) => u.at === 'post')) || beg; if (aim) march(g, me.filter((u) => !(hurt && u === P)), aim, 1);
  },
  dewair(g, mode, me) {
    const T = g.task, k = T.posts.findIndex((p) => !p.taken), P = one(g, 'pratap'), A = one(g, 'amarsingh'); if (!P || !A) return;
    if (k < 0) { for (const u of [P, A]) { const f = nearest(u, men(g, 1)); if (u.hp < u.maxHp * 0.5 && f && far(f, u) < 8) flee(g, u, { x: u.x * 2 - f.x, y: u.y * 2 - f.y }); }
      const foe = nearest(P, men(g, 1).filter((u) => u.at === 4 && far(u, S(...NAAL.marks.Dewair)) < 16)); for (const u of me) if (!u.order) { const to = foe && !(u.def.hero && u.hp < u.maxHp * 0.5) ? foe : S(...NAAL.marks.Dewair); if (far(u, to) > 6 || foe) g.cmdMove([u], to.x, to.y, true); } return; }
    const p = T.posts[k], fire = g.byId.get(p.fire), foes = men(g, 1).filter((u) => u.at === k || u.at === 4 || u.news);
    // a breath before the next post, as long as it sleeps and somebody is badly hurt
    if (mode !== 'alone' && k > 0 && !p.alert && !p.warned && !foes.some((u) => far(u, P) < 14) && me.reduce((s, u) => s + u.hp / u.maxHp, 0) / me.length < 0.85 && g.time < T.posts[k - 1].taken + 60) return;
    if (mode === 'alone') { march(g, [P], nearest(P, foes) || fire, 1); return; }
    for (const u of [P, A]) if (u.hp < u.maxHp * 0.6) u.weak = 1; else if (u.hp > u.maxHp * 0.8) u.weak = 0;
    const hurt = [P, A].filter((u) => u.weak), safe = me.filter((u) => !u.def.hero).sort((a, b) => far(b, fire) - far(a, fire))[0];
    for (const u of hurt) { const foe = nearest(u, foes); if (foe && far(foe, u) < 7) flee(g, u, safe && far(safe, foe) > far(u, foe) ? safe : S(...NAAL.marks.Start)); }
    const rest = me.filter((u) => !hurt.includes(u)), slow = rest.filter((u) => u.type !== 'horseman'), mid = { x: slow.reduce((s, u) => s + u.x, 0) / (slow.length || 1), y: slow.reduce((s, u) => s + u.y, 0) / (slow.length || 1) };
    if (mode === 'fires') { // the horsemen wait for the others, and then ride straight to the beacon
      const near_ = slow.length && far(mid, fire) < 15, to = near_ ? { x: fire.x + 1, y: fire.y + 1 } : slow.length ? mid : fire;
      for (const u of rest) if (u.type === 'horseman' && far(u, to) > 3 && (!u.order || (near_ && u.order.t === 'amove'))) g.cmdMove([u], to.x, to.y, !near_);
    } else march(g, rest.filter((u) => u.type === 'horseman'), nearest(mid, foes) || fire, 1);
    const aim = nearest(mid, foes) || fire;
    march(g, slow, aim, 1);
  },
  chittor(g, mode, me) {
    if (mode === 'idle') return; const c = g.time % 124, dark = c > 72, foes = men(g, 1).filter((u) => u.type !== 'siegegun'), heart = S(56, 39), J = me.filter((u) => u.def.hero);
    if (mode === 'hall') { // everybody beside the hall, and nobody at the wall
      const at = S(53, 43), foe = nearest(at, foes.filter((u) => far(u, S(50, 42)) < 13));
      for (const u of me) if (u.def.hero) { if (far(u, S(46, 37)) > 3) flee(g, u, S(46, 37)); } else if (foe) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order && far(u, at) > 4) g.cmdMove([u], at.x, at.y, true);
      return;
    }
    if (mode === 'out') { const gun = nearest(S(68, 40), men(g, 1).filter((u) => u.type === 'siegegun')); if (gun) march(g, me, gun, 1); return; }
    const gaps = []; for (const [x, y] of RAMPART) { const b = g.byId.get(g.map.occ[g.map.idx(O + x, O + y)]); if (!b || b.dead || !b.built) gaps.push(S(x, y)); }
    if (dark) {
      if (!g.task.sent) { const masons = g.ents.filter((e) => e.kind === 'unit' && e.owner === 0 && !e.dead && e.type === 'villager'), open = g.ents.filter((e) => e.type === 'wall' && e.owner === 0 && !e.dead && !e.built); if (masons.length && open.length) g.cmdBuild(masons, nearest(masons[0], open)); } // the masons wait for a word: the panel says so
      const head = g.ents.filter((e) => e.type.startsWith('trench') && !e.dead).sort((a, b) => far(a, heart) - far(b, heart))[0];
      for (const u of J) if (mode === 'torch' && gaps.length) flee(g, u, nearest(u, gaps)); else flee(g, u, S(52, 41));
      if (mode === 'sally' && c < 108 && head && far(head, heart) < 26 && !gaps.length) { const go = me.filter((u) => u.type === 'swordsman'); for (const u of go) if (!u.order || u.order.t === 'move') g.cmdAttack([u], head); }
      else for (const u of me) if (!u.def.hero && far(u, heart) > 6) flee(g, u, heart); return;
    }
    const men_ = me.filter((u) => !u.def.hero), mid = { x: men_.reduce((t, u) => t + u.x, 0) / (men_.length || 1), y: men_.reduce((t, u) => t + u.y, 0) / (men_.length || 1) }; // everybody together, at the enemy who is nearest to the middle of the men
    const inn = foes.filter((f) => inFort(f.x - O, f.y - O)), all = nearest(mid, inn);
    for (const u of me) {
      if (u.def.hero && u.hp < u.maxHp * 0.6) { flee(g, u, S(49, 37)); continue; }
      const foe = nearest(u, inn.filter((f) => far(f, u) < 7)) || all, gap = nearest(mid, gaps), at = gap ? { x: gap.x - (gap.x > S(65, 0).x ? 3 : 0), y: gap.y + (gap.x > S(65, 0).x ? 0 : 3) } : heart;
      if (foe) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order && far(u, at) > 4) g.cmdMove([u], at.x, at.y, true);
    }
  },
  kumbhalgarh(g, mode, me) {
    const T = g.task, c = g.time % 106, dark = c > 60, left = T.watch.filter((w) => !w).length, P = one(g, 'pratap'), REF = S(8, 29);
    const out = mode === 'run' ? 1 : mode === 'stay' ? 0 : T.off || T.known || (dark && c < 72 && (left <= (mode === 'soon' ? 1 : 0) || T.water < 14));
    if (out) {
      T.off = 1; if (mode !== 'run' && !T.fires && dark) file.kumbhalgarh.act(g, 'fires');
      for (const u of me) { const foe = nearest(u, men(g, 1)), way = [S(51, 43), S(34, 43), S(23, 36), S(15, 32), REF], n = u.way || 0; if (n < 4 && far(u, way[n]) < 3) u.way = n + 1; const to = way[u.way || 0]; if (u !== P && foe && P && far(foe, P) < 7) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order || u.order.t === 'move') flee(g, u, to); }
      return;
    }
    const inn = men(g, 1).filter((u) => u.x > O + 49 && u.x < O + 83 && u.y > O + 21 && u.y < O + 56);
    me.forEach((u, k) => { if (u.def.hero && u.hp < u.maxHp * 0.5) { flee(g, u, S(58, 43)); return; } const foe = nearest(u, inn), to = k % 2 ? S(79, 43) : S(69, 53); if (foe) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (!u.order && far(u, to) > 4) g.cmdMove([u], to.x, to.y, true); });
  },
  lasthunt(g, mode, me) {
    const T = g.task, camp = g.byId.get(T.camp), P = one(g, 'pratap'); if (!P) return;
    const G = ['Awargarh', 'Ubeshwar', 'Girwa', 'Dhebar', 'Chavand', 'Parsad'].map((k) => S(...HILLS.marks[k])), foes = men(g, 1), cols = foes.filter((u) => u.col !== undefined), here = G[T.at];
    if (camp && !camp.dead) { const f = g.players[0].res.food; if (camp.queue.length < 2 && f >= 80) g.cmdTrain(camp, f % 2 || me.length % 3 ? 'mewarhorse' : 'bhil'); }
    if (mode === 'charge') { const p = T.posts.findIndex((q) => !q.taken); march(g, me, nearest(P, foes.filter((u) => u.hold === p)) || S(...HILLS.marks.Udaipur), 1); return; }
    if (!T.home) {
      const safe = (n) => cols.reduce((m, u) => Math.min(m, far(u, G[n]), far(u, { x: (G[n].x + here.x) / 2, y: (G[n].y + here.y) / 2 })), 99), near_ = safe(T.at);
      if (mode === 'move' && camp && !T.move && (T.smoke > 0.75 || near_ < 12)) { const n = [(T.at + 1) % 6, (T.at + 5) % 6].sort((a, b) => safe(b) - safe(a))[0]; if (safe(n) > near_ || T.smoke > 0.75) file.lasthunt.act(g, 'to' + n); }
      const mates = me.filter((u) => u !== P && far(u, P) < 12).length, foe = nearest(here, foes.filter((u) => far(u, here) < 9)) || (mates > 5 ? nearest(P, foes.filter((u) => u.hold === undefined && far(u, P) < 8)) : null);
      const slowest = me.filter((u) => u.type === 'bhil' && far(u, here) > 5).sort((a, b) => far(a, P) - far(b, P))[0];
      for (const u of me) { if (foe && !(u.def.hero && u.hp < u.maxHp * 0.6)) { if (!u.order || u.order.t === 'move') g.cmdMove([u], foe.x, foe.y, true); } else if (foe && u.def.hero && far(foe, u) < 9) { const back = me.filter((v) => v !== u && far(v, u) < 25).sort((a, b) => far(b, foe) - far(a, foe))[0]; flee(g, u, back && far(back, foe) > far(u, foe) + 1 ? back : { x: u.x * 2 - foe.x, y: u.y * 2 - foe.y }); } else if (u === P && far(u, here) > 6 && slowest) { if (far(u, slowest) > 4) flee(g, u, slowest); } /* he rides with his men, not ahead of them */ else if (far(u, here) > 6) flee(g, u, { x: here.x + 2, y: here.y + 2 }); }
      return;
    }
    if (T.free) { const U = S(...HILLS.marks.Udaipur), R = foes.filter((u) => u.rally); for (const u of me) { if (u.def.hero && u.hp < u.maxHp * 0.5) { flee(g, u, { x: U.x - 4, y: U.y + 5 }); continue; } const t = R.length && nearest(u, R); if (t && far(t, U) < 14) march(g, [u], t, 1); else if (far(u, U) > 5) flee(g, u, U); } return; } // the last fight
    if (me.length < 16 && g.time < T.home + 45) return; const p = T.posts.findIndex((q) => !q.taken), at = S(...HILLS.marks[p > 0 ? 'Gogunda' : 'Udaipur']);
    for (const u of me) if (u.def.hero && u.hp < u.maxHp * 0.5) flee(g, u, here); else march(g, [u], nearest(at, foes.filter((q) => q.hold === p)) || at, 1);
  },
};
PLAY.chittor = withVillage(PLAY.chittor, { folk: false, build: [], train: { swordsman: 3, matchlockman: 1, rajput: 1 } }); // opens with a village
PLAY.haldighati = withVillage(PLAY.haldighati, { build: ['barracks', 'stable', 'range'], train: { swordsman: 2, rajput: 2, horseman: 2, bhil: 2, spearman: 2 }, villagers: 12 }); // opens with a village
PLAY.gogunda = withVillage(PLAY.gogunda, { build: ['barracks', 'stable', 'range'], train: { swordsman: 2, rajput: 2, horseman: 2, bhil: 2, spearman: 2 }, villagers: 12 }); // opens with a village
PLAY.mohi = withVillage(PLAY.mohi, { build: ['barracks', 'stable', 'range'], train: { swordsman: 2, rajput: 2, horseman: 2, bhil: 2, spearman: 2 }, villagers: 12 }); // opens with a village
PLAY.dewair = withVillage(PLAY.dewair, { build: ['barracks', 'stable', 'range'], train: { swordsman: 2, rajput: 2, horseman: 2, bhil: 2, spearman: 2 }, villagers: 12 }); // opens with a village
PLAY.kumbhalgarh = withVillage(PLAY.kumbhalgarh, { build: ['barracks', 'range'], train: { swordsman: 3, bhil: 2, archer: 1 }, villagers: 10 }); // opens with a village
PLAY.lasthunt = withVillage(PLAY.lasthunt, { build: ['barracks', 'stable'], train: { swordsman: 2, mewarhorse: 3, rajput: 1 }, villagers: 13 }); // opens with a village
