# The crowd of the trailer scenes, made ready on a new Linux machine.   . tools/film/drum/v8/setup/setup.sh <work folder>      (from the top of the repository; about 15 minutes the first time)
W=$(realpath -m "$1"); R=$(pwd); mkdir -p $W/tmp; [ -d $W/V ] || python3 -m venv $W/V; $W/V/bin/pip -q install bpy==5.3.1 numpy scipy opencv-python-headless pillow 2>&1 | grep -i error
export SCENE2=$R/tools/film/drum/v8/setup HERO_TMP=$W/tmp HERO_GPU=0 HERO_THREADS=2 OPENCV_IO_ENABLE_OPENEXR=1 PY=$W/V/bin/python PYTHONPATH=$R/tools/blender OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[ -e $W/tmp/host.npz ] || { cd $R/tools/film/drum; $PY -c "
import os, opening_elephant as OE, opening_horse as HO; T=os.environ['HERO_TMP']; OE.shape(.03,T); HO.shape(.010,T); print('shapes')"
for p in foot horse0 horse1 horse2 horse3 bull0 bull1; do [ -e $HERO_TMP/host_$p.npz ] || $PY host.py $p; done
$PY -c "
import numpy as np,os; T=os.environ['HERO_TMP']; A={}
for p in 'foot horse0 horse1 horse2 horse3 bull0 bull1'.split(): A.update(np.load(f'{T}/host_{p}.npz'))
np.savez(T+'/host.npz',**A); print('host ready')"; cd $R; }
