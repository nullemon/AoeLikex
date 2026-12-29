// The page at the end of a match, kept as the scribes of old India kept an account: leaves of palm in a carved frame (assets/account/), on them what happened and, in open matches at once and after a battle
// on a second page, the statistics. The numbers come from g.tally (js/tally.js) and players[n].got. Any number of sides: each has a column, a line in the curves and a row of its soldiers.
import { AGES, PLAYERS, UNITS, BUILDINGS, RES_LABEL } from './data.js';
import { IMPROVEMENTS } from './improve.js';
import { LEVEL_NAME } from './levels.js';
import { count, sum } from './tally.js';
import { stamped } from './fresh.js';

const $ = (id) => document.getElementById(id), esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`, many = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, ' ');
const NAME = 'account', sign = (k) => `<img src="${stamped(`assets/${NAME}/mark_${k === 'iron' ? 'gold' : k}.webp`)}" alt="">`;
const only = (o, want) => Object.fromEntries(Object.entries(o).filter(([k]) => UNITS[k] && !UNITS[k].hero && (UNITS[k].cls === 'villager') !== want));
const men = (o) => sum(only(o, true)), folk = (o) => sum(only(o, false));

// Under one picture stands everybody who fights with the same arms.
const SPEAR = ['spearman', 'javelin', 'cholaguard', 'phalangite'], GUNS = ['matchlockman', 'camelgun', 'owncamelgun'], ARMS = { inf: 'Swords', archer: 'Archers', cav: 'Horsemen', chariot: 'Chariots', elephant: 'Elephants', gun: 'Siege arms' };
const arm = (type) => (SPEAR.includes(type) ? ['spear', 'Spears'] : GUNS.includes(type) ? ['match', 'Muskets'] : [UNITS[type].cls, ARMS[UNITS[type].cls] || UNITS[type].name]);
// One plain line: which side was the stronger one at the end, and since when. Nothing when nobody was.
export function stronger(names, lines, step, from, time) {
  const N = Math.min(...lines.map((l) => l.length)), lead = (i) => { const v = lines.map((l) => l[i]), m = Math.max(...v), rest = Math.max(...v.filter((_, n) => n !== v.indexOf(m))); return m > 0 && m > rest * 1.1 ? v.indexOf(m) : -1; };
  let i = N - 1; const w = lead(i); if (w < 0) return N && lines.some((l) => l[i] > 0) ? lines.length > 2 ? 'No army was clearly the strongest at the end' : 'Both armies were equally strong at the end' : '';
  let since = i; for (; i >= 0; i--) { const q = lead(i); if (q === w) since = i; else if (q >= 0) break; }
  return `The ${lines.length > 2 ? 'strongest' : 'stronger'} army from ${since === 0 || (i < 0 && lines.length < 3) ? 'the beginning' : clock(Math.min(time, from + since * step))} on: ${names[w]}`;
}

// The pigments of the page, one for each side: red ochre, lapis, yellow ochre, green earth, in the order of the sides in the match.
const INKS = [[138, 44, 24], [32, 68, 118], [150, 98, 24], [74, 96, 52]], ink = (n) => `rgb(${INKS[n % 4].join()})`;

// Everything the page says, without the page: also for tools/tests/tally.mjs.
export function account(g, names = PLAYERS.map((p) => p.name)) {
  const T = g.tally, S = T.sides, battle = !!g.mission, rows = [], put = (pic, name, vals, how = {}) => { if (how.always || vals.some((v) => +v > 0)) rows.push({ pic, name, vals, ...how }); };
  const raised = S.some((s) => sum(s.raised)), got = g.players.map((p) => p.got || {}), all = { always: !battle };
  for (const r of ['food', 'wood', 'stone', 'iron']) put('g:' + r, `${RES_LABEL[r]} gathered`, got.map((q) => q[r] || 0), all);
  put('people', 'Villagers at most', S.map((s) => s.folk), all);
  if (battle) put('trained', 'Soldiers in all', S.map((s) => sum(s.came) - folk(s.came)), { always: true }); else put('trained', 'Soldiers in all', S.map((s) => men(s.came)), all); // with those who were there at the start: the kinds below make the same sum
  put('army', 'Largest army', S.map((s) => s.army), { always: true });
  put('lost', 'Soldiers lost', S.map((s) => men(s.lost)), { always: true, less: true });
  put('beat', 'Soldiers beaten', S.map((s) => men(s.beat)), { always: true });
  put('people', 'Villagers lost', S.map((s) => folk(s.lost)), { less: true });
  put('raised', 'Buildings raised', S.map((s) => sum(s.raised)), all);
  put('gone', 'Buildings lost', S.map((s) => sum(s.gone)), { always: !battle, less: true });
  put('razed', 'Buildings destroyed', S.map((s) => sum(s.razed)), all);
  put('learned', 'Improvements', S.map((s) => s.learned.length), all);
  if (!battle || S.some((s) => s.ages.length > 1)) rows.push({ pic: 'age', name: 'Age reached', vals: S.map((s) => AGES[s.ages.at(-1)[0]].name), when: S.map((s) => (s.ages.length > 1 ? `at ${clock(s.ages.at(-1)[1])}` : 'from the start')) });
  const kinds = S.map((s) => { // joined by their arms, with the picture of those of whom there were most
    const arms = {}; for (const [type, n] of Object.entries(only(s.came, true))) { const [key, name] = arm(type), k = (arms[key] ||= { name, type, n: 0, lost: 0, best: 0, who: [] }); k.n += n; k.lost += s.lost[type] || 0; k.who.push(`${UNITS[type].name}: ${n}`); if (n > k.best) { k.best = n; k.type = type; } }
    return Object.values(arms).sort((a, b) => b.n - a.n);
  });
  return { names: S.map((s, n) => names[n] || `Side ${n + 1}`), rows, kinds, leaders: (g.task && g.task.leaders) || [], time: g.time, from: T.from, step: T.step, curves: { people: S.map((s) => s.people), men: S.map((s) => s.men), might: S.map((s) => s.might || s.men.map(() => 0)) }, ages: S.map((s) => s.ages), raised, battle };
}

// The strength of the armies as a frieze: for each side a row of figures, the match from left to right; the larger and heavier the figure, the stronger the army was then. A horse or an elephant only for a side that had some. Between the rows the ages.
const TALL = { man: 0.84, horse: 0.92, elephant: 1 };
export const had = (kinds) => kinds.map((l) => ({ horse: l.some((k) => /Horsemen|Chariots/.test(k.name)), elephant: l.some((k) => k.name === 'Elephants') })); // of account(g).kinds
export function frieze(lines, slots = 11, has = []) { // for each side `slots` times { f: 0 to 1, kind }
  const top = Math.max(1, ...lines.flat()), N = Math.max(...lines.map((l) => l.length));
  return lines.map((l, n) => Array.from({ length: slots }, (_, k) => { const a = Math.floor(k * N / slots), part = l.slice(a, Math.max(a + 1, Math.floor((k + 1) * N / slots))), f = part.reduce((q, v) => q + v, 0) / Math.max(1, part.length) / top; return { f, kind: f <= 0.02 ? null : f > 0.66 && has[n]?.elephant !== false ? 'elephant' : f > 0.33 && has[n]?.horse !== false ? 'horse' : 'man' }; }));
}
const SIZES = 'The larger the figure, the stronger the army was then. The figures do not count men, horses or elephants.'; // the hover text of the frieze
const fine = () => (innerWidth > 1920 || devicePixelRatio > 1 ? '_2x' : ''); // the larger picture where it can be seen
// css/end.css gives side2 the green and side3 the yellow; the names (INKS) are yellow for the third side and green for the fourth.
const relief = (kind, n, style = '') => `<img class="side${[0, 1, 3, 2][n] ?? n}" src="${stamped(`assets/${NAME}/${kind}_${n === 1 ? 'b' : 'a'}${fine()}.webp`)}" alt=""${style && ` style="${style}"`}>`;
function strength(A) {
  const span = Math.max(1, A.time - A.from), marks = A.battle ? [] : A.ages.flatMap((l, n) => l.filter((q) => q[1] > A.from).map(([age, t]) => ({ n, age, x: (t - A.from) / span * 100 }))).sort((a, b) => a.x - b.x);
  marks.forEach((m, k) => { m.x = Math.max(m.x, k ? marks[k - 1].x + 4 : 9); }); for (let k = marks.length - 1, x = 91; k >= 0; k--, x -= 4) marks[k].x = Math.min(marks[k].x, x); // never one on the other
  const time = `<div class="hours"><i>${clock(A.from)}</i>${marks.map((m) => `<b style="left:${m.x.toFixed(1)}%;color:${ink(m.n)}" title="${esc(A.names[m.n])}: ${AGES[m.age].name}">${AGES[m.age].roman}</b>`).join('')}<i>${clock(A.time)}</i></div>`;
  return frieze(A.curves.might, 11, had(A.kinds)).map((l, n) => { const top = Math.max(...l.map((q) => q.f)); return `<div class="march">${l.map((q) => `<span${q.f === top && l.some((o) => o.f < top) ? ` class="most" title="The army of ${esc(A.names[n])} was strongest here. ${SIZES}"` : ''}>${q.kind ? relief(q.kind, n, `--tall:${TALL[q.kind]};--f:${(0.62 + 0.38 * q.f).toFixed(2)}`) : ''}</span>`).join('')}</div>`; }).join(time);
}

// The figure of an arm.
const FIGURE = { Spears: 'man', Swords: 'sword', Archers: 'archer', Muskets: 'musket', Horsemen: 'horse', Chariots: 'chariot', Elephants: 'elephant', 'Siege arms': 'gun' };
const LEAF = [['g:food', 'g:wood', 'g:stone', 'g:iron', 'learned', 'age'], ['people', 'trained', 'army', 'beat', 'raised', 'razed']]; // what stands together on a leaf
const LOST = { 'Villagers at most': 'Villagers lost', 'Soldiers in all': 'Soldiers lost', 'Buildings raised': 'Buildings lost' }; // small behind the number of those there were
export function statistics(app, g, reached) {
  count(g, true); // the last mark of the curves
  const names = g.mission ? g.mission.names || [] : [], A = account(g, PLAYERS.map((p, n) => names[n] || p.name)), sides = A.names.map((_, n) => n);
  const best = (r) => (r.less || r.when ? -1 : (() => { const m = Math.max(...r.vals.map(Number)); return r.vals.filter((v) => +v === m).length === 1 ? r.vals.indexOf(m) : -1; })());
  const cell = (name, pic, lines, title = '') => `<div class="cell"${title && ` title="${esc(title)}"`}><h4>${name}</h4><div>${pic}<p>${lines.map((v, n) => `<span style="color:${ink(n)}">${v}</span>`).join('')}</p></div></div>`;
  const who = (extra = '') => `<div class="who">${A.names.map((name, n) => `<span${name.length > 14 ? ' class="long"' : name.length > 10 ? ' class="mid"' : ''} style="color:${ink(n)}">${esc(name)}</span>`).join(extra)}</div>`;
  const row = (kind, cells) => (cells.length ? `<section class="row ${kind}" style="--cells:${cells.length}">${who()}${cells.join('')}</section>` : '');
  const of = (name) => A.rows.find((r) => r.name === name), free = A.rows.filter((r) => r.less && !Object.entries(LOST).some(([k, v]) => v === r.name && of(k))); // a loss without a line to stand in gets a place of its own
  const sums = (keys) => A.rows.filter((r) => (r.less ? free.includes(r) && keys.includes(r.pic === 'gone' ? 'raised' : 'people') : keys.includes(r.pic))).map((r) => { const b = best(r), gone = of(LOST[r.name]); return cell(r.name, sign(r.pic.replace('g:', '')), r.vals.map((v, n) => (r.when ? `${esc(v).replace(' Age', '')}<small>${r.when[n]}</small>` : `${n === b ? `<b>${many(v)}</b>` : many(v)}${gone && +gone.vals[n] ? `<small>${many(gone.vals[n])} lost</small>` : ''}`))); });
  const figures = LEAF.map((keys) => row('sums', sums(keys))).filter(Boolean);
  const arms = {}; A.kinds.forEach((l, n) => l.forEach((k) => { const a = (arms[k.name] ||= { type: k.type, all: 0, by: [], who: [] }); a.all += k.n; a.by[n] = k; a.who.push(`${A.names[n]}: ${k.who.join(', ')}`); }));
  const kinds = row('arms', Object.entries(arms).sort((a, b) => b[1].all - a[1].all).slice(0, 7).map(([name, a]) => cell(name, relief(FIGURE[name] || 'man', 0), sides.map((n) => { const k = a.by[n]; return k ? `${k.n}${k.lost ? `<small>${k.lost} lost</small>` : ''}` : '\u2013'; }), a.who.join('. '))));
  const lead = A.leaders.slice(0, 2).map((l) => `<div class="leader"><img data-pic="unit:${l.type}:0" alt=""><p><b>${esc(l.name)}</b><span>${l.out ? (g.task.village && !l.soft && g.over === 'victory' ? 'Badly wounded, and getting well at home' : 'Badly wounded and carried away') : l.now >= 0.995 ? ((l.low ?? 1) < 0.995 ? 'Wounded, and well again' : 'Came through unhurt') : l.now >= 0.6 ? 'Lightly wounded' : l.now >= 0.3 ? 'Wounded' : 'Badly wounded, but still on the field'}</span></p></div>`).join('');
  const about = [`Time ${clock(A.time)}`, `Level ${LEVEL_NAME[g.difficulty] || ''}`, A.from > 5 ? `Counted from ${clock(A.from)} on, goods from the beginning: the match was saved by an earlier version of the game` : null].filter(Boolean).map(esc).join(' \u00b7 ');
  const words = stronger(A.names, A.curves.might, A.step, A.from, A.time);
  const might = words ? `<section class="row strength"><h4 class="over">Strength of the armies</h4>${who()}<div class="frieze" role="img" title="From the beginning on the left to the end on the right. ${SIZES}" aria-label="Strength of the armies over time. ${esc(words)}">${strength(A)}</div><p class="words">${esc(words)}</p></section>` : '';
  const quiet = g.mission && g.mission.quiet && g.over === 'victory' ? `<section class="dead"><h3>The dead on both sides</h3><p>${many(g.tally.sides.reduce((n, q) => n + sum(q.lost), 0))}</p></section>` : ''; // Kalinga: nothing is weighed against anything there
  const at = $('end-tally'); at.dataset.sides = A.names.length;
  at.innerHTML = `<section class="head">${g.mission ? `<div><h3>${esc(g.mission.title)}</h3>${reached && reached !== g.mission.title ? `<p>${esc(reached)}</p>` : ''}<p>${about}</p></div>${lead ? `<div class="leaders">${lead}</div>` : ''}` : `<p>${about}</p>`}</section>${quiet || figures.join('') + kinds + might}`;
  app.ui.fillPics(at);
}

// Which leaf lies open: 'day' (what happened) or 'tally' (the statistics). An open match has both on one.
export function leaf(which) {
  $('screen-end').dataset.leaf = which;
  for (const b of document.querySelectorAll('[data-leaf-to]')) b.setAttribute('aria-pressed', b.dataset.leafTo === which ? 'true' : 'false');
}
export function endpage() {
  for (const b of document.querySelectorAll('[data-leaf-to]')) b.addEventListener('click', () => leaf(b.dataset.leafTo));
}
