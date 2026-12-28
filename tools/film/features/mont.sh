#!/bin/bash
# mont.sh out.jpg WxH(tiles) width files...
o=$1 t=$2 w=$3; shift 3; i=(); for f in "$@"; do i+=(-i "$f"); done; n=$#
f=""; for ((k=0;k<n;k++)); do f+="[$k:v]scale=$w:-2[v$k];"; done; for ((k=0;k<n;k++)); do f+="[v$k]"; done
c=${t%x*}; l=""; for ((k=0;k<n;k++)); do x=0;for((q=0;q<k%c;q++));do x+="+w0";done; y=0;for((q=0;q<k/c;q++));do y+="+h0";done; l+="$x|" ; l="${l%|}_$y|"; done
[ $n = 1 ] && ffmpeg -v error -y -i "$1" -vf scale=$w:-2 "$o" || ffmpeg -v error -y "${i[@]}" -filter_complex "${f}xstack=inputs=$n:layout=${l%|}:fill=black" -q:v 3 "$o"
