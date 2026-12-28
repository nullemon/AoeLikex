export PYTHONUTF8=1; P=../venv/Scripts/python.exe; rm -rf ../full_out2
for k in $(seq 0 16); do while [ $(jobs -rp | wc -l) -ge 7 ]; do sleep 1; done; $P post3.py ../full ../full_out2 $((k*12))-$((k*12+11)) > post$k.log 2>&1 & done; wait
n=$(ls ../full_out2/*.png | wc -l); echo "$n pictures"; [ $n = 204 ] || { tail -n 3 post*.log; exit 1; }
ffmpeg -y -loglevel error -framerate 24 -i ../full_out2/%04d.png -f f32le -ar 44100 -ac 2 -i sound.f32 -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart ../3_full.mp4 &
(cd ..; venv/Scripts/python.exe motion.py full_out2 204 | sed 's/np.float64//g') & wait; ls -la ../3_full.mp4; date +%H:%M
