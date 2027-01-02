# the front part of the new cut: 01 drum, G gate+city+elephant, C conch, S storm = 262+264+120+96 = 742 pictures
cd /tmp/claude-0/s/198176702665/scratchpad/look; M=../lead/docs/film/intro-mend
W="colorbalance=rs=.02:bs=-.03:rm=.03:bm=-.05:rh=.03:bh=-.06"
ffmpeg -v error -y -i seg2/01.mp4 -i $M/gate-whole-clouds.mp4 -i $M/intro-new.mp4 -loop 1 -framerate 24 -i sky.png -filter_complex "
[0:v]trim=end_frame=262,setpts=PTS-STARTPTS,fps=24,format=yuv420p[a];
[1:v]trim=start_frame=0:end_frame=170,setpts=PTS-STARTPTS,fps=24,format=yuv420p[g1];
[2:v]split=3[i1][i2][i3];
[i1]trim=start_frame=170:end_frame=270,setpts=PTS-STARTPTS,fps=24,format=yuv420p[g2];
[g1][g2]concat=n=2:v=1[g0];[g0]$W,format=yuv420p,settb=1/24,fps=24[g];
[i2]trim=start_frame=720:end_frame=852,setpts=PTS-STARTPTS,fps=24,format=yuv420p,settb=1/24[c0];
[3:v]format=rgba,settb=1/24[k];[c0][k]overlay=0:0:enable='gte(n,126)':shortest=1,format=yuv420p,settb=1/24[c];
[i3]trim=start_frame=306:end_frame=414,setpts=PTS-STARTPTS,fps=24,format=yuv420p,settb=1/24[s];
[a]settb=1/24[a1];
[a1][g]xfade=transition=fade:duration=0.25:offset=$(python3 -c 'print(256/24)')[x];
[x][c]xfade=transition=fade:duration=0.5:offset=$(python3 -c 'print(514/24)')[y];
[y][s]xfade=transition=fade:duration=0.5:offset=$(python3 -c 'print(634/24)'),trim=end_frame=742[v]" -map "[v]" -an -r 24 -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv seg2/front7.mp4
