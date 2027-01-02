"""Version 3 of "The Drum": the whole plan in one place. Pictures count from 0, 24 a second; a beat is 12 pictures."""
import os
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../../..'); K = ROOT + '/docs/trailers/drum/kit/'; M = ROOT + '/docs/film/intro-mend/'
WG = 'colorbalance=rs=.02:bs=-.03:rm=.03:bm=-.05:rh=.03:bh=-.06,'
B = 12; END = 1956
SRC = dict(D=(K + '01.mp4', 0, 262, ''), C=(M + 'gate-whole-clouds.mp4', 0, 204, WG), E=(K + 'E.mp4', 0, 96, WG), N=(M + 'intro-new.mp4', 720, 128, ''), S=(M + 'intro-new.mp4', 290, 124, ''), A=(K + '03m.mp4', 0, 104, ''), W=(K + '04w.mp4', 0, 48, ''),
 G=(K + '05w.mp4', 0, 72, ''), U=(K + '06.mp4', 0, 96, ''), V=(K + '07n.mp4', 0, 72, ''), R=(K + '08m.mp4', 0, 44, ''), L=(K + '09.mp4', 0, 120, ''), Q=(K + '11m.mp4', 0, 36, ''), F=(K + '12.mp4', 0, 36, ''), T=(K + '13-without-letters.mp4', 0, 168, ''))
# (first picture in the film, one after the last, scene, its first picture) ; None = black
CUT = [(0, 78, None, 0), (78, 206, 'D', 134), (206, 408, 'C', 0), (408, 492, 'E', 0), (492, 608, 'N', 0), (608, 724, 'S', 0), (724, 828, 'A', 0),
 (828, 864, 'G', 0), (864, 894, 'W', 0), (894, 918, 'G', 36), (918, 936, 'W', 30), (936, 996, 'U', 2), (996, 1068, 'V', 0), (1068, 1112, 'R', 0), (1112, 1232, 'L', 0), (1232, 1268, 'F', 0)]
# as the game calls them: a small line, the name, the year of a battle in the game (js/campaigns.js). Shivaji was crowned in 1674, so he is no "Chhatrapati" in 1659
NAMES = [('KING', 'PORUS', '326 BCE'), ('SAMRAT', 'ASHOKA', 'ABOUT 261 BCE'), ('SAMRAT', 'SAMUDRAGUPTA', 'ABOUT 350 CE'), ('RANI', 'NAIKI DEVI', '1178 CE'), ('EMPEROR', 'KRISHNADEVARAYA', '1520 CE'), ('MAHARANA', 'PRATAP', '1576 CE'), ('', 'SHIVAJI MAHARAJ', '1659 CE'), ('PESHWA', 'BAJIRAO', '1737 CE')]
N0, NL = 1268, 36      # the names: one on each stroke, three beats long
# never two flags one after the other (the owner): the flag on the wall stands before the names, the last stroke of the drum before the land. After the near silence the beat starts anew at 1232
CUT += [(1556, 1592, 'Q', 0), (1592, 1760, 'T', 0), (1760, END, None, 0)]; SKY = 1640
STROKE = dict(night=(132, 180.7), gate=240, city=324, flash=684, charge=828, guns=(960, 1008), sun=1092, wall=(1132, 1154, 1176), flag=1232, last=1556, land=1592, sky=SKY, title=1784)
# changes between the scenes: first picture, one after the last, finished file or None (drawn in picture.py)
CHANGE = dict(T1=(190, 222, 'T1'), T2=(390, 428, None), T3=(470, 508, 'T3'), T4=(604, 620, None), T5=(706, 746, None), T9=(978, 1012, None), T10=(1058, 1080, 'T10'), T11=(1103, 1128, 'T11'), T12=(1210, 1249, 'T12'))
