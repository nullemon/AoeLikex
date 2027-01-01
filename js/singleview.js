// The panel of Single Player: kingdoms and opponents on the left, land and rules on the right. What can be chosen, and the dice: js/single.js. Built into the panel of
// index.html, whose buttons for age, size, colour and strength stay as they are. Everything left on "Random" is drawn when the match begins, and the page says so.
import { stamped } from './fresh.js';
import { ASK, LIMITS, STORES, MOST, mostOn, kingdomsOf, landsFor, tidy, deal, REGIONS } from './single.js';
import { NAMES, LINES } from './regions.js';
import { RIVALS, WAYS } from './rivals.js';
import { portrait } from './flags.js';
import { clothsOf } from './data.js';

const $ = (id) => document.getElementById(id), KEPT = 'age-of-india-single', BOARD = 'age-of-india-board';
const make = (tag, set = {}, ...kids) => { const e = Object.assign(document.createElement(tag), set); e.append(...kids); return e; };
const LAND = { ganges: 'The Ganges', mewar: 'Mewar', kaveri: 'The Kaveri', punjab: 'The Punjab', narmada: 'The Narmada', godavari: 'The Godavari', odisha: 'The eastern coast', tungabhadra: 'The Tungabhadra' };
// Views of the eight lands, taken from the game itself: tools/tests/lands.cjs.
const viewOf = (land) => stamped(LAND[land] ? `assets/lands/${land}.webp` : 'assets/ui/size2.webp'), anyLand = () => stamped('assets/ui/size2.webp');
const full = (name) => (name === 'Mughal Empire' ? 'the ' : '') + name;
const dye = (n) => stamped(`assets/ui/dye${n}.webp`);

export class SingleView {
  constructor(app, asked) { // asked: a land named in the address
    this.app = app; this.ask = ASK(); this.maps = null; // maps: js/ownmap.js, once it is there
    try { const k = JSON.parse(localStorage.getItem(KEPT)); if (k && Array.isArray(k.foes)) { const a = this.ask; a.mine = k.mine || null; a.land = NAMES.includes(k.land) ? k.land : null; if (LIMITS.includes(k.limit)) a.limit = k.limit; if (k.stores in STORES) a.stores = k.stores; a.teams = !!k.teams; a.foes = k.foes.slice(0, MOST).map((f) => ({ name: f.name || null, way: WAYS.includes(f.way) ? f.way : null, ally: !!f.ally })); if (!a.foes.length) a.foes = ASK().foes; } } catch (e) { /* storage unavailable, or something else lies there */ }
    this.asked = !!asked; if (asked) this.ask = { ...ASK(), land: asked }; // a test wants everything else as it comes
    document.head.append(make('link', { rel: 'stylesheet', href: stamped('css/single.css') }));
    const court = document.querySelector('.court'), order = court.querySelector('.order');
    this.side = make('section', { id: 'rivals' }); this.side.setAttribute('aria-label', 'Kingdoms'); court.prepend(this.side);
    this.book = make('button', { type: 'button', className: 'plain', id: 'btn-book', textContent: 'All buildings, soldiers and studies', onclick: () => app.showAll(true, this.ask.mine) }); // js/almanacview.js
    this.list = make('section', { id: 'choices', hidden: true }); court.append(this.list);
    this.size = make('output', { id: 'size-name' }); order.querySelector('.lands').before(make('span', { className: 'dye-say', id: 'size-say' }, 'Land', this.size)); for (const b of order.querySelectorAll('[data-size]')) b.addEventListener('click', () => this.changed());
    this.rules = make('div', { id: 'rules' }); order.insertBefore(this.rules, order.querySelector('.lay').nextSibling);
    this.land = make('div', { id: 'where' }); order.insertBefore(this.land, order.querySelector('.ages'));
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && !this.list.hidden && this.list.checkVisibility() && !app.campmap?.on && !app.game) { e.stopImmediatePropagation(); this.shut(); } }, true);
    import('./ownmap.js').then((m) => { this.maps = m; }, () => { /* the map builder is not there yet */ });
    this.simple(court, order);
    this.draw();
  }
  // The board first shows what one must know to begin; one large button opens every setting, and closes them again. The game remembers which of the two was used last (?fullboard: all settings at once).
  // What is chosen counts also while it is out of sight, and one line then says what it is.
  simple(court, order) {
    let full = new URLSearchParams(location.search).has('fullboard'); try { full ||= localStorage.getItem(BOARD) === 'full'; } catch (e) { /* storage unavailable */ }
    const word = make('b'), under = make('small'), arrow = () => { const i = make('i', { className: 'arrow' }); i.setAttribute('aria-hidden', 'true'); return i; };
    const show = () => { court.classList.toggle('plain-board', !full); word.textContent = full ? 'Fewer choices' : 'More choices'; under.textContent = full ? '' : 'Kingdoms, land, age, size, colour, people'; more.setAttribute('aria-expanded', String(full)); };
    const more = make('button', { type: 'button', className: 'plain', id: 'btn-more', onclick: () => { full = !full; try { localStorage.setItem(BOARD, full ? 'full' : 'simple'); } catch (e) { /* storage unavailable */ } show(); this.draw(); more.scrollIntoView({ block: 'nearest' }); } }, arrow(), make('span', {}, word, under), arrow());
    this.said = make('p', { id: 'chosen', hidden: true }); order.append(this.said, more); show();
  }
  // What was chosen, in one line; empty while everything is as it comes.
  chosen() {
    const a = this.ask, own = a.own && this.maps && this.maps.ownMaps().find((m) => m.id === a.own), out = [], foes = a.foes.filter((f) => f.name && !(a.teams && f.ally)).map((f) => full(f.name)), n = a.foes.length;
    if (a.mine) out.push(a.mine); if (foes.length) out.push('against ' + (foes.length > 1 ? foes.slice(0, -1).join(', ') + ' and ' + foes.at(-1) : foes[0])); if (n > 1) out.push(`${['two', 'three'][n - 2] || n} other kingdoms`); if (n > 1 && a.teams) out.push('two teams'); else if (n === 1 && a.foes[0].way) out.push(RIVALS[a.foes[0].way].name.toLowerCase() + ' opponent');
    if (own) out.push(own.name); else if (a.land) out.push((LAND[a.land] || 'The old plain').replace(/^The /, 'the ')); if (!own && this.size.textContent !== 'Medium') out.push(`${this.size.textContent.toLowerCase()} land`); if (this.age > 1) out.push(['Nagar', 'Kila', 'Shahi'][this.age - 2] + ' age'); if (a.limit !== ASK().limit) out.push(`${a.limit} people`); if (a.stores !== ASK().stores) out.push(`${a.stores} stores`);
    const s = out.join(', '); return s && s[0].toUpperCase() + s.slice(1);
  }
  get age() { return this.app.startAge; }
  keep() { if (!this.asked) try { localStorage.setItem(KEPT, JSON.stringify(this.ask)); } catch (e) { /* storage unavailable */ } }
  sized() { const all = [...document.querySelectorAll('.lands [data-size]')], n = all.findIndex((b) => b.getAttribute('aria-pressed') === 'true'); if (this.ask.own && this.maps && !this.maps.ownMaps().some((m) => m.id === this.ask.own)) this.ask.own = null; // thrown away since
    const own = this.ask.own && this.maps && this.maps.ownMaps().find((m) => m.id === this.ask.own); this.size.textContent = ['Small', 'Medium', 'Large'][own ? this.maps.SIZES.indexOf(own.size) : n] || '';
    this.most = own ? Math.max(1, Math.min(MOST, own.sides - 1)) : n < 0 ? MOST : mostOn(+all[n].dataset.size); for (const b of all) b.disabled = !!own; } // an own map has its size and its halls
  // Something was chosen: whatever does not go together with it is left to chance again.
  changed() { this.sized(); tidy(this.ask, this.age, this.most); this.keep(); this.draw(); if (this.app.tale) this.app.tale(); }
  deal(seed, last) { this.sized(); tidy(this.ask, this.age, this.most); return deal(this.ask, this.age, seed, last); }

  // A plate: picture, large word, small line.
  plate(pic, name, under, press, label) {
    const i = make('img', { alt: '' }); this.show(i, pic);
    const b = make('button', { type: 'button', className: 'battle', onclick: press }, i, make('span', {}, make('b', { textContent: name }), under)); if (label) b.setAttribute('aria-label', `${label}: ${name}`); return b;
  }
  show(i, pic) { // 'flag:key', 'unit:..', 'building:..' or an address
    if (pic.startsWith('flag:')) { i.className = 'flag'; portrait(pic.slice(5)).then((f) => { if (f) i.src = f.src; }); } else if (/^(unit|building):/.test(pic)) { i.dataset.pic = pic; if (this.app.sprites.man) i.src = this.app.sprites.icon(...pic.split(':')); } else { i.className = 'flat'; i.src = pic; }
  }
  row(name, all, now, press, label) {
    const r = make('div', { className: 'row pick' }, make('span', { textContent: name })); r.setAttribute('role', 'group'); r.setAttribute('aria-label', name);
    for (const v of all) { const b = make('button', { type: 'button', textContent: label ? label(v) : v, onclick: () => press(v) }); b.setAttribute('aria-pressed', v === now); if (name === 'Other kingdoms' && v > this.most) { b.disabled = true; b.title = this.ask.own ? 'This map has no hall for them' : 'Only on a medium or a large land'; } r.append(b); } return r;
  }
  kingdom(name) { return (this.ask.own || !this.ask.land ? kingdomsOf(null, this.age) : kingdomsOf(this.ask.land, this.age)).find((k) => k.name === name); }
  draw() {
    this.sized(); const say = this.chosen(); this.said.hidden = !say; this.said.replaceChildren(make('span', { textContent: 'Chosen: ' }), say);
    const a = this.ask, cloth = clothsOf(this.app.cloth), face = (name, n) => { const k = name && this.kingdom(name); return k && k.flag ? 'flag:' + k.flag : dye(cloth[n]); };
    const king = (name, n, say, set) => { const k = name && this.kingdom(name); return this.plate(face(name, n), name || 'Random', k ? `${say}, ${k.seat}` : say, () => this.choose(say, this.kings(name, set), name), say); };
    const foes = a.foes.map((f, n) => {
      const w = f.way && RIVALS[f.way], box = make('div', { className: 'foe' }, king(f.name, n + 1, f.ally && a.teams && a.foes.length > 1 ? 'Ally' : 'Opponent', (v) => { f.name = v; }),
        this.plate(w ? w.pic + ':' + (n + 1) : 'building:town:' + (n + 1) + ':' + this.age, w ? w.name : 'Random', w ? (a.foes.length > 1 ? 'Character' : w.says) : a.foes.length > 1 && innerWidth <= 560 ? 'Any kind' : 'Any character', () => this.choose('Character', [[null, 'Random', 'Shown only after the match.', 'building:town:1:' + this.age], ...WAYS.map((k) => [k, RIVALS[k].name, RIVALS[k].says, RIVALS[k].pic + ':1'])].map((q) => [...q, (v) => { f.way = v; }]), f.way, true), 'Character'));
      if (a.foes.length > 1) { // a small switch beside him: for or against. Whoever takes an ally has two teams; where each stands alone, all are foes
        const turn = (v) => { if (!a.teams) { if (!v) return; for (const q of a.foes) q.ally = false; a.teams = true; } f.ally = v; if (a.foes.every((q) => q.ally)) a.foes.find((q) => q !== f).ally = false; this.changed(); }, sw = make('div', { className: 'stand' }); sw.setAttribute('role', 'group'); sw.setAttribute('aria-label', 'Side');
        for (const [v, word] of [[false, 'Foe'], [true, 'Ally']]) { const b = make('button', { type: 'button', textContent: word, title: v ? 'Stands with you' : 'Stands against you', onclick: () => turn(v) }); b.setAttribute('aria-pressed', v === !!(a.teams && f.ally)); sw.append(b); } box.append(sw);
      }
      return box;
    });
    this.side.replaceChildren(king(a.mine, 0, 'Your kingdom', (v) => { a.mine = v; }),
      ...(MOST > 1 ? [this.row('Other kingdoms', Array.from({ length: MOST }, (_, n) => n + 1), a.foes.length, (n) => { while (a.foes.length > n) a.foes.pop(); while (a.foes.length < n) a.foes.push({ name: null, way: null, ally: false }); if (a.foes.every((q) => q.ally)) a.foes[0].ally = false; this.changed(); })] : []),
      ...foes, ...(a.foes.length > 1 ? [this.row('', [false, true], a.teams, (v) => { a.teams = v; if (v && !a.foes.some((f) => f.ally) && a.foes.length === 3) a.foes[0].ally = true; this.changed(); }, (v) => (v ? 'Two teams' : 'Each alone'))] : []), this.book);
    this.side.classList.toggle('many', a.foes.length > 1);
    const own = a.own && this.maps && this.maps.ownMaps().find((m) => m.id === a.own);
    this.land.replaceChildren(this.plate(own ? own.picture : a.land ? viewOf(a.land) : anyLand(), own ? own.name : a.land ? LAND[a.land] || 'The old plain' : 'Random land', own ? 'Your own map' : a.land ? ((s) => s && s[0].toUpperCase() + s.slice(1))((LINES[a.land] || '').split(': ')[1] || '') : 'One of eight regions', () => this.choose('Land', this.lands(), a.own || a.land, 'three'), 'Land'));
    this.rules.replaceChildren(this.row('People', LIMITS, a.limit, (v) => { a.limit = v; this.changed(); }), this.row('Stores', Object.keys(STORES), a.stores, (v) => { a.stores = v; this.changed(); }, (v) => ({ normal: 'Normal', rich: 'Rich' })[v]));
    if (a.foes.length === this.most && this.most < MOST) this.rules.append(make('p', { className: 'warn', textContent: `${a.own ? 'This map' : 'The small land'} has room for ${['', 'one other kingdom', 'two other kingdoms'][this.most]}.` }));
    else if (a.limit > 200 || a.limit * (a.foes.length + 1) > 600) this.rules.append(make('p', { className: 'warn', textContent: 'Many people: a slower computer may run less smoothly.' }));
  }
  kings(now, set) {
    const a = this.ask, others = [a.mine, ...a.foes.map((f) => f.name)].filter((n) => n && n !== now), can = (k) => !others.includes(k.name) && (a.own || a.land || landsFor([...others, k.name], this.age).length);
    return [[null, 'Random', 'Drawn at the start', dye(this.app.cloth), set], ...kingdomsOf(a.own ? null : a.land, this.age).filter(can).map((k) => [k.name, k.name, k.seat, k.flag ? 'flag:' + k.flag : 'building:town:0:' + this.age, set])];
  }
  lands() {
    const a = this.ask, set = (v) => { a.land = v; a.own = null; }, own = (this.maps ? this.maps.ownMaps() : []).filter((m) => m.sides > a.foes.length), names = [a.mine, ...a.foes.map((f) => f.name)];
    return [[null, 'Random', 'One of the eight regions', anyLand(), set], ...NAMES.map((l) => [l, LAND[l], (names.some(Boolean) && !landsFor(names, this.age).includes(l) ? 'Other kingdoms live here' : REGIONS[l].tale[this.age][0].split(',')[0]), viewOf(l), set]),
      ...own.map((m) => [m.id, m.name, `Your own map, up to ${m.sides} kingdoms`, m.picture, (v) => { a.own = v; a.land = null; }])];
  }
  // The page with all there is to choose from, over the panel. all: [value, name, line, picture, what it does]
  choose(title, all, now, broad = false) {
    const grid = make('div', { className: 'grid' + (broad ? ' broad ' + broad : '') }); this.from = document.activeElement;
    for (const [v, name, line, pic, set] of all) { const b = this.plate(pic, name, line, () => { set(v); this.shut(); this.changed(); }); b.setAttribute('aria-pressed', v === now); grid.append(b); }
    this.list.replaceChildren(make('h2', { textContent: title }), grid, make('button', { type: 'button', className: 'plain', textContent: 'Back', onclick: () => this.shut() })); this.list.hidden = false;
    (grid.querySelector('[aria-pressed="true"]') || grid.firstChild).focus({ focusVisible: false });
  }
  shut() { this.list.hidden = true; if (this.from && this.from.isConnected) this.from.focus({ focusVisible: false }); }
  // From the map builder: the panel with one of the player's own maps chosen.
  own(id) { const sides = (this.maps && (this.maps.ownMaps().find((m) => m.id === id) || {}).sides) || 2; this.ask.own = id; this.ask.land = null; while (this.ask.foes.length > sides - 1) this.ask.foes.pop(); this.changed(); }
  // What the sheet says: heading and sentences.
  tale() {
    if (!this.ask.land && !this.ask.own && !this.ask.mine && !this.ask.foes.some((f) => f.name || f.way)) return ['A match against the computer', 'Land, kingdoms and characters are drawn when the match begins. Or choose them here.'];
    const a = this.ask, b = (s) => { const e = document.createElement('i'); e.textContent = s; return `<b>${e.innerHTML}</b>`; }, t = a.land && REGIONS[a.land] && REGIONS[a.land].tale[this.age], own = a.own && this.maps && this.maps.ownMap(a.own);
    const them = a.foes.map((f) => (f.name ? b(full(f.name)) : 'an unknown kingdom')), side = (ally) => them.filter((_, n) => (a.teams && them.length > 1 && !!a.foes[n].ally) === ally), say = (all, u = 'an unknown kingdom', k = all.filter((x) => x === u).length, l = k > 1 ? [...all.filter((x) => x !== u), `${k > 2 ? 'three' : 'two'} unknown kingdoms`] : all) => (l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l.at(-1) : l[0] || '');
    const pals = side(true), line = `${a.mine ? b(full(a.mine)[0].toUpperCase() + full(a.mine).slice(1)) : 'An unknown kingdom'}${pals.length ? ` and ${say(pals)}` : ''} against ${say(side(false))}.`;
    return [own ? own.name.replace(/[&<>]/g, '') : t ? t[0] : 'A land drawn by chance', `${own ? '' : t ? t[1] + ' ' : 'One of eight real regions of India. '}${line}`];
  }
}
