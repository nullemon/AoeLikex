#!/bin/bash
# unfarm.sh <theatre folder> <shots folder> : the parts of all machines back into pictures and shots, ready for gameplay2/cut.py. Says what is missing.
set -u; O=$(cd "$(dirname "$0")/../.." && pwd)/docs/trailers/gameplay2/parts; T=$1; S=$2; PY=${PY:-python3}; mkdir -p "$T" "$S"
for f in "$O"/*_[0-9][0-9][0-9][0-9].mkv; do b=$(basename "$f" .mkv); n=${b%_*}; a=$((10#${b##*_})); d=$T; [ $n = opening ] || d=$T/$n; mkdir -p "$d"; ffmpeg -v error -y -i "$f" -start_number $a -pix_fmt rgb24 -compression_level 1 "$d/%04d.png"; done
$PY - "$O/tear" "$T" <<'P'
import sys,os; from PIL import Image
for f in sorted(os.listdir(sys.argv[1])): Image.open(sys.argv[1]+'/'+f).convert('RGBA').save(sys.argv[2]+'/'+f[:4]+'.png',compress_level=1)
P
for f in "$O"/shot?.mp4; do b=$(basename "$f" .mp4); cp "$f" "$S/"; ffmpeg -v error -y -i "$O/$b.flac" "$S/$b.wav"; done
echo "opening $(ls "$T"/*.png | wc -l) of 391"; for c in card1:45 card2:45 card3:45 card4:45 end:240; do echo "${c%:*} $(ls "$T/${c%:*}" 2>/dev/null | wc -l) of ${c#*:}"; done; echo "shots $(ls "$S"/shot?.mp4 | wc -l) of 8"
