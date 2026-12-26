"""The old map of ancient India on the sheet behind the lamp, seen while a match is laid out (index.html, #screen-wait): ink on scorched paper that lies on a dark table.

    python3 tools/blender/oldmap.py <folder> ink              only the drawing, quickly: <folder>/ink.png, ink_names.png
    python3 tools/blender/oldmap.py <folder> plain|names      the sheet modelled and lit in Blender: <folder>/oldmap_plain.webp, oldmap_names.webp      W=2560 SAMPLES=24 (one of them is assets/ui/oldmap.webp)

Coast, rivers and ranges are written down here by hand as longitude and latitude. No borders. Only nature and some places of our battles (tools/geo/places, docs/places).
All drawing is in points of a 1920 x 1080 screen; K points of the drawing go to one of those. The lamp stands in the middle of the page, so the map is laid round it.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math, random
import numpy as np
from PIL import Image, ImageDraw
import scipy.ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.environ.get('BLENDER_TOOLS', '')) if p]
W, H, K, FINE = 1920, 1080, 2, 2                                       # FINE: drawn so much larger, then reduced: smooth edges
MID, DEG = (81., 21.9), 30.5                                           # what lies under the lamp; points to a degree of latitude
rnd, rng = random.Random(7), np.random.default_rng(7)

# ------------------------------------------------------------------ the land, longitude and latitude
COAST = [(44, 30.6), (47.9, 30.0), (50.2, 30.1), (50.9, 28.7), (52.5, 27.5), (54.0, 26.6), (55.5, 26.9), (56.6, 27.1), (57.3, 25.75), (58.9, 25.55), (60.6, 25.3), (61.8, 25.1), (63.5, 25.25), (64.7, 25.25), (66.4, 25.45), (66.7, 24.85), (67.3, 24.6), (67.5, 23.95), (68.2, 23.7), (68.6, 23.2), (69.4, 22.8), (70.3, 22.95), (70.35, 22.6), (69.2, 22.35),
    (69.0, 22.2), (69.6, 21.6), (70.4, 20.9), (71.0, 20.72), (71.85, 21.05), (72.1, 21.55), (72.2, 22.0), (72.45, 22.3), (72.78, 22.15), (72.68, 21.5), (72.75, 20.8), (72.7, 20.0), (72.85, 19.0), (73.0, 18.1), (73.3, 17.1), (73.6, 16.0), (74.05, 15.1), (74.5, 14.4), (74.75, 13.4),
    (75.0, 12.5), (75.5, 11.7), (75.95, 10.8), (76.25, 9.9), (76.6, 8.9), (77.1, 8.3), (77.55, 8.07), (78.1, 8.4), (78.25, 8.95), (79.0, 9.25), (79.2, 9.27), (78.95, 9.6), (79.25, 10.25), (79.85, 10.3), (79.85, 11.3), (80.0, 12.1), (80.3, 13.1), (80.15, 13.9), (80.05, 14.9),
    (80.3, 15.7), (80.85, 15.75), (81.2, 16.0), (81.7, 16.35), (82.3, 16.6), (82.4, 17.05), (83.3, 17.7), (84.2, 18.35), (85.1, 19.25), (85.9, 19.8), (86.6, 20.1), (86.95, 20.7), (87.0, 21.3), (87.7, 21.65), (88.1, 21.75), (88.6, 21.65), (89.3, 21.7), (90.0, 21.85), (90.5, 22.4),
    (90.95, 22.6), (91.5, 22.75), (91.85, 22.1), (92.2, 21.2), (92.9, 20.2), (93.7, 19.4), (94.1, 18.8), (94.45, 17.7), (94.6, 16.6), (94.3, 15.95), (95.2, 15.75), (96.0, 16.3), (96.7, 17.0), (97.3, 16.9), (97.7, 15.7), (98.0, 14.4), (98.5, 13.0), (98.7, 11.6), (98.5, 10.2), (98.3, 8.4), (99.3, 7.2), (100.2, 6.1), (100.6, 4.4), (101.4, 2.6), (103.6, 1.2), (103.4, 4.1), (103.0, 5.5), (102.2, 6.25), (100.7, 7.2), (100.0, 9.2), (99.3, 10.4), (99.9, 12.3), (100.1, 13.35), (100.9, 13.4),
    (101.0, 12.7), (102.3, 12.2), (103.3, 10.7), (104.7, 10.3), (104.9, 8.7), (106.6, 10.2), (108.6, 11.1), (109.3, 12.6), (108.9, 14.9), (107.9, 16.5), (106.5, 17.8), (105.7, 19.0), (106.7, 20.4), (108.1, 21.5), (109.7, 21.5), (110.0, 20.4), (110.6, 21.2), (112.3, 21.8), (114.2, 22.4), (118, 24)]
ISLES = {'lanka': [(79.9, 9.75), (80.45, 9.5), (80.95, 8.95), (81.25, 8.5), (81.75, 7.65), (81.85, 6.95), (81.3, 6.25), (80.6, 5.95), (80.1, 6.15), (79.85, 6.9), (79.75, 7.9), (79.95, 8.7), (80.05, 9.3)],
    'andaman': [(92.95, 13.55), (93.1, 12.8), (92.9, 12.0), (92.75, 11.5), (92.55, 11.6), (92.7, 12.5), (92.8, 13.3)], 'little': [(92.5, 10.9), (92.6, 10.6), (92.4, 10.55), (92.37, 10.8)], 'nicobar': [(93.75, 7.2), (93.95, 6.95), (93.8, 6.75), (93.65, 7.0)], 'nico2': [(93.4, 8.3), (93.55, 8.1), (93.4, 8.0)], 'car': [(92.72, 9.25), (92.85, 9.15), (92.75, 9.1)],
    'arabia': [(47.9, 29.4), (49.0, 27.4), (50.1, 26.4), (50.8, 24.8), (51.4, 25.9), (51.6, 24.5), (53.6, 24.1), (55.2, 25.2), (56.2, 26.35), (56.4, 24.9), (57.3, 23.95), (58.6, 23.6), (59.8, 22.5), (58.8, 20.7), (57.8, 19.4), (57.6, 18.9), (56.3, 17.9), (55.2, 17.2), (53.6, 16.7), (52.1, 15.6), (49, 14.6), (42, 13), (42, 29.4)], 'hainan': [(108.7, 19.3), (109.6, 20.0), (110.9, 19.8), (110.4, 18.6), (109.2, 18.2)],
    'sumatra': [(95.3, 5.6), (97.5, 5.2), (99.3, 3.4), (100.5, 1.5), (97.5, 1.5), (95.6, 4.4)]}
DROPS = [(72.65, 11.1), (72.2, 10.85), (73.65, 10.1), (73.05, 8.3), (73.0, 6.9), (73.4, 5.9), (73.2, 5.0), (72.9, 6.3)]                              # Lakshadweep and the islands south of it
RIVERS = dict(     # from the spring to the mouth; the number: breadth at the mouth
    ganga=(5.4, [(79.0, 30.9), (78.5, 30.1), (78.15, 29.6), (78.2, 28.8), (78.9, 27.9), (79.9, 27.1), (80.35, 26.45), (81.1, 25.8), (81.85, 25.45), (82.6, 25.2), (83.0, 25.35), (83.6, 25.6), (84.2, 25.65), (85.2, 25.62), (86.2, 25.4), (87.1, 25.3), (87.8, 24.95), (88.2, 24.5), (89.2, 23.95), (89.8, 23.75), (90.4, 23.3), (90.65, 22.6)]),
    hooghly=(2.8, [(88.1, 24.6), (88.35, 23.9), (88.25, 23.2), (88.35, 22.6), (88.1, 22.1), (88.05, 21.75)]),
    yamuna=(3., [(78.4, 31.0), (77.7, 30.4), (77.2, 29.7), (77.2, 28.7), (77.4, 27.9), (77.9, 27.2), (78.8, 26.75), (79.6, 26.2), (80.4, 25.9), (81.2, 25.4), (81.85, 25.45)]), chambal=(2., [(75.6, 22.6), (75.6, 23.8), (75.6, 24.8), (76.3, 25.6), (77.3, 26.5), (78.4, 26.8), (79.2, 26.5)]), betwa=(1.4, [(77.6, 23.2), (78.2, 24.6), (79.0, 25.6), (80.2, 25.9)]),
    son=(2.2, [(81.9, 22.8), (81.5, 23.9), (82.5, 24.45), (83.6, 24.6), (84.3, 25.2), (84.85, 25.65)]), ghaghara=(2.4, [(81.0, 30.2), (81.2, 29.0), (81.4, 28.1), (81.9, 27.1), (82.8, 26.6), (83.8, 26.2), (84.7, 25.78)]), gandak=(1.8, [(83.8, 28.7), (83.95, 27.6), (84.5, 26.7), (85.1, 25.75)]), kosi=(1.8, [(87.0, 27.9), (87.0, 26.8), (86.6, 26.0), (87.1, 25.4)]),
    brahma=(5.2, [(82.0, 30.4), (84.0, 29.5), (86.0, 29.2), (88.5, 29.35), (90.8, 29.3), (92.8, 29.15), (94.3, 29.4), (95.2, 29.8), (95.3, 29.0), (95.2, 28.2), (94.7, 27.5), (93.8, 26.85), (92.8, 26.55), (91.7, 26.2), (90.6, 26.15), (89.9, 25.75), (89.7, 25.0), (89.75, 24.2), (89.8, 23.8)]), surma=(2., [(93.2, 24.8), (92.0, 24.8), (91.2, 24.4), (90.9, 23.6), (90.6, 23.2)]),
    indus=(4.8, [(81.2, 31.4), (79.6, 32.7), (77.8, 34.0), (76.0, 34.8), (74.8, 35.6), (73.6, 35.5), (73.0, 34.8), (72.3, 33.95), (71.8, 33.2), (71.2, 32.0), (70.9, 30.8), (70.5, 29.3), (69.7, 28.4), (68.8, 27.6), (68.0, 26.8), (68.2, 25.7), (68.3, 25.0), (67.9, 24.4), (67.5, 24.0)]),
    kabul=(1.6, [(68.6, 34.5), (69.9, 34.5), (71.2, 34.3), (72.2, 33.95)]), jhelum=(1.8, [(75.2, 33.8), (74.4, 34.3), (73.6, 34.2), (73.65, 33.1), (73.0, 32.6), (72.3, 32.0), (72.15, 31.2)]), chenab=(2.4, [(77.0, 32.6), (75.5, 33.2), (74.6, 32.7), (73.4, 31.9), (72.15, 31.2), (71.6, 30.3), (71.0, 29.3), (70.5, 28.95)]), ravi=(1.5, [(76.4, 32.4), (75.2, 32.1), (74.2, 31.4), (72.9, 30.8), (71.9, 30.6)]), sutlej=(2.2, [(79.6, 31.7), (77.9, 31.5), (76.6, 31.2), (75.2, 31.1), (74.2, 30.6), (72.8, 29.7), (71.6, 29.3), (70.9, 29.15)]), beas=(1.3, [(77.1, 32.2), (76.0, 31.9), (75.4, 31.5), (75.0, 31.15)]),
    luni=(1.2, [(74.3, 26.3), (72.8, 25.9), (71.8, 25.3), (71.3, 24.7)]), narmada=(3.6, [(81.7, 22.7), (80.4, 23.0), (79.4, 23.1), (78.2, 22.8), (77.2, 22.45), (76.0, 22.2), (74.6, 22.0), (73.6, 21.85), (72.7, 21.65)]), tapti=(2.4, [(78.1, 21.8), (76.8, 21.2), (75.2, 21.2), (73.8, 21.2), (72.72, 21.1)]), mahanadi=(3.4, [(81.9, 20.4), (81.9, 21.4), (83.0, 21.7), (83.9, 21.4), (84.1, 20.8), (85.2, 20.45), (86.0, 20.4), (86.6, 20.25)]),
    godavari=(4.2, [(73.6, 19.95), (74.8, 19.6), (76.2, 19.25), (77.4, 18.95), (78.6, 18.95), (79.8, 18.8), (80.4, 18.2), (81.0, 17.6), (81.6, 17.1), (82.0, 16.5)]), wainganga=(1.7, [(79.9, 21.8), (79.8, 20.5), (79.9, 19.6), (80.0, 18.8)]), indravati=(1.4, [(82.9, 19.4), (81.7, 19.1), (80.35, 18.75)]), krishna=(3.8, [(73.7, 17.95), (74.4, 17.0), (75.4, 16.5), (76.5, 16.3), (77.4, 16.45), (78.4, 16.05), (79.4, 16.65), (80.4, 16.6), (80.85, 15.85)]), bhima=(1.8, [(73.6, 19.0), (74.8, 18.2), (75.8, 17.5), (76.8, 16.9), (77.3, 16.45)]), tunga=(2., [(75.3, 13.4), (75.7, 14.3), (76.1, 15.0), (76.6, 15.4), (77.5, 15.85), (78.25, 16.0)]),
    penner=(1.8, [(77.6, 13.8), (78.0, 14.7), (79.0, 14.6), (80.1, 14.55)]), palar=(1.2, [(78.2, 13.1), (79.2, 12.8), (80.1, 12.5)]), kaveri=(3., [(75.5, 12.4), (76.4, 12.45), (77.1, 12.2), (77.75, 12.1), (77.8, 11.5), (78.3, 10.95), (79.1, 10.9), (79.85, 11.1)]), vaigai=(1.2, [(77.4, 9.8), (78.1, 9.9), (78.95, 9.4)]), periyar=(1.2, [(77.2, 9.5), (76.7, 10.1), (76.25, 10.1)]),
    irrawaddy=(4., [(97.4, 27.4), (97.3, 25.4), (96.5, 24.2), (95.9, 23.0), (96.0, 21.9), (95.0, 21.2), (94.8, 20.1), (95.2, 18.8), (95.5, 17.6), (95.2, 16.6), (95.1, 15.8)]), chindwin=(2., [(95.8, 26.4), (94.9, 24.8), (94.4, 23.3), (95.0, 21.6)]), salween=(2.4, [(98.8, 26.0), (98.9, 23.5), (98.3, 21.4), (97.5, 19.0), (97.6, 16.7)]), mekong=(3.4, [(97.6, 30.5), (99.0, 27.4), (100.2, 23.4), (101.0, 21.4), (100.6, 20.2), (102.2, 18.0), (104.5, 17.4), (105.7, 15.2), (105.9, 13.0), (105.1, 11.4), (106.4, 10.2)]), chaophraya=(2., [(99.9, 18.0), (100.1, 15.6), (100.5, 13.5)]), red=(2., [(103.9, 22.6), (104.6, 21.9), (105.4, 21.3), (106.6, 20.4)]), yangtze=(3.4, [(96.4, 33.4), (98.6, 30.6), (99.8, 27.4), (101.6, 26.2), (103.2, 27.6), (105.2, 28.8), (107.4, 29.8), (110.4, 31.0), (113, 29.8), (118, 30)]), tigris=(2., [(44.4, 33.3), (46.4, 31.8), (48.3, 30.1)]), helmand=(1.5, [(67.5, 34.2), (65.6, 32.6), (64.3, 31.2), (62.2, 30.6), (61.6, 31.1)]))
# rows of hills: line, how many, height of one, how far they scatter to the sides
RANGES = [([(71.5, 36.6), (73.5, 37.0), (76, 36.6), (78.6, 35.6), (81.5, 35.0)], 34, 29, 9), ([(63.5, 34.9), (66.5, 35.1), (69.5, 35.9), (71.3, 36.3)], 23, 24, 12), ([(73.6, 34.9), (75.3, 34.0), (77.0, 33.0), (78.6, 31.8), (80.2, 30.9), (82, 29.9), (84, 29.0), (86, 28.5), (88, 28.2), (90, 28.3), (92, 28.2), (93.8, 28.8), (95, 29.2)], 62, 34, 6),
    ([(74.3, 33.4), (76, 32.4), (77.4, 31.4), (78.9, 30.3), (80.6, 29.5), (82.5, 28.6), (84.6, 28.0), (86.5, 27.6), (88.5, 27.45), (90.5, 27.5), (92.5, 27.5), (94, 28.1)], 58, 23, 4), ([(83, 31.6), (87, 31.0), (91, 30.9), (95, 31.0), (98, 30)], 22, 22, 34), ([(96, 28.6), (97.6, 28.3), (98.6, 26.5), (99.6, 24), (100, 21.5)], 24, 20, 14),
    ([(69.8, 33.6), (70.0, 32), (69.9, 30.4), (69.2, 29.6), (67.8, 29.3)], 20, 18, 6), ([(67.0, 28.6), (67.1, 27.4), (66.9, 26.4), (66.6, 25.8)], 13, 16, 5), ([(65.6, 26.3), (63.5, 26.6), (61.2, 26.8), (59, 27.2)], 16, 15, 12), ([(66.5, 32.6), (65, 30.2), (62.5, 28.8), (59, 29.8)], 14, 15, 22),
    ([(72.85, 24.6), (73.5, 25.1), (74.3, 26.0), (75.2, 27.0), (76.2, 28.0)], 15, 14, 3), ([(74.4, 22.75), (76, 22.7), (77.6, 23.2), (79.4, 23.75), (81, 24.3), (82.6, 24.75)], 18, 13, 3), ([(74.4, 21.65), (76.2, 21.65), (78, 22.2), (79.8, 22.4), (81.4, 22.5)], 16, 14, 3), ([(83, 23.2), (84.5, 23.0), (86, 22.6)], 9, 12, 12), ([(74.4, 20.0), (76, 19.95), (77.6, 19.8)], 8, 10, 3),
    ([(73.55, 20.6), (73.6, 19.4), (73.6, 18.2), (73.95, 17), (74.25, 16), (74.6, 15), (75.05, 14), (75.4, 13), (75.9, 12.0)], 30, 15, 2), ([(76.4, 11.5), (76.75, 11.35)], 3, 19, 3), ([(76.9, 10.3), (77.1, 9.6), (77.3, 8.7)], 8, 15, 3), ([(84.6, 19.6), (83.3, 18.8), (82.4, 18.0), (81.6, 17.7)], 12, 13, 6), ([(79.2, 15.7), (79.0, 14.9), (79.1, 13.8)], 9, 12, 4), ([(78.5, 12.2), (78.3, 11.6)], 4, 11, 6),
    ([(94.9, 26.6), (94.0, 25.2), (93.3, 23.8), (93.0, 22.4), (93.7, 21), (94.3, 19.6), (94.7, 18.2)], 27, 15, 7), ([(90.4, 25.45), (91.6, 25.4), (92.6, 25.4)], 7, 12, 3), ([(98.6, 19), (98.8, 16.5), (99.1, 14), (99.2, 11.8)], 13, 14, 8), ([(80.6, 7.1), (80.9, 6.8)], 4, 13, 5), ([(46.5, 33.8), (49.5, 32.2), (52, 30.2), (54.4, 28.4)], 20, 17, 20), ([(49, 36.4), (52, 36.0), (56, 37.2), (60, 36.2)], 18, 20, 12), ([(80, 36.2), (86, 36.4), (92, 35.6), (98, 35.4)], 20, 20, 26), ([(98.8, 32.5), (101.4, 30.4), (103, 28)], 14, 21, 22), ([(103, 25.6), (106, 24.6), (110, 25.4)], 13, 15, 20), ([(104.2, 19.6), (106.2, 17.2), (107.8, 14.8), (108.2, 12.4)], 14, 14, 7), ([(103.6, 33.6), (107, 33.6), (111, 32.8)], 12, 18, 14), ([(57.0, 23.6), (58.4, 23.0)], 6, 12, 5), ([(54, 17.6), (55.4, 17.9)], 5, 11, 7)]
WOODS = [(81.2, 19.4, 58, 34), (79.4, 20.4, 26, 14), (83.6, 20.0, 26, 20), (82.6, 22.1, 28, 12), (84.8, 21.7, 26, 14), (85.2, 23.9, 26, 10), (74.95, 14.3, 7, 40), (76.1, 12.9, 9, 14), (76.5, 10.3, 7, 14), (78.6, 13.4, 12, 14), (80.1, 28.3, 14, 7), (82.9, 27.4, 20, 5), (85.9, 26.9, 18, 5), (89.5, 26.75, 22, 5), (93.4, 26.0, 22, 9), (89.2, 22.35, 22, 7), (95.6, 25, 14, 24), (97.4, 22.5, 24, 34), (96.4, 18.6, 12, 20), (80.7, 8.3, 14, 10), (80.4, 6.4, 8, 6), (70.9, 21.5, 10, 7), (79.8, 24.8, 22, 7), (76.4, 24.4, 9, 8), (74.0, 21.0, 9, 5), (102.4, 19.8, 30, 14), (103.6, 14.4, 24, 20), (101.6, 5.4, 9, 14), (99.2, 15.6, 9, 12)]
PLACES = {     # longitude, latitude; the name's place: side, points to the right, points down
    'Tarain': (76.93, 29.80, 'l', -14, 0), 'Haldighati': (73.62, 24.89, 'l', -13, -1), 'Chittor': (74.65, 24.88, 'm', 16, -25), 'Ujjain': (75.78, 23.18, 'l', -13, 4), 'Pataliputra': (85.14, 25.60, 'r', -8, -25), 'Saraighat': (91.72, 26.19, 'm', -8, -25), 'Kalinga': (85.84, 20.22, 'r', 31, 5), 'Raigad': (73.44, 18.23, 'l', -20, 0), 'Warangal': (79.60, 17.97, 'm', 6, 26),
    'Hampi': (76.46, 15.33, 'r', 15, 1), 'Kanchi': (79.70, 12.84, 'r', 24, 4), 'Srirangapatna': (76.68, 12.42, 'l', -56, 2), 'Thanjavur': (79.14, 10.79, 'r', 28, 3)}

P = lambda q: np.array([(W / 2 + (a - MID[0]) * math.cos(math.radians(MID[1])) * DEG, H / 2 - (b - MID[1]) * DEG) for a, b in q], float)


def curve(q, closed=False, step=2.):
    """A smooth line through the points, one point every `step`."""
    q = np.asarray(q, float); e = np.vstack([q[-1:], q, q[:2]]) if closed else np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); out = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]; n = max(2, int(np.hypot(*(c - b)) / step)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [e[-2:-1]])


def shaky(q, size, over, closed=False):
    """The bends a coast or a river has between the points written down: small ones on larger ones."""
    n = len(q); m = 'wrap' if closed else 'nearest'; out = q.copy()
    for s, a in ((over, size), (over / 3, size * .5), (over / 9, size * .22)): z = nd.gaussian_filter1d(rng.standard_normal((n, 2)), s, axis=0, mode=m); out += z / (z.std() + 1e-9) * a * (1 if closed else np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / 12, 0, 1)[:, None])
    return out


def cloud(scale, seed, w=W * K, h=H * K):
    """Even noise of mean 0 and spread 1; scale in points of the screen."""
    c = max(1, int(scale * K / 6)); g = np.random.default_rng(seed); q = nd.gaussian_filter(g.standard_normal((h // c + 3, w // c + 3)).astype(np.float32), scale * K / c / 2.2); q = np.asarray(Image.fromarray(q).resize((w + 2 * c, h + 2 * c), Image.BICUBIC))[c:c + h, c:c + w]; return (q - q.mean()) / q.std()


class Layer:
    """One lot of ink: strokes that swell, thin out and run dry."""
    def __init__(s): s.k = K * FINE; s.im = Image.new('L', (W * s.k, H * s.k)); s.d = ImageDraw.Draw(s.im)
    def fill(s, q, v=0): s.d.polygon([(x * s.k, y * s.k) for x, y in q], fill=v)
    def stroke(s, q, w, dark=1., press=.28, ends=(.0, .0), dry=0.):
        q = np.asarray(q, float); n = len(q)
        if n < 2: return
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; ph, ph2 = rnd.uniform(0, 6), rnd.uniform(0, 6); t = run / max(run[-1], 1e-6); w = np.broadcast_to(w, n) * (1 + press * (.6 * np.sin(run / 17 + ph) + .4 * np.sin(run / 6.1 + ph2)))
        if ends[0]: w = w * np.clip(t / ends[0], .25, 1)
        if ends[1]: w = w * np.clip((1 - t) / ends[1], .18, 1)
        v = 255 * dark * (1 + .10 * np.sin(run / 31 + ph2) - dry * t); v = np.clip(v, 0, 255); p, r = q * s.k, np.maximum(w * s.k / 2, .55)
        for i in range(n - 1):
            a, b, c = p[i], p[i + 1], int(v[i]); s.d.line([tuple(a), tuple(b)], fill=c, width=max(1, int(round(r[i] * 2))))
            if r[i] > 1: s.d.ellipse((b[0] - r[i], b[1] - r[i], b[0] + r[i], b[1] + r[i]), fill=c)
    def dot(s, x, y, r, dark=1.): x, y, r = x * s.k, y * s.k, r * s.k; s.d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * dark))
    def get(s): return np.asarray(s.im.resize((W * K, H * K), Image.BOX), np.float32) / 255


def hill(L, veil, x, y, z):
    """The hill of the old map makers: an uneven flank, the light side left open, the other side shaded with strokes that run down it. veil: what lies behind is covered."""
    t = rnd.uniform(-.22, .16); wide = z * rnd.uniform(.80, 1.02); top = z * rnd.uniform(.9, 1.12); big = z > 19; n = 7 if big else 5
    def flank(side):
        q = [(x + t * z, y - top)]
        for i in range(1, n + 1): u = i / n; q.append((x + t * z * (1 - u) + side * wide * u ** (.82 if big else 1.05) + rnd.uniform(-1, 1) * z * .05, y - top * (1 - u ** (.86 if big else 1.25)) + rnd.uniform(-1, 1) * z * (.045 if i < n else .02)))
        return curve(q, step=1.2)
    l, r = flank(-1), flank(1); body = [*l[::-1], *r]; [q.fill(body) for q in (L, *veil)]
    L.stroke(l[::-1], np.linspace(.55, 1.25, len(l)) * (1.12 if big else .95), .82, ends=(.25, 0)); L.stroke(r, np.linspace(1.7, .9, len(r)) * (1.12 if big else .9), .95, ends=(0, .3))
    if big:                                                            # the ridge that comes down towards us
        q = curve([(x + t * z, y - top), (x + t * z - z * .06, y - top * .74), (x + t * z + z * .07, y - top * .52), (x + t * z - z * .02, y - top * rnd.uniform(.22, .34))], step=1.2); L.stroke(q, .95, .75, ends=(0, .5))
    m = int(z / (2.5 if big else 2.3))
    for i in range(1, m + 1):
        u = (i + rnd.uniform(-.25, .25)) / (m + 1); a = r[int(u * (len(r) - 1))]; deep = (y - a[1]) * rnd.uniform(.5, .95) * (1 - .25 * u)
        if deep > 1.5: L.stroke(curve([(a[0] - .3, a[1]), (a[0] - deep * .10, a[1] + deep * .5), (a[0] - deep * .30 + .4, a[1] + deep)], step=1.6), .72, .66, ends=(0, .6))
    if big and rnd.random() < .7:
        for i in range(3): a = l[int(rnd.uniform(.25, .7) * (len(l) - 1))]; L.stroke([(a[0] + .5, a[1]), (a[0] + z * .05, a[1] + z * .07), (a[0] + z * .06, a[1] + z * rnd.uniform(.12, .2))], .6, .5, ends=(0, .6))


def tree(L, x, y, z):
    """A small round tree: a loose crown, some strokes on the shaded side, a stem."""
    q = curve([(x + z * math.cos(a) * rnd.uniform(.82, 1.15), y - z * 1.2 + z * .85 * math.sin(a) * rnd.uniform(.82, 1.15)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], True, .8); L.fill(q); L.stroke(q, .75, .74)
    for i in range(2): a = .25 + i * .5; L.stroke([(x + z * .75 * math.cos(a), y - z * 1.2 + z * .6 * math.sin(a)), (x + z * .2 * math.cos(a), y - z * 1.1 + z * .62 * math.sin(a))], .6, .6)
    L.stroke([(x, y - z * .35), (x + rnd.uniform(-.3, .3), y + z * .45)], .9, .85); L.stroke([(x + .8, y + z * .45), (x + z * 1.2, y + z * .42)], .55, .45)


def town(L, x, y):
    """A fort as we build them: two stout round bastions, broader at the foot, with rounded merlons, the gate in the wall between them, a pennant on one."""
    j = lambda: rnd.uniform(-.2, .2); foot, top = y + 4.5, y - 5.; L.fill([(x - 10, foot + 1.5), (x - 8, top - 3), (x + 8, top - 3), (x + 10, foot + 1.5)])
    L.stroke([(x - 3.6, y - 2.6 + j()), (x + 3.6, y - 2.6 + j())], 1.1, 1.); L.stroke([(x - 3.6, y - .9), (x + 3.6, y - .9)], .6, .7); L.fill([(x - 1.9, foot), (x - 1.9, y + 2.1), (x - 1.2, y + .9), (x, y + .3), (x + 1.2, y + .9), (x + 1.9, y + 2.1), (x + 1.9, foot)], 240)
    for e in (-1, 1):
        a, b, c, d = x + e * 8.6, x + e * 7.4, x + e * 3.5, x + e * 2.9; L.fill([(a, foot), (b, top), (c, top), (d, foot)]); L.stroke([(a + j(), foot), (b + j(), top)], 1.15, 1.); L.stroke([(d + j(), foot), (c, top)], 1.05, 1.); L.stroke([(b, top), (c, top)], 1., .95); L.stroke([(b, top + 2.2), (c, top + 2.2)], .55, .7)
        for i in range(3): m = b + (c - b) * (i + .5) / 3; L.stroke([(m - .75, top), (m - .6, top - 1.5), (m, top - 2.1), (m + .6, top - 1.5), (m + .75, top)], .75, .95)
        for i in range(2): u = x + e * (7.2 - .9 * i) if e > 0 else x - (4.7 - .9 * i); L.stroke([(u, top + 3.2), (u + .35, foot - .6)], .5, .6)
    L.stroke([(x - 10.5, foot + .3), (x + 10.5, foot + .1)], .9, .85); L.stroke([(x + 5.4, top - 2), (x + 5.4, top - 9)], .75, 1.); L.fill([(x + 5.4, top - 9.2), (x + 11., top - 7.4), (x + 5.4, top - 5.6)], 235)


def star(L, thin, x, y, r):
    """Sixteen plain points, all of the same kind, half of each inked; faint lines run out from it over the sea."""
    n = 16
    for i in range(n):
        a = i * 2 * math.pi / n; d = lambda b, l: (x + l * math.sin(b), y - l * math.cos(b)); l = r if i % 2 == 0 else r * .66; m = r * .30; tip, lo, hi = d(a, l), d(a - math.pi / n, m), d(a + math.pi / n, m); L.fill([(x, y), hi, tip], 225); [L.stroke([p, q], .95, .95, press=.1) for p, q in ((tip, lo), (tip, hi), (lo, (x, y)))]
        thin.stroke([d(a, r * 1.18), d(a, 2300)], .62, .42, press=.1)
    L.dot(x, y, 2.6, 0); L.stroke([(x + 2.6 * math.cos(b), y + 2.6 * math.sin(b)) for b in np.linspace(0, 6.3, 14)], .8, .9)


def ship(L, veil, x, y, z, side=1):
    """A sewn ship of the coast: both ends high, two square sails with wind in them, steering oar, some strokes of water. Freely after what docs/boats.md says about such ships."""
    A = lambda q: [(x + side * a * z, y + b * z) for a, b in q]; hull = curve(A([(-1.12, -.46), (-.9, -.12), (-.5, .05), (.1, .08), (.6, 0), (.95, -.22), (1.2, -.62)]), step=1.); deck = curve(A([(1.2, -.62), (.9, -.36), (.4, -.22), (-.3, -.2), (-.8, -.3), (-1.12, -.46)]), step=1.)
    sails = []
    for m, w, t, h in ((-.38, .40, -1.42, .92), (.40, .46, -1.72, 1.16)): sails.append((m, curve(A([(m - w * .8, t), (m, t + .05), (m + w, t - .06), (m + w * 1.28, t + h * .5), (m + w * .95, t + h), (m, t + h * .92), (m - w * .85, t + h * .98), (m - w * .5, t + h * .5), (m - w * .8, t)]), step=1.), w, t, h))
    for q in [[*hull, *deck]] + [s[1] for s in sails]: [v.fill(q) for v in (L, *veil)]
    for m, q, w, t, h in sails:
        L.stroke(A([(m, -.2), (m + .02, t - .16)]), 1.3, 1.); L.fill(q); L.stroke(q, 1., .95)
        for u in (.28, .52, .76): L.stroke(curve(A([(m - w * .55, t + h * u), (m + w * .3, t + h * u + .05), (m + w * 1.1, t + h * u - .02)]), step=1.), .6, .5)
        L.stroke(A([(m - w * .98, t + .01), (m + w * 1.1, t - .07)]), 1.5, 1.); [L.stroke(A([(m + w * e, t + h), (m + .3 * e, -.24)]), .5, .7) for e in (-.85, .95)]
        L.fill(A([(m + .02, t - .17), (m + .30, t - .13), (m + .02, t - .06)]), 220)
    L.fill([*hull, *deck]); L.stroke(hull, 1.7, 1.); L.stroke(deck, 1.1, .95)
    for e in (.05, .13): L.stroke(curve(A([(-.98, -.34 + e), (-.5, -.13 + e * .8), (.1, -.1 + e * .7), (.62, -.16 + e * .7), (1.04, -.42 + e)]), step=1.), .6, .7)
    for u in np.linspace(-.8, .85, 13): L.stroke(A([(u, -.09), (u + .02, -.04)]), .6, .7)
    L.stroke(A([(-.86, -.5), (-1.22, .3)]), 1.2, 1.)
    for e, a, b in ((.14, -1.5, -.4), (.2, -.2, 1.5), (.30, -1., .8)): L.stroke(curve([(p, q + math.sin(i * 1.4) * 1.1) for i, (p, q) in enumerate(A([(u, e) for u in np.linspace(a, b, 12)]))], step=1.), .75, .6, ends=(.2, .3))


def elephant(L, veil, x, y, z):
    """A wild elephant in the woods of the east, in few lines."""
    A = lambda q: [(x + a * z, y + b * z) for a, b in q]
    back = curve(A([(-1.0, -.25), (-1.02, -.72), (-.78, -1.12), (-.3, -1.24), (.18, -1.14), (.4, -1.05), (.58, -1.28), (.82, -1.3), (1.0, -1.08), (1.06, -.78), (1.12, -.42), (1.1, -.1), (1.2, .06), (1.34, .0)]), step=1.); belly = curve(A([(1.34, .08), (1.16, .17), (.98, .02), (.94, -.36), (.86, -.56), (.70, -.52), (.56, -.42)]), step=1.)
    legs = [A(q) for q in ([(.56, -.42), (.55, .1), (.56, .46), (.26, .46), (.24, .1), (.2, -.2)], [(.2, -.2), (-.1, -.12), (-.42, -.18)], [(-.42, -.18), (-.44, .12), (-.42, .46), (-.74, .46), (-.76, .14), (-.92, -.08), (-1.0, -.25)])]; legs = [curve(q, step=1.) for q in legs]; body = [*back, *belly, *legs[0], *legs[1], *legs[2]]; [v.fill(body) for v in (L, *veil)]
    L.stroke(back, 1.35, .95); L.stroke(belly, 1.0, .9); [L.stroke(q, 1.2, .95) for q in legs]; L.stroke(curve(A([(.34, -1.02), (.14, -.8), (.16, -.46), (.34, -.34), (.52, -.5), (.56, -.86), (.46, -1.04)]), step=1.), 1.0, .9); L.stroke(curve(A([(.92, -.5), (1.12, -.34), (1.32, -.36)]), step=1.), 1.5, .8); L.dot(*A([(.83, -.92)])[0], .9, 1.)
    L.stroke(curve(A([(.1, .44), (.08, .1), (.02, -.12)]), step=1.), .9, .8); L.stroke(curve(A([(-.22, .42), (-.24, .1), (-.3, -.14)]), step=1.), .9, .8); L.stroke(A([(.1, .44), (.24, .44)]), .8, .8); L.stroke(A([(-.42, .42), (-.22, .42)]), .8, .8); L.stroke(curve(A([(-1.02, -.7), (-1.16, -.4), (-1.12, -.1)]), step=1.), .9, .9)
    for i in range(9): u = -.92 + i * .085; L.stroke(curve(A([(u, -.30 + .02 * i), (u + .05, -.14 + .01 * i), (u + .13, -.03)]), step=1.), .55, .5, ends=(0, .5))
    for i in range(5): L.stroke(A([(.2 + i * .06, -.44 - .03 * i), (.24 + i * .06, -.62 - .03 * i)]), .5, .5)
    L.stroke(A([(-1.2, .5), (-.3, .52), (.8, .5), (1.5, .52)]), .8, .5)


def letters(names):
    """The names in the game's own letters (glyphs_title.py), as outlines in points."""
    import glyphs_title; from shapely import affinity
    _, chars, sh, kern = glyphs_title.design(); out = []; size = 19.
    for name, (a, b, side, dx, dy) in names.items():
        X, Y = P([(a, b)])[0]; x, last, got = 0., None, []; k = size / 1000
        for ch in name:
            n = chars[ch]; q, d, adv = sh[n]; x += kern.get((last, n), 0); got.append(affinity.rotate(affinity.translate(q, x + d, rnd.uniform(-9, 9)), rnd.uniform(-1.2, 1.2))); x += adv + 34; last = n
        w = x * k; x0 = X + dx - (0 if side == 'r' else w if side == 'l' else w / 2); y0 = Y + dy + size * .33
        for q in got: q = affinity.scale(q, k, -k, origin=(0, 0)); q = affinity.translate(q, x0, y0); out += [(list(p.exterior.coords), [list(i.coords) for i in p.interiors]) for p in (q.geoms if hasattr(q, 'geoms') else [q])]
    return out


def draw():
    """All the ink. Gives (drawing without names, drawing with names), 0 paper to 1 full ink."""
    c = shaky(curve(P(COAST)), 1.7, 9); isles = {n: shaky(curve(P(q), True), .7 if len(q) < 8 else 1.4, 7, True) for n, q in ISLES.items()}; drops = P(DROPS); streams = [(w, shaky(curve(P(q)), 1.9, 7)) for w, q in RIVERS.values()]
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); d.polygon([*map(tuple, c), (W + 60, -60), (-60, -60)], fill=255); [d.polygon([*map(tuple, q)], fill=255) for q in isles.values()]; land = np.asarray(m) > 0; sea, inner = nd.distance_transform_edt(~land), nd.distance_transform_edt(land)
    m = Image.new('L', (W, H), 255); d = ImageDraw.Draw(m); [d.line([*map(tuple, q)], fill=0, width=1) for _, q in streams]; wet = nd.distance_transform_edt(np.asarray(m) > 0); px = P([(v[0], v[1]) for v in PLACES.values()]); at = lambda A, x, y: A[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]; near = lambda x, y: np.hypot(*(px - (x, y)).T).min()
    rays, water, coast, rivers, relief, marks, sand = (Layer() for _ in range(7))
    # the sea: lines that follow the shore and thin out, like those of the old engravers
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    ground = unary_union([Polygon([*map(tuple, c), (W + 200, -200), (-200, -200)]).buffer(0), *(Polygon(q).buffer(0) for q in isles.values())])
    for off, w, dark in ((4.2, .8, .62), (9., .7, .50), (15.5, .62, .40), (24.5, .56, .30), (36., .5, .22)):
        g = ground.buffer(off * 1.5).buffer(-off * .5)
        for q in [r for p in getattr(g, 'geoms', [g]) for r in (p.exterior, *p.interiors)]:
            q = np.array([q.interpolate(v).coords[0] for v in np.arange(0, q.length, 1.)]); i = 0
            while i < len(q) - 3:                                      # the pen is lifted now and then
                n = int(rnd.uniform(60, 260)); water.stroke(q[i:i + n:2], w, dark, ends=(.06, .10)); i += n + int(rnd.uniform(2, 9 + off * .5))
    S = P([(65.6, 13.4)])[0]; star(marks, rays, *S, 62); ship(marks, (water, rays), *P([(88.6, 13.3)])[0], 34, -1); ship(marks, (water, rays), *P([(65.8, 20.4)])[0], 19, 1); r = np.asarray(rays.im).copy(); lk = np.asarray(Image.fromarray(land).resize(rays.im.size)); r[lk] = 0; rays.im = Image.fromarray(r); rays.d = ImageDraw.Draw(rays.im)
    for _ in range(420):                                               # small waves on the open sea
        x, y = rnd.uniform(0, W), rnd.uniform(H * .35, H)
        if at(sea, x, y) > 46 and np.hypot(x - S[0], y - S[1]) > 80 and rnd.random() < .42:
            for e in range(rnd.choice((1, 2, 2))): l = rnd.uniform(6, 11); water.stroke(curve([(x + e * 5 - l, y + e * 4), (x + e * 5 - l * .4, y + e * 4 - 2.2), (x + e * 5, y + e * 4), (x + e * 5 + l * .6, y + e * 4 - 1.8), (x + e * 5 + l, y + e * 4)], step=1.2), .65, .42, ends=(.3, .4))
    coast.stroke(c, 2.1, 1., .30); [coast.stroke(np.vstack([q, q[:1]]), 1.8 if len(q) > 60 else 1.2, .97) for q in isles.values()]; [coast.stroke([(x + 1.5 * math.cos(a), y + 1.3 * math.sin(a)) for a in np.linspace(0, 6.3, 9)], .8, .8) for x, y in drops]
    for i in range(2, len(c) - 2, 2):                                  # short strokes on the shore, on the sea side
        if rnd.random() < .8: p = c[i]; l = rnd.uniform(3.2, 6.8); water.stroke([p, (p[0] + (-l if at(sea, p[0] - 5, p[1]) > at(sea, p[0] + 5, p[1]) else l), p[1] + rnd.uniform(-.4, .4))], .6, .6, ends=(0, .4))
    for w, q in streams:
        t = np.linspace(0, 1, len(q)); b = .75 + (w * .82 - .75) * t ** 1.2
        if w < 2.6: rivers.stroke(q, np.maximum(b * .8, .75), .82, .2, ends=(.15, 0)); continue
        rivers.stroke(q, b + 1.0, .85, .10, ends=(.15, 0)); i = int(np.searchsorted(b, 1.15)); i < len(q) - 5 and rivers.stroke(q[i:], np.maximum(b[i:] - .55, .5), 0., .06)     # broad ones: two banks
    # hills, from the back to the front
    all_ = []
    for line, n, z, side in RANGES:
        q = curve(P(line)); run = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for i in range(n): u = (i + .5 + rnd.uniform(-.3, .3)) / n * run[-1]; x, y = (np.interp(u, run, q[:, j]) for j in (0, 1)); g = (np.interp(min(u + 4, run[-1]), run, q[:, 0]) - np.interp(max(u - 4, 0), run, q[:, 0]), np.interp(min(u + 4, run[-1]), run, q[:, 1]) - np.interp(max(u - 4, 0), run, q[:, 1])); l = math.hypot(*g) + 1e-9; o = rnd.gauss(0, side * .6); all_.append((x - g[1] / l * o, y + g[0] / l * o, z * rnd.uniform(.74, 1.2)))
    kept = []; E = P([(102.2, 23.4)])[0]; lon = lambda x: MID[0] + (x - W / 2) / DEG / math.cos(math.radians(MID[1]))
    for x, y, z in sorted(all_, key=lambda p: p[1]):
        big = z > 19
        if at(inner, x, y) < (3 if z < 17 else 9) or near(x, y - z * .4) < z * .7 + 11 or np.hypot(x - E[0], y - E[1]) < 46 or (not big and min(at(wet, x, y), at(wet, x, y - z * .5)) < (2 if 73.4 < lon(x) < 77.5 and y > 540 else 5)): continue
        if any(abs(x - a) < (z + c_) * (.29 if big else .36) and abs(y - b) < (z + c_) * (.14 if big else .20) for a, b, c_ in kept): continue
        kept.append((x, y, z)); hill(relief, (rivers,), x, y, z)
    H_ = np.array(kept); woods = []
    for a, b, sx, sy in WOODS:
        X, Y = P([(a, b)])[0]
        for _ in range(int(sx * sy / 14) + 5): woods.append((X + rnd.gauss(0, 1) * sx * .8, Y + rnd.gauss(0, 1) * sy * .8, rnd.uniform(2.9, 4.1)))
    got = []
    for x, y, z in sorted(woods, key=lambda p: p[1]):
        if at(inner, x, y) < 5 or at(wet, x, y) < 6 or near(x, y - 4) < 19 or np.hypot(x - E[0], y - E[1]) < 36 or ((np.abs(H_[:, 0] - x) < H_[:, 2] + 3) & (y > H_[:, 1] - H_[:, 2] - 2) & (y < H_[:, 1] + 9)).any() or any(abs(x - a) < 7.6 and abs(y - b) < 6.4 for a, b in got): continue
        got.append((x, y)); tree(relief, x, y, z)
    # the desert: dots, closer where the dunes throw their shade
    D = P([(71.3, 27.2)])[0]
    for _ in range(15):
        x, y = D[0] + rnd.gauss(0, 34), D[1] + rnd.gauss(0, 30); l = rnd.uniform(12, 22)
        if at(wet, x, y) < 10 or at(wet, x + l, y) < 8 or at(wet, x - l, y) < 8: continue
        q = curve([(x - l, y + 3), (x - l * .2, y - l * .22), (x + l * .25, y - l * .12), (x + l, y + 3)], step=1.); [sand.dot(a + rnd.uniform(-.3, .3), b + rnd.uniform(-.3, .3), .55, .8) for a, b in q[::3]]
        for _ in range(26): a, b = q[rnd.randrange(len(q))]; sand.dot(a, b + abs(rnd.gauss(0, 4.5)) + 1.5, .48, .65)
    for _ in range(620):
        x, y = D[0] + rnd.gauss(0, 42), D[1] + rnd.gauss(0, 40)
        if at(wet, x, y) > 6 and at(inner, x, y) > 6 and near(x, y) > 16 and not ((np.abs(H_[:, 0] - x) < H_[:, 2]) & (y > H_[:, 1] - H_[:, 2]) & (y < H_[:, 1] + 3)).any(): sand.dot(x, y, rnd.uniform(.38, .6), .6)
    elephant(marks, (relief, rivers), *E, 20); [town(marks, x, y) for x, y in px]
    free = lambda A, q: A * (1 - q)
    lay = {n: L.get() for n, L in dict(rays=rays, water=water, coast=coast, rivers=rivers, relief=relief, marks=marks, sand=sand).items()}
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for x, y in px: d.rectangle((x - 10, y - 9, x + 10, y + 6), fill=255)
    mark = nd.gaussian_filter(np.asarray(m.resize((W * K, H * K), Image.BILINEAR), np.float32) / 255, 3)
    def put(names):
        base = 1 - np.prod([1 - lay[n] for n in ('rays', 'water', 'coast', 'rivers', 'relief', 'sand')], axis=0); base = base * (1 - .85 * np.clip(mark, 0, 1))
        if names:
            N = Layer()
            for o, i in names: N.d.polygon([(x * N.k, y * N.k) for x, y in o], fill=255); [N.d.polygon([(x * N.k, y * N.k) for x, y in q], fill=0) for q in i]
            N = N.get(); room = np.clip(nd.gaussian_filter(nd.maximum_filter(N, 9), 3.5) * 1.5, 0, 1); base = base * (1 - .90 * room)     # map makers leave the lines out where a name will stand
            return 1 - (1 - base) * (1 - lay['marks'] * (1 - .8 * room)) * (1 - N)
        return 1 - (1 - base) * (1 - lay['marks'])
    # ink on old paper: it creeps along the fibres, stands darker here and paler there, and is rubbed off on the folds
    fine, mid, big = cloud(.9, 3), cloud(9, 4), cloud(90, 5); y, x = np.mgrid[0:H * K, 0:W * K].astype(np.float32) / K; fold = np.zeros_like(fine)
    for f in FOLDS: fold = np.maximum(fold, np.exp(-((x - f * W + 1.2 * mid) / 2.4) ** 2))
    fold = np.maximum(fold, .8 * np.exp(-((y - LEVEL * H + 1.2 * mid) / 2.4) ** 2)); out = []
    for a in (put(None), put(letters(PLACES))): a = nd.gaussian_filter(a, .35 * K); a = np.clip(a * (1.42 + .08 * mid + .12 * fine) - .05, 0, 1); far = np.clip((np.abs(x - W * .5) - W * .27) / (W * .22), 0, 1); out.append(a * np.clip(.90 + .07 * mid + .07 * big, .55, 1) * (1 - .45 * far) * (1 - .55 * fold * np.clip(.7 + .4 * fine, 0, 1)))
    return out


FOLDS, LEVEL = (.305, .68), .74                                        # the folds of the present sheet, and one across


def sheet(ink):
    """Colour, height and edge of the sheet: the paper of the story page (storypage.py), scorched round the rim."""
    C = lambda h: np.array([(lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)], np.float32); sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1)); y, x = np.mgrid[0:H * K, 0:W * K].astype(np.float32) / K
    big, mid, low, fine = cloud(150, 11), cloud(36, 12), cloud(11, 13), cloud(1.6, 14); a = np.ones((H * K, W * K, 3), np.float32) * C('#efe0bf'); mix = lambda c, t: a.__imul__(1 - np.clip(t, 0, 1)[..., None]) is None or a.__iadd__(C(c) * np.clip(t, 0, 1)[..., None])
    mix('#d6bf8e', .30 + .20 * big + .08 * mid); mix('#fbf3df', .16 * mid + .04 * low); e = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)); fib = nd.gaussian_filter(rng.standard_normal(e.shape).astype(np.float32), (.8, 5)) + nd.gaussian_filter(rng.standard_normal(e.shape).astype(np.float32), (5, .8)); fib /= fib.std(); a *= (1 + .022 * fib + .018 * fine)[..., None]
    for _ in range(70): X, Y, s = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1., 3.6); i0, i1, j0, j1 = (int(max(0, v)) for v in ((Y - 4 * s) * K, (Y + 4 * s) * K, (X - 4 * s) * K, (X + 4 * s) * K)); u = np.exp(-((x[i0:i1, j0:j1] - X) ** 2 + (y[i0:i1, j0:j1] - Y) ** 2) / s ** 2)[..., None] * rnd.uniform(.08, .3); a[i0:i1, j0:j1] = a[i0:i1, j0:j1] * (1 - u) + C('#8a5a2a') * u
    for X, Y, r_, t in ((1790, 95, 215, .34), (120, 1010, 170, .26)): d = np.hypot(x - X, y - Y) + 15 * mid + 4 * low; mix('#a9793f', t * (np.exp(-((d - r_) / 2.6) ** 2) + .28 * sm(r_ + 2, r_ - 70, d)))     # where something wet once stood
    for f in FOLDS: d = x - f * W + 1.2 * low; mix('#8f6a3c', .34 * np.exp(-np.abs(d - 1.4) / 1.8)); mix('#fffaf0', .35 * np.exp(-np.abs(d + 1.6) / 1.4))
    d = y - LEVEL * H + 1.2 * low; mix('#8f6a3c', .22 * np.exp(-np.abs(d - 1.4) / 1.8)); mix('#fffaf0', .25 * np.exp(-np.abs(d + 1.6) / 1.4))
    k = ink * (1 - .45 * sm(170, 20, e)); a *= (1 - .20 * nd.gaussian_filter(ink, 2.5 * K))[..., None]; mix('#2c1608', .93 * k)     # iron ink, brown with age, with a faint stain round it
    nick = cloud(6, 16); out = e - 7 - 6 * sm(-.4, 1.8, mid) - 2.6 * low - 1.5 * nick - .9 * fine - (13 + 3 * low) * sm(.9, 3., cloud(44, 15)) ** 1.3; rim = sm(120, 0, out + 9 * mid + 6 * low + 3 * nick); mix('#a86c2c', .74 * rim ** 1.5); mix('#54290c', .86 * sm(40, 0, out + 6 * low + 4 * mid + 3 * nick) ** 1.4); mix('#120804', .97 * sm(13, 1.5, out + 2.4 * low + 1. * fine))     # brown, then black: the fire
    return a, fib, fine, sm(-.5, .7, out)


def render(name, ink):
    """The sheet on the table, folds, buckles and lifted edge modelled, seen from straight above, lit by the lamp in the middle."""
    folder = os.path.abspath(sys.argv[1]); sys.argv = [sys.argv[0], folder, 'oldmap']; import bpy, desk; from scenery import Nodes, surface, grand; from pavilion import noisy; from mathutils import Vector
    w = int(os.environ.get('W', 1920)); s = grand(w, w * 9 // 16, int(os.environ.get('SAMPLES', 32)), 'None'); s.view_settings.view_transform = 'Standard'; col, fib, fine, al = sheet(ink); wd, hg = 1.6, .9
    def image(n, q, data=False): h_, w_ = q.shape[:2]; b = np.ones((h_, w_, 4), np.float32); b[..., :3] = q; i = bpy.data.images.new(n, w_, h_, float_buffer=True, alpha=True); i.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'; i.pixels.foreach_set(b[::-1].ravel()); i.update(); i.pack(); return i
    m = bpy.data.materials.new('sheet'); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.node('Attribute', 1, dict(attribute_name='at'))
    def tex(i): t = n.N.new('ShaderNodeTexImage'); t.image = i; n.L.new(at, t.inputs[0]); return t.outputs[0]
    v = n.xyz(tex(image('more', np.stack([np.clip(.5 + .10 * fib + .06 * fine - .10 * ink, 0, 1), al, al], -1), True))); n.put(b.inputs['Base Color'], tex(image('colour', col))); n.put(b.inputs['Alpha'], v[1]); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .12; desk.bump(n, b, v[0], .0006)
    U, V = np.meshgrid(np.linspace(0, 1, 800), np.linspace(0, 1, 450)); X, Y = (U - .5) * wd, (V - .5) * hg; Z = .0040 + .0042 * noisy(X * 3 + 9, Y * 3 + 9, 1., 21, 3) + .0009 * noisy(X * 16 + 9, Y * 16 + 9, 1., 23, 3); wob = .0016 * noisy(X * 9 + 9, Y * 9 + 9, 1., 5, 2)
    for f, up in zip(FOLDS, (1, -1)): Z += up * .0050 * np.exp(-np.abs((U - f) * wd + wob) / .020)
    Z += .0036 * np.exp(-np.abs((V - 1 + LEVEL) * hg + wob) / .018); ed = np.minimum(np.minimum(U, 1 - U) * wd, np.minimum(V, 1 - V) * hg); curl = np.exp(-ed / .022) * (.5 + .5 * noisy(X * 7 + 9, Y * 7 + 9, 1., 31, 2)); Z = np.maximum(Z, .0012) + .016 * curl     # the burnt edge has curled up
    o = surface(X, Y, Z, m); o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([U, V, 0 * U], -1).astype(np.float32).ravel())
    t, n, b = desk.principled('table'); p = n.node('TexCoord', 3); x, y, z = n.xyz(p); g = n.noise(n.comb(n.math('MULTIPLY', x, 3.), n.math('MULTIPLY', y, 60.), 0.), 1., 5, .65); n.put(b.inputs['Base Color'], n.mix(g, '#0c0603', '#24140a')); b.inputs['Roughness'].default_value = .8; desk.bump(n, b, g, .0012); surface((U * 1.2 - .6) * wd, (V * 1.2 - .6) * hg, 0 * U - .001, t)
    def light(kind, at_, power, c, size): l = bpy.data.lights.new('l', kind); l.energy = power; l.color = desk.lin(c); setattr(l, 'size' if kind == 'AREA' else 'shadow_soft_size', size); q = bpy.data.objects.new('l', l); s.collection.objects.link(q); q.location = at_; q.rotation_euler = (-Vector(at_)).to_track_quat('-Z', 'Y').to_euler()
    light('POINT', (0, .04, .34), 2.7, '#ffe2b8', .05); light('AREA', (-1.1, .8, 1.2), 17., '#fff4e6', .8)
    q = bpy.data.worlds.new('w'); s.world = q; q.use_nodes = True; k = next(i for i in q.node_tree.nodes if i.type == 'BACKGROUND'); k.inputs[0].default_value = (1, .96, .90, 1); k.inputs[1].default_value = .52
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = (0, 0, 2); c.data.type = 'ORTHO'; c.data.ortho_scale = wd; s.camera = c; f = os.path.join(folder, '_oldmap_%s.png' % name); s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGB'); out = os.path.join(folder, 'oldmap_%s.webp' % name)
    for q in range(84, 30, -4):
        im.save(out, quality=q, method=6)
        if os.path.getsize(out) < 380_000: break
    print(out, im.size, 'quality', q, os.path.getsize(out), 'mean', np.asarray(im).reshape(-1, 3).mean(0).round())


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); plain, named = draw(); what = sys.argv[2]
    if what == 'ink':
        for n, a in (('ink', plain), ('ink_names', named)): Image.fromarray(((1 - a[..., None] * (1 - np.array((.17, .09, .03)))) * np.array((239, 224, 191))).astype(np.uint8)).save(os.path.join(sys.argv[1], n + '.png'))
    else: render(what, named if what == 'names' else plain)
