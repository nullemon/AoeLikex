#!/bin/bash
# look.sh VAR "stills": a contact sheet of stills of home.js in look/<VAR>.jpg
D=$(cd "$(dirname "$0")/.." && pwd); cd $D; v=${1%% *}; mkdir -p look; rm -f look/${v}_[0-9]*.jpg
VAR="$1" LAND=delhi TAG=$v STILLS="$2" ${QUEUE:-} node tools/rec2.cjs $D ${3:-home.js} 2>&1 | cut -c1-500
n=$(ls look/${v}_[0-9]*.jpg | wc -l); ffmpeg -v error -y -i look/${v}_%d.jpg -vf "scale=1280:-1,tile=2x$(( (n+1)/2 ))" -frames:v 1 look/$v.jpg
