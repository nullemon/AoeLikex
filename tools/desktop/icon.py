#!/usr/bin/env python3
"""The icon of the program: the golden elephant, drawn apart for small and large sizes (tools/film/openings/emblem/icon.py).   python3 tools/desktop/icon.py"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); FROM = os.path.join(HERE, '../film/openings/emblem/icons/icon_%d.png')
def size(n): # the drawing made for this size, or the next larger one
    k = next(k for k in (16, 32, 64, 128, 256) if k >= n); im = Image.open(FROM % k).convert('RGBA'); return im if k == n else im.resize((n, n), Image.LANCZOS)
sizes = [size(n) for n in (16, 20, 24, 32, 40, 48, 64, 128, 256)]
sizes[-1].save(os.path.join(HERE, 'icon.ico'), sizes=[i.size for i in sizes], append_images=sizes[:-1]); sizes[-1].save(os.path.join(HERE, 'icon.png'))
print('written: icon.ico, icon.png')
