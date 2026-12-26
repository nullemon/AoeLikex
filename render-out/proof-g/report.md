# GPU proof: processor vs OptiX vs CUDA

Laptop: NVIDIA GeForce RTX 4060 Laptop GPU (8 GB, driver 610.74), Windows 11.
Software: Python 3.13.17, bpy 5.3.1, numpy 2.5.3, scipy 1.18.1, shapely 2.2.0, pillow 13.0.0
(13.0.0.post1 from farm.sh has no Windows wheel), OpenEXR 3.5.5, fonttools 4.69.1.

The tools and job lines are unchanged. Jobs ran in Git Bash with `python3` pointing at the venv.
The GPU is chosen from outside the repository: a start-up module in the venv (`aoi_gpu.py`, loaded by a `.pth`)
that, only when `AOI_DEVICE=OPTIX|CUDA` is set, wraps `bpy.ops.render.render` and sets
`scene.cycles.device = 'GPU'` plus the Cycles compute device right before each render
(the tools call `read_factory_settings`, which resets preferences). Samples, resolution, denoising, bounces,
seeds and threads stay as the tools set them.

Jobs:

    python3 tools/blender/heroes.py <out>/hambirrao hambirrao:1
    SAMPLES=24 python3 tools/blender/siegeworks.py <out>/ponda1 ditch_n

## Times (one job at a time)

| job | processor | OptiX | CUDA |
|---|---|---|---|
| hambirrao (35 frames, 105 renders) | 242.4 s | 281.8 s * | 143.5 s |
| ponda1 ditch_n | 85.2 s | 10.7 s | 10.1 s |

\* The first OptiX render in this session made the driver compile the OptiX kernels: a one-time gap of about 130 s
after the first picture. After that, OptiX renders kept pace with CUDA (later frames took the same time as in the CUDA run).
The driver keeps the compiled kernels, so later OptiX runs should not pay this again.
hambirrao is mostly Python work (building and posing the figure for each frame), so the GPU cuts it by only about 40%;
ponda1 (24 samples, one processor thread as the tool sets it) is 8x faster.

## Pixel comparison against the processor

hambirrao: 35 frames of 640x560. Colour is compared where the pixel is drawn in both pictures; the outline is the
tool's hard pixel mask (0/1); shadow (0..2) is scaled by 127.5 to 0..255.
ponda1: the finished 75-colour sprite PNG; colour where opaque in both; outline = alpha > 0.

| | hambirrao OptiX | hambirrao CUDA | ponda1 OptiX | ponda1 CUDA |
|---|---|---|---|---|
| drawn pixels compared | 185,952 | 185,951 | 14,376 | 14,375 |
| colour pixels differing > 8/255 | 211 (0.11%) | 241 (0.13%) | 153 (1.06%) | 126 (0.88%) |
| largest colour difference | 61.9 | 49.9 | 25 | 24 |
| shadow/alpha pixels differing > 8 | 32 shadow | 26 shadow | 0 alpha | 1 alpha |
| largest shadow/alpha difference | 71.5 | 95.5 | 0 | 255 (that one pixel) |
| outline pixels differing | 5 (one each in 5 of 35 frames) | 6 (one each in 6 frames) | **0, identical** | 1, at x=228 y=51 |
| ditch_n.json | | | identical | identical |

Not bit-identical: GPU and processor Cycles do the same sampling with slightly different floating-point arithmetic,
and at 8-24 samples that moves a few noisy pixels. In ponda1 those small shifts sometimes land on a neighbouring
palette colour (hence ~1% of pixels, at most 25/255). Outlines differ by at most one pixel per picture.
See `sheet_4x.png`: processor | OptiX | CUDA | the largest difference (as seen) x8, all enlarged 4x.

## Heat

Graphics card 49-57 °C, at most 31 W, during all six jobs (sampled every 4 s with nvidia-smi).
The GPU fan speed is not reported, and Windows on this laptop reports no processor temperature.
Processor load stayed at 10-33%; the clock stayed at 118-187% of base (no sign of throttling).

## Files

`cpu/`, `optix/`, `cuda/` each hold `hambirrao/hambirrao_1.npz` and `ponda1/ditch_n.png` + `.json`;
`compare.json` has the numbers above; `sheet_4x.png` is the side-by-side sheet.
