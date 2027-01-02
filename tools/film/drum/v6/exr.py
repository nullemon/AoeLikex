"""Reads a linear EXR picture through ffmpeg: RGBA, float (h, w, 4)."""
import subprocess, numpy as np
def exr(p):
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().strip(',').split(','))
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'gbrapf32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, 'f4').reshape(4, h, w)[[2, 0, 1, 3]].transpose(1, 2, 0).copy()
