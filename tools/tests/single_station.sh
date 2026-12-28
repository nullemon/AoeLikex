#!/bin/bash
# The long checks of Single Player for a machine with cores to spare: bash tools/tests/single_station.sh <jobs at once>     (BASE=<folder of the game without Single Player> for the comparison)
J=${1:-6}; T=tools/tests/single.mjs; W="even raider builder horse elephant"
node $T; node $T lands 1,4 161,188,219
{
  for l in standard easy; do for w in $W; do for p in mewar punjab kaveri godavari; do for s in 1 2 3; do echo "node $T play $l $w 200 $p $s"; done; done; done; done
  for l in easy standard hard; do for w in $W; do echo "node $T idle $l $w 200 ganges 1"; done; done
  for l in standard hard; do for w in $W; do for s in 1 2 3; do echo "env KIND=ordinary node $T play $l $w 200 narmada $s"; done; done; done
  for n in 100 200 300; do for l in standard hard; do for w in even builder elephant; do echo "env MINUTES=80 node $T grow $l $w $n punjab 1"; done; done; done
  for n in 3 4; do for h in all teams against; do for p in punjab tungabhadra; do for s in 1 2 3; do echo "env KIND=newcomer node $T many standard $p $n $h $s"; done; done; done; done
  for n in 3 4; do for h in all teams; do echo "env MINUTES=90 node $T many hard kaveri $n $h 1"; done; done
} | xargs -P "$J" -I{} sh -c '{} 2>&1 || echo "FAULT {}"'
node $T speed 300 219; node $T speed 300 219 4
if [ -n "$BASE" ]; then for t in "$BASE" .; do n=$([ "$t" = . ] && echo with || echo without); { for k in $(seq 0 $((J-1))); do node tools/tests/single_course.mjs "$t" 240 $k $J > /tmp/single_$n.$k & done; wait; cat /tmp/single_$n.?*; node tools/tests/single_open.mjs "$t" 900; } | sort > "station-same-$n.txt"; done; cmp station-same-without.txt station-same-with.txt && echo "SAME battles and open matches" || echo "NOT THE SAME"; fi
