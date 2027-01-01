"""python fine_dust.py <giant>/wall8/film_wall.py     scene 8: the dust of the breaking stones as many fine grains instead of round balls (files 42 and later). Changes nothing else; safe to run twice."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf8').read(); a = "        L.append(tuple(np.concatenate(e) for e in (tq, q, vq, mq)))\n"
b = a + """        if os.environ.get('FINE', '1') != '0':      # 1 January 2027: every speck of a stone's dust becomes many fine grains (same mass in all), so that no speck stands in the air as a round ball; its own random numbers
            gd = np.random.RandomState(4127); t_, p_, v_, m_ = L[-1]; K_ = 70; n_ = len(t_) * K_; own = np.repeat(gd.gamma(2., .5, len(t_)), K_)[:, None]; w_ = gd.gamma(.7, 1., n_); w_ *= K_ / np.repeat(w_.reshape(-1, K_).sum(1), K_)
            L[-1] = (np.repeat(t_, K_) + gd.exponential(.035, n_) - .035, np.repeat(p_, K_, 0) + gd.normal(size=(n_, 3)) * (.07 + .10 * own), np.repeat(v_, K_, 0) * gd.uniform(.55, 1.25, (n_, 1)) + gd.normal(size=(n_, 3)) * .75 * own, np.repeat(m_, K_) / K_ * w_)
"""
if "RandomState(4127)" in s: print('already there')
else:
    assert s.count(a) == 1, 'another film_wall.py'
    open(p, 'w', encoding='utf8', newline='\n').write(s.replace(a, b)); print('done')
