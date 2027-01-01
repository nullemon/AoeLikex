#!/bin/bash
# ./sheet.sh s02 [start] [x y w h: the corner and the size]: 12 pictures in a row, every third, cut out at full size, to look for faults in the movement
cd "$(dirname "$0")/out"; S=${2:-0}; C=""; [ -n "$3" ] && C="crop=$5:$6:$3:$4,"
ffmpeg -v error -y -ss $S -i ${D:-.}/$1.mp4 -vf "${C}select=not(mod(n\,${N:-3})),scale=${W:-480}:-1,tile=4x3" -frames:v 1 -q:v 3 sheet_$1.jpg
