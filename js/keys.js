// The player's own keys. Everywhere else the game speaks of OUR keys (Q marches, E defends): this file translates. MAP holds only what was changed: pressed key -> our key.
// It is always a pure exchange: whoever gives Defend the G gives Guard the E. So no two orders ever share a key, and no order loses its key; the letters of the buttons that build and train go along.
//   given(e)     our key for the key that was pressed      shown(k)    the key to press for our key k      keyed(text)    a text with "(Q)" in it, with the player's key
//   keyPage(at)  the keys on the page How to Play, All keys: a click on one, then the new key; "Back to ours"
const KEY = 'age-of-india-keys', MAP = new Map(), told = [];
const NAMES = { w: 'Look up', a: 'Look left', s: 'Look down', d: 'Look right', h: 'Royal Hall', '.': 'Next idle villager', p: 'Pause', ',': 'All your soldiers', q: 'March and fight', x: 'Stop', e: 'Defend', g: 'Guard', t: 'Patrol', z: 'Lie in wait', m: 'March together', l: 'Line', c: 'Column', v: 'Wedge', b: 'Ring', o: 'Loose', n: 'Free', f: 'Front', r: 'Turn a wall' };
const fits = (k) => typeof k === 'string' && k.length === 1 && !/[\d\s+\-=_]/.test(k);
try { const was = JSON.parse(localStorage.getItem(KEY)); if (was && Object.entries(was).every(([k, v]) => fits(k) && fits(v)) && Object.keys(was).sort().join() === Object.values(was).sort().join()) for (const k in was) MAP.set(k, was[k]); } catch (e) { /* storage unavailable, or no browser */ }
const keep = () => { try { if (MAP.size) localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(MAP))); else localStorage.removeItem(KEY); } catch (e) { /* storage unavailable */ } for (const f of told) f(); };

export const given = (e) => { const k = e.shiftKey && e.code === 'Period' ? '.' : e.key.toLowerCase(); return MAP.get(k) ?? k; };
export const shown = (k) => { for (const [p, ours] of MAP) if (ours === k) return p; return k; };
export const keyed = (text) => (MAP.size ? text.replace(/\(([A-Z.,])\)/g, (a, k) => `(${shown(k.toLowerCase()).toUpperCase()})`) : text);
export const tapped = (text) => (text && globalThis.matchMedia?.('(pointer: coarse)').matches ? text.replace(/\b(r)ight[- ]click(?: on\b)?/gi, (a, r) => (r === 'R' ? 'Tap' : 'tap')) : text); // a finger has no right button
export const onKeys = (f) => { told.push(f); };
export const ours = () => { MAP.clear(); keep(); };
// Our key k is to lie on the key p. Returns our key that lay there and now lies on the old one of k, or ''.
export function give(k, p) { if (!fits(p)) return null; const old = shown(k), other = MAP.get(p) ?? p; if (old === p) return ''; for (const [at, what] of [[p, k], [old, other]]) if (at === what) MAP.delete(at); else MAP.set(at, what); keep(); return other; }

export function keyPage(at) {
  const all = [...at.querySelectorAll('kbd')].filter((b) => NAMES[b.textContent.trim().toLowerCase()]), page = at.querySelector('[data-how-page="keys"]'), ring = page.querySelector('.keyring'), say = document.createElement('p'), back = document.createElement('button'); let end = null;
  const word = 'Click a letter on this page, then press the key you want for it.', name = (k) => shown(k).toUpperCase(), tell = (t) => { say.textContent = t; };
  for (const b of all) b.dataset.ours = b.textContent.trim().toLowerCase();
  const show = () => { for (const b of all) b.textContent = name(b.dataset.ours); back.hidden = !MAP.size; };
  const ask = (b) => { if (end) end(); const k = b.dataset.ours; b.classList.add('asks'); b.textContent = '?'; tell(`${NAMES[k]}: press the new key. Escape leaves it as it is.`);
    const press = (e) => { if (['Shift', 'Control', 'Alt', 'Meta'].includes(e.key)) return; e.preventDefault(); e.stopImmediatePropagation(); if (e.key === 'Escape') { end(); tell(word); return; } const p = e.key.toLowerCase(), other = give(k, p);
      if (other === null) { tell('This key has work of its own. Press another, or Escape.'); return; } end(); tell(other && NAMES[other] ? `${NAMES[k]} is now ${name(k)}, and ${NAMES[other]} is ${name(other)}.` : `${NAMES[k]} is now ${name(k)}.`); };
    const away = (e) => { if (e.target !== b) { end(); tell(word); } };
    end = () => { removeEventListener('keydown', press, true); removeEventListener('pointerdown', away, true); b.classList.remove('asks'); end = null; show(); }; addEventListener('keydown', press, true); addEventListener('pointerdown', away, true); };
  for (const b of all) if (page.contains(b)) { b.tabIndex = 0; b.setAttribute('role', 'button'); b.setAttribute('aria-label', `${NAMES[b.dataset.ours]}: change the key`); b.addEventListener('click', () => ask(b)); b.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); ask(b); } }); }
  const row = document.createElement('div'); row.className = 'rekey'; say.setAttribute('role', 'status'); tell(word); back.type = 'button'; back.className = 'plain'; back.textContent = 'Back to ours'; back.addEventListener('click', () => { ours(); tell('All keys are as they were.'); }); row.append(say, back); ring.before(row); onKeys(show); show();
}
