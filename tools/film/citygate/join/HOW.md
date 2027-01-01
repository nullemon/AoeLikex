# From the pictures to the film
These three are kept as they were used, with the paths of that machine (`S`, `SRC`, `P`): set them first.
- `gatejoin.py`: gate pictures with fade-in (0-11) and melt into the elephant (174-203). The elephant is taken from `assets/film/intro.mp4` of commit adc97fe5de17 (from 12 s), the film this shot was cut from.
- `encode.py <folder>`: writes anew only 0 to 10 s and 14.08 to 21.25 s; every other picture and the sound are copied bit for bit.
- `prove.py <film>`: every picture against the old film.
