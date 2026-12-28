// "Your kingdom" (docs/next-work-8.md, C2): a page of the menu with every soldier, building and study the player's kingdom has in this match, with what each is strong and weak against.
// Everything is read from the numbers of the game (js/data.js, js/improve.js, js/vidya.js), so that the page can never say something else than what happens.
//   almanac(game)           plain data: { soldiers, buildings, studies }, tested by tools/tests/almanac.mjs
//   allPage(app)            builds the page once; app.showAll(true) opens it, js/pause.js and index.html have the buttons
import { UNITS, BUILDINGS, BUILD_MENU, AGES, RES, ageOf, nameOf } from './data.js';
import { IMPROVEMENTS, costNow, homeOf, idleHere } from './improve.js';
import { STUDIES, ROWS, knows } from './vidya.js';
import { barred, taken, mayTrain } from './kingdoms.js';
import { navigable } from './dock.js';
import { pages } from './howto.js';
import { pic } from './fresh.js';

const KIND = { inf: 'men on foot', archer: 'archers and gunmen', cav: 'horsemen', chariot: 'chariots', elephant: 'elephants', gun: 'stone throwers and cannon', building: 'walls and houses', boat: 'boats' }; // villagers are nobody's match, and are not named
const ALSO = { spearman: ['Swordsman'] }; // what no single number says: he is cheap, and the swordsman hits nearly twice as hard
const often = (g, a, cls) => ((a.bonus && a.bonus[cls]) || (!g.mission && a.open && a.open[cls]) || 1);
// How many times as hard a strikes b.
const hits = (g, a, b) => often(g, a, b.cls) * (b.frail && a.projectile ? b.frail : 1) * (b.sheds && a.projectile && a.projectile !== 'ball' ? b.sheds : b.hewn && (a.cls === 'inf') ? b.hewn : 1);
const many = (l) => (l.some((w) => / and /.test(w)) ? l.join(', ') : l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l.at(-1) : l[0] || '');
const more = (t) => (/man$/i.test(t) ? t.slice(0, -2) + 'en' : /^Rider of/.test(t) ? t.replace('Rider', 'Riders') : /(Cannon|Ram|Savar|Archer|Thrower|Chariot|Elephant|Guard|Caravan|Scout|Vaidya|Gun)$/.test(t) ? t + 's' : t);

const houses = (g) => { const m = g.mission; return BUILD_MENU.filter((t) => { const d = BUILDINGS[t]; return !(m && m.builds && !m.builds.includes(t)) && !(m && ageOf(d, m) > g.players[0].age) && !(d.sacred && m) && !(barred(g, 0, t) && !taken(g, 0, t) && !(d.only && !m && g.ents.some((e) => e.type === t && e.owner === 0))) && !(d.wharf && !navigable(g)) && !d.unseen && !(d.studies && m && !m.learns); }); };
const inMatch = (g) => { // who can be trained, and where
  const out = new Map(), own = g.mission ? new Set(g.ents.filter((e) => e.kind === 'building' && e.owner === 0 && !e.dead).map((e) => e.type)) : new Set(); for (const h of new Set([...houses(g), ...own])) {
    const d = BUILDINGS[h], all = g.mission ? g.trains({ type: h, owner: 0, def: d, built: true, queue: [] }) : [...(d.trains || []), ...(d.sends || [])].filter((t) => mayTrain(g, 0, t));
    for (const t of all || []) if (UNITS[t] && !UNITS[t].unseen) { if (out.has(t)) out.get(t).push(h); else out.set(t, [h]); }
  } return out;
};
export function almanac(g) {
  const p = g.players[0], age = p.age, men = inMatch(g), later = (d) => { const a = ageOf(d, g.mission); return a > age ? a : 0; };
  const foes = g.mission ? [...new Set(g.ents.filter((e) => e.kind === 'unit' && g.foe(e.owner, 0) && !e.def.hero).map((e) => e.type))] : Object.keys(UNITS).filter((t) => !UNITS[t].unseen && ((UNITS[t].cost && Object.keys(UNITS[t].cost).length && [...Object.values(BUILDINGS)].some((b) => (b.trains || []).includes(t)))) && mayTrain(g, 1, t));
  const soldiers = [...men].map(([t, at]) => {
    const d = UNITS[t], strong = Object.keys(KIND).filter((c) => d.atk > 0 && often(g, d, c) >= 1.25).sort((a, b) => often(g, d, b) - often(g, d, a)).map((c) => KIND[c]); if (d.walls) strong.splice(0, 9, KIND.building);
    const fear = d.cls === 'villager' || d.unarmed ? [] : foes.filter((f) => UNITS[f].atk > 0 && !UNITS[f].walls && UNITS[f].cls !== 'villager' && !(UNITS[f].until < age) && hits(g, UNITS[f], d) >= 1.25).sort((a, b) => hits(g, UNITS[b], d) - hits(g, UNITS[a], d) || UNITS[a].name.length - UNITS[b].name.length).map((f) => UNITS[f].name);
    const weak = [...new Set([...(ALSO[t] || []).filter((n) => foes.some((f) => UNITS[f].name === n)), ...fear])].slice(0, 4).map(more); if (d.near && !g.mission) weak.push('whoever comes close');
    return { type: t, name: d.name, cost: d.cost, age: later(d), at: at.map((h) => BUILDINGS[h].name), says: d.desc, strong: many(strong), weak: d.heals ? 'everybody: he has no weapon' : many(weak), gone: !g.mission && d.until < age };
  }).filter((x) => !x.gone && UNITS[x.type].cls !== 'villager').sort((a, b) => !!UNITS[a.type].unarmed - !!UNITS[b.type].unarmed || !!UNITS[a.type].caravan - !!UNITS[b.type].caravan);
  const buildings = houses(g).map((t) => { const d = BUILDINGS[t], who = [...men].filter(([, at]) => at.includes(t)).map(([u]) => more(UNITS[u].name)); return { type: t, name: nameOf(t, age), cost: g.costFor(0, t), age: later(d), says: d.desc, trains: d.trains || d.sends ? many(who) : '' }; });
  const studies = []; if (houses(g).some((t) => BUILDINGS[t].studies)) for (const r of ROWS) for (const k of Object.keys(STUDIES)) if (STUDIES[k].row === r.key) { const s = STUDIES[k]; studies.push({ type: k, name: s.name, cost: s.cost, age: s.age > age ? s.age : 0, at: 'Vidyapitha', group: r.name, says: s.does, known: knows(p, k), needs: s.needs && !knows(p, s.needs) ? STUDIES[s.needs].name : '' }); }
  const open = !g.mission || (g.task && g.task.village); if (open) for (const k of Object.keys(IMPROVEMENTS)) { const s = IMPROVEMENTS[k], home = homeOf(g, k); if (s.unseen || idleHere(g, k) || (s.free && g.rules) || !BUILDINGS[home] || BUILDINGS[home].unseen) continue; const before = s.after && home === 'smithy' && !(p.known || []).includes(s.after) ? IMPROVEMENTS[s.after].name : ''; studies.push({ type: k, name: s.name, cost: costNow(g, k), age: s.age > age ? s.age : 0, at: home === 'gate_x' ? 'gate' : BUILDINGS[home].name, group: 'In your buildings', says: s.does, known: (p.known || []).includes(k), needs: before }); }
  return { soldiers, buildings, studies };
}

const $ = (id) => document.getElementById(id), esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
export function allPage(app) {
  const sheet = document.createElement('div'); sheet.id = 'menu-all'; sheet.className = 'sheet closed'; sheet.hidden = true; sheet.setAttribute('aria-label', 'Your kingdom');
  const LEAFS = [['soldiers', 'Soldiers'], ['buildings', 'Buildings'], ['studies', 'Studies']];
  sheet.innerHTML = `<div class="how"><div class="how-leafs" role="group" aria-label="Pages">${LEAFS.map(([k, n]) => `<button class="plain" type="button" data-how="${k}">${n}</button>`).join('')}</div>${LEAFS.map(([k]) => `<div class="how-page tale" data-how-page="${k}" tabindex="-1" hidden></div>`).join('')}<button class="how-on" type="button" aria-label="Further down" hidden></button></div><button class="primary" type="button">Back</button>`;
  $('menu-keys').after(sheet); const show = pages(sheet.querySelector('.how')), leaf = (k) => sheet.querySelector(`[data-how-page="${k}"]`);
  const price = (c, age) => `<em class="cost">${RES.filter((r) => c[r]).map((r) => `<i class="${r}">${c[r]}</i>`).join('')}</em>${age ? `<em class="lock">Needs the ${AGES[age].name}</em>` : ''}`;
  const one = (x, img, lines) => `<div class="one${x.age || x.needs ? ' later' : ''}"><span class="chip">${img}</span><div><b>${esc(x.name)}</b> ${x.known ? '<em class="lock">Known</em>' : price(x.cost, x.age)}${x.needs && !x.age ? `<em class="lock">Needs ${esc(x.needs)}</em>` : ''}<p>${esc(x.says)}</p>${lines}</div></div>`;
  const line = (word, what, cls) => (what ? `<p class="${cls}"><u>${word}</u> ${esc(what)}</p>` : '');
  sheet.querySelector('.primary').addEventListener('click', () => app.showAll(false));
  return (on) => {
    sheet.hidden = !on; if (!on) return; const g = app.game, a = almanac(g), age = g.players[0].age;
    leaf('soldiers').innerHTML = a.soldiers.length ? `<div class="many">${a.soldiers.map((x) => one(x, `<img data-pic="unit:${x.type}:0" alt="">`, line('Strong against', x.strong, 'good') + line('Weak against', x.weak, 'bad') + line('Comes from', many(x.at), 'from'))).join('')}</div>` : '<p>Nobody is trained in this battle.</p>';
    leaf('buildings').innerHTML = a.buildings.length ? `<p class="top">Walls and houses fear elephants, rams, stone throwers and cannon most of all.</p><div class="many">${a.buildings.map((x) => one(x, `<img data-pic="building:${x.type}:0:${Math.max(age, x.age)}" alt="">`, line('Trains', x.trains, 'from'))).join('')}</div>` : '<p>Nothing is built in this battle.</p>';
    const groups = [...new Set(a.studies.map((x) => x.group))]; leaf('studies').innerHTML = a.studies.length ? groups.map((n) => `<h3>${esc(n)}</h3><div class="many">${a.studies.filter((x) => x.group === n).map((x) => one(x, `<img src="${pic(`assets/ui/i_${(IMPROVEMENTS[x.type] || {}).pic || x.type}.png`)}" alt="">`, line('At the', x.at, 'from'))).join('')}</div>`).join('') : '<p>Nothing is studied in this battle.</p>';
    app.ui.fillPics(sheet); show('soldiers');
  };
}
