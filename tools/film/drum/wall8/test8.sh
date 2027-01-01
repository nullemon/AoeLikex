#!/bin/bash
# test8.sh out frames width height samples : small pictures on the processor
R=C:/Users/Admin/AgeOfIndiaWork; cd /c/Users/Admin/AgeOfIndiaWork/order30/wall8; export PYTHONHASHSEED=0 PYTHONUTF8=1 PYTHONWARNINGS=ignore ROOT=$R/order25 BL=$R/order30/wall8/bl/tools/blender CAST=$R/order25/cast2 HERO_TMP=$R/order26/work MEN8=$R/order26/men/scripts CPU=${CPU-5} OMP_NUM_THREADS=3 W=$3 H=$4 SAMPLES=$5; [ -z "$CPU" ] && unset CPU
nice -n 10 "/c/Users/Admin/Downloads/Age of India/.venv-bpy/Scripts/python.exe" film_wall.py draw $R/order30/wall8/$1 wall $2 </dev/null
