"""Version 7, the long trailer: the whole plan in one table. Pictures count from 0, 24 a second; a beat is 12 pictures and every cut stands on half a beat (42 + 6 k).
From picture 1026 on it is version 1 without any change: wall, white dust, flag, drum, land, name."""
SEG = [('wall', 0, 42), ('black', 42, 54), ('night', 54, 150), ('gate', 150, 216), ('petals', 216, 264), ('conch', 264, 324), ('storm', 324, 366), ('ridge', 366, 402), ('card1', 402, 444), ('dawn', 444, 504), ('map', 504, 588),
 ('ele', 588, 612), ('eye', 612, 630), ('cav', 630, 654), ('drumA', 654, 666), ('card2', 666, 690), ('gun', 690, 708), ('volley', 708, 732), ('smoke', 732, 768), ('fa', 768, 774), ('fb', 774, 780), ('fc', 780, 786), ('fd', 786, 792), ('drumB', 792, 804), ('card3', 804, 828),
 ('legends', 828, 984), ('sticks', 984, 1008), ('crack', 1008, 1026), ('one', 1026, 1290), ('cta', 1290, 1350), ('studio', 1350, 1388), ('end', 1388, 1398)]
END = 1398; AT = {n: (a, b) for n, a, b in SEG}
LEN = (36, 30, 24, 24, 24, 18); HIT = [828 + sum(LEN[:k]) for k in range(6)]      # the six strokes
ONE = 1234 - 1026      # version 1 = this film + 208
SAY = [(0, 62), (1, 112), (2, 172), (3, 302), (4, 458), (5, 512), (6, 554), (7, 688), (8, 709), (9, 986), (10, 1097), (11, 1200), (12, 1302)]      # line of voices.py, picture of its first sound
WORDS = ['You hear that drum?', 'That means war!', 'Build your city!', 'They are coming!', 'Raise your army!', 'Sixteen legends!', 'Sixty-nine battles!', 'Take aim!', 'Fire!', 'Bring it down!', 'Your turn.', 'Legends of India.', 'Wishlist now!']
