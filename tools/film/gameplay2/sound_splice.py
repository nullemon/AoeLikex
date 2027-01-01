"""The sound of the finished film with only some seconds new: outside them it stays as it was, sample for sample.    python sound_splice.py old.wav new.wav out.wav 23.68-27.2 [53.0-54.9]      (seconds; over the last and first 40 ms one goes into the other)"""
import sys,subprocess,numpy as np
FS=48000; r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f64le','-ac','2','-ar',str(FS),'-'],capture_output=True).stdout).reshape(-1,2)
a,b=r(sys.argv[1]),r(sys.argv[2]); t=np.arange(len(a))/FS; g=np.zeros(len(a))
for q in sys.argv[4:]: x,y=map(float,q.split('-')); g=np.maximum(g,np.interp(t,[x,x+.04,y-.04,y],[0,1,1,0]))
o=a*np.cos(g*np.pi/2)[:,None]**2+b*np.sin(g*np.pi/2)[:,None]**2; out=(g==0)
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(FS),'-ac','2','-i','-','-c:a','pcm_s24le',sys.argv[3]],input=o.tobytes(),check=True); print('changed outside:',float(abs(o-a)[out].max()),' highest peak: %.2f dB'%(20*np.log10(abs(o).max())))
