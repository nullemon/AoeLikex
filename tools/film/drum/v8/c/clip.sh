#!/bin/bash
# finished pictures -> clip and contact sheet.   clip.sh <name> <folder of NNNN.png, numbered from 0000>     (python with cv2 in $PY)
set -e; o=$(git rev-parse --show-toplevel)/docs/trailers/drum/v8; mkdir -p $o; n=$(ls $2/[0-9]*.png | wc -l)
ffmpeg -v error -y -framerate 24 -i $2/%04d.png -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart -an $o/$1.mp4
ffmpeg -v error -y -framerate 24 -i $2/%04d.png -vf "select='not(mod(n,$(( (n+15)/16 ))))',scale=480:-1,tile=4x4" -frames:v 1 -q:v 3 $o/$1.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,color_space:format=duration,size -of compact $o/$1.mp4
