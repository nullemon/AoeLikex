// The light of the great men: a narrow golden line round the figure of a hero and a faint light on the ground under him, breathing slowly.
// A leader of the enemy has the same in dim copper. Both lie behind the figure, so that its picture and its shadow stay as they are.
import { faceOf } from './data.js';

const RIM = 7, BREATH = 3.2; // width of the line in pixels of the picture; seconds of one breath
const LIGHTS = {
  gold: { rim: [[255, 240, 165, 255], [255, 222, 105, 250], [255, 200, 70, 190], [255, 190, 60, 130], [255, 180, 50, 85], [255, 175, 45, 48], [255, 170, 40, 20]], ground: '255,214,105', deep: 0.9 },
  copper: { rim: [[238, 138, 84, 250], [222, 116, 62, 220], [204, 100, 50, 140], [190, 90, 44, 75], [180, 84, 42, 35]], ground: '214,104,52', deep: 0.62 },
};
const rims = { gold: new WeakMap(), copper: new WeakMap() }, pools = {}; // the lines, one for each picture of a figure and gone with it
const lightOf = (e) => e.owner === 1 ? 'copper' : 'gold';
export const shines = (e) => e.kind === 'unit' && e.def.hero && !e.dead;

function rimOf(img, light) {
  let c = rims[light].get(img); if (c) return c;
  const iw = img.width, ih = img.height, w = iw + 2 * RIM, h = ih + 2 * RIM, from = img.getContext('2d').getImageData(0, 0, iw, ih).data;
  c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d'), id = ctx.createImageData(w, h), d = id.data, far = new Uint8Array(w * h).fill(9);
  let edge = [];
  for (let y = 0; y < ih; y++) for (let x = 0; x < iw; x++) if (from[(y * iw + x) * 4 + 3] > 200) { const i = (y + RIM) * w + x + RIM; far[i] = 0; edge.push(i); }
  for (let n = 1; n <= LIGHTS[light].rim.length; n++) { // outwards, one pixel at a time
    const next = [], q = LIGHTS[light].rim[n - 1];
    for (const i of edge) for (const j of [i - 1, i + 1, i - w, i + w]) if (far[j] === 9) { far[j] = n; next.push(j); d.set(q, j * 4); }
    edge = next;
  }
  ctx.putImageData(id, 0, 0); rims[light].set(img, c);
  return c;
}

function poolOf(light) {
  if (pools[light]) return pools[light];
  const c = pools[light] = document.createElement('canvas'); c.width = 128; c.height = 64;
  const ctx = c.getContext('2d'), g = ctx.createRadialGradient(64, 64, 6, 64, 64, 64), k = LIGHTS[light].ground;
  g.addColorStop(0, `rgba(${k},1)`); g.addColorStop(0.45, `rgba(${k},0.55)`); g.addColorStop(1, `rgba(${k},0)`);
  ctx.scale(1, 0.5); ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
  return c;
}

const breath = (e, time) => 0.9 + 0.1 * Math.sin((time / BREATH + e.id * 0.37) * Math.PI * 2);

// On the ground, before anybody is drawn. A hero who has just come and whose pictures are still being unpacked has no light yet: never a glow without its man.
export function groundLight(R, ctx, list, time) {
  for (const e of list) if (shines(e) && R.sprites.there(faceOf(e))) {
    const light = lightOf(e), r = (24 + e.def.radius * 26) * (0.97 + 0.03 * breath(e, time));
    ctx.globalAlpha = LIGHTS[light].deep * breath(e, time);
    ctx.drawImage(poolOf(light), e.sx - r, e.sy - r / 2, r * 2, r);
  }
  ctx.globalAlpha = 1;
}

// Right before the figure itself. f: the picture it is about to be drawn with
export function rimLight(R, ctx, e, f, time, faint = 1) {
  if (!f || !f.pixel || !f.img.getContext) return;
  const c = rimOf(f.img, lightOf(e));
  ctx.globalAlpha = breath(e, time) * faint;
  R.blit(ctx, { img: c, pixel: f.pixel, sx: 0, sy: 0, sw: c.width, sh: c.height, ax: f.ax + RIM, ay: f.ay + RIM }, e.sx, e.sy);
  ctx.globalAlpha = 1;
}

// People who stand right in front of a hero hide him: then his line is drawn once more, faintly, over them. What stands further in front, a tree or a house, covers it as before.
const FRONT = 32, FAINT = 0.5; // map pixels
export const hidden = (list, e) => list.some((o) => o.kind === 'unit' && o !== e && !o.dead && o.z > e.z && o.z < e.z + FRONT && Math.abs(o.sx - e.sx) < 24);
export function shineThrough(R, ctx, wait, z, time) {
  while (wait.length && wait[0].e.z + FRONT <= z) { const { e, f } = wait.shift(); rimLight(R, ctx, e, f, time, FAINT); }
}
