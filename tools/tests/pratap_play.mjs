// The practice players for the campaign of Maharana Pratap, used by pratap.mjs and pratap_screens.cjs. PLAY[chapter](g, mode, own men) gives orders; ask it every second or so.
import * as file from '../../js/missions/pratap.js';
const O = 29;
export const GOOD = { haldighati: ['field', 'pass'], gogunda: ['roads'], mohi: ['wait'], dewair: ['fires', 'crowd'] }, BAD = { haldighati: ['rush', 'idle'], gogunda: ['town', 'idle'], mohi: ['early'], dewair: ['alone'] };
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
    if (mode !== 'rush' && (T.beat || T.drums) && (!T.total || g.time < T.drums + 200) && !close) { march(g, me, slant(86, 0)); return; } // the line forms again at the mouth of the pass, and rests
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
};
