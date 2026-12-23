"""How a building falls down. Every loose piece of the model (each straw, beam, brick, pot) drops, tumbles and comes to rest in a
heap; big shells such as walls and the roof core sag and crumble. Works for any building, so nothing is animated by hand."""
from core import *
TIMES = (.16, .34, .52, .70, .86, 1.)        # moments of the fall that are drawn; the last one stays as the ruin


def islands(n, faces):
    """Which connected piece each vertex belongs to."""
    a = np.concatenate([[f[i], f[i - 1]] for f in faces for i in range(len(f))]).reshape(-1, 2) if len(faces) else np.zeros((0, 2), int); lab = np.arange(n)
    while True:
        m = np.minimum(lab[a[:, 0]], lab[a[:, 1]]); new = lab.copy(); np.minimum.at(new, a[:, 0], m); np.minimum.at(new, a[:, 1], m); new = new[new]
        if (new == lab).all(): return np.unique(lab, return_inverse=True)[1]
        lab = new


class Ruin:
    def __init__(self, ground, seed=7):
        r = np.random.default_rng(seed); bpy.context.view_layer.update(); self.parts = []; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o != ground and not o.hide_render and len(o.data.vertices)]
        worlds = {o: np.array(o.matrix_world) for o in obs}; done = set()
        for o in obs:
            if o.data.name in done: o.data = o.data.copy()       # pieces that share a mesh must fall separately
            done.add(o.data.name); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); m = worlds[o]; v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            lab = islands(len(v), [tuple(f.vertices) for f in me.polygons]); k = lab.max() + 1; cnt = np.bincount(lab, minlength=k)[:, None]
            c = np.stack([np.bincount(lab, v[:, i], k) for i in range(3)], 1) / cnt; lo, hi = np.full((k, 3), 9e9), np.full((k, 3), -9e9); np.minimum.at(lo, lab, v); np.maximum.at(hi, lab, v)
            self.parts.append((o, v, lab, c, lo, hi, r.random((k, 8)), r.random((len(v), 3)) - .5))
        for o in obs: o.parent = None; o.matrix_world = Matrix()
        self.top = max(p[5][:, 2].max() for p in self.parts)

    def pose(self, t):
        for o, v, lab, c, lo, hi, q, jit in self.parts:
            ext = hi - lo; wide = np.maximum(ext[:, 0], ext[:, 1]); tall = ext[:, 2]; still = hi[:, 2] < .13; big = (wide > .55) & ~((np.minimum(ext[:, 0], ext[:, 1]) < .2) & (tall < .2)) & ~still
            p = np.clip((t - q[:, 0] * .22) / .72, 0, 1) ** 1.9; p[still] = 0
            # small pieces: drop, topple; the roof falls inwards, beams stay propped at odd angles, much of the straw burns away
            size = np.sort(ext, 1); length, thick = size[:, 2], size[:, 1]; beam = (length > .34) & (thick < .5 * length) & (np.minimum(size[:, 0], size[:, 1]) > .022) & ~big; high = c[:, 2] > .42 * self.top
            straw = (thick < .10) & (size[:, 0] < .06) & ~beam & high; gone = straw & (q[:, 6] < np.clip((t - .30) * 1.3, 0, .87))
            rest = .03 + .13 * c[:, 2] * (.3 + q[:, 1]) * np.where(straw, .6, 1) + beam * .10 * q[:, 1]; z = c[:, 2] + (rest - c[:, 2]) * p
            pull = np.where(high, -.10 - .30 * q[:, 2], .04 + .24 * q[:, 2]); out = c[:, :2] * pull[:, None] * p[:, None] + (q[:, 3:5] - .5) * np.where(straw, .5, .30)[:, None] * p[:, None]
            long = tall > 1.2 * wide; ang = np.where(beam, np.sign(q[:, 5] - .5) * (.55 + .8 * q[:, 6]), np.where(long, np.sign(q[:, 5] - .5) * (1.25 + .4 * q[:, 6]), (q[:, 5] - .5) * 1.7)) * p; a = q[:, 7] * 2 * np.pi
            u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)[lab]; d = v - c[lab]; ca, sa = np.cos(ang)[lab][:, None], np.sin(ang)[lab][:, None]
            w = d * ca + np.cross(u, d) * sa + u * (u * d).sum(1, keepdims=True) * (1 - ca) + np.concatenate([c[:, :2] + out, z[:, None]], 1)[lab]
            # big shells: sink to the ground, flatten and crumble
            b = big[lab]
            if b.any():
                pb = p[lab][b][:, None]; x = v[b]; base = lo[lab][b][:, 2:]; low = base < .3; at = np.arctan2(x[:, 1], x[:, 0]); rag = (.5 + .5 * np.sin(at * 5 + 1) * np.sin(at * 11 + x[:, 0] * 7))[:, None] ** 1.4; h = x[:, 2:] - base; y = x.copy(); y[:, 2:] = base * (1 - pb) + .02 * pb + np.minimum(h * (1 - pb * .45), h * (1 - pb) + pb * np.where(low, .10 + .34 * rag, .04 + .05 * rag)); y[:, :2] *= np.where(low, 1, 1 - .22 * pb); w[b] = y + jit[b] * np.where(low, 1, 1.6) * np.array([.05, .05, .10]) * pb * np.minimum(1, h / .2)
            w[gone[lab]] = (0, 0, -.5)
            w[:, 2] = np.where(still[lab] | gone[lab], w[:, 2], np.maximum(w[:, 2], .006 + .03 * np.abs(jit[:, 2]))); o.data.vertices.foreach_set('co', w.astype(np.float32).ravel()); o.data.update()
        bpy.context.view_layer.update()


def char(rgb, s, t, seed=2):
    """Soot and ash spread as it falls. Team cloth keeps its colour, only darker."""
    r = np.random.default_rng(seed); h, w = s.shape; f = lambda n: np.array(Image.fromarray(r.random((h // n + 2, w // n + 2)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    k = np.clip((.6 * f(24) + .4 * f(7)) * 1.8 - .35, 0, 1)[..., None] * min(1, t * 1.15); ash = rgb @ np.array([.3, .59, .11]); ash = ash[..., None] * np.array([.50, .45, .42]); m = team_of(rgb)[..., None]
    return np.where(m, rgb * (1 - .45 * k), rgb * (1 - k) + ash * k) * (1 - .22 * t)


def falling(ground, w, h):
    """All stages as (rgb, solid, shadow)."""
    r = Ruin(ground); out = []
    for t in (TIMES if not os.environ.get('LAST') else TIMES[-1:]):
        r.pose(t); rgb, cov, sh = render_layers(ground, w, h); rgb, s = crisp(rgb, cov); out.append((np.clip(char(rgb, s, t), 0, 255), s, sh))
    return out
