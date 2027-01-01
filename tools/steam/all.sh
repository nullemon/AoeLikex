#!/bin/sh
# every great picture, one after the other (about an hour on four cores, 10 GB of memory); what exists is left alone.   sh all.sh <python> <folder>
cd "$(dirname "$0")" || exit 1
while read -r n w s; do [ -f "$2/$n.png" ] || "$1" keyart.py "$n" "$w" "$s" "$2/$n.png" > "$2/$n.log" 2>&1 < /dev/null; tail -n 1 "$2/$n.log"; done <<L
head 1840 48
small 1386 48
tall 1200 40
vert 1496 40
phone 1440 32
hero 3840 32
wide 3840 32
L
echo ALLDONE
