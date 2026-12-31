# cand.sh <name> <port> <patch…> : tree HEAD+patches (index.html left out) → S/<name>, stamped, server started, tree id in S/<name>.id
grep -rlE "^(<<<<<<<|>>>>>>>) " /tmp/claude-0/s/147468862314/scratchpad/next83/js /tmp/claude-0/s/147468862314/scratchpad/next83/css /tmp/claude-0/s/147468862314/scratchpad/next83/tools/tests && { echo "CLASH MARKS LEFT"; exit 1; }
S=/tmp/claude-0/s/147468862314/scratchpad; N=$1; P=$2; shift 2; cd /home/user/AoeLikex; H=$(git rev-parse HEAD); echo $H > $S/$N.base
export GIT_INDEX_FILE=$S/idx_$N; rm -f $GIT_INDEX_FILE; git read-tree HEAD; for p in "$@"; do git apply --cached $CANDX $p && echo "ok $(basename $p)" || echo "CLASH $p"; done
[ -n "$IX" ] && git update-index --cacheinfo 100644,$(git hash-object -w $IX),index.html
bash $S/headstamp.sh | tail -1; T=$(git write-tree); unset GIT_INDEX_FILE; echo $T > $S/$N.id; mkdir -p $S/$N; git archive $T js css index.html tools docs ":!tools/paused" | tar -x -C $S/$N
for f in assets docs $(git ls-tree --name-only $T); do [ -e $S/$N/$f ] || ln -s /home/user/AoeLikex/$f $S/$N/$f; done
for f in $S/$N/js/*.js $S/$N/js/missions/*.js; do node --check $f || echo BAD $f; done
cd $S/$N; [ -f $S/$N.pid ] && kill $(cat $S/$N.pid) 2>/dev/null; (setsid python3 -m http.server $P >/dev/null 2>&1 & echo $! > $S/$N.pid); sed "s/8896/$P/g; s#'s_' + m#'${N}_' + m#" $S/smoke6.cjs > $S/smoke_$N.cjs; mkdir -p $S/t_$N; echo $T
