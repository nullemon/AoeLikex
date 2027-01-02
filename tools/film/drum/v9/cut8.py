"""Trailer 8, "How many men does it take to build an empire?" 24 pictures a second, a beat is 12. Every row: name, length, clip, its first picture, lines (who, file, pictures after the start of the row), strokes (pictures after the start)."""
NAME = 't8'
me = lambda *q: [('me', k, d) for k, d in q]
S6 = 72      # pictures for each century of the field
ROWS = [
 ('black', 12, None, 0, [], []),
 ('a1', 72, 'a1_tree', 12, me(('how_many_men_does_it_take_to_build_an_em', 16)), []),
 ('a2', 36, 'a2_stone', 20, [], []),
 ('a3', 48, 'a3_farm', 12, [], []),
 ('a4', 84, 'a4_dawn', 48, me(('youll_start_with_a_handful', 18)), [12]),
 ('a5', 156, 'a5_grow', 12, me(('give_them_a_home', 8), ('give_them_a_purpose', 56), ('give_them_something_worth_defending', 104)), [0, 48, 96]),
 ('c1', 78, 'c1_scout', 12, me(('because_sooner_or_later', 32)), []),
 ('c2', 48, 'c2_arrow', 12, me(('someone_will_come_to_take_it', 0)), [47]),
 ('dates', 66, None, 0, [], [0, 30]),
 ('b1', S6, 'b1_bows', 12, me(('command_the_armies_of_ancient_india', 14)), [0]), ('b2', S6, 'b2_elephants', 12, [], [0]), ('b3', S6, 'b3_riders', 12, [], [0]),
 ('b4', S6, 'b4_fortress', 12, me(('raise_fortresses_that_withstand_centurie', 6)), [0]), ('b5', S6, 'b5_matchlocks', 12, [], [0]),
 ('b6', S6, 'b6_guns', 12, me(('or_bring_them_down_in_a_single_afternoon', 6)), [0]), ('b7', 36, 'b7_rise', 12, [], []),
 ('a8', 96, 'a8_play', 36, [], []),
 ('m1', 24, 'a6_1', 22, me(('every_village', 1)), [0]), ('m2', 24, 'a6_2', 20, [], [0]), ('m3', 24, 'a6_3', 14, [], [0]), ('m4', 24, 'a6_4', 16, me(('every_soldier', 1)), [0]),
 ('m5', 24, 'a6_5', 16, [], [0]), ('m6', 24, 'a6_6', 20, me(('every_decision', 1)), [0]), ('m7', 36, 'a6_7', 12, [], [0, 12]), ('m8', 24, 'a6_8', 12, me(('yours', 5)), [0]),
 ('r2', 42, 'a7_ashoka', 18, me(('these_were_the_men_who_shaped_india', 8)), [0]), ('r3', 36, 'a7_krishna', 18, [], [0]), ('r4', 36, 'a7_pratap', 18, [], [0]), ('r5', 36, 'a7_shivaji', 18, [], [0]), ('r6', 42, 'a7_bajirao', 18, [], [0]),
 ('c3', 96, 'c3_charge', 36, [], []),
 ('hush', 48, None, 0, me(('but_what_would_you_have_done_differently', 5)), []),
 ('c4', 54, 'c4_meet', 12, [], [0]),
 ('card4', 60, None, 0, [], [0, 24]),
 ('title', 84, None, 0, me(('legends_of_india', 18)), [0]),
 ('cta', 66, None, 0, me(('wishlist_now_on_steam', 14)), [0, 12]),
 ('studio', 36, None, 0, [], [0]), ('end', 12, None, 0, [], [])]
SEG, SAY, STROKE, CLIPS, at = [], [], [], {}, {}; t = 0
for n, L, c, f0, say, st in ROWS:
    SEG.append((n, t, t + L)); at[n] = t; SAY += [(w, k, t + d) for w, k, d in say]; STROKE += [t + d for d in st]
    if c: CLIPS[n] = (c, f0)
    t += L
END = t; CLICK = []; HIT = []; LAST = 0; NAMES = []
RULER = dict(r2=('r2', 'y2', 1300), r3=('r7', 'y7', 1640), r4=('r4', 'y4', 1480), r5=('r5', 'y5', 1720), r6=('r6', 'y6', 1420))
if __name__ == '__main__':
    import json, sys; S = sys.argv[1]; print('END', END, END / 24)
    A = [(k, f, f + json.load(open(f'{S}/{w}/{k}.json'))['sec'] * 24) for w, k, f in SAY]
    for a, b in zip(A, A[1:] + [('', END, 0)]): print('%-44s %5d %7.1f gap %6.1f %s' % (*a, b[1] - a[2], '<<<' if b[1] - a[2] < 4 else ''))
