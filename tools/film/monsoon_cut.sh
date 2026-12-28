#!/bin/bash
# The quiet film "Monsoon": joins the shots of rain.cjs (SCENE=monsoon_scene.js AGE=4 DENS=1 CRF=11 SHOTS=map,river,drops,street,puddle,tuskers,palace,storm,shelter,dawn, all but map).
#   bash tools/film/monsoon_cut.sh <folder with the shots> <out.mp4>
# Every shot is graded by itself (soft light round the lamps, a little darkness at the edges), all changes are slow dissolves, and the sound of each shot lies under its picture,
# with crickets and frogs of the night and, very softly, one piece of music.
cd "$(dirname "$0")/../.." || exit 1; D=$1; OUT=$2; A=assets/sound; M=assets/music/evening.mp3
N=(river drops street puddle tuskers palace storm shelter dawn); L=(8.5 7 9.5 8 9 8 9 7.5 12); X=1.4; DARK=(.1 .4 .7 1 1 1 1 1 .35); C=${#N[@]}
for i in ${!N[@]}; do n=${N[$i]}; k=${DARK[$i]}; [ -s "$D/g_$n.mp4" ] && continue
 g=$(python3 -c "n=$k;print(f'eq=contrast=1.08:saturation=1.06:gamma={1.04+.16*n:.3f},colorbalance=rs={-.02*n:.3f}:bs={.035*n:.3f}:rh=.02:gh=.01:bh=-.02')")
 [ $n = dawn ] && g="eq=contrast=1.08:saturation=1.12:gamma=1.16,colorbalance=rs=.03:gs=.008:bs=-.03:rm=.045:gm=.012:bm=-.035:rh=.05:gh=.02:bh=-.05"
 [ $n = river ] && g="eq=contrast=1.08:saturation=1.10:gamma=.94,colorbalance=rs=.02:bs=-.03:rm=.07:gm=.015:bm=-.06:rh=.08:gh=.025:bh=-.08"
 more=""; [ $n = dawn ] && more=",eq=gamma='1+0.32*t/12':gamma_r='1+0.06*t/12':gamma_b='1-0.05*t/12':saturation='1+0.12*t/12':eval=frame" # the sun comes through
 ffmpeg -v error -y -i "$D/$n.mkv" -filter_complex "[0:v]format=gbrp,$g,split[a][b];[b]scale=iw/4:-2,curves=all='0/0 .5/0 .75/.42 1/1',gblur=sigma=9,scale=iw*4:-2:flags=bicubic[c];[a][c]blend=all_mode=screen:all_opacity=.3,vignette=angle=PI/6${more},format=yuv420p" -an -c:v libx264 -preset veryfast -crf 11 "$D/g_$n.unfinished.mp4" && mv "$D/g_$n.unfinished.mp4" "$D/g_$n.mp4"; done
v=""; a=""; lv="[0:v]"; a="[$((2*C-1)):a]volume='if(between(t,7.7,10.2),.12,1)':eval=frame[last];"; la="[$C:a]"; t=0
for ((i=1;i<C;i++)); do t=$(python3 -c "print(round($t+${L[$((i-1))]}-$X,3))"); v+="$lv[$i:v]xfade=transition=fade:duration=$X:offset=$t[v$i];"; q="[$((C+i)):a]"; ((i==C-1)) && q="[last]"; a+="$la${q}acrossfade=d=$X:c1=qsin:c2=qsin[a$i];"; lv="[v$i]"; la="[a$i]"; done
E=$(python3 -c "print(round($t+${L[$((C-1))]},3))"); T=$(python3 -c "print($E-5.6)"); in=(); for n in ${N[@]}; do in+=(-i "$D/g_$n.mp4"); done; for n in ${N[@]}; do in+=(-f f32le -ar 44100 -ac 2 -i "$D/$n.f32"); done
v+="${lv}fade=t=in:d=1.6[b];[$((2*C)):v]scale=1920:1080,format=rgba,fade=t=in:st=$T:d=1.8:alpha=1[w];[b][w]overlay=0:0:format=auto:shortest=1,drawbox=0:0:iw:48:black:fill,drawbox=0:1032:iw:48:black:fill,fade=t=out:st=$(python3 -c "print($E-1.5)"):d=1.5,format=yuv420p[o];"
# then crickets, frogs, music, morning birds
a+="[$((2*C+1)):a]atrim=0:40,afade=t=in:d=5,afade=t=out:st=34:d=6,adelay=18000:all=1,volume=.35[c1];[$((2*C+2)):a]adelay=30000:all=1,volume=.3[c2];[$((2*C+3)):a]afade=t=in:d=6,volume=.34[c3];[$((2*C+4)):a]adelay=$(python3 -c "print(int(($E-9.5)*1000))"):all=1,volume=.55[c4];$la[c1][c2][c3][c4]amix=inputs=5:normalize=0:duration=first,highpass=f=25,afade=t=in:d=1.6,afade=t=out:st=$(python3 -c "print($E-3)"):d=3,volume=${GAIN:-0dB},alimiter=limit=0.75:attack=5:release=150:level=false[s]"
ffmpeg -v error -y "${in[@]}" -loop 1 -framerate 60 -t $E -i "$D/title.png" -stream_loop 9 -i $A/crickets_1.mp3 -i $A/frog_1.mp3 -i $M -i $A/koel_1.mp3 -filter_complex "$v$a" -map '[o]' -map '[s]' -t $E -c:v libx264 -profile:v high -preset ${PRE:-medium} -crf ${Q:-17} -maxrate ${MAX:-11M} -bufsize 22M -ar 48000 -c:a aac -b:a 192k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "$OUT" && echo "length $E"
