. /c/Users/Admin/AgeOfIndiaWork/order26/wall/env.sh; export W=1920 H=1080 SAMPLES=72; O=C:/Users/Admin/AgeOfIndiaWork/order26/wall/hd
for r in $1; do for t in 1 2; do wallf $O $r >> r_$2.log 2>&1 && break; done; done; echo $2 done $(date +%T)
