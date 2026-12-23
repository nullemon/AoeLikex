#!/bin/sh
# Renders every pixel unit in all 8 directions, four jobs at a time, then packs the atlases into assets/sprites.
set -e
here=$(dirname "$0"); out=${1:?usage: render_all.sh <outdir> [unit ...]}; shift
units=${*:-swordsman spearman archer villager horseman chariot elephant}
for u in $units; do for d in 0 1 2 3 4 5 6 7; do echo "$u:$d"; done; done | xargs -P 4 -I{} python3 "$here/pixel_art.py" "$out" {}
for u in $units; do python3 "$here/pixel_art.py" "$out" "sheet:$u"; done
