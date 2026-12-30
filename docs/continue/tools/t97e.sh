S=/tmp/claude-0/s/147468862314/scratchpad; cd $S/c124; O=$S/t_c124; mkdir -p $O; export NODE_PATH=$(npm root -g) PORT=9027; T=tools/tests; A=http://localhost:9027
r(){ n=$1; shift; timeout ${LIM:-1200} "$@" > $O/$n.txt 2>&1; echo "exit $?" >> $O/$n.txt; }
r smoke node $S/smoke_c124.cjs puri; r clicks node $T/clicks.cjs; r mouse node $T/single_mouse.cjs; r pages node $T/newpages.cjs $A; r broken node $T/broken_play.cjs; r screens node $T/campaign_screens.cjs; LIM=1500 r played node $T/played94.cjs; r points node $T/open_points.cjs; r press node $T/press_again.cjs; r memory env URL=$A/ node $T/memory.cjs
for f in $O/*.txt; do echo "$(basename $f) $(tail -n1 $f | cut -c1-60) $(grep -c '^BAD\|FAULT' $f)"; done
