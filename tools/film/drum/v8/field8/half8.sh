# Centuries 2 and 3 on a second machine: bake, draw, lay together.   From the top of the repository:   bash tools/film/drum/v8/field8/half8.sh <work folder>
# It may be stopped and started again: what exists is skipped. The pictures at the edges of 1 and 4 are needed for the wave.
. tools/film/drum/v8/setup/setup.sh "$1"; W=$(realpath "$1"); unset HERO_THREADS OMP_NUM_THREADS OPENBLAS_NUM_THREADS; $PY -m pip -q install OpenEXR; R=$(pwd); cd $R/tools/film/drum/v8/field8; O=$W/r; mkdir -p $O
$PY cast8.py || exit 1; for c in 1 2 3 4; do [ -e $HERO_TMP/cmd$c.blend ] || $PY cmd8.py make $c; done; echo "BAKED $(date +%H:%M)"
lands(){ for c in 2 3 1 4; do [ -e $O/land$c.exr ] || $PY draw8.py land $c 1920 36 $O; done; echo "LANDS $(date +%H:%M)"; $PY puff8.py 0 41; echo "CLOUDS $(date +%H:%M)"; }
some(){ $PY draw8.py people $1 $2 $3 1920 7 $O; $PY draw8.py shade $1 $2 $3 1680 6 $O 2; $PY cmd8.py draw $1 $2 $3 1920 12 $O 2; echo "DRAWN $1 $2 $3 $(date +%H:%M)"; }
lands > $W/lands.log 2>&1 &
some 2 0 84; some 1 60 84; some 3 0 84; some 4 0 12; wait
D=$R/docs/trailers/drum/v8; $PY comp8.py clip $O 2 -12 83 $D/b2_elephants.mp4; $PY comp8.py clip $O 3 -12 83 $D/b3_riders.mp4; echo "ALL DONE $(date +%H:%M)"
