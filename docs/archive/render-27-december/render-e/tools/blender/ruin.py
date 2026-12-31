"""How a building falls down. Every loose piece of the model (each straw, beam, brick, pot) drops, tumbles and comes to rest in a
heap; big shells such as walls and the roof core sag and crumble. Works for any building, so nothing is animated by hand."""
from core import *
_k = os.environ.get('HALL', 'old'); HD, HE = (0, 0) if _k == 'old' else (.50, .50) if _k == '5' else (.26, 0)      # the Royal Hall is wider since 26 December (bld_hall.hallsize): how much wider the house, how much the plot on each side
# What outlives the fire and tells you what stood here: boxes (x0, x1, y0, y1, top); every piece that fits inside one stays where it is.
KEEP = {
    'town': [(-1.3 - HD, 1.3 + HD, -2, -.95, 1.35), (-2 - HE, 2 + HE, -2 - HE, 2 + HE, .60)],                                        # stone elephants, steps, brick plinth
    'barracks': [(-1.45, -.30, -1.3, -.75, 1.4), (-.6, .55, -1.5, -1.1, .75), (.5, 1.2, -1.3, -.7, 1.5)],     # spear rack, shields, straw man
    'range': [(-.62, 1.5, .55, 1.15, 1.15), (.4, 1.45, -1.1, -.2, 1.3), (.1, 1.4, -1.0, .3, .7)],              # targets, bow rack, quivers
    'tower': [(-1, 1, -1, 1, .47)],                                                                    # brick footing
    'storehouse': [(-1, 1, -1, 1, .50), (-1, 1, -1.1, -.62, .75)],                                      # stilts with their stone rat guards, sacks, baskets
    'stable': [(-.9, .6, -1.0, -.25, .5), (.1, 1.5, -1.5, 1.1, .56), (-1.5, 1.2, -.1, .22, .62)],              # trough, rails, half doors
    'elephantpen': [(-.1, 2, -2, 2, .80), (.5, 1.5, -1.3, -.5, .7), (-1.7, 0, -2, -1.6, 2.3)],                # great rails, trough, gate posts
    'house': [(.75, 1.2, -.3, .9, .7), (.2, .8, -1.4, -.95, .6), (-.9, -.4, -1.3, -.95, .5)],                   # cot, pots, basket
    'house2': [(.3, 1.1, .25, 1.05, .95), (.2, 1.1, -1.05, .3, .52), (-.8, -.1, -1.3, -.85, .3)],              # clay grain bin, woven fence, pots
    'house3': [(.25, .95, -.75, -.2, .75), (-1.1, 1.1, -1.3, -.15, .42)],                                      # water jar, yard wall, millstone
    # walls and gates: the bank and the feet of the towers; the way through is left clear
    'wall': [(-.6, .6, -.6, .6, .40)],
    'wall_a3': [(-.6, .6, -.6, .6, .52)],
    'gate_x': [(-2.1, -.8, -.6, .6, .55), (.8, 2.1, -.6, .6, .55), (-1.12, -.84, -.45, -.2, 3.46), (.84, 1.12, .2, .45, 3.46)],
    'gate_x_a2': [(-2.1, -.95, -.6, .6, .72), (.95, 2.1, -.6, .6, .72), (-1.02, -.82, -.4, .4, 1.02), (.82, 1.02, -.4, .4, 1.02)],
    'gate_x_a3': [(-2.1, -.8, -.6, .6, .80), (.8, 2.1, -.6, .6, .80), (-1.05, -.8, -.5, .5, 1.36)],
    # Age 2: stone and brick stay up to knee height; pillars, posts and stairs still tell what it was
    'wall_a2': [(-.5, .5, -.5, .5, .42)],
    'town_a2': [(-2 - HE, 2 + HE, -2 - HE, 2 + HE, .60), (-1.5 - HD, 1.5 + HD, -1.95, -.98, 1.3), (-1.9 - HD, 1.9 + HD, -1.0, -.7, 1.75), (1.45 + HD, 1.75 + HD, -1, 1.8, 1.75), (-1.95 - HE, -1.6 - HE, -1.9 - HE, -1.55 - HE, 2.0)],
    'house_a2': [(-1, 1, -1, 1, .50), (-.62, -.02, -.60, -.30, 1.15), (.4, 1, -1, -.5, .7)],
    'house2_a2': [(-1, 1, -1, 1, .52), (-.02, .56, -.70, -.36, 1.05)],
    'house3_a2': [(-1, 1, -1, 1, .50), (-.8, .8, -.45, -.2, 1.15), (-.8, .8, -.75, -.25, .62)],
    'storehouse_a2': [(-1, 1, -1, 1, .52), (-.12, .95, -.85, -.15, .60)],
    'tower_a2': [(-1, 1, -1, 1, .95)],
    'barracks_a2': [(-1.5, 1.5, -1.5, 1.5, .66), (-1.45, -.3, -.9, -.4, 1.4), (-.5, .45, -.05, .2, 1.2)],
    'range_a2': [(-1.5, 1.5, -1.5, 1.5, .52), (.2, 1.5, -.1, 1.5, 1.2), (-1.4, .3, .1, .4, 1.2), (-1.3, -.1, -.95, -.4, 1.1)],
    'stable_a2': [(-1.5, 1.5, -1.5, 1.5, .60), (-1.45, 1.3, .05, .28, 1.3), (.1, .9, -.6, -.1, .9)],
    'elephantpen_a2': [(-2, 2, -2, 2, .95), (-2.1, 0, -2.1, -1.6, 2.6), (-1.25, 1.7, .2, .5, 1.95), (1.4, 1.7, 1.4, 1.8, 1.95)],
    # Age 3: stone does not burn; the plinth, the lower courses of the walls and broken pillars of uneven height stay
    'town_a3': [(-2 - HE, 2 + HE, -2 - HE, 2 + HE, .92), (-2 - HE, 2 + HE, -2 - HE, -1.0, 1.05), (-1.75 - HD, -.95, -.95, -.6, 1.85), (.4, .7, -.95, -.6, 1.5), (1.4 + HD, 1.75 + HD, -.95, -.6, 1.95), (1.4 + HD, 1.75 + HD, .5, .9, 1.5), (-1.95 - HE, -1.6 - HE, -1.95 - HE, -1.55 - HE, 2.1), (-.45, .45, -.35, .05, 1.75)],
    'house_a3': [(-1, 1, -1, 1, .47), (.0, .62, -.1, .2, 1.3), (.7, 1, -.35, 0, .95), (-1, -.2, -1, -.7, .75)],
    'house2_a3': [(-1, 1, -1, 1, .55), (-.34, .34, -.72, -.4, 1.3), (-.9, -.2, -.86, -.6, 1.15), (.6, .95, -.86, -.6, .95)],
    'house3_a3': [(-1, 1, -1, 1, .56), (-.62, .05, -.68, -.35, 1.2), (.6, .95, -.6, -.3, .85)],
    'storehouse_a3': [(-1, 1, -1, 1, .55), (-.4, .35, -.3, .05, 1.15), (.3, .95, -.95, -.3, .62)],
    'tower_a3': [(-1, 1, -1, 1, .82), (-.35, .35, -.9, -.5, 1.12), (-1, .1, -.1, 1, 1.2)],
    'barracks_a3': [(-1.5, 1.5, -1.5, 1.5, .50), (-1.5, 1.5, -1.5, -1.2, .7), (-1.4, -.3, -.95, -.4, 1.4), (-1.35, -.6, -.1, .2, 1.2), (.2, .5, -.1, .2, 1.0), (1.1, 1.4, -.1, .2, 1.2)],
    'range_a3': [(-1.5, 1.5, -1.5, 1.5, .62), (.2, 1.28, -.1, 1.27, 1.25), (.2, .75, 1.2, 1.5, 1.0), (-1.4, .3, .2, .5, 1.15), (-1.3, -.1, -.95, -.3, 1.1)],
    'stable_a3': [(-1.5, 1.5, -1.5, 1.5, .62), (-1.4, .1, .1, .42, 1.3), (1.1, 1.4, .1, .42, 1.3), (-1.3, 1.2, .1, 1.3, .85)],
    'elephantpen_a3': [(-2, 2, -2, 2, .98), (-2.1, 0, -2.1, -1.6, 2.6), (-1.35, 1.8, .15, .6, 1.95), (1.3, 1.8, 1.4, 1.9, 1.6)],
    # Age 4, homes, hall and store: plinths, stumps of the walls, the feet of the arches, water and trees
    'town_a4': [(-2 - HE, 2 + HE, -2 - HE, 2 + HE, .98), (-2 - HE, 2 + HE, -2 - HE, -1.05, 1.0), (-1.8 - HD, -1.0, -.95, -.6, 1.85), (.9, 1.25, -.95, -.6, 1.5), (1.5 + HD, 1.8 + HD, -.95, -.6, 1.95), (1.5 + HD, 1.8 + HD, .3, .8, 1.6), (-.6, -.28, -1.05, -.6, 1.9), (.28, .6, -1.05, -.6, 1.5), (-1.95 - HE, -1.6 - HE, -1.95 - HE, -1.6 - HE, 2.2)],
    'house_a4': [(-1, 1, -1, 1, .50), (-.05, .72, -.12, .2, 1.05), (-1, -.2, -1, -.75, .85), (.7, 1, -.45, -.1, .8), (.6, 1, .5, 1, .95)],
    'house2_a4': [(-1, 1, -1, 1, .56), (-.42, .42, -.8, -.4, 1.2), (.6, .95, -.6, -.1, 1.0)],
    'house3_a4': [(-1, 1, -1, 1, .46), (-.95, -.55, -.45, -.1, 1.0), (.45, .95, -.45, .1, .85), (-.9, .5, -.55, -.15, .52), (.4, .9, .1, .9, .75)],
    'storehouse_a4': [(-1, 1, -1, 1, .60), (-.42, .38, -.35, .05, 1.0), (.3, .95, -.95, -.3, .62), (-.95, -.6, -.3, .05, .95)],
    # Age 4, war: lower courses of red stone, stumps of the arches, gate posts, targets and racks
    'wall_a4': [(-.6, .6, -.6, .6, .54)],
    'gate_x_a4': [(-2.1, -.8, -.6, .6, .97), (.8, 2.1, -.6, .6, .66), (-1.12, -.8, -.5, .5, 1.40), (.8, 1.12, -.5, .5, 1.0)],
    'gate_x_a5': [(-2.1, -.8, -.7, .6, .97), (.8, 2.1, -.7, .6, .66), (-1.12, -.8, -.5, .5, 1.30), (.8, 1.12, -.5, .5, .9)],
    'tower_a4': [(-1, 1, -1, 1, .90), (-1, .1, -.1, 1, 1.40), (-.4, .4, -.95, -.5, 1.10)],
    'barracks_a4': [(-1.5, 1.5, -1.5, 1.5, .64), (-1.45, -.35, -.95, -.3, 1.4), (-1.35, -.8, .05, .36, 1.0), (1.0, 1.4, .05, .36, .75), (-.55, -.3, -.2, .4, 1.5), (.3, .55, -.2, .4, 1.1), (-1.3, -.2, .6, 1.4, .95)],
    'range_a4': [(-1.5, 1.5, -1.5, 1.5, .62), (.1, 1.45, -.4, 1.27, 1.32), (.2, .8, 1.2, 1.5, 1.0), (1.2, 1.5, .5, 1.5, .9), (-1.4, -.4, .3, .5, .90), (-1.3, -.1, -1.3, -.25, 1.25)],
    'stable_a4': [(-1.5, 1.5, -1.5, 1.5, .62), (-1.5, -.5, .1, .42, .97), (1.0, 1.4, .1, .42, .8), (-1.5, 1.5, .3, 1.5, .93), (1.15, 1.45, .6, 1.5, 1.2)],
    # the watchtower (lookout.py): the foot of each stays, with one stump of a pole or a broken corner of the shaft
    'lookout': [(-.6, .6, -.6, .6, .12), (.2, .5, -.5, -.2, .62), (-.5, -.2, .2, .5, .95)], 'lookout_a2': [(-.5, .5, -.5, .5, .84), (-.4, -.15, .15, .4, 1.5)],
    'lookout_a3': [(-.5, .5, -.5, .5, .62), (-.45, .05, -.05, .45, 1.15)], 'lookout_a4': [(-.5, .5, -.5, .5, .70), (-.45, .05, -.05, .45, 1.25)],
    'elephantpen_a4': [(-2, 2, -2, 2, .98), (-2.1, 0, -2.1, -1.5, 2.2), (-2, -.5, .4, 1.9, 1.45), (1.6, 2, 1.2, 1.9, 1.5), (.45, .8, .4, .8, 1.3)],
}
for _n in ('siegeyard', 'siegeyard_a2', 'siegeyard_a3', 'siegeyard_a4'):      # the sledge of the engine, the stone balls, the gun
    KEEP[_n] = [(-1.95, -.85, -.55, .55, .7), (.55, 1.55, -.35, .55, .5), (.2, 1.9, -1.65, -.65, .6), (-1.3, .9, -1.35, .55, .22)]
for _n in ('gate_x', 'gate_x_a2', 'gate_x_a3', 'gate_x_a4', 'gate_x_a5'): KEEP[_n.replace('_x', '_y')] = [(-y1, -y0, -x1, -x0, z) for x0, x1, y0, y1, z in KEEP[_n]]      # mirrored
KEEP.update({     # the market: benches and counters, the pots, stumps of posts and pillars
    'market': [(-1.3, 1.1, .5, 1.35, .42), (-.05, .85, -1.35, -.85, .38), (-1.4, -.65, -1.35, -.85, .50), (-1.25, -1.0, .45, .6, 1.0)],
    'market_a2': [(-1.5, 1.5, -1.5, 1.5, .48), (.6, 1.5, 1.1, 1.45, .95), (-1.45, -.75, -.8, -.6, .85), (-1.45, -.6, .55, 1.45, 1.10), (.6, 1.45, -1.4, -.5, .5)],
    'market_a3': [(-1.5, 1.5, -1.5, 1.5, .56), (-1.45, -.9, -1.2, .4, .70), (.55, .8, .5, .7, 1.1), (1.1, 1.45, .5, 1.45, .92), (-.75, -.5, .5, .7, 1.0), (-1.45, 0, 1.1, 1.45, 1.35), (-.4, .4, -.85, -.3, .42)],
    'market_a4': [(-1.5, 1.5, -1.5, 1.5, .52), (-.42, .42, .4, 1.4, 1.25), (1.1, 1.45, .5, 1.45, .95), (-1.45, -.8, -1.2, -.6, .80), (-1.45, -.4, 1.05, 1.45, 1.05)],
})
KEEP.update({     # the seat of learning (vidya.py): the floor and the seats, stumps of posts and pillars, the trunk of the old tree, the dial stone. Nobody is in it.
    'vidya': [(-.4, 1.5, .4, 1.45, .42), (-1.45, -.2, .1, 1.3, .22), (-1.0, -.55, .45, .9, 1.25), (-1.45, -.5, -1.45, -1.0, .2)],
    'vidya_a2': [(-1.5, 1.5, -1.5, 1.5, .48), (.6, 1.5, 1.1, 1.45, .95), (-1.45, -.75, -.8, -.6, .85), (-1.45, -.6, .55, 1.45, 1.10)],
    'vidya_a3': [(-1.5, 1.5, -1.5, 1.5, .56), (-1.45, -.9, -1.2, .4, .70), (.55, .8, .5, .7, 1.1), (1.1, 1.45, .5, 1.45, .92), (-.75, -.5, .5, .7, 1.0), (-1.45, 0, 1.1, 1.45, 1.35)],
    'vidya_a4': [(-1.5, 1.5, -1.5, 1.5, .52), (-.42, .42, .4, 1.4, 1.25), (1.1, 1.45, .5, 1.45, .95), (-1.45, -.8, -1.2, -.6, .80), (-1.45, -.4, 1.05, 1.45, 1.05)],
})
KEEP.update({     # the mill (mill.py): the quern of stone, stumps of posts, pillars and walls, the foot of the round granary. Nobody is in it.
    'mill': [(-.35, .60, -.90, .06, .42), (-1, 1, -1, 1, .10), (-.95, -.30, -.25, .85, .36), (.75, 1, .0, .3, .70), (-.3, 0, .7, 1, .55), (.0, .95, .75, 1, .40)],
    'mill_a2': [(-.35, .65, -.88, .10, .44), (-1, 1, -1, 1, .14), (-1, -.25, .0, .80, .62), (.70, 1, .4, 1, .80), (-.25, .95, .70, 1, .55), (-.3, 0, .0, .25, .60)],
    'mill_a3': [(-.35, .70, -.92, .12, .46), (-1, 1, -1, 1, .24), (-1, .02, -.1, .95, .52), (-1, -.5, .3, .95, .80), (.70, 1, .4, 1, .92), (.0, .95, .72, 1, .62), (.8, 1, .1, .35, .70)],
    'mill_a4': [(-.35, .70, -.92, .12, .46), (-1, 1, -1, 1, .24), (-1, -.05, -.1, .95, .58), (-1, -.5, .3, .95, .88), (.70, 1, .4, 1, .95), (-.05, .95, .72, 1, .62), (.8, 1, .1, .35, .70)],
})
FLOOR = {'town_a3': (-1.25, 1.25, -.55, 1.45, .60), 'town_a4': (-1.3, 1.3, -.6, 1.5, .64)}       # a high plinth that stays: what stood on it comes to rest there (x0, x1, y0, y1, height)
# the compound of the Royal Hall (hallcourt.py): the hall one tile further back, and of the wings and the gateway the plinths, the feet of the pillars and the stands stay
for _n, _m in (('town', 'sabha'), ('town_a2', 'sabha_a2'), ('town_a3', 'sabha_a3'), ('town_a4', 'sabha_a4')):
    KEEP[_m] = [(x0, x1, y0 + 1, y1 + 1, z) for x0, x1, y0, y1, z in KEEP[_n]] + [(-3.05, -1.95, -3.05, 1.0, .56), (1.95, 3.05, -3.05, 1.0, .56), (-2.0, 2.0, -3.0, -.95, .12), (-2.0, -.95, -3.0, -2.0, .50), (.95, 2.0, -3.0, -2.0, .80), (-3.0, -2.6, -3.0, -2.6, 1.15)]
    if _n in FLOOR: x0, x1, y0, y1, z = FLOOR[_n]; FLOOR[_m] = (x0, x1, y0 + 1, y1 + 1, z)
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
        r = np.random.default_rng(seed); bpy.context.view_layer.update(); self.parts = []; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o != ground and not o.hide_render and len(o.data.vertices) and not o.get('lives')]      # lives: a living tree beside the house (vidya.py) stays as it is
        worlds = {o: np.array(o.matrix_world) for o in obs}; done = set()
        for o in obs:
            if o.data.name in done: o.data = o.data.copy()       # pieces that share a mesh must fall separately
            done.add(o.data.name); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); m = worlds[o]; v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            lab = islands(len(v), [tuple(f.vertices) for f in me.polygons]); k = lab.max() + 1; cnt = np.bincount(lab, minlength=k)[:, None]
            c = np.stack([np.bincount(lab, v[:, i], k) for i in range(3)], 1) / cnt; lo, hi = np.full((k, 3), 9e9), np.full((k, 3), -9e9); np.minimum.at(lo, lab, v); np.maximum.at(hi, lab, v)
            self.parts.append((o, v, lab, cnt, c, lo, hi, r.random((k, 8)), r.random((len(v), 3)) - .5))
        for o in obs: o.parent = None; o.matrix_world = Matrix()
        self.top = max(p[6][:, 2].max() for p in self.parts)

    def pose(self, t):
        for o, v, lab, cnt, c, lo, hi, q, jit in self.parts:
            ext = hi - lo; wide = np.maximum(ext[:, 0], ext[:, 1]); tall = ext[:, 2]; still = hi[:, 2] < .13; big = (wide > .55) & ~((np.minimum(ext[:, 0], ext[:, 1]) < .2) & (tall < .2)) & ~still
            p = np.clip((t - q[:, 0] * .22) / .72, 0, 1) ** 1.9; p[still] = 0
            keep = np.zeros(len(c), bool)
            for x0, x1, y0, y1, zz in KEEP.get(WHAT, ()): keep |= (lo[:, 0] > x0) & (hi[:, 0] < x1) & (lo[:, 1] > y0) & (hi[:, 1] < y1) & (hi[:, 2] < zz)
            p[keep] = 0; big &= ~keep
            post = (lo[:, 2] < .3) & (tall > .7) & (tall > 3.5 * wide) & ~keep & (q[:, 6] < .62); stub = .26 + .5 * q[:, 7]         # posts that snap but stay upright
            # small pieces: drop, topple; the roof falls inwards, beams stay propped at odd angles, much of the straw burns away
            size = np.sort(ext, 1); length, thick = size[:, 2], size[:, 1]; beam = (length > .34) & (thick < .5 * length) & (np.minimum(size[:, 0], size[:, 1]) > .022) & ~big & (cnt[:, 0] > 7); high = c[:, 2] > .42 * self.top
            straw = (cnt[:, 0] < 8) & (length < .9) & ~big & (hi[:, 2] > .5); gone = straw & ~keep & (q[:, 6] < np.clip((t - .30) * 1.4, 0, .955))
            fl = np.zeros(len(c))
            if WHAT in FLOOR: x0, x1, y0, y1, zz = FLOOR[WHAT]; fl[(c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1) & (lo[:, 2] > zz - .05)] = zz
            rest = fl + .03 + .13 * c[:, 2] * (.3 + q[:, 1]) * np.where(straw, .6, 1) + beam * .10 * q[:, 1]; z = c[:, 2] + (rest - c[:, 2]) * p
            pull = np.where(high, -.10 - .30 * q[:, 2], .04 + .24 * q[:, 2]); out = c[:, :2] * pull[:, None] * p[:, None] + (q[:, 3:5] - .5) * np.where(straw, .5, .30)[:, None] * p[:, None]
            long = tall > 1.2 * wide; ang = np.where(beam, np.sign(q[:, 5] - .5) * (.55 + .8 * q[:, 6]), np.where(long, np.sign(q[:, 5] - .5) * (1.25 + .4 * q[:, 6]), (q[:, 5] - .5) * 1.7)) * p; a = q[:, 7] * 2 * np.pi
            u = np.stack([np.cos(a), np.sin(a), 0 * a], 1)[lab]; d = v - c[lab]; ca, sa = np.cos(ang)[lab][:, None], np.sin(ang)[lab][:, None]
            w = d * ca + np.cross(u, d) * sa + u * (u * d).sum(1, keepdims=True) * (1 - ca) + np.concatenate([c[:, :2] + out, z[:, None]], 1)[lab]
            if post.any():
                n = post[lab]; pp = p[lab][n]; x = v[n].copy(); base = lo[lab][n][:, 2]; h = x[:, 2] - base; f = 1 - pp * (1 - stub[lab][n]); x[:, 2] = base + h * f + pp * (h > .6 * tall[lab][n]) * jit[n][:, 2] * .22; x[:, :2] += ((q[:, 3:5] - .5) * .5)[lab][n] * (h * f * pp)[:, None]; w[n] = x
            # big shells: sink to the ground, flatten and crumble
            b = big[lab]
            if b.any():
                pb = p[lab][b][:, None]; x = v[b]; base = lo[lab][b][:, 2:]; low = base < .3; X_, Y_ = x[:, 0], x[:, 1]; rag = np.clip(.5 + .42 * np.sin(X_ * 3.3 + Y_ * 2.1 + 1) * np.cos(Y_ * 3.9 - X_ * 1.3) + .13 * np.sin(X_ * 11 + Y_ * 9), 0, 1)[:, None]; h = x[:, 2:] - base; y = x.copy(); y[:, 2:] = base * (1 - pb) + (.02 + fl[lab][b][:, None]) * pb + np.minimum(h * (1 - pb * .45), h * (1 - pb) + pb * np.where(low, .10 if len(v) < 400 else .34 + .74 * rag, .04 + .05 * rag)); y[:, :2] *= np.where(low, 1, 1 - .22 * pb); w[b] = y + jit[b] * np.where(low, 1 if len(v) < 400 else .04, 1.6) * np.array([.05, .05, .10]) * pb * np.minimum(1, h / .2)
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
