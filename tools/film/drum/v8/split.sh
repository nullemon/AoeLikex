#!/bin/bash
# a4 and a5 are one take (a5_grow.js, filmed with --png): split.sh <folder of the pictures> <docs/trailers/drum/v8>. a4_dawn = seconds -5.5 to 0.5, a5_grow = -0.5 to 7.5
enc() { ffmpeg -v error -y -framerate 24 -start_number $2 -i $1/%05d.png -frames:v $3 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:v libx264 -profile:v high -preset slow -crf 10 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart $4; }
enc $1 0 144 $2/a4_dawn.mp4; enc $1 120 192 $2/a5_grow.mp4
for s in a4_dawn a5_grow; do n=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $2/$s.mp4); ffmpeg -v error -y -i $2/$s.mp4 -vf "select='not(mod(n,$(( (n+7)/8 ))))+eq(n,$((n-1)))',scale=960:-2,tile=3x3" -vsync 0 -frames:v 1 -q:v 4 $2/$s.jpg; echo $s $n; done
