"""The whole picture with the new man; everything behind him gets the same random numbers as behind the old one."""
import sys, copy, runpy, importlib.util; sys.path.insert(0, 'tools/blender')
import story_chandbibi as new
sp_ = importlib.util.spec_from_file_location('old', 'old_script.py'); old = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(old)
import numpy as np
def gens(s):
    seen, out, todo = set(), [], [('s', s)]
    while todo:
        n, o = todo.pop()
        if id(o) in seen: continue
        seen.add(id(o))
        if isinstance(o, np.random.RandomState): out.append((n, o)); continue
        if hasattr(o, '__dict__') and not callable(o): todo += [(n + '.' + k, v) for k, v in vars(o).items()]
    return dict(out)
drawn = new.listener
def listener(s):
    t = copy.deepcopy(s); old.listener(t, (1260, 1384), .84); G = {k: v.get_state() for k, v in gens(t).items()}; drawn(s); mine = gens(s); assert set(mine) == set(G), (set(mine), set(G))
    for k, v in mine.items(): v.set_state(G[k])
    for k in vars(t.B):
        if isinstance(getattr(t.B, k), (int, float)) and getattr(t.B, k) != getattr(s.B, k): print('differs', k, getattr(t.B, k), getattr(s.B, k)); setattr(s.B, k, getattr(t.B, k))
    print('generators', list(G))
new.listener = listener; new.ahmednagar_story_3('b')
