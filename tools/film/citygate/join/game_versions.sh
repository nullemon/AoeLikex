set -e
S=/tmp/claude-0/s/687238595250/scratchpad; A=/home/user/AoeLikex/assets/film; G=$S/game; rm -rf $G; mkdir -p $G; cd $G
# one lossless master of pictures 0 to 639
( cat $S/enc/0.yuv; ffmpeg -v error -ss 11.25 -i $A/intro.mp4 -frames:v 68 -pix_fmt yuv420p -f rawvideo -; cat $S/enc/338.yuv; ffmpeg -v error -ss 25.25 -i $A/intro.mp4 -frames:v 34 -pix_fmt yuv420p -f rawvideo - ) > m.yuv
[ $(stat -c %s m.yuv) -eq $((640*3110400)) ] || { echo MASTER WRONG; exit 1; }
COL="-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1"; IN="-f rawvideo -pix_fmt yuv420p -s 1920x1080 -r 24 $COL"; cut() { tail -c +$(($1*3110400+1)) m.yuv | head -c $(($2*3110400)); }
X="-profile:v high -preset slow -pix_fmt yuv420p"
big() { cut $1 $2 | ffmpeg -v error -y $IN -i - -c:v libx264 $X -level 5.0 -crf 20 -maxrate 9500k -bufsize 15M -g 48 -refs 5 -bf 3 $COL -video_track_timescale 12288 b$1.mp4; }
cp1() { ffmpeg -v error -y -ss $2 -i $A/$1 -map 0:v -c copy -frames:v $3 -avoid_negative_ts make_zero $4; }
web() { cut $1 $2 | ffmpeg -v error -y $IN -i - -c:v libvpx-vp9 -crf 29 -b:v 9M -maxrate 11M -row-mt 1 -tile-columns 2 -threads 2 -cpu-used 2 -g 128 -pix_fmt yuv420p $COL w$1.webm; }
T0=$(date +%s); big 0 270 & big 338 268 &
( cut 0 606 | ffmpeg -v error -y $IN -i - -vf scale=1280:720:flags=lanczos -c:v libx264 $X -level 3.1 -crf 24 -maxrate 2800k -bufsize 6000k -g 250 -refs 5 -bf 3 $COL s0.mp4 ) & wait
echo mp4 done $(($(date +%s)-T0)); web 0 256 & web 256 256 & web 512 128 & wait; echo webm done $(($(date +%s)-T0))
cp1 intro.mp4 11.25 68 b270.mp4; cp1 intro.mp4 25.25 331 b606.mp4; cp1 intro_small.mp4 25.25 331 s606.mp4; cp1 intro.webm 26.667 297 w640.webm
j() { o=$1; a=$2; shift 2; for f in "$@"; do echo "file '$G/$f'"; done > l_$o.txt; ffmpeg -v error -y -f concat -safe 0 -i l_$o.txt -i $A/$a -map 0:v -map 1:a -c copy -map_metadata -1 $( [ ${a##*.} = mp4 ] && echo -movflags +faststart ) $a; }
j b intro.mp4 b0.mp4 b270.mp4 b338.mp4 b606.mp4; j s intro_small.mp4 s0.mp4 s606.mp4; j w intro.webm w0.webm w256.webm w512.webm w640.webm
ls -la intro*; date
