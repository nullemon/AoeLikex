# Scene 8, the giant: drawing single pictures on a machine without a card

120 pictures, film pictures 740 to 859. **File number = film picture - 740** (0000.png to 0119.png). Blows at files 20, 42 and 62 (count 21, 43, 63).

## What is here

`tools/film/drum/giant-data/giant8.tar.00` to `.07`: one tar of 681 MB in eight parts (none over 90 MB). It holds everything: scripts, stones, the elephant's movement, the eight men, the riders, the armour. `giant8.sha256` checks it.
The scripts also lie readable in `tools/film/drum/wall8`; **for drawing use only those in the tar**, they belong together.
Base body, rig and the two skin pictures are from MakeHuman/MPFB (CC0). No fonts, no sound, nothing else in it.
The big movement files are rounded to 0.06 mm so that they pack better; so do not mix pictures of the laptop with pictures from this pack.

## Versions

Python 3.13, `bpy` 5.3.1, `numpy` 2.5.3, `scipy` 1.18.1. (`pillow` only for looking.)

```
python3.13 -m venv v && v/bin/pip install bpy==5.3.1 numpy==2.5.3 scipy==1.18.1
```
If pip does not find bpy, it is on Blender's own index: `--extra-index-url https://download.blender.org/pypi/`. On a bare Linux bpy may ask for system libraries such as libxi6, libxxf86vm1, libxfixes3, libxrender1, libgl1, libsm6, libxkbcommon0.

## Draw

```
cat tools/film/drum/giant-data/giant8.tar.0* > giant8.tar
sha256sum -c tools/film/drum/giant-data/giant8.sha256
tar xf giant8.tar
cp tools/film/drum/giant-data/armour.py giant/wall8/armour.py      # MUST: lining of the trunk armour ends at the gold edge
cp tools/film/drum/giant-data/stones8n.npz giant/wall8/stones8n.npz      # MUST: newer stones (no saw teeth on the edges); sha256 9c52e35d44aff4d1...
PY=$PWD/v/bin/python THREADS=4 SAMPLES=48 bash giant/draw.sh out 38,42,46
```
Result: `out/wall/0038.png` and so on, 1920x1080. Pictures that exist are skipped; one that is being drawn is called `.part.png` until it is finished.
`draw.sh` switches to the processor by itself (the switch of this scene is `CPU=<threads>`; HERO_GPU=0 is set too, for the men's scripts). Test quickly with `W=480 H=270`.
The seed depends only on the picture number, so a picture is the same whoever draws it, with the same samples and version. PYTHONHASHSEED=0 is set.
One picture after the other in one program works. **Run only one program on a 16 GB machine.**

## Samples, time, memory

- Denoiser on (OpenImageDenoise). **48 samples advised.** 48 against 64 was compared closely in scene 6b, not in this scene; 32 is not compared here yet. All 120 must have the same number.
- Memory while building and drawing: 8 to 11 GB for a whole picture, measured on the laptop under Windows. Tight on 16 GB; try one picture of the middle first (file 70: most stones, men, dust and smoke).
- Laptop: building 75 to 105 s, processor only. Picture 119 at 48 samples on the card (RTX 4060 Laptop, 8 GB): 262 s in all, 163 s of it drawing, including some waiting for three other programs on the same card.
- Processor only at 1920x1080 is **not measured**.

## Checked

The grey movement clip (docs/trailers/drum/stills/scene8-giant-grey.mp4) passed the separate check. The saw-tooth slab and the comb lines under the trunk armour seen in picture 119 are mended by the two files above. The smear at the left legs in 119 is a falling stone in motion blur.
