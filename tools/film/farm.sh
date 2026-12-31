#!/bin/bash
# farm.sh : one machine's share of the gameplay trailer, on a processor (no graphics card needed). Can be started again: pictures and shots that exist are kept.
#   bash tools/film/farm.sh theatre <opening|card1..card4|end> <first> <last>      the shadow theatre, 1920 wide, 28 samples (compared with 64: no difference to be seen)
#   bash tools/film/farm.sh shots <shot1> [shot2 ...]                              game scenes, 60 pictures a second
# Work lies in $FARM (default: ../farm next to the clone). Result: docs/trailers/gameplay2/parts/ , committed and pushed by the one who runs it.
set -u; R=$(cd "$(dirname "$0")/../.." && pwd); W=${FARM:-$(dirname "$R")/farm}; O=$R/docs/trailers/gameplay2/parts; mkdir -p "$W" "$O"
if [ "$1" = theatre ]; then N=$2; A=$3; B=$4; P=$W/$N; mkdir -p "$P"
  if [ ! -x "$W/venv/bin/python" ]; then "$(command -v python3.13 || command -v python3)" -m venv "$W/venv" || exit 1; fi
  "$W/venv/bin/python" -c 'import bpy,numpy,PIL,scipy' 2>/dev/null || "$W/venv/bin/pip" install -q bpy==5.3.1 numpy pillow scipy || exit 1
  export FIG=$R/tools/film/shadow/leather HERO_THREADS=$(nproc); C=(); [ "$N" = opening ] || C=(1 "$N")
  for try in 1 2 3; do "$W/venv/bin/python" "$R/tools/film/shadow/opening.py" "$A" "$B" 1920 28 "$P" "${C[@]}" 2>&1 | grep --line-buffered -E "PIC|Error|error" ; m=0; for k in $(seq "$A" "$B"); do [ -s "$P/$(printf %04d "$k").png" ] || m=$((m+1)); done; echo "missing $m"; [ $m = 0 ] && break; done; [ $m = 0 ] || exit 1
  E=$B; if [ "$N" = opening ] && [ "$B" -ge 354 ]; then E=353; mkdir -p "$O/tear"; for k in $(seq $((A>354?A:354)) "$B"); do f=$(printf %04d "$k"); "$W/venv/bin/python" -c "import sys;from PIL import Image;Image.open(sys.argv[1]).save(sys.argv[2],quality=93,alpha_quality=100,method=6)" "$P/$f.png" "$O/tear/$f.webp" || exit 1; done; fi      # the tear is see-through: single pictures
  if [ "$E" -ge "$A" ]; then ffmpeg -v error -y -framerate 30 -start_number "$A" -i "$P/%04d.png" -frames:v $((E-A+1)) -vf format=rgb24,format=yuv444p -c:v libx264 -crf 10 -preset slow "$O/${N}_$(printf %04d "$A").mkv" || exit 1; echo "pictures packed: $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$O/${N}_$(printf %04d "$A").mkv") of $((E-A+1))"; fi
else shift; cd "$R/tools/film/gameplay2" || exit 1; [ -d node_modules/playwright ] || node -e "require('playwright')" 2>/dev/null || npm install --no-save playwright || exit 1
  for s in "$@"; do [ -s "$W/$s.done" ] || { node film.cjs "$s" --out "$W/shots" && date > "$W/$s.done"; } || exit 1; ffmpeg -v error -y -i "$W/shots/$s.mp4" -c:v libx264 -crf 15 -preset slow -pix_fmt yuv420p -an "$O/$s.mp4" && ffmpeg -v error -y -i "$W/shots/$s.wav" -c:a flac "$O/$s.flac" || exit 1; echo "$s $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/$s.mp4")"; done
fi; ls -la "$O"; echo "FARM DONE"
