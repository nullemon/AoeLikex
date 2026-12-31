#!/bin/bash
# seq.sh who first last folder [samples] : pictures of 2a (blower) or 2b (rider). Two dress steps run ahead on the processor, ONE picture at a time on the card.
cd /c/Users/Admin/AgeOfIndiaWork/order30/men/scripts; P2="/c/Users/Admin/Downloads/Age of India/.venv-bpy/Scripts/python.exe"; W=C:/Users/Admin/AgeOfIndiaWork/order30; export HERO_TMP=$W/workm EMBER=.05
if [ "$1" = rider ] && [ ! -e $W/workm/gunman2.done ]; then unset CORDNEW; bash ../seq.sh blower 108 167 scene2a; echo "gunman again done $(date +%T)"; touch $W/workm/gunman2.done; fi      # the gunman's cord and eyes are mended: he comes first
who=$1; a=$2; b=$3; d=$4; spp=${5:-128}; mkdir -p ../../$d ../../workm/seq; [ $who = blower ] && V="dawn.py face" || V="dawn2.py both"
name(){ printf %04d $((1000+$1)); }
build(){ local f=$1 q="$W/workm/seq/$who$1"; T=$("$P2" -c "print(round($f/24,5))" | tr -d '\r') OUTB=$q.part.blend HERO_GPU=0 HERO_THREADS=5 nice -n 10 "$P2" stage2.py $who > ../../workm/seq/$who$f.log 2>&1 && mv ../../workm/seq/$who$f.part.blend ../../workm/seq/$who$f.blend || touch ../../workm/seq/$who$f.failed; }
lane(){ for ((f=a+$1;f<=b;f+=2)); do [ -s ../../$d/$(name $f).png ] && continue; while [ $(ls ../../workm/seq/$who*.blend 2>/dev/null | wc -l) -ge 4 ]; do sleep 1; done; build $f; done; }
rm -f ../../workm/seq/$who*.failed ../../workm/seq/$who*.blend; lane 0 & lane 1 &
for ((f=a;f<=b;f++)); do o=../../$d/$(name $f).png; [ -s $o ] && continue; s=$(date +%s); q=../../workm/seq/$who$f
  while [ ! -s $q.blend ]; do [ -e $q.failed ] && { echo "FAILED dressing $f"; break; }; sleep .5; done; [ -s $q.blend ] || continue
  T=$("$P2" -c "print(round($f/24,5))" | tr -d '\r') INB=$W/workm/seq/$who$f.blend nice -n 5 "$P2" $V 1920 $spp $W/workm/seq/$who$f.png >> $q.log 2>&1 && mv ../../workm/seq/$who$f.png $o && echo "PICTURE $f seconds $(( $(date +%s)-s ))" || echo "FAILED drawing $f"; rm -f $q.blend
done; wait; n=0; for ((f=a;f<=b;f++)); do [ -s ../../$d/$(name $f).png ] || { n=$((n+1)); echo "missing $f"; }; done; echo "end $who $a $b missing $n"
