"""the narrator of version 2: every phrase by itself, so that the drums have their place between. python say.py <folder with the Kokoro files> out_folder"""
import sys, os, numpy as np, json
R = os.environ.get('ROOT', '.'); sys.path.insert(0, R + '/tools/voice')
import tell as T
V = dict(T.VOICES['storyteller']); V.update(speed=.84, throat=.865)
L = dict(a1='For over two thousand years,', a2='empires rose in gold.', b='Then came the invaders.', c1='Kings clashed for every fort,', c2='every border,', c3='every throne.', d1='When the war drums wake,', d2='steel alone will not win the field.',
 e1='Command the armies of history.', e2='Outthink every rival.', e3='Shatter their walls.', f1='Rewrite the fate of a continent.', f2='Legends of India.')
t = T.Teller(sys.argv[1], V); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = {}
for k, s in L.items():
    sp = V['speed'] * {'b': .92, 'f2': .86, 'e3': .96, 'a1': .95}.get(k, 1); y = t.line(s, sp); y = y / np.sqrt((y[np.abs(y) > .01] ** 2).mean()) * .1; y = T.finish(np.concatenate([np.zeros(960), y, np.zeros(9600)]), V['throat'])
    hz, db = zip(*V['tone_db']); y = T.fftconvolve(y, T.firwin2(1025, [0, *hz], 10 ** (np.array([db[0], *db]) / 20), fs=T.SR), 'same'); y = T.level(y, -18)
    np.save(f'{out}/{k}.npy', y.astype('f4')); e = np.flatnonzero(np.abs(y) > .03); D[k] = (round(e[0] / T.SR, 2), round(e[-1] / T.SR, 2), round(len(y) / T.SR, 2)); print(k, s, D[k], flush=True)
json.dump(D, open(out + '/len.json', 'w'))
