#!/bin/bash
# clip.sh folder first last out : raw pictures 1000+n -> film/out.mp4 (best) and film/out_view.mp4 (<25 MB) with the film's own sound at the right place
cd /c/Users/Admin/AgeOfIndiaWork/order30; B=/c/Users/Admin/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin
S=src_11d/docs/trailers/drum/sound.mp3; N=$(($3-$2+1)); T=$(awk -v a=$2 "BEGIN{print a/24}"); L=$(awk -v a=$N "BEGIN{print a/24}"); O=$(awk -v a=$L "BEGIN{print a-0.08}")
I=$($B/ffmpeg -hide_banner -ss $T -t $L -i $S -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | awk '{print $2}'); G=$(awk "BEGIN{g=-16-($I); print (g>12)?12:g}")
echo "sound $T s, $I LUFS, gain $G"
$B/ffmpeg -v error -y -ss $T -t $L -i $S -af "volume=${G}dB,alimiter=limit=.78:level=false:attack=3:release=60,afade=t=in:d=0.03,afade=t=out:st=$O:d=0.08" -ar 48000 film/$4.wav
$B/ffmpeg -v error -y -framerate 24 -start_number $((1000+$2)) -i $1/%04d.png -frames:v $N -vf format=gbrp -c:v ffv1 film/$4.mkv
C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart"; V="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
$B/ffmpeg -v error -y -i film/$4.mkv -i film/$4.wav -vf "$V" -c:v libx264 -preset slow -crf 15 $C -shortest film/$4.mp4
K=$(awk "BEGIN{k=int(170000/$L); print (k>24000)?24000:k}")
$B/ffmpeg -v error -y -i film/$4.mp4 -c:v libx264 -preset slow -crf 17 -maxrate ${K}k -bufsize ${K}k -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart film/$4_view.mp4
for f in film/$4.mp4 film/$4_view.mp4; do ls -la $f; $B/ffprobe -v error -count_frames -show_entries stream=codec_type,nb_read_frames,duration -of csv=p=0 $f; done
$B/ffmpeg -hide_banner -i film/$4_view.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E ' I:|Peak:'
