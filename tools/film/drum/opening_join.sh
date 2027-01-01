#!/bin/bash
# the opening for the owner: sign (its last doubled picture dropped) + pictures 1..239, mended 49, 96, 113-119, new sound
cd /c/Users/Admin/AgeOfIndiaWork/order30; B=/c/Users/Admin/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin
cp workm/arc49.png film/ten2/0049.png; cp workm/arc96.png film/ten2/0096.png; for n in 113 114 115 116 117 118 119; do cp workm/br$n.png film/ten2/0$n.png; done
$B/ffmpeg -v error -y -framerate 24 -i film/ten2/%04d.png -vf format=gbrp -c:v ffv1 film/ten2_mid.mkv
F="[0:v]trim=end_frame=143,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v0];[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v1];[v0][v1]concat=n=2:v=1[v]"; C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart"
$B/ffmpeg -v error -y -i src_sign/docs/trailers/drum/maker-sand-near.mp4 -i film/ten2_mid.mkv -i film/ten_sign.wav -filter_complex "$F" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 15 $C film/opening.mp4
$B/ffmpeg -v error -y -i film/opening.mp4 -c:v libx264 -preset slow -b:v 10500k -maxrate 20000k -bufsize 24000k -pass 1 -passlogfile workm/p -an -f null - && $B/ffmpeg -v error -y -i film/opening.mp4 -c:v libx264 -preset slow -b:v 10500k -maxrate 20000k -bufsize 24000k -pass 2 -passlogfile workm/p -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart film/opening_view.mp4
