// "All buildings, soldiers and studies" (docs/next-work-8.md, C2, and docs/next-work-9.md, 6): every soldier, building and study of a kingdom, with what each is strong and weak against. The page itself: js/almanacview.js.
// Everything is read from the numbers of the game (js/data.js, js/improve.js, js/vidya.js), so that the page can never say something else than what happens.
//   almanac(game)           plain data of a match: { soldiers, buildings, studies }, tested by tools/tests/almanac.mjs
//   almanac(book(realm))    the same before any match: everything that kingdom can ever have, in all four ages
//   kingdoms()              all kingdoms of Single Player, each once: { name, seat, flag, own: what only it has }
import { UNITS, BUILDINGS, BUILD_MENU, ageOf, nameOf, costOf } from './data.js';
import { IMPROVEMENTS, costNow, homeOf, idleHere } from './improve.js';
import { STUDIES, ROWS, knows } from './vidya.js';
import { barred, taken, mayTrain, KINGDOMS } from './kingdoms.js';
import { navigable } from './dock.js';
import { allOf } from './single.js';
import { HISTORY } from './history.js';

const KIND = { inf: 'men on foot', archer: 'archers and gunmen', cav: 'horsemen', chariot: 'chariots', elephant: 'elephants', gun: 'stone throwers and cannon', building: 'walls and houses', boat: 'boats' }; // villagers are nobody's match, and are not named
const FACE = { inf: 'spearman', archer: 'archer', cav: 'horseman', chariot: 'chariot', elephant: 'elephant', gun: 'thrower', building: 'house', boat: 'warboat' }; // whose picture stands for the whole kind
const ALSO = { spearman: ['Swordsman'] }; // what no single number says: he is cheap, and the swordsman hits nearly twice as hard
const often = (g, a, cls) => ((a.bonus && a.bonus[cls]) || (!g.mission && a.open && a.open[cls]) || 1);
// How many times as hard a strikes b.
const hits = (g, a, b) => often(g, a, b.cls) * (b.frail && a.projectile ? b.frail : 1) * (b.sheds && a.projectile && a.projectile !== 'ball' ? b.sheds : b.hewn && (a.cls === 'inf') ? b.hewn : 1);
const many = (l) => (l.some((w) => / and /.test(w)) ? l.join(', ') : l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l.at(-1) : l[0] || '');
const more = (t) => (/man$/i.test(t) ? t.slice(0, -2) + 'en' : /^Rider of/.test(t) ? t.replace('Rider', 'Riders') : /(Cannon|Breaker|Savar|Archer|Thrower|Chariot|Elephant|Guard|Caravan|Scout|Vaidya|Gun|Boat|Galbat|Ghurab|Horse)$/.test(t) ? t + 's' : t);

const houses = (g) => { const m = g.mission; return BUILD_MENU.filter((t) => { const d = BUILDINGS[t]; return !(m && m.builds && !m.builds.includes(t)) && !(m && ageOf(d, m) > g.players[0].age) && !(d.sacred && m) && !(barred(g, 0, t) && !taken(g, 0, t) && !(d.only && !m && g.ents.some((e) => e.type === t && e.owner === 0))) && !(d.wharf && !navigable(g)) && !d.unseen && !(d.studies && m && !m.learns); }); };
const inMatch = (g) => { // who can be trained, and where
  const out = new Map(), own = g.mission ? new Set(g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead).map((e) => e.type)) : new Set(); for (const h of new Set([...houses(g), ...own])) {
    const d = BUILDINGS[h], all = g.mission ? g.trains({ type: h, owner: 0, def: d, built: true, queue: [] }) : [...(d.trains || []), ...(d.sends || [])].filter((t) => mayTrain(g, 0, t));
    for (const t of all || []) if (UNITS[t] && !UNITS[t].unseen) { if (out.has(t)) out.get(t).push(h); else out.set(t, [h]); }
  } return out;
};
export function almanac(g) {
  const p = g.players[0], age = p.age, men = inMatch(g), later = (d) => { const a = ageOf(d, g.mission); return a > age ? a : 0; };
  const foes = g.mission ? [...new Set(g.ents.filter((e) => e.kind === 'unit' && g.foe(e.owner, 0) && !e.def.hero).map((e) => e.type))] : Object.keys(UNITS).filter((t) => !UNITS[t].unseen && ((UNITS[t].cost && Object.keys(UNITS[t].cost).length && BUILD_MENU.some((b) => (BUILDINGS[b].trains || []).includes(t)))) && mayTrain(g, 1, t));
  const soldiers = [...men].map(([t, at]) => {
    const d = UNITS[t], kinds = d.walls ? ['building'] : Object.keys(KIND).filter((c) => d.atk > 0 && often(g, d, c) >= 1.25).sort((a, b) => often(g, d, b) - often(g, d, a)), strong = kinds.map((c) => KIND[c]);
    const fear = d.cls === 'villager' || d.unarmed ? [] : foes.filter((f) => UNITS[f].atk > 0 && !UNITS[f].walls && UNITS[f].cls !== 'villager' && !(UNITS[f].until < age) && hits(g, UNITS[f], d) >= 1.25).sort((a, b) => hits(g, UNITS[b], d) - hits(g, UNITS[a], d) || UNITS[a].name.length - UNITS[b].name.length);
    const named = [...foes.filter((f) => (ALSO[t] || []).includes(UNITS[f].name)), ...fear].filter((f, n, all) => all.findIndex((q) => UNITS[q].name === UNITS[f].name) === n).slice(0, 4), weak = named.map((f) => more(UNITS[f].name)); if (d.near && !g.mission) weak.push('whoever comes close');
    return { type: t, name: d.name, cost: d.cost, age: later(d), from: ageOf(d, g.mission), at: at.map((h) => BUILDINGS[h].name), home: at[0], says: d.desc, tale: HISTORY.soldiers[t] || '', beats: kinds.map((c) => FACE[c]), fears: named, strong: many(strong), weak: d.heals ? 'everybody: he has no weapon' : many(weak), gone: !g.mission && d.until < age };
  }).filter((x) => !x.gone && UNITS[x.type].cls !== 'villager').sort((a, b) => !!UNITS[a.type].boat - !!UNITS[b.type].boat || !!UNITS[a.type].unarmed - !!UNITS[b.type].unarmed || !!UNITS[a.type].caravan - !!UNITS[b.type].caravan);
  const buildings = houses(g).map((t) => {
    const d = BUILDINGS[t], from = ageOf(d, g.mission), who = [...men].filter(([, at]) => at.includes(t)).map(([u]) => u), bane = d.sacred ? [] : foes.filter((f) => UNITS[f].atk > 0 && !(UNITS[f].until < age) && often(g, UNITS[f], 'building') >= 2).sort((a, b) => often(g, UNITS[b], 'building') - often(g, UNITS[a], 'building')).slice(0, 4);
    return { type: t, name: nameOf(t, Math.max(age, from)), cost: g.costFor(0, t), age: later(d), from, says: d.desc, tale: HISTORY.buildings[t] || '', trains: d.trains || d.sends ? many(who.map((u) => more(UNITS[u].name))) : '', raises: who, strong: d.atk ? 'whoever comes near' : '', weak: many(bane.map((f) => more(UNITS[f].name))), fears: bane };
  });
  const studies = []; if (houses(g).some((t) => BUILDINGS[t].studies)) for (const r of ROWS) for (const k of Object.keys(STUDIES)) if (STUDIES[k].row === r.key) { const s = STUDIES[k]; studies.push({ type: k, name: s.name, cost: s.cost, age: s.age > age ? s.age : 0, from: s.age || 1, at: 'Vidyapitha', home: 'vidya', tale: HISTORY.studies[k] || '', group: r.name, says: s.does, known: knows(p, k), needs: s.needs && !knows(p, s.needs) ? STUDIES[s.needs].name : '' }); }
  const open = !g.mission || (g.task && g.task.village); if (open) for (const k of Object.keys(IMPROVEMENTS)) { const s = IMPROVEMENTS[k], home = homeOf(g, k); if (s.unseen || idleHere(g, k) || (s.free && g.rules) || !BUILDINGS[home] || BUILDINGS[home].unseen) continue; const before = s.after && home === 'smithy' && !(p.known || []).includes(s.after) ? IMPROVEMENTS[s.after].name : ''; studies.push({ type: k, name: s.name, cost: costNow(g, k), age: s.age > age ? s.age : 0, from: s.age || 1, at: home === 'gate_x' ? 'gate' : BUILDINGS[home].name, home, tale: HISTORY.studies[k] || '', group: 'In your buildings', says: s.does, known: (p.known || []).includes(k), needs: before }); }
  return { soldiers, buildings, studies };
}
// A match that nobody plays, with just as much of a game as the rules above ask for: that kingdom in its first village, beside broad water, with all ages before it.
export function book(realm) {
  return { mission: null, rules: null, ents: [], map: { waters: { list: [[0]] } }, players: [{ realm, age: 1, known: [] }, { realm: '', age: 1, known: [] }], costFor: (_, t) => costOf(t, ageOf(BUILDINGS[t])), foe: (a, b) => a !== b };
}
export function kingdoms() {
  const by = new Map(); for (const age of [1, 2, 3, 4]) for (const k of allOf(age)) { const was = by.get(k.name); if (!was) by.set(k.name, { ...k }); else { was.flag ||= k.flag; was.seat ||= k.seat; } }
  return [...by.values()].map((k) => ({ ...k, own: (KINGDOMS[k.name] || []).filter((t) => !(UNITS[t] || BUILDINGS[t]).unseen).map((t) => (UNITS[t] || BUILDINGS[t]).name) })).sort((a, b) => (a.name < b.name ? -1 : 1));
}
