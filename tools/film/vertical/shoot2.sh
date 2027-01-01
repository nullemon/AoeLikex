#!/bin/bash
# films part of a shot in two halves at the same time: shoot2.sh 5_story 6.4 15 OUT  -> OUT/5_story.mp4 begins at 6.4
set -e; cd "$(dirname "$0")"; n=$1; a=$2; z=$3; o=$4; m=$(python3 -c "print(round(($a+$z)/2*30)/30)"); i=0; : > $o/$n.list
for r in "$a $m" "$m $z"; do set -- $r; d=$o/part$i; mkdir -p $d; rm -f $d/$n*.mp4; node film.cjs $n --from $1 --to $2 --nosound --out $d > $d/$n.log 2>&1 & i=$((i+1)); done; wait
for i in 0 1; do echo "file '$(ls $o/part$i/$n*.mp4)'" >> $o/$n.list; done; ffmpeg -v error -y -f concat -safe 0 -i $o/$n.list -c copy $o/$n.mp4; ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $o/$n.mp4
