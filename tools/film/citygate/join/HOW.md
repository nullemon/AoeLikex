# From the pictures to the film
These three are kept as they were used, with the paths of that machine (`S`, `SRC`, `P`): set them first.
- `gatejoin.py`: gate pictures with fade-in (0-11) and melt into the elephant (174-203). The elephant is taken from `assets/film/intro.mp4` of commit adc97fe5de17 (from 12 s), the film this shot was cut from.
- `build.py <film>`: the whole intro; every scene is one input, a scene that is not whole keeps its old pictures. Uses `gatejoin.py` and `encode.py` (writes anew only the changed seconds, copies the rest and the sound bit for bit).
- `prove.py <film>`: every picture against the old film.
- `odd.py <film>`: finds light that flashes for a single picture, also in a part of it.
