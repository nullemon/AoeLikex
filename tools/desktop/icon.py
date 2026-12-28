#!/usr/bin/env python3
"""The icon of the program, made from one picture:   python3 tools/desktop/icon.py [picture]
Without a name it takes assets/start/icon180.png, the sign the game has today. When the sign changes, run it once more with the new picture (square, 256 points or more is best) and build again."""
import os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../assets/start/icon180.png')).convert('RGBA')
if im.width != im.height: sys.exit('The picture must be square.')
if im.width < 256: print(f'Note: the picture has only {im.width} points, the largest size of the icon needs 256. It is enlarged and will look a little soft.')
sizes = [im.resize((n, n), Image.LANCZOS) for n in (16, 20, 24, 32, 40, 48, 64, 128, 256)]
sizes[-1].save(os.path.join(HERE, 'icon.ico'), sizes=[i.size for i in sizes], append_images=sizes[:-1]); sizes[-1].save(os.path.join(HERE, 'icon.png'))
print('written: icon.ico, icon.png')
