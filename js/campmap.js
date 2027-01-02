// The map of the campaigns: the old map of India on the table of the start screen. Every legend stands where the story lies; a click brings the country nearer, and there the battles stand in their places
// with a way from one to the next. Winning a battle opens the next one: its mark and the piece of the way to it appear.
//   const map = campaignMap(host, { onClose });   map.open(campaign?)   map.close()   map.on
// The pictures and the places: tools/blender/campmap.py, campplan.py -> assets/map, js/campplaces.js. What a battle is about is told by the panel of js/chapters.js, which is worked here through its own (hidden) buttons.
import { stamped } from './fresh.js';
import { CAMPAIGNS, find, won, winsOf, isOpen, current } from './campaigns.js';
import { letGo } from './chapters.js';
import { LEGENDS, VIEWS } from './campplaces.js';

const AT = 'assets/map/', W = 1920, H = 1080, MID = [W / 2, H / 2], TIME = 800, SEEN = 'age-of-india-map', EASY = ['shivaji', 'durgavati']; // EASY: legends whose first battle a slow hand wins on Easy without trouble, measured: docs/writing/first-battles.md
const $ = (id) => document.getElementById(id), make = (tag, name, text) => { const e = document.createElement(tag); if (name) e.className = name; if (text) e.textContent = text; return e; };
const calm = matchMedia('(prefers-reduced-motion: reduce)'), wide = matchMedia('(min-width: 901px) and (min-height: 521px)');
export const fits = () => wide.matches; // on a phone the list of js/chapters.js does the work

export function campaignMap(host, { onClose = () => {} } = {}) {
  const box = make('section', 'campmap'), stage = make('div', 'cm-stage'), ink = make('div', 'cm-ink'), whole = make('img', 'cm-map'), legends = make('div', 'cm-legends'), marks = make('div', 'cm-marks'), head = make('div', 'cm-head'), back = make('button', 'plain cm-back'), turn = make('button', 'plain cm-turn'), say = make('p', 'cm-say'), top = make('div', 'cm-top');
  box.hidden = true; box.setAttribute('aria-label', 'Map of the campaigns'); back.type = turn.type = 'button'; say.setAttribute('aria-live', 'polite'); turn.hidden = true;
  const paper = make('img', 'cm-paper'); for (const i of [paper, whole]) { i.alt = ''; i.draggable = false; }
  const name = make('div', 'cm-title'); name.setAttribute('role', 'heading'); name.setAttribute('aria-level', '2'); $('start-eyebrow').before(name); // the title of the battle, over place and year in the panel
  ink.append(whole); stage.append(ink, legends, marks, head, top, say); top.append(make('b', '', 'Choose a legend')); box.append(paper, stage, back, turn); host.append(box);

  let on = false, view = null, camp = null, eye = { at: MID, zoom: 1 }, moving = 0, unit = 1, keyed = false; // keyed: the keyboard was used last, so the focus is shown (and js/story.js leaves Enter to the button)
  const sheets = new Map(); // id of a view -> its layer, the drawing and the way on it

  // An answer in ink on the free part of the paper, for a while.
  let silent = 0; const answer = (text) => { clearTimeout(silent); say.textContent = text; say.classList.add('on'); silent = setTimeout(() => say.classList.remove('on'), 3000 + 60 * text.length); }, hush = () => { clearTimeout(silent); say.classList.remove('on'); };

  // ---------------------------------------------------------------- places
  const put = (e, x, y) => { e.style.left = `${x / W * 100}%`; e.style.top = `${y / H * 100}%`; return e; };
  const size = () => { const w = box.clientWidth, h = box.clientHeight; if (!w) return; unit = Math.min(w / W, h / H) / 1.025; host.style.setProperty('--u', unit + 'px'); for (const v of sheets.values()) if (!v.img.src.includes(drawn(v.view) + '.webp')) v.img.src = stamped(AT + drawn(v.view) + '.webp'); look(); };
  // Every drawing is laid so that the point `at` of the whole map lies in the middle and the whole map is `zoom` times as large.
  const lay = (e, at, own) => { const k = eye.zoom / own; e.style.transform = `translate(${(MID[0] + (at[0] - eye.at[0]) * eye.zoom - MID[0] * k) * unit}px, ${(MID[1] + (at[1] - eye.at[1]) * eye.zoom - MID[1] * k) * unit}px) scale(${k})`; };
  const look = () => { lay(whole, MID, 1); for (const v of sheets.values()) if (!v.el.hidden) lay(v.el, v.view.mid, v.view.zoom); };

  const picture = (img, name) => { if (!img.src) img.src = stamped(AT + name + '.webp'); return img.decode().catch(() => {}); };
  const drawn = (v) => `map_${v.id}${unit < 0.76 ? '_s' : ''}`; // on a small screen the same sheet with larger names of rivers and towns (tools/blender/campsmall.py)
  const sheet = (v) => {
    let s = sheets.get(v.id); if (s) return s;
    const el = make('div', 'cm-sheet'), img = make('img', 'cm-map'); img.alt = ''; img.draggable = false; el.hidden = true; el.append(img); ink.append(el);
    s = { view: v, el, img, ready: picture(img, drawn(v)) }; sheets.set(v.id, s); drawWay(s); return s;
  };
  // Every piece of the way is a picture; a mask shows as much of it as has been gone.
  const NS = 'http://www.w3.org/2000/svg', svg = (tag, set) => { const e = document.createElementNS(NS, tag); for (const k in set) e.setAttribute(k, set[k]); return e; };
  function drawWay(s) {
    const f = s.view.fights; s.steps = []; if (f.length < 2) return;
    const g = svg('svg', { viewBox: `0 0 ${W} ${H}`, class: 'cm-way' });
    for (let i = 1; i < f.length; i++) {
      const [a, b] = f[i - 1].at, [c, d] = f[i].at, dx = c - a, dy = d - b, l = Math.hypot(dx, dy) || 1, bow = (i % 2 ? 1 : -1) * Math.min(38, 0.13 * l), nx = -dy / l * bow, ny = dx / l * bow; // as tools/blender/campmap.py `route` has it
      const p = svg('path', { d: `M${a} ${b}L${a + dx * 0.15 + nx * 0.5} ${b + dy * 0.15 + ny * 0.5}L${a + dx * 0.3 + nx * 0.85} ${b + dy * 0.3 + ny * 0.85}L${a + dx * 0.7 + nx * 0.9} ${b + dy * 0.7 + ny * 0.9}L${a + dx * 0.86 + nx * 0.5} ${b + dy * 0.86 + ny * 0.5}L${c} ${d}`, pathLength: 1, class: 'cm-step' });
      s.steps.push(p); if (!f[i].way) continue; const [x0, y0, x1, y1] = f[i].way, mask = svg('mask', { id: `cm-gone-${s.view.id}-${i}`, maskUnits: 'userSpaceOnUse', x: x0, y: y0, width: x1 - x0, height: y1 - y0 });
      mask.append(p); g.append(mask, svg('image', { href: stamped(`${AT}way_${s.view.id}_${i}.webp`), x: x0, y: y0, width: x1 - x0, height: y1 - y0, preserveAspectRatio: 'none', mask: `url(#cm-gone-${s.view.id}-${i})` }));
    }
    s.el.append(g);
  }

  // ---------------------------------------------------------------- the whole map
  const count = (c) => { const n = c.chapters.length, w = winsOf(c); return w === n ? 'All won' : w ? `${w} of ${n} won` : n === 1 ? '1 battle' : `${n} battles`; };
  const years = (c) => { // of the first battle and the last, as they stand in js/campaigns.js
    const all = c.chapters.map((q) => q.year), n = all.flatMap((y) => y.match(/\d{3,4}/g) || []).map(Number), era = / (BCE|CE)$/.exec(all.at(-1))?.[0] || '', a = n[0], z = n.at(-1); return `${/^about/.test(all[0]) ? 'about ' : ''}${a}${a === z ? '' : ` to ${z}`}${era}`;
  };
  const thing = (id) => { const i = make('img', 'cm-thing'); i.alt = ''; i.draggable = false; i.src = stamped(`${AT}obj_${id}.webp`); i.onerror = () => { i.onerror = null; i.src = stamped(AT + 'obj_blank.png'); }; return i; };
  const halves = (name) => { // a long name stands on two lines; a number stays with its name
    const w = name.replace(/ (?=[IVX]+$)/, '\u00a0').split(' '); if (name.length < 12 || w.length < 2) return [name];
    return w.slice(1).map((_, i) => [w.slice(0, i + 1).join(' '), w.slice(i + 1).join(' ')]).reduce((a, b) => (Math.max(b[0].length, b[1].length) < Math.max(a[0].length, a[1].length) ? b : a));
  };
  function people() {
    legends.replaceChildren(...Object.entries(LEGENDS).map(([id, p]) => {
      const c = CAMPAIGNS.find((q) => q.id === id), e = make(c ? 'button' : 'div', `cm-legend ${p.side}${c ? '' : ' soon'}`), t = make('span');
      if (!c && !p.soon) return null; if (!c) e.dataset.soon = id;
      t.append(...(p.side === 'b' ? [c ? c.legend : p.soon] : halves(c ? c.legend : p.soon)).map((h) => make('b', '', h)), make('small', '', c ? count(c) : 'Coming soon'), ...(c ? [make('small', 'cm-years', years(c))] : [])); if (EASY.includes(id) && !winsOf(c)) t.append(make('small', 'cm-first', 'Good to begin with')); e.append(thing(id), t); put(e, ...p.seal);
      if (!c) { e.setAttribute('role', 'button'); e.tabIndex = 0; const tell = () => answer(`The story of ${p.soon} is still being written.`); e.onclick = tell; e.onkeydown = (k) => { if (k.key === 'Enter' || k.key === ' ') { k.preventDefault(); tell(); } }; }
      if (c) { e.type = 'button'; e.dataset.campaign = id; if (winsOf(c) === c.chapters.length) e.classList.add('done'); e.onclick = () => near(c); e.onpointerenter = e.onfocus = () => sheet(viewOf(c, current(c).id)); }
      return e;
    }).filter(Boolean));
  }

  // ---------------------------------------------------------------- one campaign
  const viewsOf = (c) => VIEWS.filter((v) => v.of === c.id), viewOf = (c, id) => { const all = viewsOf(c); return all.find((v) => v.fights.some((f) => f.id === id && !f.past)) || all[all.length - 1]; };
  const seen = () => { try { return JSON.parse(localStorage.getItem(SEEN)) || {}; } catch (e) { return {}; } };
  const openOnes = (c) => c.chapters.filter((_, n) => isOpen(c, n)).length;
  const chosen = () => globalThis.app?.play;

  // The marks of the battles that are open; fresh: those that have opened since the map was last looked at come one after the other, each with its piece of the way.
  function stand(s) {
    const c = camp, f = s.view.fights, had = seen()[c.id], all = openOnes(c); let wait = 250;
    marks.replaceChildren(); const later = [];
    f.forEach((p, i) => {
      const { n, chapter } = find(p.id), free = isOpen(c, n), step = s.steps[i - 1], fresh = free && had !== undefined && n >= had && n > 0;
      if (step) { step.getAnimations().forEach((a) => a.cancel()); step.classList.toggle('gone', free); }
      if (!free) { if (!p.under) { const r = make('img', 'cm-ring'); r.alt = ''; r.draggable = false; r.src = stamped(AT + 'mark_ring.webp'); r.title = `${n + 1}. ${chapter.title}, ${chapter.year}`; r.onclick = () => answer(`${chapter.title}, ${chapter.year}. ${n > 1 && !isOpen(c, n - 1) ? 'The battles before it come first.' : `Win battle ${n} to open it.`}`); marks.append(put(r, ...p.at)); } return; } // still to come
      const b = make('button', `cm-fight ${p.side || 'r'}${won(p.id) ? ' won' : ''}${p.past ? ' past' : ''}`), t = make('span'); b.type = 'button'; b.dataset.fight = p.id;
      if (!p.under) { const m = make('img', 'cm-mark'); m.alt = ''; m.draggable = false; m.src = stamped(`${AT}mark_${p.fort ? 'fort' : 'field'}${won(p.id) ? '_won' : ''}.webp`); b.append(m); }
      const no = make('i', '', `${n + 1}`); t.append(no, chapter.title); b.append(t); put(b, ...p.at); if (p.off) { t.style.translate = `calc(var(--u)*${p.off[0]}) calc(var(--u)*${p.off[1]})`; }
      b.setAttribute('aria-label', `Battle ${n + 1}, ${chapter.title}, ${chapter.year}${won(p.id) ? ', won' : ''}`);
      b.onclick = () => { if (chosen() === p.id && !p.past) ($('btn-on').hidden ? begin : $('btn-on')).focus(); else choose(p.id); }; marks.append(b);
      if (fresh && !calm.matches) {
        const start = wait; b.classList.add('coming'); later.push(() => {
          if (step) step.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 1500, delay: start, easing: 'ease-in-out', fill: 'backwards' });
          b.animate([{ opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1 }], { duration: 450, delay: start + (step ? 1350 : 0), easing: 'ease-out', fill: 'backwards' }).finished.then(() => b.classList.remove('coming'), () => {});
        }); wait += 1500;
      }
    });
    if (had !== all) { try { localStorage.setItem(SEEN, JSON.stringify({ ...seen(), [c.id]: all })); } catch (e) { /* storage unavailable */ } }
    for (const go of later) go(); press();
    const v = viewsOf(c), other = v.length > 1 && v.find((q) => q !== s.view), first = other && find(other.fights.find((q) => !q.past).id).n; turn.hidden = !other || !isOpen(c, first); if (!turn.hidden) { turn.textContent = v.indexOf(other) ? 'The later years' : 'The early years'; turn.onclick = () => choose(first === 0 ? c.chapters[0].id : c.chapters[first].id); }
  }
  const begin = $('btn-start'), worded = () => begin.classList.toggle('cm-other', begin.textContent.trim() !== 'Begin'); new MutationObserver(worded).observe(begin, { childList: true, characterData: true, subtree: true }); worded(); // the plate says Begin; for any other word there is a plate without one
  const press = () => { name.textContent = find(chosen())?.chapter.title || ''; for (const b of marks.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.fight === chosen() ? 'true' : 'false'); };
  const title = () => { head.replaceChildren(); if (!camp) return; const t = make('div'); t.append(make('b', '', camp.legend), make('small', '', `${count(camp)}, ${years(camp)}`)); if (openOnes(camp) < camp.chapters.length) t.append(make('small', 'cm-next', 'Win a battle to open the next.')); head.append(thing(camp.id), t); };

  function choose(id) { // one battle: its story in the panel, and the sheet on which it stands
    const c = find(id).campaign, v = viewOf(c, id), b = document.querySelector(`#legends [data-chapter="${id}"]`);
    if (b && chosen() !== id) b.click();
    if (v !== view) fly(v).then((ok) => { if (ok) focus(id); }); else { press(); focus(id); }
  }
  const focus = (id) => document.activeElement?.closest('.order') || marks.querySelector(`[data-fight="${id}"]`)?.focus({ focusVisible: keyed, preventScroll: true }); // whoever is already at Begin or Continue stays there

  // ---------------------------------------------------------------- nearer and farther
  async function fly(v, quick) { // v: a closer sheet, or null for the whole map
    hush(); const turn_ = ++moving, from = view, a = eye, to = v ? { at: v.mid, zoom: v.zoom } : { at: MID, zoom: 1 }, s = v && sheet(v), old = from && sheets.get(from.id); view = v;
    marks.replaceChildren(); turn.hidden = true; host.classList.toggle('cm-near', !!v); back.textContent = v ? 'All campaigns' : 'Back'; legends.inert = !!v; title(); if (!v) people();
    if (s) { s.el.style.opacity = 0; s.el.hidden = false; if (!s.done) { await Promise.race([s.ready, new Promise((ok) => setTimeout(ok, 700))]); s.done = true; } if (turn_ !== moving) return false; }
    const soft = (lo, hi, t) => { const u = Math.max(0, Math.min(1, (t - lo) / (hi - lo))); return u * u * (3 - 2 * u); }, k = a.zoom / to.zoom, still = quick || calm.matches;
    const hold = Math.abs(1 - k) > 0.02 ? [0, 1].map((i) => (to.at[i] - a.at[i] * k) / (1 - k)) : null; // the one place that stays where it is while everything grows round it
    const set = (t) => {
      const e = t * t * (3 - 2 * t), zoom = a.zoom * (to.zoom / a.zoom) ** e; eye = { zoom, at: hold ? hold.map((h, i) => h + (a.at[i] - h) * a.zoom / zoom) : a.at.map((q, i) => q + (to.at[i] - q) * e) }; if (t === 1) eye = to;
      const go = 1 - soft(0.35, 0.85, t), come = soft(0.25, 0.75, t); if (s && s !== old) s.el.style.opacity = come; if (old && old !== s) old.el.style.opacity = go;
      whole.style.opacity = v ? (from ? 0 : go) : from ? come : 1; legends.style.opacity = top.style.opacity = v ? (from ? 0 : 1 - soft(0, 0.3, t)) : from ? soft(0.7, 1, t) : 1; look();
    };
    if (!still) await new Promise((ok) => { const t0 = performance.now(), go = (now) => { if (turn_ !== moving) return ok(); const t = Math.min(1, Math.max(0, (now - t0) / TIME)); set(t); t < 1 ? requestAnimationFrame(go) : ok(); }; requestAnimationFrame(go); });
    if (turn_ !== moving) return false;
    set(1); for (const q of sheets.values()) q.el.hidden = q !== s; whole.style.visibility = v ? 'hidden' : ''; legends.style.visibility = v ? 'hidden' : '';
    if (v) stand(s); return true;
  }
  const show = () => { whole.style.visibility = legends.style.visibility = ''; };

  function near(c, id = current(c).id, quick) {
    camp = c; document.querySelector('#battles.inside') && $('legend-head').firstChild?.click(); document.querySelector(`#legends [data-legend="${c.id}"]`)?.click(); // the panel: the legend, then the battle
    if (chosen() !== id) document.querySelector(`#legends [data-chapter="${id}"]`)?.click();
    show(); return fly(viewOf(c, id), quick).then((ok) => { if (ok) focus(id); });
  }
  function far() {
    const c = camp; camp = null; globalThis.app?.story?.untell?.(); show(); fly(null).then((ok) => { if (ok && c) legends.querySelector(`[data-campaign="${c.id}"]`)?.focus({ focusVisible: keyed }); });
  }
  const step = () => (view ? far() : close());
  back.onclick = step;

  // ---------------------------------------------------------------- keys
  addEventListener('pointerdown', () => { keyed = false; }, true); addEventListener('keydown', () => { keyed = true; }, true);
  const WAY = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
  addEventListener('keydown', (e) => {
    if (!on || host.hidden || !$('screen-menu').hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); step(); return; }
    const d = WAY[e.key]; if (!d || e.target.matches?.('input, select, textarea')) return; const here = document.activeElement;
    if (view) {
      if (here?.closest?.('.order') && !here.matches('#start-lede')) return; // in the panel the arrows are its own
      const all = camp.chapters.filter((_, n) => isOpen(camp, n)), i = all.findIndex((q) => q.id === chosen()), to = all[i + (d[0] + d[1])]; e.preventDefault(); if (to) { choose(to.id); }
      return;
    }
    const all = [...legends.querySelectorAll('button')], at = (b) => LEGENDS[b.dataset.campaign].seal; e.preventDefault(); if (!all.includes(here)) { (legends.querySelector(`[data-campaign="${find(chosen())?.campaign.id}"]`) || all[0]).focus(); return; }
    const [x, y] = at(here); let best = null, least = 1e9;
    for (const b of all) { const [p, q] = at(b), u = (p - x) * d[0] + (q - y) * d[1], w = Math.abs((p - x) * d[1]) + Math.abs((q - y) * d[0]); if (b !== here && u > 8 && w < u * 2.5 + 30 && u + w * 1.8 < least) { least = u + w * 1.8; best = b; } }
    best?.focus();
  }, true);

  async function open(c, id) {
    if (on) return; on = true; box.hidden = false; size(); host.classList.add('cm-open'); people(); back.textContent = 'Back';
    await Promise.race([Promise.all([picture(paper, 'map_paper'), picture(whole, 'map_whole')]), new Promise((ok) => setTimeout(ok, 1500))]); if (!on) return;
    host.classList.add('cm-there'); const word = letGo(); if (word) setTimeout(() => answer(word), 1600); if (c) { await new Promise((ok) => setTimeout(ok, calm.matches ? 0 : 350)); if (on) near(c, id); } else legends.querySelector('button')?.focus({ focusVisible: keyed });
  }
  function close() {
    if (!on) return; on = false; moving++; camp = view = null; eye = { at: MID, zoom: 1 }; globalThis.app?.story?.untell?.(); host.classList.remove('cm-open', 'cm-there', 'cm-near'); box.hidden = true; marks.replaceChildren(); head.replaceChildren(); turn.hidden = true;
    for (const q of sheets.values()) q.el.hidden = true; show(); whole.style.opacity = legends.style.opacity = top.style.opacity = 1; hush(); legends.inert = false; look(); onClose();
  }
  new ResizeObserver(size).observe(box); wide.addEventListener('change', () => { if (on && !wide.matches) close(); });
  const map = { open, close, get on() { return on; } }; if (globalThis.app) globalThis.app.campmap = map; return map; // js/story.js leaves Escape to the map
}
