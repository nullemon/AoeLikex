"""The four other openings of trailer 8, one after the other, each ends with the title. 24 pictures a second, a beat is 12. Rows as in cut8.py."""
NAME = 't8o'
me = lambda *q: [('me', k, d) for k, d in q]
def title(k): return [(f'title{k}', 66, None, 0, [], [0]), (f'end{k}', 18, None, 0, [], [])]
ROWS = [
 # 2: your enemy has ten thousand soldiers
 ('p2a', 108, 'a9_haldighati', 12, me(('your_enemy_has_ten_thousand_soldiers', 12), ('you_have_three_thousand', 96)), []), ('p2b', 36, 'a6_6', 12, [], []), ('hush2', 36, None, 0, me(('whats_your_move', 8)), []), *title(2),
 # 3: before gunpowder, there were elephants
 ('p3a', 54, 'a6_6', 6, me(('before_gunpowder_there_were_elephants', 2)), [18]), ('p3b', 60, 'a7_krishna', 12, me(('before_cannons_there_were_kings', 4)), [0]), ('p3c', 96, 'c3_charge', 36, me(('and_for_two_thousand_years_they_fought_f', 4)), [0]), *title(3),
 # 4: you have read about their victories
 ('p4a', 48, 'a7_pratap', 12, me(('youve_read_about_their_victories', 5)), [0]), ('p4b', 48, 'a7_shivaji', 12, me(('youve_studied_their_mistakes', 5)), [0]), ('p4c', 96, 'a8_play', 36, me(('now_lets_see_if_you_can_do_better', 30)), [0]), *title(4),
 # 5: it begins with a villager
 ('p5a', 78, 'a1_tree', 12, me(('it_begins_with_a_villager', 6), ('a_tree', 60)), []), ('p5b', 42, 'a2_stone', 20, me(('a_pile_of_stone', 6)), []), ('p5c', 132, 'a5_grow', 12, me(('and_an_ambition_to_conquer_everything', 10)), [0, 48, 96]), *title(5)]
SEG, SAY, STROKE, CLIPS, at = [], [], [], {}, {}; t = 0
for n, L, c, f0, say, st in ROWS:
    SEG.append((n, t, t + L)); at[n] = t; SAY += [(w, k, t + d) for w, k, d in say]; STROKE += [t + d for d in st]
    if c: CLIPS[n] = (c, f0)
    t += L
END = t; CLICK = []; HIT = []; LAST = 0; NAMES = []; RULER = {}; S6 = 60
if __name__ == '__main__':
    import json, sys; S = sys.argv[1]; print('END', END, END / 24, {k: at[k] / 24 for k in ('p2a', 'p3a', 'p4a', 'p5a')})
    A = [(k, f, f + json.load(open(f'{S}/{w}/{k}.json'))['sec'] * 24) for w, k, f in SAY]
    for a, b in zip(A, A[1:] + [('', END, 0)]): print('%-44s %5d %7.1f gap %6.1f %s' % (*a, b[1] - a[2], '<<<' if b[1] - a[2] < 4 else ''))
