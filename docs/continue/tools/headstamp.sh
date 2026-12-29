#!/bin/bash
# stamps what is staged (not the working tree) and stages index.html and css again
set -e; S=/tmp/claude-0/s/147468862314/scratchpad; D=$S/stampcopy; cd /home/user/AoeLikex; rm -rf $D; mkdir -p $D; if git diff --quiet -- assets && [ -z "$(git ls-files -o assets | head -1)" ]; then git archive $(git write-tree) index.html js css tools/stamp.py | tar x -C $D; ln -s /home/user/AoeLikex/assets $D/assets; else git archive $(git write-tree) index.html js css assets tools/stamp.py | tar x -C $D; fi
(cd $D && python3 -I tools/stamp.py); for f in index.html $(git ls-files css); do x=$(git hash-object -w $D/$f); git update-index --cacheinfo 100644,$x,$f; done; rm -rf $D
