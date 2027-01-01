#!/bin/bash
# scene 8 with grass, algae and vines: all 120 pictures (f -12..107, file = f+12) into wall8/film; every fourth first, then the rest
cd /c/Users/Admin/AgeOfIndiaWork/order30; n(){ ls wall8/film/wall/0???.png 2>/dev/null | wc -l; }
run(){ for k in 0 1 2; do L=""; for f in $(seq $((-12+k*$1)) $((3*$1)) 107); do [ -f $(printf 'wall8/film/wall/%04d.png' $((f+12))) ] || L="$L,$f"; done; [ -n "$L" ] && bash wall8/still8.sh film "${L#,}" >> wall8/film_$k.log 2>&1 & done; wait; }
run 4; echo "scene 8, every fourth: $(n) $(date +%T)" >> queue.log; touch workm/s8.step4
[ -f workm/s8.stop ] || { run 1; echo "scene 8: $(n) of 120 $(date +%T)" >> queue.log; [ $(n) = 120 ] && touch workm/s8.done; }; true
