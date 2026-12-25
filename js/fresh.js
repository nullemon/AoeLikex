// Files as they are on the server now. The server need not say how long a copy may be kept, so a browser may hold on to an old one after an
// update, and an old picture beside a new list of its frames is a jumble. The first time in a visit a file is asked for, the browser must
// ask whether its copy is still good (a few bytes, nothing is sent twice); after that the copy is used. The scripts are seen to in index.html.
const sure = new Set();
export async function fresh(url) {
  const r = await fetch(url, { cache: sure.has(url) ? 'force-cache' : 'no-cache' });
  if (!r.ok) throw new Error('Could not load ' + url);
  sure.add(url);
  return r;
}
export const freshJson = (url) => fresh(url).then((r) => r.json());
export async function freshImage(url) {
  const at = URL.createObjectURL(await (await fresh(url)).blob());
  try { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Could not load ' + url)); i.src = at; }); } finally { URL.revokeObjectURL(at); }
}
