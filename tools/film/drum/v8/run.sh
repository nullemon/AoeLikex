#!/bin/bash
# stills side by side: run.sh name t,t name t,t ...      (at most four at once)
O=${O:-/tmp/v8}; while [ $# -gt 1 ]; do (timeout 900 node "$(dirname "$0")/film24.cjs" $1 --at $2 --out $O 2>&1 | grep -v "spearman.png'" | cut -c1-420) & shift 2; done; wait
