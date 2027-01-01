#!/bin/bash
# Makes the finished pictures <first> to <last> of run.sh into one part for the repository:  bash part.sh <first> <last> <out folder of run.sh>
#   -> docs/film/intro-mend/parts/gate_<first>-<last>.mp4  (crf 10, 24 a second, nothing else done to the pictures)
set -e
A=$((10#$1)); B=$((10#$2)); D=$(cd "$(dirname "$0")/../../.." && pwd)/docs/film/intro-mend/parts; mkdir -p "$D"
for k in $(seq $A $B); do [ -f "$3/gate/$(printf %04d $k).png" ] || { echo "missing: $k"; exit 1; }; done
O=$D/gate_$(printf %04d $A)-$(printf %04d $B).mp4
ffmpeg -v error -y -framerate 24 -start_number $A -i "$3/gate/%04d.png" -frames:v $((B-A+1)) -vf scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int -c:v libx264 -preset slow -crf 10 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 -movflags +faststart -map_metadata -1 "$O"
ls -la "$O"
