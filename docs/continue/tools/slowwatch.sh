n(){ gh api "repos/nullemon/AoeLikex/git/trees/claude/laptop-reports?recursive=1" --jq '.tree[]|select(.path|test("^(new|play94)/"))|select(.type=="blob")|"\(.path) \(.sha)"' 2>/dev/null | sort; }
a="$(n)"; for i in $(seq 1 16); do sleep 400; b="$(n)"; [ "$b" != "$a" ] && [ -n "$b" ] && break; done; diff <(echo "$a") <(echo "$b") | cut -c1-90 | head -30
