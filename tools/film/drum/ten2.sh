#!/bin/bash
# sand sign (6 s, its last picture is picture 0) + first ten seconds from picture 1, with sound.  ten2.sh out.mp4 out_with_sign.mp4
cd /c/Users/Admin/AgeOfIndiaWork/order30; B=/c/Users/Admin/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin; rm -rf film/ten2; mkdir -p film/ten2
p(){ for ((n=$2;n<=$3;n++)); do f=$1/$((1000+n)).png; [ -s $f ] && cp $f film/ten2/$(printf %04d $n).png || echo "missing $1 $n"; done; }
p scene1final 0 119; for f in scene1start2/1???.png; do n=$(basename $f .png); cp $f film/ten2/$(printf %04d $((n-1000))).png; done; p scene2a_night 120 155; p scene2b_soft 156 191; p scene2cn 192 239; ls film/ten2 | wc -l
$B/ffmpeg -v error -y -framerate 24 -i film/ten2/%04d.png -vf format=gbrp -c:v ffv1 film/ten2_mid.mkv      # one colour format for all
V="-c:v libx264 -preset slow -crf 13 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"; A="-c:a aac -b:a 256k -movflags +faststart"; S=src_sign/docs/trailers/drum
$B/ffmpeg -v error -y -i film/ten2_mid.mkv -t 10 -i $S/sound.mp3 $V -vf "scale=out_color_matrix=bt709:out_range=tv" $A -t 10 $1
$B/ffmpeg -v error -y -i $S/maker-sand-near.mp4 -i film/ten2_mid.mkv -i $S/sound.mp3 -filter_complex "[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v1];[0:v]format=yuv420p,setsar=1[v0];[v0][v1]concat=n=2:v=1[v];[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:6,apad=whole_dur=6[a0];[2:a]atrim=0.041667:10,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a1];[a0][a1]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" $V $A $2
for f in $1 $2; do $B/ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 $f; done
