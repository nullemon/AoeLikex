#!/bin/bash
# Draws and checks the trot and gallop of riders. Run from the top folder of the game; how to go on: docs/moments/gait_riders.md
#   PY=<python with bpy> bash tools/blender/gait_riders.sh draw <workfolder> <kind>...    4 at a time, about 9 min a rider; drawn sides are kept, so just start it again
#   PY=<python with bpy> bash tools/blender/gait_riders.sh land <workfolder> <kind>...    joins them, checks old pictures, films 4 at a time in the real game (slip of each), tests
# land leaves <workfolder>/land.png and land_<kind>.png to look at. Commit by hand.
export QUICK=${QUICK:-1}; set -u; JOB=$1; W=$(mkdir -p "$2"; cd "$2"; pwd); shift 2; export W PY=${PY:-python3}
if [ "$JOB" = draw ]; then
  for k in "$@"; do for d in 0 1 2 3 4 5 6 7; do echo $k:$d; done; done | (cd tools/blender; xargs -P 4 -I{} sh -c 'f=$W/$(echo {}|tr : _).npz; [ -f $f ] || $PY gaits_mounted.py $W {} > $W/{}.log 2>&1 || echo FAILED {}')
  echo DRAWN "$@"; exit
fi
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c '$PY tools/blender/gaits_mounted.py $W join:{} 2>&1 | grep -v render | tail -n 3 | cut -c1-200'
$PY tools/blender/gait_riders.py same || exit 1
$PY tools/blender/gait_riders.py $W/land.png "$@"
curl -s -o /dev/null localhost:8123/ || { python3 -m http.server 8123 >/dev/null 2>&1 & SRV=$!; sleep 1; }
while [ $# -gt 0 ]; do
  KINDS=$(echo ${@:1:4}|tr ' ' ,) timeout 300 node tools/film/gameplay2/film.cjs ../gaitfolk --png --out $W/film > $W/film.log 2>&1
  grep -o '"slip":\[[^]]*\]' $W/film.log|tail -n 1|grep -oE '"[a-z]+ [^"]*slip -?[0-9.]+%'|awk '{k=$1" "$4; v=$NF; sub("%","",v); v=v<0?-v:v; if(!(k in m)||v+0>m[k])m[k]=v+0} END{for(k in m)print k,m[k]"%"}'
  cp $W/film/gaitfolk/00040.png $W/land_${1}.png 2>/dev/null || cp $W/gaitfolk/00040.png $W/land_${1}.png; shift $(( $#<4 ? $# : 4 ))
done
for t in bigsiege.mjs ages.mjs herds.mjs memory.cjs; do timeout 300 node tools/tests/$t > $W/t_$t.log 2>&1; echo $t $?; done
[ -n "${SRV:-}" ] && kill $SRV
