#!/bin/bash
# record.sh OUT [shot ...]: films the shots of the features film and of the trailer into OUT, one browser after another. AOI: the folder of the game. A shot that stands there already is left out.
cd "$(dirname "$0")/../teaser2"; O=$1; shift; export AOI=${AOI:-$(cd ../../.. && pwd)} NODE_PATH=${NODE_PATH:-$(npm root -g)}; mkdir -p "$O/rec" "$O/look"
r(){ local n=${2%%:*}; [ -s "$O/rec/$n.f32" ] && return; local v=$1; shift; VAR=$v node rec2.cjs "$O/rec" "$SC" "$@" || echo "FAILED $v"; }
for v in "$@"; do SC=../films20/scene.js; export PLACE=ganges LAND= AGE=4 UI=
case $v in
tusks) PLACE= r tusks tusks:3.6:9.4;;
trunk) PLACE= r 'tusks Z=3.8' trunk:4.6:9;;
lances) PLACE= r 'lance Z=4.1' lances:1.6:5.2;;
match) PLACE= r 'volley Z=4.6' match:1:4.6;;
fort) r 'fort Z=2.3' fort:5.6:10.8;;
hole) r 'breach Z=3.2' hole:5.6:10;;
lance) PLACE= r lance lance:1.2:6.2;;
hero) PLACE= r "hero ${HEROES:-WHO=hambirrao,shivajirides,prataprao GAP=2}" hero:1.0:6.2;;
volley) PLACE= r volley volley:1:5.4;;
breach) r breach breach:5.2:11.2;;
fire) r fire fire:.4:8.2;;
boats) PLACE=odisha r 'boats AT=218,130' boats:.4:6;;
foes) r foes foes:.8:6.2;;
ages) export LAND=delhi PLACE=; SC=home.js r "ages quick" ages:0:7.4;;
host) export LAND=delhi PLACE=; SC=home.js r host host:0:5:1.25,118,226:.72,118,230.4;;
form) export LAND=delhi PLACE=; SC=home.js r form form:0:5:1.34,119.6,190.6:1.5,119.2,191.4;;
peacock|cow|grass|ring) O2=$O; cd ../features; export AGE=2; case $v in peacock) VAR=beasts VAR2="beasts:158,103;111,199;135,117;173,121;150,117" node rec.cjs "$O/rec" scene.js peacock:1.6:5.6:6,156.4,102.3;; grass) VAR=grass VAR2=grass:171,115 node rec.cjs "$O/rec" scene.js grass:7:11.4:4,168,113;; ring) VAR=form VAR2=form:190,150 node rec.cjs "$O/rec" scene.js ring:6.5:11.5:2,188.9,151;; esac; cd ../teaser2;;
map|levels) BOARD=open node ../films20/pages.cjs "$O/rec" $v;;
truth|maker) (cd ../features; mkdir -p "$O/rec"; node ui.cjs "$O" $v);;
esac; done; echo END
