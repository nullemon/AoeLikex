#!/bin/bash
# draw.sh <out folder> <file numbers, e.g. 38,42,46>   one giant picture after the other, processor only. file number = picture of the film - 740 (0..119)
# PY=python with bpy 5.3.1   THREADS=4   SAMPLES=48   W=1920 H=1080   SEED is fixed in film_wall.py
G="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; command -v cygpath >/dev/null && G="$(cygpath -m "$G")"; mkdir -p "$1"; O="$(cd "$1" && pwd)"; command -v cygpath >/dev/null && O="$(cygpath -m "$O")"
unset PART GRASS STONES GIANT HILL EXPOSURE FILL CARDLOCK; export PYTHONHASHSEED=0 PYTHONUTF8=1 PYTHONWARNINGS=ignore HERO_GPU=0 CPU=${THREADS:-$(nproc)} OMP_NUM_THREADS=3 BL="$G/bl/tools/blender" PYTHONPATH="$G/bl/tools/blender" CAST="$G/cast2" HERO_TMP="$G/work" MEN8="$G/men/scripts" ROOT="$G" W=${W:-1920} H=${H:-1080} SAMPLES=${SAMPLES:-48}
F=""; for n in ${2//,/ }; do F="$F,$((10#$n-12))"; done
cd "$G/wall8" && "${PY:-python3}" film_wall.py draw "$O" wall "${F#,}" </dev/null
