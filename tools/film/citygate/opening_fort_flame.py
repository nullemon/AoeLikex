"""Burning fire as a volume, taken over from opening_fort.py (which is a program of its own and cannot be imported here)."""
import math, numpy as np
from opening_film import *


def gust(t, k=0): return .75 + .38 * math.sin(1.9 * t + k) + .27 * math.sin(4.3 * t + 2.1 * k + 1) + .16 * math.sin(9.1 * t + 3.3 * k)
class Flame:
    """Burning oil in the wind: hot gas leaves the head of the torch, rises, is torn away by the gusts and cools. Every picture follows from the time alone."""
    RATE, LIFE = 1500., .46
    def __init__(s, place, seed, k=1.):
        import bpy
        s.place, s.seed, s.k, s.ob = place, seed, k, None; g = np.random.RandomState(600 + seed); s.G = g.normal(size=(4096, 3)); s.K = g.normal(size=(10, 3)); s.K *= (2 * math.pi / np.repeat((.42, .21, .10), (3, 4, 3)) / np.linalg.norm(s.K, axis=1))[:, None]; s.A = np.cross(s.K, g.normal(size=(10, 3))); s.A *= (np.repeat((.5, .42, .30), (3, 4, 3)) / np.linalg.norm(s.A, axis=1))[:, None]; s.ph = g.uniform(0, 6.28, 10)
        l = bpy.data.lights.new('fire', 'POINT'); l.energy = 100; l.color = (1., .50, .19); l.shadow_soft_size = .07 * k; s.l = bpy.data.objects.new('fire', l); bpy.context.scene.collection.objects.link(s.l)
        if 'flame' not in bpy.data.materials:
            n = Mat('flame'); a = n.node('Attribute', attribute_name='density', out=2); e = n.node('Emission', n.mix(n.map(a, .45, 1.5), n.mix(n.map(a, .03, .45), (.95, .085, .002), (1., .20, .008)), (1., .42, .045)), n.f('MULTIPLY', n.f('POWER', n.map(a, 0, 1.6), 1.25), float(__import__('os').environ.get('BLAZE', 34.)))); ab = n.node('VolumeAbsorption', (.10, .04, .02), n.f('MULTIPLY', n.map(a, 0, .7), 4.5)); ad = n.N.new('ShaderNodeAddShader'); n.L.new(e, ad.inputs[0]); n.L.new(ab, ad.inputs[1]); e = ad.outputs[0]; n.L.new(e, n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]
        s.m = bpy.data.materials['flame']
    def to(s, t, path, power=1.):
        import bpy
        from scipy.ndimage import gaussian_filter
        bpy.utils.expose_bundled_modules(); import openvdb as vdb
        i = math.floor(t * s.RATE) - np.arange(int(s.LIFE * s.RATE)); age = t - i / s.RATE; G = s.G[i & 4095]; q = np.linspace(0, 1, 9); B = np.array([s.place(t - s.LIFE * a) for a in q]); b = np.stack([np.interp(age / s.LIFE, q, B[:, c]) for c in range(3)], 1); b = B[0] + (b - B[0]) * .30; w = np.interp(t - age, *(lambda q: (q, [gust(x, s.seed) for x in q]))(np.linspace(t - s.LIFE - .01, t + .01, 60)))
        blow = np.stack([-1.5 * w, -1.9 * w, 0 * w], 1) * (age - .11 * (1 - np.exp(-age / .11)))[:, None]; p = b + G * [.035, .035, .03] * s.k + blow + np.stack([0 * age, 0 * age, 1.15 * age * s.k - .5 * age ** 2], 1); c = np.sin((p - B[0]) @ s.K.T / s.k + s.ph - 7. * age[:, None] + 5. * t) @ s.A; p = p + c * (age * 1.05)[:, None]; heat = (1 - age / s.LIFE) ** 1.5 * np.minimum(age / .02, 1) * (.75 + .25 * w)
        cell = .013 * s.k; lo = p.min(0) - .15 * s.k; m = np.minimum(np.ceil((p.max(0) + .15 * s.k - lo) / cell).astype(int), 160); D = np.zeros(m, np.float32)
        for a, z in ((0, .06), (.06, .16), (.16, .30), (.30, 9)): k = (age >= a) & (age < z); j = np.clip(((p[k] - lo) / cell).astype(int), 0, m - 1); H_ = np.zeros(m, np.float32); np.add.at(H_, tuple(j.T), heat[k]); D += gaussian_filter(H_, (.018 + .040 * age[k].mean() / s.LIFE) * s.k * .62 / cell)
        D *= (1.35 + .25 * w[:180].mean()) / np.quantile(D[D > .02 * D.max()], .97); D[D < .012] = 0; v = vdb.FloatGrid(); v.copyFromArray(D); v.name = 'density'; v.gridClass = vdb.GridClass.FOG_VOLUME; v.transform = vdb.createLinearTransform(cell); v.transform.postTranslate(tuple(float(x) for x in lo + cell / 2)); vdb.write(path, grids=[v])
        if s.ob: q = s.ob.data; bpy.data.objects.remove(s.ob); bpy.data.volumes.remove(q)
        q = bpy.data.volumes.new('flame'); q.filepath = path; q.materials.append(s.m); s.ob = bpy.data.objects.new('flame', q); bpy.context.scene.collection.objects.link(s.ob); s.ob.visible_diffuse = s.ob.visible_shadow = s.ob.visible_volume_scatter = False
        s.l.location = (p * heat[:, None]).sum(0) / heat.sum(); s.l.data.energy = 210 * s.k ** 2 * power * (.62 + .30 * w[:180].mean() + .10 * math.sin(31 * t + s.seed) + .06 * math.sin(53 * t + 2 * s.seed))


