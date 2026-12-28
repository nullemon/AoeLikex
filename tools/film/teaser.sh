#!/bin/bash
# bash tools/film/teaser.sh <work folder> [out.mp4]: makes the teaser film again from nothing: serves the game, records the play shots (one recording at a time), then cuts.
# The game is served from the folder SITE (default: this checkout) on FILM_PORT (10531). About 40 minutes on a slow machine without a graphics card; the work folder grows to about 300 MB.
# The shots and their cameras are here; the cut, the words and the sound are in teaser.py. Needs node with playwright, ffmpeg, python3 with numpy, pillow, fonttools and brotli.
cd "$(dirname "$0")/../.." || exit 1; W=${1:?work folder}; OUT=${2:-$W/teaser.mp4}; export FILM_PORT=${FILM_PORT:-10531}; mkdir -p "$W/rec"
(cd "${SITE:-.}" && exec python3 -m http.server $FILM_PORT --bind 127.0.0.1) >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV' EXIT; sleep 1
rec() { local name=$1; shift; [ -s "$W/rec/$name.f32" ] && return; for k in 1 2 3; do node tools/film/teaser_rec.cjs "$W/rec" "$@" && [ -s "$W/rec/$name.f32" ] && return; done; echo "recording failed: $name"; exit 1; }
# name of the last part (its sound is written last), scene, age the match begins in, seconds, parts name:from:to:zoom,x,y:zoom,x,y
rec ages teaser_ages.js 1 4.2 ages:0.3:4.14
rec lines teaser_battle.js 4 8 march:0.8:4.64:1,109,99.5:1.25,108,100 lines:6:7.92:1.7,105.2,101.2:1.9,105.2,101.2
rec clashn teaser_battle.js 4 13.4 clashn:11.4:13.32:1.7,106.5,90.3:1.95,106.8,90.1
SOUND=1 rec tuskers teaser_battle.js 4 22.6 clashs:13.32:15.24 tuskers:20.6:22.52   # only their sound, for the two laptop clips, which have none
rec fire teaser_battle.js 4 30 fire:27:29.88:1.4,118,104.5:1.6,118.5,104.5
rec rain teaser_battle.js 4 37.5 rain:34.5:37.38:1.5,109,100.5:.95,111.5,100
# INTRO=<master of the intro film, 24 pictures a second> if assets/film/intro.mp4 is another cut; LAP=<folder with the clips 1_ages_b, 4_battle_b, 5_elephants_b2, 6_siege_a3, 7_rain_a2> (branch claude/laptop-reports, teaser/)
python3 tools/film/teaser.py "$W" "$OUT"
