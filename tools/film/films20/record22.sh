#!/bin/bash
# record22.sh OUT shot ...: the game's shots of the new trailer (order 22, corrected). AOI: the folder of the game (Version 113 or newer). A shot that stands there already is left out.
cd "$(dirname "$0")/../teaser2"; O=$1; shift; export AOI=${AOI:-$(cd ../../.. && pwd)} NODE_PATH=${NODE_PATH:-$(npm root -g)} AGE=4 STILLS=; mkdir -p "$O"
S=../films20/scene.js; r(){ [ -s "$O/${5%%:*}.f32" ] && return; LAND=$1 PLACE=$2 VAR=$4 TAG=${5%%:*} node rec2.cjs "$O" "$3" "$5" || echo "FAILED $5"; }
for v in "$@"; do case $v in
village) r delhi '' home.js 'ages new22' village:0:10;;
market) r delhi '' home.js life market:1.4:2.6:4,118.3,170.2:4.15,118,170;;
smith) r '' '' $S craft22 smith:.3:1.5;;
riders) r '' '' $S 'ride22 R=13 Z=7 T1=9' riders:.4:2.6;;
tuskers) r '' '' $S tuskers22 tuskers:.4:2.6;;
line) r '' mewar $S 'line DRY=1 Z=2.5 L=0.3' line:.2:1.9;;
cmd) r '' mewar $S 'cmd DRY=1' cmd:0:1.7;;
answer) r '' mewar $S 'answer DRY=1 T=.4' answer:0:1.7;;
charge) r '' mewar $S 'ride22 DRY=1 R=13' charge:0:3.2;;
tusks) r '' mewar $S 'break22 KIND=e DRY=1 Z=5.2' tusks:.9:3.6;;
lances) r '' mewar $S 'break22 KIND=h DRY=1' lances:1.7:4.4;;
volley) r '' '' $S volley22 volley:0:6.4;;
fort) r delhi '' home.js 'night guns' fort:1.7:3.4:1.75,119.4,186:1.85,119.4,186.4;;
heroes) r '' '' $S heroes22 heroes:.2:1.4;;
monsoon) r delhi '' home.js rains22 monsoon:.1:2:2.4,142.6,171.6:2.5,142.2,171.4;;
school) r '' '' $S 'craft22 KIND=vidya T=.9' school:0:3.4;;
camels) r '' narmada $S camels22 camels:0:1.3;;
esac; done
