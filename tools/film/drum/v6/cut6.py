"""Version 6, "Master Cut": the whole plan in one table. Pictures count from 0, 24 a second. Cuts stand on 42 + 6 k (a quarter of a second) up to the breach; the drum roll of the legends has its own times, after it again a grid of 6."""
SEG = [('wall', 0, 42), ('black', 42, 54), ('wide', 54, 108), ('drummer', 108, 216), ('gate', 216, 282), ('petals', 282, 342), ('conch', 342, 420), ('card1', 420, 480), ('storm', 480, 522), ('ridge', 522, 558), ('dawn', 558, 624), ('map', 624, 726),
 ('ele', 726, 750), ('eye', 750, 768), ('cav', 768, 792), ('gun', 792, 810), ('drumA', 810, 822), ('card2', 822, 852), ('volley', 852, 876), ('smoke', 876, 912), ('drumB', 912, 924), ('card3', 924, 954), ('guards', 954, 978), ('sticks', 978, 1002), ('crack', 1002, 1020), ('breach', 1020, 1092),
 ('legends', 1092, 1233), ('banner', 1233, 1263), ('army', 1263, 1299), ('card4', 1299, 1341), ('title', 1341, 1419), ('cta', 1419, 1467), ('studio', 1467, 1505), ('end', 1505, 1512)]
END = 1512
AT = {n: (a, b) for n, a, b in SEG}
LEN = (29, 26, 24, 22, 21, 19)      # the six strokes: 1.2, 1.1, 1.0, 0.9, 0.9, 0.8 s
HIT = [1092 + sum(LEN[:k]) for k in range(6)]
# spoken lines: file of say.py, picture of the first sound
SAY = [(0, 66), (1, 228), (2, 281), (3, 388), (4, 596), (5, 790), (6, 874), (7, 938), (8, 984), (9, 1363)]
# strokes of the great drum that are seen
SEEN = dict(night=(150, 198.5), flash=(810, 912), boom=1020, hits=HIT, studio=1467)
