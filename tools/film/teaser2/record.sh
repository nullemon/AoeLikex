#!/bin/bash
# record.sh [far ages life host form battle siege night]: films the game's parts of cut.py into rec/ (one browser at a time)
T=$(cd "$(dirname "$0")" && pwd); O=$T/../rec; Q=${QUEUE:-}; cd "$T"; export LAND=delhi
r(){ V=$1; shift; VAR=$V $Q node rec2.cjs "$O" home.js "$@"; }
for v in ${@:-far ages life host form battle siege night}; do case $v in
far) r far dawn:0:3:1.25,92.5,148.4:1.36,93.6,146.6;;
ages) r ages ages:0:10;;
life) r life market:1:3:1.85,122.8,168.8:1.95,121,167.6 fields:4:6:1.65,145.2,174.8:1.75,143.6,172.8 city:8:11:.98,121.6,169.4:.82,122,169.6 beacon:12.5:14.5:1.95,115.2,185.2:2.15,115.2,184.2;;
host) r host host:0:4:1.25,118,226:.62,118,231 ranks:4.6:5.6:1.88,115.4,187.6:1.96,116.6,186.6;;
form) UI=1 r form form:0:2:1.34,119.6,190.6:1.44,119.4,191;;
battle) r battle stand:1:3:1.5,118.6,202.6:1.4,119,203 charge:3:5:.9,119,202.6:1.02,119,203 horse:7.4:8.4:2.15,104.2,204.4:2.3,104.8,204.2 clash:9.2:10.2:2.15,118,202.2:2.3,118.5,202.6 tusks:13:14:2.05,116.4,195.2:2.2,116.6,196;;
siege) r siege siege:3:6:1.22,119.6,183:1.72,119,181.6;;
night) r night night:1:5:.86,120.6,185.2:1.12,118.8,187.6 nightnear:6.2:8.2:1.55,117,191:1.7,118.4,192;;
esac; done
