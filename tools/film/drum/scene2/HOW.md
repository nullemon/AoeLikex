# Scene 2 of The Drum: gunman (2a) and young rider with his horse (2b)
Run with a tmp folder of your own (`HERO_TMP`). `HERO_GPU=0` uses the processor only.
- Gunman: `stage1.py blower`, `stage2.py blower`, then `EMBER=.05 dawn.py face 1920 96 out.png`
- Rider: `stage1.py rider`, `stage2.py rider`; horse once: `horse_full.py .0019`; then `dawn2.py both 1920 96 out.png`
- Poses: `blow.py` (gunman), `stand.py` (rider); run alone they give clay pictures. The horse's shape is in `horse.py`.
- `base/` is the one of `tools/film/men`.

## Turban without the loose end
`fabric.py`, function `turban()`: the last piece ('fan') is only made if `cfg.get('fan',True)`. In `men.py` set `turban=dict(fan=False, ...)` for the man. Nothing else is needed. With `fan=True` one gets a softer end than before, but it still pokes through the rolls: not good enough yet.
