#!/bin/bash
# films one shot in N parts at the same time and joins them: shoot.sh 1_elephants 13.4 3 OUT      (not for shots with rain: there film.cjs alone)
set -e; cd "$(dirname "$0")"; n=$1; s=$2; k=$3; o=$4; L=$o/$n.list; : > $L
for ((i=0;i<k;i++)); do a=$(python3 -c "print(round(round($s*30*$i/$k)/30,6))"); b=$(python3 -c "print(round(round($s*30*($i+1)/$k)/30,6))"); d=$o/part$i; mkdir -p $d; rm -f $d/$n*.mp4; node film.cjs $n --from $a --to $b --nosound --out $d > $d/$n.log 2>&1 & done; wait
for ((i=0;i<k;i++)); do echo "file '$(ls $o/part$i/$n*.mp4)'" >> $L; done
ffmpeg -v error -y -f concat -safe 0 -i $L -c copy $o/$n.mp4; ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $o/$n.mp4
