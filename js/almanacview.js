// The page "All buildings, soldiers and studies" (docs/next-work-9.md, 6). It opens from the start screen, from Single Player and from the menu of a match; what stands on it comes from js/almanac.js, never from here.
//   app.showAll(true, realm)   before a match: that kingdom, or the one that was looked at last. In a match: what the player has there.
// Left the shelf, one row of tiles for each age; right the living picture (js/almanacstage.js) and what is to be known. The stone of the page is that of the age one looks at.
import { UNITS, BUILDINGS, AGES, RES } from './data.js';
import { IMPROVEMENTS } from './improve.js';
import { STUDIES } from './vidya.js';
import { almanac, book, kingdoms } from './almanac.js';
import { Stage } from './almanacstage.js';
import { portrait } from './flags.js';
import { stamped, pic } from './fresh.js';

const $ = (id) => document.getElementById(id), esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), LEAFS = [['soldiers', 'Soldiers'], ['buildings', 'Buildings'], ['studies', 'Studies']];
const YEARS = { 1: 'about 600 to 320 BCE', 2: '320 BCE to 550 CE', 3: '550 to 1200', 4: '1200 to 1707' }, sign = (k) => pic(`assets/ui/i_${(IMPROVEMENTS[k] || STUDIES[k] || {}).pic || k}.png`);

export function allPage(app) {
  const at = document.createElement('section'); at.id = 'menu-all'; at.className = 'sheet'; at.hidden = true; at.setAttribute('aria-label', 'All buildings, soldiers and studies');
  at.innerHTML = `<header><button class="battle realm" type="button"><img alt=""><span><b></b><i></i></span></button><h2>All buildings, soldiers and studies</h2><button class="plain back" type="button">Back</button></header>
    <div class="shelf"><div class="row leafs" role="group" aria-label="What to look at">${LEAFS.map(([k, n]) => `<button type="button" data-leaf="${k}">${n}</button>`).join('')}</div><div class="tale racks"></div></div>
    <article aria-live="polite"><div class="scene"><canvas aria-hidden="true"></canvas><img class="gain" alt=""><div class="row looks" role="group" aria-label="In which age"></div></div><div class="say"></div></article>
    <div class="tale realms" hidden></div>`;
  $('menu-keys').after(at); const q = (s) => at.querySelector(s), stage = new Stage(app, q('canvas')), racks = q('.racks'), say = q('.say'), realms = q('.realms');
  let data = null, leaf = 'soldiers', now = {}, realm = 'Magadha', trim = null, from = null, look = 0; const inMatch = () => !!app.game, find = (k, t) => data[k].find((x) => x.type === t);
  try { realm = localStorage.getItem('age-of-india-almanac') || realm; } catch (e) { /* storage unavailable */ }

  const face = (k, x) => (k === 'studies' ? `<img src="${sign(x.type)}" alt="">` : `<img data-pic="${k === 'soldiers' ? 'unit' : 'building'}:${x.type}:0${k === 'soldiers' ? '' : ':' + Math.max(x.from, inMatch() ? app.game.players[0].age : 1)}:tile" alt="">`);
  const more = () => racks.classList.toggle('more', racks.scrollHeight - racks.clientHeight - racks.scrollTop > 8); racks.addEventListener('scroll', more, { passive: true }); addEventListener('resize', more); // the row at the lower edge fades: there is more below
  function rack() { // the shelf
    for (const b of at.querySelectorAll('[data-leaf]')) b.setAttribute('aria-pressed', b.dataset.leaf === leaf); const all = data[leaf]; racks.dataset.shelf = leaf;
    racks.innerHTML = [1, 2, 3, 4].map((a) => { const l = all.filter((x) => x.from === a); return l.length ? `<h3><img src="${stamped(`assets/ui/t_age${a}.png`)}" alt="${AGES[a].name}"><i>${YEARS[a]}</i></h3><div class="tiles">${l.map((x) => `<button class="cmd${leaf === 'soldiers' && (UNITS[x.type].heals || !/^(inf|archer)$/.test(UNITS[x.type].cls)) ? ' high' : ''}" type="button" data-type="${x.type}" title="${esc(x.name)}">${face(leaf, x)}<span class="${x.name.length > 12 ? 'long' : ''}">${esc(x.name).replace(/^(Mahashila|Ratha)(?=kantaka|musala)/, '$1&shy;')}</span></button>`).join('')}</div>` : ''; }).join('') || `<p>${{ soldiers: 'Nobody is trained in this battle.', buildings: 'Nothing is built in this battle.', studies: 'Nothing is studied in this battle.' }[leaf]}</p>`;
    for (const n of racks.querySelectorAll('.cmd span')) { const r = document.createRange(); r.selectNodeContents(n); const need = r.getBoundingClientRect().width, room = n.getBoundingClientRect().width - 2; if (need > room) n.style.fontSize = Math.floor(parseFloat(getComputedStyle(n).fontSize) * room / need * 10) / 10 + 'px'; } // a word wider than its button is written smaller; the two longest names part between their two words
    app.ui.fillPics(racks); racks.scrollTop = 0; more(); q('article').hidden = !all.length; if (all.length) tell(find(leaf, now[leaf]) || all[0]);
  }
  const line = (word, types, text) => (text ? `<div class="versus"><h4>${word}</h4><div>${types.map((t) => { const k = UNITS[t] ? 'soldiers' : 'buildings', there = find(k, t); return `<button class="chip" type="button" ${there ? `data-go="${k}:${t}"` : 'disabled'} title="${esc((UNITS[t] || BUILDINGS[t]).name)}"><img data-pic="${UNITS[t] ? 'unit' : 'building'}:${t}:${word === 'Weak against' || word === 'Strong against' ? 1 : 0}${UNITS[t] ? '' : ':1'}" alt=""></button>`; }).join('')}<p>${esc(text[0].toUpperCase() + text.slice(1))}</p></div></div>` : '');
  function tell(x, age = 0) { // the right side
    now[leaf] = x.type; look = Math.max(age, x.from); const g = app.game, mine = g ? g.players[0].age : 0; if (!age && leaf === 'buildings') look = Math.max(mine, x.from);
    for (const b of racks.querySelectorAll('[data-type]')) { const on = b.dataset.type === x.type; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); if (on) b.scrollIntoView({ block: 'nearest' }); }
    document.body.dataset.trim = look; const cost = RES.filter((r) => (x.cost || {})[r]).map((r) => `<i class="${r}">${x.cost[r]}</i>`).join('');
    const state = x.known ? 'Known' : x.age ? `Needs the ${AGES[x.age].name}` : x.needs ? `Needs ${x.needs}` : '', place = leaf === 'soldiers' ? (x.at.length ? 'From the ' + x.at.join(' or the ') : '') : leaf === 'studies' ? 'At the ' + x.at : x.trains ? 'Trains soldiers' : '';
    say.innerHTML = `<div class="name"><h3>${esc(x.name)}</h3><em class="cost">${cost}</em></div><p class="where">${esc([AGES[x.from].name, leaf === 'studies' && x.group !== 'In your buildings' ? x.group : '', leaf === 'buildings' && x.trains ? '' : place, inMatch() ? state : ''].filter(Boolean).join(' · '))}</p><p class="does">${esc(x.says)}${/[.!?]$/.test(x.says) ? '' : '.'}</p>
      ${leaf === 'studies' ? '' : `<div class="duel">${leaf === 'soldiers' ? line('Strong against', x.beats, x.strong) : line('Trains', x.raises, x.trains) || line('Strong against', [], x.strong)}${line('Weak against', x.fears, x.weak)}</div>`}${x.tale ? `<blockquote>${esc(x.tale)}</blockquote>` : ''}`;
    app.ui.fillPics(say); q('.gain').hidden = leaf !== 'studies'; if (leaf === 'studies') q('.gain').src = sign(x.type);
    const looks = q('.looks'); looks.hidden = leaf !== 'buildings'; looks.innerHTML = [1, 2, 3, 4].filter((a) => a >= x.from).map((a) => `<button type="button" data-look="${a}" aria-pressed="${a === look}">${AGES[a].name.replace(' Age', '')}</button>`).join(''); stage.show(leaf, x, look);
  }
  function banner() { // whose kingdom it is
    const k = kingdoms().find((n) => n.name === realm), g = app.game, b = q('.realm'), i = b.querySelector('img'), name = g ? g.players[0].realm || g.players[0].name || '' : realm, key = g ? (g.rules && g.rules.flags && g.rules.flags[0]) || (kingdoms().find((n) => n.name === name) || {}).flag : k && k.flag;
    b.querySelector('b').textContent = name; b.querySelector('i').textContent = g ? 'Your kingdom' : 'Choose a kingdom'; b.disabled = !!g; i.className = 'flag'; i.src = stamped(`assets/ui/dye${app.cloth || 0}.webp`); if (key) portrait(key).then((f) => { if (f) i.src = f.src; });
  }
  function choose(on) { // the page with all kingdoms
    realms.hidden = !on; q('.shelf').hidden = q('article').hidden = on; if (!on) return;
    realms.innerHTML = kingdoms().map((k) => `<button class="battle" type="button" data-realm="${esc(k.name)}" aria-pressed="${k.name === realm}"><img class="flag" alt="" src="${stamped(`assets/ui/dye${app.cloth || 0}.webp`)}" data-flag="${k.flag || ''}"><span><b>${esc(k.name)}</b>${k.own.length ? `<u>${esc(k.own.join(', '))}</u>` : esc(k.seat.replace(/^./, (q) => q.toUpperCase()))}</span></button>`).join('');
    for (const i of realms.querySelectorAll('[data-flag]')) if (i.dataset.flag) portrait(i.dataset.flag).then((f) => { if (f) i.src = f.src; }); (realms.querySelector('[aria-pressed="true"]') || realms.firstChild).focus({ focusVisible: false });
  }
  // A picture that was not there yet is put in its place as soon as it can be cut (js/sprites.js does it for men, not for houses).
  setInterval(() => { if (!at.hidden) for (const i of at.querySelectorAll('img[data-pic]:not([src]), img[data-pic][src=""]')) { const url = app.sprites.icon(...i.dataset.pic.split(':')); if (url) i.src = url; } }, 400);
  const read = () => { data = almanac(app.game || book(realm)); };
  at.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
    if (b.classList.contains('back')) { if (!realms.hidden) { choose(false); q('.realm').focus({ focusVisible: false }); } else app.showAll(false); } else if (b.classList.contains('realm')) choose(realms.hidden);
    else if (d.realm) { realm = d.realm; try { localStorage.setItem('age-of-india-almanac', realm); } catch (x) { /* storage unavailable */ } read(); banner(); choose(false); const own = data.soldiers.find((x) => UNITS[x.type].own); if (own) { leaf = 'soldiers'; now.soldiers = own.type; } rack(); q('.realm').focus({ focusVisible: false }); }
    else if (d.leaf) { leaf = d.leaf; rack(); } else if (d.type) tell(find(leaf, d.type)); else if (d.look) tell(find(leaf, now[leaf]), +d.look); else if (d.go) { const [k, t] = d.go.split(':'); if (k !== leaf) { now[k] = t; leaf = k; rack(); } else tell(find(k, t)); racks.querySelector('.on')?.focus({ focusVisible: false }); }
  });
  addEventListener('keydown', (e) => { // the arrows walk over the tiles, Tab over everything, Escape goes back
    if (at.hidden || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'Escape') { if (!realms.hidden) choose(false); else if (!app.game) app.showAll(false); else return; e.preventDefault(); e.stopImmediatePropagation(); return; }
    const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!step) return; const all = [...(realms.hidden ? racks : realms).querySelectorAll('button')], was = Math.max(0, all.includes(document.activeElement) ? all.indexOf(document.activeElement) : all.findIndex((b) => b.classList.contains('on')));
    let to = all[was + step[0]]; if (step[1]) { const p = all[was].getBoundingClientRect(), far = (b) => { const r = b.getBoundingClientRect(), dy = (r.top - p.top) * step[1]; return dy < 4 ? 1e9 : dy * 4 + Math.abs(r.left - p.left); }; to = all.reduce((m, b) => (far(b) < far(m) ? b : m), all[was]); }
    e.preventDefault(); e.stopImmediatePropagation(); if (to) { to.focus(); if (realms.hidden) tell(find(leaf, to.dataset.type)); }
  }, true);
  return (on, whose) => {
    if (on === !at.hidden) return; at.hidden = !on;
    if (!on) { stage.stop(); if (trim !== null) document.body.dataset.trim = trim; trim = null; choose(false); from?.isConnected && from.focus({ focusVisible: false }); return; }
    from = document.activeElement; trim = document.body.dataset.trim || '2'; if (whose && kingdoms().some((k) => k.name === whose)) realm = whose; if (!kingdoms().some((k) => k.name === realm)) realm = 'Magadha'; read(); if (!now.soldiers) now.soldiers = (data.soldiers.find((x) => UNITS[x.type].own) || {}).type; banner(); choose(false); rack(); (racks.querySelector('.on') || q('.back')).focus({ focusVisible: false });
  };
}
