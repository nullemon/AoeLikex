#!/bin/bash
# films every shot that is not finished yet, two side by side:   ./all.sh [--tall]
cd "$(dirname "$0")"; D=out; [ "$1" = --tall ] && D=out/tall; mkdir -p out/log $D
J=$(python3 -c "import json,sys;print('\n'.join(q[0] for q in json.load(open('cut_tall.json' if '$1' else 'cut.json'))['shots']))")
for s in $J; do [ -f $D/$s.mp4 ] || echo $s; done | xargs -P ${P:-2} -I{} sh -c "node film.cjs {} --nosound $1 > out/log/{}$1.log 2>&1"
echo finished
