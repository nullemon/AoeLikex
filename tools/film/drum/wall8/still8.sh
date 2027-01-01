#!/bin/bash
# still8.sh out frames : whole size on the card, one picture at a time, between the pictures of the queue
R=C:/Users/Admin/AgeOfIndiaWork; cd /c/Users/Admin/AgeOfIndiaWork/order30/wall8; unset CPU PART GRASS; export PYTHONHASHSEED=0 PYTHONUTF8=1 PYTHONWARNINGS=ignore ROOT=$R/order25 BL=$R/order30/wall8/bl/tools/blender CAST=$R/order25/cast2 HERO_TMP=$R/order26/work MEN8=$R/order26/men/scripts CARDLOCK=$R/order30/workm/card.lock OMP_NUM_THREADS=3 W=1920 H=1080 SAMPLES=${SAMPLES:-48}
nice -n 5 "/c/Users/Admin/Downloads/Age of India/.venv-bpy/Scripts/python.exe" film_wall.py draw $R/order30/wall8/$1 wall $2 </dev/null
