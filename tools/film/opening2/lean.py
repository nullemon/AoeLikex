"""How the young rider of shot 6 sits and holds his blade: one place for act6.py (his body and clothes) and shot6.py (the blade itself)."""
import os, numpy as np, seat as ST
ST.LEAN = float(os.environ.get('LEAN', 20)); _r = ST.right
def right(t):
    """shoulder and hand are farther ahead now; the blade stands steeper, so that the wrist stays straight"""
    g, d = _r(t); q = ST.sword(t); d = d / np.linalg.norm(d) + ST.V3(-.10, 0, .95) * q; return g + ST.V3(.17 + .11 * q, .02 * q, -.05 + .09 * q), d / np.linalg.norm(d)
ST.right = right
