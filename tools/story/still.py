#!/usr/bin/env python3
"""Puts a finished drawing of the story page into the game.

    python3 tools/story/still.py <folder>/haldighati_1_hand_saffron.png haldighati_1 [assets/story]

Needs beside it <folder>/haldighati_1_hand_order.png (when each stroke was laid; tools/blender/brush.py save).
Writes <name>.webp (1640 x 1440, ink on white), <name>_o.webp (820 x 720, black: first, white: last) and adds the name to "_pictures" in index.json."""
import json, os, re, sys
import numpy as np
from PIL import Image
src, name = sys.argv[1:3]; out = sys.argv[3] if len(sys.argv) > 3 else 'assets/story'; order = re.sub(r'(_saffron)?\.png$', '_order.png', src)
im = Image.open(src).convert('RGB'); im.save(os.path.join(out, name + '.webp'), quality=84, method=6)
o = np.asarray(Image.open(order).convert('L').resize((820, 720), Image.BOX)).astype(float); ink = np.asarray(im.convert('L').resize((820, 720), Image.BOX)) < 250; v = np.sort(o[ink]); t = np.where(ink, np.searchsorted(v, o) / max(1, len(v)) * 245, 255)      # evenly spread: as much ink comes in the first half as in the second
Image.fromarray(t.astype(np.uint8)).save(os.path.join(out, name + '_o.webp'), lossless=True, method=6)
p = os.path.join(out, 'index.json'); q = json.load(open(p)) if os.path.exists(p) else {}; q.pop('_scenes', None); q['_pictures'] = sorted(set(q.get('_pictures', [])) | {name}); open(p, 'w').write(json.dumps(q) + '\n'); print(name, [os.path.getsize(os.path.join(out, name + e)) // 1024 for e in ('.webp', '_o.webp')], 'KB')
