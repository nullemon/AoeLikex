export PYTHONUTF8=1
W=1920 SAMPLES=32 GPU=1 ../venv/Scripts/python.exe film3.py ../full 0-203 > full.log 2>&1; r=$?; echo $r > draw.done
echo "drawing ended with $r, $(ls ../full/*.npy | wc -l) pictures, card free $(date +%H:%M)"; exit $r
