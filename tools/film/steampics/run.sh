#!/bin/bash
# bash run.sh "elephants 1.2,1.8" "town 1" : several scenes beside one another (three at the most); pictures to $OUT
OUT=${OUT:-$(dirname "$0")/out}; mkdir -p "$OUT"; cd "$(dirname "$0")"
for a in "$@"; do (set -- $a; node shoot.cjs $1 --at $2 --out "$OUT" $3 >"$OUT/$1.log" 2>&1) & done; wait; for a in "$@"; do (set -- $a; cut -c1-1300 "$OUT/$1.log"); done
