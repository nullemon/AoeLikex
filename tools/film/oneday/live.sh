#!/bin/bash
# ./live.sh s01 'javascript'   sends it to the open scene and waits for the new picture
cd "$(dirname "$0")/out/live"; n=$(grep -c " live " ../log/$1.log); printf '%s' "$2" > $1.tmp; mv $1.tmp $1.js; [ "$2" = quit ] && exit; for i in $(seq 1 ${W:-110}); do sleep 0.5; [ $(grep -c " live " ../log/$1.log) -gt $n ] && break; done; tail -n 2 ../log/$1.log | cut -c1-700
