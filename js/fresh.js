// Every file carries a version mark (?v=...), so that a browser can never put an old picture beside a new list of its frames. The marks stand in
// index.html (window.MARK, one for each folder in assets/, in sprites/ one for each file) and are written there by tools/stamp.py before each release. stamped() puts one on an address.
// A file without a mark, or a game played from this very computer, where files change without a release: the first time in a visit the browser
// asks whether its copy is still good (a few bytes, nothing is sent twice).
const MARK = globalThis.MARK || {}, HOME = globalThis.location ? /^(localhost|127\.|\[::1\]|$)/.test(location.hostname) : true;
export const stamped = (url) => { const m = /(?:^|\/)(?:assets\/(?:\w+\/\.\.\/)?(\w+)|css)\/([^?]*)$/.exec(url), k = m && MARK[m[1] || 'css'], v = k && (k[m[2]] || (typeof k === 'string' && k)); return v ? url + '?v=' + v : url; };
const sure = new Set();
// A file that does not arrive is asked for twice more, after a short rest: first the browser's own store will do, then only a new one.
async function again(job) { for (let n = 0; ; n++) try { return await job(n); } catch (e) { if (n === 2) throw e; await new Promise((ok) => setTimeout(ok, 700 * (n + 1))); } }
async function get(url, n, more) {
  const u = stamped(url), r = await fetch(u, { ...more, cache: n === 1 ? 'force-cache' : n ? 'reload' : sure.has(u) ? 'force-cache' : u === url || HOME ? 'no-cache' : 'default' });
  if (!r.ok) throw new Error('Could not load ' + url);
  sure.add(u);
  return r;
}
export const fresh = (url, more) => again((n) => get(url, n, more)); // more: { priority: 'low' } for what can wait
export const freshJson = (url) => again((n) => get(url, n).then((r) => r.json()));
export const freshBytes = (url) => again((n) => get(url, n).then((r) => r.arrayBuffer()));
export const freshImage = (url) => again((n) => picture(url, n));
async function picture(url, n) {
  const at = URL.createObjectURL(await (await get(url, n)).blob());
  try { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Could not load ' + url)); i.src = at; }); } finally { URL.revokeObjectURL(at); }
}

// The signs on the buttons and the portraits of the leaders are brought once, at the start, and kept: a button never stands empty because a file did not arrive in the middle of a battle.
const kept = new Map();
export const pic = (url) => kept.get(url) || stamped(url);
export const hoard = (urls) => Promise.all(urls.filter((u) => !kept.has(u)).map((u) => fresh(u).then((r) => r.blob()).then((b) => { kept.set(u, URL.createObjectURL(b)); }).catch(() => {})));
export const SIGNS = 'amove armour axe beam bell build calendar cancel capital carriage cart chisels coat demolish drums elephantcare eye f_column f_free f_line f_loose f_ring f_wedge foe1 foe2 foe3 fort founding front gather geometry ghati guard herbs hold horsecare inside mail measures muster next out pana patrol physician plough pursue ranks reach1 reach2 roads rush scout scouts shoal siege slits stirrups stop strings surgeons together volley wait waterengine wootz'.split(' ').map((k) => `assets/ui/i_${k}.png`).concat('assets/ui/g_dismiss.webp');
// Any other picture of the page that does not arrive is asked for again, more and more slowly, and shows nothing until it is there.
if (globalThis.document) document.addEventListener('error', (e) => {
  const i = e.target; if (!i || i.tagName !== 'IMG' || i.onerror || i.asks || !/\/assets\//.test(i.src)) return; const src = i.src; i.asks = 1; i.style.visibility = 'hidden';
  const ask = async (n) => {
    if (n > 12 || i.src !== src) { i.asks = 0; i.style.visibility = ''; return; }
    try { const r = await fetch(src, { cache: n % 2 ? 'reload' : 'force-cache' }); if (!r.ok) throw 0; i.src = URL.createObjectURL(await r.blob()); i.asks = 0; i.style.visibility = ''; } catch (x) { setTimeout(() => ask(n + 1), Math.min(15000, 500 * (n + 1))); }
  }; ask(0);
}, true);
