# rel.sh <patch> <message file> : HEAD + patch (index.html left out, stamped) → commit, push, verify
S=/tmp/claude-0/s/147468862314/scratchpad; cd /home/user/AoeLikex; H=$(git rev-parse HEAD); export GIT_INDEX_FILE=$S/idx_rel; rm -f $GIT_INDEX_FILE; git read-tree HEAD
git apply --cached --exclude=index.html $1 || exit 1; [ -n "$IX" ] && git update-index --cacheinfo 100644,$(git hash-object -w $IX),index.html
bash $S/headstamp.sh | tail -1; T=$(git write-tree); unset GIT_INDEX_FILE; (cat $2; echo; echo "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; echo "Claude-Session: https://claude.ai/code/session_01TH69qRvPibqJJtR2K2G1sU") > $S/msg.txt
C=$(git commit-tree $T -p $H -F $S/msg.txt); git update-ref refs/heads/claude/wizardly-curie-rkbddg $C $H && git read-tree $C && git diff --name-only $H $C | git checkout-index -f --stdin
timeout 100 git push -q origin claude/wizardly-curie-rkbddg; echo "here $C"; echo "online $(gh api repos/nullemon/aoelikex/commits/claude/wizardly-curie-rkbddg --jq .sha)"; git diff --stat $H $C | tail -1
