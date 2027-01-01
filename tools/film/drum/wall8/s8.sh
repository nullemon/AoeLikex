#!/bin/bash
# scene 8, the giant: 120 pictures (f -12..107, file = f+12) into wall8/film8. First every fourth of the two great blows (38..78), then every fourth, then the blows whole, then the rest. Two programs: each needs 8-11 GB of memory; the card draws for one at a time
cd /c/Users/Admin/AgeOfIndiaWork/order30; D=wall8/film8/wall; n(){ ls $D/0???.png 2>/dev/null | grep -vc part; }
run(){ for k in 0 1; do L=""; i=0; for p in $(seq $1 $3 $2); do [ -f $(printf '%s/%04d.png' $D $p) ] && continue; [ $((i%2)) = $k ] && L="$L,$((p-12))"; i=$((i+1)); done; [ -n "$L" ] && bash wall8/still8.sh film8 "${L#,}" >> wall8/film8_$k.log 2>&1 & sleep 5; done; wait; }
say(){ echo "scene 8 giant, $1: $(n) $(date +%T)" >> queue.log; }
run 90 119 29; say "two stills, 90 and 119"; touch workm/s8.stills; [ -f workm/s8.stop ] && exit 0
run 38 78 4; say "blows every fourth"; touch workm/s8.blows; [ -f workm/s8.stop ] && exit 0
run 0 119 4; say "every fourth"; touch workm/s8.step4; [ -f workm/s8.stop ] && exit 0
run 38 78 1; say "blows whole"; [ -f workm/s8.stop ] && exit 0
run 0 119 1; say "all"; [ $(n) = 120 ] && touch workm/s8.done; true
