#!/bin/bash
# record4.sh OUT [shot ...]: the shots of the trailer (Version 112 or newer). AOI: the folder of the game. A shot that stands there already is left out. STILLS=1,3: only pictures.
cd "$(dirname "$0")/../teaser2"; O=$1; shift; export AOI=${AOI:-$(cd ../../.. && pwd)} NODE_PATH=${NODE_PATH:-$(npm root -g)}; mkdir -p "$O/rec" "$O/look"
r(){ local n=${2%%:*}; [ -s "$O/rec/$n.f32" ] && [ -z "$STILLS" ] && return; local v=$1; shift; TAG=$n VAR=$v node rec2.cjs "$O/rec" "$SC" "$@" || echo "FAILED $v"; }
for v in "$@"; do SC=../films20/scene.js; export PLACE=ganges LAND= AGE=4 UI=; HOME_(){ export LAND=delhi PLACE=; SC=home.js; }
case $v in
village) HOME_; r 'ages quick brief' village:0:10.6;;
march) PLACE= r march march:0:6.7;;
charge) PLACE= r 'charge GO=4.5' charge:0:8.6;;
gap) r 'gap T=3.6' gap:3:9;;
storm) r 'storm T=4' storm:5.4:13;;
dawn) HOME_; r far dawn:0:5.4:1.15,92.3,148.8:1.42,93.6,146.6;;
market) HOME_; r life market:1:5.3:1.85,122.8,168.8:2.0,121,167.6;;
city) HOME_; r life city:8:11.6:.98,121.6,169.4:.82,122,169.6;;
host) HOME_; r host host:0:5:1.7,117.4,226.6:1.2,118,229;;
trunk) PLACE= r 'tusks Z=3.8' trunk:4.0:8.4;;
tusks) PLACE= r tusks tusks:3.6:9.4;;
lances) PLACE= r 'lance Z=4.1' lances:1.6:5.2;;
lance) PLACE= r lance lance:1.2:6.2;;
hero) PLACE= r "hero WHO=hambirrao,shivajirides,prataprao GAP=2 Z=3.4" hero:1.0:5.4;;
match) PLACE= r 'volley Z=5.6 L=-3.4' match:0:4.2;;
volley) PLACE= r volley volley:1:5.4;;
great) r 'fort GUN=siegegun LONE=1 Z=3.2' great:0:6;;
fort) r 'fort GUN=siegegun Z=2' fort:3:9;;
hole) r 'breach Z=3' hole:5.4:10;;
fire) r fire fire:.4:8.2;;
night) HOME_; r night night:1:5.6:.86,120.6,185.2:1.12,118.8,187.6;;
esac; done; echo END
