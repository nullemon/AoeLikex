// The choice of what to play, on the left of the start screen: the open match, the legends, and the chapters of the legend who is chosen.
// Also the sheet with the opening story of the next chapter, shown after a won battle.
import { stamped } from './fresh.js';
import { CAMPAIGNS, find, summon, won, winsOf, isOpen, current, following, win } from './campaigns.js';
import { AGES } from './data.js';
import { leftOf, AUTOS } from './save.js';
import { LEVEL_NAME } from './levels.js';

const $ = (id) => document.getElementById(id);
const BACK = 'age-of-india-back'; // the battle one comes from, so that the menu opens at the same place
const GONE = 'age-of-india-gone'; // a word about saved games that had to go while the page was being left: said on the next occasion
export const letGo = (text) => { try { if (text) { localStorage.setItem(GONE, text); return text; } const was = localStorage.getItem(GONE); if (was) localStorage.removeItem(GONE); return was; } catch (e) { return null; } };
export const playedFor = (t) => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
// What storeAuto of js/save.js let go, in words; nothing when there was nothing.
export const goneText = (gone, titleOf) => { const all = (list) => list.map((s) => (s.fits ? `${titleOf(s)}, ${playedFor(s.time)} played` : 'a game of an earlier version')).join('; '), [many, full, again] = ['many', 'full', 'again'].map((k) => gone.filter((s) => s.because === k)); return [many.length && `The game keeps ${AUTOS.length} matches by itself. The oldest was let go: ${all(many)}.`, full.length && `There was no more room on this device. The oldest was let go: ${all(full)}.`, again.length && `The other game of this battle was let go: ${all(again)}. This one is kept.`].filter(Boolean).join(' '); };
// The word on the plate that begins a battle. A battle that was left has "Continue" on the large plate, and this one stands small below it.
export const plateWord = () => (globalThis.app?.left?.fits ? 'Begin again' : 'Begin');

const plate = (face, name, under, set = {}) => { // one plate of stone: a picture, a name and a line under it
  const b = document.createElement('button'), i = document.createElement('img'), s = document.createElement('span'), n = document.createElement('b');
  b.type = 'button'; b.className = name.length > 16 ? 'battle long' : 'battle'; i.alt = ''; n.textContent = name; s.append(n, ...[under].flat()); b.append(i, s);
  if (face) i.dataset.pic = face + ':0'; else i.src = stamped('assets/ui/i_next.png');
  return Object.assign(b, set);
};
const more = (text) => { const i = document.createElement('i'); i.textContent = text; return i; }; // left out where there is little room
export const line = (id) => { // "Chapter 2 · Place, year"; a long life is told in several campaigns, whose first chapters carry the name of the campaign in part
  const { campaign: { chapters }, n, chapter } = find(id), parts = chapters.slice(0, n + 1).filter((c) => c.part).length;
  return `${parts ? `Campaign ${parts}, chapter` : 'Chapter'} ${n + 1} · ${chapter.place}, ${chapter.year}`;
};

export function chooser(app) {
  const list = $('legends'), open = document.querySelector('[data-play=""]'), first = { lede: $('start-lede').innerHTML, eyebrow: $('start-eyebrow').textContent };
  let legend = null; // whose chapters are on the wall; null: the legends themselves

  const press = () => {
    open.setAttribute('aria-pressed', app.play ? 'false' : 'true');
    for (const b of list.querySelectorAll('[data-chapter]')) b.setAttribute('aria-pressed', b.dataset.chapter === app.play ? 'true' : 'false');
    for (const b of list.querySelectorAll('[data-legend]')) b.setAttribute('aria-pressed', app.play && find(app.play).campaign.id === b.dataset.legend ? 'true' : 'false');
  };
  const tell = (id) => { // the tale on the right: of the battle, or of the open match
    app.play = id; press(); app.story.untell(); waiting(id);
    $('start-eyebrow').textContent = id ? line(id) : first.eyebrow;
    if (!id) { $('start-lede').innerHTML = first.lede; if (app.tale) app.tale(); return; }
    $('start-lede').textContent = '';
    summon(id).then((m) => { if (app.play === id) { $('start-lede').innerHTML = m.story; $('start-lede').scrollTop = 0; app.story.tell($('btn-help'), id + '_story', app.quietAt === id); } }, () => { if (app.play === id) $('start-lede').textContent = 'This battle could not be fetched. Is the connection gone? Choose it again to try once more.'; });
  };

  app.retell = () => { if (app.play) app.story.tell($('btn-help'), app.play + '_story', true); }; // back from the story page: the button to listen, but no voice by itself
  // Was this battle left before its end? Then the page offers to go on with it, and says how far it had come.
  const waiting = (id) => {
    const left = app.left = id ? leftOf(id) : null, on = $('btn-on'), go = left && left.fits, say = $('left-says'), start = $('btn-start'); on.hidden = !go; document.querySelector('.order').classList.toggle('left', !!go);
    if (go) { on.lastChild.textContent = `${playedFor(left.time)} played${LEVEL_NAME[left.level] ? ', ' + LEVEL_NAME[left.level] : ''}`; on.disabled = start.disabled; }
    if (!start.disabled) start.textContent = plateWord(); start.title = go ? 'From the beginning. The game that was left is given up as soon as the new one is a minute old.' : '';
    say.hidden = !left; if (left) say.textContent = go ? 'Begin again: the game that was left is given up.' : 'The game that was left here was saved by an earlier version. It cannot be opened any more.';
  };

  // ---- a long list is turned by whole pages, with the two arrows or by scrolling
  const turn = $('legend-turn'), size = () => { const b = list.children; return b.length ? list.children[0].offsetHeight + (parseFloat(getComputedStyle(list).rowGap) || 0) : 1; };
  const across = () => getComputedStyle(list).gridTemplateColumns.split(' ').length;
  const count = () => {
    const n = list.children.length, rows = Math.max(1, Math.round((list.clientHeight + 4) / size())), at = Math.round(list.scrollTop / size()), w = across();
    $('legend-count').textContent = `${at * w + 1} to ${Math.min(n, (at + rows) * w)} of ${n}`;
    $('legend-back').disabled = at === 0; $('legend-on').disabled = list.scrollTop + list.clientHeight >= list.scrollHeight - 2;
  };
  const fit = () => { // room for whole plates only
    if ($('screen-start').hidden || !list.children.length) return;
    list.style.height = list.style.flex = ''; turn.hidden = true;
    const s = size(), rows = Math.ceil(list.children.length / across()), room = () => Math.max(1, Math.floor((list.clientHeight + 5) / s));
    if (rows > room()) { turn.hidden = false; const n = room(); list.style.flex = 'none'; list.style.height = `${n * s - (parseFloat(getComputedStyle(list).rowGap) || 0)}px`; }
    count();
  };
  const go = (d) => { const s = size(); list.scrollTo({ top: (Math.round(list.scrollTop / s) + d * Math.max(1, Math.round((list.clientHeight + 4) / s))) * s }); };
  $('legend-back').onclick = () => go(-1); $('legend-on').onclick = () => go(1);
  list.addEventListener('scroll', count); new ResizeObserver(fit).observe($('battles'));
  // The text beside the list: only whole lines are shown, and an arrow where it goes on below. Nothing else on the sheet moves for it.
  const lede = $('start-lede'), below = document.createElement('button'); below.type = 'button'; below.id = 'lede-on'; below.hidden = true; below.setAttribute('aria-label', 'Read on'); lede.parentNode.append(below);
  const lineOf = () => parseFloat(getComputedStyle(lede).lineHeight) || 20;
  const read = () => {
    const h = lede.clientHeight, l = lineOf(), t = lede.scrollTop, long = h > 0 && lede.scrollHeight > h + 3, more = long && t + h < lede.scrollHeight - 3, rest = (x) => { const r = x % l; return r < 1 || l - r < 1 ? 0 : r; };
    below.hidden = !more; lede.classList.toggle('long', long); if (!long) return;
    for (const [k, v] of [['--a', (t > 3 && rest(t) ? l - rest(t) : 0) + 'px'], ['--b', (more ? rest(t + h) : 0) + 'px'], ['--above', t > 3 ? 0.35 : 1], ['--below', more ? 0.35 : 1]]) lede.style.setProperty(k, v);
  };
  below.onclick = () => { const l = lineOf(), to = Math.round(lede.scrollTop / l) + Math.max(1, Math.floor(lede.clientHeight / l) - 2); lede.scrollTo({ top: to * l, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
  lede.addEventListener('scroll', read); new ResizeObserver(read).observe(lede); new MutationObserver(read).observe(lede, { childList: true, characterData: true, subtree: true });
  const show = (b) => { if (b && b.offsetTop + b.offsetHeight > list.scrollTop + list.clientHeight || b && b.offsetTop < list.scrollTop) list.scrollTop = b.offsetTop; };

  const legends = () => {
    legend = null; $('legend-head').replaceChildren();
    $('battles').classList.remove('inside');
    list.replaceChildren(...CAMPAIGNS.map((c) => {
      const n = c.chapters.length, w = winsOf(c), b = plate(c.face, c.legend, [more(`${AGES[c.age].name}, `), w ? `${w} of ${n} won` : n === 1 ? '1 battle' : `${n} battles`], { onclick: () => { chapters(c); tell(current(c).id); $('legend-head').firstChild.focus({ focusVisible: false }); } });
      b.dataset.legend = c.id; return b;
    }));
    finish();
  };
  const chapters = (c, id) => {
    legend = c; $('battles').classList.add('inside');
    const back = plate('', 'All legends', c.legend, { // the way back: an arrow to the left and the words, lower than a chapter, so that it is not taken for one
       onclick: () => { legends(); list.querySelector(`[data-legend="${c.id}"]`).focus({ focusVisible: false }); } });
    back.classList.remove('long'); back.classList.add('back'); $('legend-head').replaceChildren(back);
    list.replaceChildren(...c.chapters.map((ch, n) => {
      const free = isOpen(c, n), b = plate(ch.face || c.face, `${n + 1}.\u00a0${ch.title}`, !free ? ['Closed', more(`. First win chapter ${n}`)] : (won(ch.id) ? `${ch.year}, won` : ch.year).replace(/^[a-z]/, (l) => l.toUpperCase()), { disabled: !free, onclick: () => tell(ch.id) });
      b.dataset.chapter = ch.id; return b;
    }));
    finish(id || current(c).id);
  };
  const finish = (id) => {
    press(); list.scrollTop = 0; fit(); if (app.sprites.man) app.ui.fillPics($('battles')); // while the artwork is loading js/title.js does it afterwards
    show(id ? list.querySelector(`[data-chapter="${id}"]`) : list.querySelector('[data-legend][aria-pressed="true"]'));
  };
  open.addEventListener('click', () => { if (legend) legends(); tell(null); });

  legends();
  let from = null; try { from = sessionStorage.getItem(BACK); sessionStorage.removeItem(BACK); } catch (e) { /* storage unavailable */ }
  const at = from && find(from); app.quietAt = from; // one has just come from this battle: its story is not told again by itself
  if (at) { const id = isOpen(at.campaign, at.n) ? (following(from) && won(from) && !won(following(from).id) ? following(from).id : from) : current(at.campaign).id; chapters(at.campaign, id); tell(id); }
  document.fonts.ready.then(() => { fit(); read(); });
}

// Called when the menu is left for: the battle one was in.
export function comeBack(id) { try { if (id) sessionStorage.setItem(BACK, id); } catch (e) { /* storage unavailable */ } }

// After a battle: remembers a victory and offers what follows. begin: starts app.play.
export function afterBattle(app, victory, begin) {
  if (victory && app.play) win(app.play, app.difficulty);
  const at = victory && app.play && find(app.play); if (at && at.n === at.campaign.chapters.length - 1 && winsOf(at.campaign) === at.campaign.chapters.length) $('end-text').append(` This was the last battle of the campaign “${at.campaign.legend}”: the whole campaign is won.`);
  const next = app.play ? following(app.play) : null, on = $('btn-next'), again = $('btn-again');
  on.hidden = !next || !won(app.play); const onward = !!next && victory; again.classList.toggle('primary', !onward); again.classList.toggle('plain', onward); on.classList.toggle('primary', onward); on.classList.toggle('plain', !onward);
  on.onclick = () => {
    if (matchMedia('(min-width: 901px) and (min-height: 521px)').matches) { $('btn-leave').click(); return; } // to the campaign map, which opens at the next battle (js/startmenu.js)
    app.story.untell();
    on.disabled = true; on.textContent = 'One moment…';
    summon(next.id).then((m) => {
      $('next-title').textContent = next.title; $('next-when').textContent = line(next.id); $('next-story').textContent = m.hint || ''; // short: the story is told once, with drawings and the narrator, on the page that Begin opens
      $('screen-end').hidden = true; $('screen-next').hidden = false; $('screen-next').scrollTop = 0; $('btn-march').focus({ focusVisible: false });
      $('btn-march').onclick = () => { app.play = next.id; $('screen-next').hidden = true; begin(); };
    }, () => { on.textContent = 'Not found. Try again'; return true; }).then((bad) => { on.disabled = false; if (!bad) on.textContent = 'Next battle'; });
  };
}
