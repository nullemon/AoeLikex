#!/usr/bin/env python3
"""The parchment behind the lamp that burns while a match is laid out (index.html, #screen-wait): the bare middle of the story page, with its grain.   python3 tools/pack_wait.py [<out>]   The lamp itself: tools/blender/wait_lamp.py"""
import sys, os
import numpy as np, scipy.ndimage as nd
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = Image.open(R + '/assets/story/page.webp').convert('RGB'); w, h = p.size
q = p.crop((int(w * .243), int(h * .097), int(w * .776), int(h * .692))); q = q.resize((1600, int(1600 * q.height / q.width)), 3); a = np.asarray(q).astype(float); g = np.random.default_rng(4)
def grain(s): z = nd.gaussian_filter(g.standard_normal(a.shape[:2]), s); return z / z.std()
f = grain((.6, 3.5)) * 1.6 + grain((3.5, .7)) * 1.3 + grain(1.) * 1.6 + grain(9) * 1.8 + grain(40) * 2.2
Image.fromarray(np.clip(a + f[..., None] * np.array((1., 1.02, 1.1)), 0, 255).astype('uint8')).save(sys.argv[1] if len(sys.argv) > 1 else R + '/assets/ui/parchment.webp', quality=70, method=6)
