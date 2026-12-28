cd /tmp/claude-0/s/147468862314/scratchpad/emblem
for k in ${KS:-A B C}; do nice python3 sign.py $k $k.npz look$k.png && flock ../render.lock nice python3 shot.py $k.npz r$k.png > shot$k.log 2>&1; tail -2 shot$k.log; done
