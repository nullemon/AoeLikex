#!/bin/bash
# films shots one after the other into docs/trailers/drum/v8 and lays a sheet of nine pictures beside each: clip.sh a7_ashoka a7_krishna ...
H=$(cd "$(dirname "$0")"; pwd); D=$(cd $H/../../../..; pwd)/docs/trailers/drum/v8; T=${T:-/tmp/v8film}; mkdir -p $T $D
sheet() { n=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $D/$1.mp4); ffmpeg -v error -y -i $D/$1.mp4 -vf "select='not(mod(n,$(( (n + 7) / 8 ))))+eq(n,$((n-1)))',scale=960:-2,tile=3x3" -vsync 0 -frames:v 1 -q:v 4 $D/$1.jpg; echo "$1 $n pictures"; }
for s in "$@"; do node $H/film24.cjs $s --out $T > $T/$s.log 2>&1 && cp $T/$s.mp4 $D/ && sheet $s || tail -3 $T/$s.log; done
