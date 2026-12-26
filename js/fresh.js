// Every file carries a version mark (?v=...), so that a browser can never put an old picture beside a new list of its frames. The marks stand in
// index.html (window.MARK, one for each folder in assets/, in sprites/ one for each file) and are written there by tools/stamp.py before each release. stamped() puts one on an address.
// A file without a mark, or a game played from this very computer, where files change without a release: the first time in a visit the browser
// asks whether its copy is still good (a few bytes, nothing is sent twice).
const MARK = globalThis.MARK || {}, HOME = globalThis.location ? /^(localhost|127\.|\[::1\]|$)/.test(location.hostname) : true;
export const stamped = (url) => { const m = /(?:^|\/)(?:assets\/(?:\w+\/\.\.\/)?(\w+)|css)\/([^?]*)$/.exec(url), k = m && MARK[m[1] || 'css'], v = k && (k[m[2]] || (typeof k === 'string' && k)); return v ? url + '?v=' + v : url; };
const sure = new Set();
// A file that does not arrive is asked for twice more, after a short rest, and then not from the browser's own store.
async function again(job) { for (let n = 0; ; n++) try { return await job(n); } catch (e) { if (n === 2) throw e; await new Promise((ok) => setTimeout(ok, 700 * (n + 1))); } }
async function get(url, n) {
  const u = stamped(url), r = await fetch(u, { cache: n ? 'reload' : sure.has(u) ? 'force-cache' : u === url || HOME ? 'no-cache' : 'default' });
  if (!r.ok) throw new Error('Could not load ' + url);
  sure.add(u);
  return r;
}
export const fresh = (url) => again((n) => get(url, n));
export const freshJson = (url) => again((n) => get(url, n).then((r) => r.json()));
export const freshBytes = (url) => again((n) => get(url, n).then((r) => r.arrayBuffer()));
export const freshImage = (url) => again((n) => picture(url, n));
async function picture(url, n) {
  const at = URL.createObjectURL(await (await get(url, n)).blob());
  try { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Could not load ' + url)); i.src = at; }); } finally { URL.revokeObjectURL(at); }
}
