"""The standing elephant of scene 4, once (about three minutes): HERO_TMP/bull4.npz.   python prep4.py"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import scene4; b = scene4.make_bull(); print('pictures', len(b.rec))
