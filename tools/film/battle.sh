#!/bin/bash
# bash tools/film/battle.sh <outdir>: films the battle in the rain; the pictures stay in a folder of their own, only the film comes back.
cd "$(dirname "$0")/../.." || exit 1; O=$1; T=$(mktemp -d); mkdir -p "$O"
FF=$(command -v ffmpeg) || { pip install -q imageio-ffmpeg >/dev/null 2>&1; FF=$(python3 -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())'); }
python3 -m http.server 8139 --bind 127.0.0.1 >/dev/null 2>&1 & W=$!; sleep 1
# FPS=24 QUALITY=draft: the quick film as before (JPEG pictures, crf 21). Otherwise 60 pictures a second, each a PNG, H.264 high crf 16: about 16 to 20 Mbit/s.
FPS=${FPS:-60}; SECS=${SECS:-40}
if [ "$QUALITY" = draft ]; then
  for k in 1 2 3; do node tools/film/film.cjs "$T" $SECS $FPS && [ -s "$T/sound.f32" ] && break; done; kill $W
  [ -s "$T/sound.f32" ] || exit 1
  "$FF" -v error -y -framerate $FPS -i "$T/%04d.jpg" -f f32le -ar 44100 -ac 2 -i "$T/sound.f32" -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$O/battle_rain.mp4" && ls -la "$O"
else
  for k in 1 2 3; do FILM_VIDEO="$T/video.mp4" node tools/film/film.cjs "$T" $SECS $FPS && [ -s "$T/sound.f32" ] && break; done; kill $W
  [ -s "$T/sound.f32" ] && [ -s "$T/video.mp4" ] || exit 1
  "$FF" -v error -y -i "$T/video.mp4" -f f32le -ar 44100 -ac 2 -i "$T/sound.f32" -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "$O/battle_rain.mp4" && ls -la "$O"
fi
