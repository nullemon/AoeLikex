// Colours for people who see red and green alike (docs/next-work-8.md, C4): blue in the place of green, bright orange in the place of red, and sides that stay apart.
// How far the colours lie apart for such eyes was measured with the matrices of Machado, Oliveira and Fernandes (2009), for both kinds, red-blind and green-blind; the numbers are in docs/colours.md.
//   EYES.on                 is it chosen? remembered in the browser; the button is in the menu (js/main.js)
//   seen(color)             the colour that is drawn in the place of this one
//   SIDES[mine]             what the others wear when the player wears colour `mine` (COLOURS in js/data.js)
//   FILL                    tints for the pictures that are green, amber and red (js/bits.js tint)
//   sign(ctx, n, x, y, r)   the mark of side n on the small map, so that no side is known by its colour alone: the player's own as always (a dot, for a house a square), then a triangle, a flat bar and a cross
const KEPT = 'age-of-india-eyes'; export const EYES = { on: false }; try { EYES.on = localStorage.getItem(KEPT) === 'clear'; } catch (e) { /* storage unavailable, or no browser */ }
const GOOD = '#5cc8ff', BAD = '#ff8a1a', TURN = { '#8df07a': GOOD, '#7dff7d': GOOD, '#ff5a4d': BAD, '#ff6a55': BAD, '#ff3a2a': BAD, '#ff9d78': '#ffa23c', '#ffb39a': '#ffb25c', '#ff9a4d': '#ffffff' };
export const seen = (color) => (EYES.on && TURN[color]) || color;
export const FILL = { good: '#3f9fe0', mid: '#e9dcae', low: '#f07a10', tile_ok: '#4db4ff', tile_no: '#ff7a00', tile_meh: '#f0dfb0' }; // the health in its trough, and the flour on a plot
export const SIDES = [[1, 2, 4], [0, 2, 4], [1, 0, 4], [1, 4, 6], [1, 0, 2], [2, 0, 4], [2, 0, 1], [1, 4, 6]];
export function setEyes(on) { EYES.on = on; if (typeof document !== 'undefined') document.documentElement.classList.toggle('eyes', on); try { localStorage.setItem(KEPT, on ? 'clear' : 'normal'); } catch (e) { /* storage unavailable */ } }
if (typeof document !== 'undefined' && EYES.on) document.documentElement.classList.add('eyes');
export const SIGNS = [null, [[0, -1.35], [1.3, 0.95], [-1.3, 0.95]], [[-1.6, -0.65], [1.6, -0.65], [1.6, 0.65], [-1.6, 0.65]], [[-0.5, -1.4], [0.5, -1.4], [0.5, -0.5], [1.4, -0.5], [1.4, 0.5], [0.5, 0.5], [0.5, 1.4], [-0.5, 1.4], [-0.5, 0.5], [-1.4, 0.5], [-1.4, -0.5], [-0.5, -0.5]]];
export function sign(ctx, n, x, y, r) { const at = SIGNS[n]; if (!EYES.on || !at) return false; ctx.beginPath(); for (const [i, j] of at) ctx.lineTo(x + i * r, y + j * r); ctx.closePath(); ctx.fill(); return true; }
