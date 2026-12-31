// How to Play: two pages, "Your first match" and "All keys". They are written once, in index.html (#help, the panel of the start screen); the menu of a match shows a copy of them.
// A page that is longer than its place shows it: the text fades at the lower edge, and an arrow stands there that turns on.
//   const how = howto();   how.show('first' or 'keys')   opens that page in both places, at its top
import { keyPage } from './keys.js';
const $ = (id) => document.getElementById(id);

// One such place with its pages; also js/almanac.js. Returns show(key).
export function pages(how) {
    const leafs = [...how.querySelectorAll('[data-how-page]')], tabs = [...how.querySelectorAll('[data-how]')], on = how.querySelector('.how-on'), open = () => leafs.find((p) => !p.hidden);
    const read = () => { const p = open(); if (!p) return; const more = p.clientHeight > 0 && p.scrollTop + p.clientHeight < p.scrollHeight - 3; on.hidden = !more; for (const q of leafs) q.classList.toggle('more', q === p && more); };
    const show = (key) => { for (const p of leafs) p.hidden = p.dataset.howPage !== key; for (const b of tabs) b.setAttribute('aria-pressed', b.dataset.how === key ? 'true' : 'false'); open().scrollTop = 0; read(); };
    for (const b of tabs) b.addEventListener('click', () => { show(b.dataset.how); });
    for (const p of leafs) { p.addEventListener('scroll', read); new ResizeObserver(read).observe(p); }
    on.addEventListener('click', () => { const p = open(); p.scrollBy({ top: p.clientHeight * 0.8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); });
    addEventListener('keydown', (e) => { // the page turns with the keys of reading, whatever is chosen
      const p = open(); if (!p || !p.checkVisibility() || e.ctrlKey || e.metaKey || e.altKey) return; const d = { ArrowDown: 48, ArrowUp: -48, PageDown: p.clientHeight * 0.8, PageUp: -p.clientHeight * 0.8, End: 1e5, Home: -1e5 }[e.key]; if (!d) return; p.scrollBy({ top: d }); e.preventDefault(); e.stopPropagation();
    }, true);
    return show;
}
export function howto() {
  const first = document.querySelector('#help .how'), copy = first.cloneNode(true); $('menu-keys').prepend(copy); for (const at of [first, copy]) keyPage(at); const all = [first, copy].map(pages);
  return { show: (key) => { for (const show of all) show(key); } };
}
