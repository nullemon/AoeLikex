"""Does the sound fall on the picture? For each film: the second of the greatest change in the picture or the known blow, against the nearest steep rise in the sound.   python sync.py film.mp4 second second ..."""
import sys,subprocess,numpy as np
f=sys.argv[1]; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32); h=240
e=np.array([np.sqrt((x[i:i+480]**2).mean())+1e-5 for i in range(0,len(x)-480,h)]); 
for t in map(float,sys.argv[2:]):
    a=int((t-.15)*200); w=e[max(0,a):a+60]; r=w[4:]/w[:-4]; k=int(r.argmax()); print(f'{t:6.2f} s: the sound rises at {(max(0,a)+k+2)/200:6.2f} s, {20*np.log10(r.max()):4.1f} dB')
