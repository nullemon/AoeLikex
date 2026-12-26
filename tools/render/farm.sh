#!/bin/bash
# Renders one list of jobs on a computer of its own and saves every finished picture at once to its own branch.
# Usage: tools/render/farm.sh a..f      (safe to stop and start again: finished jobs are skipped)
# DRY=1: nothing is committed or pushed. WORKERS=3: how many jobs run side by side. ONLY=n: only the first n jobs.
cd "$(dirname "$0")/../.." || exit 1
L=$1; LIST=tools/render/$L.txt; OUT=render-out; DONE=$OUT/done-$L.txt; FAIL=$OUT/failed-$L.txt; T=$(mktemp -d); B=claude/render-$L
[ -f "$LIST" ] || { echo "no list $LIST"; exit 1; }
if [ -z "$DRY" ]; then [ "$(git branch --show-current)" = "$B" ] || { echo "must run on branch $B"; exit 1; }; fi
python3 -c 'import bpy, scipy, shapely, PIL, numpy' 2>/dev/null || pip install -q bpy==5.3.1 numpy==2.5.3 pillow==13.0.0.post1 scipy==1.18.1 shapely==2.2.0 fonttools OpenEXR || pip install -q bpy==5.3.1 numpy pillow scipy shapely fonttools OpenEXR
python3 -c 'import bpy; print("blender", bpy.app.version_string)' || exit 1
mkdir -p $OUT; touch $DONE $FAIL; head -n "${ONLY:-9999}" "$LIST" | grep -vxFf $DONE > $T/jobs; echo "$(wc -l < $T/jobs) jobs to do"
save() { # one at a time: commit what this job made, push with patience
  flock $T/git bash -c '
    git add -f '"$OUT"' ":!'"$OUT"'/**/_px*" && git commit -qm "Rendered: '"$L"' $(wc -l < '"$DONE"') jobs done" >/dev/null || exit 0
    for w in 2 5 15 30 60; do git push -q -u origin HEAD:'"$B"' && exit 0; sleep $w; done; echo "push failed, the next one will carry it"'
}
work() {
  while :; do
    j=$(flock $T/lock sh -c "head -1 $T/jobs; sed -i 1d $T/jobs"); [ -z "$j" ] && break
    s=$(date +%s); timeout 5400 sh -c "$j" > $T/log.$1 2>&1; c=$?; echo "$(date +%T) exit $c $(($(date +%s) - s)) s  $j"
    if [ $c = 0 ]; then echo "$j" >> $DONE; else { echo "exit $c  $j"; tail -4 $T/log.$1; } >> $FAIL; fi
    [ -z "$DRY" ] && save
  done
}
for d in $(grep -o 'render-out/[^ ]*' "$LIST" | sort -u | grep -vE "[.](log|png|jpg|json|txt|mp4)$"); do mkdir -p $d; done
for k in $(seq "${WORKERS:-3}"); do work $k & done; wait
echo "LIST $L FINISHED: $(wc -l < $DONE) done, $(grep -c '^exit' $FAIL) failures noted"
