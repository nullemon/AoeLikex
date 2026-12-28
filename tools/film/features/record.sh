#!/bin/bash
# record.sh [moss rice grass beasts rise form gate porus ruin truth maker]: films the parts of cut.py into rec/ (one browser at a time)
# All again, in this order:  tools/record.sh;  python3 tools/score.py score.f32;  python3 tools/cut.py;  python3 tools/cut.py join     (AOI = the game, INTRO = opening/live-now.mp4 for the title, NEW = the clean sounds)
cd "$(dirname "$0")"; export AOI=${AOI:-/home/user/AoeLikex} PLACE=ganges AGE=2
mkdir -p ../rec ../look ../seg; r(){ VAR=$1; shift; VAR=$VAR node rec.cjs .. scene.js "$@"; mv ../$VAR*.mp4 ../rec/ 2>/dev/null; for q in "$@"; do n=${q%%:*}; mv ../$n.mp4 ../$n.f32 ../rec/ 2>/dev/null; done; }
for v in ${@:-moss rice grass beasts rise form gate porus ruin truth maker}; do case $v in
moss) r moss moss:0:15.6:4,146.6,110.4;;
rice) r rice rice:0:5.2:4,188,148;;
grass) VAR2=grass:171,115 r grass grass:7:11.4:4,168,113;;
beasts) VAR2="beasts:158,103;111,199;135,117;173,121;150,117" r beasts peacock:1.6:5.6:6,156.4,102.3 cow:6.6:9.4:6,134.05,118 buffalo:10.4:13.2:6,125,139.5;;
rise) r rise rise:0:10.2:2,150,109;;
form) VAR2=form:190,150 r form form:6.5:11.5:2,188.9,151;;
gate) VAR2=gate:60,110 AGE=3 r gate gate:.3:5.3:4,58.8,109.3;;
porus) VAR2=porus:31,-31 LAND=hydaspes PLACE= r porus porus:4:8.6:4,-1.55,-2.55;;
ruin) r ruin ruin:0:8.6:4,146.6,110.4;;
truth|maker) node ui.cjs .. $v;;
esac; done
