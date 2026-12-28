#!/bin/bash
# still.sh TAG VAR "sec@zoom,x,y ..." : stills of a scene; PLACE, AGE, LAND, UI, SEED from outside
cd "$(dirname "$0")"; export AOI=${AOI:-/home/user/AoeLikex} PLACE=${PLACE-ganges} AGE=${AGE:-2}; TAG=$1 VAR=$2 STILLS="$3" node rec.cjs .. ${SCENE:-scene.js} 2>&1 | cut -c1-1800
