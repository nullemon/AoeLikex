#!/bin/bash
# all five moving pictures: filmed two beside one another, then joined; OUT=folder; WIDE=--wide: 1170 points wide, only WebM and MP4, to docs/steam/moving/sharp
cd "$(dirname "$0")"; OUT=${OUT:-out}; mkdir -p "$OUT"
one() { [ -n "$KEEP" ] || node shoot.cjs $1 --loop $WIDE --out "$OUT" >"$OUT/$1.log" 2>&1; python3 loop.py "$OUT/$1" $1 ${WIDE:+wide} >>"$OUT/$1.log" 2>&1; } # KEEP=1: only join again what is filmed already
L=("$@"); [ $# = 0 ] && L=(m_charge m_wall m_rain m_ages m_grass); printf '%s\n' "${L[@]}" | { export -f one; export OUT WIDE; xargs -P 2 -I{} bash -c 'one {}'; }
for q in "${L[@]}"; do tail -n 9 "$OUT/$q.log" | cut -c1-260; done
