#!/bin/bash
# Draws a part of the flight through the gate:  bash tools/film/citygate/run.sh <first> <last> <out folder>
# Finished pictures are kept, so the same command goes on where it stopped. Run only ONE of these on a machine with 16 GB.
# Other values:  W=1920 SAMPLES=32 THREADS=4  GPU=1 (graphics card, OptiX)  PYTHON=python3.13
set -e
[ $# -eq 3 ] || { sed -n 2,5p "$0"; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$3"; OUT=$(cd "$3" && pwd); WORK=${WORK:-$OUT/work}; mkdir -p "$WORK/cast" "$WORK/run"
PY=${PYTHON:-python3}
if ! "$PY" -c "import bpy, scipy, PIL" 2>/dev/null; then
  [ -x "$WORK/venv/bin/python" ] || "$PY" -m venv "$WORK/venv"
  PY=$WORK/venv/bin/python; "$PY" -c "import bpy, scipy, PIL" 2>/dev/null || "$PY" -m pip -q install bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
fi
export PLAN=$WORK/plan CAST=$WORK/cast PEOPLE=${PEOPLE:-0} W=${W:-1920} SAMPLES=${SAMPLES:-32} THREADS=${THREADS:-$(nproc)} GPU=${GPU:-0} NAME=${NAME:-gate} PYTHONDONTWRITEBYTECODE=1
[ -f "$PLAN/done" ] || { "$PY" "$HERE/paving.py" "$PLAN" 545 && touch "$PLAN/done"; }          # the street: one to two minutes, the same on every machine
cd "$WORK"; A=$((10#$1)); B=$((10#$2)); left() { n=0; for k in $(seq "$A" "$B"); do [ -f "$OUT/$NAME/$(printf %04d "$k").png" ] || n=$((n+1)); done; echo $n; }
# The scene needs 10 to 13 GB. If the system stops it for lack of memory, it begins again at the first missing picture.
idle=0; last=$(left)
while [ "$last" -gt 0 ]; do
  echo "missing pictures: $last"; rm -f "$OUT/$NAME"/*.part.png
  "$PY" "$HERE/gatecity.py" draw "$OUT" "$A-$B" || echo "stopped, code $?"          # pictures <out>/gate/0000.png ...
  now=$(left); [ "$now" -lt "$last" ] && idle=0 || idle=$((idle+1)); last=$now
  [ "$idle" -lt 3 ] || { echo "three times without a new picture: see the messages above"; exit 1; }
done
echo "done: pictures $A to $B in $OUT/$NAME"
